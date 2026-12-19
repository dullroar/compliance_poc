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
from typing import Any, Callable, Iterable

from compliance_common.decision import base_record, finalize, rule
from compliance_common.pack import EvaluatorValidationError, Pack, as_date, load_pack, threshold_record, validate_instance

EVALUATOR_VERSION = "0.2.8"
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
    return (PASS if as_date(case["limit_base_as_of_date"], "limit_base_as_of_date") == _preceding_month_end(case)
            else FAIL), []


def _preceding_month_end(case: Case) -> date:
    return as_date(case["loan_date"], "loan_date").replace(day=1) - timedelta(days=1)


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


def _permission(checks: list[tuple[Condition, str]]) -> tuple[Verdict, str]:
    verdict = _verdict(_all(*(condition for condition, _ in checks)))
    failure = next((message for (value, _), message in checks if value is False), "")
    return verdict, failure


def _claim_condition(claim: dict[str, Any]) -> tuple[Verdict, str]:
    """The conditions of one exclusion claim (12 CFR 614.4358(b))."""
    kind = claim["type"]
    common = [(_is(claim, "documented_in_loan_file"), "The loan file does not document the exclusion claim."),
              ((True, []) if claim.get("amount") is not None else (None, ["amount"]), "")]
    if kind == "us_guaranty":
        own = [(_is(claim, "full_faith_and_credit_us_agency_guaranty"),
                "The file records that the guaranty lacks full faith and credit backing."),
               (_not(_is(claim, "evidence_guaranty_unenforceable")),
                "The file records evidence that the United States guaranty is unenforceable."),
               (_is(claim, "can_demonstrate_guaranty_compliance"),
                "The file records that the lender cannot demonstrate compliance with the guaranty terms.")]
    elif kind == "system_guaranty":
        own = [(_is(claim, "guarantor_is_system_institution"), "The guarantor is not a Farm Credit System institution."),
               (_is(claim, "agreement_under_614_4345"), "The guaranty is not under a qualifying System guaranty agreement."),
               (_not(_is(claim, "reviewing_institution_is_guarantor")), "The reviewing institution is the guarantor.")]
    elif kind == "us_obligations":
        value, amount = claim.get("current_market_value"), claim.get("amount")
        gaps = [name for name, found in (("current_market_value", value), ("amount", amount)) if found is None]
        covered: Condition = (None, gaps) if gaps else (_money(value) >= _money(amount), [])
        own = [(_is(claim, "collateral_kind", *_US_OBLIGATIONS),
                "The recorded collateral is not a qualifying United States obligation."),
               (covered, f"The collateral market value of {value} is below the claimed amount of {amount}.")]
    elif kind == "loan_sale":
        own = [(_is(claim, "sold_without_recourse"), "The loan sale has recourse."),
               (_is(claim, "agreement_shares_pro_rata"), "The loan sale agreement does not provide for pro rata sharing.")]
    elif kind == "lease_sale":
        own = [(_is(claim, "lease_interest_kind", *_LEASE_INTERESTS),
                "The file records a lease interest outside the qualifying types."),
               (_is(claim, "sold_without_recourse"), "The lease sale has recourse."),
               (_is(claim, "lease_payments_shared_pro_rata"), "The recorded lease payments are not shared pro rata.")]
    else:  # pooler_sale; the schema permits no other type.
        own = [(_is(claim, "sold_in_entirety"), "The file records that the loan was not sold to the pooler in its entirety."),
               (_is(claim, "pooler_certified_by_farmer_mac"), "The pooler lacks Farmer Mac certification."),
               (_is(claim, "subordinated_interest_purchased_for_title_viii"),
                "The file records no qualifying purchase of the subordinated interest.")]
    return _permission(own + common)


@dataclass(frozen=True)
class Claim:
    kind: str
    item: str | None
    amount: Decimal | None
    separate_portion: bool
    verdict: Verdict
    failure: str


def _claims(case: Case, item_ids: set[str]) -> list[Claim]:
    found = []
    for claim in case.get("exclusion_claims") or []:
        verdict, failure = _claim_condition(claim)
        item = claim.get("loan_id")
        if item not in item_ids and verdict[0] != FAIL:
            verdict = UNKNOWN, [*verdict[1], "loan_id"]  # No recorded amount can take this exclusion.
        amount = None if claim.get("amount") is None else _money(claim["amount"])
        found.append(Claim(claim["type"], item, amount, claim.get("separate_portion", False), verdict, failure))
    return found


