"""Deterministic TRID evaluator (12 CFR 1026.19(e) Loan Estimate, (f) Closing Disclosure).

It follows the regime specification `specs/regimes/trid.md`. Each rule ID is a requirement ID of that file.

Checks, from supplied dates, amounts and recorded facts only:
  the application window of the pack; scope (closed-end consumer credit secured by real property or a cooperative
  unit, other than a reverse mortgage); the Loan Estimate within 3 creditor business days of application and no later
  than the 7th specific business day before consummation; the Closing Disclosure received no later than 3 specific
  business days before consummation (consummation for a timeshare); a new 3-day wait after APR / product /
  prepayment-penalty changes; and good-faith limits (zero, 10% aggregate) with the 60-day refund cure.
A fact that is not recorded is never compliance. Not evaluated (see `specs/regimes/issues/trid.md`): revised-LE timing
under (e)(4), content accuracy of the forms and settlement-service-provider lists.
"""
from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from itertools import product
from pathlib import Path
from typing import Any, Callable

from compliance_common.calendar import add_business_days, creditor_business_day, holidays, specific_business_day, subtract_business_days
from compliance_common.decision import base_record, finalize, rule
from compliance_common.pack import EvaluatorValidationError, Pack, as_date, load_pack, threshold_record, validate_instance

EVALUATOR_VERSION = "0.2.9"
_SCOPE_FALSE = {
    "closed_end": "the credit is not closed-end",
    "secured_by_real_property_or_cooperative_unit": "the credit is not secured by real property or a cooperative unit",
    "not_reverse_mortgage": "the credit is a reverse mortgage",
    "not_partial_exemption_1026_3h": "the case records a partial exemption",
    "consumer_purpose": "the credit is not for a consumer purpose",
    "consumer_natural_person": "the borrower is not a natural person",
}
_SCOPE_UNRECORDED = {"consumer_purpose": "the credit purpose", "consumer_natural_person": "whether the borrower is a natural person"}
PACK_DIR = Path(__file__).resolve().parent / "pack"
_SETTLEMENT_CHANGE = "changed_circumstance_settlement"
_VALID_REVISION_REASONS = {
    _SETTLEMENT_CHANGE, "changed_circumstance_eligibility", "consumer_requested",
    "interest_rate_dependent", "expiration", "construction_delayed_settlement",
}
# Above this number of charges with unrecorded group facts, the evaluator does not try each assignment.
_MAX_UNCONFIRMED = 12


def _pack() -> Pack:
    return load_pack("trid", PACK_DIR, ("thresholds", "calendar", "authorities"))


def validate_trid_rule_pack() -> None:
    _pack()


def validate_trid_decision_record(record: dict[str, Any]) -> None:
    validate_instance(record, _pack().decision_schema, "TRID decision record")


def _dec(value: Any) -> Decimal:
    return Decimal(str(value))


class _Ctx:
    def __init__(self, case: dict[str, Any], pack: Pack, threshold: dict[str, Any],
                 precise_calendar: Callable[[date], bool] | None = None) -> None:
        self.case, self.t = case, threshold
        self.consummation = as_date(case["consummation_date"], "consummation_date")
        self.timeshare = bool(case.get("timeshare"))
        self.specific = precise_calendar or specific_business_day(pack.files["calendar"]["holidays"])
        self.open_days_supplied = bool(case.get("creditor_open_days"))
        self.open_days = case.get("creditor_open_days") or threshold["default_creditor_open_days"]
        closed = [as_date(d, "creditor_closed_dates") for d in case.get("creditor_closed_dates", [])]
        self.creditor = creditor_business_day(self.open_days, closed)
        # Closed dates that are not recorded: the pack holidays are tried as closed dates (1026.2(a)(6)).
        self.closed_recorded = case.get("creditor_closed_dates") is not None
        self.holiday_rules = pack.files["calendar"]["holidays"]
        self.creditor_without_holidays = lambda day: self.creditor(day) and day not in holidays(day.year, self.holiday_rules)

    def receipt(self, disclosure: dict[str, Any]) -> date:
        delivered = as_date(disclosure["delivery_date"], "delivery_date")
        if disclosure["delivery_method"] == "in_person":
            return delivered
        presumed = add_business_days(delivered, self.t["not_in_person_receipt_business_days"], self.specific)
        # A recorded receipt date with documented evidence replaces the presumption when it is earlier.
        if disclosure.get("receipt_evidence_documented") is True and disclosure.get("receipt_date"):
            recorded = as_date(disclosure["receipt_date"], "receipt_date")
            if delivered <= recorded < presumed:
                return recorded
        return presumed

    def waived(self, disclosure: dict[str, Any]) -> bool:
        """A waiver counts only if the consumer received the disclosure on or before consummation."""
        return bool(disclosure.get("waiver_documented")) and self.receipt(disclosure) <= self.consummation

    def waiting_limit(self) -> date:
        return subtract_business_days(self.consummation, self.t["cd_business_days_before_consummation"], self.specific)


_WAIVER = ("the case records a written waiver statement for a bona fide personal financial emergency; "
           "the evaluator does not test its content")
