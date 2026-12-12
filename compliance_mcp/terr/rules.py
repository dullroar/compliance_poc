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

EVALUATOR_VERSION = "0.3.0"
PACK_DIR = Path(__file__).resolve().parent / "pack"

PASS, FAIL, UNKNOWN, NA = "satisfied", "not_satisfied", "unable_to_determine", "does_not_apply"
APPLIES = "applies"

WITHIN, PARTLY, WHOLLY = "wholly_within", "partly_outside", "wholly_outside"
_NOT_COVERED_TRANSACTIONS = ("loan_participation", "loan_sale", "loan_purchase", "lease")
_INSTITUTIONS = "similar_credit_institutions"

# A verdict is (outcome, names of the unrecorded facts).
Verdict = tuple[str, list[str]]
Case = dict[str, Any]

_MESSAGES = {
    "TERR-COVERAGE": "The territory rules apply to a loan of a title I or II bank or association to finance the "
                     "operations of a borrower.",
    "TERR-WITHIN-TERRITORY": "Operations wholly within the chartered territory can be financed regardless of the "
                             "residence of the applicant.",
    "TERR-PARTIAL-NOTICE": "A borrower headquartered in the territory with operations partly outside it needs notice "
                           "to each institution that provides similar credit, on or before the date of the loan.",
    "TERR-PARTIAL-CONCURRENCE": "A borrower headquartered outside the territory with operations partly within it needs "
                                "the concurrence of each institution that provides similar credit, on or before the "
                                "date of the loan.",
    "TERR-OUTSIDE-CONCURRENCE": "A loan for operations wholly outside the territory needs the concurrence of each "
                                "institution that provides similar credit, on or before the date of the loan.",
    "TERR-OUTSIDE-POLICY": "The policies of the institutions involved must authorize a loan for operations wholly "
                           "outside the territory.",
    "TERR-OUTSIDE-VOLUME-SHIFT": "The loans for operations wholly outside the territory must not be a significant "
                                 "shift in loan volume away from the assigned territory.",
    "TERR-OUTSIDE-DESIGNATION": "A loan for operations wholly outside the territory must be designated as such a loan.",
    "TERR-OUTSIDE-MONITORING": "The number and volume of loans for operations wholly outside the territory must be "
                               "monitored.",
}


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


def _approval(case: Case, given: str, on: str) -> Verdict:
    """Notice or concurrence of each listed institution, on or before the date of the loan."""
    if _institution_failures(case, given, on):
        return FAIL, []
    items = case.get(_INSTITUTIONS)
    # With no listed institution and a recorded finding that there is none, nobody is to be asked.
    if not items and case.get("no_institution_provides_similar_credit") is True:
        return NA, []
    gaps = [] if items else [_INSTITUTIONS]
    if case.get("loan_date") is None:
        gaps.append("loan_date")
    review_date = as_date(case["review_date"], "review_date")
    for item in items or []:
        # A "not given" record of a loan that is not made yet is an open condition.
        if item.get(given) is None or item.get(given) is False:
            gaps.append(given)
        # A date after the date of the review is not a record of a notice or a concurrence that was given.
        if item.get(on) is None or as_date(item[on], on) > review_date:
            gaps.append(on)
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


def _duties(case: Case) -> list[tuple[str, Verdict]]:
    notice = lambda: _approval(case, "notice_given", "notice_date")  # noqa: E731
    concurrence = lambda: _approval(case, "concurrence_given", "concurrence_date")  # noqa: E731
    table = [
        ("TERR-PARTIAL-NOTICE", (PARTLY, "within"), notice),
        ("TERR-PARTIAL-CONCURRENCE", (PARTLY, "outside"), concurrence),
        ("TERR-OUTSIDE-CONCURRENCE", (WHOLLY,), concurrence),
        ("TERR-OUTSIDE-POLICY", (WHOLLY,), lambda: _recorded(case, "policies_authorize_loan", True)),
        ("TERR-OUTSIDE-VOLUME-SHIFT", (WHOLLY,),
         lambda: _recorded(case, "volume_shift_determination", "no_significant_shift")),
        ("TERR-OUTSIDE-DESIGNATION", (WHOLLY,), lambda: _recorded(case, "designated_out_of_territory", True)),
        ("TERR-OUTSIDE-MONITORING", (WHOLLY,), lambda: _monitoring(case)),
    ]
    return [(rule_id, _condition(case, *condition) or verdict()) for rule_id, condition, verdict in table]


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
        rules.append(rule(rule_id, outcome, "regulatory", _MESSAGES[rule_id]))
        # One entry for each unrecorded fact; the first rule that needs it names it.
        for name in gaps:
            if not any(m["field"] == name for m in missing):
                missing.append({"field": name, "reason": f"needed for {rule_id}"})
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

    summary = {
        "operations_location": case.get("operations_location"),
        "headquarters_location": case.get("headquarters_location"),
        "institutions_listed": len(ids),
        "institutions_without_timely_notice": _institution_failures(case, "notice_given", "notice_date"),
        "institutions_without_timely_concurrence": _institution_failures(case, "concurrence_given",
                                                                         "concurrence_date"),
    }
    if coverage == UNKNOWN:
        return done("Unable To Determine", "Unable To Determine", "Unable To Determine", summary)
    outcomes = {r["outcome"] for r in rules}
    compliance = "Non-Compliant" if FAIL in outcomes else "Potential Issue" if UNKNOWN in outcomes else "Compliant"
    return done("Covered", compliance, "Determined", summary)
