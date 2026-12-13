"""Deterministic evaluator of consumer consent to electronic records (15 U.S.C. 7001, E-SIGN Act).

It follows the regime specification `specs/regimes/esign.md`. Each rule ID is a requirement ID of that file.
It reads recorded facts only. It does not read documents.
A fact that is not recorded is never compliance.
"""
from __future__ import annotations

import re
from datetime import date
from pathlib import Path
from typing import Any

from compliance_common.decision import base_record, finalize, rule
from compliance_common.pack import EvaluatorValidationError, Pack, as_date, load_pack, threshold_record, validate_instance

EVALUATOR_VERSION = "0.1.8"
PACK_DIR = Path(__file__).resolve().parent / "pack"
_ORAL = ("oral_communication", "oral_recording")
_CONSENT_ID = "ESIGN-CONSENT-AFFIRMATIVE"
_CHANGE_IDS = ("ESIGN-CHANGE-REQUIREMENTS-STATEMENT", "ESIGN-CHANGE-WITHDRAWAL-TERMS", "ESIGN-CHANGE-NEW-DEMONSTRATION")
_CONSUMER_FIELDS = {"consent", "statement", "hardware_statement", "withdrawal", "change"}
_CONSUMER_OUTCOMES = ("not_satisfied", "review_required", "unable_to_determine", "satisfied", "does_not_apply")
_INCOMPLETE_RECIPIENTS = "The case lacks a complete count and list of electronic-only recipients."
_PAPER_OR_EXEMPT = "Each required record was also given on paper or has a recorded consent exemption."


def _pack() -> Pack:
    return load_pack("esign", PACK_DIR, ("thresholds", "authorities"))


def validate_esign_rule_pack() -> None:
    _pack()


def validate_esign_decision_record(record: dict[str, Any]) -> None:
    validate_instance(record, _pack().decision_schema, "ESIGN decision record")


def _d(source: dict[str, Any], key: str) -> date | None:
    value = source.get(key)
    return as_date(value, key) if value else None


def _message_id(value: str | None) -> str | None:
    """Use IDs that fit in a sentence without adding words or punctuation."""
    if value and re.fullmatch(r"[\w-]+", value) and not re.search(r"\b(must|shall)\b", value, re.IGNORECASE):
        return value
    return None


def _record_ref(item: dict[str, Any], *, dated: bool = False, index: int | None = None) -> str:
    label = _message_id(item.get("id"))
    if label:
        name = f"record {label}"
    elif index is not None:
        name = f"electronic record {index + 1}"
    else:
        name = "the electronic record"
    if dated and item.get("date"):
        return f"{name} dated {item['date']}"
    return name


def _paired_events(a: date, a_time: str | None, b: date, b_time: str | None) -> tuple[str, str]:
    """Show times when they can distinguish events on the same date."""
    if a == b and a_time and b_time and a_time != b_time:
        return f"{a} at {a_time}", f"{b} at {b_time}"
    return str(a), str(b)


class _Run:
    """The state of one evaluation."""

    def __init__(self, case: dict[str, Any], record: dict[str, Any], limits: dict[str, Any] | None,
                 *, consumer: dict[str, Any] | None = None, consumer_index: int | None = None):
        self.case, self.record, self.limits = case, record, limits
        self.consumer = consumer
        self.consumer_index = consumer_index
        self.consent = (consumer or {}).get("consent") or {}
        self.statement = (consumer or {}).get("statement") or {}

    def missing(self, field: str) -> None:
        if self.consumer_index is not None and field.split(".", 1)[0] in _CONSUMER_FIELDS:
            field = f"consumers.{self.consumer_index}.{field}"
        entry = {"field": field, "reason": "needed by this rule and not recorded"}
        if entry not in self.record["missing_facts"]:
            self.record["missing_facts"].append(entry)

    def add(self, rule_id: str, outcome: str, message: str, unknown: list[str] | tuple[str, ...] = ()) -> str:
        if outcome == "unable_to_determine":
            for field in unknown:
                self.missing(field)
        if self.consumer_index is not None and len(self.case["consumers"]) > 1:
            label = _message_id(self.consumer["id"]) or str(self.consumer_index + 1)
            message = f"{message.removesuffix('.')} (consumer {label})."
        self.record["rule_results"].append({
            "rule_id": rule_id, "outcome": outcome, "basis": "regulatory", "message": message,
        })
        return outcome

    def verdict(self, rule_id: str, passed: str, missing: str, unknown: list[str], *,
                failure: str | None = None, review: str | None = None) -> str:
        """A recorded failure wins, then an unrecorded fact, then a point that a reviewer judges."""
        if failure:
            outcome, message = "not_satisfied", failure
        elif unknown:
            outcome, message = "unable_to_determine", missing
        elif review:
            outcome, message = "review_required", review
        else:
            outcome, message = "satisfied", passed
        return self.add(rule_id, outcome, message, unknown)

    def records(self, *, include_exempt: bool = True) -> list[tuple[int, dict[str, Any], bool]]:
        """The electronic records that can be a required record: (index, record, recorded as required)."""
        return [(i, r, r.get("required_record") is True)
                for i, r in enumerate(self.case.get("electronic_records") or [])
                if r.get("required_record") is not False
                and (include_exempt or not r.get("consent_exemption_cite"))
                and (self.consumer is None or "recipients" not in r or self.consumer.get("id") in r["recipients"])]

    def only_electronic(self, *, include_exempt: bool = False) -> list[tuple[int, dict[str, Any], bool]]:
        """The records that can be a required record given only electronically: (index, record, recorded as both)."""
        return [(i, r, sure and r.get("electronic_only") is True)
                for i, r, sure in self.records(include_exempt=include_exempt) if r.get("electronic_only") is not False]

    def first_only_electronic(self) -> tuple[date | None, str | None, dict[str, Any] | None]:
        return _earliest([r for _, r, sure in self.only_electronic() if sure and r.get("date")])