_NEW_WAIT_UNKNOWN = "the record does not show whether a change needs a new waiting period"
_BUSINESS_DAYS_BEFORE = "3 specific business days before consummation"
_TIMESHARE_NO_7DAY = "The transaction is a timeshare; the seven-business-day wait does not apply."


def _timing_rule(rule_id: str, ok: bool, message: str, **extra: Any) -> dict[str, Any]:
    return rule(rule_id, "satisfied" if ok else "not_satisfied", "regulatory", message, **extra)


def _receipt_text(label: str, disclosure: dict[str, Any], receipt: date) -> str:
    """The delivery date and method of a disclosure, and the date on which the consumer is considered to have received it."""
    delivered, method = disclosure["delivery_date"], disclosure["delivery_method"]
    if method == "in_person":
        return f"{label} delivered in person {delivered}"
    documented = disclosure.get("receipt_evidence_documented") is True and disclosure.get("receipt_date") == receipt.isoformat()
    return f"{label} delivered {delivered} by {method.replace('_', ' ')}, {'received' if documented else 'considered received'} {receipt.isoformat()}"


def _receipt_rule(ctx: _Ctx, rule_id: str, label: str, disclosure: dict[str, Any], limit: date, limit_words: str,
                  facts: list, ev: dict) -> dict[str, Any]:
    receipt = ctx.receipt(disclosure)
    ev[f"{rule_id}_receipt_date"], ev[f"{rule_id}_deadline"] = receipt.isoformat(), limit.isoformat()
    facts.append({"field": label, "value": disclosure})
    return _timing_rule(rule_id, receipt <= limit,
                        f"{_receipt_text(label, disclosure, receipt)}; the limit is {limit.isoformat()} ({limit_words}).",
                        value=receipt.isoformat(), threshold=limit.isoformat(), operator="lte")


def _loan_estimate(ctx: _Ctx, application: date, rules: list, facts: list, missing: list, ev: dict) -> None:
    le = ctx.case.get("loan_estimate")
    if le is None:
        missing.append({"field": "loan_estimate", "reason": "Loan Estimate delivery date and method are required"})
        rules.append(rule("TRID-LE-3DAY", "unable_to_determine", "regulatory", "No Loan Estimate delivery is recorded."))
        if ctx.timeshare:
            rules.append(rule("TRID-LE-7DAY", "does_not_apply", "regulatory", _TIMESHARE_NO_7DAY))
        else:
            rules.append(rule("TRID-LE-7DAY", "unable_to_determine", "regulatory", "No Loan Estimate delivery is recorded."))
        return
    facts.append({"field": "loan_estimate", "value": le})
    delivered = as_date(le["delivery_date"], "loan_estimate.delivery_date")
    d3 = add_business_days(application, ctx.t["le_business_days_after_application"], ctx.creditor)
    d3_closed = add_business_days(application, ctx.t["le_business_days_after_application"], ctx.creditor_without_holidays)
    d7 = subtract_business_days(ctx.consummation, ctx.t["le_business_days_before_consummation"], ctx.specific)
    ev["loan_estimate"] = {"delivered": delivered.isoformat(), "three_day_deadline": d3.isoformat(), "seven_day_deadline": d7.isoformat(),
                           "presumed_receipt": ctx.receipt(le).isoformat()}
    if delivered < application:
        reason = (f"Loan Estimate delivery date {delivered.isoformat()} is before the application date {application.isoformat()}; "
                  "the evidence conflicts.")
        missing.append({"field": "loan_estimate.delivery_date", "reason": "conflicting evidence: the Loan Estimate is dated before the application; confirm both dates"})
        rules.append(rule("TRID-LE-3DAY", "unable_to_determine", "regulatory", reason))
        if ctx.timeshare:
            rules.append(rule("TRID-LE-7DAY", "does_not_apply", "regulatory", _TIMESHARE_NO_7DAY))
        else:
            rules.append(rule("TRID-LE-7DAY", "unable_to_determine", "regulatory", reason))
        return
    if not ctx.closed_recorded and (delivered <= d3) != (delivered <= d3_closed):
        ev["loan_estimate"]["three_day_deadline_if_holidays_closed"] = d3_closed.isoformat()
        missing.append({"field": "creditor_closed_dates", "reason": "a legal public holiday is inside the three creditor business days; record the dates on which the offices were closed (1026.2(a)(6))"})
        rules.append(rule("TRID-LE-3DAY", "unable_to_determine", "regulatory",
                          f"Loan Estimate delivered {delivered.isoformat()}; the limit is {d3.isoformat()} if the creditor was open on holidays, "
                          f"{d3_closed.isoformat()} if closed; the closed dates are not recorded."))
    else:
        rules.append(_timing_rule("TRID-LE-3DAY", delivered <= d3,
                                  f"Loan Estimate delivered {delivered.isoformat()}; the limit is {d3.isoformat()} (3rd creditor business day after the application).",
                                  value=delivered.isoformat(), threshold=d3.isoformat(), operator="lte"))
    if ctx.timeshare:
        rules.append(rule("TRID-LE-7DAY", "does_not_apply", "regulatory", _TIMESHARE_NO_7DAY))
    elif ctx.waived(le):
        rules.append(rule("TRID-LE-7DAY", "does_not_apply", "regulatory", f"Loan Estimate: {_WAIVER}."))
    else:
        rules.append(_timing_rule("TRID-LE-7DAY", delivered <= d7,
                                  f"Loan Estimate delivered {delivered.isoformat()}; the limit is {d7.isoformat()} (7th specific business day before consummation).",
                                  value=delivered.isoformat(), threshold=d7.isoformat(), operator="lte"))


