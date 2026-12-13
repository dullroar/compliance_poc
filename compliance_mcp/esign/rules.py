"""Deterministic evaluator of consumer consent to electronic records (15 U.S.C. 7001, E-SIGN Act).

It follows the regime specification `specs/regimes/esign.md`. Each rule ID is a requirement ID of that file.
It reads recorded facts only. It does not read documents.
A fact that is not recorded is never compliance.
"""
from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Any

from compliance_common.decision import base_record, finalize, rule
from compliance_common.pack import EvaluatorValidationError, Pack, as_date, load_pack, threshold_record, validate_instance

EVALUATOR_VERSION = "0.1.6"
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
        self.record["rule_results"].append({
            "rule_id": rule_id, "outcome": outcome, "basis": "regulatory", "message": message,
        })
        return outcome

    def verdict(self, rule_id: str, message: str, failed: bool, unknown: list[str], review: bool = False) -> str:
        """A recorded failure wins, then an unrecorded fact, then a point that a reviewer judges."""
        if failed:
            outcome = "not_satisfied"
        elif unknown:
            outcome = "unable_to_determine"
        else:
            outcome = "review_required" if review else "satisfied"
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

    def first_only_electronic(self) -> tuple[date | None, str | None]:
        return _earliest([r for _, r, sure in self.only_electronic() if sure and r.get("date")])


def _earliest(items: list[dict[str, Any]]) -> tuple[date | None, str | None]:
    """The earliest date of the items, and its time. The time is None when a record of that date has no time."""
    dates = [_d(r, "date") for r in items]
    if not dates:
        return None, None
    first = min(d for d in dates if d)
    times = [r.get("time") for r in items if _d(r, "date") == first]
    return first, (min(times) if all(times) else None)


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
    message = "The consumer consent rules apply when a required record is given to a consumer as an electronic record."
    facts = ("recipient_is_individual", "primary_purpose", "writing_required", "electronic_record_used")
    removed = (any(case.get(n) is False for n in ("recipient_is_individual", "writing_required", "electronic_record_used"))
               or case.get("primary_purpose") in ("agricultural", "business")
               or case.get("in_interstate_commerce") is False)
    prior = case.get("prior_consent") or {}
    prior_date = _d(prior, "date")
    if run.limits is not None and prior_date and prior.get("permitted_by_law") is True:
        removed = removed or prior_date < as_date(run.limits["prior_consent_before"], "prior_consent_before")
    unknown = [n for n in facts if case.get(n) is None]
    outcome = "does_not_apply" if removed else ("unable_to_determine" if unknown else "applies")
    return run.add("ESIGN-COVERAGE", outcome, message, unknown)


def _consent_affirmative(run: _Run) -> None:
    consent = run.consent
    rule_id = _CONSENT_ID
    message = "The consumer consents affirmatively before the lender uses the electronic record (15 U.S.C. 7001(c)(1)(A))."
    candidates = run.only_electronic()
    if not candidates and run.records():
        run.add(rule_id, "does_not_apply", _PAPER_OR_EXEMPT)
        return
    if consent.get("given") is False:
        run.add(rule_id, "not_satisfied", "The case records that the consumer gave no consent.")
        return
    given, affirmative = consent.get("given"), consent.get("affirmative")
    when = _d(consent, "date")
    unknown = [f"consent.{n}" for n, v in (("given", given), ("affirmative", affirmative), ("date", when)) if v is None]
    failed = affirmative is False
    if not candidates:
        unknown.append("electronic_records")
    for index, item, sure in candidates:
        sent = _d(item, "date")
        first = _before(when, consent.get("time"), sent, item.get("time"), consent.get("given_before_record"))
        if sent and when and first is True:
            continue
        if sent and when and sure and first is False:
            failed = True
        elif sent and when and first is None:
            # The same date with no recorded order is not compliance.
            unknown += [f"electronic_records.{index}.time", "consent.time"]
            unknown += _unclear_record(index, item, ("required_record", "electronic_only"))
        else:
            unknown += _unclear_record(index, item, ("date", "required_record", "electronic_only"))
    run.verdict(rule_id, message, failed, unknown)


