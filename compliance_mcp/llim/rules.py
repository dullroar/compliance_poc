"""Deterministic evaluator of the lending and leasing limit of a direct lender association (12 CFR part 614 subpart J).

It follows the regime specification `specs/regimes/llim.md`. Each rule ID is a requirement ID of that file.

Each rule reads recorded facts. A fact that is not recorded is never compliance.
"""
from __future__ import annotations

import calendar
from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any, Iterable

from compliance_common.decision import base_record, finalize, rule
from compliance_common.pack import EvaluatorValidationError, Pack, as_date, load_pack, threshold_record, validate_instance

EVALUATOR_VERSION = "0.2.6"
PACK_DIR = Path(__file__).resolve().parent / "pack"

PASS, FAIL, UNKNOWN, NA = "satisfied", "not_satisfied", "unable_to_determine", "does_not_apply"
APPLIES, REVIEW = "applies", "review_required"
NEW = "new"  # The item ID of the new amount in an exclusion claim.
ZERO = Decimal(0)

# A condition is (value, names of the unrecorded facts). True is met, False is recorded as not met, None is not known.
Condition = tuple[bool | None, list[str]]
# A verdict is (outcome, names of the facts that prevent a determination).
Verdict = tuple[str, list[str]]
Case = dict[str, Any]
Limits = dict[str, Any] | None

_LOAN_AMOUNTS = ("unpaid_balance", "undisbursed_commitment", "charged_off_uncollected")
_INTEREST_AMOUNTS = ("amount", "undisbursed_commitment")
_US_OBLIGATIONS = ("us_bonds", "us_notes", "us_certificates_of_indebtedness", "us_treasury_bills",
                   "us_guaranteed_obligations")
_LEASE_INTERESTS = ("all_lease_payments", "residual_value_of_all_leased_property", "fractional_total_transaction")
_EXCLUSIONS = {
    "us_guaranty": "LLIM-EXCLUSION-US-GUARANTY",
    "system_guaranty": "LLIM-EXCLUSION-SYSTEM-GUARANTY",
    "us_obligations": "LLIM-EXCLUSION-US-OBLIGATIONS",
    "loan_sale": "LLIM-EXCLUSION-LOAN-SALE",
    "lease_sale": "LLIM-EXCLUSION-LEASE-SALE",
    "pooler_sale": "LLIM-EXCLUSION-POOLER-SALE",
}
_PERMISSIONS = {
    *_EXCLUSIONS.values(), "LLIM-ABUNDANCE-OF-CAUTION", "LLIM-MERGER-ADVANCE", "LLIM-TRANSITION-COMMITMENT",
}


def _pack() -> Pack:
    return load_pack("llim", PACK_DIR, ("thresholds", "authorities"))


def validate_llim_rule_pack() -> None:
    _pack()


def validate_llim_decision_record(record: dict[str, Any]) -> None:
    validate_instance(record, _pack().decision_schema, "LLIM decision record")


# --- Conditions -----------------------------------------------------------------------------------------------------

def _is(record: dict[str, Any], name: str, *allowed: Any) -> Condition:
    """A recorded fact. With `allowed`, the condition is met when the value is one of them."""
    value = record.get(name)
    if value is None:
        return None, [name]
    return (value in allowed if allowed else bool(value)), []


def _at_least(record: dict[str, Any], name: str, limits: Limits, limit: str) -> Condition:
    value = record.get(name)
    if value is None:
        return None, [name]
    if limits is None:
        return None, ["loan_date"]
    return _money(value) >= _money(limits[limit]), []


def _all(*conditions: Condition) -> Condition:
    if any(value is False for value, _ in conditions):
        return False, []
    gaps = [name for value, names in conditions if value is None for name in names]
    return (None, gaps) if any(value is None for value, _ in conditions) else (True, [])


def _any(conditions: Iterable[Condition]) -> Condition:
    found = list(conditions)
    if any(value is True for value, _ in found):
        return True, []
    gaps = [name for value, names in found if value is None for name in names]
    return (None, gaps) if any(value is None for value, _ in found) else (False, [])


def _not(condition: Condition) -> Condition:
    value, gaps = condition
    return (None if value is None else not value), gaps


def _verdict(condition: Condition) -> Verdict:
    value, gaps = condition
    if value is None:
        return UNKNOWN, gaps
    return (PASS if value else FAIL), []


def _duty(failed: bool, gaps: list[str]) -> Verdict:
    if failed:
        return FAIL, []
    return (UNKNOWN, gaps) if gaps else (PASS, [])


def _applies(condition: Condition) -> Verdict:
    value, gaps = condition
    if value is None:
        return UNKNOWN, gaps
    return (APPLIES if value else NA), []


