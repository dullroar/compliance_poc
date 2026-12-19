"""Deterministic HPML evaluator (12 CFR 1026.35).

It follows the regime specification `specs/regimes/hpml.md`. Each rule ID is a requirement ID of that file.

Coverage: a closed-end consumer credit transaction secured by the principal dwelling
whose APR exceeds the APOR by the spread for its lien/size (first lien within the Freddie
Mac limit 1.5, first lien above it 2.5, subordinate lien 3.5; "or more" = inclusive).
Duties for an HPML: escrow (first lien, 1026.35(b)), appraisal, second appraisal,
appraisal disclosure and appraisal copy (1026.35(c)).
An exemption is a documented input fact; this evaluator never infers it. A fact that is
not recorded is never compliance.
"""
from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from typing import Any, Callable

from compliance_common.calendar import creditor_business_day
from compliance_common.decision import base_record, fact, finalize, rule
from compliance_common.pack import EvaluatorValidationError, Pack, as_date, load_pack, threshold_record, validate_instance

EVALUATOR_VERSION = "0.3.9"
_REFINANCE_CRITERIA = ("refinance_credit_risk_criterion_met", "refinance_payment_criterion_met", "refinance_proceeds_criterion_met")
PACK_DIR = Path(__file__).resolve().parent / "pack"
_ESCROW_EXEMPT_KINDS = {"cooperative", "initial_construction", "bridge_loan_12_months_or_less", "reverse_mortgage", "pace"}
# The 1026.35(c)(4)(i) price conditions: (most days since the seller acquired, price increase that must be exceeded).
_FLIP_CONDITIONS = ((90, Decimal("0.10")), (180, Decimal("0.20")))


def _words(value: str) -> str:
    """An enum value as words for a message."""
    return value.replace("_12_months_or_less", " of 12 months or less").replace("_", " ")


def _not_recorded(unknown: dict[str, str]) -> str:
    """The names of the facts that are not recorded, for a message."""
    names = sorted({key.rsplit(".", 1)[-1].replace("_", " ") for key in unknown})
    return ", ".join(names[:4])


def _pack() -> Pack:
    return load_pack("hpml", PACK_DIR, ("thresholds", "conforming_limits", "authorities", "appraisal_exemption_amounts"))


def validate_hpml_rule_pack() -> None:
    _pack()


def validate_hpml_decision_record(record: dict[str, Any]) -> None:
    validate_instance(record, _pack().decision_schema, "HPML decision record")


def _dec(value: Any) -> Decimal:
    return Decimal(str(value))


def _d(source: dict[str, Any], key: str) -> date | None:
    value = source.get(key)
    return as_date(value, key) if value else None


def _verdict(failed: bool, unknown: dict[str, str], missing: list) -> str:
    """A recorded failure wins. Else each unrecorded fact is reported and the duty is not shown as met."""
    if failed:
        return "not_satisfied"
    for field, reason in unknown.items():
        missing.append({"field": field, "reason": reason})
    return "unable_to_determine" if unknown else "satisfied"


def _limit(case: dict[str, Any], pack: Pack, rate_set: date, facts: list, missing: list) -> tuple[Decimal | None, str]:
    """The conforming limit usable for this loan, and where it came from."""
    baseline = next((r["one_unit_baseline"] for r in pack.files["conforming_limits"]["records"] if r["year"] == rate_set.year), None)
    amount = _dec(case["principal_obligation"])
    if baseline is not None and amount <= _dec(baseline):
        # Every Freddie Mac limit (any unit count, any county) is >= the one-unit baseline, so a supplied limit changes nothing.
        facts.append({"field": "pinned_one_unit_baseline", "value": baseline})
        return _dec(baseline), "pinned_baseline"
    supplied = case.get("applicable_conforming_limit")
    if supplied is None:
        reason = (f"principal obligation exceeds the pinned {rate_set.year} baseline; the applicable Freddie Mac limit must be supplied"
                  if baseline is not None else f"no pinned conforming-limit baseline for {rate_set.year}; the applicable limit must be supplied")
        missing.append({"field": "applicable_conforming_limit", "reason": reason})
        return None, "missing"
    facts.append({"field": "applicable_conforming_limit", "value": supplied})
    if baseline is not None and _dec(supplied) < _dec(baseline):
        # No Freddie Mac limit is lower than the baseline, so this value cannot be used.
        missing.append({"field": "applicable_conforming_limit",
                        "reason": f"the supplied limit is lower than the pinned {rate_set.year} baseline of {baseline}"})
        return None, "missing"
    if not case.get("conforming_limit_source"):
        missing.append({"field": "conforming_limit_source", "reason": "the supplied Freddie Mac limit needs a recorded source"})
        return None, "missing"
    facts.append({"field": "conforming_limit_source", "value": case["conforming_limit_source"]})
    return _dec(supplied), "supplied"