def _consent_not_withdrawn(run: _Run) -> None:
    withdrawal = (run.consumer or {}).get("withdrawal") or {}
    message = "The lender stops electronic delivery after a withdrawal of consent (15 U.S.C. 7001(c)(4))."
    elected = withdrawal.get("elected_after_change_failure") is True
    withdrew = True if elected else withdrawal.get("withdrew")
    if withdrew is False:
        run.add("ESIGN-CONSENT-NOT-WITHDRAWN", "satisfied", message)
        return
    if withdrew is None:
        run.add("ESIGN-CONSENT-NOT-WITHDRAWN", "unable_to_determine", message, ["withdrawal.withdrew"])
        return
    received, effective = _d(withdrawal, "received_date"), _d(withdrawal, "effective_date")
    unknown = [] if received else ["withdrawal.received_date"]
    if not run.case.get("electronic_records"):
        unknown.append("electronic_records")
    failed = review = False
    for index, item, sure in run.only_electronic():
        sent = _d(item, "date")
        # A record of the same day counts as a later record: the order in one day is not recorded.
        if sent and received and sent < received and not (effective and sent >= effective):
            continue
        if sure and sent and effective and sent >= effective:
            failed = True
        elif sure and sent and received:
            review = True
        else:
            unknown += _unclear_record(index, item, ("date", "required_record", "electronic_only"))
    run.verdict("ESIGN-CONSENT-NOT-WITHDRAWN", message, failed, unknown, review)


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


def _statement_rule(run: _Run, rule_id: str, message: str, failed: bool, unknown: list[str]) -> None:
    """A rule on the statement before consent. No statement fails it; an unrecorded statement does not meet it."""
    provided = run.statement.get("provided")
    if provided is False:
        run.add(rule_id, "not_satisfied", message)
        return
    run.verdict(rule_id, message, failed, ([] if provided else ["statement.provided"]) + unknown)


def _flag(run: _Run, rule_id: str, name: str, message: str) -> None:
    value = run.statement.get(name)
    _statement_rule(run, rule_id, message, value is False, [] if value is not None else [f"statement.{name}"])


def _statement_timing(run: _Run) -> None:
    before, unknown = _order(run.statement, run.consent, "statement")
    _statement_rule(run, "ESIGN-STATEMENT-TIMING", "The consumer gets the statement before consent (15 U.S.C. 7001(c)(1)(B)).",
                    before is False, unknown)


def _withdrawal_right(run: _Run) -> None:
    terms = run.case.get("withdrawal_terms")
    right, stated = run.statement.get("states_withdrawal_right"), run.statement.get("withdrawal_terms_stated")
    unknown = [] if right is not None else ["statement.states_withdrawal_right"]
    failed = right is False
    if terms is None:
        unknown.append("withdrawal_terms")
    elif terms:
        if stated is None:
            unknown.append("statement.withdrawal_terms_stated")
        else:
            failed = failed or not {t["id"] for t in terms} <= set(stated)
    _statement_rule(run, "ESIGN-STATEMENT-WITHDRAWAL-RIGHT",
                    "The statement gives the right to withdraw consent, with each condition, consequence and fee.",
                    failed, unknown)


def _consent_scope(run: _Run) -> None:
    scope, identified = run.statement.get("consent_scope"), run.statement.get("categories_identified")
    unknown = [] if scope is not None else ["statement.consent_scope"]
    if scope == "identified_categories" and identified is None:
        unknown.append("statement.categories_identified")
    failed = scope == "not_stated" or (scope == "identified_categories" and identified is False)
    _statement_rule(run, "ESIGN-STATEMENT-CONSENT-SCOPE",
                    "The statement says whether the consent is for one transaction or for identified categories of records.",
                    failed, unknown)


def _hardware_statement(run: _Run) -> None:
    statement = (run.consumer or {}).get("hardware_statement") or {}
    message = "The consumer gets the hardware and software requirements before consent (15 U.S.C. 7001(c)(1)(C)(i))."
    provided = statement.get("provided")
    if provided is False:
        run.add("ESIGN-HARDWARE-SOFTWARE-STATEMENT", "not_satisfied", message)
        return
    before, unknown = _order(statement, run.consent, "hardware_statement")
    if provided is None:
        unknown.append("hardware_statement.provided")
    names = ("states_access_requirements", "states_retention_requirements")
    unknown += [f"hardware_statement.{n}" for n in names if statement.get(n) is None]
    failed = before is False or any(statement.get(n) is False for n in names)
    run.verdict("ESIGN-HARDWARE-SOFTWARE-STATEMENT", message, failed, unknown)


