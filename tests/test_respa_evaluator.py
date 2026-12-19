"""Tests of the RESPA evaluator: each requirement of specs/regimes/respa.md, each outcome."""
import copy
import json
import unittest
from pathlib import Path

from compliance_common.templates import examiner
from compliance_common.templates.catalog import resolve_field, resolve_rule
from compliance_mcp.respa import evaluate_respa, validate_respa_decision_record, validate_respa_rule_pack
from compliance_mcp.respa.server import server
from evaluator_contract import contract_tests, outcomes

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "regimes" / "respa.json"
DROP = object()
COVERAGE = {
    "RESPA-COVERAGE-SECURITY", "RESPA-COVERAGE-LENDER", "RESPA-COVERAGE-STATE", "RESPA-EXEMPT-BUSINESS-PURPOSE",
    "RESPA-EXEMPT-TEMPORARY-FINANCING", "RESPA-EXEMPT-VACANT-LAND", "RESPA-EXEMPT-TRANSACTION"}


def good_case():
    """A purchase loan of a regulated lender with an affiliated referral and an escrow account. Each duty is met."""
    return {
        "case_id": "RESPA-TEST-1", "review_date": "2026-11-30", "application_date": "2026-10-01",
        "settlement_date": "2026-11-02", "primary_purpose": "consumer",
        "reverse_mortgage": False, "reverse_mortgage_subject_to_1026_33": False,
        "timeshare_loan": False, "home_equity_line": False,
        "security": {"lien_position": "first", "installment_land_contract": False},
        "property": {"residential": True, "one_to_four_family_structure": True, "manufactured_home": False,
                     "location": "state"},
        "lender": {"federally_regulated_or_insured": True, "federal_agency_or_program_assisted": False,
                   "intends_to_sell_to_named_agency": False, "annual_residential_real_estate_loans": 5000000,
                   "originated_by_dealer_or_mortgage_broker": False},
        "temporary": {"temporary_financing": False, "bridge_or_swing_loan": False},
        "vacant_land": {"property_is_vacant": False},
        "transaction": {"kind": "new_loan"},
        "referral_payments": [],
        "settlement_charges": [{"id": "a", "service": "performed", "duplicate_of_another_charge": False,
                                "added_service_by_referral_source": False}],
        "referral_to_affiliated_provider": True,
        "affiliated_business": {
            "disclosure": {"given": True, "written": True, "appendix_d_format": True, "separate_paper": True,
                           "date": "2026-10-05", "states_relationship_and_interest": True,
                           "states_estimated_charge": True},
            "referred_by": "other", "referral_date": "2026-10-05", "lender_requires_provider": False,
            "use_required": False,
            "payments": [{"kind": "return_on_ownership_or_franchise", "varies_with_referrals": False}]},
        "section_8_documents": [{"id": "d1", "kept": True, "retention_years": 5}],
        "escrow": {
            "account_established": True, "condition_of_loan": True, "established_date": "2026-11-02",
            "analysis_made": True, "analysis_date": "2026-10-30", "analysis_method": "aggregate",
            "cushion": 600, "annual_disbursements": 3600, "charged_at_settlement": 1500,
            "sufficient_amount_to_initial_payment": 900, "monthly_payment": 300, "uses_pre_accrual": False,
            "initial_statement_delivered": True, "initial_statement_date": "2026-11-02", "statement_prepared": True,
            "discretionary_payment_in_monthly_payment": False, "payee_with_several_payments": False,
            "disbursement_basis_condition": False,
            "statement_content": {name: True for name in (
                "monthly_mortgage_payment", "escrow_portion", "itemized_estimated_charges",
                "anticipated_disbursement_dates", "cushion", "trial_running_balance", "identifies_each_payee",
                "separate_document")}},
        "counseling_list": {
            "third_business_day": "2026-10-06", "provided": True, "provided_date": "2026-10-05", "provided_by": "lender",
            "source": "bureau_website", "obtained_date": "2026-09-20", "written": True, "clear_and_conspicuous": True,
            "serves_applicant_location": True, "delivery_method": "mailed"},
    }


def make(base=None, **changes):
    """A copy of the case. A key with `__` names a nested field. DROP removes a field."""
    case = copy.deepcopy(base or good_case())
    for key, value in changes.items():
        *path, last = key.split("__")
        target = case
        for part in path:
            target = target.setdefault(part, {})
        if value is DROP:
            target.pop(last, None)
        else:
            target[last] = value
    return case


class _Base(unittest.TestCase):
    rule_id = ""

    def check(self, expected, case=None, **changes):
        record = evaluate_respa(make(case, **changes))
        validate_respa_decision_record(record)
        self.assertEqual(outcomes(record).get(self.rule_id), expected, changes)
        return record


RESPAContractTests = contract_tests(
    "respa", evaluate_respa, validate_respa_rule_pack, validate_respa_decision_record, server, good_case,
    ["within 45 calendar days of settlement", "no greater than one-sixth", "one-twelfth",
     "no earlier than 30 days prior", "three business days", "retained for 5 years", "$1,000,000",
     "term is for two years or more", "within two years from the date of the settlement"])


class FixtureTests(unittest.TestCase):
    """The sample cases of the agent (tests/fixtures/regimes/respa.json)."""

    def setUp(self):
        self.cases = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_the_failing_case_is_not_compliant_and_each_duty_fails(self):
        record = evaluate_respa(self.cases["fails"])
        validate_respa_decision_record(record)
        self.assertEqual((record["final_classification"], record["compliance_result"]), ("Covered", "Non-Compliant"))
        duties = {rule_id: outcome for rule_id, outcome in outcomes(record).items() if rule_id not in COVERAGE}
        self.assertEqual(len(duties), 19)
        self.assertEqual(set(duties.values()), {"not_satisfied"})

    def test_the_agricultural_loan_is_not_applicable(self):
        record = evaluate_respa(self.cases["not_applicable"])
        validate_respa_decision_record(record)
        self.assertEqual((record["final_classification"], record["compliance_result"]), ("Not Covered", "Not Applicable"))
        self.assertEqual(set(outcomes(record)), COVERAGE)


class CatalogTests(unittest.TestCase):
    def test_each_rule_and_each_missing_fact_has_its_words(self):
        content = {"account_established": True, "condition_of_loan": True, "statement_prepared": True,
                   "discretionary_payment_in_monthly_payment": True, "payee_with_several_payments": True}
        cases = [
            {}, {"escrow": content}, {"escrow": {**content, "initial_statement_delivered": True}},
            {"temporary": {"temporary_financing": True}, "vacant_land": {"property_is_vacant": True}},
            {"vacant_land": {"proceeds_will_construct_or_place_home": True}},
            {"transaction": {"kind": "assumption"}}, {"transaction": {"kind": "conversion"}},
            {"transaction": {"kind": "secondary_market_transfer"}},
            {"transaction": {"kind": "change_not_a_refinancing", "same_lender": True}},
            {"lender": {"annual_residential_real_estate_loans": 5000000}},
            {"referral_payments": [{}], "settlement_charges": [{"id": "a", "added_service_by_referral_source": True}],
             "section_8_documents": [{"id": "d"}], "counseling_list": {"source": "bureau_or_hud_data",
                                                                       "delivery_method": "electronic"}},
            {"referral_to_affiliated_provider": True, "affiliated_business": {
                "referred_by": "attorney_or_law_firm", "use_required": True, "provider_kind": "attorney",
                "payments": [{}, {"kind": "return_on_ownership_or_franchise"}]}},
            {"referral_to_affiliated_provider": True, "affiliated_business": {
                "referred_by": "attorney_or_law_firm", "attorney_requires_title_agent": True, "use_required": True,
                "provider_kind": "title_insurance"}},
            {"referral_to_affiliated_provider": True, "affiliated_business": {
                "disclosure": {"given": True, "electronic": True}}},
            {"affiliated_business": {"disclosure": {"given": True}}, "section_8_documents": []},
            {"referral_to_affiliated_provider": True, "affiliated_business": {"lender_requires_provider": True}},
            {"referral_to_affiliated_provider": True, "affiliated_business": {"lender_requires_provider": False}},
        ]
        fields, rules = set(), set()
        for facts in cases:
            record = evaluate_respa({"case_id": "C", "review_date": "2026-11-30", **facts})
            fields.update(m["field"] for m in record["missing_facts"])
            rules.update(outcomes(record))
        self.assertEqual(sorted(name for name in fields if resolve_field("respa", name).generic), [])
        self.assertEqual(sorted(rule_id for rule_id in rules if resolve_rule(rule_id).generic), [])


