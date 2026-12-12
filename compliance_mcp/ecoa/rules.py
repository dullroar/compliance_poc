"""Deterministic ECOA / Regulation B (12 CFR part 1002) evaluator.

It follows the regime specification `specs/regimes/ecoa.md`. Each rule ID is a requirement ID of that file.

Covers the mechanical rules:
  * the outcome class of the credit decision and whether it is adverse action (1002.2(c));
  * notification timing (1002.9(a)(1), (c): 30 days / 90 days after a counteroffer);
  * adverse-action notice content and the "specific reasons" standard (1002.9(a)(2), (b));
  * incompleteness-notice content (1002.9(c)(2)); notice to the primary applicant (1002.9(f));
  * marital-status inquiry limits (1002.5(d)(1)), spousal signature (1002.7(d)(1)),
    age and public-assistance use (1002.6(b)(2)).
Monitoring-information collection (1002.13) is the VMI evaluator's scope. Whether discrimination
occurred is never decided; "reasonable time" standards for large business credit are Review Required.
"""
from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path
from typing import Any

from compliance_common.decision import base_record, finalize, rule
from compliance_common.pack import EvaluatorValidationError, Pack, as_date, load_pack, validate_instance

EVALUATOR_VERSION = "0.2.1"
PACK_DIR = Path(__file__).resolve().parent / "pack"
CONTENT_ITEMS = {
    "action_statement": "a statement of the action taken",
    "creditor_name_address": "the creditor's name and address",
    "ecoa_notice": "the ECOA notice (1002.9(b)(1))",
    "agency_name_address": "the name and address of the Federal agency that administers compliance",
    "reasons_or_right_disclosure": "either a statement of specific reasons or the right-to-reasons disclosure",
}
INCOMPLETENESS_ITEMS = {
    "specifies_info_needed": "specify the information needed",
    "reasonable_period_designated": "designate a reasonable period",
    "warns_no_further_consideration": "state that failure to respond ends consideration",
}
CLASSIFICATION = {
    "approved_as_requested": "No Adverse Action", "not_adverse_law_prohibits": "No Adverse Action",
    "not_adverse_product_not_offered": "No Adverse Action", "denied": "Adverse Action Notice Required",
    "existing_account_adverse": "Adverse Action Notice Required", "counteroffer": "Counteroffer",
    "withdrawn_by_applicant": "Withdrawal", "closed_incomplete": "Incomplete Application Procedure",
}


def _pack() -> Pack:
    return load_pack("ecoa", PACK_DIR, ("thresholds", "authorities"))


def validate_ecoa_rule_pack() -> None:
    _pack()


def validate_ecoa_decision_record(record: dict[str, Any]) -> None:
    validate_instance(record, _pack().decision_schema, "ECOA decision record")


def _d(case: dict[str, Any], key: str) -> date | None:
    value = case.get(key)
    return as_date(value, key) if value else None


def _large_business(case: dict[str, Any]) -> bool:
    return bool(case.get("business_credit") and case.get("business_revenue_over_1m"))


def _small_volume(case: dict[str, Any], t: dict[str, Any]) -> bool:
    volume = case.get("creditor_applications_prior_year")
    return volume is not None and volume <= t["small_volume_creditor_max_applications"]


