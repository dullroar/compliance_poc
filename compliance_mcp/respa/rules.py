"""Deterministic evaluator for the origination duties of the Real Estate Settlement Procedures Act (Regulation X).

It follows the regime specification `specs/regimes/respa.md` (12 CFR 1024.2, 1024.5, 1024.14, 1024.15, 1024.17 and
1024.20). Each rule ID is a requirement ID of that file.

The facts come from the case. A fact that is not recorded is never compliance. A recorded failure wins over a missing fact.
The evaluator does not read documents and does not calculate an escrow account analysis.
"""
from __future__ import annotations

import math
from datetime import date, timedelta
from fractions import Fraction
from pathlib import Path
from typing import Any

from compliance_common.decision import base_record, finalize, rule
from compliance_common.pack import EvaluatorValidationError, Pack, as_date, load_pack, threshold_record, validate_instance

EVALUATOR_VERSION = "0.10.0"
PACK_DIR = Path(__file__).resolve().parent / "pack"

_TIMING = "RESPA-COUNSELING-LIST-TIMING"
_STATEMENT_ITEMS = (
    "monthly_mortgage_payment", "escrow_portion", "itemized_estimated_charges", "anticipated_disbursement_dates",
    "cushion", "trial_running_balance", "identifies_each_payee")
_LENDER_FLAGS = (
    "federally_regulated_or_insured", "federal_agency_or_program_assisted", "intends_to_sell_to_named_agency",
    "originated_by_dealer_or_mortgage_broker")
_REPRESENTATIVES = ("attorney", "credit_reporting_agency", "real_estate_appraiser")


def _pack() -> Pack:
    return load_pack("respa", PACK_DIR, ("thresholds", "authorities"))


def validate_respa_rule_pack() -> None:
    _pack()


def validate_respa_decision_record(record: dict[str, Any]) -> None:
    validate_instance(record, _pack().decision_schema, "RESPA decision record")


def _amount(value: Any) -> Fraction | None:
    """An exact amount, so that one-sixth and one-twelfth have no rounding error."""
    return None if value is None else Fraction(str(value))


class _Case:
    """Reads the facts of a case and keeps the record of the facts used and the facts missing."""

    def __init__(self, case: dict[str, Any], facts: list, missing: list, values: dict[str, Any] | None, review: date):
        self.case, self.facts, self.missing, self.values, self.review = case, facts, missing, values, review
        self.outcomes: dict[str, str] = {}
        self._used: set[str] = set()
        self._absent: set[str] = set()

    def get(self, path: str) -> Any:
        """The value at a dotted path, or None when it is not recorded."""
        value: Any = self.case
        for part in path.split("."):
            value = value.get(part) if isinstance(value, dict) else None
        if value is not None and value != "" and path not in self._used:
            self._used.add(path)
            self.facts.append({"field": path, "value": value})
        return None if value == "" else value

    def date(self, path: str) -> date | None:
        value = self.get(path)
        return None if value is None else as_date(value, path)

    def need(self, path: str, unknown: list[str]) -> Any:
        value = self.get(path)
        if value is None:
            unknown.append(path)
        return value

    def need_date(self, path: str, unknown: list[str]) -> date | None:
        value = self.need(path, unknown)
        return None if value is None else as_date(value, path)

    def value(self, name: str, unknown: list[str]) -> Any:
        """A value of the regulation from the pack, for the review date."""
        if self.values is None:
            unknown.append("pack_values_for_review_date")
            return None
        return self.values[name]

    def result(self, rule_id: str, outcome: str, message: str) -> dict[str, Any]:
        self.outcomes[rule_id] = outcome
        return rule(rule_id, outcome, "regulatory", message)

    def unable(self, rule_id: str, unknown: list[str], message: str) -> dict[str, Any]:
        for field in unknown:
            if field not in self._absent:
                self._absent.add(field)
                self.missing.append({"field": field, "reason": f"needed to test {rule_id}"})
        return self.result(rule_id, "unable_to_determine", message)

    def verdict(self, rule_id: str, failed: bool, unknown: list[str], message: str) -> dict[str, Any]:
        """A recorded failure wins. Else each unrecorded fact is reported and the duty is not shown as met."""
        if failed:
            return self.result(rule_id, "not_satisfied", message)
        if unknown:
            return self.unable(rule_id, list(dict.fromkeys(unknown)), message)
        return self.result(rule_id, "satisfied", message)

    def coverage(self, rule_id: str, excluded: bool, unknown: list[str], message: str) -> dict[str, Any]:
        if excluded:
            return self.result(rule_id, "does_not_apply", message)
        if unknown:
            return self.unable(rule_id, unknown, message)
        return self.result(rule_id, "applies", message)


# Coverage. `applies` means that the rule does not remove the loan from the regime.