class ExaminerRenderTests(unittest.TestCase):
    def test_the_empty_case_renders_in_strict_mode_within_the_line_limit(self):
        examiner.render(evaluate_respa({"case_id": "C", "review_date": "2026-11-30"}), "respa", strict=True)
        lines = examiner.render(evaluate_respa(make(lender=DROP)), "respa", strict=True)
        by_rule = {line["rule_id"]: line for line in lines}
        lender = by_rule["RESPA-COVERAGE-LENDER"]            # its six cites made the longest line before RESPA-F21
        self.assertFalse(lender["over_limit"], lender["text"])
        self.assertLessEqual(len(lender["text"].split()), examiner.LIMITS["respa"], lender["text"])


class ClassificationTests(unittest.TestCase):
    def test_good_case_is_compliant(self):
        record = evaluate_respa(good_case())
        self.assertEqual((record["final_classification"], record["compliance_result"]), ("Covered", "Compliant"))
        self.assertEqual(record["missing_facts"], [])
        self.assertEqual(len(record["rule_results"]), 26)
        self.assertTrue(record["authorities"])
        self.assertTrue(all(r["authority"] for r in record["rule_results"]))

    def test_a_loan_that_is_not_covered_gives_the_coverage_rules_only(self):
        record = evaluate_respa(make(primary_purpose="agricultural"))
        self.assertEqual((record["final_classification"], record["compliance_result"], record["determination_status"]),
                         ("Not Covered", "Not Applicable", "Determined"))
        self.assertEqual(set(outcomes(record)), COVERAGE)

    def test_an_unknown_coverage_runs_all_rules(self):
        record = evaluate_respa(make(property__location=DROP))
        self.assertEqual(record["final_classification"], "Unable To Determine")
        self.assertEqual(len(record["rule_results"]), 26)

    def test_empty_case_is_never_compliance(self):
        record = evaluate_respa({"case_id": "E", "review_date": "2026-11-30"})
        self.assertEqual(record["compliance_result"], "Unable To Determine")
        self.assertEqual(set(outcomes(record).values()), {"unable_to_determine"})
        self.assertTrue(record["missing_facts"])

    def test_a_review_date_outside_the_pack_values_is_not_a_pass(self):
        record = evaluate_respa(make(review_date="2025-12-31"))
        self.assertEqual(outcomes(record)["RESPA-ESCROW-CUSHION"], "unable_to_determine")
        self.assertNotEqual(record["compliance_result"], "Compliant")

    def test_a_failure_with_coverage_not_determined_is_a_potential_issue(self):
        """Probe P1: a duty of Regulation X exists only for a covered loan (RESPA-F22)."""
        record = evaluate_respa(make(primary_purpose=DROP, escrow__uses_pre_accrual=True))
        self.assertEqual(outcomes(record)["RESPA-ESCROW-PREACCRUAL"], "not_satisfied")
        self.assertEqual((record["final_classification"], record["determination_status"], record["compliance_result"]),
                         ("Unable To Determine", "Unable To Determine", "Potential Issue"))

    def _exemption(self, **changes):
        record = evaluate_respa(make(affiliated_business__disclosure__given=False, **changes))
        validate_respa_decision_record(record)
        self.assertEqual(outcomes(record)["RESPA-AFBA-DISCLOSURE"], "not_satisfied")
        return record

    def test_a_failed_exemption_with_a_thing_of_value_is_non_compliant(self):
        record = self._exemption()
        self.assertEqual((record["determination_status"], record["compliance_result"]), ("Determined", "Non-Compliant"))
        record = self._exemption(affiliated_business__payments=[{"kind": "other"}])
        self.assertEqual(record["compliance_result"], "Non-Compliant")

    def test_a_failed_exemption_with_no_thing_of_value_is_a_potential_issue(self):
        for payments in ([], [{"kind": "listed_in_1024_14_g"}]):
            record = self._exemption(affiliated_business__payments=payments)
            self.assertEqual(outcomes(record)["RESPA-AFBA-RETURN"], "satisfied")
            self.assertEqual((record["final_classification"], record["determination_status"],
                              record["compliance_result"]), ("Covered", "Review Required", "Potential Issue"))

    def test_a_failed_exemption_with_no_recorded_payment_list_is_a_potential_issue(self):
        record = self._exemption(affiliated_business__payments=DROP)
        self.assertEqual((record["determination_status"], record["compliance_result"]),
                         ("Review Required", "Potential Issue"))

    def test_a_failed_return_rule_is_non_compliant(self):
        record = evaluate_respa(make(affiliated_business__payments=[{"kind": "other"}]))
        self.assertEqual(outcomes(record)["RESPA-AFBA-RETURN"], "not_satisfied")
        self.assertEqual((record["determination_status"], record["compliance_result"]), ("Determined", "Non-Compliant"))

    def test_a_failed_exemption_and_another_failed_duty_is_non_compliant(self):
        record = self._exemption(affiliated_business__payments=[], escrow__uses_pre_accrual=True)
        self.assertEqual(outcomes(record)["RESPA-ESCROW-PREACCRUAL"], "not_satisfied")
        self.assertEqual((record["determination_status"], record["compliance_result"]), ("Determined", "Non-Compliant"))

    def test_a_failure_and_a_review(self):
        failed = evaluate_respa(make(escrow__uses_pre_accrual=True))
        self.assertEqual(failed["compliance_result"], "Non-Compliant")
        review = evaluate_respa(make(referral_payments=[
            {"permitted_kind": "attorney_services", "price_reasonably_related_to_market_value": False}]))
        self.assertEqual((review["compliance_result"], review["determination_status"]),
                         ("Potential Issue", "Review Required"))


class SecurityTests(_Base):
    rule_id = "RESPA-COVERAGE-SECURITY"

    def test_outcomes(self):
        self.check("applies")
        self.check("applies", security__lien_position="none", security__installment_land_contract=True,
                   security__contract_funded_by_maker_of_mortgage_loans=True)
        self.check("does_not_apply", security__lien_position="none")
        self.check("does_not_apply", security__lien_position="none", security__installment_land_contract=True,
                   security__contract_funded_by_maker_of_mortgage_loans=False)
        self.check("does_not_apply", property__one_to_four_family_structure=False)
        self.check("does_not_apply", property__residential=False)
        self.check("unable_to_determine", security__lien_position=DROP)
        self.check("unable_to_determine", property__residential=DROP)
        self.check("unable_to_determine", property__one_to_four_family_structure=False,
                   property__manufactured_home=DROP)


class LenderTests(_Base):
    rule_id = "RESPA-COVERAGE-LENDER"
    NONE = {"lender__federally_regulated_or_insured": False, "lender__annual_residential_real_estate_loans": 1000000}

    def test_outcomes(self):
        self.check("applies")
        self.check("applies", **{**self.NONE, "lender__annual_residential_real_estate_loans": 1000001,
                                 "lender__creditor_under_15_usc_1602g": True,
                                 "lender__state_agency_or_instrumentality": False})
        self.check("applies", **{**self.NONE, "reverse_mortgage": True})
        self.check("does_not_apply", **self.NONE)
        self.check("unable_to_determine", **self.NONE, lender__intends_to_sell_to_named_agency=DROP)

    def test_the_creditor_path_needs_a_creditor_that_is_not_a_state_agency(self):
        """Probe P10: a lender over the limit with each other fact false is not covered by the volume alone."""
        over = {**self.NONE, "lender__annual_residential_real_estate_loans": 1000001}
        self.check("unable_to_determine", **over)
        self.check("unable_to_determine", **over, lender__creditor_under_15_usc_1602g=True)
        self.check("unable_to_determine", **over, lender__state_agency_or_instrumentality=False)
        self.check("does_not_apply", **over, lender__creditor_under_15_usc_1602g=False)
        self.check("does_not_apply", **over, lender__creditor_under_15_usc_1602g=True,
                   lender__state_agency_or_instrumentality=True)
        record = self.check("unable_to_determine", **over)
        self.assertEqual({m["field"] for m in record["missing_facts"]},
                         {"lender.creditor_under_15_usc_1602g", "lender.state_agency_or_instrumentality"})


