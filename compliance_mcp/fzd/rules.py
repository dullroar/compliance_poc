"""Deterministic flood-insurance evaluator (FCA, 12 CFR part 614 subpart S).

The specification is specs/regimes/fzd.md. The requirement ID there is the rule ID here.
Never makes a flood-zone determination: `sfha.in_sfha` is a supplied fact from the standard FEMA form.
From supplied facts it decides:
  * use, retention and timing of the standard flood hazard determination (614.4940);
  * whether the loan is a "designated loan" (building or mobile home in an SFHA where insurance is
    available, 614.4925) and so whether flood insurance is required (614.4930);
  * the required amount: lesser of outstanding principal and the maximum available coverage (614.4930(a)) for the
    building and for personal property that secures the loan, acceptable policy types (614.4930(c)), and
    coverage in force at the transaction;
  * the notice of special flood hazards for each loan with property in an SFHA: six content elements, borrower
    before completion (or a retained seller or lessor assurance), servicer, records retained (614.4955);
  * escrow of premiums with its exceptions, and the escrow notice (614.4935);
  * force placement after a lapse or shortfall: notify, then purchase if not cured in 45 days (614.4945(a)).
"Reasonable time" for the notice is the pack value `notice_days_before_transaction` (mark P): fewer days
before the transaction is Review Required (an interpretation, flagged for compliance review).
"""
from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any

from compliance_common.decision import base_record, finalize, rule
from compliance_common.pack import EvaluatorValidationError, Pack, as_date, load_pack, threshold_record, validate_instance

EVALUATOR_VERSION = "0.11.0"
PACK_DIR = Path(__file__).resolve().parent / "pack"
NOTICE_ITEMS = {
    "warning": "the FEMA-approved warning",
    "purchase_requirement_description": "a description of the purchase requirement",
    "nfip_private_availability": "the statement that coverage is available from NFIP-participating insurers or the NFIP",
    "same_coverage_private_statement": "the statement that equivalent private coverage may be available",
    "compare_policies_statement": "the statements to compare policies and to direct inquiries to an insurance agent",
    "disaster_relief_statement": "the statement on Federal disaster relief",
}
ESCROW_EXCEPTION_PURPOSES = {"business", "commercial", "agricultural"}


def _pack() -> Pack:
    return load_pack("fzd", PACK_DIR, ("thresholds", "authorities"))


def validate_fzd_rule_pack() -> None:
    _pack()


def validate_fzd_decision_record(record: dict[str, Any]) -> None:
    validate_instance(record, _pack().decision_schema, "FZD decision record")


def _need(missing: list, field: str, reason: str) -> None:
    """Record a missing fact one time."""
    if all(item["field"] != field for item in missing):
        missing.append({"field": field, "reason": reason})


def _determination(case: dict[str, Any], transaction, rules: list, missing: list) -> tuple[str, bool]:
    """Return the verdict ('ok', 'defective' or 'unknown') and whether the SFHA status is usable.

    The SFHA status is usable when `completed` and `standard_form_used` are both true. A form that is not
    retained, or has a late or absent date, fails FZD-DETERMINATION only.
    """
    det = case.get("determination") or {}
    keys = ("completed", "standard_form_used", "retained")
    unknown = [k for k in keys if det.get(k) is None] + ([] if det.get("date") else ["date"])
    for k in unknown:
        _need(missing, f"determination.{k}", "needed to test the standard flood hazard determination (614.4940)")
    problems = [k for k in keys if det.get(k) is False]
    when = as_date(det["date"], "determination.date") if det.get("date") else None
    if when and when > transaction:
        problems.append("dated after the transaction")
    usable = det.get("completed") is True and det.get("standard_form_used") is True
    if problems:
        rules.append(rule("FZD-DETERMINATION", "not_satisfied", "regulatory",
                          "The standard flood hazard determination is recorded as deficient: " + ", ".join(p.replace("_", " ") for p in problems) + "."))
        return "defective", usable
    if unknown:
        rules.append(rule("FZD-DETERMINATION", "unable_to_determine", "regulatory", "These facts of the standard flood hazard determination are not recorded: " + ", ".join(unknown) + "."))
        return "unknown", usable
    rules.append(rule("FZD-DETERMINATION", "satisfied", "regulatory", f"A completed standard form is dated {det['date']}, not after the transaction date {transaction}, and is retained."))
    return "ok", usable