def _closing_disclosure(ctx: _Ctx, rules: list, facts: list, missing: list, ev: dict) -> None:
    cd = ctx.case.get("closing_disclosure")
    if cd is None:
        missing.append({"field": "closing_disclosure", "reason": "Closing Disclosure delivery date and method are required"})
        rules.append(rule("TRID-CD-3DAY", "unable_to_determine", "regulatory", "No Closing Disclosure delivery is recorded."))
    elif ctx.timeshare:
        rules.append(_receipt_rule(ctx, "TRID-CD-3DAY", "Closing Disclosure", cd, ctx.consummation,
                                   "consummation of a timeshare", facts, ev))
    elif ctx.waived(cd):
        facts.append({"field": "Closing Disclosure", "value": cd})
        rules.append(rule("TRID-CD-3DAY", "does_not_apply", "regulatory", f"Closing Disclosure: {_WAIVER}."))
    else:
        rules.append(_receipt_rule(ctx, "TRID-CD-3DAY", "Closing Disclosure", cd, ctx.waiting_limit(),
                                   _BUSINESS_DAYS_BEFORE, facts, ev))


_OUTCOME_ORDER = ("not_satisfied", "unable_to_determine", "satisfied", "does_not_apply")


def _worst(results: list[dict[str, Any]]) -> dict[str, Any]:
    return min(results, key=lambda r: _OUTCOME_ORDER.index(r["outcome"]))


def _entry_name(number: int, entry: dict[str, Any]) -> str:
    return f"Corrected Closing Disclosure {number}"


def _corrected_disclosure(ctx: _Ctx, rules: list, facts: list, missing: list, ev: dict) -> None:
    """TRID-CD-REVISED-3DAY and TRID-CD-CORRECTED: one result per rule, the worst outcome of the entries."""
    top = ctx.case.get("cd_changes_requiring_new_waiting_period")  # None: not recorded. Empty: no change occurred.
    entries = list(ctx.case.get("corrected_closing_disclosures") or [])
    single = ctx.case.get("revised_closing_disclosure")
    if single is not None:
        # The one-entry form corrects each change of the case list.
        entries.append(dict(single) if top is None else dict(single, changes=list(top)))
    if top:
        facts.append({"field": "cd_changes_requiring_new_waiting_period", "value": top})
    limit = ctx.waiting_limit()
    three, plain, detail = [], [], []
    for number, entry in enumerate(entries, 1):
        changes = entry.get("changes")
        name = _entry_name(number, entry)
        receipt = ctx.receipt(entry)
        facts.append({"field": f"corrected_closing_disclosure_{number}", "value": entry})
        detail.append({"entry": number, "receipt_date": receipt.isoformat(), "three_day_deadline": limit.isoformat(),
                       "consummation_deadline": ctx.consummation.isoformat()})
        # Kinds: "corrects" a recorded change; "unknown" when the changes are not recorded; "none" when it corrects no change.
        if changes:
            kind = "corrects"
        elif changes is None:
            kind = "corrects" if top else ("none" if top == [] else "unknown")
        else:
            kind = "none"
        if kind in ("corrects", "unknown"):
            if kind == "corrects" and ctx.waived(entry):
                three.append(rule("TRID-CD-REVISED-3DAY", "does_not_apply", "regulatory",
                                  f"{name}: {_WAIVER}."))
            elif kind == "unknown" and receipt > limit:
                missing.append({"field": "cd_changes_requiring_new_waiting_period", "reason": "record each change that needs a new waiting period, or an empty list when none occurred"})
                three.append(rule("TRID-CD-REVISED-3DAY", "unable_to_determine", "regulatory",
                                  f"{_receipt_text(name, entry, receipt)}; {_NEW_WAIT_UNKNOWN}."))
            else:
                three.append(_timing_rule("TRID-CD-REVISED-3DAY", receipt <= limit,
                                          f"{_receipt_text(name, entry, receipt)}; the limit is {limit.isoformat()} ({_BUSINESS_DAYS_BEFORE}).",
                                          value=receipt.isoformat(), threshold=limit.isoformat(), operator="lte"))
        if kind in ("none", "unknown"):
            plain.append(_timing_rule("TRID-CD-CORRECTED", receipt <= ctx.consummation,
                                      f"{_receipt_text(name, entry, receipt)}; the limit is consummation on {ctx.consummation.isoformat()}.",
                                      value=receipt.isoformat(), threshold=ctx.consummation.isoformat(), operator="lte"))
    if entries:
        ev["corrected_closing_disclosures"] = detail
        first = detail[0]
        ev["TRID-CD-REVISED-3DAY_receipt_date"], ev["TRID-CD-REVISED-3DAY_deadline"] = first["receipt_date"], first["three_day_deadline"]
    # A recorded change that no entry corrects. An entry with unrecorded changes is taken to correct each recorded change.
    covered = {c for e in entries for c in (e.get("changes") or [])}
    if top:
        uncovered = [] if any(e.get("changes") is None for e in entries) else [c for c in top if c not in covered]
        if uncovered:
            missing.append({"field": "corrected_closing_disclosures", "reason": f"changes {uncovered} require corrected disclosures and a new 3-business-day wait"})
            three.append(rule("TRID-CD-REVISED-3DAY", "unable_to_determine", "regulatory",
                              f"A change that needs a new waiting period is recorded ({', '.join(uncovered)}) and no corrected Closing Disclosure covers it."))
    elif top is None and not three:
        missing.append({"field": "cd_changes_requiring_new_waiting_period", "reason": "record each change that needs a new waiting period, or an empty list when none occurred"})
        three.append(rule("TRID-CD-REVISED-3DAY", "unable_to_determine", "regulatory", "The record does not show whether a change needs a new waiting period."))
    for results in (three, plain):
        if results:
            rules.append(_worst(results))