def _money(value: Any) -> Decimal:
    return Decimal(str(value))


# --- Applicability and the limit base -------------------------------------------------------------------------------

def _coverage(case: Case) -> tuple[Verdict, bool]:
    """Give the verdict and whether only the transaction is out of scope."""
    lender, kind, borrower = case.get("lender_kind"), case.get("transaction_kind"), case.get("borrower_kind")
    system_borrower = borrower == "system_association_or_other_financing_institution"
    complies = case.get("borrower_complies_with_system_borrower_criteria")
    if lender not in (None, "direct_lender_association") or (system_borrower and complies is True):
        return (NA, []), False
    if kind == "none_of_these":
        return (NA, []), True
    gaps = [name for name in ("lender_kind", "transaction_kind", "borrower_kind") if case.get(name) is None]
    if system_borrower and complies is None:
        gaps.append("borrower_complies_with_system_borrower_criteria")
    return ((UNKNOWN, gaps) if gaps else (APPLIES, [])), False


def _limit_base(case: Case) -> Verdict:
    gaps = [name for name in ("limit_base_amount", "limit_base_as_of_date", "loan_date") if case.get(name) is None]
    if gaps:
        return UNKNOWN, gaps
    preceding_month_end = as_date(case["loan_date"], "loan_date").replace(day=1) - timedelta(days=1)
    return (PASS if as_date(case["limit_base_as_of_date"], "limit_base_as_of_date") == preceding_month_end else FAIL), []


# --- Amounts and exclusions -----------------------------------------------------------------------------------------

def _loan_amount(item: dict[str, Any]) -> tuple[Decimal, list[str]]:
    """The recorded amount of a loan or lease that counts, and the amounts that are not recorded."""
    gaps = [name for name in _LOAN_AMOUNTS if item.get(name) is None]
    total = sum((_money(item.get(name) or 0) for name in _LOAN_AMOUNTS), ZERO)
    # Only an amount that is recorded as not legally collectible leaves the total.
    removed = min(_money(item.get("charged_off_not_legally_collectible", 0)),
                  _money(item.get("charged_off_uncollected") or 0))
    return total - removed, gaps


def _interest_amount(item: dict[str, Any]) -> tuple[Decimal, list[str]]:
    gaps = [name for name in _INTEREST_AMOUNTS if item.get(name) is None]
    return sum((_money(item.get(name) or 0) for name in _INTEREST_AMOUNTS), ZERO), gaps


def _claim_condition(claim: dict[str, Any]) -> Condition:
    """The conditions of one exclusion claim (12 CFR 614.4358(b))."""
    kind = claim["type"]
    common = [_is(claim, "documented_in_loan_file"),
              (True, []) if claim.get("amount") is not None else (None, ["amount"])]
    if kind == "us_guaranty":
        own = [_is(claim, "full_faith_and_credit_us_agency_guaranty"),
               _not(_is(claim, "evidence_guaranty_unenforceable")), _is(claim, "can_demonstrate_guaranty_compliance")]
    elif kind == "system_guaranty":
        own = [_is(claim, "guarantor_is_system_institution"), _is(claim, "agreement_under_614_4345"),
               _not(_is(claim, "reviewing_institution_is_guarantor"))]
    elif kind == "us_obligations":
        value, amount = claim.get("current_market_value"), claim.get("amount")
        gaps = [name for name, found in (("current_market_value", value), ("amount", amount)) if found is None]
        covered: Condition = (None, gaps) if gaps else (_money(value) >= _money(amount), [])
        own = [_is(claim, "collateral_kind", *_US_OBLIGATIONS), covered]
    elif kind == "loan_sale":
        own = [_is(claim, "sold_without_recourse"), _is(claim, "agreement_shares_pro_rata")]
    elif kind == "lease_sale":
        own = [_is(claim, "lease_interest_kind", *_LEASE_INTERESTS), _is(claim, "sold_without_recourse"),
               _is(claim, "lease_payments_shared_pro_rata")]
    else:  # pooler_sale; the schema permits no other type.
        own = [_is(claim, "sold_in_entirety"), _is(claim, "pooler_certified_by_farmer_mac"),
               _is(claim, "subordinated_interest_purchased_for_title_viii")]
    return _all(*own, *common)


@dataclass(frozen=True)
class Claim:
    kind: str
    item: str | None
    amount: Decimal | None
    separate_portion: bool
    verdict: Verdict


def _claims(case: Case, item_ids: set[str]) -> list[Claim]:
    found = []
    for claim in case.get("exclusion_claims") or []:
        verdict = _verdict(_claim_condition(claim))
        item = claim.get("loan_id")
        if item not in item_ids and verdict[0] != FAIL:
            verdict = UNKNOWN, [*verdict[1], "loan_id"]  # No recorded amount can take this exclusion.
        amount = None if claim.get("amount") is None else _money(claim["amount"])
        found.append(Claim(claim["type"], item, amount, claim.get("separate_portion", False), verdict))
    return found