def _private_and_mutual_aid(ins: dict[str, Any], problems: list, unknown: list) -> None:
    """The conditions on a policy that is not an NFIP policy and does not meet the private flood insurance definition."""
    def status(field: str, text: str) -> None:
        if ins.get(field) is False:
            problems.append(text)
        elif ins.get(field) is None:
            unknown.append(f"insurance.{field}")

    if ins["type"] == "private_discretionary":
        if not ins.get("discretionary_sufficiency_documented"):
            problems.append("no written sufficiency conclusion is recorded for the private policy")
        status("insurer_approved", "the insurer is recorded as not licensed, approved or a surplus lines insurer")
        if not ins.get("condo_master_policy"):
            status("loss_payees_include_mortgagor_and_mortgagee", "the mortgagor and the mortgagee are recorded as not both loss payees")
    if ins["type"] == "mutual_aid":
        if not ins.get("mutual_aid_fca_determination"):
            problems.append("no FCA determination that the mutual aid plan qualifies is recorded")
        status("loss_payees_include_mortgagor_and_mortgagee", "the mortgagor and the mortgagee are recorded as not both loss payees")
        if not ins.get("mutual_aid_sufficiency_documented"):
            problems.append("no written sufficiency conclusion is recorded for the mutual aid plan")


def _exemption(case: dict[str, Any]) -> str | None:
    """Return 'state_owned' or 'small_loan' when 614.4932(a) or (b) applies, 'unknown' when (b) cannot be tested, else None.

    An absent state-owned fact is no exemption (the more restrictive reading).
    """
    if (case.get("collateral") or {}).get("state_owned_self_insured") is True:
        return "state_owned"
    term = case.get("term_months")
    if term is None or term > 12:
        return None
    original = case.get("original_principal_balance")
    if original is None:
        return "unknown"
    return "small_loan" if Decimal(str(original)) <= Decimal("5000") else None


def _insurance(case: dict[str, Any], transaction, rules: list, missing: list, ev: dict) -> str:
    """Add the FZD-INSURANCE result and return its outcome (the escrow association exception uses it)."""
    ins = case.get("insurance") or {}
    balance, cap, coverage = case.get("loan_balance"), ins.get("max_available_coverage"), ins.get("coverage_amount")
    exemption = _exemption(case)
    if exemption in ("state_owned", "small_loan"):
        text = ("The property is recorded as State-owned and self-insured." if exemption == "state_owned"
                else "The original principal balance is 5000 or less and the term is 12 months or less.")
        rules.append(rule("FZD-INSURANCE", "does_not_apply", "regulatory", text))
        return "does_not_apply"
    if exemption == "unknown":
        _need(missing, "original_principal_balance", "needed to test the exemption of a loan with a term of 12 months or less (614.4932(b))")
    if ins.get("type") in (None, "none") or ins.get("in_force") is False:
        if ins.get("type") is None:
            _need(missing, "insurance.type", "needed to test the flood insurance of a designated loan (614.4930(a))")
        if exemption == "unknown":
            rules.append(rule("FZD-INSURANCE", "unable_to_determine", "regulatory", "No flood insurance policy is recorded, and the original principal balance for the small loan exemption is not recorded."))
            return "unable_to_determine"
        rules.append(rule("FZD-INSURANCE", "not_satisfied", "regulatory", "No flood insurance policy is recorded as in force on this designated loan."))
        return "not_satisfied"
    personal = (case.get("collateral") or {}).get("personal_property")
    start, end = ins.get("effective_date"), ins.get("expiration_date")
    needed = [("loan_balance", balance), ("insurance.max_available_coverage", cap), ("insurance.coverage_amount", coverage),
              ("insurance.effective_date", start), ("insurance.expiration_date", end), ("collateral.personal_property", personal)]
    if personal:
        needed += [(f"insurance.{k}", ins.get(k)) for k in ("personal_property_coverage_amount", "personal_property_max_available_coverage")]
    unknown = [k for k, v in needed if v is None]
    problems: list[str] = []
    amounts: dict[str, Any] = {}

    def amount() -> None:
        """One required amount: the lesser of the balance and the sum of the maximum limits. The two covers together must reach it."""
        pp_cover, pp_cap = ins.get("personal_property_coverage_amount"), ins.get("personal_property_max_available_coverage")
        if balance is None or cap is None or coverage is None or (personal and (pp_cover is None or pp_cap is None)):
            return
        maximum = Decimal(str(cap)) + (Decimal(str(pp_cap)) if personal else Decimal(0))
        found = Decimal(str(coverage)) + (Decimal(str(pp_cover)) if personal else Decimal(0))
        required = min(Decimal(str(balance)), maximum)
        ev["required_coverage"], ev["coverage_amount"] = str(required), str(found)
        amounts.update(value=str(found), threshold=str(required), operator="gte")
        if found < required:
            problems.append(f"coverage {found} is below the required {required} (lesser of principal {balance} and maximum available {maximum})")
        if personal:
            ev["personal_property_coverage_amount"] = str(Decimal(str(pp_cover)))
            for label, have in (("building", coverage), ("personal property", pp_cover)):
                if Decimal(str(have)) <= 0:
                    problems.append(f"the {label} has no flood insurance cover")

    amount()
    if start is not None and end is not None and not as_date(start, "effective_date") <= transaction <= as_date(end, "expiration_date"):
        problems.append("the policy term does not cover the transaction date")
    _private_and_mutual_aid(ins, problems, unknown)
    for field in unknown:
        _need(missing, field, "needed to test the flood insurance amount, term and policy conditions (614.4930)")
    if problems and exemption == "unknown":
        outcome, text = "unable_to_determine", "A condition of coverage is not met, and the original principal balance for the small loan exemption is not recorded."
    elif problems:
        joined = "; ".join(problems)
        outcome, text = "not_satisfied", joined[:1].upper() + joined[1:] + "."
    elif unknown:
        outcome, text = "unable_to_determine", "These facts of the flood insurance are not recorded: " + ", ".join(unknown) + "."
    else:
        outcome, text = "satisfied", f"Recorded coverage of {amounts['value']} meets the amount of {amounts['threshold']} that the balance and the maximum available coverage give."
    rules.append(rule("FZD-INSURANCE", outcome, "regulatory", text, **amounts))
    return outcome