def _apor(case: dict[str, Any], rate_set: date, missing: list) -> bool:
    """True if the case records an APOR that can be used for the rate-set date."""
    reference = case.get("apor_reference")
    if case.get("apor") is None or reference is None or not reference["product"] or not reference["source"]:
        missing.append({"field": "apor", "reason": "APOR and its apor_reference (table date, product, source) are required"})
        return False
    age = (rate_set - as_date(reference["table_date"], "apor_reference.table_date")).days
    if not 0 <= age < 7:
        missing.append({"field": "apor_reference.table_date",
                        "reason": "the APOR table date must be on or before the rate-set date and less than 7 days before it"})
        return False
    return True


def _current_apor_product(case: dict[str, Any], facts: list, missing: list) -> bool:
    """Compare independent loan product evidence with the APOR table product."""
    product = case.get("pricing_product") or {}
    kind, term = product.get("amortization_type"), product.get("term_years")
    if kind not in ("fixed", "adjustable") or term is None:
        missing.append({"field": "pricing_product", "reason": "supported loan amortization and term evidence are required"})
        return False
    expected = {f"{kind} {term}-year" + (" (years to first adjustment)" if kind == "adjustable" else "")}
    if kind == "fixed":
        expected.add(f"{term}-year fixed")
    actual = (case.get("apor_reference") or {}).get("product")
    if actual not in expected:
        missing.append({"field": "apor_reference.product", "reason": "APOR product does not match the independently recorded loan pricing product"})
        return False
    if (case.get("amortization_type") not in (None, kind) or
            case.get("apor_term_years") not in (None, term)):
        missing.append({"field": "pricing_product", "reason": "loan pricing product conflicts with the recorded APOR lookup selector"})
        return False
    facts.append({"field": "pricing_product", "value": product})
    return True


def _exemption(case: dict[str, Any], lien: str, pack: Pack, current=None) -> tuple[str, dict[str, str]]:
    """Whether a 1026.35(c)(2) exemption removes the appraisal duties: "exempt", "not_exempt" or "unknown".

    The second value holds each unrecorded fact that makes the state "unknown", with its reason.
    """
    name, documented = case.get("appraisal_exemption", "none"), case.get("appraisal_exemption_documented")
    if documented is False:
        return "not_exempt", {}
    if name == "none":
        gaps = {"appraisal_exemption": "an exemption of 1026.35(c)(2) counts only if the case names it"}
        return ("unknown", gaps) if documented else ("not_exempt", {})
    if name == "new_manufactured_home_and_land":  # Removes only the interior visit (1026.35(c)(2)(viii)(A)).
        return "not_exempt", {}
    if name == "manufactured_home_without_land":  # Conditional on the copy to the consumer (1026.35(c)(2)(viii)(B)).
        copied = case.get("manufactured_home_value_copy_timely")
        if copied is None:
            return "unknown", {"manufactured_home_value_copy_timely":
                               "the exemption of 1026.35(c)(2)(viii)(B) needs a timely copy to the consumer"}
        return ("exempt" if copied else "not_exempt"), {}
    if name == "small_credit_amount":  # The amount of the year of consummation decides (1026.35(c)(2)(ii), comment 35(c)(2)(ii)-4).
        if not case.get("consummation_date"):
            return "unknown", {"consummation_date": "the year of consummation decides the threshold amount (comment 35(c)(2)(ii)-4)"}
        year = as_date(case["consummation_date"], "consummation_date").year
        if current is None:
            amount = next((r["threshold_amount"] for r in pack.files["appraisal_exemption_amounts"]["records"] if r["year"] == year), None)
        else:
            from .current import select
            row = select(current, "hpml.appraisal.small_loan_exemption", as_date(case["consummation_date"], "consummation_date"))
            amount = row["value"] if row else None
        if amount is None:
            return "unknown", {"appraisal_exemption": f"no pinned small credit amount for {year} (comment 35(c)(2)(ii)-3)"}
        return ("exempt" if _dec(case["principal_obligation"]) <= _dec(amount) else "not_exempt"), {}
    if name == "refinance":  # First lien and criteria (A) to (C) (1026.35(c)(2)(vii)).
        if lien != "first":
            return "not_exempt", {}
        values = [case.get(field) for field in _REFINANCE_CRITERIA]
        if False in values:
            return "not_exempt", {}
        gaps = {field: "the refinance exemption of 1026.35(c)(2)(vii) needs this criterion recorded as met"
                for field, value in zip(_REFINANCE_CRITERIA, values) if value is None}
        return ("unknown", gaps) if gaps else ("exempt", {})
    return "exempt", {}