def _exclusion_rule(claims: list[Claim], kind: str) -> tuple[Verdict, str]:
    found = [claim for claim in claims if claim.kind == kind]
    if not found:
        return (NA, []), "The file records no exclusion claim of this type."
    failure = next((claim.failure for claim in found if claim.verdict[0] == FAIL), "")
    verdict = _duty(any(claim.verdict[0] == FAIL for claim in found),
                    [name for claim in found for name in claim.verdict[1]])
    if verdict[0] == UNKNOWN:
        unresolved = next(claim for claim in found if claim.verdict[0] == UNKNOWN)
        if "loan_id" in unresolved.verdict[1]:
            return verdict, "An exclusion claim has no matching loan or interest in the file."
        return verdict, _unrecorded(unresolved.verdict[1])
    if failure:
        return verdict, failure
    amount = sum((claim.amount for claim in found), ZERO)
    return verdict, f"The file supports {len(found)} exclusion claims of this type with claimed amounts totaling {amount}."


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

def _abundance(loan: dict[str, Any]) -> tuple[Verdict, str]:
    if loan.get("abundance_of_caution_claimed") is not True:
        return (NA, []), ""
    return _permission([
        (_is(loan, "liability_kind", "guarantee"), "The claimed liability is a type other than a guarantee."),
        (_is(loan, "guarantee_analysis_in_file"), "The file lacks the analysis for the claimed guarantee."),
        (_is(loan, "loan_supports_decision_without_guarantee"), "The credit decision relies on the claimed guarantee."),
    ])


def _liability(loan: dict[str, Any]) -> Condition:
    """Keep recorded liability unless the guarantee qualifies for the exception."""
    liable = _is(loan, "borrower_liable")
    if liable[0] is True and _abundance(loan)[0][0] == PASS:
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


def _attribution(case: Case, limits: Limits, test: Callable[[Case], Condition],
                 describe: Callable[[Case], str], no_match: str) -> tuple[Verdict, str]:
    related = case.get("related_borrowers")
    if related is None:
        return (UNKNOWN, ["related_borrowers"]), "The file does not list the related borrowers."
    tested = [(item, test(item)) for item in related]
    verdict = _applies(_any(condition for _, condition in tested))
    if verdict[0] == UNKNOWN:
        return verdict, _unrecorded(verdict[1], case, limits)
    if verdict[0] == APPLIES:
        return verdict, describe(next(item for item, (value, _) in tested if value is True))
    if not related:
        return verdict, "The file lists zero related borrowers."
    return verdict, no_match


def _liability_of(related: dict[str, Any]) -> Condition:
    loans = related.get("loans")
    return (None, ["loans"]) if loans is None else _any(_liability(loan) for loan in loans)


def _liability_message(related: Case) -> str:
    loan = next(loan for loan in related["loans"] if _liability(loan)[0] is True)
    amount = loan.get("liability_amount")
    if amount is None:
        return "The file records liability on a related loan without recording its amount."
    return f"The file records borrower liability of {amount} on a related loan."


def _interdependence_message(related: Case) -> str:
    if related.get("assets_or_operations_commingled") is True:
        return "The file identifies commingled assets or operations for a related borrower."
    receipts = related["gross_receipts_percent_supplied_by_borrower"]
    return f"The borrower supplies {receipts} percent of a related borrower's gross receipts, and debt service depends on that income."


def _control_message(related: Case, limits: Limits) -> str:
    if _at_least(related, "borrower_stock_percent", limits, "control_stock_percent")[0] is True:
        return f"The borrower owns {related['borrower_stock_percent']} percent of a related borrower's stock."
    factor = next(label for field, label in (
        ("common_directorate", "common directors"),
        ("common_management", "common management"),
        ("borrower_controls_director_election", "control over director elections"),
        ("borrower_has_controlling_influence", "a controlling influence"),
    ) if related.get(field))
    return f"The borrower holds {related['borrower_voting_stock_percent']} percent of a related borrower's voting stock, with {factor}."