def _notice(case: dict[str, Any], transaction, t: dict[str, Any], rules: list, missing: list) -> None:
    n = case.get("notice") or {}
    available = (case.get("sfha") or {}).get("flood_insurance_available")
    # Element (b)(3) is due "where applicable": only where flood insurance is available (614.4955(b)(3)).
    items = {k: v for k, v in NOTICE_ITEMS.items() if not (k == "nfip_private_availability" and available is False)}
    minimum_days = int(t["notice_days_before_transaction"])
    assurance = n.get("seller_assurance") or {}
    # A retained written assurance from the seller or lessor replaces only the notice to the borrower (614.4955(e)).
    own = as_date(n["borrower_date"], "notice.borrower_date") if n.get("borrower_date") else None
    provided = as_date(assurance["provided_date"], "notice.seller_assurance.provided_date") if assurance.get("provided_date") else None
    dates = [d for d in (own, provided if assurance.get("retained") is True else None) if d]
    if not dates:
        if provided and assurance.get("retained") is not True:
            text = ("The seller or lessor assurance is recorded as not retained, and no notice date of the institution is recorded."
                    if assurance.get("retained") is False
                    else "The seller or lessor assurance is recorded, but its retention is not, and no notice date of the institution is recorded.")
            _need(missing, "notice.borrower_date", "a notice of special flood hazards is required whenever the collateral is in an SFHA (614.4955(a)); its date is not recorded")
            if assurance.get("retained") is None:
                _need(missing, "notice.seller_assurance.retained", "a seller or lessor assurance counts only if its record is retained (614.4955(e))")
        else:
            text = "No date is recorded for the notice to the borrower on collateral in a special flood hazard area."
            _need(missing, "notice.borrower_date", "a notice of special flood hazards is required whenever the collateral is in an SFHA (614.4955(a)); its date is not recorded")
        rules.append(rule("FZD-NOTICE", "unable_to_determine", "regulatory", text))
        return
    sent = min(dates)
    contents = n.get("contents") or {}
    problems = [f"the notice lacks {items[k]}" for k in items if contents.get(k) is False]
    unknown = [f"notice.contents.{k}" for k in items if contents.get(k) is None]
    if sent > transaction:
        problems.append("the notice is dated after the transaction date")
    own_servicer = n.get("institution_is_servicer")
    if own_servicer is not True and n.get("servicer_date") is None:
        # An institution that services the loan itself needs no servicer date (a reading of the specification, 614.4925 definition of Servicer).
        unknown.append("notice.servicer_date")
        unknown.append("notice.institution_is_servicer")
    # With a retained assurance and no notice of the institution, the assurance is the record for the borrower side (614.4955(d), (e)).
    receipts = [("servicer", "notice.servicer_receipt_retained")]
    if own is not None:
        receipts.insert(0, ("borrower", "notice.borrower_receipt_retained"))
    for who, field in receipts:
        value = n.get(field.split(".", 1)[1])
        if value is False:
            problems.append(f"the record of receipt by the {who} is recorded as not retained")
        elif value is None:
            unknown.append(field)
    for field in unknown:
        _need(missing, field, "needed to test the notice of special flood hazards (614.4955)")
    if problems:
        joined = "; ".join(problems)
        outcome, text = "not_satisfied", joined[:1].upper() + joined[1:] + "."
    elif unknown:
        outcome, text = "unable_to_determine", "These facts of the notice are not recorded: " + ", ".join(unknown) + "."
    else:
        by = "the seller or lessor assurance" if own is None or (provided and provided < own) else "the notice to the borrower"
        days = (transaction - sent).days
        text = f"Provided {sent} by {by}, {days} days before the transaction on {transaction}; the pack value is {minimum_days} days."
        outcome = "review_required" if days < minimum_days else "satisfied"
    rules.append(rule("FZD-NOTICE", outcome, "regulatory", text))