def _earliest(items: list[dict[str, Any]]) -> tuple[date | None, str | None, dict[str, Any] | None]:
    """Find the first record. The earliest time is unknown when a record of that date has no time."""
    dates = [_d(r, "date") for r in items]
    if not dates:
        return None, None, None
    first = min(d for d in dates if d)
    first_day = [r for r in items if _d(r, "date") == first]
    if all(r.get("time") for r in first_day):
        item = min(first_day, key=lambda r: r["time"])
        return first, item["time"], item
    return first, None, first_day[0]


def _before(a_date: date | None, a_time: str | None, b_date: date | None, b_time: str | None,
            flag: bool | None = None) -> bool | None:
    """True when event A is before event B, False when after, None when the order is not recorded.
    A date gives no order within one day: the same date needs two different times or the order flag."""
    if a_date and b_date and a_date != b_date:
        return a_date < b_date
    if a_date and b_date and a_time and b_time and a_time != b_time:
        return a_time < b_time
    return flag


def _unclear_record(index: int, record: dict[str, Any], names: tuple[str, ...]) -> list[str]:
    return [f"electronic_records.{index}.{n}" for n in names if record.get(n) is None]


def _coverage(run: _Run) -> str:
    case = run.case
    rule_id = "ESIGN-COVERAGE"
    purpose = case.get("primary_purpose")
    prior = case.get("prior_consent") or {}
    prior_date = _d(prior, "date")
    exclusions = (
        (case.get("recipient_is_individual") is False, "The case records no individual recipient or representative of one."),
        (purpose in ("agricultural", "business"), f"The recorded primary loan purpose is {purpose}."),
        (case.get("writing_required") is False, "The case records no requirement to give the information in writing."),
        (case.get("electronic_record_used") is False, "The lender used no electronic record to give the required information."),
        (case.get("in_interstate_commerce") is False, "The transaction is outside interstate and foreign commerce."),
    )
    for excluded, message in exclusions:
        if excluded:
            return run.add(rule_id, "does_not_apply", message)
    if run.limits is not None and prior_date and prior.get("permitted_by_law") is True:
        cutoff = as_date(run.limits["prior_consent_before"], "prior_consent_before")
        if prior_date < cutoff:
            return run.add(rule_id, "does_not_apply", f"Consent permitted by law is dated {prior_date}, before {cutoff}.")
    facts = {
        "recipient_is_individual": "The case lacks the recipient's status as an individual or representative.",
        "primary_purpose": "The primary loan purpose is unrecorded.",
        "writing_required": "The case does not show whether the information was required in writing.",
        "electronic_record_used": "The case does not show whether the lender used an electronic record.",
    }
    unknown = [name for name in facts if case.get(name) is None]
    if unknown:
        return run.add(rule_id, "unable_to_determine", facts[unknown[0]], unknown)
    return run.add(rule_id, "applies", "The required record went electronically to an individual or representative for a personal, family, or household loan.")


def _consent_affirmative(run: _Run) -> None:
    consent = run.consent
    rule_id = _CONSENT_ID
    candidates = run.only_electronic()
    if not candidates and run.records():
        run.add(rule_id, "does_not_apply", _PAPER_OR_EXEMPT)
        return
    if consent.get("given") is False:
        run.add(rule_id, "not_satisfied", "The case records that the consumer gave no consent.")
        return
    given, affirmative = consent.get("given"), consent.get("affirmative")
    when = _d(consent, "date")
    when_time = consent.get("time")
    unknown = [f"consent.{n}" for n, v in (("given", given), ("affirmative", affirmative), ("date", when)) if v is None]
    missing = "The case lacks delivery facts for the required records."
    late_records = []
    unordered_records = []
    if not candidates:
        unknown.append("electronic_records")
    for index, item, sure in candidates:
        sent = _d(item, "date")
        first = _before(when, when_time, sent, item.get("time"), consent.get("given_before_record"))
        if sent and when and first is True:
            continue
        if sent and when and sure and first is False:
            late_records.append(item)
        elif sent and when and first is None:
            # The same date with no recorded order is not compliance.
            unknown += [f"electronic_records.{index}.time", "consent.time"]
            unknown += _unclear_record(index, item, ("required_record", "electronic_only"))
            unordered_records.append(item)
        else:
            unknown += _unclear_record(index, item, ("date", "required_record", "electronic_only"))
            missing = f"The date or delivery status of {_record_ref(item)} is unrecorded."
    if unordered_records:
        item = unordered_records[0]
        missing = f"Consent and {_record_ref(item)} share the date {when} without a recorded order."
    if given is None:
        missing = "The case does not show whether the consumer consented."
    elif affirmative is None:
        missing = "The case does not show whether consent was affirmative."
    elif when is None:
        missing = "The consent date is unrecorded."
    failure = "The case records consent that was not affirmative." if affirmative is False else None
    passed = "The recorded order puts affirmative consent before electronic delivery."
    if late_records:
        sent, sent_time, item = _earliest(late_records)
        consent_date, record_date = _paired_events(when, when_time, sent, sent_time)
        failure = f"Consent dated {consent_date} followed {_record_ref(item)} dated {record_date}."
    elif when:
        sent, sent_time, item = run.first_only_electronic()
        if sent:
            consent_date, record_date = _paired_events(when, when_time, sent, sent_time)
            passed = f"Affirmative consent dated {consent_date} preceded {_record_ref(item)} dated {record_date}."
    run.verdict(rule_id, passed, missing, unknown, failure=failure)