def _access_demonstration(run: _Run) -> None:
    consent = run.consent
    message = "The consumer consents or confirms electronically in a manner that reasonably shows access (15 U.S.C. 7001(c)(1)(C)(ii))."
    records = run.records(include_exempt=False)
    if not records and run.records():
        # Each required record is exempt, so there is no form for which to show access.
        return
    manner, confirmed = consent.get("manner"), consent.get("electronic_confirmation")
    shows = consent.get("shows_access")
    if shows is False or (manner in ("paper", "oral") and confirmed is False):
        run.add("ESIGN-ACCESS-DEMONSTRATION", "not_satisfied", message)
        return
    unknown = [] if consent.get("given") else ["consent.given"]
    review = False
    if manner is None:
        unknown.append("consent.manner")
    elif manner != "electronic":
        if confirmed is None:
            unknown.append("consent.electronic_confirmation")
        else:
            # A confirmation after the first record that was only electronic is for a reviewer.
            confirmation = _d(consent, "confirmation_date")
            first, first_time = run.first_only_electronic()
            if confirmation is None:
                unknown.append("consent.confirmation_date")
            elif first:
                early = _before(confirmation, consent.get("confirmation_time"), first, first_time,
                                consent.get("confirmation_before_record"))
                if early is False:
                    review = True
                elif early is None:
                    unknown += ["consent.confirmation_time", "consent.confirmation_before_record"]
    used = consent.get("form_used")
    if used is None:
        unknown.append("consent.form_used")
    if not records:
        unknown.append("electronic_records")
    for index, item, _ in records:
        form = item.get("electronic_form")
        if form is None:
            unknown.append(f"electronic_records.{index}.electronic_form")
        elif used is not None and form != used:
            review = True
    if shows is None and not review:
        unknown.append("consent.shows_access")
    run.verdict("ESIGN-ACCESS-DEMONSTRATION", message, False, unknown, review)


def _next_record(run: _Run, change_date: date | None) -> tuple[date | None, str | None, list[str]]:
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
    message = "After a change with a material risk, the lender gives the revised requirements (15 U.S.C. 7001(c)(1)(D)(i))."
    provided = statement.get("provided")
    if provided is False:
        run.add(_CHANGE_IDS[0], "not_satisfied", message)
        return
    names = ("states_access_requirements", "states_retention_requirements")
    sent = _d(statement, "date")
    later, later_time, unknown = _next_record(run, _d(change, "date"))
    unknown += [f"change.revised_statement.{n}" for n, v in (("provided", provided), ("date", sent)) if v is None]
    unknown += [f"change.revised_statement.{n}" for n in names if statement.get(n) is None]
    failed = any(statement.get(n) is False for n in names)
    if sent and later:
        early = _before(sent, statement.get("time"), later, later_time, statement.get("given_before_next_record"))
        if early is False:
            failed = True
        elif early is None:
            unknown += ["change.revised_statement.time", "change.revised_statement.given_before_next_record"]
    run.verdict(_CHANGE_IDS[0], message, failed, unknown)


def _change_withdrawal_terms(run: _Run, change: dict[str, Any]) -> None:
    statement = change.get("revised_statement") or {}
    message = "The statement gives the right to withdraw with no fee and with no new condition or consequence."
    applied = change.get("applied_withdrawal_terms")
    provided, right = statement.get("provided"), statement.get("states_withdrawal_right")
    unknown = [f"change.revised_statement.{n}" for n, v in (("provided", provided), ("states_withdrawal_right", right))
               if v is None]
    failed = provided is False or right is False
    if applied is None:
        unknown.append("change.applied_withdrawal_terms")
    elif applied:
        failed = failed or any(t["kind"] == "fee" for t in applied)
        # A first statement that was not given disclosed nothing.
        first = [] if run.statement.get("provided") is False else run.statement.get("withdrawal_terms_stated")
        if first is None:
            unknown.append("statement.withdrawal_terms_stated")
        else:
            failed = failed or not {t["id"] for t in applied} <= set(first)
    run.verdict(_CHANGE_IDS[1], message, failed, unknown)


def _change_demonstration(run: _Run, change: dict[str, Any]) -> None:
    confirmation = change.get("new_confirmation") or {}
    message = "After the change, the consumer consents or confirms again electronically (15 U.S.C. 7001(c)(1)(D)(ii))."
    given, shows = confirmation.get("given_electronically"), confirmation.get("shows_access")
    if given is False or shows is False:
        run.add(_CHANGE_IDS[2], "not_satisfied", message)
        return
    sent, when = _d(confirmation, "date"), confirmation.get("time")
    changed = _d(change, "date")  # An unrecorded change date is already a missing fact of _next_record.
    later, later_time, unknown = _next_record(run, changed)
    unknown += [f"change.new_confirmation.{n}" for n, v in (("given_electronically", given), ("shows_access", shows),
                                                             ("date", sent)) if v is None]
    revised = change.get("revised_statement") or {}
    failed = False
    if sent:
        # The confirmation follows the change, follows the revised statement and comes before the next record.
        steps = [(changed, change.get("time"), "after_change", ["change.time"]),
                 (_d(revised, "date"), revised.get("time"), "after_revised_statement", ["change.revised_statement.time"]),
                 (later, later_time, "before_next_record", [])]
        if revised.get("provided") is False:
            steps.pop(1)  # No revised statement gives no order. The statement rule fails.
        for other, other_time, flag, names in steps:
            if other is None:
                if flag == "after_revised_statement":
                    unknown.append("change.revised_statement.date")
                continue
            recorded = confirmation.get(flag)
            if flag == "before_next_record":
                in_order = _before(sent, when, other, other_time, recorded)
            else:
                in_order = _before(other, other_time, sent, when, recorded)
            if in_order is False:
                failed = True
            elif in_order is None:
                unknown += [*names, "change.new_confirmation.time", f"change.new_confirmation.{flag}"]
    run.verdict(_CHANGE_IDS[2], message, failed, unknown)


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
            run.add(rule_id, "does_not_apply", "No change of the hardware or software requirements created a material risk.")
        else:
            run.add(rule_id, "unable_to_determine", "It is not recorded whether the requirements changed.",
                    ["change.occurred"])