def _security(c: _Case) -> dict[str, Any]:
    rid = "RESPA-COVERAGE-SECURITY"
    message = "A lien on residential real property with a home secures the loan (12 CFR 1024.2(b))."
    residential = c.get("property.residential")
    structure, home = c.get("property.one_to_four_family_structure"), c.get("property.manufactured_home")
    lien = c.get("security.lien_position")
    contract = c.get("security.installment_land_contract")
    funded = c.get("security.contract_funded_by_maker_of_mortgage_loans")
    has_home = True if True in (structure, home) else (False if (structure, home) == (False, False) else None)
    has_lien = None if lien is None else lien != "none"
    has_contract = False if False in (contract, funded) else (True if (contract, funded) == (True, True) else None)
    secured = True if True in (has_lien, has_contract) else (False if (has_lien, has_contract) == (False, False) else None)
    unknown: list[str] = []
    if residential is None:
        unknown.append("property.residential")
    if has_home is None:
        unknown += [f for f, v in (("property.one_to_four_family_structure", structure),
                                   ("property.manufactured_home", home)) if v is None]
    if secured is None:
        unknown += [f for f, v in (("security.lien_position", lien), ("security.installment_land_contract", contract),
                                   ("security.contract_funded_by_maker_of_mortgage_loans", funded)) if v is None]
    return c.coverage(rid, False in (residential, has_home, secured), unknown, message)


def _creditor_path(c: _Case, loans: Any, minimum: Any, unknown: list[str]) -> bool | None:
    """Paragraph (1)(ii)(D): a creditor that is not a State agency and that lends more than the minimum a year."""
    if loans is None or minimum is None:
        return None
    if loans <= minimum:
        return False
    creditor = c.get("lender.creditor_under_15_usc_1602g")
    state = c.get("lender.state_agency_or_instrumentality")
    if creditor is False or state is True:
        return False
    if creditor is True and state is False:
        return True
    unknown += [f for f, v in (("lender.creditor_under_15_usc_1602g", creditor),
                               ("lender.state_agency_or_instrumentality", state)) if v is None]
    return None


def _lender(c: _Case) -> dict[str, Any]:
    rid = "RESPA-COVERAGE-LENDER"
    message = "The loan is made, backed, sold or originated in a way that the definition names (12 CFR 1024.2(b))."
    unknown: list[str] = []
    flags = [c.need(f"lender.{name}", unknown) for name in _LENDER_FLAGS]
    flags.append(c.need("reverse_mortgage", unknown))
    loans = c.need("lender.annual_residential_real_estate_loans", unknown)
    minimum = None if loans is None else c.value("lender_annual_loans_above", unknown)
    flags.append(_creditor_path(c, loans, minimum, unknown))
    if True in flags:
        return c.result(rid, "applies", message)
    return c.coverage(rid, all(flag is False for flag in flags), unknown, message)


def _state(c: _Case) -> dict[str, Any]:
    unknown: list[str] = []
    location = c.need("property.location", unknown)
    return c.coverage("RESPA-COVERAGE-STATE", location == "outside_the_united_states", unknown,
                      "The property is in a State; territories and the District of Columbia are States (12 CFR 1024.2(b)).")


def _business(c: _Case) -> dict[str, Any]:
    unknown: list[str] = []
    purpose = c.need("primary_purpose", unknown)
    return c.coverage("RESPA-EXEMPT-BUSINESS-PURPOSE", purpose in ("business", "commercial", "agricultural"), unknown,
                      "The credit is not primarily for a business, commercial or agricultural purpose (12 CFR 1024.5(b)(2)).")


def _temporary(c: _Case) -> dict[str, Any]:
    rid = "RESPA-EXEMPT-TEMPORARY-FINANCING"
    message = "The loan is not temporary financing or a bridge loan (12 CFR 1024.5(b)(3))."
    if c.get("temporary.bridge_or_swing_loan") is True:
        return c.result(rid, "does_not_apply", message)
    unknown: list[str] = []
    temporary = c.need("temporary.temporary_financing", unknown)
    if temporary is not True:
        return c.coverage(rid, False, unknown, message)
    # The conditions on conversion, title and term are for construction loans. A loan that is not recorded as another
    # kind of loan gets them too.
    if c.get("temporary.construction_of_1_to_4_family_residential") is False:
        commitment = c.need("temporary.permanent_financing_commitment", unknown)
        return c.coverage(rid, commitment is False, unknown, message)
    flags = [c.need(f"temporary.{name}", unknown) for name in (
        "convertible_to_permanent_by_same_lender", "finances_transfer_to_first_user",
        "permanent_financing_commitment")]
    term, builder = c.get("temporary.term_months"), c.get("temporary.borrower_is_bona_fide_builder")
    years = c.value("temporary_term_years", unknown)
    long_term = None if term is None or years is None else term >= 12 * years
    if long_term is False or builder is True:
        flags.append(False)
    elif long_term is True and builder is False:
        flags.append(True)
    else:
        flags.append(None)
        unknown += [f for f, v in (("temporary.term_months", term),
                                   ("temporary.borrower_is_bona_fide_builder", builder)) if v is None]
    if True in flags:
        return c.result(rid, "applies", message)
    return c.coverage(rid, all(flag is False for flag in flags), unknown, message)