def _abundance_rule(related: list[RelatedLoan]) -> tuple[Verdict, str]:
    exceptions = [_abundance(entry.loan) for entry in related if entry.loan is not None]
    claimed = [(verdict, reason) for verdict, reason in exceptions if verdict[0] != NA]
    if not claimed:
        return (NA, []), "The file records no abundance of caution claim."
    verdict = _duty(any(outcome == FAIL for (outcome, _), _ in claimed),
                    [name for (_, gaps), _ in claimed for name in gaps])
    if verdict[0] == FAIL:
        return verdict, next(reason for (outcome, _), reason in claimed if outcome == FAIL)
    if verdict[0] == UNKNOWN:
        return verdict, _unrecorded(verdict[1])
    return verdict, f"The file supports {len(claimed)} abundance of caution claims with analysis showing the credit decisions can stand without the guarantees."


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
                 levels: list[Level], case: Case, limits: Limits) -> tuple[Verdict, str]:
    if all(outcome == NA for outcome, _ in rules):
        return (NA, []), "The record establishes no basis to attribute a related loan."
    attributed = [entry for entry in related if entry.loan is not None
                  and (entry.full[0] is True or entry.liable[0] is True)]
    gaps = [name for outcome, names in rules if outcome == UNKNOWN for name in names]
    if any(outcome == APPLIES for outcome, _ in rules):
        held = _held(file_total, levels, 2)
        if any(entry.loan.get("designated_related") is False for entry in attributed):
            return (FAIL, []), "The file does not designate an attributed loan as related."
        if held[0] == FAIL:
            return held, _held_message(held, file_total, levels, 2, "attributed loan")
        gaps += held[1]
        gaps += ["designated_related" for entry in attributed if entry.loan.get("designated_related") is None]
    unknown = any(outcome == UNKNOWN for outcome, _ in rules)
    if gaps or unknown:
        return (UNKNOWN, gaps), _unrecorded(gaps, case, limits)
    return (PASS, []), f"The file designates {len(attributed)} related loans and includes their recorded amounts totaling {levels[2].amount}."


# --- Limit, merger and violation plan -------------------------------------------------------------------------------

def _add_years(day: date, years: int) -> date:
    year = day.year + years
    return day.replace(year=year, day=min(day.day, calendar.monthrange(year, day.month)[1]))


def _merger(case: Case, limits: Limits, *, within_limit: bool = False,
            total: Decimal | None = None, ceiling: Decimal | None = None) -> tuple[Verdict, str]:
    cause = case.get("excess_from_merger_or_acquisition")
    if cause is None:
        return (UNKNOWN, ["excess_from_merger_or_acquisition"]), "The file does not record whether a merger caused an excess."
    if cause is False:
        return (NA, []), "The file records no excess caused by a merger or acquisition."
    if within_limit:
        return (UNKNOWN, []), f"The file records a merger excess, but the total of {total} is within the {ceiling} limit."

    merged = case.get("merger_or_acquisition_date")
    made = case.get("loan_date")
    end = case.get("extension_or_renewal_end_date")
    gaps = [name for name, value in (
        ("merger_or_acquisition_date", merged), ("loan_date", made), ("extension_or_renewal_end_date", end),
    ) if value is None]
    in_time: Condition = (None, gaps or ["loan_date"])
    timing_issue = ""
    deadline = None
    if merged is not None and limits is not None:
        start = as_date(merged, "merger_or_acquisition_date")
        deadline = _add_years(start, limits["merger_period_years"])
        when = as_date(made, "loan_date") if made is not None else None
        end_date = as_date(end, "extension_or_renewal_end_date") if end is not None else None
        # A merger after the date of the loan is in conflict with the recorded cause.
        if when is not None and start > when:
            in_time = None, ["merger_or_acquisition_date", *gaps]
            timing_issue = f"The merger or acquisition date {start} follows the loan date {when}."
        elif when is not None and when > deadline:
            in_time = False, []
            timing_issue = f"The loan date {when} follows the {deadline} deadline for the {start} merger or acquisition."
        elif end_date is not None and end_date > deadline:
            in_time = False, []
            timing_issue = f"The extension or renewal ends on {end_date}, after the {deadline} deadline for the {start} merger or acquisition."
        elif not gaps:
            in_time = True, []

    advances = case.get("advances_in_merger_period")
    years = [case.get(name) for name in
             ("advances_prior_year", "advances_second_prior_year", "advances_third_prior_year")]
    year_gaps = [name for name, value in zip(
        ("advances_prior_year", "advances_second_prior_year", "advances_third_prior_year"), years) if value is None]
    within: Condition = (None, [*(["advances_in_merger_period"] if advances is None else []), *year_gaps])
    cap = None
    if advances is not None and limits is not None:
        growth = _money(limits["merger_advance_percent"]) / 100
        permitted = [growth * _money(years[0])] if years[0] is not None else []
        if not year_gaps:
            permitted.append(growth * sum((_money(value) for value in years), ZERO) / len(years))
        cap = max(permitted, default=None)
        if cap is not None and _money(advances) <= cap:
            within = True, []
        elif not year_gaps:
            within = False, []
    extension = _is(case, "extension_or_renewal")
    verdict = _verdict(_all(extension, in_time, within))
    if verdict[0] == FAIL:
        if extension[0] is False:
            return verdict, "The file records that the loan was neither extended nor renewed."
        if in_time[0] is False:
            return verdict, timing_issue
        return verdict, f"Advances of {advances} after the {merged} merger or acquisition exceed the cap of {cap}."
    if verdict[0] == UNKNOWN:
        return verdict, timing_issue or _unrecorded(verdict[1], case, limits)
    return verdict, f"After the {merged} merger or acquisition, the extension or renewal ends on {end} by {deadline}, with advances of {advances} within {cap}."