class StateTests(_Base):
    rule_id = "RESPA-COVERAGE-STATE"

    def test_outcomes(self):
        self.check("applies", property__location="territory_or_possession")
        self.check("does_not_apply", property__location="outside_the_united_states")
        self.check("unable_to_determine", property__location=DROP)


class BusinessPurposeTests(_Base):
    rule_id = "RESPA-EXEMPT-BUSINESS-PURPOSE"

    def test_outcomes(self):
        self.check("applies")
        self.check("does_not_apply", primary_purpose="business")
        self.check("unable_to_determine", primary_purpose=DROP)


class TemporaryFinancingTests(_Base):
    rule_id = "RESPA-EXEMPT-TEMPORARY-FINANCING"
    TEMPORARY = {
        "temporary_financing": True, "bridge_or_swing_loan": False, "convertible_to_permanent_by_same_lender": False,
        "finances_transfer_to_first_user": False, "permanent_financing_commitment": False, "term_months": 12,
        "borrower_is_bona_fide_builder": False}

    def test_outcomes(self):
        case = make(temporary=self.TEMPORARY)
        self.check("applies")
        self.check("does_not_apply", case)
        self.check("does_not_apply", case, temporary__term_months=36, temporary__borrower_is_bona_fide_builder=True)
        self.check("does_not_apply", temporary__bridge_or_swing_loan=True)
        self.check("applies", case, temporary__term_months=24)
        self.check("does_not_apply", case, temporary__term_months=23)  # a construction loan under two years
        self.check("applies", case, temporary__permanent_financing_commitment=True)
        self.check("unable_to_determine", case, temporary__finances_transfer_to_first_user=DROP)
        self.check("unable_to_determine", case, temporary__term_months=DROP)
        self.check("unable_to_determine", temporary__temporary_financing=DROP)

    def test_a_temporary_loan_that_is_not_a_construction_loan(self):
        other = make(temporary={**self.TEMPORARY, "construction_of_1_to_4_family_residential": False})
        self.check("does_not_apply", other, temporary__term_months=24)
        self.check("applies", other, temporary__permanent_financing_commitment=True)
        self.check("unable_to_determine", other, temporary__permanent_financing_commitment=DROP)


class VacantLandTests(_Base):
    rule_id = "RESPA-EXEMPT-VACANT-LAND"

    def test_outcomes(self):
        case = make(vacant_land={"property_is_vacant": True, "proceeds_will_construct_or_place_home": True,
                                 "months_from_settlement_to_home": 36, "lien_on_that_property": False})
        self.check("applies")
        self.check("applies", case, vacant_land__months_from_settlement_to_home=24)
        self.check("applies", case, vacant_land__lien_on_that_property=True)
        self.check("does_not_apply", case)
        self.check("applies", case, vacant_land__months_from_settlement_to_home=24)
        self.check("does_not_apply", case, vacant_land__months_from_settlement_to_home=25)  # a home after two years
        self.check("does_not_apply", case, vacant_land__proceeds_will_construct_or_place_home=False)
        self.check("unable_to_determine", case, vacant_land__lien_on_that_property=DROP)
        self.check("unable_to_determine", case, vacant_land__proceeds_will_construct_or_place_home=DROP)
        self.check("unable_to_determine", vacant_land=DROP)


class TransactionTests(_Base):
    rule_id = "RESPA-EXEMPT-TRANSACTION"

    def test_outcomes(self):
        self.check("applies", transaction__kind="table_funded_broker")
        self.check("applies", transaction={"kind": "assumption", "lender_has_right_to_approve_assumption": True})
        self.check("does_not_apply",
                   transaction={"kind": "assumption", "lender_has_right_to_approve_assumption": False})
        self.check("does_not_apply", transaction={
            "kind": "conversion", "consistent_with_original_instrument": True, "new_note_required": False})
        self.check("applies", transaction={"kind": "conversion", "new_note_required": True})
        self.check("does_not_apply", transaction={"kind": "secondary_market_transfer", "bona_fide_transfer": True})
        self.check("unable_to_determine", transaction={"kind": "secondary_market_transfer"})
        self.check("unable_to_determine", transaction=DROP)

    CHANGE = {"kind": "change_not_a_refinancing", "same_lender": True, "refinancing_exclusion": "renewal_single_payment",
              "exclusion_conditions_met": True}

    def test_a_change_that_is_not_a_refinancing(self):
        record = self.check("does_not_apply", transaction=self.CHANGE)
        self.assertEqual((record["final_classification"], record["compliance_result"]), ("Not Covered", "Not Applicable"))
        self.check("applies", transaction={**self.CHANGE, "same_lender": False})
        self.check("applies", transaction={**self.CHANGE, "exclusion_conditions_met": False})
        for name in ("refinancing_exclusion", "same_lender", "exclusion_conditions_met"):
            self.check("unable_to_determine", transaction={k: v for k, v in self.CHANGE.items() if k != name})
        for paragraph in ("apr_reduction", "court_proceeding", "workout", "optional_insurance_renewal"):
            self.check("does_not_apply", transaction={**self.CHANGE, "refinancing_exclusion": paragraph})


class ReferralFeeTests(_Base):
    rule_id = "RESPA-REFERRAL-FEE"

    def test_outcomes(self):
        self.check("satisfied")
        self.check("satisfied", referral_payments=[
            {"permitted_kind": "employer_to_own_employee", "repeated_and_connected_to_volume": False}])
        self.check("satisfied", referral_payments=[
            {"permitted_kind": "bona_fide_compensation", "repeated_and_connected_to_volume": False,
             "price_reasonably_related_to_market_value": True}])
        self.check("not_satisfied", referral_payments=[{"permitted_kind": "not_permitted"}])
        self.check("review_required", referral_payments=[
            {"permitted_kind": "bona_fide_compensation", "repeated_and_connected_to_volume": True}])
        self.check("unable_to_determine", referral_payments=DROP)
        self.check("unable_to_determine", referral_payments=[{}])
        # P8: a payment with only a recorded kind is not a pass
        self.check("unable_to_determine", referral_payments=[{"permitted_kind": "bona_fide_compensation"}])
        self.check("unable_to_determine", referral_payments=[{"permitted_kind": "employer_to_own_employee"}])
        self.check("unable_to_determine", referral_payments=[
            {"permitted_kind": "attorney_services", "repeated_and_connected_to_volume": False}])
        self.check("review_required", referral_payments=[
            {"permitted_kind": "attorney_services", "repeated_and_connected_to_volume": False,
             "price_reasonably_related_to_market_value": False}])


class UnearnedFeeTests(_Base):
    rule_id = "RESPA-UNEARNED-FEE"

    def test_outcomes(self):
        charge = {"id": "a", "service": "performed", "duplicate_of_another_charge": False}
        self.check("satisfied")
        self.check("not_satisfied", settlement_charges=[{**charge, "service": "nominal"}])
        self.check("not_satisfied", settlement_charges=[{**charge, "duplicate_of_another_charge": True}])
        self.check("not_satisfied", settlement_charges=[
            {**charge, "added_service_by_referral_source": True, "actual_necessary_and_distinct": False}])
        self.check("unable_to_determine", settlement_charges=[{"id": "a", "duplicate_of_another_charge": False}])
        self.check("unable_to_determine", settlement_charges=DROP)
        # F19: the added-service facts are needed
        self.check("unable_to_determine", settlement_charges=[
            {"id": "a", "service": "performed", "duplicate_of_another_charge": False}])
        self.check("unable_to_determine", settlement_charges=[
            {**charge, "added_service_by_referral_source": True}])
        self.check("satisfied", settlement_charges=[
            {**charge, "added_service_by_referral_source": True, "actual_necessary_and_distinct": True}])