def _group(charge: dict[str, Any]) -> str:
    """The good faith group of a charge: zero, ten, unlimited, or unconfirmed when the facts do not show it."""
    if charge["category"] == "no_tolerance_bona_fide":
        return "unlimited"
    if charge["category"] == "zero_tolerance" and charge.get("recording_fee") is True:
        return "unconfirmed"  # conflicting evidence: a recording fee is in the ten percent group
    if charge["category"] == "zero_tolerance":
        return "zero"
    if charge.get("recording_fee") is True:
        return "ten"
    affiliate, shop = charge.get("paid_to_creditor_or_affiliate"), charge.get("consumer_permitted_to_shop")
    if affiliate is True or shop is False:
        return "zero"
    return "ten" if affiliate is False and shop is True else "unconfirmed"


def _documented_revision(charge: dict[str, Any]) -> bool:
    return (charge.get("revised_amount") is not None and charge.get("revision_reason") in _VALID_REVISION_REASONS
            and charge.get("revision_documented") is True)


def _service_unrecorded(charge: dict[str, Any]) -> bool:
    """A charge whose service may not have been performed: no fact is recorded and the actual amount is 0."""
    return charge.get("service_performed") is None and _dec(charge["actual_amount"]) == 0


def _lender_credit_shortfall(credits: dict[str, Any] | None) -> tuple[Decimal, list[str]]:
    """The shortfall of the lender credits that the consumer received (comments 19(e)(3)(i)-5 and -6).

    A shortfall is an increased charge with zero tolerance. A documented revision lowers the baseline to the smaller total.
    After a rate lock (reason `interest_rate_dependent`) the revised total replaces the disclosed total.
    """
    if not credits:
        return Decimal(0), []
    baseline, notes = _dec(credits["disclosed_total"]), []
    revised = credits.get("revised_total")
    if revised is not None:
        reason = credits.get("revision_reason")
        if reason == "interest_rate_dependent":
            baseline = _dec(revised)
        elif reason in _VALID_REVISION_REASONS and credits.get("revision_documented") is True:
            baseline = min(baseline, _dec(revised))
        else:
            notes.append("lender credits: revised total ignored (no documented permitted reason, 1026.19(e)(3)(iv))")
    return max(Decimal(0), baseline - _dec(credits["actual_total"])), notes


def _bona_fide_check(charge: dict[str, Any]) -> tuple[Decimal, list[str]]:
    """The excess of a charge of 1026.19(e)(3)(iii) and its unrecorded facts (comment 19(e)(3)(iii)-4)."""
    best, bona = charge.get("estimate_best_information"), charge.get("bona_fide")
    bona_needed = charge.get("paid_to_creditor_or_affiliate") is not False
    unrecorded = [name for name, value, needed in (("estimate_best_information", best, True), ("bona_fide", bona, bona_needed))
                  if needed and value is None]
    failed = best is False or (bona_needed and bona is False)
    excess = max(Decimal(0), _dec(charge["actual_amount"]) - _dec(charge["disclosed_amount"])) if failed else Decimal(0)
    return excess, unrecorded


def _lower_revision_open(charge: dict[str, Any]) -> bool:
    """A revised amount below the disclosed amount with no recorded reason: it is not known which baseline applies."""
    revised = charge.get("revised_amount")
    return revised is not None and charge.get("revision_reason") is None and _dec(revised) < _dec(charge["disclosed_amount"])