def _escrow(case: dict[str, Any], lien: str, facts: list, missing: list, current=None) -> dict[str, Any]:
    def result(outcome: str, message: str) -> dict[str, Any]:
        return rule("HPML-ESCROW", outcome, "regulatory", message)

    if lien != "first":
        return result("does_not_apply", f"The lien position is {lien}, and the escrow rule covers first liens only.")
    if case.get("escrow_exemption", "none") in _ESCROW_EXEMPT_KINDS:
        facts.append({"field": "escrow_exemption", "value": case["escrow_exemption"]})
        return result("does_not_apply", f"The case records the escrow exemption: {_words(case['escrow_exemption'])}.")
    documented = case.get("escrow_exemption_documented") is True
    if current is not None and documented:
        reviewed = _d(case, "escrow_exemption_review_date")
        consummated = _d(case, "consummation_date")
        if not reviewed or not consummated or reviewed > consummated or case.get("escrow_exemption_review_independent") is not True:
            if case.get("escrow_established_before_consummation") is True:
                return result("satisfied", "The case records that escrow was established before consummation.")
            missing.append({"field": "escrow_exemption_review_date", "reason": "selected exception requires dated independent review by consummation"})
            return result("unable_to_determine", "The selected escrow exception lacks dated independent review.")
        facts.extend([{"field": "escrow_exemption_review_date", "value": case["escrow_exemption_review_date"]},
                      {"field": "escrow_exemption_review_independent", "value": True}])
    commitment = case.get("escrow_commitment_to_nonexempt_acquirer") if documented else None
    if documented:
        facts.append({"field": "escrow_exemption_documented", "value": True})
    if commitment is not None:
        facts.append({"field": "escrow_commitment_to_nonexempt_acquirer", "value": commitment})
    if documented and commitment is False:
        return result("does_not_apply", "The case documents the escrow exemption and records no commitment to a non-exempt acquirer.")
    established = fact(case, "escrow_established_before_consummation", facts, missing)
    if established:
        return result("satisfied", "The case records that escrow was established before consummation.")
    if documented and commitment is None:
        missing.append({"field": "escrow_commitment_to_nonexempt_acquirer",
                        "reason": "a commitment to a non-exempt acquirer removes the exemption (1026.35(b)(2)(v))"})
        return result("unable_to_determine", "The case documents the escrow exemption but does not record whether a commitment to a non-exempt acquirer exists.")
    if established is None:
        return result("unable_to_determine", "The case does not record whether escrow was established before consummation.")
    return result("not_satisfied", "The case records that escrow was not established before consummation.")


def _appraisal(case: dict[str, Any], exemption: str, gaps: dict[str, str], facts: list, missing: list) -> dict[str, Any]:
    def result(outcome: str, message: str) -> dict[str, Any]:
        return rule("HPML-APPRAISAL", outcome, "regulatory", message)

    if exemption == "exempt":
        return result("does_not_apply", f"The case records the appraisal exemption: {_words(case['appraisal_exemption'])}.")
    met = case.get("appraisal_requirements_met")
    if met is not None:
        facts.append({"field": "appraisal_requirements_met", "value": met})
    if met:
        return result("satisfied", "The case records that the appraisal meets the requirements.")
    if exemption == "unknown":
        missing.extend({"field": field, "reason": reason} for field, reason in gaps.items())
        return result("unable_to_determine", "The case records an exemption without its name or a condition that the exemption needs.")
    if met is None:
        missing.append({"field": "appraisal_requirements_met", "reason": "required fact is absent"})
        return result("unable_to_determine", "The case does not record whether the appraisal meets the requirements.")
    return result("not_satisfied", "The case records that the appraisal does not meet the requirements.")


def _two_needed(second: dict[str, Any], missing: dict[str, str], conditions=_FLIP_CONDITIONS) -> bool | None:
    """Whether 1026.35(c)(4)(i) needs two appraisals. None when the case cannot show it."""
    reason = "needed to know if two appraisals are necessary (1026.35(c)(4)(i))"
    finances = second.get("finances_acquisition")
    needed: bool | None = None
    if second.get("prior_sale_undeterminable_after_diligence"):
        needed = True
    else:
        bought, agreed = _d(second, "seller_acquisition_date"), _d(second, "consumer_agreement_date")
        paid, price = second.get("seller_acquisition_price"), second.get("consumer_agreement_price")
        days = (agreed - bought).days if bought and agreed else None
        if days is not None and days < 0:
            missing["second_appraisal.seller_acquisition_date"] = "the seller acquisition date is after the agreement"
            return None
        rise = Fraction(_dec(price)) / Fraction(_dec(paid)) - 1 if paid is not None and price is not None else None
        if (days is not None and days > conditions[-1][0]) or (rise is not None and rise <= conditions[0][1]):
            needed = False
        elif days is not None and rise is not None:
            needed = rise > next(limit for most, limit in conditions if days <= most)
        else:
            for field in ("seller_acquisition_date", "consumer_agreement_date", "seller_acquisition_price", "consumer_agreement_price"):
                if second.get(field) is None:
                    missing[f"second_appraisal.{field}"] = reason
    if needed is False:
        if second.get("prior_sale_source_documents") is True:
            return False
        # 1026.35(c)(4)(vi)(A): only written source documents show that two appraisals are not needed.
        missing["second_appraisal.prior_sale_source_documents"] = "needed to show by written source documents that two appraisals are not necessary (1026.35(c)(4)(vi)(A))"
        return None
    if finances is None:
        missing["second_appraisal.finances_acquisition"] = reason
        return None
    return needed