def _exclusion_rule(claims: list[Claim], kind: str) -> Verdict:
    found = [claim.verdict for claim in claims if claim.kind == kind]
    if not found:
        return NA, []
    return _duty(any(outcome == FAIL for outcome, _ in found), [name for _, names in found for name in names])


@dataclass(frozen=True)
class Exclusions:
    recorded: Decimal
    if_separate: Decimal  # If all satisfied claims cover separate portions.
    possible: Decimal  # If unresolved claims also apply and cover separate portions.


def _excluded(claims: list[Claim], item: str, amount: Decimal) -> Exclusions:
    separate, possibly_overlapping, unresolved = ZERO, [], ZERO
    for claim in claims:
        if claim.item != item:
            continue
        claimed = amount if claim.amount is None else claim.amount
        if claim.verdict[0] == UNKNOWN:
            unresolved += claimed
        elif claim.verdict[0] == PASS:
            if claim.separate_portion:
                separate += claimed
            else:
                possibly_overlapping.append(claimed)
    recorded = separate + max(possibly_overlapping, default=ZERO)
    if_separate = separate + sum(possibly_overlapping, ZERO)
    return Exclusions(min(recorded, amount), min(if_separate, amount), min(if_separate + unresolved, amount))


# --- Related borrowers (12 CFR 614.4359) ----------------------------------------------------------------------------

def _abundance(loan: dict[str, Any]) -> Verdict:
    if loan.get("abundance_of_caution_claimed") is not True:
        return NA, []
    return _verdict(_all(
        _is(loan, "liability_kind", "guarantee"),
        _is(loan, "guarantee_analysis_in_file"),
        _is(loan, "loan_supports_decision_without_guarantee"),
    ))


def _liability(loan: dict[str, Any]) -> Condition:
    """Keep recorded liability unless the guarantee qualifies for the exception."""
    liable = _is(loan, "borrower_liable")
    if liable[0] is True and _abundance(loan)[0] == PASS:
        return False, []
    return liable


def _interdependence(related: dict[str, Any], limits: Limits) -> Condition:
    supplier = _all(_at_least(related, "gross_receipts_percent_supplied_by_borrower", limits,
                              "interdependence_receipts_percent"),
                    _is(related, "debt_service_depends_on_borrower_income"))
    return _any([supplier, _is(related, "assets_or_operations_commingled")])


def _control(related: dict[str, Any], limits: Limits) -> Condition:
    ownership = _at_least(related, "borrower_stock_percent", limits, "control_stock_percent")
    influence = _any(_is(related, name) for name in (
        "common_directorate", "common_management", "borrower_controls_director_election",
        "borrower_has_controlling_influence"))
    voting = _all(_at_least(related, "borrower_voting_stock_percent", limits, "control_voting_percent"), influence)
    return _any([ownership, voting])


@dataclass(frozen=True)
class RelatedLoan:
    loan: dict[str, Any] | None  # None: the loans of this related borrower are not recorded.
    full: Condition  # Control or interdependence attributes the full loan.
    liable: Condition


def _related_loans(case: Case, limits: Limits) -> list[RelatedLoan]:
    found = []
    for related in case.get("related_borrowers") or []:
        full = _any([_control(related, limits), _interdependence(related, limits)])
        loans = related.get("loans")
        if loans is None:
            found.append(RelatedLoan(None, full, (None, ["loans"])))
        else:
            found += [RelatedLoan(loan, full, _liability(loan)) for loan in loans]
    return found


def _attribution(case: Case, test: Any) -> Verdict:
    related = case.get("related_borrowers")
    if related is None:
        return UNKNOWN, ["related_borrowers"]
    return _applies(_any(test(item) for item in related))


def _liability_of(related: dict[str, Any]) -> Condition:
    loans = related.get("loans")
    return (None, ["loans"]) if loans is None else _any(_liability(loan) for loan in loans)


def _attributed(entry: RelatedLoan, net: Decimal) -> tuple[Decimal, Decimal, list[str]]:
    """The attributed amount of one related loan: (recorded, possible, the facts that can raise it)."""
    if entry.full[0] is True:
        return net, net, []
    liable, gaps = entry.liable
    limit = entry.loan.get("liability_amount") if entry.loan else None
    recorded, possible, raising = ZERO, ZERO, []
    if liable is True and limit is None:
        possible, raising = net, ["liability_amount"]
    elif liable is True:
        recorded = possible = min(_money(limit), net)
    elif liable is None:
        possible, raising = net, [*gaps]
    if entry.full[0] is None:
        possible, raising = net, [*raising, *entry.full[1]]
    return recorded, possible, raising if possible > recorded else []