def _deadline_rule(rule_id: str, label: str, notice_date: date | None, start: date | None, days: int, cite: str,
                   missing: list, field: str, *, not_sent: bool = False, review: date | None = None) -> dict[str, Any]:
    """Test one notification period. `not_sent` means that the case records that no notice was sent."""
    deadline = start + timedelta(days=days) if start else None
    if not_sent and deadline and review and review > deadline:
        return rule(rule_id, "not_satisfied", "regulatory",
                    f"{label}: no notice was sent and the deadline {deadline} ({days} days after {start}) has passed ({cite}).",
                    value=None, threshold=deadline.isoformat(), operator="lte")
    if not_sent and deadline:
        when = f"the review date {review} is not after it" if review else "no review date is recorded"
        missing.append({"field": "review_date" if review is None else field,
                        "reason": f"the {days}-day period is open or its end cannot be compared with the review date; a notice that is not sent is a failure only after its period ends ({cite})"})
        return rule(rule_id, "unable_to_determine", "regulatory",
                    f"{label}: no notice sent yet; the last day is {deadline} ({days} days after {start}) and {when} ({cite}).",
                    value=None, threshold=deadline.isoformat(), operator="lte")
    if notice_date is None or deadline is None:
        if not_sent and review is None:
            field = f"{field} / review_date"
        missing.append({"field": field, "reason": f"needed to test the {days}-day notification deadline ({cite})"})
        return rule(rule_id, "unable_to_determine", "regulatory", f"{label}: the notice date or the start date is missing, so the {days}-day deadline cannot be tested.")
    ok = notice_date <= deadline
    return rule(rule_id, "satisfied" if ok else "not_satisfied", "regulatory",
                f"{label}: notified {notice_date}; deadline {deadline} ({days} days after {start}) ({cite}).",
                value=notice_date.isoformat(), threshold=deadline.isoformat(), operator="lte")


def _timing(case: dict[str, Any], decision: str, adverse: bool, t: dict[str, Any], missing: list) -> list[dict[str, Any]]:
    # A decision that needs no notification comes first, also for large business credit.
    if decision == "withdrawn_by_applicant":
        return [rule("ECOA-NOTICE-TIMING", "does_not_apply", "regulatory", "Withdrawal by the applicant is not an action requiring notification.")]
    if decision in ("not_adverse_law_prohibits", "not_adverse_product_not_offered"):
        return [rule("ECOA-NOTICE-TIMING", "does_not_apply", "regulatory", "The refusal is excluded from adverse action (1002.2(c)(2)(iv)/(v)).")]
    if _large_business(case):
        return [rule("ECOA-NOTICE-TIMING", "review_required", "regulatory",
                     "Business credit to a business with gross revenues over $1 million: notice is due within a reasonable time (1002.9(a)(3)(ii)); a reviewer must judge it.")]
    notice = case.get("notice") or {}
    notice_date = _d(notice, "date") if notice.get("sent") else None
    not_sent = notice.get("sent") is False
    received, complete, review = _d(case, "application_received_date"), _d(case, "application_complete_date"), _d(case, "review_date")
    days = t["notification_days"]
    if decision == "closed_incomplete":
        inc = case.get("incompleteness_notice") or {}
        candidates = [d for d in (notice_date, _d(inc, "date") if inc.get("sent") else None) if d]
        return [_deadline_rule("ECOA-NOTICE-TIMING", "Incomplete application", min(candidates) if candidates else None, received, days,
                               "1002.9(c)(1)", missing, "notice.date or incompleteness_notice.date",
                               not_sent=not_sent and inc.get("sent") is False, review=review)]
    if decision == "existing_account_adverse":
        return [_deadline_rule("ECOA-NOTICE-TIMING", "Adverse action on an existing account", notice_date, _d(case, "decision_date"), days,
                               "1002.9(a)(1)(iii)", missing, "notice.date / decision_date", not_sent=not_sent, review=review)]
    if decision == "counteroffer":
        counter = case.get("counteroffer") or {}
        out = [_deadline_rule("ECOA-NOTICE-TIMING", "Counteroffer notification", _d(counter, "notice_date"), complete, days,
                              "1002.9(a)(1)(i)", missing, "counteroffer.notice_date / application_complete_date",
                              not_sent=counter.get("notice_sent") is False, review=review)]
        if adverse:
            out.append(_deadline_rule("ECOA-NOTICE-TIMING-COUNTEROFFER", "Adverse action after an unaccepted counteroffer", notice_date,
                                      _d(counter, "notice_date"), t["counteroffer_notice_days"], "1002.9(a)(1)(iv)", missing,
                                      "notice.date", not_sent=not_sent, review=review))
        return out
    return [_deadline_rule("ECOA-NOTICE-TIMING", "Notification of action taken", notice_date, complete, days,
                           "1002.9(a)(1)(i)", missing, "notice.date / application_complete_date", not_sent=not_sent, review=review)]