def _vacant_land(c: _Case) -> dict[str, Any]:
    rid = "RESPA-EXEMPT-VACANT-LAND"
    message = "The loan is not secured by vacant land with no home to follow (12 CFR 1024.5(b)(4))."
    vacant = c.get("vacant_land.property_is_vacant")
    if vacant is False:
        return c.result(rid, "applies", message)
    unknown: list[str] = []
    if vacant is None:
        unknown.append("vacant_land.property_is_vacant")
    places = c.need("vacant_land.proceeds_will_construct_or_place_home", unknown)
    if places is False:
        return c.coverage(rid, vacant is True, unknown, message)
    if places is None:
        return c.unable(rid, unknown, message)
    months, lien = c.get("vacant_land.months_from_settlement_to_home"), c.get("vacant_land.lien_on_that_property")
    years = c.value("vacant_land_years", unknown)
    soon = None if months is None or years is None else months <= 12 * years
    if lien is True or soon is True:
        return c.result(rid, "applies", message)
    unknown += [f for f, v in (("vacant_land.months_from_settlement_to_home", months),
                               ("vacant_land.lien_on_that_property", lien)) if v is None]
    return c.coverage(rid, vacant is True and soon is False and lien is False, unknown, message)


def _transaction(c: _Case) -> dict[str, Any]:
    rid = "RESPA-EXEMPT-TRANSACTION"
    message = "The transaction makes a new covered loan (12 CFR 1024.5(b)(5) to (7))."
    unknown: list[str] = []
    kind = c.need("transaction.kind", unknown)
    excluded = False
    if kind == "assumption":
        excluded = c.need("transaction.lender_has_right_to_approve_assumption", unknown) is False
    elif kind == "conversion":
        consistent = c.need("transaction.consistent_with_original_instrument", unknown)
        new_note = c.need("transaction.new_note_required", unknown)
        excluded = consistent is True and new_note is False
        if consistent is False or new_note is True:
            unknown = []
    elif kind == "secondary_market_transfer":
        excluded = c.need("transaction.bona_fide_transfer", unknown) is True
    elif kind == "change_not_a_refinancing":
        # A change of one of the five kinds of the definition "Refinancing" is not a refinancing only with the same
        # lender and with the conditions of its paragraph met. Else it is a refinancing and the loan is covered.
        same = c.need("transaction.same_lender", unknown)
        met = c.need("transaction.exclusion_conditions_met", unknown)
        if same is False or met is False:
            return c.result(rid, "applies", message)
        c.need("transaction.refinancing_exclusion", unknown)
        excluded = same is True and met is True and not unknown
    return c.coverage(rid, excluded, unknown, message)


_COVERAGE = (_security, _lender, _state, _business, _temporary, _vacant_land, _transaction)


# Section 8

_PRICE_KINDS = ("attorney_services", "title_agent_services", "lender_agent_services", "bona_fide_compensation")


def _referral_fee(c: _Case) -> dict[str, Any]:
    rid = "RESPA-REFERRAL-FEE"
    message = "No thing of value is given or accepted for a referral (12 CFR 1024.14(b))."
    unknown: list[str] = []
    payments = c.need("referral_payments", unknown)
    failed, review = False, False
    for item in payments or []:
        kind = item.get("permitted_kind")
        repeated = item.get("repeated_and_connected_to_volume")
        price = item.get("price_reasonably_related_to_market_value")
        if kind is None:
            unknown.append("referral_payments.permitted_kind")
        if repeated is None:
            unknown.append("referral_payments.repeated_and_connected_to_volume")
        if price is None and kind in _PRICE_KINDS:  # the kinds of 12 CFR 1024.14(g)(1)(i) to (iv)
            unknown.append("referral_payments.price_reasonably_related_to_market_value")
        failed = failed or kind == "not_permitted"
        review = review or repeated is True or price is False
    if not failed and review:
        return c.result(rid, "review_required", message)
    return c.verdict(rid, failed, unknown, message)


def _unearned_fee(c: _Case) -> dict[str, Any]:
    rid = "RESPA-UNEARNED-FEE"
    message = "Each charge and each split is for a service that was performed (12 CFR 1024.14(c) and (g)(3))."
    unknown: list[str] = []
    charges = c.need("settlement_charges", unknown)
    failed = False
    for item in charges or []:
        service, duplicate = item.get("service"), item.get("duplicate_of_another_charge")
        added, distinct = item.get("added_service_by_referral_source"), item.get("actual_necessary_and_distinct")
        failed = failed or service in ("nominal", "none") or duplicate is True or (added is True and distinct is False)
        if service is None:
            unknown.append("settlement_charges.service")
        if duplicate is None:
            unknown.append("settlement_charges.duplicate_of_another_charge")
        if added is None:
            unknown.append("settlement_charges.added_service_by_referral_source")
        if added is True and distinct is None:
            unknown.append("settlement_charges.actual_necessary_and_distinct")
    return c.verdict(rid, failed, unknown, message)