def _transition(case: Case, limits: Limits, *, within_limit: bool) -> tuple[Verdict, str]:
    kind = case.get("transaction_kind")
    committed = case.get("commitment_date")
    if committed is None:
        if kind not in (None, "new_advance"):
            return (NA, []), "The transaction is not an advance of new funds."
        return (NA, []), "The case gives no commitment date for a transition claim."
    amount = case.get("commitment_amount", "unrecorded")
    funded = case.get("commitment_funded_amount", "unrecorded")
    fact = f"The {committed} commitment for {amount} has {funded} funded"
    if kind not in (None, "new_advance"):
        return (NA, []), f"{fact}, with no new advance in this transaction."
    if within_limit:
        return (NA, []), f"{fact}, and the borrower total is within the limit."

    commitment_date = as_date(committed, "commitment_date")
    if limits is not None:
        effective_date = as_date(limits["transition_effective_date"], "transition_effective_date")
        if commitment_date >= effective_date:
            return (NA, []), f"{fact}, with a commitment date on or after {effective_date}."
    made = case.get("loan_date")
    if made is not None and commitment_date > as_date(made, "loan_date"):
        return (UNKNOWN, []), f"{fact}, but the commitment date follows the loan date {made}."
    if kind is None:
        return (UNKNOWN, ["transaction_kind"]), f"{fact}, with no transaction kind recorded."
    if limits is None:
        return (UNKNOWN, []), f"{fact}, with no pack values for the transaction date."

    gaps = [name for name in ("commitment_amount", "commitment_funded_amount") if case.get(name) is None]
    if not gaps and _money(funded) > _money(amount):
        return (FAIL, []), f"{fact}, which exceeds the legal commitment."
    for name, failure in (
        ("commitment_within_limit_when_made", "but the commitment exceeded the limit when made"),
        ("commitment_terms_unchanged", "but the commitment terms changed after the transition date"),
    ):
        value, missing = _is(case, name)
        if value is False:
            return (FAIL, []), f"{fact}, {failure}."
        gaps.extend(missing)
    if made is None:
        gaps.append("loan_date")
    if gaps:
        return (UNKNOWN, gaps), f"{fact}, with no {_fact_name(gaps[0])} recorded."
    return (PASS, []), f"{fact} and remains in force on its original terms."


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