def _servicer_identity(case: dict[str, Any], rules: list, missing: list) -> None:
    """The notice to FEMA of the identity of the servicer is due for each loan with property in an SFHA (614.4960(a))."""
    given = (case.get("fema_servicer_notice") or {}).get("given")
    ins = case.get("insurance") or {}
    if (case.get("notice") or {}).get("institution_is_servicer") is True and ins.get("type") == "nfip" and ins.get("in_force") is True:
        # The purchase of an NFIP policy is the notice to FEMA when the institution services the loan (a reading of 614.4960(a)).
        rules.append(rule("FZD-SERVICER-IDENTITY", "satisfied", "regulatory",
                          "The institution services the loan itself and an NFIP policy is in force; the policy is the notice to FEMA."))
        return
    if given is None:
        _need(missing, "fema_servicer_notice.given", "needed to test the notice to FEMA of the identity of the servicer (614.4960(a))")
        rules.append(rule("FZD-SERVICER-IDENTITY", "unable_to_determine", "regulatory",
                          "No record shows whether the institution notified FEMA in writing of the identity of the servicer."))
    elif given:
        rules.append(rule("FZD-SERVICER-IDENTITY", "satisfied", "regulatory",
                          "The institution is recorded as having notified FEMA or its designee in writing of the identity of the servicer."))
    else:
        rules.append(rule("FZD-SERVICER-IDENTITY", "not_satisfied", "regulatory",
                          "The institution is recorded as not having notified FEMA or its designee in writing of the identity of the servicer."))


def _escrow_scope(case: dict[str, Any], transaction, t: dict[str, Any]) -> bool | None:
    """True if the escrow rules reach this collateral and date, False if not, None if the residential status is not recorded."""
    coll = case.get("collateral") or {}
    if transaction < as_date(t["escrow_effective_date"], "escrow_effective_date"):
        return False
    if coll.get("structure") == "mobile_home":
        return True
    return coll.get("residential")