def _notice_period(case: dict[str, Any], decision: str, t: dict[str, Any]) -> tuple[date | None, int]:
    """The start date and the length in days of the period for the notice that ECOA-NOTICE-CONTENT tests."""
    days = t["notification_days"]
    if decision == "closed_incomplete":
        return _d(case, "application_received_date"), days
    if decision == "existing_account_adverse":
        return _d(case, "decision_date"), days
    if decision == "counteroffer":
        return _d(case.get("counteroffer") or {}, "notice_date"), t["counteroffer_notice_days"]
    return _d(case, "application_complete_date"), days


def _not_sent_content(case: dict[str, Any], decision: str, t: dict[str, Any], missing: list, cite: str) -> dict[str, Any]:
    """No notice was sent: a failure only after the period ends (1002.9(a)(1), (c)(1))."""
    start, days = _notice_period(case, decision, t)
    review = _d(case, "review_date")
    deadline = start + timedelta(days=days) if start else None
    if deadline and review and review > deadline:
        return rule("ECOA-NOTICE-CONTENT", "not_satisfied", "regulatory",
                    f"Adverse action was taken but no notice was sent, and the last day {deadline} ({days} days after {start}) has passed ({cite}).")
    if deadline is None:
        field = "counteroffer.notice_date" if decision == "counteroffer" else "application_complete_date"
        if decision == "existing_account_adverse":
            field = "decision_date"
        elif decision == "closed_incomplete":
            field = "application_received_date"
        missing.append({"field": field, "reason": f"needed to find the last day of the notice ({cite})"})
        return rule("ECOA-NOTICE-CONTENT", "unable_to_determine", "regulatory",
                    f"No notice was sent, and the start date of the {days}-day period is not recorded ({cite}).")
    if review is None:
        missing.append({"field": "review_date", "reason": f"needed to compare the review date with the last day of the notice ({cite})"})
    return rule("ECOA-NOTICE-CONTENT", "unable_to_determine", "regulatory",
                f"No notice sent yet; the last day is {deadline} ({days} days after {start}) and "
                + (f"the review date {review} is not after it" if review else "no review date is recorded") + f" ({cite}).")


def _incompleteness_content(case: dict[str, Any], t: dict[str, Any], missing: list) -> dict[str, Any]:
    """The content of a notice of incompleteness, for a closed application with no action notice."""
    notice = case.get("notice") or {}
    inc = case.get("incompleteness_notice") or {}
    if not inc.get("sent"):
        if notice.get("sent") is False and inc.get("sent") is False:
            return _not_sent_content(case, "closed_incomplete", t, missing, "1002.9(c)(1)")
        for field, value in (("notice.sent", notice.get("sent")), ("incompleteness_notice.sent", inc.get("sent"))):
            if value is None:
                missing.append({"field": field, "reason": "whether a notice was sent must be recorded (1002.9(c)(1))"})
        return rule("ECOA-NOTICE-CONTENT", "unable_to_determine", "regulatory", "Neither an action notice nor an incompleteness notice is recorded.")
    items = dict(INCOMPLETENESS_ITEMS)
    if not _small_volume(case, t):
        items["written"] = "be in writing"
    lacking = [text for key, text in items.items() if inc.get(key) is False]
    unknown = [key for key in items if inc.get(key) is None]
    for key in unknown:
        missing.append({"field": f"incompleteness_notice.{key}", "reason": "needed to test the notice of incompleteness content (1002.9(c)(2))"})
    outcome = "not_satisfied" if lacking else ("unable_to_determine" if unknown else "satisfied")
    return rule("ECOA-NOTICE-CONTENT", outcome, "regulatory",
                f"Notice of incompleteness must {', '.join(lacking)} (1002.9(c)(2))." if lacking else
                "Some incompleteness-notice elements are not recorded." if unknown else
                "Notice of incompleteness contains the required elements (1002.9(c)(2)).")