class DisclosureTests(_Base):
    rule_id = "RESPA-AFBA-DISCLOSURE"

    def test_outcomes(self):
        self.check("satisfied")
        self.check("not_satisfied", affiliated_business__disclosure__separate_paper=False)
        self.check("not_satisfied", affiliated_business__disclosure__given=False)
        self.check("review_required", affiliated_business__disclosure__given=False,
                   affiliated_business__bona_fide_error_claimed=True)
        self.check("unable_to_determine", affiliated_business__disclosure__written=DROP)
        self.check("unable_to_determine", referral_to_affiliated_provider=DROP)
        self.check("does_not_apply", referral_to_affiliated_provider=False)

    def test_electronic_disclosure(self):
        """RESPA-F12: a separate electronic document needs the recorded consent (12 CFR 1024.3)."""
        electronic = {"affiliated_business__disclosure__electronic": True}
        self.check("satisfied", affiliated_business__disclosure__electronic_consent_recorded=True, **electronic)
        self.check("not_satisfied", affiliated_business__disclosure__electronic_consent_recorded=False, **electronic)
        self.check("unable_to_determine", **electronic)
        self.check("satisfied", affiliated_business__disclosure__electronic=False)
        self.check("review_required", affiliated_business__disclosure__electronic_consent_recorded=False,
                   affiliated_business__bona_fide_error_claimed=True, **electronic)


class DisclosureContentTests(_Base):
    rule_id = "RESPA-AFBA-DISCLOSURE-CONTENT"

    def test_outcomes(self):
        self.check("satisfied")
        self.check("not_satisfied", affiliated_business__disclosure__states_estimated_charge=False)
        self.check("not_satisfied", affiliated_business__disclosure__given=False)
        self.check("unable_to_determine", affiliated_business__disclosure__states_estimated_charge=DROP)
        self.check("does_not_apply", referral_to_affiliated_provider=False)

    def test_claimed_bona_fide_error_gives_review(self):
        """RESPA-F04, probes P2a and P2c: a failure with a claimed bona fide error is `review_required`."""
        claim = {"affiliated_business__bona_fide_error_claimed": True}
        self.check("review_required", affiliated_business__disclosure__states_estimated_charge=False, **claim)
        self.check("review_required", affiliated_business__disclosure__given=False, **claim)
        self.check("not_satisfied", affiliated_business__disclosure__states_estimated_charge=False,
                   affiliated_business__bona_fide_error_claimed=False)
        self.check("satisfied", **claim)


class DisclosureTimingTests(_Base):
    rule_id = "RESPA-AFBA-DISCLOSURE-TIMING"

    def test_outcomes(self):
        late = make(affiliated_business__disclosure__date="2026-10-20")
        self.check("satisfied")
        self.check("not_satisfied", late)
        self.check("not_satisfied", affiliated_business__lender_requires_provider=True)
        self.check("unable_to_determine", late, affiliated_business__referred_by="lender")
        self.check("satisfied", late, affiliated_business__referred_by="lender",
                   affiliated_business__good_faith_estimate_or_statement_date="2026-10-20")
        self.check("not_satisfied", affiliated_business__referred_by="attorney_or_law_firm",
                   affiliated_business__attorney_requires_title_agent=True,
                   affiliated_business__attorney_engagement_date="2026-10-01")
        self.check("not_satisfied", affiliated_business__disclosure__given=False)
        self.check("unable_to_determine", affiliated_business__disclosure__date=DROP)
        self.check("unable_to_determine", affiliated_business__referral_date=DROP)
        self.check("does_not_apply", referral_to_affiliated_provider=False)

    def test_loan_estimate_date_gives_the_time(self):
        """RESPA-F06, probe P24: a lender disclosure on or before the Loan Estimate is in time."""
        lender = make(affiliated_business__disclosure__date="2026-10-20", affiliated_business__referred_by="lender")
        self.check("satisfied", lender, affiliated_business__loan_estimate_date="2026-10-20")
        self.check("not_satisfied", lender, affiliated_business__loan_estimate_date="2026-10-10")
        self.check("unable_to_determine", lender)

    def test_telephone_referral(self):
        """RESPA-F24: a referral by telephone with a verbal disclosure gives 3 business days."""
        phone = make(affiliated_business__disclosure__date="2026-10-20", affiliated_business__referral_by_telephone=True,
                     affiliated_business__verbal_disclosure_during_call=True,
                     affiliated_business__third_business_day_after_referral="2026-10-25")
        self.check("satisfied", phone)
        self.check("not_satisfied", phone, affiliated_business__third_business_day_after_referral="2026-10-15")
        self.check("not_satisfied", phone, affiliated_business__verbal_disclosure_during_call=False)
        self.check("unable_to_determine", phone, affiliated_business__verbal_disclosure_during_call=DROP)
        self.check("unable_to_determine", phone, affiliated_business__third_business_day_after_referral=DROP)
        lender = make(phone, affiliated_business__referred_by="lender")
        self.check("review_required", lender, affiliated_business__loan_estimate_date="2026-10-10")
        self.check("unable_to_determine", lender)
        self.check("not_satisfied", lender, affiliated_business__loan_estimate_date="2026-10-10",
                   affiliated_business__verbal_disclosure_during_call=False)

    def test_claimed_bona_fide_error_gives_review(self):
        """RESPA-F04, probes P2a and P2b: a failure with a claimed bona fide error is `review_required`."""
        claim = {"affiliated_business__bona_fide_error_claimed": True}
        late = make(affiliated_business__disclosure__date="2026-10-20")
        self.check("review_required", late, **claim)
        self.check("review_required", affiliated_business__disclosure__given=False, **claim)
        self.check("not_satisfied", late, affiliated_business__bona_fide_error_claimed=False)
        self.check("satisfied", **claim)


class RequiredUseTests(_Base):
    rule_id = "RESPA-AFBA-REQUIRED-USE"

    def test_outcomes(self):
        required = make(affiliated_business__use_required=True)
        self.check("satisfied")
        self.check("satisfied", required, affiliated_business__provider_kind="real_estate_appraiser",
                   affiliated_business__required_by="lender",
                   affiliated_business__chosen_by_lender_to_represent_lender=True)
        self.check("satisfied", required, affiliated_business__provider_kind="title_insurance",
                   affiliated_business__required_by="attorney_or_law_firm",
                   affiliated_business__arranged_as_part_of_representation=True)
        self.check("not_satisfied", required, affiliated_business__provider_kind="other")
        self.check("not_satisfied", required, affiliated_business__provider_kind="attorney",
                   affiliated_business__required_by="other")
        self.check("unable_to_determine", required)
        self.check("unable_to_determine", affiliated_business__use_required=DROP)
        self.check("does_not_apply", referral_to_affiliated_provider=False)

    def test_conflicting_facts_need_review(self):
        """RESPA-F25, probe P11: the lender requires the provider and the file says that use is not required."""
        self.check("unable_to_determine",affiliated_business__lender_requires_provider=True,
                   affiliated_business__use_required=False)
        self.check("satisfied", affiliated_business__lender_requires_provider=False,
                   affiliated_business__use_required=False)


class BonaFideErrorResultTests(unittest.TestCase):
    """RESPA-F24, probes P2a, P2b and P2c: the result is Potential Issue and the status is Review Required."""

    def test_the_result_of_each_claimed_error(self):
        claim = {"affiliated_business__bona_fide_error_claimed": True}
        for changes in (
            {"affiliated_business__disclosure__given": False},
            {"affiliated_business__disclosure__date": "2026-10-20"},
            {"affiliated_business__disclosure__states_estimated_charge": False},
        ):
            record = evaluate_respa(make(**changes, **claim))
            validate_respa_decision_record(record)
            self.assertEqual(record["compliance_result"], "Potential Issue", changes)
            self.assertEqual(record["determination_status"], "Review Required", changes)
            self.assertNotIn("not_satisfied", outcomes(record).values(), changes)