# --- The total of the borrower --------------------------------------------------------------------------------------

@dataclass
class Totals:
    gross: Decimal = ZERO  # Recorded amounts before exclusions.
    recorded: Decimal = ZERO  # Recorded amounts minus each `satisfied` exclusion.
    if_separate: Decimal = ZERO  # Recorded total if satisfied claims cover separate portions.
    low: Decimal = ZERO  # Also minus each exclusion that is `unable_to_determine`.
    high: Decimal = ZERO  # Also with each amount that an unrecorded attribution fact can add.
    excluded: Decimal = ZERO


@dataclass
class Level:
    """The items that one inclusion rule tests."""
    amount: Decimal = ZERO  # The part of the total in the file that these items need.
    minimum: Decimal = ZERO  # The amount needed even if all eligible claims apply to separate portions.
    omitted: bool = False
    gaps: list[str] = field(default_factory=list)

    def hold(self, in_total: bool | None, needed: Decimal, minimum: Decimal) -> None:
        self.amount += needed
        self.minimum += minimum
        if needed > ZERO and in_total is False:
            if minimum > ZERO:
                self.omitted = True
            else:
                self.gaps.append("exclusion_claims")
        if needed > ZERO and in_total is None:
            self.gaps.append("in_total")


def _count(totals: Totals, claims: list[Claim], item: str, amount: Decimal) -> tuple[Decimal, Decimal]:
    excluded = _excluded(claims, item, amount)
    recorded = amount - excluded.recorded
    minimum = amount - excluded.possible
    totals.gross += amount
    totals.excluded += excluded.recorded
    totals.recorded += recorded
    totals.if_separate += amount - excluded.if_separate
    totals.high += recorded
    totals.low += minimum
    return recorded, minimum


def _totals(case: Case, claims: list[Claim], related: list[RelatedLoan]) -> tuple[Totals, list[Level], list[str]]:
    """The total, the three levels (own loans, purchased interests, related loans) and the facts that can raise it."""
    totals, own, bought, attributed = Totals(), Level(), Level(), Level()
    raising: list[str] = []

    new = case.get("new_amount")
    if new is None:
        own.gaps.append("new_amount")
        raising.append("new_amount")
    else:
        own.hold(True, *_count(totals, claims, NEW, _money(new)))

    for key, level, measure in (("borrower_loans", own, _loan_amount), ("purchased_interests", bought, _interest_amount)):
        if case.get(key) is None:
            level.gaps.append(key)
            raising.append(key)
        for item in case.get(key) or []:
            amount, gaps = measure(item)
            level.gaps += gaps
            raising += gaps
            level.hold(item.get("in_total"), *_count(totals, claims, item["id"], amount))

    if case.get("related_borrowers") is None:
        attributed.gaps.append("related_borrowers")
        raising.append("related_borrowers")
    for entry in related:
        if entry.loan is None:
            attributed.gaps.append("loans")
            raising.append("loans")
            continue
        loan = entry.loan
        amount, gaps = _loan_amount(loan)
        excluded = _excluded(claims, loan["id"], amount)
        net = amount - excluded.recorded
        recorded, possible, why = _attributed(entry, net)
        least = _attributed(entry, amount - excluded.possible)[0]
        totals.gross += _attributed(entry, amount)[0]
        totals.recorded += recorded
        totals.if_separate += _attributed(entry, amount - excluded.if_separate)[0]
        totals.low += least
        totals.high += possible
        totals.excluded += amount - net
        attributed.gaps += why
        raising += why
        if entry.full[0] is True or entry.liable[0] is True:
            attributed.gaps += gaps
            raising += gaps
            attributed.hold(loan.get("in_total"), recorded, least)
        elif entry.full[0] is None or entry.liable[0] is None:
            raising += gaps
    return totals, [own, bought, attributed], raising


def _held(file_total: Decimal | None, levels: list[Level], number: int) -> Verdict:
    """Does the total in the file hold the amounts of a level? It must also be large enough for the levels before it."""
    level = levels[number]
    if file_total is None:
        return _duty(level.omitted, [*level.gaps, "total_in_file"])
    required = levels[:number + 1]
    short = file_total < sum((item.minimum for item in required), ZERO)
    gaps = [*level.gaps]
    if not short and file_total < sum((item.amount for item in required), ZERO):
        gaps.append("exclusion_claims")
    return _duty(level.omitted or short, gaps)