def _excess(charges: list[dict[str, Any]], groups: list[str], fraction: Decimal,
            not_performed: frozenset[int] = frozenset(), extra_zero: Decimal = Decimal(0),
            lower_used: frozenset[int] = frozenset()) -> dict[str, Any]:
    """The excess over the good faith limits for one assignment of each charge to a group.

    A ten percent charge for a service that was not performed leaves the disclosed total (comment 19(e)(3)(ii)-5).
    It is not performed when `service_performed` is false, or when its index is in `not_performed`.
    The creditor may use a revised amount; it does not have to (comment 19(e)(3)(iv)-1). A documented revision gives the
    larger of the disclosed and the revised amount. After a rate lock the revised amount replaces the disclosed amount.
    A lower revised amount with no recorded reason is used only when its index is in `lower_used`.
    """
    ten = [c for c, g in zip(charges, groups) if g == "ten"]
    increase = sum((_dec(c["revised_amount"]) - _dec(c["disclosed_amount"]) for c in ten
                    if _documented_revision(c) and c["revision_reason"] == _SETTLEMENT_CHANGE), Decimal(0))
    settlement_counts = increase > sum((_dec(c["disclosed_amount"]) for c in ten), Decimal(0)) * fraction
    zero_excess = extra_zero
    ten_disclosed = ten_revised = ten_actual = Decimal(0)
    notes: list[str] = []
    unused: list[str] = []  # the charges whose revised amount is not the baseline
    for index, (charge, group) in enumerate(zip(charges, groups)):
        disclosed = _dec(charge["disclosed_amount"])
        revised_baseline = disclosed  # the baseline when the revision counts
        revised = charge.get("revised_amount")
        if revised is not None:
            lower = _dec(revised) < disclosed
            if charge.get("revision_reason") == "interest_rate_dependent":
                revised_baseline = _dec(revised)  # rate lock: the revised amount replaces the disclosed amount
            elif _lower_revision_open(charge):
                if index in lower_used:
                    revised_baseline = _dec(revised)
                else:
                    notes.append(f"{charge['id']}: revised amount {revised} ignored (below the disclosed amount, no recorded reason, 1026.19(e)(3)(iv))")
                    unused.append(charge["id"])
            elif not _documented_revision(charge):
                notes.append(f"{charge['id']}: revised amount ignored (no documented permitted reason, 1026.19(e)(3)(iv))")
                unused.append(charge["id"])
            elif group == "ten" and charge["revision_reason"] == _SETTLEMENT_CHANGE and not settlement_counts:
                notes.append(f"{charge['id']}: revised amount ignored (the changed circumstance does not increase the ten percent total by more than 10 percent, 1026.19(e)(3)(iv)(A))")
                unused.append(charge["id"])
            elif group == "zero":
                revised_baseline = max(disclosed, _dec(revised))
                if lower:
                    unused.append(charge["id"])
                    notes.append(f"{charge['id']}: revised amount {revised} not used (below the disclosed amount {disclosed}; the creditor does not have to use it, comment 19(e)(3)(iv)-1)")
            else:
                revised_baseline = _dec(revised)
        actual = _dec(charge["actual_amount"])
        if group == "zero":
            zero_excess += max(Decimal(0), actual - revised_baseline)
        elif group == "ten":
            if charge.get("service_performed") is False or index in not_performed:
                notes.append(f"{charge['id']}: estimate left out of the ten percent total (service not performed, comment 19(e)(3)(ii)-5)")
            else:
                ten_disclosed += revised_baseline if charge.get("revision_reason") == "interest_rate_dependent" and revised is not None else disclosed
                ten_revised += revised_baseline
            ten_actual += actual
    ten_base = max(ten_disclosed, ten_revised)
    if ten_base == ten_disclosed and ten_revised < ten_disclosed:
        notes.append(f"ten percent group: the revised total {ten_revised} is below the disclosed total {ten_disclosed} and is not used (comment 19(e)(3)(iv)-1)")
    allowed = ten_base * (1 + fraction)
    ten_excess = max(Decimal(0), ten_actual - allowed)
    return {"zero_tolerance_excess": zero_excess, "ten_percent_baseline": ten_base, "ten_percent_allowed": allowed,
            "ten_percent_actual": ten_actual, "ten_percent_excess": ten_excess, "total_excess": zero_excess + ten_excess,
            "notes": notes, "unused_revised": unused}


def _cure(total: Decimal, refund: dict[str, Any] | None, due: date) -> str:
    if total == 0:
        return "satisfied"
    if not refund or _dec(refund["amount"]) < total or as_date(refund["date"], "tolerance_refund.date") > due:
        return "not_satisfied"
    disclosed = refund.get("corrected_disclosure_delivery_date")
    if disclosed is None:
        return "unable_to_determine"
    return "satisfied" if as_date(disclosed, "tolerance_refund.corrected_disclosure_delivery_date") <= due else "not_satisfied"


def _cure_failed_on_record(refund: dict[str, Any] | None, due: date) -> bool:
    """The record shows a refund date or a corrected-disclosure date after day 60 (1026.19(f)(2)(v))."""
    if not refund:
        return False
    if as_date(refund["date"], "tolerance_refund.date") > due:
        return True
    disclosed = refund.get("corrected_disclosure_delivery_date")
    return disclosed is not None and as_date(disclosed, "tolerance_refund.corrected_disclosure_delivery_date") > due


_MESSAGE_WORDS = 25


def _with_tails(message: str, *tails: str) -> str:
    """Add each tail sentence part that keeps the message within the word limit of the message form."""
    for tail in tails:
        if tail and len((message + " " + tail).split()) <= _MESSAGE_WORDS:
            message = f"{message.rstrip('.')}; {tail[0].lower()}{tail[1:]}"
    return message