def _violation_plan(case: Case, limit: str, merger: str, limits: Limits, *, transition: str = NA) -> tuple[Verdict, str]:
    if merger == PASS:
        return (NA, []), "The file supports the recorded merger or acquisition claim."
    identified, found_on = case.get("violation_identified"), case.get("violation_identified_date")
    if identified is not True:
        if found_on is not None:
            return (UNKNOWN, ["violation_identified"]), f"The file gives an identification date of {found_on} without confirming a violation."
        if limit == PASS or transition == PASS:
            return (NA, []), "The file does not identify a violation, and the limit or transition check gives no violation."
        if identified is False:
            return (UNKNOWN, ["violation_identified"]), "The file reports no violation, but the limit check does not establish compliance."
        return (UNKNOWN, ["violation_identified"]), "The file does not record whether a violation was identified."
    if found_on is None:
        return (UNKNOWN, ["violation_identified_date"]), "The file identifies a violation without recording its identification date."
    if limits is None:
        return (UNKNOWN, ["loan_date"]), _unrecorded(["loan_date"], case, limits)
    identified_date = as_date(found_on, "violation_identified_date")
    written = case.get("violation_plan_date")
    written_date = None if written is None else as_date(written, "violation_plan_date")
    if written_date is not None and written_date < identified_date:
        return (UNKNOWN, []), f"The plan date {written_date} precedes the identification date {identified_date}."
    deadline = _violation_plan_deadline(identified_date, limits)
    days = limits["violation_plan_days"]
    ended = as_date(case["review_date"], "review_date") > deadline
    filed = case.get("violation_plan_in_loan_file")
    if filed is None:
        return (UNKNOWN, ["violation_plan_in_loan_file"]), "The record does not say whether the loan file holds a violation plan."
    if filed is False:
        if ended:
            return (FAIL, []), f"The loan file lacks a plan after the {days}-day deadline of {deadline}."
        return (UNKNOWN, ["violation_plan_in_loan_file"]), f"The loan file has no plan as of {case['review_date']}, with a deadline of {deadline}."
    actions = case.get("violation_plan_has_specific_actions")
    if written_date is not None and written_date > deadline:
        return (FAIL, []), f"The plan date {written_date} follows the {days}-day deadline of {deadline}."
    if actions is False:
        verdict = (FAIL, []) if ended else (UNKNOWN, ["violation_plan_has_specific_actions"])
        return verdict, f"The plan lacks specific actions as of {case['review_date']}, with a deadline of {deadline}."
    gaps = [name for name, value in (("violation_plan_date", written), ("violation_plan_has_specific_actions", actions))
            if value is None]
    if gaps:
        return (UNKNOWN, gaps), _unrecorded(gaps)
    return (PASS, []), f"The filed plan has specific actions and is dated {written_date}, within the {days}-day deadline of {deadline}."


# --- Record ---------------------------------------------------------------------------------------------------------

def _fact_name(field: str) -> str:
    return {
        "agreement_shares_pro_rata": "whether the sale agreement provides for pro rata sharing",
        "agreement_under_614_4345": "a qualifying System guaranty agreement",
        "borrower_complies_with_system_borrower_criteria": "eligibility under the System borrower criteria",
        "commitment_within_limit_when_made": "confirmation that the commitment was within the limit when made",
        "commitment_terms_unchanged": "confirmation that the commitment terms stayed the same",
        "designated_related": "the designation of an attributed loan",
        "documented_in_loan_file": "whether the loan file documents the exclusion claim",
        "extension_or_renewal": "whether the loan was extended or renewed",
        "full_faith_and_credit_us_agency_guaranty": "whether the United States guaranty has full faith and credit backing",
        "in_total": "inclusion of a loan or interest in the file total",
        "loan_supports_decision_without_guarantee": "whether the credit decision relies on the guarantee",
        "sold_without_recourse": "whether the sale has recourse",
        "subordinated_interest_purchased_for_title_viii": "whether the subordinated interest purchase qualifies",
        "violation_plan_has_specific_actions": "whether the plan lists specific actions",
    }.get(field, field.replace("_", " "))


def _unrecorded(gaps: list[str], case: Case | None = None, limits: Limits = None) -> str:
    field = gaps[0]
    if field == "loan_date" and case is not None and case.get(field) is not None and limits is None:
        return f"The pack has no values for the recorded loan date {case[field]}."
    if field == "exclusion_claims":
        return "Unresolved or overlapping exclusion claims can change the amount that counts in the total."
    return f"The file does not record {_fact_name(field)}."