# Affiliated business arrangements

def _affiliate_gate(c: _Case, rule_id: str, message: str) -> dict[str, Any] | None:
    referral = c.get("referral_to_affiliated_provider")
    if referral is False:
        return c.result(rule_id, "does_not_apply", message)
    if referral is None:
        return c.unable(rule_id, ["referral_to_affiliated_provider"], message)
    return None


def _disclosure(c: _Case) -> dict[str, Any]:
    rid = "RESPA-AFBA-DISCLOSURE"
    message = "A written disclosure of the affiliation is given on a separate paper (12 CFR 1024.15(b)(1))."
    gate = _affiliate_gate(c, rid, message)
    if gate:
        return gate
    unknown: list[str] = []
    given = c.need("affiliated_business.disclosure.given", unknown)
    failed = given is False
    if not failed:
        for name in ("written", "appendix_d_format", "separate_paper"):
            failed = c.need(f"affiliated_business.disclosure.{name}", unknown) is False or failed
        if c.get("affiliated_business.disclosure.electronic") is True:  # 12 CFR 1024.3
            consent = c.need("affiliated_business.disclosure.electronic_consent_recorded", unknown)
            failed = consent is False or failed
    return _disclosure_verdict(c, rid, failed, unknown, message)


def _disclosure_verdict(c: _Case, rid: str, failed: bool, unknown: list[str], message: str) -> dict[str, Any]:
    """A failure with a claimed bona fide error is `review_required` (12 CFR 1024.15(b)(1)(iii))."""
    if failed and c.get("affiliated_business.bona_fide_error_claimed") is True:
        return c.result(rid, "review_required", message)
    return c.verdict(rid, failed, unknown, message)


def _disclosure_content(c: _Case) -> dict[str, Any]:
    rid = "RESPA-AFBA-DISCLOSURE-CONTENT"
    message = "The disclosure states the relationship and an estimated charge or range (12 CFR 1024.15(b)(1))."
    gate = _affiliate_gate(c, rid, message)
    if gate:
        return gate
    unknown: list[str] = []
    failed = c.get("affiliated_business.disclosure.given") is False
    if not failed:
        for name in ("states_relationship_and_interest", "states_estimated_charge"):
            failed = c.need(f"affiliated_business.disclosure.{name}", unknown) is False or failed
    return _disclosure_verdict(c, rid, failed, unknown, message)


def _disclosure_timing(c: _Case) -> dict[str, Any]:
    rid = "RESPA-AFBA-DISCLOSURE-TIMING"
    message = "The disclosure is given no later than the time that the text sets (12 CFR 1024.15(b)(1))."
    gate = _affiliate_gate(c, rid, message)
    if gate:
        return gate
    if c.get("affiliated_business.disclosure.given") is False:
        return _disclosure_verdict(c, rid, True, [], message)
    unknown: list[str] = []
    sent =c.need_date("affiliated_business.disclosure.date", unknown)
    referrer = c.need("affiliated_business.referred_by", unknown)
    if referrer == "attorney_or_law_firm" and c.need("affiliated_business.attorney_requires_title_agent", unknown):
        last = c.need_date("affiliated_business.attorney_engagement_date", unknown)
    else:
        required = c.need("affiliated_business.lender_requires_provider", unknown)
        last = None
        if required is True:
            last = c.need_date("application_date", unknown)
        elif required is False:
            last = c.need_date("affiliated_business.referral_date", unknown)
    late = bool(referrer and sent and last and sent > last)
    if not late:
        return _disclosure_verdict(c, rid, False, unknown, message)
    # The disclosure is after the time of the referral (or of the application or engagement).
    lender = referrer == "lender"
    estimates: date | None = None
    if lender:
        # RESPA-F06: the estimates are the good faith estimate or the Loan Estimate. The earlier date is the more restrictive reading.
        dates = [d for d in (c.date("affiliated_business.good_faith_estimate_or_statement_date"),
                             c.date("affiliated_business.loan_estimate_date")) if d]
        estimates = min(dates) if dates else None
        if estimates and sent <= estimates:
            return c.result(rid, "satisfied", message)
    # RESPA-F24: a referral by telephone with an abbreviated verbal disclosure gives 3 business days.
    by_phone = c.get("affiliated_business.referral_by_telephone") is True
    third: date | None = None
    verbal: Any = None
    if by_phone:
        verbal = c.need("affiliated_business.verbal_disclosure_during_call", unknown)
        if verbal is not False:
            third = c.need_date("affiliated_business.third_business_day_after_referral", unknown)
    if lender and estimates is None:
        unknown.append("affiliated_business.loan_estimate_date")
    if verbal is True and third and sent <= third:
        if lender and estimates and sent > estimates:
            return c.result(rid, "review_required", message)
        if not lender:
            return c.result(rid, "satisfied", message)
    failed = not unknown
    return _disclosure_verdict(c, rid, failed, unknown, message)