def _two_appraisals(case: dict[str, Any], second: dict[str, Any]) -> tuple[list[str], dict[str, str]]:
    """Test the two appraisals of 1026.35(c)(4): (the conditions recorded as not met, in words; unrecorded facts)."""
    reason = "needed to test the two appraisals (1026.35(c)(4)(i) to (v))"
    items = second.get("appraisals")
    if items is None:
        return [], {"second_appraisal.appraisals": reason}
    failed: list[str] = [f"only {len(items)} appraisal{'' if len(items) == 1 else 's'}"] if len(items) < 2 else []
    unknown: dict[str, str] = {}
    consummated = _d(case, "consummation_date")
    not_consummated = _d(case.get("appraisal_copy") or {}, "not_consummated_determination_date")
    for item in items:
        for key, text in (("written", "an appraisal that is not in writing"),
                          ("requirements_met", "an appraisal that does not meet the appraisal requirements")):
            if item.get(key) is None:
                unknown[f"second_appraisal.appraisals.{key}"] = reason
            elif item.get(key) is False:
                failed.append(text)
        obtained = _d(item, "date")
        if obtained is None:
            unknown["second_appraisal.appraisals.date"] = reason
        elif consummated is None:
            if not_consummated is None:
                unknown["consummation_date"] = reason
        elif obtained > consummated:
            failed.append(f"an appraisal dated {obtained}, after consummation on {consummated}")
        elif obtained == consummated:
            unknown["second_appraisal.appraisals.date"] = "the date alone does not show that the appraisal came before consummation"
    appraisers = [item.get("appraiser") for item in items]
    if len(items) == 2:
        if not all(appraisers):
            unknown["second_appraisal.appraisals.appraiser"] = reason
        elif appraisers[0] == appraisers[1]:
            failed.append("the same appraiser for both appraisals")
        analysis = [item.get("price_analysis_included") for item in items]
        if not any(analysis):
            if None in analysis:
                unknown["second_appraisal.appraisals.price_analysis_included"] = reason
            else:
                failed.append("no price analysis in either appraisal")
        charges = [item.get("consumer_charged") for item in items]
        if charges.count(True) >= 2:
            failed.append("a charge to the consumer for both appraisals")
        elif charges.count(True) + charges.count(None) >= 2:
            unknown["second_appraisal.appraisals.consumer_charged"] = reason
    return failed, unknown


def _second_appraisal(case: dict[str, Any], exemption: str, facts: list, missing: list, current=None) -> dict[str, Any]:
    def result(outcome: str, message: str) -> dict[str, Any]:
        return rule("HPML-APPRAISAL-SECOND", outcome, "regulatory", message)

    if exemption == "exempt":
        return result("does_not_apply", f"The case records the appraisal exemption: {_words(case['appraisal_exemption'])}.")
    second = case.get("second_appraisal") or {}
    if second:
        facts.append({"field": "second_appraisal", "value": second})
    if second.get("finances_acquisition") is False:
        return result("does_not_apply", "The case records that the loan does not finance the acquisition of the principal dwelling.")
    named = second.get("exemption", "none")
    if named != "none":
        return result("does_not_apply", f"The case records the second appraisal exemption: {_words(named)}.")
    conditions = _FLIP_CONDITIONS
    if current is not None:
        from .current import select
        agreed = _d(second, "consumer_agreement_date")
        row = select(current, "hpml.resale_appraisal_conditions", agreed) if agreed else None
        if row is None:
            missing.append({"field": "second_appraisal.consumer_agreement_date", "reason": "no current release resale condition for the agreement date"})
            return result("unable_to_determine", "The release does not establish the resale conditions for this agreement date.")
        values = row["value"]
        if len(values) != 2 or any(v.get("increase_operator") != "gt" for v in values):
            raise EvaluatorValidationError("unsupported resale conditions")
        conditions = tuple((int(v["days_max"]), _dec(v["increase_percent"]) / 100) for v in values)
        facts.append({"field": "hpml.resale_appraisal_conditions", "value": {"row": row["id"], "value": values}})
    unshown: dict[str, str] = {}
    needed = _two_needed(second, unshown, conditions)
    if needed is False:
        return result("does_not_apply", "The recorded dates and prices, from written source documents, meet neither price condition for a second appraisal.")
    failed, unknown = _two_appraisals(case, second)
    if not failed and not unknown:
        return result("satisfied", "The case records two appraisals, and no recorded fact shows that either fails a condition.")
    if needed:
        outcome = _verdict(bool(failed), unknown, missing)
        if failed:
            return result(outcome, f"Two appraisals are needed, and the case records {failed[0]}.")
        return result(outcome, f"Two appraisals are needed, and the case does not record: {_not_recorded(unknown)}.")
    _verdict(False, unshown | unknown, missing)
    return result("unable_to_determine", f"The case does not show whether two appraisals are needed; not recorded: {_not_recorded(unshown | unknown)}.")


OPEN_DAYS_REASON = "the calendar days do not decide the timing; creditor_open_days is needed to count business days (1026.2(a)(6))"
_BASIS_REASON = "needed to show if the date of the copy is a delivery date or a mailing date (1026.35(c)(6)(ii))"
_MISMATCH_REASON = "the supplied count of business days differs from the count computed from creditor_open_days"