def _cure_message(total: Decimal, refund: dict[str, Any] | None, due: date) -> str:
    """What the record shows about the cure of an excess: one message for each state of the cure."""
    head = f"Charges exceed their good faith limits by {total}"
    if not refund:
        return f"{head}; no refund is recorded; day 60 after consummation is {due.isoformat()}."
    amount, paid = refund["amount"], refund["date"]
    if _dec(amount) < total:
        return f"{head}; the refund of {amount} dated {paid} is lower than the excess; day 60 is {due.isoformat()}."
    if as_date(paid, "tolerance_refund.date") > due:
        return f"{head}; the refund of {amount} is dated {paid}, after day 60 ({due.isoformat()})."
    disclosed = refund.get("corrected_disclosure_delivery_date")
    if disclosed is None:
        return f"Excess of {total} was refunded {paid}; the delivery of the corrected Closing Disclosure is not recorded; day 60 is {due.isoformat()}."
    if as_date(disclosed, "tolerance_refund.corrected_disclosure_delivery_date") > due:
        return f"{head}; the refund is dated {paid}, but the corrected Closing Disclosure is dated {disclosed}, after day 60 ({due.isoformat()})."
    return f"Excess of {total} was refunded {paid} and the corrected Closing Disclosure was delivered {disclosed}, by day 60 ({due.isoformat()})."


def _range_text(scenarios: list[dict[str, Any]], exhaustive: bool) -> str:
    low = min(s["total_excess"] for s in scenarios)
    high = max(s["total_excess"] for s in scenarios)
    return f"the excess ranges from {low} to {high}" if exhaustive else f"the excess is at least {high}"


def _tolerance(ctx: _Ctx, rules: list, facts: list, missing: list, ev: dict) -> bool:
    """Evaluate good-faith tolerances. Returns True when an uncured excess exists."""
    charges = ctx.case.get("charges")
    if not charges:
        missing.append({"field": "charges", "reason": "charge-level disclosed and actual amounts are required for the tolerance test"})
        rules.append(rule("TRID-TOLERANCE", "unable_to_determine", "regulatory", "No charges are recorded, so the good faith limits are not tested."))
        return False
    groups = [_group(c) for c in charges]
    shortfall, credit_notes = _lender_credit_shortfall(ctx.case.get("lender_credits"))
    bona_excess, bona_unrecorded = Decimal(0), []
    for charge in charges:
        if charge["category"] == "no_tolerance_bona_fide":
            excess, unrecorded = _bona_fide_check(charge)
            bona_excess += excess
            bona_unrecorded += [f"{charge['id']}.{name}" for name in unrecorded]
    conflicting = [c["id"] for c in charges if c["category"] == "zero_tolerance" and c.get("recording_fee") is True]
    unconfirmed = [i for i, g in enumerate(groups) if g == "unconfirmed"]
    # A charge of the ten percent group, or of a group not confirmed, with no recorded service fact and an actual amount of 0.
    service_open = [i for i, c in enumerate(charges) if groups[i] in ("ten", "unconfirmed") and _service_unrecorded(c)]
    # A revised amount below the disclosed amount with no recorded reason: both baselines are tried.
    lower_open = [i for i, c in enumerate(charges) if groups[i] != "unlimited" and _lower_revision_open(c)]
    exhaustive = len(unconfirmed) + len(service_open) + len(lower_open) <= _MAX_UNCONFIRMED
    scenarios = []
    keys = []
    if exhaustive:
        picks = product(product(("ten", "zero"), repeat=len(unconfirmed)), product((False, True), repeat=len(service_open)),
                        product((False, True), repeat=len(lower_open)))
    else:
        picks = [(("ten",) * len(unconfirmed), (False,) * len(service_open), (False,) * len(lower_open))]
    for group_choice, service_choice, lower_choice in picks:
        assigned = list(groups)
        for index, group in zip(unconfirmed, group_choice):
            assigned[index] = group
        skipped = frozenset(i for i, not_done in zip(service_open, service_choice) if not_done)
        lower_used = frozenset(i for i, used in zip(lower_open, lower_choice) if used)
        scenarios.append(_excess(charges, assigned, _dec(ctx.t["ten_percent_tolerance"]), skipped, shortfall + bona_excess, lower_used))
        keys.append((group_choice, service_choice, lower_choice))
    due = ctx.consummation + timedelta(days=ctx.t["refund_calendar_days_after_consummation"])
    refund = ctx.case.get("tolerance_refund")
    states = {_cure(s["total_excess"], refund, due) for s in scenarios}
    worst = max(scenarios, key=lambda s: s["total_excess"])
    total = worst["total_excess"]
    worst["notes"] = worst["notes"] + credit_notes
    unused = list(worst.pop("unused_revised"))
    untested = [c["id"] for c, g in zip(charges, groups) if g == "unlimited"]
    ev["tolerance"] = {k: v if k == "notes" else str(v) for k, v in worst.items()} | {"cure_due_by": due.isoformat()}
    ev["tolerance"]["charges_not_tested"], ev["tolerance"]["revised_amounts_not_used"] = untested, unused
    tails = (f"Not tested against a limit: {', '.join(untested)}." if untested else "",
             f"Revised amounts not used: {', '.join(unused)}." if unused else "")
    if ctx.case.get("lender_credits"):
        ev["tolerance"]["lender_credit_shortfall"] = str(shortfall)
    facts.append({"field": "charges", "value": len(charges)})
    if refund:
        facts.append({"field": "tolerance_refund", "value": refund})
    undecided = len(states) > 1 or (not exhaustive and states == {"satisfied"})
    # A fact matters when the cure state changes with that fact while the other two facts stay the same.
    varies: list[dict[Any, set[str]]] = [{}, {}, {}]
    for key, scenario in zip(keys, scenarios):
        state = _cure(scenario["total_excess"], refund, due)
        for position in range(3):
            others = tuple(key[p] for p in range(3) if p != position)
            varies[position].setdefault(others, set()).add(state)
    group_matters, service_matters, lower_matters = (
        not exhaustive and bool(open_list) or any(len(v) > 1 for v in table.values())
        for open_list, table in zip((unconfirmed, service_open, lower_open), varies))
    outcome = "unable_to_determine" if undecided else states.pop()
    if undecided:
        group_matters = group_matters or not (service_matters or lower_matters)
        if group_matters:
            missing.append({"field": "charges.group_facts", "reason": "record whether each ten percent charge is a recording fee, is paid to the creditor or an affiliate, and whether the consumer is permitted to shop"})
        if service_matters:
            missing.append({"field": "service_performed", "reason": "record whether the service of each ten percent charge with an actual amount of 0 was performed (comment 19(e)(3)(ii)-5)"})
        if lower_matters:
            missing.append({"field": "revision_reason", "reason": "record the reason of each revised amount that is below the disclosed amount; after a rate lock (interest_rate_dependent) the revised amount is the baseline (comment 19(e)(3)(iv)(D)-1)"})
        spread = _range_text(scenarios, exhaustive)
        if group_matters:
            message = f"The record does not show the good faith group of a ten percent charge; {spread}."
        elif service_matters:
            message = f"The record does not show that a service with an actual amount of 0 was performed; {spread}."
        else:
            message = f"A revised amount below the disclosed amount has no recorded reason; {spread}."
        message = _with_tails(message, *tails)
    else:
        base_message = "No charge exceeds its good faith limit." if outcome == "satisfied" and total == 0 else _cure_message(total, refund, due)
        credit_tail = "Lender credits are untested; no totals are recorded." if outcome == "satisfied" and not ctx.case.get("lender_credits") else ""
        message = _with_tails(base_message, credit_tail, *tails)
    if conflicting:
        missing.append({"field": "charges.recording_fee", "reason": f"conflicting evidence: {', '.join(conflicting)} is a recording fee (ten percent group, 1026.19(e)(3)(ii)) with the category zero_tolerance; confirm the category"})
    if bona_unrecorded:
        missing.append({"field": "charges.bona_fide_facts", "reason": f"record the facts of 1026.19(e)(3)(iii) for each charge of the category no_tolerance_bona_fide: {', '.join(bona_unrecorded)} (comment 19(e)(3)(iii)-4)"})
    if outcome == "satisfied" and (conflicting or bona_unrecorded):
        outcome = "unable_to_determine"
        if conflicting:
            message = f"Conflicting evidence: {', '.join(conflicting)} is a recording fee but has the category zero_tolerance."
        else:
            message = f"The bona fide estimate facts of these charges are not recorded: {', '.join(bona_unrecorded)}."
    if refund and total and _cure(total, refund, due) == "unable_to_determine":
        missing.append({"field": "tolerance_refund.corrected_disclosure_delivery_date", "reason": "corrected disclosures that show the refund are due within 60 days of consummation"})
    extra = {} if outcome == "unable_to_determine" else {"value": str(total), "threshold": "0", "operator": "lte"}
    rules.append(rule("TRID-TOLERANCE", outcome, "regulatory", message, **extra))
    return outcome == "not_satisfied"