def _required_use(c: _Case) -> dict[str, Any]:
    rid = "RESPA-AFBA-REQUIRED-USE"
    message = "The use of the affiliated provider is not required, or an exception applies (12 CFR 1024.15(b)(2))."
    gate = _affiliate_gate(c, rid, message)
    if gate:
        return gate
    unknown: list[str] = []
    required = c.need("affiliated_business.use_required", unknown)
    failed = False
    # RESPA-F25: the two facts record one thing. A file that disagrees with itself does not state whether the use was
    # required. The specification lists no review outcome for this rule, so the outcome is unable_to_determine.
    if required is False and c.get("affiliated_business.lender_requires_provider") is True:
        return c.unable(rid, ["affiliated_business.use_required"], message)
    if required is True:
        kind = c.need("affiliated_business.provider_kind", unknown)
        if kind in _REPRESENTATIVES:
            by = c.need("affiliated_business.required_by", unknown)
            chosen = c.need("affiliated_business.chosen_by_lender_to_represent_lender", unknown)
            failed = by not in (None, "lender") or chosen is False
        elif kind == "title_insurance":
            by = c.need("affiliated_business.required_by", unknown)
            part = c.need("affiliated_business.arranged_as_part_of_representation", unknown)
            failed = by not in (None, "attorney_or_law_firm") or part is False
        else:
            failed = kind is not None
    return c.verdict(rid, failed, unknown, message)


def _return(c: _Case) -> dict[str, Any]:
    rid = "RESPA-AFBA-RETURN"
    message = "The only other thing of value is a return on ownership or franchise (12 CFR 1024.15(b)(3))."
    gate = _affiliate_gate(c, rid, message)
    if gate:
        return gate
    unknown: list[str] = []
    payments = c.need("affiliated_business.payments", unknown)
    failed = False
    for item in payments or []:
        kind, varies = item.get("kind"), item.get("varies_with_referrals")
        if kind is None:
            unknown.append("affiliated_business.payments.kind")
        elif kind == "other":
            failed = True
        elif kind == "return_on_ownership_or_franchise":
            # Variation is tested for a return only: 12 CFR 1024.15(b)(3)(ii) and (iv).
            failed = failed or varies is True or item.get("adjusted_on_previous_referrals") is True
            failed = failed or item.get("no_business_motive_other_than_referral_counts") is True
            if varies is None:
                unknown.append("affiliated_business.payments.varies_with_referrals")
        elif kind == "bona_fide_loan_advance_or_contribution":  # 12 CFR 1024.15(b)(3)(i)(B)
            purpose = item.get("ordinary_business_purpose")
            failed = failed or purpose is False or varies is True
            if purpose is None:
                unknown.append("affiliated_business.payments.ordinary_business_purpose")
    return c.verdict(rid, failed, unknown, message)


def _retention(c: _Case) -> dict[str, Any]:
    rid = "RESPA-RECORD-RETENTION"
    message = "The records of referral fees and of affiliated business arrangements are kept for 5 years (12 CFR 1024.14(h) and 1024.15(d))."
    unknown: list[str] = []
    documents = c.need("section_8_documents", unknown)
    if documents == []:
        # The disclosure of 12 CFR 1024.15(b)(1) is a document provided under 1024.15(d).
        if c.get("affiliated_business.disclosure.given") is True:
            return c.unable(rid, ["section_8_documents"], message)
        return c.result(rid, "does_not_apply", message)
    minimum = c.value("record_retention_years", unknown)
    failed = False
    for item in documents or []:
        kept, years = item.get("kept"), item.get("retention_years")
        failed = failed or kept is False or (years is not None and minimum is not None and years < minimum)
        if kept is None:
            unknown.append("section_8_documents.kept")
        if years is None:
            unknown.append("section_8_documents.retention_years")
    return c.verdict(rid, failed, unknown, message)


# Escrow account

def _escrow_gate(c: _Case, rule_id: str, message: str) -> dict[str, Any] | None:
    established = c.get("escrow.account_established")
    if c.get("escrow.condition_of_loan") is True:
        established = True
    if established is False:
        return c.result(rule_id, "does_not_apply", message)
    if established is None:
        return c.unable(rule_id, ["escrow.account_established"], message)
    return None


def _analysis(c: _Case) -> dict[str, Any]:
    rid = "RESPA-ESCROW-ANALYSIS"
    message = "An aggregate account analysis is made before the account is established (12 CFR 1024.17(c)(2) and (4))."
    gate = _escrow_gate(c, rid, message)
    if gate:
        return gate
    if c.get("escrow.analysis_made") is False:
        return c.verdict(rid, True, [], message)
    unknown: list[str] = []
    analyzed = c.need_date("escrow.analysis_date", unknown)
    method = c.need("escrow.analysis_method", unknown)
    established = c.need_date("escrow.established_date", unknown)
    failed = method not in (None, "aggregate") or bool(analyzed and established and analyzed > established)
    return c.verdict(rid, failed, unknown, message)