def _coverage_message(case: Case, verdict: Verdict, only_transaction_excluded: bool) -> str:
    outcome, gaps = verdict
    if outcome == UNKNOWN:
        return _unrecorded(gaps)
    if outcome == NA:
        lender = case.get("lender_kind")
        if lender == "other":
            return "The file records a lender type outside the covered category."
        if lender not in (None, "direct_lender_association"):
            return f"The recorded lender is a {lender.replace('_', ' ')}."
        if only_transaction_excluded:
            return "The file records no covered transaction."
        return "The file identifies a System association or other financing institution that meets the System borrower criteria."
    kind = case["transaction_kind"].replace("_", " ")
    return f"The file records a {kind} by a direct lender association."


def _base_message(case: Case, verdict: Verdict) -> str:
    outcome, gaps = verdict
    if outcome == UNKNOWN:
        return _unrecorded(gaps)
    amount, recorded, loan_date = case["limit_base_amount"], case["limit_base_as_of_date"], case["loan_date"]
    preceding = _preceding_month_end(case)
    if outcome == FAIL:
        return f"The base of {amount} is dated {recorded} instead of {preceding} for the loan dated {loan_date}."
    return f"The base of {amount} is dated {recorded}, the month end before the loan date {loan_date}."


def _held_message(verdict: Verdict, file_total: Decimal | None, levels: list[Level], number: int, portion: str) -> str:
    outcome, gaps = verdict
    level = levels[number]
    if outcome == UNKNOWN:
        return _unrecorded(gaps)
    if outcome == NA:
        return "The file lists no separate purchased interests."
    if outcome == FAIL:
        if level.omitted:
            return f"The file marks a recorded {portion} amount as outside the borrower total."
        minimum = sum((item.minimum for item in levels[:number + 1]), ZERO)
        return f"The file total of {file_total} is below the minimum of {minimum} after including recorded {portion} amounts."
    return f"The file total of {file_total} includes the recorded {portion} amounts totaling {level.amount}."


def _limit_message(case: Case, verdict: Verdict, base: str, merger: str, transition: str, totals: Totals,
                   ceiling: Decimal | None, limits: Limits, file_total: Decimal | None, file_total_conflict: bool) -> str:
    outcome, gaps = verdict
    if outcome == UNKNOWN:
        if base == FAIL:
            return f"The base date {case['limit_base_as_of_date']} prevents a limit comparison for the loan dated {case['loan_date']}."
        if gaps == ["total_in_file"] and file_total_conflict:
            return f"The file total of {file_total} exceeds the gross recorded total of {totals.gross}."
        if gaps:
            return _unrecorded(gaps, case, limits)
        if base == UNKNOWN:
            return "The file does not establish a dated limit base for the loan."
        return f"The total of at least {totals.low} exceeds the {ceiling} limit, with the transition claim unresolved."
    if outcome == REVIEW:
        permissions = " and ".join(rule_id for rule_id, value in (
            ("LLIM-MERGER-ADVANCE", merger), ("LLIM-TRANSITION-COMMITMENT", transition),
        ) if value == PASS)
        return f"The total of {totals.recorded} exceeds the {ceiling} limit and needs review under {permissions}."
    limit = f"the {ceiling} limit ({limits['limit_percent']} percent of the {case['limit_base_amount']} base)"
    if outcome == FAIL:
        return f"The total of at least {totals.low} exceeds {limit}."
    return f"The total of {totals.recorded} is within {limit}."


def _item_ids(case: Case) -> set[str]:
    """One amount is counted one time, so each loan and interest has its own ID."""
    ids = [item["id"] for key in ("borrower_loans", "purchased_interests") for item in case.get(key) or []]
    ids += [loan["id"] for related in case.get("related_borrowers") or [] for loan in related.get("loans") or []]
    repeated = sorted({item for item in ids if ids.count(item) > 1 or item == NEW})
    if repeated:
        raise EvaluatorValidationError(f"LLIM loan IDs must be unique and not {NEW!r}: {', '.join(repeated)}")
    return {NEW, *ids}