def _open_day_test(case: dict[str, Any], facts: list) -> Callable[[date], bool] | None:
    """The business-day test of the creditor (1026.2(a)(6)), or None when the open days are not recorded."""
    open_days = case.get("creditor_open_days")
    if not open_days:
        return None
    if not any(f["field"] == "creditor_open_days" for f in facts):
        facts.append({"field": "creditor_open_days", "value": open_days})
    closed = [as_date(value, "creditor_closed_dates") for value in case.get("creditor_closed_dates", [])]
    if "creditor_closed_dates" in case:
        facts.append({"field": "creditor_closed_dates", "value": case["creditor_closed_dates"]})
    return creditor_business_day(open_days, closed)


def _business_days_between(start: date, end: date, is_open: Callable[[date], bool]) -> int:
    """The business days after `start`, up to and including `end`."""
    return sum(is_open(start + timedelta(days=n)) for n in range(1, (end - start).days + 1))


def _add_business_days(start: date, days: int, is_open: Callable[[date], bool]) -> date:
    """The date that is `days` business days after `start`."""
    current = start
    while days:
        current += timedelta(days=1)
        days -= is_open(current)
    return current


def _period_ended(case: dict[str, Any], start: date | None, facts: list) -> tuple[bool, dict[str, str]]:
    """Whether the period of 1026.35(c)(5)(ii) has ended, and the facts that are not recorded when the case does not show it."""
    reason = "needed to show that the period of the appraisal statement has ended (1026.35(c)(5)(ii))"
    if _d(case, "consummation_date"):
        return True, {}
    review = _d(case, "review_date")
    if review is None:
        return False, {"review_date": reason}
    if start is None:
        return False, {"application_date": reason}
    if (review - start).days <= 3:  # Business days are never more than calendar days.
        return False, {}
    is_open = _open_day_test(case, facts)
    if is_open is None:
        return False, {"creditor_open_days": OPEN_DAYS_REASON}
    return _business_days_between(start, review, is_open) > 3, {}


def _disclosure(case: dict[str, Any], exemption: str, facts: list, missing: list) -> dict[str, Any]:
    def result(outcome: str, message: str) -> dict[str, Any]:
        return rule("HPML-APPRAISAL-DISCLOSURE", outcome, "regulatory", message)

    if exemption == "exempt":
        return result("does_not_apply", f"The case records the appraisal exemption: {_words(case['appraisal_exemption'])}.")
    notice = case.get("appraisal_disclosure") or {}
    applied = _d(case, "application_date")
    if notice:
        facts.append({"field": "appraisal_disclosure", "value": notice})
    if applied:
        facts.append({"field": "application_date", "value": case["application_date"]})
    reason = "needed to test the appraisal disclosure (1026.35(c)(5)(ii))"
    if notice.get("provided") is False:
        determined = _d(notice, "higher_priced_determination_date")
        start = determined if determined and (applied is None or determined > applied) else applied
        ended, unknown = _period_ended(case, start, facts)
        if ended:
            consummated = _d(case, "consummation_date")
            until = f"consummation is dated {consummated}" if consummated else f"the review date is {_d(case, 'review_date')}"
            return result("not_satisfied", f"The written appraisal statement is recorded as not given, and {until}.")
        _verdict(False, unknown, missing)
        return result("unable_to_determine", "The written appraisal statement is recorded as not given, and the case does not show that three business days have passed.")
    why = ["the statement is recorded as not in writing"] if notice.get("in_writing") is False else []
    failed, unknown = bool(why), {}
    if notice.get("in_writing") is None:
        unknown["appraisal_disclosure.in_writing"] = reason
    sent, determined = _d(notice, "date"), _d(notice, "higher_priced_determination_date")
    # The period starts on the determination date only when the loan became higher-priced after the application.
    start = determined if determined and (applied is None or determined > applied) else applied
    if sent is None:
        unknown["appraisal_disclosure.date"] = reason
        if notice.get("provided") is None:
            unknown["appraisal_disclosure.provided"] = reason
    if start is None:
        unknown["application_date"] = reason
    if sent and applied and sent < applied:
        unknown["appraisal_disclosure.date"] = "the delivery or mailing date is before the application date"
    elif sent and start and sent >= start:
        calendar = (sent - start).days
        if calendar > 3:  # The calendar days alone do not decide: count the business days.
            is_open = _open_day_test(case, facts)
            if is_open is None:
                unknown["creditor_open_days"] = OPEN_DAYS_REASON
            else:
                count = _business_days_between(start, sent, is_open)
                supplied = notice.get("business_days")
                if supplied is not None and supplied != count:
                    unknown["appraisal_disclosure.business_days"] = _MISMATCH_REASON
                elif count > 3:
                    failed = True
                    why.append(f"the statement is dated {sent}, {count} business days after {start}")
    outcome = _verdict(failed, unknown, missing)
    if outcome == "not_satisfied":
        return result(outcome, f"The case records that {why[0]}.")
    if outcome == "unable_to_determine":
        return result(outcome, f"The case does not record these facts of the appraisal statement: {_not_recorded(unknown)}.")
    return result(outcome, f"The written appraisal statement is dated {sent}, within three business days after {start}.")