def _purchased(case: Case, file_total: Decimal | None, levels: list[Level]) -> Verdict:
    interests = case.get("purchased_interests")
    if interests is None:
        return UNKNOWN, ["purchased_interests"]
    if not interests:
        # The new amount already holds the interest bought in this transaction.
        return NA, []
    return _held(file_total, levels, 1)


def _designation(file_total: Decimal | None, rules: list[Verdict], related: list[RelatedLoan],
                 levels: list[Level]) -> Verdict:
    if all(outcome == NA for outcome, _ in rules):
        return NA, []
    attributed = [entry for entry in related if entry.loan is not None
                  and (entry.full[0] is True or entry.liable[0] is True)]
    gaps = [name for outcome, names in rules if outcome == UNKNOWN for name in names]
    failed = False
    if any(outcome == APPLIES for outcome, _ in rules):
        held = _held(file_total, levels, 2)
        failed = held[0] == FAIL or any(entry.loan.get("designated_related") is False for entry in attributed)
        gaps += held[1]
        gaps += ["designated_related" for entry in attributed if entry.loan.get("designated_related") is None]
    unknown = any(outcome == UNKNOWN for outcome, _ in rules)
    if failed:
        return FAIL, []
    return (UNKNOWN, gaps) if gaps or unknown else (PASS, [])


# --- Limit, merger and violation plan -------------------------------------------------------------------------------

def _add_years(day: date, years: int) -> date:
    year = day.year + years
    return day.replace(year=year, day=min(day.day, calendar.monthrange(year, day.month)[1]))


def _merger(case: Case, limits: Limits, *, within_limit: bool = False) -> Verdict:
    cause = case.get("excess_from_merger_or_acquisition")
    if cause is None:
        return UNKNOWN, ["excess_from_merger_or_acquisition"]
    if cause is False:
        return NA, []
    if within_limit:
        return UNKNOWN, []  # The recorded cause says that the total exceeds the limit.

    merged = case.get("merger_or_acquisition_date")
    made = case.get("loan_date")
    end = case.get("extension_or_renewal_end_date")
    gaps = [name for name, value in (
        ("merger_or_acquisition_date", merged), ("loan_date", made), ("extension_or_renewal_end_date", end),
    ) if value is None]
    in_time: Condition = (None, gaps or ["loan_date"])
    if merged is not None and limits is not None:
        start = as_date(merged, "merger_or_acquisition_date")
        deadline = _add_years(start, limits["merger_period_years"])
        when = as_date(made, "loan_date") if made is not None else None
        end_date = as_date(end, "extension_or_renewal_end_date") if end is not None else None
        # A merger after the date of the loan is in conflict with the recorded cause.
        if when is not None and start > when:
            in_time = None, ["merger_or_acquisition_date", *gaps]
        elif any(day is not None and day > deadline for day in (when, end_date)):
            in_time = False, []
        elif not gaps:
            in_time = True, []

    advances = case.get("advances_in_merger_period")
    years = [case.get(name) for name in
             ("advances_prior_year", "advances_second_prior_year", "advances_third_prior_year")]
    year_gaps = [name for name, value in zip(
        ("advances_prior_year", "advances_second_prior_year", "advances_third_prior_year"), years) if value is None]
    within: Condition = (None, [*(["advances_in_merger_period"] if advances is None else []), *year_gaps])
    if advances is not None and limits is not None:
        growth = _money(limits["merger_advance_percent"]) / 100
        permitted = [growth * _money(years[0])] if years[0] is not None else []
        if not year_gaps:
            permitted.append(growth * sum((_money(value) for value in years), ZERO) / len(years))
        if permitted and _money(advances) <= max(permitted):
            within = True, []
        elif not year_gaps:
            within = False, []
    return _verdict(_all(_is(case, "extension_or_renewal"), in_time, within))