def _reasons(notice: dict[str, Any], missing: list, rules: list) -> None:
    basis = notice.get("reasons_basis")
    if basis == "right_disclosure":
        return
    specific = notice.get("specific_reasons")
    if specific is not None and not specific:
        outcome = "not_satisfied"
    else:
        if basis is None:
            missing.append({"field": "notice.reasons_basis", "reason": "needed to know if the notice gave reasons or only the right to them (1002.9(a)(2))"})
        if specific is None:
            missing.append({"field": "notice.specific_reasons", "reason": "needed to test the specific-reasons standard (1002.9(b)(2))"})
        outcome = "unable_to_determine" if basis is None or specific is None else "satisfied"
    rules.append(rule("ECOA-REASONS-SPECIFIC", outcome, "regulatory",
                      "Statement of reasons must be specific; internal standards or a failed credit score alone are insufficient (1002.9(b)(2))."))


def _content(case: dict[str, Any], decision: str, adverse: bool, t: dict[str, Any], missing: list, rules: list) -> None:
    notice = case.get("notice") or {}
    if not adverse:
        rules.append(rule("ECOA-NOTICE-CONTENT", "does_not_apply", "regulatory", "No adverse action: the 1002.9(a)(2) content requirements do not apply."))
        return
    if _large_business(case):
        rules.append(rule("ECOA-NOTICE-CONTENT", "review_required", "regulatory", "Business credit over $1 million revenue has different content rules (1002.9(a)(3)(ii)); a reviewer must judge it."))
        return
    if decision == "closed_incomplete" and not notice.get("sent"):
        rules.append(_incompleteness_content(case, t, missing))
        return
    sent = notice.get("sent")
    if sent is not None and not sent:
        rules.append(_not_sent_content(case, decision, t, missing, "1002.9(a)(1)"))
        return
    # A small-volume creditor can notify orally. Each content item still applies.
    oral_permitted = _small_volume(case, t)
    contents = notice.get("contents") or {}
    lacking = [key for key in CONTENT_ITEMS if contents.get(key) is False]
    unknown = [key for key in CONTENT_ITEMS if contents.get(key) is None]
    if not oral_permitted:
        if notice.get("written") is False:
            lacking.append("written")
        elif notice.get("written") is None:
            unknown.append("written")
    if sent is None:
        unknown.append("sent")
    for key in unknown:
        missing.append({"field": f"notice.{key}" if key in ("written", "sent") else f"notice.contents.{key}",
                        "reason": "needed to test adverse-action notice content (1002.9(a)(2))"})
    outcome = "not_satisfied" if lacking else ("unable_to_determine" if unknown else "satisfied")
    if lacking:
        detail = ", ".join(CONTENT_ITEMS.get(k, "a written notice") for k in lacking)
        message = f"Adverse-action notice content is deficient; missing: {detail} (1002.9(a)(2))."
    elif unknown:
        message = "Some notice-content facts are not recorded."
    elif oral_permitted:
        message = "Adverse-action notice contains every element; this creditor can notify orally (1002.9(a)(2), (d))."
    else:
        message = "Adverse-action notice is written and contains every element (1002.9(a)(2))."
    rules.append(rule("ECOA-NOTICE-CONTENT", outcome, "regulatory", message))
    if sent:
        _reasons(notice, missing, rules)


def _recipient(case: dict[str, Any], decision: str, missing: list, rules: list) -> None:
    """Each notification of action taken that was sent must go to the primary applicant."""
    if not case.get("joint_application"):
        return
    recipients = []
    notice = case.get("notice") or {}
    if notice.get("sent"):
        recipients.append(("notice.delivered_to", notice.get("delivered_to")))
    counter = case.get("counteroffer") or {}
    if decision == "counteroffer" and counter.get("notice_date"):
        recipients.append(("counteroffer.delivered_to", counter.get("delivered_to")))
    if not recipients:
        return
    for field, to in recipients:
        if to is None:
            missing.append({"field": field, "reason": "needed to apply 1002.9(f) (notice to the primary applicant)"})
    values = [to for _, to in recipients]
    if any(to is not None and to != "primary" for to in values):
        outcome = "not_satisfied"
    else:
        outcome = "unable_to_determine" if None in values else "satisfied"
    rules.append(rule("ECOA-NOTICE-RECIPIENT", outcome, "regulatory",
                      "With multiple applicants, notice must go to the primary applicant where one is readily apparent (1002.9(f))."))