class ReturnTests(_Base):
    rule_id = "RESPA-AFBA-RETURN"

    def test_outcomes(self):
        self.check("satisfied")
        self.check("satisfied", affiliated_business__payments=[{"kind": "listed_in_1024_14_g"}])
        self.check("not_satisfied", affiliated_business__payments=[{"kind": "other"}])
        self.check("not_satisfied", affiliated_business__payments=[
            {"kind": "return_on_ownership_or_franchise", "varies_with_referrals": True}])
        self.check("unable_to_determine", affiliated_business__payments=[{"kind": "return_on_ownership_or_franchise"}])
        self.check("unable_to_determine", affiliated_business__payments=DROP)
        # P3: a payment that 1024.14(g) lists is not tested for variation with referrals
        self.check("satisfied", affiliated_business__payments=[
            {"kind": "listed_in_1024_14_g", "varies_with_referrals": True}])
        # P26: a bona fide loan, advance or contribution is permitted with an ordinary business purpose
        loan = {"kind": "bona_fide_loan_advance_or_contribution"}
        self.check("satisfied", affiliated_business__payments=[{**loan, "ordinary_business_purpose": True}])
        self.check("unable_to_determine", affiliated_business__payments=[loan])
        self.check("not_satisfied", affiliated_business__payments=[{**loan, "ordinary_business_purpose": False}])
        self.check("not_satisfied", affiliated_business__payments=[
            {**loan, "ordinary_business_purpose": True, "varies_with_referrals": True}])
        self.check("not_satisfied", affiliated_business__payments=[{"kind": "other", "varies_with_referrals": False}])
        self.check("not_satisfied", affiliated_business__payments=[
            {"kind": "return_on_ownership_or_franchise", "varies_with_referrals": False,
             "adjusted_on_previous_referrals": True}])
        self.check("not_satisfied", affiliated_business__payments=[
            {"kind": "return_on_ownership_or_franchise", "varies_with_referrals": False,
             "no_business_motive_other_than_referral_counts": True}])
        self.check("does_not_apply", referral_to_affiliated_provider=False)


class RetentionTests(_Base):
    rule_id = "RESPA-RECORD-RETENTION"

    def test_outcomes(self):
        self.check("satisfied")
        self.check("not_satisfied", section_8_documents=[{"id": "d", "kept": True, "retention_years": 4}])
        self.check("not_satisfied", section_8_documents=[{"id": "d", "kept": False}])
        self.check("unable_to_determine", section_8_documents=[{"id": "d", "kept": True}])
        self.check("unable_to_determine", section_8_documents=DROP)
        self.check("does_not_apply", section_8_documents=[], affiliated_business__disclosure__given=False)

    def test_given_disclosure_needs_a_retained_document(self):
        """RESPA-F05, probe P4: a given disclosure is a document of 12 CFR 1024.15(d)."""
        self.check("unable_to_determine", section_8_documents=[])
        self.check("does_not_apply", section_8_documents=[], referral_to_affiliated_provider=False,
                   affiliated_business__disclosure__given=False)
        record = self.check("unable_to_determine", section_8_documents=[])
        self.assertIn("section_8_documents", [item["field"] for item in record["missing_facts"]])


class _EscrowBase(_Base):
    def check_gate(self):
        self.check("does_not_apply", escrow={"account_established": False, "condition_of_loan": False})
        self.check("unable_to_determine", escrow=DROP)


class AnalysisTests(_EscrowBase):
    rule_id = "RESPA-ESCROW-ANALYSIS"

    def test_outcomes(self):
        self.check("satisfied")
        self.check("not_satisfied", escrow__analysis_made=False)
        self.check("not_satisfied", escrow__analysis_date="2026-11-03")
        self.check("satisfied", escrow__analysis_date="2026-11-02")  # RESPA-F24, probe P21: on the date of the account
        self.check("not_satisfied", escrow__analysis_method="single_item")
        self.check("unable_to_determine", escrow__analysis_method=DROP)
        self.check_gate()


class CushionTests(_EscrowBase):
    rule_id = "RESPA-ESCROW-CUSHION"

    def test_outcomes(self):
        self.check("satisfied")
        self.check("satisfied", escrow__cushion=0)
        self.check("not_satisfied", escrow__cushion=600.01)
        self.check("not_satisfied", escrow__lower_cushion_limit=500)
        # RESPA-F07, probe P23: a cushion of 700 with a limit of 600.
        self.check("not_satisfied", escrow__cushion=700)
        self.check("review_required", escrow__cushion=700, escrow__voluntary_agreement_years=1)
        self.check("not_satisfied", escrow__cushion=700, escrow__voluntary_agreement_years=2)
        self.check("satisfied", escrow__cushion=600, escrow__voluntary_agreement_years=1)
        self.check("unable_to_determine", escrow__annual_disbursements=DROP)
        self.check_gate()


class SettlementDepositTests(_EscrowBase):
    rule_id = "RESPA-ESCROW-SETTLEMENT-DEPOSIT"

    def test_outcomes(self):
        self.check("satisfied")
        self.check("not_satisfied", escrow__charged_at_settlement=1500.01)
        self.check("review_required", escrow__charged_at_settlement=1500.01, escrow__voluntary_agreement_years=1)
        self.check("not_satisfied", escrow__charged_at_settlement=1500.01, escrow__voluntary_agreement_years=2)
        self.check("unable_to_determine", escrow__sufficient_amount_to_initial_payment=DROP)
        self.check_gate()


class MonthlyPaymentTests(_EscrowBase):
    rule_id = "RESPA-ESCROW-MONTHLY-PAYMENT"

    def test_outcomes(self):
        self.check("satisfied")
        self.check("review_required", escrow__monthly_payment=325, escrow__cushion_maintenance_amount=25)
        self.check("not_satisfied", escrow__monthly_payment=325, escrow__cushion_maintenance_amount=20)
        self.check("not_satisfied", escrow__monthly_payment=300.01)
        # One-twelfth of 3601 is not a whole number of cents. The limit is the next cent.
        self.check("satisfied", escrow__monthly_payment=300.09, escrow__annual_disbursements=3601)
        self.check("not_satisfied", escrow__monthly_payment=300.10, escrow__annual_disbursements=3601)
        self.check("unable_to_determine", escrow__monthly_payment=DROP)
        # RESPA-F07: a voluntary agreement for one escrow accounting year.
        self.check("review_required", escrow__monthly_payment=300.01, escrow__voluntary_agreement_years=1)
        self.check("not_satisfied", escrow__monthly_payment=300.01, escrow__voluntary_agreement_years=2)
        # RESPA-F08, probe P22: a quarterly payment of 900 with annual disbursements of 3600.
        self.check("not_satisfied", escrow__monthly_payment=900, escrow__payments_per_year=12)
        self.check("not_satisfied", escrow__monthly_payment=900)
        self.check("review_required", escrow__monthly_payment=900, escrow__payments_per_year=4)
        self.check("unable_to_determine", escrow__monthly_payment=DROP, escrow__payments_per_year=4)
        self.check("satisfied", escrow__payments_per_year=12)
        self.check_gate()


class DisbursementBasisTests(_EscrowBase):
    rule_id = "RESPA-ESCROW-DISBURSEMENT-BASIS"

    def test_outcomes(self):
        self.check("satisfied")
        self.check("not_satisfied", escrow__disbursement_basis_condition=True)
        self.check("unable_to_determine", escrow__disbursement_basis_condition=DROP)
        self.check_gate()


class PreaccrualTests(_EscrowBase):
    rule_id = "RESPA-ESCROW-PREACCRUAL"

    def test_outcomes(self):
        self.check("satisfied")
        self.check("not_satisfied", escrow__uses_pre_accrual=True)
        self.check("unable_to_determine", escrow__uses_pre_accrual=DROP)
        self.check_gate()