def _cushion_limit(c: _Case, unknown: list[str]) -> tuple[Fraction | None, Fraction | None]:
    """(the lower of one-sixth of the annual disbursements and a recorded lower limit, the recorded lower limit)."""
    annual = _amount(c.need("escrow.annual_disbursements", unknown))
    lower = _amount(c.get("escrow.lower_cushion_limit"))
    divisor = c.value("cushion_divisor", unknown)
    if annual is None or divisor is None:
        return None, lower
    limit = annual / divisor
    return (limit if lower is None else min(limit, lower)), lower


def _with_agreement(c: _Case, rule_id: str, failed: bool, unknown: list[str], message: str) -> dict[str, Any]:
    """An amount above a limit is `review_required` when the file records a voluntary agreement of 12 CFR
    1024.17(f)(2)(iii) for one escrow accounting year. An agreement for more years is not such an agreement."""
    if failed and c.get("escrow.voluntary_agreement_years") == 1:
        return c.result(rule_id, "review_required", message)
    return c.verdict(rule_id, failed, unknown, message)


def _cushion(c: _Case) -> dict[str, Any]:
    rid = "RESPA-ESCROW-CUSHION"
    message = "The cushion is not more than one-sixth of the annual disbursements, or a lower limit (1024.17(c))."
    gate = _escrow_gate(c, rid, message)
    if gate:
        return gate
    unknown: list[str] = []
    cushion = _amount(c.need("escrow.cushion", unknown))
    limit, lower = _cushion_limit(c, unknown)
    bound = lower if limit is None else limit
    failed = cushion is not None and bound is not None and cushion > bound
    return _with_agreement(c, rid, failed, unknown, message)


def _settlement_deposit(c: _Case) -> dict[str, Any]:
    rid = "RESPA-ESCROW-SETTLEMENT-DEPOSIT"
    message = "The escrow charge at settlement is not more than the sufficient amount and the cushion (1024.17(c)(1)(i))."
    gate = _escrow_gate(c, rid, message)
    if gate:
        return gate
    unknown: list[str] = []
    charged = _amount(c.need("escrow.charged_at_settlement", unknown))
    sufficient = _amount(c.need("escrow.sufficient_amount_to_initial_payment", unknown))
    limit, _ = _cushion_limit(c, unknown)
    failed = None not in (charged, sufficient, limit) and charged > sufficient + limit
    return _with_agreement(c, rid, failed, unknown, message)


def _monthly_payment(c: _Case) -> dict[str, Any]:
    rid = "RESPA-ESCROW-MONTHLY-PAYMENT"
    message = "The monthly escrow payment is not more than one-twelfth of the annual payments (1024.17(c)(1)(ii))."
    gate = _escrow_gate(c, rid, message)
    if gate:
        return gate
    unknown: list[str] = []
    monthly = _amount(c.need("escrow.monthly_payment", unknown))
    annual = _amount(c.need("escrow.annual_disbursements", unknown))
    divisor = c.value("monthly_payment_divisor", unknown)
    # A payment is in whole cents, so the limit is the share rounded up to the next cent.
    limit = None if None in (annual, divisor) else Fraction(math.ceil(annual / divisor * 100), 100)
    # 1024.17(a): for another payment period the requirements are modified. The text gives no formula.
    periods = c.get("escrow.payments_per_year")
    if periods not in (None, 12):
        return c.verdict(rid, False, unknown, message) if unknown else c.result(rid, "review_required", message)
    if None not in (monthly, limit) and monthly > limit:
        added = _amount(c.get("escrow.cushion_maintenance_amount"))
        if added is not None and added >= monthly - limit:
            return c.result(rid, "review_required", message)
        return _with_agreement(c, rid, True, [], message)
    return c.verdict(rid, False, unknown, message)


def _preaccrual(c: _Case) -> dict[str, Any]:
    rid = "RESPA-ESCROW-PREACCRUAL"
    message = "The account does not use pre-accrual (12 CFR 1024.17(c)(6))."
    gate = _escrow_gate(c, rid, message)
    if gate:
        return gate
    unknown: list[str] = []
    used = c.need("escrow.uses_pre_accrual", unknown)
    return c.verdict(rid, used is True, unknown, message)


def _disbursement_basis(c: _Case) -> dict[str, Any]:
    rid = "RESPA-ESCROW-DISBURSEMENT-BASIS"
    message = "Loan approval and the loan terms do not depend on an agreement about the disbursement basis (12 CFR 1024.17(k)(4))."
    gate = _escrow_gate(c, rid, message)
    if gate:
        return gate
    unknown: list[str] = []
    conditioned = c.need("escrow.disbursement_basis_condition", unknown)
    return c.verdict(rid, conditioned is True, unknown, message)