def _consent_not_withdrawn(run: _Run) -> None:
    withdrawal = (run.consumer or {}).get("withdrawal") or {}
    rule_id = "ESIGN-CONSENT-NOT-WITHDRAWN"
    elected = withdrawal.get("elected_after_change_failure") is True
    withdrew = True if elected else withdrawal.get("withdrew")
    if withdrew is False:
        run.add(rule_id, "satisfied", "The case records that the consumer has not withdrawn such consent.")
        return
    if withdrew is None:
        run.add(rule_id, "unable_to_determine", "The case does not show whether the consumer withdrew consent.",
                ["withdrawal.withdrew"])
        return
    received, effective = _d(withdrawal, "received_date"), _d(withdrawal, "effective_date")
    unknown = [] if received else ["withdrawal.received_date"]
    missing = "The case lacks the withdrawal receipt date."
    if not run.case.get("electronic_records"):
        unknown.append("electronic_records")
        if received:
            missing = f"The case lacks delivery records for the withdrawal received on {received}."
    failure = review = None
    last = None
    for index, item, sure in run.only_electronic():
        sent = _d(item, "date")
        # A record of the same day counts as a later record: the order in one day is not recorded.
        if sent and received and sent < received and not (effective and sent >= effective):
            if last is None or sent > _d(last, "date"):
                last = item
            continue
        if sure and sent and effective and sent >= effective:
            failure = failure or f"The lender sent {_record_ref(item, dated=True)} with withdrawal in effect from {effective}."
        elif sure and sent and received:
            review = review or f"A reviewer checks {_record_ref(item, dated=True)} against the withdrawal received on {received}."
        else:
            unknown += _unclear_record(index, item, ("date", "required_record", "electronic_only"))
            if received:
                missing = f"The case lacks delivery facts for {_record_ref(item)} relative to the withdrawal received on {received}."
    passed = f"The case lists no required electronic-only record on or after withdrawal receipt on {received}."
    if last:
        passed = f"The last listed electronic-only delivery, {_record_ref(last, dated=True)}, preceded withdrawal receipt on {received}."
    run.verdict(rule_id, passed, missing, unknown, failure=failure, review=review)


def _order(statement: dict[str, Any], consent: dict[str, Any], prefix: str) -> tuple[bool | None, list[str]]:
    """(True when the statement was before the consent, False when after, None when not recorded; the missing facts)."""
    if consent.get("given") is False:
        return None, ["consent.given"]
    recorded = statement.get("given_before_consent")
    shown, agreed = _d(statement, "date"), _d(consent, "date")
    by_date: bool | None = None
    if shown and agreed:
        if shown != agreed:
            by_date = shown < agreed
        elif statement.get("time") and consent.get("time") and statement["time"] != consent["time"]:
            by_date = statement["time"] < consent["time"]
    if recorded is False or by_date is False:
        return False, []
    if recorded is True or by_date is True:
        return True, []
    missing = [name for name, value in ((f"{prefix}.date", shown), ("consent.date", agreed)) if value is None]
    return None, missing or [f"{prefix}.given_before_consent"]


def _statement_rule(run: _Run, rule_id: str, passed: str, missing: str, unknown: list[str], *,
                    failure: str | None = None) -> None:
    """A rule on the statement before consent. No statement fails it; an unrecorded statement does not meet it."""
    provided = run.statement.get("provided")
    if provided is False:
        run.add(rule_id, "not_satisfied", "The lender gave no consent statement.")
        return
    if not provided:
        missing = "The case does not show whether the lender gave a consent statement."
    run.verdict(rule_id, passed, missing, ([] if provided else ["statement.provided"]) + unknown, failure=failure)


def _flag(run: _Run, rule_id: str, name: str, passed: str, failed: str, missing: str) -> None:
    value = run.statement.get(name)
    _statement_rule(run, rule_id, passed, missing, [] if value is not None else [f"statement.{name}"],
                    failure=failed if value is False else None)


def _statement_content(run: _Run, suffix: str, name: str, subject: str) -> None:
    _flag(run, f"ESIGN-STATEMENT-{suffix}", name,
          f"The consent statement covers {subject}.",
          f"The consent statement omits {subject}.",
          f"The case does not show whether the consent statement covers {subject}.")