def _transition(case: Case, limits: Limits, *, within_limit: bool) -> tuple[Verdict, str]:
    kind = case.get("transaction_kind")
    committed = case.get("commitment_date")
    if kind not in (None, "new_advance"):
        return (NA, []), "The transaction is not an advance of new funds."
    if committed is None:
        return (NA, []), "The case gives no commitment date for a transition claim."
    if within_limit:
        return (NA, []), "The borrower total is within the lending and leasing limit."

    commitment_date = as_date(committed, "commitment_date")
    if limits is not None:
        effective_date = as_date(limits["transition_effective_date"], "transition_effective_date")
        if commitment_date >= effective_date:
            return (NA, []), f"The commitment date {commitment_date} is on or after {effective_date}."
    made = case.get("loan_date")
    if made is not None and commitment_date > as_date(made, "loan_date"):
        return (UNKNOWN, []), f"The commitment date {commitment_date} is after the loan date {made}."
    if kind is None:
        return (UNKNOWN, ["transaction_kind"]), "The case gives no transaction kind for the transition claim."
    if limits is None:
        return (UNKNOWN, []), "The pack gives no threshold record for the transaction date."

    amounts = {name: case.get(name) for name in ("commitment_amount", "commitment_funded_amount")}
    gaps = [name for name, value in amounts.items() if value is None]
    if not gaps:
        funded = _money(amounts["commitment_funded_amount"])
        amount = _money(amounts["commitment_amount"])
        if funded > amount:
            return (FAIL, []), f"The total funded amount of {funded} exceeds the legal commitment of {amount}."
    for name, failure in (
        ("commitment_within_limit_when_made", "The commitment exceeded the lending and leasing limit when made."),
        ("commitment_terms_unchanged", "The record shows a change to the commitment since the transition date."),
    ):
        value, missing = _is(case, name)
        if value is False:
            return (FAIL, []), failure
        gaps.extend(missing)
    if made is None:
        gaps.append("loan_date")
    if gaps:
        return (UNKNOWN, gaps), "The loan file lacks facts needed to verify the transition claim."
    return (PASS, []), f"The {commitment_date} commitment remains in force with {funded} funded against {amount}."


def _limit(base: str, merger: str, transition: str, totals: Totals, ceiling: Decimal | None, raising: list[str],
           file_total_conflict: bool) -> Verdict:
    if base != PASS:
        return UNKNOWN, ["limit_base_as_of_date"] if base == FAIL else []
    if ceiling is None:
        return UNKNOWN, ["loan_date"]
    if file_total_conflict and totals.low <= ceiling:
        return UNKNOWN, ["total_in_file"]
    if PASS in (merger, transition) and totals.recorded > ceiling:
        if totals.if_separate <= ceiling:
            return UNKNOWN, ["exclusion_claims"]
        return REVIEW, []
    if totals.low > ceiling:
        return (UNKNOWN if transition == UNKNOWN else FAIL), []
    if not raising and totals.high <= ceiling:
        return PASS, []
    return UNKNOWN, raising or ["exclusion_claims"]


def _violation_plan_deadline(identified_date: date, limits: dict[str, Any]) -> date:
    return identified_date + timedelta(days=limits["violation_plan_days"])


def _violation_plan(case: Case, limit: str, merger: str, limits: Limits, *, transition: str = NA) -> Verdict:
    if merger == PASS:
        return NA, []
    identified, found_on = case.get("violation_identified"), case.get("violation_identified_date")
    if identified is not True:
        if found_on is not None:
            return UNKNOWN, ["violation_identified"]  # The date is in conflict with the missing or negative fact.
        if limit == PASS or transition == PASS:
            return NA, []
        return UNKNOWN, ["violation_identified"]
    if found_on is None:
        return UNKNOWN, ["violation_identified_date"]
    if limits is None:
        return UNKNOWN, ["loan_date"]
    identified_date = as_date(found_on, "violation_identified_date")
    written = case.get("violation_plan_date")
    written_date = None if written is None else as_date(written, "violation_plan_date")
    if written_date is not None and written_date < identified_date:
        return UNKNOWN, []  # Both dates are recorded, but they conflict.
    deadline = _violation_plan_deadline(identified_date, limits)
    ended = as_date(case["review_date"], "review_date") > deadline
    filed = case.get("violation_plan_in_loan_file")
    if filed is None:
        return UNKNOWN, ["violation_plan_in_loan_file"]
    if filed is False:
        return (FAIL, []) if ended else (UNKNOWN, ["violation_plan_in_loan_file"])
    actions = case.get("violation_plan_has_specific_actions")
    if written_date is not None and written_date > deadline:
        return FAIL, []
    if actions is False:
        return (FAIL, []) if ended else (UNKNOWN, ["violation_plan_has_specific_actions"])
    gaps = [name for name, value in (("violation_plan_date", written), ("violation_plan_has_specific_actions", actions))
            if value is None]
    return (UNKNOWN, gaps) if gaps else (PASS, [])


# --- Record ---------------------------------------------------------------------------------------------------------