def _marital(case: dict[str, Any], missing: list) -> dict[str, Any]:
    def result(outcome: str, message: str, field: str | None = None, reason: str = "needed to apply 1002.5(d)(1)") -> dict[str, Any]:
        if field:
            missing.append({"field": field, "reason": reason})
        return rule("ECOA-MARITAL-INQUIRY", outcome, "regulatory", message)

    ms = case.get("marital_status_inquiry")
    silent = "whether marital status was asked must be recorded; silence is not compliance (1002.5(d)(1))"
    if ms is None:
        return result("unable_to_determine", "It is not recorded whether marital status was asked.", "marital_status_inquiry", silent)
    if ms.get("asked") is None:
        return result("unable_to_determine", "It is not recorded whether marital status was asked.", "marital_status_inquiry.asked", silent)
    if not ms["asked"]:
        return result("does_not_apply", "Marital status was not asked in the credit decision process (monitoring collection under 1002.13 is evaluated by VMI).")
    if ms.get("credit_type") == "individual_unsecured" and not ms.get("community_property"):
        return result("not_satisfied", "A creditor shall not inquire about marital status for individual unsecured credit outside a community property context (1002.5(d)(1)).")
    if ms.get("terms_valid") is False:
        return result("not_satisfied", "Marital status must use only the terms married, unmarried and separated (1002.5(d)(1)).")
    if ms.get("credit_type") is None:
        return result("unable_to_determine", "The credit type of the inquiry is not recorded.", "marital_status_inquiry.credit_type")
    if ms.get("terms_valid") is None:
        return result("unable_to_determine", "The terms of the marital-status inquiry are not recorded.", "marital_status_inquiry.terms_valid")
    return result("satisfied", "The marital-status inquiry is permitted for this credit type and uses the allowed terms (1002.5(d)(1)).")


def _signature(case: dict[str, Any], missing: list) -> dict[str, Any]:
    def result(outcome: str, message: str, field: str | None = None, reason: str = "needed to apply 1002.7(d)(1)") -> dict[str, Any]:
        if field:
            missing.append({"field": field, "reason": reason})
        return rule("ECOA-SPOUSE-SIGNATURE", outcome, "regulatory", message)

    sig = case.get("spouse_signature")
    silent = "whether a spouse or other-person signature was required must be recorded (1002.7(d))"
    unrecorded = "It is not recorded whether a spouse or other-person signature was required."
    if sig is None:
        return result("unable_to_determine", unrecorded, "spouse_signature", silent)
    if sig.get("required") is None:
        return result("unable_to_determine", unrecorded, "spouse_signature.required", silent)
    if not sig["required"]:
        return result("does_not_apply", "No spouse or other-person signature was required (1002.7(d)).")
    if sig.get("signature_required_by_state_law_to_reach_collateral"):
        return result("does_not_apply", "A signature needed under state law to reach the collateral is permitted for secured credit (1002.7(d)(4)); reviewer should confirm the law cited.")
    if sig.get("applicant_qualified_alone") is None or sig.get("joint_applicant") is None:
        return result("unable_to_determine", "Whether the applicant qualified alone and whether the signer is a joint applicant is not recorded.",
                      "spouse_signature.applicant_qualified_alone/joint_applicant")
    if sig["applicant_qualified_alone"] and not sig["joint_applicant"]:
        return result("not_satisfied", "A qualified applicant's spouse or other non-joint person may not be required to sign the credit instrument (1002.7(d)(1)).")
    return result("satisfied", "The signature requirement is consistent with 1002.7(d)(1).")