def _statement_order_message(name: str, statement: dict[str, Any], consent: dict[str, Any], before: bool | None) -> str:
    shown, agreed = _d(statement, "date"), _d(consent, "date")
    if before is None:
        if consent.get("given") is False:
            return f"The case records no consent to compare with the {name}."
        if shown and agreed:
            return f"The {name} and consent share the date {shown} without a recorded order."
        missing = name if shown is None else "consent"
        return f"The case lacks the date of the {missing}."
    if shown and agreed and _before(shown, statement.get("time"), agreed, consent.get("time")) is before:
        shown_at, agreed_at = _paired_events(shown, statement.get("time"), agreed, consent.get("time"))
        relation = "preceded" if before else "followed"
        return f"The {name} dated {shown_at} {relation} consent dated {agreed_at}."
    relation = "before consent" if before else "at or after consent"
    if shown and agreed:
        return f"The case places the {name} dated {shown} {relation} dated {agreed}."
    return f"The case places the {name} {relation}."


def _statement_timing(run: _Run) -> None:
    before, unknown = _order(run.statement, run.consent, "statement")
    message = _statement_order_message("consent statement", run.statement, run.consent, before)
    _statement_rule(run, "ESIGN-STATEMENT-TIMING", message, message, unknown,
                    failure=message if before is False else None)


def _withdrawal_right(run: _Run) -> None:
    terms = run.case.get("withdrawal_terms")
    right, stated = run.statement.get("states_withdrawal_right"), run.statement.get("withdrawal_terms_stated")
    unknown = [] if right is not None else ["statement.states_withdrawal_right"]
    missing = "The case does not show whether the consent statement covers the right to withdraw."
    failure = "The consent statement omits the right to withdraw consent." if right is False else None
    if terms is None:
        unknown.append("withdrawal_terms")
        if right is not None:
            missing = "The case lacks the withdrawal terms to compare with the consent statement."
    elif terms:
        if stated is None:
            unknown.append("statement.withdrawal_terms_stated")
            if right is not None:
                missing = "The case does not show which withdrawal terms the consent statement disclosed."
        else:
            omitted = next((term for term in terms if term["id"] not in stated), None)
            if omitted and not failure:
                failure = f"The consent statement omits a withdrawal {omitted['kind']}."
    _statement_rule(run, "ESIGN-STATEMENT-WITHDRAWAL-RIGHT",
                    "The consent statement covers the withdrawal right and all recorded withdrawal terms.",
                    missing, unknown, failure=failure)


def _consent_scope(run: _Run) -> None:
    scope, identified = run.statement.get("consent_scope"), run.statement.get("categories_identified")
    unknown = [] if scope is not None else ["statement.consent_scope"]
    if scope == "identified_categories" and identified is None:
        unknown.append("statement.categories_identified")
    passed = "The consent statement limits consent to one transaction."
    missing = "The case lacks the consent scope stated to the consumer."
    failure = "The consent statement gives no consent scope." if scope == "not_stated" else None
    if scope == "identified_categories":
        passed = "The consent statement identifies the categories of records covered by consent."
        missing = "The case does not show whether the consent statement identifies the record categories."
        if identified is False:
            failure = "The consent statement refers to categories of records without identifying them."
    _statement_rule(run, "ESIGN-STATEMENT-CONSENT-SCOPE",
                    passed, missing, unknown, failure=failure)


def _hardware_statement(run: _Run) -> None:
    statement = (run.consumer or {}).get("hardware_statement") or {}
    rule_id = "ESIGN-HARDWARE-SOFTWARE-STATEMENT"
    provided = statement.get("provided")
    if provided is False:
        run.add(rule_id, "not_satisfied", "The lender gave no requirements statement.")
        return
    before, unknown = _order(statement, run.consent, "hardware_statement")
    message = _statement_order_message("requirements statement", statement, run.consent, before)
    missing = message
    if provided is None:
        unknown.append("hardware_statement.provided")
        missing = "The case does not show whether the lender gave the requirements statement."
    omitted, unrecorded = _requirements_content(statement, "hardware_statement", unknown)
    if unrecorded and before is True and provided is not None:
        missing = f"The case does not show whether the requirements statement covers {unrecorded}."
    failure = message if before is False else None
    if omitted and not failure:
        failure = f"The requirements statement omits {omitted}."
    run.verdict(rule_id, message, missing, unknown, failure=failure)


def _requirements_content(statement: dict[str, Any], prefix: str, unknown: list[str]) -> tuple[str | None, str | None]:
    omitted = unrecorded = None
    for field, subject in (("states_access_requirements", "access requirements"),
                           ("states_retention_requirements", "retention requirements")):
        value = statement.get(field)
        if value is False:
            omitted = omitted or subject
        elif value is None:
            unknown.append(f"{prefix}.{field}")
            unrecorded = unrecorded or subject
    return omitted, unrecorded