_MESSAGES = {
    "LLIM-COVERAGE": "The limit applies to a loan or lease transaction of a direct lender association.",
    "LLIM-LIMIT-BASE": "The limit base must be calculated as of the preceding month end.",
    "LLIM-TOTAL-INCLUSIONS": "The total must hold each principal, balance and undisbursed commitment of the borrower.",
    "LLIM-PURCHASED-INTERESTS": "The total must hold each purchased interest in a loan to the borrower.",
    "LLIM-ATTRIBUTION-LIABILITY": "Loans to a related borrower are attributed when the borrower is liable on them.",
    "LLIM-ABUNDANCE-OF-CAUTION": "A claimed abundance of caution exception must be documented in the loan file.",
    "LLIM-ATTRIBUTION-INTERDEPENDENCE": "Loans of financially interdependent operations are attributed.",
    "LLIM-ATTRIBUTION-CONTROL": "Loans to a related borrower that the borrower controls are attributed.",
    "LLIM-RELATED-DESIGNATION": "Attributed loans must be designated and combined with the loans of the borrower.",
    "LLIM-EXCLUSION-US-GUARANTY": "A portion with a United States government guaranty can be excluded.",
    "LLIM-EXCLUSION-SYSTEM-GUARANTY": "A portion with a guaranty of another System institution can be excluded.",
    "LLIM-EXCLUSION-US-OBLIGATIONS": "A portion fully secured by United States obligations can be excluded.",
    "LLIM-EXCLUSION-LOAN-SALE": "A sold interest with no recourse and pro rata sharing can be excluded.",
    "LLIM-EXCLUSION-LEASE-SALE": "A sold interest in a lease with no recourse and pro rata sharing can be excluded.",
    "LLIM-EXCLUSION-POOLER-SALE": "A loan sold in its entirety to a certified pooler can be excluded.",
    "LLIM-LIMIT": "The total of the borrower must not exceed 15 percent of the limit base.",
    "LLIM-MERGER-ADVANCE": "Debt that a merger put over the limit can be extended for a limited period and amount.",
    "LLIM-VIOLATION-PLAN": "The loan file must hold a written plan within 90 days of an identified violation.",
}


def _item_ids(case: Case) -> set[str]:
    """One amount is counted one time, so each loan and interest has its own ID."""
    ids = [item["id"] for key in ("borrower_loans", "purchased_interests") for item in case.get(key) or []]
    ids += [loan["id"] for related in case.get("related_borrowers") or [] for loan in related.get("loans") or []]
    repeated = sorted({item for item in ids if ids.count(item) > 1 or item == NEW})
    if repeated:
        raise EvaluatorValidationError(f"LLIM loan IDs must be unique and not {NEW!r}: {', '.join(repeated)}")
    return {NEW, *ids}


