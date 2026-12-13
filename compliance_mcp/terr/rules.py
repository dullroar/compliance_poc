"""Deterministic evaluator of loans and chartered territory (12 CFR 614.4070).

It follows the regime specification `specs/regimes/terr.md`. Each rule ID is a requirement ID of that file.

The facts come from the case. The evaluator does not read documents. A fact that is not recorded is never compliance.
A recorded failure wins over a missing fact.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from compliance_common.decision import base_record, finalize, rule
from compliance_common.pack import EvaluatorValidationError, Pack, as_date, load_pack, validate_instance

EVALUATOR_VERSION = "0.5.0"
PACK_DIR = Path(__file__).resolve().parent / "pack"

PASS, FAIL, UNKNOWN, NA = "satisfied", "not_satisfied", "unable_to_determine", "does_not_apply"
APPLIES = "applies"

WITHIN, PARTLY, WHOLLY = "wholly_within", "partly_outside", "wholly_outside"
_NOT_COVERED_TRANSACTIONS = ("loan_participation", "loan_sale", "loan_purchase", "lease")
_INSTITUTIONS = "similar_credit_institutions"

# A gap is the name of an unrecorded fact, or the name and its own reason.
Gap = str | tuple[str, str]
PLANNED_REASON = "date is after the date of the review"
# A verdict is (outcome, the unrecorded facts).
Verdict = tuple[str, list[Gap]]
Case = dict[str, Any]

_NO_INSTITUTION_MESSAGE = ("The lender recorded that no other Farm Credit institution provides similar credit there; "
                           "this review does not verify it.")


def _pack() -> Pack:
    return load_pack("terr", PACK_DIR, ("authorities",))


def validate_terr_rule_pack() -> None:
    _pack()


def validate_terr_decision_record(record: dict[str, Any]) -> None:
    validate_instance(record, _pack().decision_schema, "TERR decision record")


def _coverage(case: Case) -> Verdict:
    lender, transaction = case.get("lender_kind"), case.get("transaction_kind")
    if lender == "other" or transaction in _NOT_COVERED_TRANSACTIONS:
        return NA, []
    gaps = [name for name in ("lender_kind", "transaction_kind") if case.get(name) is None]
    return (UNKNOWN, gaps) if gaps else (APPLIES, [])


def _within(case: Case) -> Verdict:
    location = case.get("operations_location")
    if location is None:
        return UNKNOWN, ["operations_location"]
    return (APPLIES if location == WITHIN else NA), []


def _condition(case: Case, location: str, headquarters: str | None = None) -> Verdict | None:
    """None when the duty applies. Otherwise the verdict that the condition gives."""
    wanted = {"operations_location": location}
    if headquarters:
        wanted["headquarters_location"] = headquarters
    if any(case.get(name) not in (None, value) for name, value in wanted.items()):
        return NA, []
    gaps = [name for name in wanted if case.get(name) is None]
    return (UNKNOWN, gaps) if gaps else None


def _loan_is_made(case: Case) -> bool:
    """The loan is made when its date is recorded and is not after the date of the review."""
    loan_date = case.get("loan_date")
    return bool(loan_date) and as_date(loan_date, "loan_date") <= as_date(case["review_date"], "review_date")


def _institution_failures(case: Case, given: str, on: str) -> list[str]:
    """The IDs of the institutions with a refusal of a loan that is made, or a date after the date of the loan.

    Before the loan is made, a record of "not given" is an open condition and not a failure.
    """
    loan_date = case.get("loan_date")
    made = _loan_is_made(case)
    return [item["id"] for item in case.get(_INSTITUTIONS) or []
            if (made and item.get(given) is False)
            or (loan_date and item.get(on) and as_date(item[on], on) > as_date(loan_date, "loan_date"))]


def _planned(case: Case, item: dict[str, Any], on: str) -> bool:
    """A date after the date of the review is a planned notice or concurrence, not a record that it was given."""
    return bool(item.get(on)) and as_date(item[on], on) > as_date(case["review_date"], "review_date")


def _unrecorded_and_planned(case: Case, given: str, on: str) -> tuple[list[str], list[str]]:
    """The IDs of the institutions with no usable record, and of those with a planned date.

    An institution that fails the rule is in neither list.
    """
    failed = set(_institution_failures(case, given, on))
    unrecorded, planned = [], []
    for item in case.get(_INSTITUTIONS) or []:
        if item["id"] in failed:
            continue
        if _planned(case, item, on):
            planned.append(item["id"])
        elif item.get(given) is not True or item.get(on) is None:
            unrecorded.append(item["id"])
    return unrecorded, planned


def _approval(case: Case, given: str, on: str) -> Verdict:
    """Notice or concurrence of each listed institution, on or before the date of the loan."""
    if _institution_failures(case, given, on):
        return FAIL, []
    items = case.get(_INSTITUTIONS)
    # With no listed institution and a recorded finding that there is none, nobody is to be asked.
    if not items and case.get("no_institution_provides_similar_credit") is True:
        return NA, []
    gaps: list[Gap] = [] if items else [_INSTITUTIONS]
    if case.get("loan_date") is None:
        gaps.append("loan_date")
    date_unrecorded = False
    date_planned = False
    for item in items or []:
        # A "not given" record of a loan that is not made yet is an open condition.
        if item.get(given) is None or item.get(given) is False:
            gaps.append(given)
        if item.get(on) is None:
            date_unrecorded = True
        elif _planned(case, item, on):
            date_planned = True
    if date_unrecorded:
        gaps.append(on)
    elif date_planned:
        gaps.append((on, PLANNED_REASON))
    return (UNKNOWN, gaps) if gaps else (PASS, [])


def _recorded(case: Case, name: str, passing: Any) -> Verdict:
    value = case.get(name)
    if value is None:
        return UNKNOWN, [name]
    return (PASS if value == passing else FAIL), []


def _monitoring(case: Case) -> Verdict:
    if case.get("lender_monitors_out_of_territory_loans") is False:
        return FAIL, []
    return _recorded(case, "included_in_out_of_territory_monitoring", True)


# The location and headquarters condition of each duty rule.
_DUTY_CONDITIONS = {
    "TERR-PARTIAL-NOTICE": (PARTLY, "within"),
    "TERR-PARTIAL-CONCURRENCE": (PARTLY, "outside"),
    "TERR-OUTSIDE-CONCURRENCE": (WHOLLY,),
    "TERR-OUTSIDE-POLICY": (WHOLLY,),
    "TERR-OUTSIDE-VOLUME-SHIFT": (WHOLLY,),
    "TERR-OUTSIDE-DESIGNATION": (WHOLLY,),
    "TERR-OUTSIDE-MONITORING": (WHOLLY,),
}


def _duties(case: Case) -> list[tuple[str, Verdict]]:
    notice = lambda: _approval(case, "notice_given", "notice_date")  # noqa: E731
    concurrence = lambda: _approval(case, "concurrence_given", "concurrence_date")  # noqa: E731
    table = [
        ("TERR-PARTIAL-NOTICE", notice),
        ("TERR-PARTIAL-CONCURRENCE", concurrence),
        ("TERR-OUTSIDE-CONCURRENCE", concurrence),
        ("TERR-OUTSIDE-POLICY", lambda: _recorded(case, "policies_authorize_loan", True)),
        ("TERR-OUTSIDE-VOLUME-SHIFT",
         lambda: _recorded(case, "volume_shift_determination", "no_significant_shift")),
        ("TERR-OUTSIDE-DESIGNATION", lambda: _recorded(case, "designated_out_of_territory", True)),
        ("TERR-OUTSIDE-MONITORING", lambda: _monitoring(case)),
    ]
    return [(rule_id, _condition(case, *_DUTY_CONDITIONS[rule_id]) or verdict()) for rule_id, verdict in table]


_NOTICE_RULES = ("TERR-PARTIAL-NOTICE",)
_CONCURRENCE_RULES = ("TERR-PARTIAL-CONCURRENCE", "TERR-OUTSIDE-CONCURRENCE")


def _say(value: Any) -> str:
    return "not recorded" if value is None else str(value).replace("_", " ")


def _sentence(text: str) -> str:
    return text[:1].upper() + text[1:] + "."


def _approval_message(case: Case, rule_id: str, outcome: str) -> str:
    """The fact of the record for a notice or a concurrence rule."""
    kind = "notice" if rule_id in _NOTICE_RULES else "concurrence"
    given, on = f"{kind}_given", f"{kind}_date"
    items, loan_date = case.get(_INSTITUTIONS) or [], case.get("loan_date")
    if outcome == NA:
        if _condition(case, *_DUTY_CONDITIONS[rule_id]) is None:
            return _NO_INSTITUTION_MESSAGE
        return _location_message(case)
    if outcome == PASS:
        verb = "gave notice" if kind == "notice" else "concurred"
        return _sentence(f"each of the {len(items)} listed institutions {verb} on or before the loan date {loan_date}")
    parts: list[str] = []
    if outcome == FAIL:
        made = _loan_is_made(case)
        refused = [item["id"] for item in items if made and item.get(given) is False]
        late = [item["id"] for item in items
                if loan_date and item.get(on) and as_date(item[on], on) > as_date(loan_date, "loan_date")]
        if refused:
            parts.append(f"{kind} is recorded as not given by {', '.join(refused)}")
        if late:
            parts.append(f"{kind} of {', '.join(late)} is dated after the loan date {loan_date}")
            if kind == "notice":
                parts.append("the notice limit is a reading")
    else:
        if not items:
            parts.append("no institution that provides similar credit is listed")
        if loan_date is None:
            parts.append("the loan date is not recorded")
        unrecorded, planned = _unrecorded_and_planned(case, given, on)
        if unrecorded:
            parts.append(f"{kind} is not recorded as given and dated for {', '.join(unrecorded)}")
        if planned:
            parts.append(f"{kind} of {', '.join(planned)} is dated after the review date")
    return _sentence("; ".join(parts) or f"the record of the {kind} is incomplete")


def _location_message(case: Case) -> str:
    return _sentence(f"the operations are {_say(case.get('operations_location'))}; "
                     f"the headquarters is {_say(case.get('headquarters_location'))}")


def _recorded_message(case: Case, rule_id: str, outcome: str) -> str:
    """The fact of the record for a rule that reads one recorded field."""
    if rule_id == "TERR-OUTSIDE-POLICY":
        return {PASS: "The recorded policies authorize the loan.", FAIL: "The recorded policies do not authorize the loan.",
                }.get(outcome, "Whether the policies authorize the loan is not recorded.")
    if rule_id == "TERR-OUTSIDE-VOLUME-SHIFT":
        value = case.get("volume_shift_determination")
        if outcome == UNKNOWN:
            return "The determination of a shift in loan volume is not recorded."
        return _sentence(f"the determination of a shift in loan volume is recorded as {_say(value)}")
    if rule_id == "TERR-OUTSIDE-DESIGNATION":
        return {PASS: "The loan is recorded as designated as a loan wholly outside the territory.",
                FAIL: "The loan is recorded as not designated as a loan wholly outside the territory.",
                }.get(outcome, "The designation of the loan is not recorded.")
    if outcome == FAIL and case.get("lender_monitors_out_of_territory_loans") is False:
        return "The lender records that it does not monitor loans wholly outside the territory."
    return {PASS: "The loan is recorded as included in the monitoring of loans wholly outside the territory.",
            FAIL: "The loan is recorded as not included in the monitoring of loans wholly outside the territory.",
            }.get(outcome, "The inclusion of the loan in monitoring is not recorded.")


def _message(case: Case, rule_id: str, outcome: str) -> str:
    """One sentence that states what the record shows for the outcome of the rule."""
    if rule_id == "TERR-COVERAGE":
        lender, transaction = case.get("lender_kind"), case.get("transaction_kind")
        if outcome == NA:
            if lender == "other":
                return "The lender is recorded as other than a title I or II bank or association."
            return _sentence(f"the transaction is recorded as a {_say(transaction)}, which this review does not review")
        if outcome == UNKNOWN:
            missing = [label for label, value in (("lender kind", lender), ("transaction kind", transaction))
                       if value is None]
            return _sentence(f"the {' and '.join(missing)} is not recorded")
        return _sentence(f"the lender is recorded as {_say(lender)} and the transaction as {_say(transaction)}")
    if rule_id == "TERR-WITHIN-TERRITORY":
        location = case.get("operations_location")
        if outcome == UNKNOWN:
            return "The location of the operations is not recorded."
        return _sentence(f"the operations are recorded {_say(location)}")
    if rule_id in _DUTY_CONDITIONS:
        condition = _condition(case, *_DUTY_CONDITIONS[rule_id])
        if condition is not None:
            if outcome == UNKNOWN:
                return _sentence(f"the {' and '.join(g.replace('_location', '') for g in condition[1])} location "
                                 "is not recorded")
            return _location_message(case)
    if rule_id in _NOTICE_RULES + _CONCURRENCE_RULES:
        return _approval_message(case, rule_id, outcome)
    return _recorded_message(case, rule_id, outcome)


def _summary(case: Case, listed: int, duties: dict[str, Verdict]) -> dict[str, Any]:
    """The facts of the record for the narrator.

    A name list holds institutions only for a rule that applies to the loan (its outcome is not `does_not_apply`).
    A failure list holds institutions only when that rule is `not_satisfied`.
    """
    summary: dict[str, Any] = {
        "operations_location": case.get("operations_location"),
        "headquarters_location": case.get("headquarters_location"),
        "institutions_listed": listed,
    }
    for kind, given, on, rule_ids in (("notice", "notice_given", "notice_date", _NOTICE_RULES),
                                      ("concurrence", "concurrence_given", "concurrence_date", _CONCURRENCE_RULES)):
        outcomes = [duties[rule_id][0] for rule_id in rule_ids]
        applies = any(outcome != NA for outcome in outcomes)
        failed = FAIL in outcomes
        unrecorded, planned = _unrecorded_and_planned(case, given, on) if applies else ([], [])
        summary[f"institutions_without_timely_{kind}"] = _institution_failures(case, given, on) if failed else []
        summary[f"institutions_with_unrecorded_{kind}"] = unrecorded
        summary[f"institutions_with_planned_{kind}"] = planned
    # The finding of the lender removed a duty that the location would give. This review does not verify it.
    finding = (case.get("no_institution_provides_similar_credit") is True and not case.get(_INSTITUTIONS)
               and any(duties[rule_id][0] == NA and _condition(case, *_DUTY_CONDITIONS[rule_id]) is None
                       for rule_id in _NOTICE_RULES + _CONCURRENCE_RULES))
    summary["no_institution_finding"] = finding
    if finding:
        summary["no_institution_finding_note"] = ("Statement of the lender that no other Farm Credit institution "
                                                  "provides similar credit there. This review does not verify it.")
    return summary


def evaluate_terr(case: Case) -> dict[str, Any]:
    """Evaluate a canonical chartered territory case without network or model calls."""
    if not isinstance(case, dict):
        raise EvaluatorValidationError("TERR input must be an object")
    pack = _pack()
    validate_instance(case, pack.input_schema, "canonical TERR input")
    ids = [item["id"] for item in case.get(_INSTITUTIONS) or []]
    if len(ids) != len(set(ids)):
        raise EvaluatorValidationError("The ID of each institution must be unique")
    base = base_record("terr", EVALUATOR_VERSION, pack, case, as_date(case["review_date"], "review_date"))
    base["facts_used"] += [{"field": k, "value": v} for k, v in case.items() if k not in ("case_id", "evidence")]
    missing, rules = base["missing_facts"], base["rule_results"]

    def add(rule_id: str, verdict: Verdict) -> str:
        outcome, gaps = verdict
        rules.append(rule(rule_id, outcome, "regulatory", _message(case, rule_id, outcome)))
        # One entry for each unrecorded fact; the first rule that needs it names it.
        for gap in gaps:
            name, reason = (gap, f"needed for {rule_id}") if isinstance(gap, str) else (gap[0], f"{gap[1]}; {rule_id}")
            if not any(m["field"] == name for m in missing):
                missing.append({"field": name, "reason": reason})
        return outcome

    def done(classification: str, compliance: str, status: str, summary: dict[str, Any]) -> dict[str, Any]:
        base["terr_evaluation"] = summary
        finalize(base, classification, status, compliance)
        validate_instance(base, pack.decision_schema, "TERR decision record")
        return base

    coverage = add("TERR-COVERAGE", _coverage(case))
    if coverage == NA:
        return done("Not Covered", "Not Applicable", "Determined", {})

    add("TERR-WITHIN-TERRITORY", _within(case))
    duties = _duties(case)
    for rule_id, verdict in duties:
        add(rule_id, verdict)

    summary = _summary(case, len(ids), dict(duties))
    outcomes = {r["outcome"] for r in rules}
    if coverage == UNKNOWN:
        # Suite convention S-1: a recorded failure is a Potential Issue, because the duty may not exist.
        compliance = "Potential Issue" if FAIL in outcomes else "Unable To Determine"
        return done("Unable To Determine", compliance, "Unable To Determine", summary)
    compliance = "Non-Compliant" if FAIL in outcomes else "Potential Issue" if UNKNOWN in outcomes else "Compliant"
    return done("Covered", compliance, "Determined", summary)