def _access_demonstration(run: _Run) -> None:
    consent = run.consent
    rule_id = "ESIGN-ACCESS-DEMONSTRATION"
    records = run.records(include_exempt=False)
    if not records and run.records():
        # Each required record is exempt, so there is no form for which to show access.
        return
    manner, confirmed = consent.get("manner"), consent.get("electronic_confirmation")
    shows = consent.get("shows_access")
    if shows is False:
        run.add(rule_id, "not_satisfied", "The recorded access demonstration failed.")
        return
    if manner in ("paper", "oral") and confirmed is False:
        run.add(rule_id, "not_satisfied", f"The case records {manner} consent without electronic confirmation.")
        return
    unknown = [] if consent.get("given") else ["consent.given"]
    missing = "The case does not show whether the consumer consented."
    review = None
    confirmation = None
    if manner is None:
        unknown.append("consent.manner")
        missing = "The form of consent is unrecorded."
    elif manner != "electronic":
        if confirmed is None:
            unknown.append("consent.electronic_confirmation")
            missing = f"The case does not show whether the consumer confirmed {manner} consent electronically."
        else:
            # A confirmation after the first record that was only electronic is for a reviewer.
            confirmation = _d(consent, "confirmation_date")
            first, first_time, item = run.first_only_electronic()
            if confirmation is None:
                unknown.append("consent.confirmation_date")
                missing = "The electronic confirmation date is unrecorded."
            elif first:
                early = _before(confirmation, consent.get("confirmation_time"), first, first_time,
                                consent.get("confirmation_before_record"))
                if early is False:
                    confirmed_at, record_at = _paired_events(confirmation, consent.get("confirmation_time"), first, first_time)
                    review = f"A reviewer checks confirmation dated {confirmed_at} after {_record_ref(item)} dated {record_at}."
                elif early is None:
                    unknown += ["consent.confirmation_time", "consent.confirmation_before_record"]
                    missing = f"Confirmation and {_record_ref(item)} share the date {first} without a recorded order."
    used = consent.get("form_used")
    if used is None:
        unknown.append("consent.form_used")
        missing = "The electronic form used for the access demonstration is unrecorded."
    if not records:
        unknown.append("electronic_records")
        missing = "The case lacks electronic records to compare with the access demonstration."
    for index, item, _ in records:
        form = item.get("electronic_form")
        if form is None:
            unknown.append(f"electronic_records.{index}.electronic_form")
            missing = f"The electronic form of {_record_ref(item)} is unrecorded."
        elif used is not None and form != used:
            review = review or f"A reviewer checks whether the demonstration shows access to the different form of {_record_ref(item)}."
    if shows is None and not review:
        unknown.append("consent.shows_access")
        if len(unknown) == 1:
            missing = "The access demonstration result is unrecorded."
    event = "Electronic consent" if manner == "electronic" else "Electronic confirmation"
    when = _d(consent, "date") if manner == "electronic" else confirmation
    date_text = f" dated {when}" if when else ""
    passed = f"{event}{date_text} showed access in the recorded delivery form."
    run.verdict(rule_id, passed, missing, unknown, review=review)


def _next_record(run: _Run, change_date: date | None) -> tuple[date | None, str | None, dict[str, Any] | None, list[str]]:
    """The date and time of the next electronic record on or after the change, and the facts that can hide an earlier one."""
    unknown = [] if change_date else ["change.date"]
    if not run.case.get("electronic_records"):
        unknown.append("electronic_records")
    later = []
    for index, item, _ in run.records():
        sent = _d(item, "date")
        if sent is None:
            unknown.append(f"electronic_records.{index}.date")
        elif change_date and sent >= change_date:
            later.append(item)
    return (*_earliest(later), unknown)


def _change_statement(run: _Run, change: dict[str, Any]) -> None:
    statement = change.get("revised_statement") or {}
    rule_id = _CHANGE_IDS[0]
    provided = statement.get("provided")
    if provided is False:
        run.add(rule_id, "not_satisfied", "The lender gave no revised statement.")
        return
    sent = _d(statement, "date")
    later, later_time, item, unknown = _next_record(run, _d(change, "date"))
    missing = "The case lacks the change date or delivery dates needed to place the revised statement."
    unknown += [f"change.revised_statement.{n}" for n, v in (("provided", provided), ("date", sent)) if v is None]
    omitted, unrecorded = _requirements_content(statement, "change.revised_statement", unknown)
    failure = f"The revised statement omits {omitted}." if omitted else None
    passed = f"The revised statement is dated {sent} and the case lists no subsequent electronic record."
    if sent and later:
        early = _before(sent, statement.get("time"), later, later_time, statement.get("given_before_next_record"))
        shown_at, record_at = _paired_events(sent, statement.get("time"), later, later_time)
        if early is False:
            failure = f"The revised statement dated {shown_at} came at or after {_record_ref(item)} dated {record_at}."
        elif early is None:
            unknown += ["change.revised_statement.time", "change.revised_statement.given_before_next_record"]
            missing = f"The revised statement and {_record_ref(item)} share the date {sent} without a recorded order."
        else:
            passed = f"The revised statement dated {shown_at} preceded {_record_ref(item)} dated {record_at}."
    if provided is None:
        missing = "The case does not show whether the lender gave the revised statement."
    elif sent is None:
        missing = "The revised statement date is unrecorded."
    elif unrecorded:
        missing = f"The case does not show whether the revised statement covers {unrecorded}."
    run.verdict(rule_id, passed, missing, unknown, failure=failure)