def _age_public_assistance(case: dict[str, Any], missing: list) -> dict[str, Any]:
    use = case.get("age_public_assistance")
    if not use:
        missing.append({"field": "age_public_assistance", "reason": "needed to test 1002.6(b)(2)"})
        return rule("ECOA-AGE-PUBLIC-ASSISTANCE", "unable_to_determine", "regulatory", "No record of how age and public-assistance income were treated.")
    checks = (("age", "age_use", {"none", "favors_elderly", "credit_scoring_non_negative", "judgmental_pertinent_element"}),
              ("public-assistance income", "public_assistance_use", {"none", "judgmental_pertinent_element"}))
    bad = [label for label, key, allowed in checks if use.get(key) is not None and use[key] not in allowed]
    unknown = [key for _, key, _ in checks if use.get(key) is None]
    for key in unknown:
        missing.append({"field": f"age_public_assistance.{key}", "reason": "needed to test 1002.6(b)(2)"})
    if bad:
        return rule("ECOA-AGE-PUBLIC-ASSISTANCE", "not_satisfied", "regulatory", f"Use of {' and '.join(bad)} is not within a permitted use (1002.6(b)(2)).")
    if unknown:
        return rule("ECOA-AGE-PUBLIC-ASSISTANCE", "unable_to_determine", "regulatory", "One use of age or public-assistance income is not recorded.")
    return rule("ECOA-AGE-PUBLIC-ASSISTANCE", "satisfied", "regulatory", "Age and public-assistance income were not used outside the uses permitted by 1002.6(b)(2).")


def evaluate_ecoa(case: dict[str, Any]) -> dict[str, Any]:
    """Evaluate a canonical ECOA case without network or model calls."""
    if not isinstance(case, dict):
        raise EvaluatorValidationError("ECOA input must be an object")
    pack = _pack()
    validate_instance(case, pack.input_schema, "canonical ECOA input")
    t = pack.files["thresholds"]
    received = as_date(case["application_received_date"], "application_received_date")
    base = base_record("ecoa", EVALUATOR_VERSION, pack, case, received)
    facts, missing, rules = base["facts_used"], base["missing_facts"], base["rule_results"]
    decision = case["decision_type"]
    classification = CLASSIFICATION[decision]
    counter = case.get("counteroffer") or {}
    ev: dict[str, Any] = {"decision_type": decision}
    facts.append({"field": "decision_type", "value": decision})

    # Is this adverse action (1002.2(c))?
    if decision == "counteroffer":
        accepted = counter.get("accepted")
        review, notice_date = _d(case, "review_date"), _d(counter, "notice_date")
        adverse = accepted is False or (accepted is None and bool(review and notice_date and review > notice_date + timedelta(days=t["counteroffer_notice_days"])))
        pending = accepted is None and not adverse
        rules.append(rule("ECOA-ADVERSE-ACTION", "unable_to_determine" if pending else ("applies" if adverse else "does_not_apply"), "regulatory",
                          "The counteroffer's outcome is not yet determined (no express acceptance or use, and the 90-day period has not run)." if pending else
                          "The applicant did not accept or use the counteroffer, so it is adverse action (1002.2(c)(1)(i))." if adverse else "The applicant accepted the counteroffer, so there is no adverse action (1002.2(c)(1)(i))."))
        if pending:
            missing.append({"field": "counteroffer.accepted / review_date", "reason": "acceptance or the passing of 90 days decides whether adverse action occurred"})
    else:
        # A closed incomplete application is a refusal to grant credit, with or without an action notice.
        adverse = decision in ("denied", "existing_account_adverse", "closed_incomplete")
        rules.append(rule("ECOA-ADVERSE-ACTION", "applies" if adverse else "does_not_apply", "regulatory",
                          f"Decision '{decision}' {'is' if adverse else 'is not'} adverse action as defined in 1002.2(c)."))
    ev["adverse_action"] = adverse

    rules.extend(_timing(case, decision, adverse, t, missing))
    _content(case, decision, adverse, t, missing, rules)
    _recipient(case, decision, missing, rules)
    rules.append(_marital(case, missing))
    rules.append(_signature(case, missing))
    rules.append(_age_public_assistance(case, missing))

    outcomes = {r["outcome"] for r in rules}
    if "not_satisfied" in outcomes:
        result = "Non-Compliant"
    elif outcomes & {"unable_to_determine", "review_required"}:
        result = "Potential Issue"
    else:
        result = "Compliant"
    base["ecoa_evaluation"] = ev
    finalize(base, classification, "Determined", result)
    validate_instance(base, pack.decision_schema, "ECOA decision record")
    return base