def _evaluate_llim(case: Case, *, released_limit=None, current_overrides=None) -> dict[str, Any]:
    """Evaluate the native case, optionally using an independently selected limit."""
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
    if current_overrides is not None and limits is not None:
        limits = {**limits, **current_overrides}
    if released_limit is not None and limits is not None:
        limits = {**limits, "limit_percent": released_limit}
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

    def add(rule_id: str, verdict: Verdict, message: str) -> str:
        outcome, gaps = verdict
        rules.append(rule(rule_id, outcome, "regulatory", message))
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
    coverage = add("LLIM-COVERAGE", coverage_verdict, _coverage_message(case, coverage_verdict, only_transaction_excluded))
    if coverage == NA:
        plan = NA
        if only_transaction_excluded and (case.get("violation_identified") is True or "violation_identified_date" in case):
            (merger, _), _ = _merger(case, limits)
            plan = add("LLIM-VIOLATION-PLAN", *_violation_plan(case, NA, merger, limits))
        compliance = {NA: "Not Applicable", FAIL: "Non-Compliant", UNKNOWN: "Potential Issue", PASS: "Compliant"}[plan]
        return done("Not Covered", compliance, "Determined")

    claims = _claims(case, item_ids)
    related = _related_loans(case, limits)
    totals, levels, raising = _totals(case, claims, related)
    file_total = case.get("total_in_file")
    file_total = None if file_total is None else _money(file_total)
    file_total_conflict = file_total is not None and file_total > totals.gross

    base_verdict = _limit_base(case)
    limit_base = add("LLIM-LIMIT-BASE", base_verdict, _base_message(case, base_verdict))
    if file_total_conflict:
        add("LLIM-TOTAL-INCLUSIONS", (UNKNOWN, ["total_in_file"]),
            f"The file total of {file_total} exceeds the gross recorded total of {totals.gross}.")
    else:
        held = _held(file_total, levels, 0)
        add("LLIM-TOTAL-INCLUSIONS", held, _held_message(held, file_total, levels, 0, "borrower loan"))
    purchased = _purchased(case, file_total, levels)
    add("LLIM-PURCHASED-INTERESTS", purchased, _held_message(purchased, file_total, levels, 1, "purchased interest"))

    liability, message = _attribution(case, limits, _liability_of, _liability_message,
                                      "No listed related loan has borrower liability that counts toward attribution.")
    add("LLIM-ATTRIBUTION-LIABILITY", liability, message)
    add("LLIM-ABUNDANCE-OF-CAUTION", *_abundance_rule(related))
    interdependence, message = _attribution(case, limits, lambda item: _interdependence(item, limits),
                                           _interdependence_message,
                                           "No listed related borrower has recorded financial interdependence.")
    add("LLIM-ATTRIBUTION-INTERDEPENDENCE", interdependence, message)
    control, message = _attribution(case, limits, lambda item: _control(item, limits),
                                    lambda item: _control_message(item, limits),
                                    "The file records no controlling interest in a listed related borrower.")
    add("LLIM-ATTRIBUTION-CONTROL", control, message)
    add("LLIM-RELATED-DESIGNATION", *_designation(file_total, [liability, interdependence, control], related, levels,
                                                 case, limits))
    for kind, rule_id in _EXCLUSIONS.items():
        add(rule_id, *_exclusion_rule(claims, kind))

    amount = case.get("limit_base_amount")
    ceiling = None if amount is None or limits is None else _money(amount) * _money(limits["limit_percent"]) / 100
    within_limit = (limit_base == PASS and ceiling is not None and not file_total_conflict
                    and not raising and totals.high <= ceiling)
    merger_verdict, merger_message = _merger(case, limits, within_limit=within_limit,
                                             total=totals.recorded, ceiling=ceiling)
    transition_verdict, transition_message = _transition(case, limits, within_limit=within_limit)
    limit_verdict = _limit(limit_base, merger_verdict[0], transition_verdict[0], totals, ceiling, raising,
                           file_total_conflict)
    limit = add("LLIM-LIMIT", limit_verdict, _limit_message(case, limit_verdict, limit_base, merger_verdict[0],
                                                          transition_verdict[0], totals, ceiling, limits, file_total,
                                                          file_total_conflict))
    merger = add("LLIM-MERGER-ADVANCE", merger_verdict, merger_message)
    transition = add("LLIM-TRANSITION-COMMITMENT", transition_verdict, transition_message)
    add("LLIM-VIOLATION-PLAN", *_violation_plan(case, limit, merger, limits, transition=transition))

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


def evaluate_llim(case: Case) -> dict[str, Any]:
    """Evaluate a canonical lending limit case without network or model calls."""
    return _evaluate_llim(case)