class StatementTimingTests(_EscrowBase):
    rule_id = "RESPA-ESCROW-STATEMENT-TIMING"

    def test_outcomes(self):
        self.check("satisfied")
        self.check("satisfied", escrow__initial_statement_date="2026-12-17", review_date="2026-12-30")
        self.check("not_satisfied", escrow__initial_statement_date="2026-12-18", review_date="2026-12-30")
        self.check("not_satisfied", escrow__initial_statement_delivered=False, review_date="2026-12-18")
        self.check("unable_to_determine", escrow__initial_statement_delivered=False, review_date="2026-12-17")
        self.check("unable_to_determine", settlement_date=DROP)
        self.check("unable_to_determine", escrow__condition_of_loan=DROP)
        self.check_gate()

    def test_account_that_is_not_a_loan_condition_has_a_statement_test(self):
        """RESPA-F01, probe P5: the account is established at settlement and is not a loan condition."""
        not_condition = {"escrow__condition_of_loan": False}
        self.check("satisfied", **not_condition)
        self.check("not_satisfied", escrow__initial_statement_delivered=False, escrow__initial_statement_date=DROP,
                   review_date="2027-06-01", **not_condition)
        # The last day is 45 calendar days after `escrow.established_date`, not after settlement.
        self.check("satisfied", escrow__established_date="2026-11-10", escrow__initial_statement_date="2026-12-25",
                   review_date="2026-12-30", **not_condition)
        self.check("not_satisfied", escrow__established_date="2026-11-10", escrow__initial_statement_date="2026-12-26",
                   review_date="2026-12-30", **not_condition)
        self.check("unable_to_determine", escrow__initial_statement_delivered=False, escrow__initial_statement_date=DROP,
                   escrow__established_date="2026-11-10", review_date="2026-12-25", **not_condition)
        self.check("not_satisfied", escrow__initial_statement_delivered=False, escrow__initial_statement_date=DROP,
                   escrow__established_date="2026-11-10", review_date="2026-12-26", **not_condition)

    def test_missing_date_of_the_account_is_not_compliance(self):
        record = self.check("unable_to_determine", escrow__condition_of_loan=False, escrow__established_date=DROP,
                            escrow__initial_statement_delivered=False, escrow__initial_statement_date=DROP,
                            review_date="2027-06-01")
        self.assertIn("escrow.established_date", [item["field"] for item in record["missing_facts"]])

    def test_condition_account_last_day_is_not_moved_by_the_date_of_the_account(self):
        self.check("not_satisfied", escrow__established_date="2026-12-01", escrow__initial_statement_date="2026-12-18",
                   review_date="2026-12-30")

    def test_no_account_is_does_not_apply(self):
        self.check("does_not_apply", escrow__account_established=False, escrow__condition_of_loan=False)


class StatementContentTests(_EscrowBase):
    rule_id = "RESPA-ESCROW-STATEMENT-CONTENT"

    def test_outcomes(self):
        self.check("satisfied")
        self.check("not_satisfied", escrow__statement_content__trial_running_balance=False)
        self.check("not_satisfied", escrow__statement_prepared=False)
        self.check("not_satisfied", escrow__discretionary_payment_in_monthly_payment=True,
                   escrow__statement_content__discretionary_payments_noted=False)
        self.check("unable_to_determine", escrow__discretionary_payment_in_monthly_payment=DROP,
                   escrow__statement_content__discretionary_payments_noted=False)
        self.check("unable_to_determine", escrow__statement_content__cushion=DROP)
        self.check_gate()

    def test_form_of_the_statement(self):
        """RESPA-F09: a separate document, or a statement that is part of the HUD-1 or HUD-1A."""
        self.check("satisfied", escrow__statement_content__separate_document=False,
                   escrow__statement_content__part_of_hud_1=True)
        self.check("not_satisfied", escrow__statement_content__separate_document=False,
                   escrow__statement_content__part_of_hud_1=False)
        self.check("unable_to_determine", escrow__statement_content__separate_document=False)
        self.check("unable_to_determine", escrow__statement_content__separate_document=DROP)
        self.check("unable_to_determine", escrow__statement_content__separate_document=DROP,
                   escrow__statement_content__part_of_hud_1=False)

    def test_payees_of_the_statement(self):
        """12 CFR 1024.17(h)(3): each payee, and each payment date of a payee with several payments."""
        self.check("not_satisfied", escrow__statement_content__identifies_each_payee=False)
        self.check("unable_to_determine", escrow__statement_content__identifies_each_payee=DROP)
        several = {"escrow__payee_with_several_payments": True}
        self.check("unable_to_determine", **several)
        self.check("satisfied", escrow__statement_content__shows_each_payment_and_disbursement_date=True, **several)
        self.check("not_satisfied", escrow__statement_content__shows_each_payment_and_disbursement_date=False, **several)
        self.check("unable_to_determine", escrow__payee_with_several_payments=DROP)


class ListTimingTests(_Base):
    rule_id = "RESPA-COUNSELING-LIST-TIMING"

    def test_outcomes(self):
        self.check("satisfied")
        self.check("satisfied", counseling_list__provided_by="mortgage_broker")
        self.check("not_satisfied", counseling_list__provided_date="2026-10-07")
        self.check("not_satisfied", counseling_list__provided=False)
        self.check("not_satisfied", counseling_list__provided_by="other")
        self.check("not_satisfied", counseling_list__provided=False, home_equity_line=True)
        self.check("not_satisfied", counseling_list__provided_date="2026-10-07", home_equity_line=True)
        self.check("satisfied", counseling_list__provided_date="2026-10-06")  # on the third business day
        self.check("satisfied", counseling_list__provided_date="2026-10-06", home_equity_line=True)
        self.check("unable_to_determine", counseling_list__third_business_day=DROP)
        self.check("unable_to_determine", counseling_list=DROP)
        self.check("unable_to_determine", counseling_list__provided=False, review_date="2026-10-06")  # P6
        self.check("unable_to_determine", counseling_list__provided=False, review_date="2026-10-06",
                   home_equity_line=True)
        self.check("not_satisfied", counseling_list__provided=False, review_date="2026-10-07")
        self.check("does_not_apply", reverse_mortgage_subject_to_1026_33=True)
        self.check("not_satisfied", reverse_mortgage=True, counseling_list__provided_date="2026-10-07")
        self.check("unable_to_determine", reverse_mortgage_subject_to_1026_33=DROP, counseling_list=DROP)
        self.check("does_not_apply", application_denied_or_withdrawn_date="2026-10-06")
        self.check("not_satisfied", application_denied_or_withdrawn_date="2026-10-07",
                   counseling_list__provided=False)
        self.check("does_not_apply", timeshare_loan=True)


class ListSourceTests(_Base):
    rule_id = "RESPA-COUNSELING-LIST-SOURCE"

    def test_outcomes(self):
        self.check("satisfied")
        self.check("satisfied", counseling_list__source="bureau_or_hud_data",
                   counseling_list__data_used_per_instructions=True, counseling_list__obtained_date="2026-09-05")
        self.check("not_satisfied", counseling_list__obtained_date="2026-09-04")
        self.check("not_satisfied", counseling_list__source="other")
        self.check("not_satisfied", counseling_list__provided=False, review_date="2026-10-07")
        self.check("unable_to_determine", counseling_list__provided=False, review_date="2026-10-06")  # P6
        self.check("unable_to_determine", counseling_list__provided=False, review_date="2026-10-06",
                   home_equity_line=True)
        self.check("not_satisfied", counseling_list__provided=False, home_equity_line=True)  # P7
        self.check("satisfied", counseling_list__provided_date="2026-10-06")
        self.check("unable_to_determine", counseling_list__obtained_date=DROP)
        self.check("does_not_apply", reverse_mortgage_subject_to_1026_33=True)