def _copy(case: dict[str, Any], exemption: str, facts: list, missing: list) -> dict[str, Any]:
    def result(outcome: str, message: str) -> dict[str, Any]:
        return rule("HPML-APPRAISAL-COPY", outcome, "regulatory", message)

    if exemption == "exempt":
        return result("does_not_apply", f"The case records the appraisal exemption: {_words(case['appraisal_exemption'])}.")
    record = case.get("appraisal_copy") or {}
    if record:
        facts.append({"field": "appraisal_copy", "value": record})
    reason = "needed to test the copy of each appraisal (1026.35(c)(6)(ii))"
    why: list[str] = []
    performed, met = record.get("appraisal_performed"), case.get("appraisal_requirements_met")
    if performed is False:
        written = any(a.get("written") is True for a in (case.get("second_appraisal") or {}).get("appraisals") or [])
        if met or written:
            missing.append({"field": "appraisal_copy.appraisal_performed",
                            "reason": "the case records both no appraisal and a written appraisal"})
            return result("unable_to_determine", "The record is in conflict about whether a written appraisal was performed.")
        return result("does_not_apply", "No written appraisal was performed; HPML-APPRAISAL reports the missing appraisal.")
    copies = record.get("copies")
    failed, unknown, not_due = False, {}, False
    appraisals = (case.get("second_appraisal") or {}).get("appraisals") or []
    expected = max(1, sum(a.get("written") is not False for a in appraisals))
    if not copies or len(copies) < expected:
        unknown["appraisal_copy.copies"] = "a copy record is needed for each written appraisal"
        if performed is None:
            unknown["appraisal_copy.appraisal_performed"] = reason
    consummated, abandoned = _d(case, "consummation_date"), _d(record, "not_consummated_determination_date")
    if consummated:
        facts.append({"field": "consummation_date", "value": case["consummation_date"]})
    review = _d(case, "review_date")
    if consummated and abandoned:
        unknown["consummation_date"] = "the case records both consummation and no consummation"
        consummated = abandoned = None
    for item in copies or []:
        if item.get("consumer_charged"):
            failed = True
            why.append("a copy is recorded as charged to the consumer")
        elif item.get("consumer_charged") is None:
            unknown["appraisal_copy.copies.consumer_charged"] = reason
        sent = _d(item, "date")
        basis = item.get("delivery_basis")
        if item.get("provided") is False:
            # Not provided is a failure only after the due date.
            if consummated or (abandoned and review and review > abandoned + timedelta(days=30)):
                failed = True
                why.append("a copy is recorded as not provided, and its due date has passed")
            elif abandoned and review:
                not_due = True  # The 30 days of (c)(6)(ii)(B) have not ended: no fact is missing.
            else:
                unknown["review_date" if abandoned else "consummation_date"] = reason
            continue
        if sent is None:
            unknown["appraisal_copy.copies.date"] = reason
            continue
        # The delivery date is never earlier than the recorded date, so a late recorded date fails on any basis.
        if consummated and (consummated - sent).days < 3:
            failed = True
            why.append(f"a copy dated {sent}, less than 3 days before consummation on {consummated}")
            continue
        if abandoned and sent > abandoned + timedelta(days=30):
            failed = True
            why.append(f"a copy dated {sent}, more than 30 days after the determination on {abandoned}")
            continue
        if basis is None:
            unknown["appraisal_copy.copies.delivery_basis"] = _BASIS_REASON
            continue
        mailed = basis == "mailed"
        if mailed and ((consummated and (consummated - sent).days < 6) or (abandoned and (sent + timedelta(days=3)) > abandoned + timedelta(days=30))):
            failed = True  # Delivery is at least 3 calendar days after mailing.
            why.append(f"a copy mailed on {sent}, too late to be delivered in time")
            continue
        if not (consummated or abandoned):
            unknown.setdefault("consummation_date", reason)
            continue
        is_open = _open_day_test(case, facts)
        if is_open is None:
            if consummated or mailed:
                unknown["creditor_open_days"] = OPEN_DAYS_REASON
            continue
        delivered = sent
        if mailed:  # Delivery occurs three business days after mailing (comment 35(c)(6)(ii)-1).
            delivered = _add_business_days(sent, 3, is_open)
        if consummated:
            count = _business_days_between(delivered, consummated, is_open) if delivered <= consummated else 0
            supplied = item.get("business_days_before_consummation")
            if supplied is not None and supplied != count:
                unknown["appraisal_copy.copies.business_days_before_consummation"] = _MISMATCH_REASON
            elif count < 3:
                failed = True
                why.append(f"a copy delivered on {delivered}, {count} business days before consummation on {consummated}")
        elif delivered > abandoned + timedelta(days=30):
            failed = True
            why.append(f"a copy delivered on {delivered}, more than 30 days after the determination on {abandoned}")
    verdict = _verdict(failed, unknown, missing)
    if verdict == "satisfied" and not_due:
        return result("unable_to_determine", f"A copy is recorded as not provided, and the review date {review} is within 30 days of the determination on {abandoned}.")
    if verdict == "not_satisfied":
        return result(verdict, f"The case records {why[0]}.")
    if verdict == "unable_to_determine":
        return result(verdict, f"The case does not record these facts of the appraisal copy: {_not_recorded(unknown)}.")
    return result(verdict, "Each written appraisal has a recorded copy that the consumer received free of charge and in time.")