def _escrow(case: dict[str, Any], transaction, t: dict[str, Any], insurance: str, rules: list, missing: list) -> None:
    esc, ins = case.get("escrow") or {}, case.get("insurance") or {}
    scope = _escrow_scope(case, transaction, t)
    if scope is False:
        rules.append(rule("FZD-ESCROW", "does_not_apply", "regulatory", f"The transaction date {transaction} is before {t['escrow_effective_date']}, or the collateral is not residential improved real estate or a mobile home."))
        return
    if insurance == "does_not_apply":
        rules.append(rule("FZD-ESCROW", "does_not_apply", "regulatory", "The flood insurance rule does not apply to this loan, so no premium is escrowed."))
        return
    reasons = []
    if case.get("credit_purpose") in ESCROW_EXCEPTION_PURPOSES:
        reasons.append("business, commercial or agricultural purpose")
    if case.get("lien_position") == "subordinate" and case.get("senior_lien_flood_insured"):
        reasons.append("subordinate lien with the senior lien flood-insured")
    if ins.get("condo_master_policy") and insurance == "satisfied":
        reasons.append("association policy paid as a common expense")
    if case.get("heloc"):
        reasons.append("home equity line of credit")
    if case.get("nonperforming_90_days"):
        reasons.append("nonperforming loan")
    if case.get("term_months") is not None and case["term_months"] <= 12:
        reasons.append("term of 12 months or less")
    if esc.get("small_lender_exception"):
        reasons.append("small lender exception")
    if reasons:
        rules.append(rule("FZD-ESCROW", "does_not_apply", "regulatory", "The record shows an escrow exception: " + "; ".join(reasons) + "."))
        return
    open_points = []
    if scope is None:
        _need(missing, "collateral.residential", "needed to know whether the building is residential improved real estate (614.4935(a)(1))")
        open_points.append("the residential status of the building is not recorded")
    if case.get("credit_purpose") is None:
        _need(missing, "credit_purpose", "needed to test the business/commercial/agricultural escrow exception (614.4935(a)(2)(i))")
        open_points.append("the credit purpose is not recorded")
    if ins.get("condo_master_policy") and insurance == "unable_to_determine":
        open_points.append("the association policy cannot be tested against the flood insurance rule")
    if open_points:
        rules.append(rule("FZD-ESCROW", "unable_to_determine", "regulatory", "Whether escrow is required cannot be decided: " + "; ".join(open_points) + "."))
        return
    escrowed = esc.get("escrowed")
    if escrowed is None:
        _need(missing, "escrow.escrowed", "needed to test 614.4935(a)(1)")
    if escrowed is False:
        # An exception fact that is not recorded never makes the outcome not_satisfied (614.4935(a)(2)).
        absent = []
        if case.get("term_months") is None:
            absent.append(("term_months", "needed to test the exception for a term of 12 months or less (614.4935(a)(2)(vi))"))
        if case.get("lien_position") is None:
            absent.append(("lien_position", "needed to test the exception for a subordinate lien (614.4935(a)(2)(ii))"))
        elif case["lien_position"] == "subordinate" and case.get("senior_lien_flood_insured") is None:
            absent.append(("senior_lien_flood_insured", "needed to test the exception for a subordinate lien (614.4935(a)(2)(ii))"))
        if absent:
            for field, reason in absent:
                _need(missing, field, reason)
            rules.append(rule("FZD-ESCROW", "unable_to_determine", "regulatory",
                              "Escrow is recorded as not set up, and these exception facts are not recorded: " + ", ".join(f for f, _ in absent) + "."))
            return
    outcome, text = (("unable_to_determine", "Whether premiums and fees are escrowed is not recorded, and no escrow exception is recorded.") if escrowed is None
                     else ("satisfied", "Premiums and fees are recorded as escrowed, and no escrow exception is recorded.") if escrowed
                     else ("not_satisfied", "Escrow is recorded as not set up, and no escrow exception is recorded."))
    rules.append(rule("FZD-ESCROW", outcome, "regulatory", text))


def _escrow_notice(case: dict[str, Any], transaction, t: dict[str, Any], rules: list, missing: list) -> None:
    esc = case.get("escrow") or {}
    scope = _escrow_scope(case, transaction, t)
    if scope is False or esc.get("small_lender_exception"):
        rules.append(rule("FZD-ESCROW-NOTICE", "does_not_apply", "regulatory",
                          "The collateral or the transaction date is outside the escrow rule, or the small lender exception is recorded."))
        return
    if scope is None:
        _need(missing, "collateral.residential", "needed to know whether the building is residential improved real estate (614.4935(a)(1))")
        rules.append(rule("FZD-ESCROW-NOTICE", "unable_to_determine", "regulatory", "The residential status of the building is not recorded."))
        return
    given = esc.get("notice_given_with_flood_notice")
    if given is None:
        _need(missing, "escrow.notice_given_with_flood_notice", "needed to test the escrow notice (614.4935(b))")
        outcome, text = "unable_to_determine", "No record shows whether the escrow notice was given with the notice of special flood hazards."
    elif given:
        outcome, text = "satisfied", "The escrow notice is recorded as given with the notice of special flood hazards."
    else:
        outcome, text = "not_satisfied", "The escrow notice is recorded as not given with the notice of special flood hazards."
    rules.append(rule("FZD-ESCROW-NOTICE", outcome, "regulatory", text))