class ListFormTests(_Base):
    rule_id = "RESPA-COUNSELING-LIST-FORM"

    def test_outcomes(self):
        self.check("satisfied")
        self.check("satisfied", counseling_list__delivery_method="electronic",
                   counseling_list__electronic_consent_recorded=True)
        self.check("not_satisfied", counseling_list__delivery_method="electronic",
                   counseling_list__electronic_consent_recorded=False)
        self.check("not_satisfied", counseling_list__written=False)
        self.check("not_satisfied", counseling_list__delivery_method="other")
        self.check("not_satisfied", counseling_list__provided=False, review_date="2026-10-07")
        self.check("unable_to_determine", counseling_list__provided=False, review_date="2026-10-06")  # P6
        self.check("unable_to_determine", counseling_list__provided=False, review_date="2026-10-06",
                   home_equity_line=True)
        self.check("not_satisfied", counseling_list__provided=False, home_equity_line=True)  # P7
        self.check("unable_to_determine", counseling_list__serves_applicant_location=DROP)
        self.check("does_not_apply", timeshare_loan=True)


class MessageTests(unittest.TestCase):
    """RESPA-F13, F14, F18, F25: a message states the fact of the case and differs for each outcome."""

    @staticmethod
    def messages(**changes):
        record = evaluate_respa(make(**changes))
        return {r["rule_id"]: (r["outcome"], r["message"]) for r in record["rule_results"]}

    def test_not_satisfied_differs_from_satisfied(self):
        good = self.messages()
        cases = {
            "RESPA-REFERRAL-FEE": {"referral_payments": [{"permitted_kind": "not_permitted",
                                                         "repeated_and_connected_to_volume": False}]},
            "RESPA-UNEARNED-FEE": {"settlement_charges": [{"id": "a", "service": "none",
                                                          "duplicate_of_another_charge": False,
                                                          "added_service_by_referral_source": False}]},
            "RESPA-AFBA-DISCLOSURE": {"affiliated_business__disclosure__written": False},
            "RESPA-AFBA-DISCLOSURE-CONTENT": {"affiliated_business__disclosure__states_estimated_charge": False},
            "RESPA-AFBA-DISCLOSURE-TIMING": {"affiliated_business__disclosure__date": "2026-10-06"},
            "RESPA-AFBA-REQUIRED-USE": {"affiliated_business__use_required": True,
                                        "affiliated_business__provider_kind": "other"},
            "RESPA-AFBA-RETURN": {"affiliated_business__payments": [{"kind": "other"}]},
            "RESPA-RECORD-RETENTION": {"section_8_documents": [{"id": "d1", "kept": False, "retention_years": 5}]},
            "RESPA-ESCROW-ANALYSIS": {"escrow__analysis_method": "single_item"},
            "RESPA-ESCROW-CUSHION": {"escrow__cushion": 700},
            "RESPA-ESCROW-SETTLEMENT-DEPOSIT": {"escrow__charged_at_settlement": 2000},
            "RESPA-ESCROW-MONTHLY-PAYMENT": {"escrow__monthly_payment": 400},
            "RESPA-ESCROW-PREACCRUAL": {"escrow__uses_pre_accrual": True},
            "RESPA-ESCROW-STATEMENT-TIMING": {"escrow__initial_statement_date": "2026-12-30"},
            "RESPA-ESCROW-STATEMENT-CONTENT": {"escrow__statement_content__cushion": False},
            "RESPA-ESCROW-DISBURSEMENT-BASIS": {"escrow__disbursement_basis_condition": True},
            "RESPA-COUNSELING-LIST-TIMING": {"counseling_list__provided_date": "2026-10-07"},
            "RESPA-COUNSELING-LIST-SOURCE": {"counseling_list__source": "other"},
            "RESPA-COUNSELING-LIST-FORM": {"counseling_list__written": False},
        }
        for rule_id, changes in cases.items():
            with self.subTest(rule_id):
                outcome, bad = self.messages(**changes)[rule_id]
                self.assertEqual(outcome, "not_satisfied")
                self.assertEqual(good[rule_id][0], "satisfied")
                self.assertNotEqual(bad, good[rule_id][1])

    def test_messages_have_the_recorded_values(self):
        self.assertIn("2026-10-07", self.messages(counseling_list__provided_date="2026-10-07")["RESPA-COUNSELING-LIST-TIMING"][1])
        self.assertIn("700", self.messages(escrow__cushion=700)["RESPA-ESCROW-CUSHION"][1])

    def test_coverage_message_names_the_fact(self):
        outcome, message = self.messages(primary_purpose="business")["RESPA-EXEMPT-BUSINESS-PURPOSE"]
        self.assertEqual(outcome, "does_not_apply")
        self.assertIn("business", message)
        self.assertNotIn("closing", message.lower())
        self.assertNotIn("CFR", message)

    def test_afba_failure_does_not_say_a_fee_was_paid(self):
        for rule_id, changes in (("RESPA-AFBA-DISCLOSURE", {"affiliated_business__disclosure__written": False}),
                                 ("RESPA-AFBA-REQUIRED-USE", {"affiliated_business__use_required": True,
                                                              "affiliated_business__provider_kind": "other"})):
            outcome, message = self.messages(**changes)[rule_id]
            self.assertEqual(outcome, "not_satisfied")
            self.assertNotIn("referral fee", message.lower())

    def test_missing_fact_message_names_the_field(self):
        outcome, message = self.messages(escrow__uses_pre_accrual=DROP)["RESPA-ESCROW-PREACCRUAL"]
        self.assertEqual(outcome, "unable_to_determine")
        self.assertIn("escrow.uses_pre_accrual", message)


if __name__ == "__main__":
    unittest.main()