def _receipt_acknowledgment(run: _Run) -> None:
    rule_id = "ESIGN-RECEIPT-ACKNOWLEDGMENT"
    message = "The electronic method gives the verification or acknowledgment of receipt that an older law requires."
    records = run.case.get("electronic_records") or []
    unknown = [] if records else ["electronic_records"]
    applies = failed = False
    for index, item in enumerate(records):
        required = item.get("required_by_prior_law")
        if required is None:
            unknown.append(f"electronic_records.{index}.required_by_prior_law")
        elif required:
            applies = True
            given = item.get("method_provided_it")
            if given is None:
                unknown.append(f"electronic_records.{index}.method_provided_it")
            elif not given:
                failed = True
    if not applies and not unknown:
        run.add(rule_id, "does_not_apply", "No record of the loan has such a requirement.")
        return
    run.verdict(rule_id, message, failed, unknown)


def _oral_communication(run: _Run) -> None:
    message = "An oral communication or a recording of one is not an electronic record (15 U.S.C. 7001(c)(6))."
    candidates = run.only_electronic(include_exempt=True)
    unknown = [] if run.case.get("electronic_records") else ["electronic_records"]
    failed = review = False
    for index, item, sure in candidates:
        form, permitted = item.get("form"), item.get("oral_permitted_by_other_law")
        if form is None:
            unknown.append(f"electronic_records.{index}.form")
        elif form not in _ORAL:
            continue
        elif not sure:
            unknown += _unclear_record(index, item, ("required_record", "electronic_only"))
        elif permitted is None:
            unknown.append(f"electronic_records.{index}.oral_permitted_by_other_law")
        elif permitted:
            review = True
        else:
            failed = True
    run.verdict("ESIGN-ORAL-COMMUNICATION", message, failed, unknown, review)


def _record_retainable(run: _Run) -> None:
    rule_id = "ESIGN-RECORD-RETAINABLE"
    candidates = run.records()
    unknown = [] if candidates else ["electronic_records"]
    for index, item, sure in candidates:
        kept = item.get("retainable")
        if kept is True:
            continue
        if kept is False and sure:
            run.add(rule_id, "review_required", "The case records a required electronic record that a party could not keep or reproduce.")
            return
        unknown += _unclear_record(index, item, ("retainable", "required_record"))
    message = ("The case lacks facts about whether a party could keep and reproduce each required electronic record."
               if unknown else "Each required electronic record can be kept and accurately reproduced.")
    run.verdict(rule_id, message, False, unknown)


def _consumer_rules(run: _Run) -> None:
    consented = run.consent.get("given") is not False
    _consent_affirmative(run)
    if consented:
        _consent_not_withdrawn(run)
    _statement_timing(run)
    _flag(run, "ESIGN-STATEMENT-CONSPICUOUS", "clear_and_conspicuous", "The statement is clear and conspicuous.")
    _flag(run, "ESIGN-STATEMENT-PAPER-OPTION", "states_paper_option",
          "The statement tells of each right or option to get the record on paper or in nonelectronic form.")
    _withdrawal_right(run)
    _consent_scope(run)
    _flag(run, "ESIGN-STATEMENT-WITHDRAWAL-PROCEDURE", "describes_withdrawal_procedure",
          "The statement describes the procedure to withdraw consent.")
    _flag(run, "ESIGN-STATEMENT-CONTACT-UPDATE", "describes_contact_update",
          "The statement describes the procedure to update the electronic contact information.")
    _flag(run, "ESIGN-STATEMENT-PAPER-COPY", "states_paper_copy_method",
          "The statement says how to get a paper copy after consent.")
    _flag(run, "ESIGN-STATEMENT-PAPER-COPY-FEE", "states_paper_copy_fee",
          "The statement says whether a fee applies to a paper copy.")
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