def _change_withdrawal_terms(run: _Run, change: dict[str, Any]) -> None:
    statement = change.get("revised_statement") or {}
    applied = change.get("applied_withdrawal_terms")
    provided, right = statement.get("provided"), statement.get("states_withdrawal_right")
    unknown = [f"change.revised_statement.{n}" for n, v in (("provided", provided), ("states_withdrawal_right", right))
               if v is None]
    missing = "The case does not show whether the revised statement covers the right to withdraw."
    failure = None
    if provided is False:
        failure = "The lender gave no revised statement."
    elif right is False:
        failure = "The revised statement omits the right to withdraw consent."
    if applied is None:
        unknown.append("change.applied_withdrawal_terms")
        if provided is not None and right is not None:
            missing = "The case lacks the withdrawal terms applied after the change."
    elif applied:
        if not failure and any(t["kind"] == "fee" for t in applied):
            failure = "The lender applied a withdrawal fee after the change."
        # A first statement that was not given disclosed nothing.
        first = [] if run.statement.get("provided") is False else run.statement.get("withdrawal_terms_stated")
        if first is None:
            unknown.append("statement.withdrawal_terms_stated")
            if provided is not None and right is not None:
                missing = "The case does not show which withdrawal terms the consent statement disclosed."
        else:
            undisclosed = next((term for term in applied if term["id"] not in first), None)
            if undisclosed and not failure:
                failure = f"The lender applied a withdrawal {undisclosed['kind']} absent from the consent statement."
    passed = "The revised statement covers withdrawal and the case records no applied withdrawal terms."
    if applied:
        passed = "The revised statement covers withdrawal and the lender applied only previously disclosed conditions or consequences."
    run.verdict(_CHANGE_IDS[1], passed, missing, unknown, failure=failure)


def _change_demonstration(run: _Run, change: dict[str, Any]) -> None:
    confirmation = change.get("new_confirmation") or {}
    rule_id = _CHANGE_IDS[2]
    given, shows = confirmation.get("given_electronically"), confirmation.get("shows_access")
    if given is False:
        run.add(rule_id, "not_satisfied", "The case records no electronic reconfirmation after the change.")
        return
    if shows is False:
        run.add(rule_id, "not_satisfied", "The recorded access demonstration after the change failed.")
        return
    sent, when = _d(confirmation, "date"), confirmation.get("time")
    changed = _d(change, "date")  # An unrecorded change date is already a missing fact of _next_record.
    later, later_time, item, unknown = _next_record(run, changed)
    missing = "The case lacks the change date or delivery dates needed to place the new confirmation."
    unknown += [f"change.new_confirmation.{n}" for n, v in (("given_electronically", given), ("shows_access", shows),
                                                             ("date", sent)) if v is None]
    revised = change.get("revised_statement") or {}
    failure = None
    if sent:
        # The confirmation follows the change, follows the revised statement and comes before the next record.
        steps = [(changed, change.get("time"), "after_change", ["change.time"], "the change"),
                 (_d(revised, "date"), revised.get("time"), "after_revised_statement", ["change.revised_statement.time"],
                  "the revised statement"),
                 (later, later_time, "before_next_record", [], _record_ref(item) if item else "the next record")]
        if revised.get("provided") is False:
            steps.pop(1)  # No revised statement gives no order. The statement rule fails.
        for other, other_time, flag, names, event in steps:
            if other is None:
                if flag == "after_revised_statement":
                    unknown.append("change.revised_statement.date")
                    missing = "The case lacks the revised statement date to compare with the new confirmation."
                continue
            recorded = confirmation.get(flag)
            if flag == "before_next_record":
                in_order = _before(sent, when, other, other_time, recorded)
            else:
                in_order = _before(other, other_time, sent, when, recorded)
            if in_order is False:
                confirmed_at, other_at = _paired_events(sent, when, other, other_time)
                relation = "at or after" if flag == "before_next_record" else "at or before"
                failure = failure or f"New confirmation dated {confirmed_at} came {relation} {event} dated {other_at}."
            elif in_order is None:
                unknown += [*names, "change.new_confirmation.time", f"change.new_confirmation.{flag}"]
                missing = f"New confirmation and {event} share the date {sent} without a recorded order."
    if given is None:
        missing = "The case does not show whether the consumer confirmed electronically after the change."
    elif shows is None:
        missing = "The access demonstration result after the change is unrecorded."
    elif sent is None:
        missing = "The new confirmation date is unrecorded."
    passed = f"New electronic confirmation dated {sent} showed access after the change dated {changed}."
    if later:
        confirmed_at, record_at = _paired_events(sent, when, later, later_time) if sent else (sent, later)
        passed = f"New confirmation dated {confirmed_at} showed access before {_record_ref(item)} dated {record_at}."
    run.verdict(rule_id, passed, missing, unknown, failure=failure)