class RESPACurrentEvidenceTests(unittest.TestCase):
    def counseling(self):
        return {"event_date": "2026-12-07", "review_date": "2026-12-07", "covered_loan": True,
                "transaction_ref": "t1", "coverage_transaction_ref": "t1", "coverage_evidence_id": "coverage", "delivery_evidence_id": "delivery",
                "application_date": "2026-12-07", "reverse_1026_33": False, "timeshare": False,
                "provided": True, "provided_date": "2026-12-07", "method": "mailed",
                "provider_kind": "mortgage_broker", "provider_evidence_id": "provider-record",
                "primary_liable_recipient": True, "recipient_evidence_id": "recipient", "list_source": "bureau_website",
                "list_obtained_date": "2026-11-07", "list_document_id": "list", "clear_and_conspicuous": True,
                "serves_location": True, "calendar": {"2026-12-08": True, "2026-12-09": True, "2026-12-10": True},
                "calendar_evidence_id": "calendar", "calendar_basis_reviewed": True}

    def referral(self):
        return {"event_date": "2026-12-07", "review_date": "2026-12-07", "covered_loan": True,
                "transaction_ref": "t1", "coverage_transaction_ref": "t1", "coverage_evidence_id": "coverage", "inventory_evidence_id": "inventory",
                "agreement_evidence_id": "agreement", "referral_evidence_id": "referral", "value_evidence_id": "value",
                "inventory_complete": True, "activity_id": "activity", "service_id": "service", "recipient_id": "provider",
                "payment_recipient_id": "provider", "service_performed": True, "referral": True, "thing_of_value": True,
                "agreement_for_referral": False, "payment_basis": "services", "market_value_document_id": "valuation",
                "referral_conditioned": False, "service_evidence_id": "service-record", "payment_amount": "100.00",
                "market_value_amount": "100.00", "market_value_date": "2026-12-07", "market_value_reviewed": True}

    def test_counseling_is_independent_of_referral_and_obeys_age(self):
        from compliance_mcp.respa.current import review_counseling_list
        data = self.counseling()
        self.assertEqual(review_counseling_list(data)["outcome"], "satisfied")
        data["list_obtained_date"] = "2026-11-06"
        self.assertEqual(review_counseling_list(data)["outcome"], "not_satisfied")
        data["list_obtained_date"] = "2026-11-07"
        data["primary_liable_recipient"] = None
        self.assertEqual(review_counseling_list(data)["outcome"], "unable_to_determine")
        data["primary_liable_recipient"] = True
        data["provided"] = False
        data["provided_date"] = None
        result = review_counseling_list(data)
        self.assertEqual((result["outcome"], result["stage"]), ("unable_to_determine", "not_due"))
        data["review_date"] = "2027-03-03"
        self.assertEqual(review_counseling_list(data)["outcome"], "not_satisfied")

    def test_counseling_exceptions_and_electronic_evidence(self):
        from compliance_mcp.respa.current import review_counseling_list
        data = self.counseling()
        data["denial_or_withdrawal_date"] = "2026-12-07"
        self.assertEqual(review_counseling_list(data)["outcome"], "does_not_apply")
        data = self.counseling()
        data.update(method="electronic", electronic_consent_applicability="required", electronic_consent=False)
        self.assertEqual(review_counseling_list(data)["outcome"], "not_satisfied")
        data["electronic_consent"] = True
        self.assertEqual(review_counseling_list(data)["outcome"], "unable_to_determine")
        data["consent_evidence_id"] = "consent"
        self.assertEqual(review_counseling_list(data)["outcome"], "satisfied")
        data["calendar_basis_reviewed"] = False
        self.assertEqual(review_counseling_list(data)["outcome"], "unable_to_determine")

    def test_local_review_keeps_checks_separate_from_native_coverage(self):
        from compliance_mcp.respa.current import review_respa_current
        result = review_respa_current(good_case(), self.counseling(), self.referral())
        self.assertEqual(result["outcome"], "review_required")
        self.assertEqual(result["counseling_review"]["outcome"], "satisfied")
        self.assertEqual(result["referral_review"]["outcome"], "supported_recorded_facts")
        self.assertEqual(result["historical_native_decision"]["final_classification"], "Covered")

    def test_referral_and_service_are_distinct(self):
        from compliance_mcp.respa.current import review_referral_activity
        data = self.referral()
        self.assertEqual(review_referral_activity(data)["outcome"], "supported_recorded_facts")
        data["agreement_for_referral"] = True
        self.assertEqual(review_referral_activity(data)["outcome"], "not_satisfied")
        data["agreement_for_referral"] = False
        data["payment_recipient_id"] = "other"
        self.assertEqual(review_referral_activity(data)["outcome"], "review_required")
        data["payment_recipient_id"] = "provider"
        data["payment_amount"] = "100.01"
        self.assertEqual(review_referral_activity(data)["outcome"], "review_required")
        data["covered_loan"] = None
        self.assertEqual(review_referral_activity(data)["outcome"], "unable_to_determine")

    def test_legal_age_mutation_and_release_drift_fail_closed(self):
        import shutil
        import tempfile
        from unittest.mock import patch
        from compliance_common.pack import EvaluatorValidationError
        from compliance_mcp.respa import current
        original = current._release
        def changed():
            lock, pack, settings = original()
            settings["respa.counseling_list.maximum_age"]["rows"][0]["value"] = "31"
            return lock, pack, settings
        with patch.object(current, "_release", side_effect=changed), self.assertRaisesRegex(EvaluatorValidationError, "conflicts with the pinned rule"):
            current.review_counseling_list(self.counseling())
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            shutil.copytree(current.ROOT / "suite_data", root / "suite_data")
            shutil.copy2(current.ROOT / "suite.lock.json", root / "suite.lock.json")
            path = root / "suite_data/config/lending.json"
            path.write_bytes(path.read_bytes() + b" ")
            with patch.object(current, "ROOT", root), self.assertRaisesRegex(ValueError, "payload mismatch"):
                current.review_counseling_list(self.counseling())




class RESPAContinuityTest(unittest.TestCase):
    def test_lender_volume_boundary_changed_and_missing(self):
        from compliance_mcp.respa import current
        from unittest.mock import patch
        select = current.select_setting_with_continuity
        for day in ('2027-03-01', '2027-03-03'):
            data = good_case()
            data['review_date'] = day
            lender = data['lender']
            lender.update(federally_regulated_or_insured=False, federal_agency_or_program_assisted=False,
                          intends_to_sell_to_named_agency=False, originated_by_dealer_or_mortgage_broker=False,
                          creditor_under_15_usc_1602g=True, state_agency_or_instrumentality=False,
                          annual_residential_real_estate_loans=1000000)
            result = current.evaluate_respa_continuity(data)
            self.assertEqual(outcomes(result)['RESPA-COVERAGE-LENDER'], 'does_not_apply')
            lender['annual_residential_real_estate_loans'] = 1000001
            self.assertEqual(outcomes(current.evaluate_respa_continuity(data))['RESPA-COVERAGE-LENDER'], 'applies')
            def changed(root, key, event):
                value = select(root, key, event)
                return {**value, 'value': '2000000'} if key == 'respa.lender.annual_volume' else value
            with patch.object(current, 'select_setting_with_continuity', side_effect=changed):
                self.assertEqual(outcomes(current.evaluate_respa_continuity(data))['RESPA-COVERAGE-LENDER'], 'does_not_apply')
            with patch.object(current, 'select_setting_with_continuity', side_effect=lambda root, key, event: None if key == 'respa.escrow.calculation_fractions' else select(root, key, event)):
                self.assertIsNone(current.evaluate_respa_continuity(data))

    def test_federal_connection_business_and_vacant_land_scope(self):
        from compliance_mcp.respa.current import evaluate_respa_continuity
        for day in ('2027-03-01', '2027-03-03'):
            data = good_case()
            data['review_date'] = day
            data['lender']['annual_residential_real_estate_loans'] = 0
            self.assertEqual(outcomes(evaluate_respa_continuity(data))['RESPA-COVERAGE-LENDER'], 'applies')
            data['primary_purpose'] = 'agricultural'
            self.assertEqual(outcomes(evaluate_respa_continuity(data))['RESPA-EXEMPT-BUSINESS-PURPOSE'], 'does_not_apply')
            data['primary_purpose'] = 'consumer'
            data['vacant_land'] = {'property_is_vacant': True, 'proceeds_will_construct_or_place_home': True,
                                   'months_from_settlement_to_home': 24, 'lien_on_that_property': False}
            self.assertEqual(outcomes(evaluate_respa_continuity(data))['RESPA-EXEMPT-VACANT-LAND'], 'applies')
            data['vacant_land']['months_from_settlement_to_home'] = 25
            self.assertEqual(outcomes(evaluate_respa_continuity(data))['RESPA-EXEMPT-VACANT-LAND'], 'does_not_apply')
            del data['vacant_land']['months_from_settlement_to_home']
            self.assertEqual(outcomes(evaluate_respa_continuity(data))['RESPA-EXEMPT-VACANT-LAND'], 'unable_to_determine')

    def test_current_counseling_and_off_file_referral(self):
        from compliance_mcp.respa.current import review_counseling_list, review_referral_activity
        fixture = RESPACurrentEvidenceTests()
        for day, old in (('2027-03-01', '2027-01-30'), ('2027-03-03', '2027-02-01')):
            data = fixture.counseling()
            data.update(event_date=day, review_date=day, application_date=day, provided_date=day, list_obtained_date=old,
                        calendar={'2027-03-02': True, '2027-03-03': True, '2027-03-04': True,
                                  '2027-03-05': True, '2027-03-06': False, '2027-03-07': False, '2027-03-08': True})
            self.assertEqual(review_counseling_list(data)['outcome'], 'satisfied')
            referral = fixture.referral()
            referral.update(event_date=day, review_date=day, market_value_date=day, inventory_complete=False)
            self.assertEqual(review_referral_activity(referral)['outcome'], 'unable_to_determine')


class RESPAMinimalEvidenceTest(unittest.TestCase):
    def test_missing_off_file_evidence_is_structured_hold(self):
        from compliance_mcp.respa.current import review_respa_current
        result = review_respa_current(good_case(), None, None)
        self.assertEqual(result['outcome'], 'review_required')
        for key in ('counseling_review', 'referral_review'):
            self.assertEqual((result[key]['outcome'], result[key]['stage']), ('unable_to_determine', 'evidence_gap'))