def _statement_timing(c: _Case) -> dict[str, Any]:
    rid = "RESPA-ESCROW-STATEMENT-TIMING"
    message = "The initial escrow account statement is given at settlement or in 45 days (12 CFR 1024.17(g)(1))."
    gate = _escrow_gate(c, rid, message)
    if gate:
        return gate
    unknown: list[str] = []
    condition = c.need("escrow.condition_of_loan", unknown)
    # The 45 days start at settlement for a loan-condition account, else at the date the account is established.
    if condition is False:
        start = c.need_date("escrow.established_date", unknown)
    else:
        start = c.need_date("settlement_date", unknown)
    delivered = c.get("escrow.initial_statement_delivered")
    sent = None if delivered is False else c.date("escrow.initial_statement_date")
    days = c.value("initial_statement_days", unknown)
    last = None if start is None or days is None else start + timedelta(days=days)
    failed = False
    if delivered is False:
        failed = bool(last and c.review > last)
        if not failed:
            unknown.append("escrow.initial_statement_delivered")
    elif sent is None:
        unknown.append("escrow.initial_statement_date")
    else:
        failed = bool(last and sent > last)
    return c.verdict(rid, failed, unknown, message)


def _statement_content(c: _Case) -> dict[str, Any]:
    rid = "RESPA-ESCROW-STATEMENT-CONTENT"
    message = "The initial escrow account statement has each required item (12 CFR 1024.17(g)(1)(i) and (l))."
    gate = _escrow_gate(c, rid, message)
    if gate:
        return gate
    unknown: list[str] = []
    prepared = c.need("escrow.statement_prepared", unknown)
    if prepared is False:
        return c.verdict(rid, True, [], message)
    names = _STATEMENT_ITEMS
    if c.need("escrow.discretionary_payment_in_monthly_payment", unknown) is True:
        names += ("discretionary_payments_noted",)
    if c.need("escrow.payee_with_several_payments", unknown) is True:
        names += ("shows_each_payment_and_disbursement_date",)
    failed = False
    for name in names:
        failed = c.need(f"escrow.statement_content.{name}", unknown) is False or failed
    # Form (1024.17(g)(1)(ii)): a separate document, or a statement that is part of the HUD-1 or HUD-1A.
    separate = c.get("escrow.statement_content.separate_document")
    if separate is not True and c.get("escrow.statement_content.part_of_hud_1") is not True:
        if separate is False and c.get("escrow.statement_content.part_of_hud_1") is False:
            failed = True
        else:
            unknown.append("escrow.statement_content.separate_document" if separate is None
                           else "escrow.statement_content.part_of_hud_1")
    return c.verdict(rid, failed, unknown, message)


# Homeownership counseling organization list

def _list_timing(c: _Case) -> dict[str, Any]:
    message = "The applicant gets the counseling list not later than the third business day (12 CFR 1024.20(a))."
    reverse, timeshare = c.get("reverse_mortgage_subject_to_1026_33"), c.get("timeshare_loan")
    if True in (reverse, timeshare):
        return c.result(_TIMING, "does_not_apply", message)
    unknown: list[str] = []
    last = c.need_date("counseling_list.third_business_day", unknown)
    ended = c.date("application_denied_or_withdrawn_date")
    if last and ended and ended <= last:
        return c.result(_TIMING, "does_not_apply", message)
    provided = c.get("counseling_list.provided")
    sent = None if provided is False else c.date("counseling_list.provided_date")
    if provided is not False:
        by = c.need("counseling_list.provided_by", unknown)
        if by == "other":  # not the lender, a mortgage broker or a dealer
            provided, sent = False, None
    late = False
    if provided is False:
        late = bool(last and c.review > last)
        if last and not late:
            unknown.append("counseling_list.provided")
    elif sent is None:
        unknown.append("counseling_list.provided_date")
    else:
        late = bool(last and sent > last)
    if late:  # a home equity line has no later day (12 CFR 1026.40(b))
        return c.verdict(_TIMING, True, [], message)
    return c.verdict(_TIMING, False, unknown, message)


def _list_source(c: _Case) -> dict[str, Any]:
    rid = "RESPA-COUNSELING-LIST-SOURCE"
    message = "The list is from a permitted source and was obtained 30 days or less before (12 CFR 1024.20(a)(1))."
    if c.outcomes[_TIMING] == "does_not_apply":
        return c.result(rid, "does_not_apply", message)
    if c.get("counseling_list.provided") is False:  # a list that is not yet due breaks no duty
        return c.verdict(rid, c.outcomes[_TIMING] == "not_satisfied", ["counseling_list.provided"], message)
    unknown: list[str] = []
    source = c.need("counseling_list.source", unknown)
    instructed = c.need("counseling_list.data_used_per_instructions", unknown) if source == "bureau_or_hud_data" else None
    obtained = c.need_date("counseling_list.obtained_date", unknown)
    sent = c.need_date("counseling_list.provided_date", unknown)
    days = c.value("counseling_list_age_days", unknown)
    failed = source == "other" or instructed is False
    if obtained and sent:
        if obtained > sent:
            unknown.append("counseling_list.obtained_date")
        failed = failed or (days is not None and (sent - obtained).days > days)
    return c.verdict(rid, failed, unknown, message)