def _obligations(case: dict[str, Any], lien: str, facts: list, missing: list, current=None) -> list[dict[str, Any]]:
    exemption, gaps = _exemption(case, lien, _pack(), current)
    if case.get("appraisal_exemption", "none") != "none":
        facts.append({"field": "appraisal_exemption", "value": case["appraisal_exemption"]})
    return [
        _escrow(case, lien, facts, missing, current),
        _appraisal(case, exemption, gaps, facts, missing),
        _second_appraisal(case, exemption, facts, missing, current),
        _disclosure(case, exemption, facts, missing),
        _copy(case, exemption, facts, missing),
    ]


def _result(classification: str, obligations: list[dict[str, Any]]) -> str:
    if classification == "Unable To Determine":
        # Suite convention S-1: a recorded failure in a file whose coverage is not determined is a Potential Issue.
        return "Potential Issue" if any(r["outcome"] == "not_satisfied" for r in obligations) else "Unable To Determine"
    if classification != "HPML":
        return "Not Applicable"
    outcomes = {r["outcome"] for r in obligations}
    if "not_satisfied" in outcomes:
        return "Non-Compliant"
    return "Potential Issue" if "unable_to_determine" in outcomes else "Compliant"


def evaluate_hpml(case: dict[str, Any]) -> dict[str, Any]:
    """Evaluate a canonical HPML case without network or model calls."""
    return _evaluate_hpml(case)


def evaluate_hpml_current(case: dict[str, Any]) -> dict[str, Any]:
    """Evaluate for the joined review using the verified installed release."""
    from .current import release_settings
    lock, settings = release_settings()
    return _evaluate_hpml(case, (lock, settings), lender_policy=True)


def evaluate_hpml_march_fixture(case: dict[str, Any]) -> dict[str, Any]:
    """Evaluate only the booked synthetic fixture with its sealed spread assumption."""
    from .current import march_spread_assumption, release_settings
    lock, settings = release_settings()
    rate_set = as_date(case["rate_set_date"], "rate_set_date")
    return _evaluate_hpml(case, (lock, march_spread_assumption(lock, settings, rate_set)))