def _changes(run: _Run) -> None:
    change = (run.consumer or {}).get("change") or {}
    occurred = change.get("occurred")
    if occurred is True:
        _change_statement(run, change)
        _change_withdrawal_terms(run, change)
        _change_demonstration(run, change)
        return
    for rule_id in _CHANGE_IDS:
        if occurred is False:
            run.add(rule_id, "does_not_apply", "The case records no hardware or software requirements change with a material risk.")
        else:
            run.add(rule_id, "unable_to_determine", "The case does not show whether a requirements change created a material risk.",
                    ["change.occurred"])


def _receipt_acknowledgment(run: _Run) -> None:
    rule_id = "ESIGN-RECEIPT-ACKNOWLEDGMENT"
    records = run.case.get("electronic_records") or []
    unknown = [] if records else ["electronic_records"]
    applies = False
    failure = None
    missing = "The case lacks electronic records to check for receipt verification or acknowledgment."
    passed = "The electronic method gave the recorded verification or acknowledgment of receipt for each applicable record."
    for index, item in enumerate(records):
        required = item.get("required_by_prior_law")
        if required is None:
            unknown.append(f"electronic_records.{index}.required_by_prior_law")
            missing = f"The case does not show whether a pre-E-SIGN law expressly requires delivery of {_record_ref(item)} by a specified receipt method."
        elif required:
            applies = True
            given = item.get("method_provided_it")
            if given is None:
                unknown.append(f"electronic_records.{index}.method_provided_it")
                missing = f"The case lacks the verification or acknowledgment of receipt for {_record_ref(item, dated=True)}."
            elif not given:
                failure = failure or f"The electronic method gave no required verification or acknowledgment of receipt for {_record_ref(item, dated=True)}."
            elif len(records) == 1:
                passed = f"The electronic method gave the required verification or acknowledgment of receipt for {_record_ref(item, dated=True)}."
    if not applies and not unknown:
        run.add(rule_id, "does_not_apply", "No listed record is subject to a pre-E-SIGN law that expressly requires delivery by a specified receipt method.")
        return
    run.verdict(rule_id, passed, missing, unknown, failure=failure)


def _oral_communication(run: _Run) -> None:
    rule_id = "ESIGN-ORAL-COMMUNICATION"
    candidates = run.only_electronic(include_exempt=True)
    unknown = [] if run.case.get("electronic_records") else ["electronic_records"]
    failure = review = None
    missing = "The case lacks electronic records to check for oral communications or recordings."
    for index, item, sure in candidates:
        form, permitted = item.get("form"), item.get("oral_permitted_by_other_law")
        if form is None:
            unknown.append(f"electronic_records.{index}.form")
            missing = f"The form of {_record_ref(item, dated=True)} is unrecorded."
        elif form not in _ORAL:
            continue
        elif not sure:
            unknown += _unclear_record(index, item, ("required_record", "electronic_only"))
            missing = f"The required or electronic-only status of {_record_ref(item, dated=True)} is unrecorded."
        elif permitted is None:
            unknown.append(f"electronic_records.{index}.oral_permitted_by_other_law")
            missing = f"The case does not show whether another law permits the oral form of {_record_ref(item, dated=True)}."
        elif permitted:
            review = review or f"A reviewer checks the recorded legal permission for the oral form of {_record_ref(item, dated=True)}."
        else:
            failure = failure or f"The lender used an {form.replace('_', ' ')} for {_record_ref(item, dated=True)} without permission under another law."
    run.verdict(rule_id, "The case lists no oral communication or recording for required electronic-only delivery.",
                missing, unknown, failure=failure, review=review)


def _record_retainable(run: _Run) -> None:
    rule_id = "ESIGN-RECORD-RETAINABLE"
    candidates = run.records()
    unknown = [] if candidates else ["electronic_records"]
    missing = "The case lacks electronic records to check for retention and reproduction."
    passed = "Each listed required electronic record could be kept and reproduced accurately."
    for index, item, sure in candidates:
        kept = item.get("retainable")
        if kept is True:
            if len(candidates) == 1:
                passed = f"Parties could keep and accurately reproduce {_record_ref(item, dated=True)}."
            continue
        if kept is False and sure:
            ref = _record_ref(item, dated=True, index=index)
            run.add(rule_id, "review_required", f"An entitled party could not keep or accurately reproduce {ref}.")
            return
        unknown += _unclear_record(index, item, ("retainable", "required_record"))
        if kept is False:
            missing = f"The case does not show whether {_record_ref(item, dated=True)} is required in writing."
        else:
            missing = f"The retention and reproduction result for {_record_ref(item, dated=True)} is unrecorded."
    run.verdict(rule_id, passed, missing, unknown)


def _consumer_rules(run: _Run) -> None:
    consented = run.consent.get("given") is not False
    _consent_affirmative(run)
    if consented:
        _consent_not_withdrawn(run)
    _statement_timing(run)
    _flag(run, "ESIGN-STATEMENT-CONSPICUOUS", "clear_and_conspicuous",
          "The case marks the consent statement as clear and conspicuous.",
          "The case marks the consent statement as failing the clear and conspicuous check.",
          "The case does not show whether the consent statement is clear and conspicuous.")
    _statement_content(run, "PAPER-OPTION", "states_paper_option", "the paper or nonelectronic option")
    _withdrawal_right(run)
    _consent_scope(run)
    _statement_content(run, "WITHDRAWAL-PROCEDURE", "describes_withdrawal_procedure", "the procedure to withdraw consent")
    _statement_content(run, "CONTACT-UPDATE", "describes_contact_update", "the procedure to update electronic contact information")
    _statement_content(run, "PAPER-COPY", "states_paper_copy_method", "how to get a paper copy after consent")
    _statement_content(run, "PAPER-COPY-FEE", "states_paper_copy_fee", "whether a paper copy fee applies")
    _hardware_statement(run)
    if consented:
        _access_demonstration(run)
        _changes(run)