def _list_form(c: _Case) -> dict[str, Any]:
    rid = "RESPA-COUNSELING-LIST-FORM"
    message = "The list is written, clear, local and delivered in a permitted way (12 CFR 1024.20(a)(1) and (4))."
    if c.outcomes[_TIMING] == "does_not_apply":
        return c.result(rid, "does_not_apply", message)
    if c.get("counseling_list.provided") is False:  # a list that is not yet due breaks no duty
        return c.verdict(rid, c.outcomes[_TIMING] == "not_satisfied", ["counseling_list.provided"], message)
    unknown: list[str] = []
    failed = False
    for name in ("written", "clear_and_conspicuous", "serves_applicant_location"):
        failed = c.need(f"counseling_list.{name}", unknown) is False or failed
    method = c.need("counseling_list.delivery_method", unknown)
    failed = failed or method == "other"
    if method == "electronic":
        failed = c.need("counseling_list.electronic_consent_recorded", unknown) is False or failed
    return c.verdict(rid, failed, unknown, message)


_DUTIES = (
    _referral_fee, _unearned_fee, _disclosure, _disclosure_content, _disclosure_timing, _required_use, _return,
    _retention, _analysis, _cushion, _settlement_deposit, _monthly_payment, _preaccrual, _statement_timing,
    _statement_content, _disbursement_basis, _list_timing, _list_source, _list_form)


def _evaluate_rules(c: _Case, rules: list) -> str:
    """Add the rule results to `rules` and return the classification."""
    rules.extend(step(c) for step in _COVERAGE)
    gates = set(c.outcomes.values())
    if "does_not_apply" in gates:
        return "Not Covered"
    rules.extend(step(c) for step in _DUTIES)
    return "Unable To Determine" if "unable_to_determine" in gates else "Covered"


# The conditions of the affiliated business exemption (12 CFR 1024.15(b)). A failed condition means that the
# arrangement has no exemption. It records a violation only with a thing of value (RESPA-F18).
_EXEMPTION_CONDITIONS = frozenset({
    "RESPA-AFBA-DISCLOSURE", "RESPA-AFBA-DISCLOSURE-CONTENT", "RESPA-AFBA-DISCLOSURE-TIMING",
    "RESPA-AFBA-REQUIRED-USE"})
_THINGS_OF_VALUE = ("return_on_ownership_or_franchise", "other")


def _exemption_failure_only(case: dict[str, Any], rules: list) -> bool:
    """True when a failed exemption condition is the only failure and no recorded thing of value is outside 1024.14(g)."""
    failed = {r["rule_id"] for r in rules if r["outcome"] == "not_satisfied"}
    if not failed or not failed <= _EXEMPTION_CONDITIONS:
        return False
    payments = (case.get("affiliated_business") or {}).get("payments")
    if not isinstance(payments, list):
        return True
    return not any(isinstance(p, dict) and p.get("kind") in _THINGS_OF_VALUE for p in payments)


def _compliance_result(classification: str, rules: list, case: dict[str, Any] | None = None) -> str:
    if classification == "Not Covered":
        return "Not Applicable"
    outcomes = {r["outcome"] for r in rules}
    if classification == "Unable To Determine":
        # A duty of Regulation X exists only for a covered loan (12 CFR 1024.5(a)). With coverage not determined, a
        # recorded failure is a Potential Issue and not a violation (RESPA-F22).
        return "Potential Issue" if "not_satisfied" in outcomes else "Unable To Determine"
    if "not_satisfied" in outcomes:
        if _exemption_failure_only(case or {}, rules):
            return "Potential Issue"
        return "Non-Compliant"
    if outcomes & {"unable_to_determine", "review_required"}:
        return "Potential Issue"
    return "Compliant"


def evaluate_respa(case: dict[str, Any]) -> dict[str, Any]:
    """Evaluate a canonical RESPA case without network or model calls."""
    if not isinstance(case, dict):
        raise EvaluatorValidationError("RESPA input must be an object")
    pack = _pack()
    validate_instance(case, pack.input_schema, "canonical RESPA input")
    review = as_date(case["review_date"], "review_date")
    base = base_record("respa", EVALUATOR_VERSION, pack, case, review)
    values = threshold_record(pack.files["thresholds"], review)
    base["threshold_record"] = values
    rules = base["rule_results"]
    c = _Case(case, base["facts_used"], base["missing_facts"], values, review)
    classification = _evaluate_rules(c, rules)
    result = _compliance_result(classification, rules, case)
    outcomes = {r["outcome"] for r in rules}
    if classification == "Unable To Determine":
        status = "Unable To Determine"
    elif classification == "Covered" and result == "Potential Issue" and "not_satisfied" in outcomes:
        status = "Review Required"  # a failed exemption condition with no recorded thing of value
    elif classification == "Covered" and "review_required" in outcomes and "not_satisfied" not in outcomes:
        status = "Review Required"
    else:
        status = "Determined"
    base["respa_evaluation"] = {"transaction_kind": (case.get("transaction") or {}).get("kind")}
    finalize(base, classification, status, result)
    validate_instance(base, pack.decision_schema, "RESPA decision record")
    return base