def evaluate_llim(case: Case) -> dict[str, Any]:
    """Evaluate a canonical lending limit case without network or model calls."""
    if not isinstance(case, dict):
        raise EvaluatorValidationError("LLIM input must be an object")
    pack = _pack()
    validate_instance(case, pack.input_schema, "canonical LLIM input")
    item_ids = _item_ids(case)
    review_date = as_date(case["review_date"], "review_date")
    # The date of the loan selects the pack values. Without it, the limit base rule is not satisfied in any case.
    when = as_date(case["loan_date"], "loan_date") if case.get("loan_date") else review_date
    base = base_record("llim", EVALUATOR_VERSION, pack, case, review_date)
    limits = threshold_record(pack.files["thresholds"], when)
    base["threshold_record"] = limits
    base["facts_used"] += [{"field": k, "value": v} for k, v in case.items() if k not in ("case_id", "evidence")]
    missing, rules = base["missing_facts"], base["rule_results"]
    summary: dict[str, Any] = {}

    def gap_reason(name: str, rule_id: str) -> str:
        if name == "exclusion_claims":
            return f"an unresolved exclusion claim can change {rule_id}"
        value = case.get(name)
        if value is None:
            return f"needed for {rule_id}"
        if name == "loan_date":
            return f"the pack has no values for the recorded loan date {value}"
        if name == "limit_base_as_of_date":
            return f"the recorded base date {value} is not the last day of the month before the loan date"
        if name == "total_in_file":
            return f"the file total exceeds the gross recorded total for {rule_id}"
        if name == "violation_identified":
            found_on = case.get("violation_identified_date")
            if found_on is not None:
                return f"the recorded identification date {found_on} conflicts with the recorded value of false"
            if any(r["rule_id"] == "LLIM-LIMIT" and r["outcome"] == FAIL for r in rules):
                return "the recorded absence of an identified violation conflicts with the total over the limit"
            return "LLIM-LIMIT does not establish that the total is within the limit"
        if name in ("violation_plan_in_loan_file", "violation_plan_has_specific_actions") and limits is not None:
            identified_date = as_date(case["violation_identified_date"], "violation_identified_date")
            deadline = _violation_plan_deadline(identified_date, limits)
            return f"the time to document a plan with specific actions ends on {deadline}"
        return f"needed for {rule_id}"

    def add(rule_id: str, verdict: Verdict, message: str | None = None) -> str:
        outcome, gaps = verdict
        rules.append(rule(rule_id, outcome, "regulatory", _MESSAGES[rule_id] if message is None else message))
        if outcome == UNKNOWN:
            # The first rule that flags a fact gives its reason.
            for name in gaps:
                if not any(m["field"] == name for m in missing):
                    missing.append({"field": name, "reason": gap_reason(name, rule_id)})
        return outcome

    def done(classification: str, compliance: str, status: str) -> dict[str, Any]:
        base["llim_evaluation"] = summary
        finalize(base, classification, status, compliance)
        validate_instance(base, pack.decision_schema, "LLIM decision record")
        return base

    coverage_verdict, only_transaction_excluded = _coverage(case)
    coverage = add("LLIM-COVERAGE", coverage_verdict)
    if coverage == NA:
        plan = NA
        if only_transaction_excluded and (case.get("violation_identified") is True or "violation_identified_date" in case):
            merger, _ = _merger(case, limits)
            plan = add("LLIM-VIOLATION-PLAN", _violation_plan(case, NA, merger, limits))
        compliance = {NA: "Not Applicable", FAIL: "Non-Compliant", UNKNOWN: "Potential Issue", PASS: "Compliant"}[plan]
        return done("Not Covered", compliance, "Determined")

    claims = _claims(case, item_ids)
    related = _related_loans(case, limits)
    totals, levels, raising = _totals(case, claims, related)
    file_total = case.get("total_in_file")
    file_total = None if file_total is None else _money(file_total)
    file_total_conflict = file_total is not None and file_total > totals.gross

    limit_base = add("LLIM-LIMIT-BASE", _limit_base(case))
    add("LLIM-TOTAL-INCLUSIONS", (UNKNOWN, ["total_in_file"]) if file_total_conflict else _held(file_total, levels, 0))
    add("LLIM-PURCHASED-INTERESTS", _purchased(case, file_total, levels))
    attribution = [
        _attribution(case, _liability_of),
        _attribution(case, lambda item: _interdependence(item, limits)),
        _attribution(case, lambda item: _control(item, limits)),
    ]
    add("LLIM-ATTRIBUTION-LIABILITY", attribution[0])
    exceptions = [_abundance(entry.loan) for entry in related if entry.loan is not None]
    exceptions = [verdict for verdict in exceptions if verdict[0] != NA]
    add("LLIM-ABUNDANCE-OF-CAUTION",
        _duty(any(outcome == FAIL for outcome, _ in exceptions), [n for _, names in exceptions for n in names])
        if exceptions else (NA, []))
    add("LLIM-ATTRIBUTION-INTERDEPENDENCE", attribution[1])
    add("LLIM-ATTRIBUTION-CONTROL", attribution[2])
    add("LLIM-RELATED-DESIGNATION", _designation(file_total, attribution, related, levels))
    for kind, rule_id in _EXCLUSIONS.items():
        add(rule_id, _exclusion_rule(claims, kind))

    amount = case.get("limit_base_amount")
    ceiling = None if amount is None or limits is None else _money(amount) * _money(limits["limit_percent"]) / 100
    within_limit = (limit_base == PASS and ceiling is not None and not file_total_conflict
                    and not raising and totals.high <= ceiling)
    merger_verdict = _merger(case, limits, within_limit=within_limit)
    transition_verdict, transition_message = _transition(case, limits, within_limit=within_limit)
    limit_verdict = _limit(limit_base, merger_verdict[0], transition_verdict[0], totals, ceiling, raising,
                           file_total_conflict)
    limit = add("LLIM-LIMIT", limit_verdict)
    merger = add("LLIM-MERGER-ADVANCE", merger_verdict)
    transition = add("LLIM-TRANSITION-COMMITMENT", transition_verdict, transition_message)
    add("LLIM-VIOLATION-PLAN", _violation_plan(case, limit, merger, limits, transition=transition))

    summary.update(
        limit_amount=None if ceiling is None else float(ceiling),
        recorded_total=float(totals.recorded),
        recorded_total_less_unproven_exclusions=float(totals.low),
        possible_total=float(totals.high),
        excluded_amount=float(totals.excluded),
        all_amounts_recorded=not raising,
    )

    outcomes = {r["outcome"] for r in rules}
    if coverage == UNKNOWN:
        compliance = "Potential Issue" if FAIL in outcomes else "Unable To Determine"
        return done("Unable To Determine", compliance, "Unable To Determine")
    failed_duty = any(r["outcome"] == FAIL and r["rule_id"] not in _PERMISSIONS for r in rules)
    compliance = ("Non-Compliant" if failed_duty
                  else "Potential Issue" if outcomes & {FAIL, UNKNOWN, REVIEW} else "Compliant")
    return done("Covered", compliance, "Review Required" if REVIEW in outcomes else "Determined")
