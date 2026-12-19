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

EVALUATOR_VERSION = "0.2.10"
PACK_DIR = Path(__file__).resolve().parent / "pack"
# The values are short names for the rule messages. A message has at most 25 words.
CONTENT_ITEMS = {
    "action_statement": "action statement",
    "creditor_name_address": "creditor name and address",
    "ecoa_notice": "ECOA notice",
    "agency_name_address": "agency name and address",
    "reasons_or_right_disclosure": "reasons disclosure",
}
# Items of the right-to-reasons disclosure (1002.9(a)(2)(ii)). They apply when `reasons_basis` is `right_disclosure`.
RIGHT_DISCLOSURE_ITEMS = {
    "right_disclosure_terms": "disclosure terms",
    "right_disclosure_contact": "disclosure contact",
}
ITEM_TEXT = {**CONTENT_ITEMS, **RIGHT_DISCLOSURE_ITEMS}
INCOMPLETENESS_ITEMS = {
    "specifies_info_needed": "information needed",
    "reasonable_period_designated": "reasonable period",
    "warns_no_further_consideration": "warning on no response",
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


def _small_business(case: dict[str, Any]) -> bool:
    """Business credit with revenue recorded as $1 million or less (1002.9(a)(3)(i))."""
    return bool(case.get("business_credit")) and case.get("business_revenue_over_1m") is False


def _small_volume(case: dict[str, Any], t: dict[str, Any]) -> bool:
    volume = case.get("creditor_applications_prior_year")
    return volume is not None and volume <= t["small_volume_creditor_max_applications"]


def _deadline_rule(rule_id: str, label: str, notice_date: date | None, start: date | None, days: int,
                   missing: list, field: str, *, notice_fields: tuple[str, ...] = ("notice.date",), not_sent: bool = False,
                   review: date | None = None) -> dict[str, Any]:
    """Test one notification period. `not_sent` means that the case records that no notice was sent.

    `field` names the start date. `notice_fields` name the notice dates, one fact for each name.
    """
    deadline = start + timedelta(days=days) if start else None
    if not_sent and deadline and review and review > deadline:
        return rule(rule_id, "not_satisfied", "regulatory",
                    f"{label}: no notice was sent; the last day {deadline} ({days} days after {start}) has passed.",
                    value=None, threshold=deadline.isoformat(), operator="lte")
    if not_sent and deadline:
        when = f"review date {review} is not after it" if review else "no review date is recorded"
        missing.append({"field": "review_date" if review is None else field,
                        "reason": f"the {days}-day period is open or its end cannot be compared with the review date; a notice that is not sent fails only after its period ends"})
        return rule(rule_id, "unable_to_determine", "regulatory",
                    f"{label}: no notice sent; last day {deadline}, {when}.",
                    value=None, threshold=deadline.isoformat(), operator="lte")
    if notice_date is None or deadline is None:
        reason = f"needed to test the {days}-day notification deadline"
        absent: list[str] = []
        # One entry for each absent fact. A notice that is not sent has no notice date.
        if not not_sent and notice_date is None:
            absent.extend(notice_fields)
        if start is None:
            absent.append(field)
        if not_sent and review is None:
            absent.append("review_date")
        for name in absent:
            _add_missing(missing, name, reason)
        return rule(rule_id, "unable_to_determine", "regulatory", f"{label}: not recorded: {', '.join(absent)}.")
    ok = notice_date <= deadline
    return rule(rule_id, "satisfied" if ok else "not_satisfied", "regulatory",
                f"{label}: notified {notice_date}; last day {deadline} ({days} days after {start}).",
                value=notice_date.isoformat(), threshold=deadline.isoformat(), operator="lte")


def _timing(case: dict[str, Any], decision: str, adverse: bool, t: dict[str, Any], missing: list) -> list[dict[str, Any]]:
    results = _timing_usual(case, decision, adverse, t, missing)
    if decision == "approved_as_requested":
        results = [_approved_withdrawal(case, r, t, missing) if r["rule_id"] == "ECOA-NOTICE-TIMING" else r for r in results]
    return results


def _approved_withdrawal(case: dict[str, Any], usual: dict[str, Any], t: dict[str, Any], missing: list) -> dict[str, Any]:
    """An approval with no notice in time can be treated as withdrawn when the status inquiry did not come (1002.9(e)).

    `usual` is the result of the usual period test. Only a `not_satisfied` result is a case of no notice in time.
    """
    if usual["outcome"] != "not_satisfied":
        return usual
    inquiry = case.get("status_inquiry") or {}
    contemplated, inquired = inquiry.get("contemplated"), inquiry.get("applicant_inquired")
    if contemplated is False or inquired is True:
        return usual
    reason = "needed to apply the exception for an approved application that the creditor can treat as withdrawn"
    unknown = [name for name, value in (("contemplated", contemplated), ("applicant_inquired", inquired)) if value is None]
    if unknown:
        for name in unknown:
            _add_missing(missing, f"status_inquiry.{name}", reason)
        return rule("ECOA-NOTICE-TIMING", "unable_to_determine", "regulatory",
                    "Approval with no notice in time: not recorded: " + ", ".join(f"status_inquiry.{n}" for n in unknown) + ".")
    received, review = _d(case, "application_received_date"), _d(case, "review_date")
    last = received + timedelta(days=t["status_inquiry_days"]) if received else None
    if last is None or review is None:
        absent = [name for name, value in (("application_received_date", last), ("review_date", review)) if value is None]
        for name in absent:
            _add_missing(missing, name, reason)
        return rule("ECOA-NOTICE-TIMING", "unable_to_determine", "regulatory",
                    f"Approval with no notice in time: not recorded: {', '.join(absent)}.")
    if review <= last:
        _add_missing(missing, "review_date", f"the {t['status_inquiry_days']} days for a status inquiry are open until {last}; a later review date is needed")
        return rule("ECOA-NOTICE-TIMING", "unable_to_determine", "regulatory",
                    f"Approval with no notice in time: the status inquiry period ends {last}; review date {review} is not after it.",
                    value=None, threshold=last.isoformat(), operator="lt")
    return rule("ECOA-NOTICE-TIMING", "does_not_apply", "regulatory",
                f"Approval with no notice in time: the applicant did not inquire by {last}, so the application is treated as withdrawn.",
                value=None, threshold=last.isoformat(), operator="lt")


def _timing_usual(case: dict[str, Any], decision: str, adverse: bool, t: dict[str, Any], missing: list) -> list[dict[str, Any]]:
    # A decision that needs no notification comes first, also for large business credit.
    if decision == "withdrawn_by_applicant":
        return [rule("ECOA-NOTICE-TIMING", "does_not_apply", "regulatory", "The applicant withdrew the application.")]
    if decision in ("not_adverse_law_prohibits", "not_adverse_product_not_offered"):
        return [rule("ECOA-NOTICE-TIMING", "does_not_apply", "regulatory", f"The decision type is {decision}; the refusal is not adverse action.")]
    if _large_business(case):
        return [rule("ECOA-NOTICE-TIMING", "review_required", "regulatory",
                     "The business has gross revenues over $1 million; a reviewer judges whether the notice came within a reasonable time.")]
    notice = case.get("notice") or {}
    notice_date = _d(notice, "date") if notice.get("sent") else None
    not_sent = notice.get("sent") is False
    received, complete, review = _d(case, "application_received_date"), _d(case, "application_complete_date"), _d(case, "review_date")
    days = t["notification_days"]
    if decision == "closed_incomplete":
        tested = _incomplete_notices(case, t, missing)
        if tested:
            return [rule("ECOA-NOTICE-TIMING", tested["outcome"], "regulatory", tested["timing_message"])]
        inc = case.get("incompleteness_notice") or {}
        candidates = [d for d in (notice_date, _d(inc, "date") if inc.get("sent") else None) if d]
        return [_deadline_rule("ECOA-NOTICE-TIMING", "Incomplete application", min(candidates) if candidates else None, received, days,
                               missing, "application_received_date",
                               notice_fields=("notice.date", "incompleteness_notice.date"), not_sent=not_sent and inc.get("sent") is False, review=review)]
    if decision == "existing_account_adverse":
        return [_deadline_rule("ECOA-NOTICE-TIMING", "Adverse action on an existing account", notice_date, _d(case, "decision_date"), days,
                               missing, "decision_date", not_sent=not_sent, review=review)]
    if decision == "counteroffer":
        counter = case.get("counteroffer") or {}
        out = [_deadline_rule("ECOA-NOTICE-TIMING", "Counteroffer notification", _d(counter, "notice_date"), complete, days,
                              missing, "application_complete_date",
                              notice_fields=("counteroffer.notice_date",), not_sent=counter.get("notice_sent") is False, review=review)]
        if adverse:
            out.append(_deadline_rule("ECOA-NOTICE-TIMING-COUNTEROFFER", "Adverse action after an unaccepted counteroffer", notice_date,
                                      _d(counter, "notice_date"), t["counteroffer_notice_days"], missing,
                                      "counteroffer.notice_date", not_sent=not_sent, review=review))
        return out
    if decision == "denied" and complete is None:
        return [_never_complete_denial(case, notice_date, not_sent, review, days, missing)]
    return [_deadline_rule("ECOA-NOTICE-TIMING", "Notification of action taken", notice_date, complete, days,
                           missing, "application_complete_date", not_sent=not_sent, review=review)]


def _never_complete_denial(case: dict[str, Any], notice_date: date | None, not_sent: bool, review: date | None, days: int, missing: list) -> dict[str, Any]:
    """A denial with no completed-application date has two last days (1002.9(c)(1), (a)(1)(ii)).

    Without a notice date, the decision last day tests a notice that is not sent. It is the later day, so it never gives a false failure.
    """
    label = "Denial of an incomplete application"
    decision = _d(case, "decision_date")
    if notice_date is None:
        return _deadline_rule("ECOA-NOTICE-TIMING", label, None, decision, days,
                              missing, "decision_date", not_sent=not_sent, review=review)
    receipt_last = _d(case, "application_received_date") + timedelta(days=days)
    if notice_date <= receipt_last:
        return rule("ECOA-NOTICE-TIMING", "satisfied", "regulatory",
                    f"{label}: notified {notice_date}; the receipt last day is {receipt_last}.",
                    value=notice_date.isoformat(), threshold=receipt_last.isoformat(), operator="lte")
    if decision is None:
        _add_missing(missing, "decision_date", "needed to find the last day of the action notice")
        return rule("ECOA-NOTICE-TIMING", "unable_to_determine", "regulatory",
                    f"{label}: notified {notice_date}, after the receipt last day {receipt_last}; the decision date is not recorded.")
    decision_last = decision + timedelta(days=days)
    if notice_date > decision_last:
        return rule("ECOA-NOTICE-TIMING", "not_satisfied", "regulatory",
                    f"{label}: notified {notice_date}, after the decision last day {decision_last}.",
                    value=notice_date.isoformat(), threshold=decision_last.isoformat(), operator="lte")
    can_complete = case.get("incomplete_matters_applicant_can_complete")
    if can_complete is None:
        _add_missing(missing, "incomplete_matters_applicant_can_complete",
                     f"needed to choose between the receipt last day {receipt_last} and the decision last day {decision_last}")
        return rule("ECOA-NOTICE-TIMING", "unable_to_determine", "regulatory",
                    f"{label}: notified {notice_date}, between last days {receipt_last} and {decision_last}; "
                    "whether the applicant can complete the matters is not recorded.")
    if can_complete:
        return rule("ECOA-NOTICE-TIMING", "not_satisfied", "regulatory",
                    f"{label}: notified {notice_date}, after the receipt last day {receipt_last}; the applicant can complete the matters.",
                    value=notice_date.isoformat(), threshold=receipt_last.isoformat(), operator="lte")
    return rule("ECOA-NOTICE-TIMING", "satisfied", "regulatory",
                f"{label}: notified {notice_date}; the decision last day is {decision_last} and the applicant cannot complete the matters.",
                value=notice_date.isoformat(), threshold=decision_last.isoformat(), operator="lte")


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


def _not_sent_content(case: dict[str, Any], decision: str, t: dict[str, Any], missing: list) -> dict[str, Any]:
    """No notice was sent: a failure only after the period ends."""
    start, days = _notice_period(case, decision, t)
    review = _d(case, "review_date")
    deadline = start + timedelta(days=days) if start else None
    if deadline and review and review > deadline:
        return rule("ECOA-NOTICE-CONTENT", "not_satisfied", "regulatory",
                    f"Adverse action was taken; no notice was sent and the last day {deadline} ({days} days after {start}) has passed.")
    if deadline is None:
        field = "counteroffer.notice_date" if decision == "counteroffer" else "application_complete_date"
        if decision == "existing_account_adverse":
            field = "decision_date"
        elif decision == "closed_incomplete":
            field = "application_received_date"
        missing.append({"field": field, "reason": "needed to find the last day of the notice"})
        return rule("ECOA-NOTICE-CONTENT", "unable_to_determine", "regulatory",
                    f"No notice was sent; {field} is not recorded, so the last day is unknown.")
    if review is None:
        missing.append({"field": "review_date", "reason": "needed to compare the review date with the last day of the notice"})
    return rule("ECOA-NOTICE-CONTENT", "unable_to_determine", "regulatory",
                f"No notice sent; last day {deadline} ({days} days after {start}); "
                + (f"review date {review} is not after it." if review else "no review date is recorded."))


def _add_missing(missing: list, field: str, reason: str) -> None:
    entry = {"field": field, "reason": reason}
    if entry not in missing:
        missing.append(entry)


def _content_gaps(case: dict[str, Any], notice: dict[str, Any], t: dict[str, Any]) -> tuple[list[str], list[str]]:
    """The content items of an action notice that are recorded as absent and the ones that are not recorded."""
    contents = notice.get("contents") or {}
    small = _small_business(case)
    # 1002.9(a)(3)(i)(C): an application made entirely by telephone needs two oral statements only.
    phone = small and case.get("application_by_telephone_only") is True
    keys = ["action_statement", "reasons_or_right_disclosure"] if phone else list(CONTENT_ITEMS)
    if notice.get("reasons_basis") == "right_disclosure" and not phone:
        keys += list(RIGHT_DISCLOSURE_ITEMS)
    lacking = [key for key in keys if contents.get(key) is False]
    unknown = [key for key in keys if contents.get(key) is None]
    reasons = "reasons_or_right_disclosure"
    if small and not phone and notice.get("right_disclosed_at_application") is True and reasons in lacking + unknown:
        # 1002.9(a)(3)(i)(B): the disclosure at application meets the reasons item when it has the terms, the contact data and the ECOA notice.
        needed = ("right_disclosure_terms", "right_disclosure_contact", "ecoa_notice")
        states = [contents.get(key) for key in needed]
        if all(state is True for state in states):
            lacking = [key for key in lacking if key != reasons]
            unknown = [key for key in unknown if key != reasons]
        elif False not in states:
            lacking = [key for key in lacking if key != reasons]
            unknown = [key for key in dict.fromkeys([reasons, *unknown, *(k for k in needed if contents.get(k) is None)])]
    if not (_small_volume(case, t) or small):
        if notice.get("written") is False:
            lacking.append("written")
        elif notice.get("written") is None:
            unknown.append("written")
    return lacking, unknown


def _incomplete_notices(case: dict[str, Any], t: dict[str, Any], missing: list) -> dict[str, str] | None:
    """Test each notice of a closed incomplete application as a whole (1002.9(c)(1), (c)(2), (a)(1)(ii)).

    A notice conforms only when it is in time and has its content. Returns None when no notice was sent.
    ECOA-NOTICE-TIMING and ECOA-NOTICE-CONTENT share the outcome.
    """
    notice, inc = case.get("notice") or {}, case.get("incompleteness_notice") or {}
    inc_sent, act_sent = inc.get("sent") is True, notice.get("sent") is True
    if not inc_sent and not act_sent:
        return None
    days = t["notification_days"]
    receipt_last = _d(case, "application_received_date") + timedelta(days=days)
    decision = _d(case, "decision_date")
    decision_last = decision + timedelta(days=days) if decision else None
    responded = inc.get("applicant_responded")
    # Each message states its own facts and a short tag for the other part, so that one text never holds two outcomes.
    timing: list[str] = []
    content: list[str] = []

    def item_tag(lacking: list[str], unknown: list[str]) -> str:
        return "items lacking" if lacking else ("items not recorded" if unknown else "items complete")

    def item_text(lacking: list[str], unknown: list[str], names: list[str]) -> str:
        if lacking:
            return "lacks " + ", ".join(lacking)
        return ("items not recorded: " + ", ".join(names)) if unknown else "has each item"

    inc_state = "absent"
    if inc_sent:
        items = dict(INCOMPLETENESS_ITEMS)
        if not _small_volume(case, t):
            items["written"] = "written form"
        lacking = [text for key, text in items.items() if inc.get(key) is False]
        unknown = [key for key in items if inc.get(key) is None]
        for key in unknown:
            _add_missing(missing, f"incompleteness_notice.{key}", "needed to test the content of the notice of incompleteness")
        when = _d(inc, "date")
        if when is None:
            _add_missing(missing, "incompleteness_notice.date", "needed to compare the notice of incompleteness with its last day")
        late = when is not None and when > receipt_last
        inc_state = "fails" if lacking or late else ("unknown" if unknown or when is None else "conforms")
        timing.append((f"incompleteness notice {when}, last day {receipt_last}" if when else "incompleteness notice date not recorded")
                      + f", {item_tag(lacking, unknown)}")
        content.append(f"incompleteness notice {item_text(lacking, unknown, [f'incompleteness_notice.{k}' for k in unknown])}"
                       f" ({'date not recorded' if when is None else 'late' if late else 'in time'})")

    act_state = "absent"
    if act_sent:
        lacking_keys, unknown = _content_gaps(case, notice, t)
        lacking = [ITEM_TEXT.get(k, "written form") for k in lacking_keys]
        names = [f"notice.{key}" if key == "written" else f"notice.contents.{key}" for key in unknown]
        for name in names:
            _add_missing(missing, name, "needed to test the content of the adverse-action notice")
        when = _d(notice, "date")
        time_state = "ok"
        if when is None:
            _add_missing(missing, "notice.date", "needed to compare the action notice with its last day")
            time_state = "unknown"
            when_text = "action notice date not recorded"
        else:
            when_text = f"action notice {when}, receipt last day {receipt_last}"
            if when > receipt_last:
                can_complete = case.get("incomplete_matters_applicant_can_complete")
                if decision_last is None:
                    _add_missing(missing, "decision_date", "needed to find the last day of the action notice")
                    time_state = "unknown"
                    when_text = f"action notice {when}, after receipt last day {receipt_last}; decision date not recorded"
                elif when > decision_last:
                    time_state = "fails"
                    when_text = f"action notice {when}, decision last day {decision_last}"
                elif can_complete is True:
                    time_state = "fails"
                    when_text = f"action notice {when}, receipt last day {receipt_last}, applicant can complete the matters"
                elif can_complete is None:
                    _add_missing(missing, "incomplete_matters_applicant_can_complete",
                                 f"needed to choose between the receipt last day {receipt_last} and the decision last day {decision_last}")
                    time_state = "unknown"
                    when_text = f"action notice {when}, last days {receipt_last}, {decision_last}; completion not recorded"
                else:
                    when_text = f"action notice {when}, decision last day {decision_last}, applicant cannot complete the matters"
        act_state = "fails" if lacking or time_state == "fails" else ("unknown" if unknown or time_state == "unknown" else "conforms")
        timing.append(f"{when_text}, {item_tag(lacking, unknown)}")
        content.append(f"action notice {item_text(lacking, unknown, names)} "
                       f"({'in time' if time_state == 'ok' else 'late' if time_state == 'fails' else 'timing unknown'})")

    act_tested = responded is True or inc_state != "conforms"
    if responded is True:
        # The applicant responded, so the notice of incompleteness does not end the duty (1002.9(c)(2)).
        timing.insert(0, "response received")
        content.insert(0, "response received")
        if not act_sent:
            timing.append("no action notice sent")
            content.append("no action notice sent")
            if notice.get("sent") is False and decision_last:
                review = _d(case, "review_date")
                if review is None:
                    _add_missing(missing, "review_date", "needed to compare the review date with the last day of the action notice")
                outcome = "not_satisfied" if review and review > decision_last else "unable_to_determine"
                timing.append(f"decision last day {decision_last}, " + (f"review date {review}" if review else "no review date"))
            else:
                if decision_last is None:
                    _add_missing(missing, "decision_date", "needed to find the last day of the action notice")
                    timing.append("decision date not recorded")
                else:
                    _add_missing(missing, "notice.sent", "needed to know whether an action notice was sent")
                    timing.append(f"decision last day {decision_last}, notice.sent not recorded")
                outcome = "unable_to_determine"
        else:
            outcome = {"conforms": "satisfied", "fails": "not_satisfied"}.get(act_state, "unable_to_determine")
    elif inc_state == "conforms" and responded is False:
        timing.insert(0, "no response")
        content.insert(0, "no response")
        outcome = "satisfied"
    elif inc_state == "conforms" and act_state != "conforms":
        _add_missing(missing, "incompleteness_notice.applicant_responded",
                     "needed to know whether the notice of incompleteness ended the duty to notify")
        timing.insert(0, "response not recorded")
        content.insert(0, "response not recorded")
        outcome = "unable_to_determine"
    elif act_state == "conforms" or inc_state == "conforms":
        outcome = "satisfied"
    elif "unknown" in (inc_state, act_state):
        outcome = "unable_to_determine"
    else:
        outcome = "not_satisfied"
    return {"outcome": outcome, "act_tested": act_tested,
            "timing_message": "Incomplete application: " + "; ".join(timing) + ".",
            "content_message": "Incomplete application: " + "; ".join(content) + ".",
            "act_sent": act_sent}


def _incompleteness_content(case: dict[str, Any], t: dict[str, Any], missing: list) -> dict[str, Any]:
    """A closed application with no notice sent: the notice is not sent yet or not recorded."""
    notice = case.get("notice") or {}
    inc = case.get("incompleteness_notice") or {}
    if notice.get("sent") is False and inc.get("sent") is False:
        return _not_sent_content(case, "closed_incomplete", t, missing)
    absent = [field for field, value in (("notice.sent", notice.get("sent")), ("incompleteness_notice.sent", inc.get("sent"))) if value is None]
    for field in absent:
        missing.append({"field": field, "reason": "needed to know whether a notice was sent"})
    return rule("ECOA-NOTICE-CONTENT", "unable_to_determine", "regulatory", f"Incomplete application: not recorded: {', '.join(absent)}.")


def _reasons(notice: dict[str, Any], missing: list, rules: list) -> None:
    basis = notice.get("reasons_basis")
    if basis == "right_disclosure":
        return
    specific = notice.get("specific_reasons")
    absent: list[str] = []
    if specific is not None and not specific:
        outcome = "not_satisfied"
        message = "The notice states reasons that the record shows are not specific."
    else:
        if basis is None:
            absent.append("notice.reasons_basis")
            missing.append({"field": "notice.reasons_basis", "reason": "needed to know if the notice gave reasons or only the right to them"})
        if specific is None:
            absent.append("notice.specific_reasons")
            missing.append({"field": "notice.specific_reasons", "reason": "needed to test whether the stated reasons are specific"})
        outcome = "unable_to_determine" if absent else "satisfied"
        message = f"Not recorded: {', '.join(absent)}." if absent else "The notice states reasons that the record shows are specific."
    rules.append(rule("ECOA-REASONS-SPECIFIC", outcome, "regulatory", message))


def _content(case: dict[str, Any], decision: str, adverse: bool, t: dict[str, Any], missing: list, rules: list) -> None:
    notice = case.get("notice") or {}
    if not adverse:
        counter = case.get("counteroffer") or {}
        if decision == "counteroffer" and counter.get("accepted") is None:
            # The counteroffer is open: adverse action is not established. The message names the last day of the notice.
            sent_on = _d(counter, "notice_date")
            message = ("Adverse action is not established; the adverse action notice is due by "
                       f"{sent_on + timedelta(days=t['counteroffer_notice_days'])} unless the applicant accepts." if sent_on else
                       "Adverse action is not established; the counteroffer notice date is not recorded.")
        elif decision == "counteroffer":
            message = "The applicant accepted the counteroffer; there is no adverse action."
        else:
            message = f"The decision type is {decision}; it is not adverse action."
        rules.append(rule("ECOA-NOTICE-CONTENT", "does_not_apply", "regulatory", message))
        return
    if _large_business(case):
        rules.append(rule("ECOA-NOTICE-CONTENT", "review_required", "regulatory",
                          "The business has gross revenues over $1 million; a reviewer judges the content of the notice."))
        return
    if case.get("business_credit") and case.get("business_revenue_over_1m") is None:
        # The evaluator never reads an unrecorded revenue as "not over".
        missing.append({"field": "business_revenue_over_1m",
                        "reason": "needed to choose between the notice content rules for business credit with revenue over and not over $1 million"})
        rules.append(rule("ECOA-NOTICE-CONTENT", "unable_to_determine", "regulatory",
                          "Business credit: it is not recorded if the gross revenues of the business were over $1 million."))
        return
    if decision == "closed_incomplete":
        tested = _incomplete_notices(case, t, missing)
        if tested is None:
            rules.append(_incompleteness_content(case, t, missing))
            return
        rules.append(rule("ECOA-NOTICE-CONTENT", tested["outcome"], "regulatory", tested["content_message"]))
        if tested["act_sent"] and tested["act_tested"]:
            _reasons(notice, missing, rules)
        return
    sent = notice.get("sent")
    if sent is not None and not sent:
        rules.append(_not_sent_content(case, decision, t, missing))
        return
    # A small-volume creditor can notify orally. Each content item still applies.
    # So can a creditor that gives business credit with revenue of $1 million or less (1002.9(a)(3)(i)(A)).
    oral_permitted = _small_volume(case, t) or _small_business(case)
    lacking, unknown = _content_gaps(case, notice, t)
    if sent is None:
        unknown.append("sent")
    names = [f"notice.{key}" if key in ("written", "sent") else f"notice.contents.{key}" for key in unknown]
    for name in names:
        missing.append({"field": name, "reason": "needed to test the content of the adverse-action notice"})
    outcome = "not_satisfied" if lacking else ("unable_to_determine" if unknown else "satisfied")
    if lacking:
        message = "The notice lacks: " + ", ".join(ITEM_TEXT.get(k, "written form") for k in lacking) + "."
    elif unknown:
        message = f"Not recorded: {', '.join(names)}."
    elif oral_permitted:
        message = "The notice has every item; this creditor can notify orally."
    else:
        message = "The notice is written and has every item."
    rules.append(rule("ECOA-NOTICE-CONTENT", outcome, "regulatory", message))
    if sent:
        _reasons(notice, missing, rules)


def _recipient(case: dict[str, Any], decision: str, missing: list, rules: list) -> None:
    """Each notification of action taken that was sent must go to the primary applicant."""
    joint = case.get("joint_application")
    if joint is False:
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
    if joint is None:
        # An unrecorded `joint_application` is never read as one applicant (probe P19).
        missing.append({"field": "joint_application", "reason": "needed to know if the rule for several applicants applies: a notification was sent and it is not recorded whether there is more than one applicant"})
        rules.append(rule("ECOA-NOTICE-RECIPIENT", "unable_to_determine", "regulatory",
                          "A notification was sent; it is not recorded whether the application has more than one applicant."))
        return
    for field, to in recipients:
        if to is None:
            missing.append({"field": field, "reason": "needed to know who got the notice for the primary applicant"})
    values = [to for _, to in recipients]
    if any(to is not None and to != "primary" for to in values):
        outcome = "not_satisfied"
        message = "Not sent to the primary applicant: " + ", ".join(f"{field} is {to}" for field, to in recipients if to not in (None, "primary")) + "."
    elif None in values:
        outcome = "unable_to_determine"
        message = f"Not recorded: {', '.join(field for field, to in recipients if to is None)}."
    else:
        outcome = "satisfied"
        message = "Each notification went to the primary applicant."
    rules.append(rule("ECOA-NOTICE-RECIPIENT", outcome, "regulatory", message))


def _marital(case: dict[str, Any], missing: list) -> dict[str, Any]:
    def result(outcome: str, message: str, field: str | None = None, reason: str = "needed to test the marital-status inquiry") -> dict[str, Any]:
        if field:
            missing.append({"field": field, "reason": reason})
        return rule("ECOA-MARITAL-INQUIRY", outcome, "regulatory", message)

    ms = case.get("marital_status_inquiry")
    silent = "the record does not show whether marital status was asked; silence is not compliance"
    if ms is None:
        return result("unable_to_determine", "It is not recorded whether marital status was asked.", "marital_status_inquiry", silent)
    if ms.get("asked") is None:
        return result("unable_to_determine", "It is not recorded whether marital status was asked.", "marital_status_inquiry.asked", silent)
    if not ms["asked"]:
        return result("does_not_apply", "Marital status was not asked in the credit decision process.")
    if ms.get("credit_type") == "individual_unsecured":
        if ms.get("community_property") is False:
            return result("not_satisfied", "Marital status was asked for individual unsecured credit; the record shows no community property basis.")
        if ms.get("community_property") is None:
            return result("unable_to_determine", "It is not recorded whether a community property basis applies to the marital-status inquiry.", "marital_status_inquiry.community_property")
    if ms.get("terms_valid") is False:
        return result("not_satisfied", "The marital-status inquiry used terms other than married, unmarried and separated.")
    if ms.get("credit_type") is None:
        return result("unable_to_determine", "The credit type of the inquiry is not recorded.", "marital_status_inquiry.credit_type")
    if ms.get("terms_valid") is None:
        return result("unable_to_determine", "The terms of the marital-status inquiry are not recorded.", "marital_status_inquiry.terms_valid")
    return result("satisfied", f"Marital status was asked for {ms['credit_type']} credit, using the allowed terms.")


def _signature(case: dict[str, Any], missing: list) -> dict[str, Any]:
    def result(outcome: str, message: str, field: str | None = None, reason: str = "needed to test the signature requirement") -> dict[str, Any]:
        if field:
            missing.append({"field": field, "reason": reason})
        return rule("ECOA-SPOUSE-SIGNATURE", outcome, "regulatory", message)

    sig = case.get("spouse_signature")
    silent = "the record does not show whether a spouse or other-person signature was required; silence is not compliance"
    unrecorded = "It is not recorded whether a spouse or other-person signature was required."
    if sig is None:
        return result("unable_to_determine", unrecorded, "spouse_signature", silent)
    if sig.get("required") is None:
        return result("unable_to_determine", unrecorded, "spouse_signature.required", silent)
    if not sig["required"]:
        return result("does_not_apply", "No spouse or other-person signature was required.")
    if sig.get("signature_required_by_state_law_to_reach_collateral"):
        exception = ("credit_secured", "signed_only_instrument_to_reach_collateral")
        unknown = [name for name in exception if sig.get(name) is None]
        if unknown:
            for name in unknown:
                missing.append({"field": f"spouse_signature.{name}", "reason": "needed to test the exception for a signature that reaches the collateral"})
            return rule("ECOA-SPOUSE-SIGNATURE", "unable_to_determine", "regulatory",
                        "Not recorded: " + ", ".join(f"spouse_signature.{name}" for name in unknown) + ".")
        if all(sig[name] for name in exception):
            return result("does_not_apply", "The credit is secured and the signature is only on the instrument that state law needs to reach the collateral; a reviewer confirms the law.")
    absent = [name for name in ("applicant_qualified_alone", "joint_applicant") if sig.get(name) is None]
    if absent:
        for name in absent:
            missing.append({"field": f"spouse_signature.{name}", "reason": "needed to test the signature requirement"})
        return rule("ECOA-SPOUSE-SIGNATURE", "unable_to_determine", "regulatory",
                    "Not recorded: " + ", ".join(f"spouse_signature.{name}" for name in absent) + ".")
    if sig["joint_applicant"]:
        intent = sig.get("joint_intent_evidenced")
        if intent is None:
            return result("unable_to_determine", "It is not recorded whether joint intent is evidenced other than by a joint financial statement.", "spouse_signature.joint_intent_evidenced")
        if not intent:
            return result("not_satisfied", "The signer is treated as a joint applicant, and joint intent is not evidenced other than by a joint financial statement.")
        return result("satisfied", "The signer is a joint applicant with joint intent evidenced.")
    if sig["applicant_qualified_alone"]:
        return result("not_satisfied", "The applicant qualified alone, and the signer is not a joint applicant but signed the credit instrument.")
    required = sig.get("spouse_required_as_additional_party")
    if required is None:
        return result("unable_to_determine", "It is not recorded whether the spouse was required to be the additional party.", "spouse_signature.spouse_required_as_additional_party", "needed to test the additional party rule")
    if required:
        return result("not_satisfied", "The spouse was the additional party that the creditor required.")
    return result("satisfied", "The additional party that the creditor required was not the spouse.")


def _age_public_assistance(case: dict[str, Any], missing: list) -> dict[str, Any]:
    use = case.get("age_public_assistance")
    if not use:
        missing.append({"field": "age_public_assistance", "reason": "needed to test the use of age and public-assistance income"})
        return rule("ECOA-AGE-PUBLIC-ASSISTANCE", "unable_to_determine", "regulatory", "No record of how age and public-assistance income were treated.")
    checks = (("age", "age_use", {"none", "favors_elderly", "credit_scoring_non_negative", "judgmental_pertinent_element", "capacity_to_contract"}),
              ("public-assistance income", "public_assistance_use", {"none", "judgmental_pertinent_element"}))
    bad = [label for label, key, allowed in checks if use.get(key) is not None and use[key] not in allowed]
    unknown = [key for _, key, _ in checks if use.get(key) is None]
    for key in unknown:
        missing.append({"field": f"age_public_assistance.{key}", "reason": "needed to test the use of age and public-assistance income"})
    if bad:
        return rule("ECOA-AGE-PUBLIC-ASSISTANCE", "not_satisfied", "regulatory", f"The recorded use of {' and '.join(bad)} is not a permitted use.")
    if unknown:
        return rule("ECOA-AGE-PUBLIC-ASSISTANCE", "unable_to_determine", "regulatory",
                    "Not recorded: " + ", ".join(f"age_public_assistance.{key}" for key in unknown) + ".")
    return rule("ECOA-AGE-PUBLIC-ASSISTANCE", "satisfied", "regulatory", "The recorded uses of age and public-assistance income are permitted uses.")


def _prohibited_basis_use(case: dict[str, Any], missing: list) -> dict[str, Any]:
    """Test the recorded use of race, color, religion, national origin or sex (1002.6(b)(9))."""
    use = case.get("prohibited_basis_use") or {}
    considered, permitted = use.get("considered"), use.get("permitted_by_law")
    if considered is None:
        missing.append({"field": "prohibited_basis_use.considered",
                        "reason": "the record does not show whether race, color, religion, national origin or sex was considered; silence is not compliance"})
        return rule("ECOA-PROHIBITED-BASIS-USE", "unable_to_determine", "regulatory",
                    "It is not recorded whether race, color, religion, national origin or sex was considered.")
    if not considered:
        return rule("ECOA-PROHIBITED-BASIS-USE", "satisfied", "regulatory",
                    "The record shows that race, color, religion, national origin and sex were not considered.")
    if permitted is True:
        return rule("ECOA-PROHIBITED-BASIS-USE", "review_required", "regulatory",
                    "Race, color, religion, national origin or sex was considered, and the record says a law permits it; a reviewer confirms the law.")
    state = "no law permits it" if permitted is False else "no law that permits it is recorded"
    return rule("ECOA-PROHIBITED-BASIS-USE", "not_satisfied", "regulatory",
                f"Race, color, religion, national origin or sex was considered, and {state}.")


NOTICE_RULES = {"ECOA-NOTICE-TIMING", "ECOA-NOTICE-TIMING-COUNTEROFFER", "ECOA-NOTICE-CONTENT", "ECOA-REASONS-SPECIFIC", "ECOA-NOTICE-RECIPIENT"}
NOT_FACTS = {"case_id", "evidence", "decision_type"}


def _facts_read(case: dict[str, Any]) -> list[dict[str, Any]]:
    """Each recorded fact that a rule can read, in input order. A fact that is not recorded is in `missing_facts`."""
    found: list[dict[str, Any]] = []

    def walk(prefix: str, value: Any) -> None:
        if isinstance(value, dict):
            for key, item in value.items():
                walk(f"{prefix}.{key}" if prefix else key, item)
        elif value is not None and prefix not in NOT_FACTS:
            found.append({"field": prefix, "value": value})

    walk("", case)
    return found


def _classification(decision: str, rules: list[dict[str, Any]]) -> str:
    """`final_classification` from the decision type and ECOA-ADVERSE-ACTION (section "Classification and result")."""
    if decision == "counteroffer":
        adverse = next((r["outcome"] for r in rules if r["rule_id"] == "ECOA-ADVERSE-ACTION"), None)
        return "Adverse Action Notice Required" if adverse == "applies" else "Counteroffer"
    return CLASSIFICATION[decision]


def _status_and_result(rules: list[dict[str, Any]]) -> tuple[str, str]:
    """`determination_status` and `compliance_result` (section "Classification and result", suite convention S-1)."""
    outcomes = {r["rule_id"]: r["outcome"] for r in rules}
    adverse_open = outcomes.get("ECOA-ADVERSE-ACTION") == "unable_to_determine"
    failed = {rule_id for rule_id, outcome in outcomes.items() if outcome == "not_satisfied"}
    values = set(outcomes.values())
    # A failed notice rule is a recorded failure only when the duty to notify is established.
    confirmed = failed - NOTICE_RULES if adverse_open else failed
    if "unable_to_determine" in values and (adverse_open or not failed):
        status = "Unable To Determine"
    elif not failed and "review_required" in values:
        status = "Review Required"
    else:
        status = "Determined"
    if confirmed:
        return status, "Non-Compliant"
    if values & {"not_satisfied", "unable_to_determine", "review_required"}:
        return status, "Potential Issue"
    return status, "Compliant"


def evaluate_ecoa(case: dict[str, Any]) -> dict[str, Any]:
    """Evaluate a canonical ECOA case without network or model calls."""
    return _evaluate_ecoa(case)


def _evaluate_ecoa(case: dict[str, Any], *, release=None, current_thresholds=None) -> dict[str, Any]:
    """Evaluate a case with an explicitly selected bounded release value."""
    if not isinstance(case, dict):
        raise EvaluatorValidationError("ECOA input must be an object")
    pack = _pack()
    validate_instance(case, pack.input_schema, "canonical ECOA input")
    t = dict(pack.files["thresholds"])
    if current_thresholds is not None:
        t.update(current_thresholds)
    if release is not None:
        t["notification_days"] = release["days"]
    received = as_date(case["application_received_date"], "application_received_date")
    # The evaluation date is the review date when the case records it (ECOA-F18).
    base = base_record("ecoa", EVALUATOR_VERSION, pack, case, _d(case, "review_date") or received)
    facts, missing, rules = base["facts_used"], base["missing_facts"], base["rule_results"]
    if release is not None:
        facts.extend(({"field": "foundation_bundle_id", "value": release["bundle_id"]},
                      {"field": "ecoa.action_notice_timing.row", "value": release["row_id"]},
                      {"field": "ecoa.action_notice_timing.completed_application_days", "value": release["days"]}))
    decision = case["decision_type"]
    counter = case.get("counteroffer") or {}
    ev: dict[str, Any] = {"decision_type": decision}
    facts.append({"field": "decision_type", "value": decision})

    # Is this adverse action (1002.2(c))?
    if decision == "counteroffer":
        accepted = counter.get("accepted")
        review, notice_date = _d(case, "review_date"), _d(counter, "notice_date")
        adverse = accepted is False or (accepted is None and bool(review and notice_date and review > notice_date + timedelta(days=t["counteroffer_notice_days"])))
        pending = accepted is None and not adverse
        days = t["counteroffer_notice_days"]
        if pending:
            message = ("The counteroffer is open: no acceptance or use is recorded; the last day of the adverse action notice is "
                       f"{notice_date + timedelta(days=days)}." if notice_date else
                       "The counteroffer is open: no acceptance or use is recorded; the counteroffer notice date is not recorded.")
        elif adverse:
            message = ("The applicant did not accept the counteroffer." if accepted is False else
                       f"The applicant did not accept or use the counteroffer, and {days} days have passed since the notice {notice_date}.")
        else:
            message = "The applicant accepted the counteroffer; there is no adverse action."
        rules.append(rule("ECOA-ADVERSE-ACTION", "unable_to_determine" if pending else ("applies" if adverse else "does_not_apply"), "regulatory", message))
        if pending:
            reason = f"acceptance or the end of the {days}-day period decides whether adverse action occurred"
            missing.append({"field": "counteroffer.accepted", "reason": reason})
            if review is None:
                missing.append({"field": "review_date", "reason": reason})
    else:
        # A closed incomplete application is a refusal to grant credit, with or without an action notice.
        adverse = decision in ("denied", "existing_account_adverse", "closed_incomplete")
        message = ("An application closed as incomplete is treated as a refusal to grant credit." if decision == "closed_incomplete" else
                   f"The decision type is {decision}, which {'is' if adverse else 'is not'} adverse action.")
        rules.append(rule("ECOA-ADVERSE-ACTION", "applies" if adverse else "does_not_apply", "regulatory", message))
    ev["adverse_action"] = adverse

    rules.extend(_timing(case, decision, adverse, t, missing))
    _content(case, decision, adverse, t, missing, rules)
    _recipient(case, decision, missing, rules)
    rules.append(_marital(case, missing))
    rules.append(_signature(case, missing))
    rules.append(_age_public_assistance(case, missing))
    rules.append(_prohibited_basis_use(case, missing))

    facts.extend(_facts_read(case))
    classification = _classification(decision, rules)
    status, result = _status_and_result(rules)
    base["ecoa_evaluation"] = ev
    finalize(base, classification, status, result)
    validate_instance(base, pack.decision_schema, "ECOA decision record")
    return base