def _evaluate_hpml(case: dict[str, Any], release=None, *, lender_policy=False) -> dict[str, Any]:
    if not isinstance(case, dict):
        raise EvaluatorValidationError("HPML input must be an object")
    pack = _pack()
    validate_instance(case, pack.input_schema, "canonical HPML input")
    if release is not None and "creditor_closed_dates" not in case:
        case = {key: value for key, value in case.items() if key != "creditor_open_days"}
    rate_set = as_date(case["rate_set_date"], "rate_set_date")
    base = base_record("hpml", EVALUATOR_VERSION, pack, case, rate_set)
    facts, missing, rules = base["facts_used"], base["missing_facts"], base["rule_results"]
    threshold = threshold_record(pack.files["thresholds"], rate_set)
    base["threshold_record"] = threshold
    current = release[1] if release else None
    if release:
        from .current import select
        facts.append({"field": "foundation_bundle_id", "value": release[0]["bundle_id"]})
        for key, clock in (("hpml.fhfa.national_one_unit", rate_set),
                           ("hpml.appraisal.small_loan_exemption", _d(case, "consummation_date")),
                           ("hpml.rate_spread_thresholds", rate_set)):
            row = select(current, key, clock) if clock else None
            if row:
                facts.append({"field": key, "value": {"row": row["id"], "value": row["value"]}})

    limit_source = None

    def done(classification: str, obligations: list | None = None, **extra: Any) -> dict[str, Any]:
        base.update(extra)
        if lender_policy:
            from .current import review_lender_policies
            policy_facts, policy_missing = review_lender_policies(case, facts, limit_source)
            facts.extend(policy_facts)
            missing.extend(policy_missing)
        status = "Unable To Determine" if classification == "Unable To Determine" else "Determined"
        finalize(base, classification, status, _result(classification, obligations or []))
        validate_instance(base, pack.decision_schema, "HPML decision record")
        return base

    if threshold is None:
        missing.append({"field": "rate_set_date", "reason": "no effective threshold record for this rate-set date"})
        rules.append(rule("HPML-RATE-WINDOW", "unable_to_determine", "institution_policy",
                          "No threshold record of the pack covers the rate-set date."))
        return done("Unable To Determine")

    scope = {k: case[k] for k in ("consumer_purpose", "closed_end", "secured_by_principal_dwelling")}
    facts.extend({"field": k, "value": v} for k, v in scope.items())
    if not all(scope.values()):
        failed = sorted(k for k, v in scope.items() if not v)
        rules.append(rule("HPML-SCOPE", "does_not_apply", "regulatory",
                          f"Not a closed-end consumer transaction secured by the principal dwelling ({', '.join(failed)} is false)."))
        return done("Not Covered")
    rules.append(rule("HPML-SCOPE", "applies", "regulatory", "Closed-end consumer credit secured by the principal dwelling."))

    lien = case["lien_position"]
    usable = _apor(case, rate_set, missing)
    if current is not None:
        from .current import apor_observation_unavailable, county_limit, select
        if not _current_apor_product(case, facts, missing):
            usable = False
        spread_row = select(current, "hpml.rate_spread_thresholds", rate_set)
        if not spread_row:
            missing.append({"field": "rate_set_date", "reason": "no current release spread authority for the rate-set date"})
            usable = False
        else:
            value = spread_row["value"]
            if value.get("operator") != "ge" or value.get("unit") != "percentage_point":
                raise EvaluatorValidationError("unsupported current spread operator or unit")
            threshold = {**threshold, "first_lien_conforming_spread": value["first_lien_at_or_below_limit"],
                         "first_lien_jumbo_spread": value["first_lien_above_limit"],
                         "subordinate_lien_spread": value["subordinate_lien"]}
            base["threshold_record"] = threshold
        table_date = (case.get("apor_reference") or {}).get("table_date", "")
        if apor_observation_unavailable(table_date):
            missing.append({"field": "apor", "reason": "the release marks the February 2027 APOR observation unavailable"})
            usable = False
        if lien == "first":
            found = county_limit(current, rate_set, case.get("property_state_fips"), case.get("property_county_fips"), case.get("units"))
            baseline = select(current, "hpml.fhfa.national_one_unit", rate_set)
            if case.get("units") is None:
                missing.append({"field": "units", "reason": "the property unit count is required for the released limit"})
                limit, limit_source = None, "missing"
            elif found:
                facts.append({"field": "fhfa_county_limit", "value": found})
                supplied = case.get("applicable_conforming_limit")
                if supplied is not None and _dec(supplied) != _dec(found["value"]):
                    missing.append({"field": "applicable_conforming_limit", "reason": "supplied limit conflicts with the released county and unit limit"})
                    limit, limit_source = None, "missing"
                else:
                    limit, limit_source = _dec(found["value"]), "released_county"
            elif case.get("property_state_fips") is not None or case.get("property_county_fips") is not None:
                missing.append({"field": "applicable_conforming_limit", "reason": "the supplied county identity has no unique released limit"})
                limit, limit_source = None, "missing"
            elif case.get("applicable_conforming_limit") is not None:
                missing.append({"field": "applicable_conforming_limit", "reason": "a supplied limit requires a matching released county and unit record"})
                limit, limit_source = None, "missing"
            elif baseline and _dec(case["principal_obligation"]) <= _dec(baseline["value"]):
                limit, limit_source = _dec(baseline["value"]), "released_baseline"
            else:
                missing.append({"field": "applicable_conforming_limit", "reason": "verified county and unit limit is required"})
                limit, limit_source = None, "missing"
        else:
            limit, limit_source = None, "n/a"
    else:
        limit, limit_source = _limit(case, pack, rate_set, facts, missing) if lien == "first" else (None, "n/a")
    if not usable or limit_source == "missing":
        rules.append(rule("HPML-SPREAD", "unable_to_determine", "regulatory",
                          "The comparison of the APR with the APOR cannot be made: a necessary fact or its source is not recorded or cannot be used."))
        # Duties are read only to find a recorded failure; without one the record keeps no duty line.
        scratch_facts, scratch_missing = [], []
        duties = _obligations(case, lien, scratch_facts, scratch_missing, current)
        if any(r["outcome"] == "not_satisfied" for r in duties):
            facts.extend(scratch_facts)
            missing.extend(scratch_missing)
            rules.extend(duties)
            return done("Unable To Determine", duties)
        return done("Unable To Determine")
    apr, apor, apor_ref = _dec(case["apr"]), _dec(case["apor"]), case["apor_reference"]
    facts.extend([{"field": "apr", "value": case["apr"]}, {"field": "apor", "value": case["apor"]},
                  {"field": "apor_reference", "value": apor_ref}, {"field": "lien_position", "value": lien},
                  {"field": "principal_obligation", "value": case["principal_obligation"]}])

    if lien == "first":
        jumbo = _dec(case["principal_obligation"]) > limit
        key, label = ("first_lien_jumbo_spread", "first lien above the Freddie Mac limit") if jumbo else ("first_lien_conforming_spread", "first lien within the Freddie Mac limit")
    else:
        key, label = "subordinate_lien_spread", "subordinate lien"
    required = _dec(threshold[key])
    spread = apr - apor
    is_hpml = spread >= required
    rules.append(rule("HPML-SPREAD", "applies" if is_hpml else "does_not_apply", "regulatory",
                      f"APR minus APOR is {spread} points; {label} threshold is {required} or more.",
                      value=str(spread), threshold=str(required), operator="gte"))
    classification = "HPML" if is_hpml else "Not HPML"
    obligations = _obligations(case, lien, facts, missing, current) if is_hpml else []
    rules.extend(obligations)
    return done(classification, obligations, hpml_evaluation={
        "apr": str(apr), "apor": str(apor), "spread": str(spread), "threshold": str(required), "threshold_basis": label,
        "conforming_limit": str(limit) if limit is not None else None, "conforming_limit_source": limit_source,
        "apor_reference": apor_ref,
    })