def _monitoring(case: dict[str, Any], t: dict[str, Any], insurance: str, rules: list, missing: list) -> None:
    m = case.get("monitoring") or {}
    if insurance == "does_not_apply":
        rules.append(rule("FZD-FORCE-PLACEMENT", "does_not_apply", "regulatory", "The flood insurance rule does not apply to this loan, so no insurance is force-placed."))
        return
    if not m.get("lapse_or_shortfall_detected"):
        rules.append(rule("FZD-FORCE-PLACEMENT", "does_not_apply", "regulatory", "No lapse or coverage shortfall is recorded."))
        return
    if not m.get("borrower_notified_date") or not m.get("review_date"):
        _need(missing, "monitoring.borrower_notified_date / review_date", "needed to test force placement (614.4945(a))")
        rules.append(rule("FZD-FORCE-PLACEMENT", "unable_to_determine", "regulatory", "A lapse or shortfall is recorded, but the date of the borrower notification or the review date is not recorded."))
        return
    notified, review = as_date(m["borrower_notified_date"], "borrower_notified_date"), as_date(m["review_date"], "review_date")
    days = int(t["force_placement_days"])
    due = notified + timedelta(days=days)
    placed = as_date(m["force_placed_date"], "force_placed_date") if m.get("force_placed_date") else None
    if placed and placed < notified:
        # A purchase cannot follow a notification that came later. A reviewer decides if the record is wrong (a reading of the specification).
        rules.append(rule("FZD-FORCE-PLACEMENT", "review_required", "regulatory",
                          f"Insurance is recorded as force-placed {placed}, before the borrower notification {notified}; a reviewer checks the dates."))
    elif m.get("coverage_restored_date") and as_date(m["coverage_restored_date"], "coverage_restored_date") <= due:
        rules.append(rule("FZD-FORCE-PLACEMENT", "satisfied", "regulatory",
                          f"Coverage was restored {m['coverage_restored_date']}, within {days} days of the borrower notification {notified}."))
    elif review <= due:
        rules.append(rule("FZD-FORCE-PLACEMENT", "satisfied", "regulatory", f"Borrower notified {notified}; the {days}-day period runs to {due} and has not ended at review {review}."))
    elif placed:
        rules.append(rule("FZD-FORCE-PLACEMENT", "satisfied", "regulatory", f"Insurance was force-placed {placed}; the {days}-day period from the notification {notified} ended {due}."))
    else:
        rules.append(rule("FZD-FORCE-PLACEMENT", "not_satisfied", "regulatory", f"The {days}-day period from the notification {notified} ended {due}; no cure and no force-placed coverage is recorded.",
                          value=review.isoformat(), threshold=due.isoformat(), operator="lte"))