def evaluate_trid(case: dict[str, Any]) -> dict[str, Any]:
    """Evaluate a canonical TRID case without network or model calls."""
    return _evaluate_trid(case)


def _evaluate_trid(case, precise_calendar=None, calendar_record=None, current_tolerance=None):
    if not isinstance(case, dict):
        raise EvaluatorValidationError("TRID input must be an object")
    pack = _pack()
    validate_instance(case, pack.input_schema, "canonical TRID input")
    application = as_date(case["application_received_date"], "application_received_date")
    consummation = as_date(case["consummation_date"], "consummation_date")
    if consummation < application:
        raise EvaluatorValidationError("consummation_date precedes application_received_date")
    base = base_record("trid", EVALUATOR_VERSION, pack, case, application)
    facts, missing, rules = base["facts_used"], base["missing_facts"], base["rule_results"]
    threshold = threshold_record(pack.files["thresholds"], application)
    if threshold is not None and current_tolerance is not None:
        threshold = {**threshold, "ten_percent_tolerance": current_tolerance}
    base["threshold_record"] = threshold
    ev: dict[str, Any] = {}

    def done(classification: str, status: str, result: str) -> dict[str, Any]:
        base["trid_evaluation"] = ev
        finalize(base, classification, status, result)
        validate_instance(base, pack.decision_schema, "TRID decision record")
        return base

    if threshold is None:
        period = ("before 2015-10-03" if application < date(2015, 10, 3) else "from 2015-10-03 to 2018-09-30")
        missing.append({"field": "application_received_date", "reason": "application is before the window of the rule pack, which starts on 2018-10-01"})
        rules.append(rule("TRID-APPLICATION-WINDOW", "unable_to_determine", "regulatory",
                          f"The application date {application.isoformat()} is {period}; the pack window starts on 2018-10-01."))
        return done("Unable To Determine", "Unable To Determine", "Unable To Determine")

    purpose = case.get("consumer_purpose")
    natural = case.get("consumer_natural_person")
    exempt = case.get("partial_exemption_1026_3h") is True
    scope = {"closed_end": case["closed_end"], "secured_by_real_property_or_cooperative_unit": case["secured_by_real_property_or_cooperative_unit"],
             "not_reverse_mortgage": not case.get("reverse_mortgage", False), "not_partial_exemption_1026_3h": not exempt}
    if purpose is not None:
        scope["consumer_purpose"] = purpose
    if natural is not None:
        scope["consumer_natural_person"] = natural
    facts.extend({"field": k, "value": v} for k, v in scope.items())
    if not all(scope.values()):
        false_facts = "; ".join(_SCOPE_FALSE[k] for k, v in scope.items() if not v)
        rules.append(rule("TRID-SCOPE", "does_not_apply", "regulatory", f"The record shows that {false_facts}."))
        return done("Not Covered", "Determined", "Not Applicable")
    unrecorded = [name for name, value in (("consumer_purpose", purpose), ("consumer_natural_person", natural)) if value is None]
    if unrecorded:
        reasons = {"consumer_purpose": "consumer credit is credit primarily for personal, family or household purposes (1026.2(a)(12), 1026.3(a)(1))",
                   "consumer_natural_person": "the credit must be extended to a natural person (1026.2(a)(11), 1026.3(a)(2))"}
        for name in unrecorded:
            missing.append({"field": name, "reason": reasons[name]})
        shown = " or ".join(_SCOPE_UNRECORDED[k] for k in unrecorded)
        rules.append(rule("TRID-SCOPE", "unable_to_determine", "regulatory",
                          f"The record does not show {shown}; the other rules are decided as for a covered transaction."))
    else:
        rules.append(rule("TRID-SCOPE", "applies", "regulatory",
                          "The record shows closed-end credit to a natural person for a consumer purpose, secured by real property or a cooperative unit."))

    ctx = _Ctx(case, pack, threshold, precise_calendar)
    if ctx.timeshare:
        facts.append({"field": "timeshare", "value": True})
    holiday_note = ("the recorded closed dates are not open days" if ctx.closed_recorded else
                    "legal public holidays count as open days, as no closed dates are recorded")
    if ctx.open_days_supplied:
        rules.append(rule("TRID-CREDITOR-OPEN-DAYS", "does_not_apply", "institution_policy",
                          f"The case open days are {', '.join(ctx.open_days)}; {holiday_note}."))
    else:
        facts.append({"field": "creditor_open_days", "value": ctx.open_days, "source": "pack default (institution policy)"})
        rules.append(rule("TRID-CREDITOR-OPEN-DAYS", "applies", "institution_policy",
                          f"The pack default open days are {', '.join(ctx.open_days)}; {holiday_note}."))
    if any(case.get(k) is not None for k in ("loan_estimate", "closing_disclosure", "revised_closing_disclosure", "corrected_closing_disclosures")):
        holiday_source = "pack" if precise_calendar is None else "verified release"
        rules.append(rule("TRID-HOLIDAY-CALENDAR", "applies", "institution_policy",
                          f"Legal public holidays come from the {holiday_source} calendar, each on its calendar date."))

    _loan_estimate(ctx, application, rules, facts, missing, ev)
    _closing_disclosure(ctx, rules, facts, missing, ev)
    _corrected_disclosure(ctx, rules, facts, missing, ev)
    uncured = _tolerance(ctx, rules, facts, missing, ev)
    if calendar_record is not None:
        bundle, source, used_rows = calendar_record
        if used_rows:
            facts.append({"field": source, "value": sorted(set(used_rows.values())), "source": bundle})

    outcomes = {r["rule_id"]: r["outcome"] for r in rules}
    timing_failed = any(v == "not_satisfied" for k, v in outcomes.items() if k != "TRID-TOLERANCE")
    if timing_failed:
        result = "Non-Compliant"
    elif uncured:
        review = case.get("review_date")
        due = date.fromisoformat(ev["tolerance"]["cure_due_by"])
        if _cure_failed_on_record(case.get("tolerance_refund"), due) or (review and as_date(review, "review_date") > due):
            result = "Non-Compliant"
        else:
            result = "Potential Issue"
            if not review:
                missing.append({"field": "review_date", "reason": "the date of the review shows whether day 60 after consummation has passed; record it to settle the result of an uncured excess"})
    elif "unable_to_determine" in outcomes.values():
        result = "Potential Issue"
    else:
        result = "Compliant"
    if unrecorded:
        if result == "Non-Compliant":
            # Suite convention S-1: a recorded failure with coverage not determined is a Potential Issue.
            return done("Unable To Determine", "Unable To Determine", "Potential Issue")
        return done("Review Required", "Review Required", result)
    return done("TRID Covered", "Determined", result)


def evaluate_trid_march_fixture(case, request):
    """Opt the bounded paired diagnostic into the release's legal-holiday rows."""
    from .precise_calendar import SETTING, released_calendar

    bundle = request["bundle_digest"]
    predicate, used_rows = released_calendar(bundle)
    return _evaluate_trid(case, predicate, (bundle, SETTING, used_rows))