def _evaluate_consumers(run: _Run, pack: Pack) -> None:
    case = run.case
    listed = case.get("consumers")
    count = case.get("electronic_recipient_count")
    recipient_ids = {recipient for _, item, _ in run.only_electronic(include_exempt=True)
                     for recipient in item.get("recipients", [])}
    if listed is None:
        # The single objects name no recipient. Match them to an ID only when it is unambiguous.
        named = recipient_ids or {recipient for _, item, _ in run.records() for recipient in item.get("recipients", [])}
        consumers = [dict(case, id=next(iter(named)) if len(named) == 1 else None)]
        incomplete = count not in (0, 1) or len(recipient_ids) > 1
    else:
        consumers = listed
        ids = {consumer["id"] for consumer in consumers}
        incomplete = count != len(ids) or len(ids) != len(consumers) or not recipient_ids <= ids
    if count == 0 and any(sure for _, _, sure in run.only_electronic()):
        incomplete = True
    if not consumers:
        if incomplete:
            run.add(_CONSENT_ID, "unable_to_determine", _INCOMPLETE_RECIPIENTS, ["electronic_recipient_count"])
        elif not run.only_electronic() and run.records():
            run.add(_CONSENT_ID, "does_not_apply", _PAPER_OR_EXEMPT)
        else:
            run.add(_CONSENT_ID, "unable_to_determine",
                    "The case lacks delivery facts for the required records.", ["electronic_records"])
        return

    results: dict[str, list[tuple[str | None, dict[str, Any]]]] = {}
    for index, consumer in enumerate(consumers):
        local = {"rule_results": [], "missing_facts": []}
        evaluation = _Run(case, local, run.limits, consumer=consumer,
                          consumer_index=index if listed is not None else None)
        _consumer_rules(evaluation)
        for fact in local["missing_facts"]:
            run.missing(fact["field"])
        for result in local["rule_results"]:
            results.setdefault(result["rule_id"], []).append((consumer.get("id") if listed is not None else None, result))

    for rule_id in pack.files["authorities"]["rules"]:
        if rule_id not in results:
            continue
        entries = results[rule_id]
        worst = min((result for _, result in entries), key=lambda result: _CONSUMER_OUTCOMES.index(result["outcome"]))
        if rule_id == _CONSENT_ID and incomplete and worst["outcome"] != "not_satisfied":
            run.add(rule_id, "unable_to_determine", _INCOMPLETE_RECIPIENTS, ["electronic_recipient_count"])
        else:
            run.record["rule_results"].append(worst)
        aggregate = run.record["rule_results"][-1]
        if listed is not None:
            aggregate["consumer_ids"] = list(dict.fromkeys(
                consumer_id for consumer_id, result in entries if result["outcome"] == aggregate["outcome"]
            ))


def evaluate_esign(case: dict[str, Any]) -> dict[str, Any]:
    """Evaluate a canonical ESIGN case without network or model calls."""
    if not isinstance(case, dict):
        raise EvaluatorValidationError("ESIGN input must be an object")
    pack = _pack()
    validate_instance(case, pack.input_schema, "canonical ESIGN input")
    review_date = as_date(case["review_date"], "review_date")
    record = base_record("esign", EVALUATOR_VERSION, pack, case, review_date)
    record["facts_used"].extend({"field": k, "value": v} for k, v in case.items() if k not in ("case_id", "evidence"))
    limits = threshold_record(pack.files["thresholds"], review_date)
    record["threshold_record"] = limits
    run = _Run(case, record, limits)

    coverage = _coverage(run)
    if coverage != "does_not_apply":
        _evaluate_consumers(run, pack)
        _receipt_acknowledgment(run)
        _oral_communication(run)
        _record_retainable(run)

    record["rule_results"] = [rule(**result) for result in record["rule_results"]]
    outcomes = {r["outcome"] for r in record["rule_results"]}
    status = "Determined"
    if coverage == "does_not_apply":
        classification, result = "Not Covered", "Not Applicable"
    elif coverage == "unable_to_determine":
        classification = status = "Unable To Determine"
        result = "Potential Issue" if "not_satisfied" in outcomes else "Unable To Determine"
    else:
        classification = "Covered"
        if "not_satisfied" in outcomes:
            result = "Non-Compliant"
        elif outcomes & {"unable_to_determine", "review_required"}:
            result = "Potential Issue"
            status = "Review Required" if "review_required" in outcomes else "Determined"
        else:
            result = "Compliant"
    finalize(record, classification, status, result)
    validate_instance(record, pack.decision_schema, "ESIGN decision record")
    return record