def evaluate_fzd(case: dict[str, Any]) -> dict[str, Any]:
    """Evaluate a canonical flood case without network or model calls."""
    if not isinstance(case, dict):
        raise EvaluatorValidationError("FZD input must be an object")
    pack = _pack()
    validate_instance(case, pack.input_schema, "canonical FZD input")
    t = pack.files["thresholds"]
    transaction = as_date(case["transaction_date"], "transaction_date")
    base = base_record("fzd", EVALUATOR_VERSION, pack, case, transaction)
    facts, missing, rules = base["facts_used"], base["missing_facts"], base["rule_results"]
    ev: dict[str, Any] = {"transaction_type": case["transaction_type"]}
    base["threshold_record"] = threshold_record(pack.files["thresholds"], transaction)
    if base["threshold_record"] is None:
        # The pinned text applies only from the start date of the pack record. An earlier date is not judged.
        _need(missing, "transaction_date", "the pinned text of the flood insurance rules applies from the start date of the pack record")
        rules.append(rule("FZD-APPLICABILITY", "unable_to_determine", "regulatory",
                          f"The transaction date {transaction} is before {t['records'][0]['effective_start']}, the start date of the pinned text."))
        base["fzd_evaluation"] = ev
        finalize(base, "Unable To Determine", "Unable To Determine", "Unable To Determine")
        validate_instance(base, pack.decision_schema, "FZD decision record")
        return base

    def done(classification: str, status: str, result: str) -> dict[str, Any]:
        base["fzd_evaluation"] = ev
        finalize(base, classification, status, result)
        validate_instance(base, pack.decision_schema, "FZD decision record")
        return base

    def undetermined() -> dict[str, Any]:
        # Only a duty that exists with the SFHA status (the notices) stays a violation when the designation cannot be decided (S-1).
        broken = any(r["outcome"] == "not_satisfied" and r["rule_id"] in ("FZD-NOTICE", "FZD-SERVICER-IDENTITY") for r in rules)
        if broken:
            return done("Unable To Determine", "Unable To Determine", "Non-Compliant")
        failed = any(r["outcome"] == "not_satisfied" for r in rules)
        return done("Unable To Determine", "Unable To Determine", "Potential Issue" if failed else "Unable To Determine")

    structure = (case.get("collateral") or {}).get("structure")
    if structure is None:
        _need(missing, "collateral.structure", "needed to know whether a building or mobile home secures the loan")
        rules.append(rule("FZD-APPLICABILITY", "unable_to_determine", "regulatory", "Whether a building or mobile home secures the loan is not recorded."))
        return done("Unable To Determine", "Unable To Determine", "Unable To Determine")
    if structure == "none":
        rules.append(rule("FZD-APPLICABILITY", "does_not_apply", "regulatory", "No building or mobile home is recorded as security for the loan, so it is not a designated loan."))
        return done("Flood Insurance Not Required", "Determined", "Not Applicable")

    verdict, usable = _determination(case, transaction, rules, missing)
    sfha = case.get("sfha") or {}
    in_sfha, available = sfha.get("in_sfha"), sfha.get("flood_insurance_available")

    def notice_if_due() -> None:
        # The notice is due for each loan with property in an SFHA, also when the designation is open (614.4955(a)).
        if in_sfha:
            _notice(case, transaction, t, rules, missing)
            _servicer_identity(case, rules, missing)

    form = case.get("determination") or {}
    if not usable and (form.get("completed") is False or form.get("standard_form_used") is False):
        rules.append(rule("FZD-APPLICABILITY", "review_required", "regulatory", "SFHA status cannot be relied on because the determination is deficient."))
        notice_if_due()
        return done("Potential Flood Compliance Issue", "Review Required", "Non-Compliant")
    if not usable or in_sfha is None:
        if in_sfha is None:
            _need(missing, "sfha.in_sfha", "SFHA status from the standard determination form is required")
        rules.append(rule("FZD-APPLICABILITY", "unable_to_determine", "regulatory", "The determination or SFHA status is not available, so flood requirements cannot be decided."))
        notice_if_due()
        return undetermined()
    facts.append({"field": "sfha.in_sfha", "value": in_sfha})
    if not in_sfha:
        rules.append(rule("FZD-APPLICABILITY", "does_not_apply", "regulatory", "The collateral is not in a special flood hazard area; flood insurance and the SFHA notice are not required."))
        return done("Flood Insurance Not Required", "Determined", "Not Applicable")

    designated = available is True
    if available is None:
        _need(missing, "sfha.flood_insurance_available", "insurance must be available under the 1968 Act for a designated loan (614.4925)")
    rules.append(rule("FZD-APPLICABILITY", "applies" if designated else ("does_not_apply" if available is False else "unable_to_determine"), "regulatory",
                      "A building or mobile home is in a special flood hazard area where flood insurance is available: a designated loan." if designated else
                      "The collateral is in a special flood hazard area, but flood insurance is recorded as not available, so this is not a designated loan." if available is False
                      else "Whether insurance is available under the 1968 Act is not recorded."))
    notice_if_due()
    if available is None:
        return undetermined()
    if designated:
        insurance = _insurance(case, transaction, rules, missing, ev)
        _escrow(case, transaction, t, insurance, rules, missing)
        _escrow_notice(case, transaction, t, rules, missing)
        _monitoring(case, t, insurance, rules, missing)
    outcomes = {r["outcome"] for r in rules}
    result = "Non-Compliant" if "not_satisfied" in outcomes else ("Potential Issue" if outcomes & {"unable_to_determine", "review_required"} else "Compliant")
    classification = "Flood Insurance Required" if designated else "Flood Insurance Not Required"
    return done(classification, "Determined", result)
