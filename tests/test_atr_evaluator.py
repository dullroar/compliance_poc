"""Tests of the ATR evaluator: each requirement of specs/regimes/atr.md, each outcome."""
import copy
import json
import unittest
from pathlib import Path

from compliance_mcp.atr import evaluate_atr, validate_atr_decision_record, validate_atr_rule_pack
from compliance_common.pack import EvaluatorValidationError
from compliance_mcp.atr.server import server
from evaluator_contract import contract_tests, outcomes

DROP = object()
FIXTURE = Path(__file__).resolve().parent / "fixtures" / "regimes" / "atr.json"


def good_case():
    """A general qualified mortgage with no finding and no prepayment penalty."""
    return {
        "case_id": "ATR-TEST-1", "review_date": "2026-11-30", "consummation_date": "2026-11-16",
        "primary_purpose": "consumer", "borrower_is_natural_person": True,
        "secured_by_dwelling": True, "is_home_equity_line_of_credit": False, "security_is_timeshare_interest": False,
        "repayment_exemption": "none", "refinance": {"exemption_claimed": False},
        "determination": {"made": True, "date": "2026-11-02", "conclusion": "can_repay"},
        "income_or_assets_considered": True, "dwelling_value_counted_as_asset": False,
        "relies_on_employment_income": True, "employment_status_considered": True,
        "payment": {"considered": True, "features": [], "rate_used": 6.5, "fully_indexed_rate": 6.5, "introductory_rate": 6.5,
                    "monthly": True, "fully_amortizing": True, "substantially_equal": True, "monthly_payment": 2000},
        "apr": 6.8, "apor": 6.4, "rate_can_change_in_first_five_years": False, "lien_position": "first",
        "qm_designation": "general",
        "simultaneous_loan": {"known": False},
        "mortgage_related_obligations": [{"kind": "property_tax", "monthly_amount": 300, "included_amount": 300,
                                      "record_type": "other_record", "record_prepared_by": "third_party"}],
        "credit_history_record": {"record_type": "other_record", "record_prepared_by": "third_party"},
        "debts_considered": True, "relies_on_credit_report": True,
        "debts": [{"id": "d1", "kind": "debt", "monthly_amount": 500, "stated_on_application": True,
                   "shown_on_credit_report": True, "included_in_total": True,
                   "record_type": "other_record", "record_prepared_by": "third_party"}],
        "total_monthly_debt_obligations": 2800, "total_monthly_income": 8000,
        "dti": {"measure": "debt_to_income", "value": 35},
        "credit_history_considered": True,
        "income_items": [{"id": "i1", "kind": "income", "record_type": "other_record", "record_prepared_by": "third_party"}],
        "employment_verification": {"method": "oral", "creditor_prepared_record": True},
        "payments_substantially_equal": True, "principal_can_increase": False,
        "principal_deferral_allowed": False, "balloon_payment": False,
        "loan_term_months": 360, "rate_type": "fixed",
        "loan_amount": 300000, "total_loan_amount": 295000, "total_points_and_fees": 5000,
        "underwriting": {"rate": 6.5, "maximum_rate_first_five_years": 6.5,
                         "payment_basis": "loan_amount_over_loan_term", "includes_mortgage_obligations": True},
        "manufactured_home": False, "pace_transaction": False, "apr_can_increase": False,
        "higher_priced_mortgage_loan": False, "prepayment_penalty": {"has_penalty": False},
    }


def refinance_claim():
    return {
        "exemption_claimed": True, "creditor_relation": "current_holder", "old_loan_type": "adjustable_rate",
        "old_introductory_fixed_months": 60, "new_principal_can_increase": False, "new_principal_deferral_allowed": False,
        "new_balloon_payment": False, "new_points_and_fees_within_limit": True,
        "new_proceeds_only_payoff_and_closing_charges": True, "considered_likely_to_prevent_default": True,
        "new_term_months": 360, "new_rate_fixed_months": 60, "old_monthly_payment": 2200, "new_monthly_payment": 2100,
        "application_date": "2026-09-15", "recast_date": "2026-08-01",
        "late_payments_30_days_last_12_months": 0, "late_payments_30_days_last_6_months": 0,
        "old_consummation_date": "2020-05-01", "old_made_under_paragraph_c_or_e": True,
    }


def penalty_case(**penalty):
    return make(prepayment_penalty={
        "has_penalty": True, "permitted_by_other_law": True, "period_months": 36, "max_percent_year_1": 2, "max_percent_year_2": 2, "max_percent_year_3": 1,
        "alternative": {"offered": True, "apr_can_increase": False, "rate_type": "fixed", "loan_term_months": 360,
                        "payments_substantially_equal": True, "principal_can_increase": False,
                        "principal_deferral_allowed": False, "balloon_payment": False,
                        "points_and_fees_within_limit": True, "consumer_likely_qualifies_good_faith": True},
        **penalty,
    })


def make(base=None, **changes):
    """A copy of the case. A key with `__` names a nested field. DROP removes a field."""
    case = copy.deepcopy(base or good_case())
    for key, value in changes.items():
        *path, last = key.split("__")
        target = case
        for part in path:
            target = target[part]
        if value is DROP:
            target.pop(last, None)
        else:
            target[last] = value
    return case


class _Base(unittest.TestCase):
    def check(self, rule_id, expected, case):
        record = evaluate_atr(case)
        validate_atr_decision_record(record)
        self.assertEqual(outcomes(record).get(rule_id), expected)
        return record


ATRContractTests = contract_tests(
    "atr", evaluate_atr, validate_atr_rule_pack, validate_atr_decision_record, server, good_case,
    ["a reasonable and good faith determination at or before consummation", "the loan term does not exceed 30 years",
     "$137,958", "$82,775", "$27,592", "$17,245"])


class FixtureTests(unittest.TestCase):
    """The sample cases of the agent (tests/fixtures/regimes/atr.json)."""

    def setUp(self):
        self.cases = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_the_failing_case_is_not_compliant_and_each_duty_fails(self):
        record = evaluate_atr(self.cases["fails"])
        validate_atr_decision_record(record)
        self.assertEqual((record["final_classification"], record["compliance_result"]), ("Covered", "Non-Compliant"))
        duties = {rule_id: outcome for rule_id, outcome in outcomes(record).items() if not rule_id.startswith("ATR-APPLIES-")}
        self.assertEqual(len(duties), 27)
        # ATR-DTI-AGREEMENT is a rule of institution policy: it never gives not_satisfied.
        agreement = duties.pop("ATR-DTI-AGREEMENT")
        self.assertIn(agreement, {"satisfied", "review_required"})
        self.assertEqual(set(duties.values()), {"not_satisfied"})

    def test_the_agricultural_loan_is_not_applicable(self):
        record = evaluate_atr(self.cases["not_applicable"])
        validate_atr_decision_record(record)
        self.assertEqual((record["final_classification"], record["compliance_result"]), ("Not Covered", "Not Applicable"))


class ClassificationTests(_Base):
    def test_good_case_is_compliant(self):
        record = evaluate_atr(good_case())
        self.assertEqual((record["final_classification"], record["compliance_result"]), ("Covered", "Compliant"))
        self.assertEqual(record["missing_facts"], [])

    def test_not_covered_runs_only_the_applicability_rules(self):
        record = evaluate_atr(make(secured_by_dwelling=False))
        self.assertEqual((record["final_classification"], record["compliance_result"]), ("Not Covered", "Not Applicable"))
        self.assertEqual(set(outcomes(record)), {"ATR-APPLIES-PURPOSE", "ATR-APPLIES-SCOPE"})

    def test_exempt_loan_runs_only_the_prepayment_rules(self):
        record = evaluate_atr(make(repayment_exemption="reverse_mortgage"))
        self.assertEqual(record["final_classification"], "Exempt From Repayment Ability")
        self.assertEqual(record["compliance_result"], "Not Applicable")
        self.assertEqual(set(outcomes(record)), {"ATR-APPLIES-PURPOSE", "ATR-APPLIES-SCOPE", "ATR-APPLIES-REPAYMENT",
                                                 "ATR-PREPAY-PERMITTED", "ATR-PREPAY-LIMITS", "ATR-PREPAY-ALTERNATIVE",
                                                 "ATR-PREPAY-BROKER", "ATR-PREPAY-ORIGINATOR"})

    def test_exempt_loan_does_not_run_the_refinance_rule(self):
        # Probe P4a: the refinance facts are not recorded. Probe P4b: the file does not claim the exemption.
        for case in (make(repayment_exemption="reverse_mortgage", refinance=DROP), make(repayment_exemption="reverse_mortgage")):
            record = evaluate_atr(case)
            validate_atr_decision_record(record)
            self.assertEqual(set(outcomes(record)), {"ATR-APPLIES-PURPOSE", "ATR-APPLIES-SCOPE", "ATR-APPLIES-REPAYMENT",
                                                     "ATR-PREPAY-PERMITTED", "ATR-PREPAY-LIMITS", "ATR-PREPAY-ALTERNATIVE",
                                                     "ATR-PREPAY-BROKER", "ATR-PREPAY-ORIGINATOR"})
            self.assertEqual((record["final_classification"], record["compliance_result"], record["determination_status"]),
                             ("Exempt From Repayment Ability", "Not Applicable", "Determined"))
            self.assertEqual(record["missing_facts"], [])

    def test_construction_phase_loan_with_the_permanent_phase_runs_the_duties(self):
        # Probe P10.
        exempt = make(repayment_exemption="construction_phase", exemption_term_months=12)
        self.assertEqual(evaluate_atr(exempt)["final_classification"], "Exempt From Repayment Ability")
        for fact, classification in ((True, "Covered"), (False, "Exempt From Repayment Ability")):
            record = self.check("ATR-APPLIES-REPAYMENT", "applies" if fact else "does_not_apply",
                                make(exempt, permanent_phase_in_this_case=fact))
            self.assertEqual(record["final_classification"], classification)
            self.assertEqual("ATR-DETERMINATION" in outcomes(record), fact)
        self.check("ATR-APPLIES-REPAYMENT", "applies", make(exempt, exemption_term_months=DROP, permanent_phase_in_this_case=True))

    def test_general_qm_with_a_paragraph_c_finding_is_a_potential_issue(self):
        loan = {"known": True, "type": "covered_transaction", "payment_considered": False, "monthly_payment": 400,
                "record_type": "other_record", "record_prepared_by": "third_party"}
        cases = {"Q2": make(credit_history_considered=False),  # Probe Q2
                 "Q3": make(simultaneous_loan=loan, total_monthly_debt_obligations=3200, dti__value=40)}  # Probe Q3
        for name, case in cases.items():
            record = evaluate_atr(case)
            validate_atr_decision_record(record)
            self.assertIn("not_satisfied", outcomes(record).values(), name)
            self.assertEqual((record["compliance_result"], record["determination_status"]), ("Potential Issue", "Review Required"), name)
        # A failed rule of another kind, a higher-priced loan and a loan that is not a general qualified mortgage stay Non-Compliant.
        for case in (make(cases["Q2"], income_or_assets_considered=False),
                     make(cases["Q2"], apor=5.0),
                     make(cases["Q2"], qm_designation="none")):
            self.assertEqual(evaluate_atr(case)["compliance_result"], "Non-Compliant")

    def test_higher_priced_test_of_the_mapping_uses_the_apr_at_the_maximum_rate(self):
        failing = make(credit_history_considered=False, rate_can_change_in_first_five_years=True, apr_at_maximum_rate=6.5)
        self.assertEqual(evaluate_atr(failing)["compliance_result"], "Potential Issue")
        # The APR at the maximum rate is 1.5 points or more above the APOR: the loan is higher-priced.
        self.assertEqual(evaluate_atr(make(failing, apr_at_maximum_rate=8.0))["compliance_result"], "Non-Compliant")
        # The APR at the maximum rate is not recorded: the test is not met.
        self.assertEqual(evaluate_atr(make(failing, apr_at_maximum_rate=DROP))["compliance_result"], "Non-Compliant")

    def test_claimed_refinance_with_a_paragraph_c_finding_is_review_required(self):
        # Probe P22c.
        record = evaluate_atr(make(refinance=refinance_claim(), credit_history_considered=False))
        validate_atr_decision_record(record)
        self.assertEqual(outcomes(record)["ATR-APPLIES-REFINANCE"], "review_required")
        self.assertEqual(outcomes(record)["ATR-CONSIDER-CREDIT-HISTORY"], "not_satisfied")
        self.assertEqual((record["compliance_result"], record["determination_status"]), ("Potential Issue", "Review Required"))
        # A failed rule that paragraph (c) alone does not require keeps the result Non-Compliant.
        other = evaluate_atr(make(refinance=refinance_claim(), credit_history_considered=False, income_or_assets_considered=False))
        self.assertEqual(other["compliance_result"], "Non-Compliant")

    def test_refinance_with_a_ten_percent_lower_payment_is_exempt_from_paragraph_c(self):
        claim = make(refinance=refinance_claim())
        for new_payment, outcome in ((1980, "does_not_apply"), (1980.01, "review_required"), (2002, "review_required")):
            case = make(claim, refinance__new_monthly_payment=new_payment, credit_history_considered=False)
            record = self.check("ATR-APPLIES-REFINANCE", outcome, case)
            self.assertEqual(record["final_classification"], "Covered")
            self.assertEqual("ATR-DETERMINATION" in outcomes(record), outcome == "review_required")
        exempt = evaluate_atr(make(claim, refinance__new_monthly_payment=1980, credit_history_considered=False))
        self.assertNotIn("ATR-CONSIDER-CREDIT-HISTORY", outcomes(exempt))
        self.assertEqual(exempt["compliance_result"], "Compliant")
        self.assertIn("ATR-CONSIDER-INCOME", outcomes(exempt))
        self.assertIn("ATR-QM-TERM", outcomes(exempt))
        self.assertIn("ATR-PREPAY-PERMITTED", outcomes(exempt))

    def test_exempt_refinance_runs_the_income_and_debt_rules_only_with_a_designation(self):
        claim = make(refinance=refinance_claim(), refinance__new_monthly_payment=1800)
        general = evaluate_atr(make(claim, qm_designation="general"))
        for rule_id in ("ATR-CONSIDER-INCOME", "ATR-CONSIDER-DEBTS", "ATR-CONSIDER-DTI", "ATR-VERIFY-INCOME", "ATR-VERIFY-DEBTS"):
            self.assertIn(rule_id, outcomes(general))
        self.assertEqual(general["final_classification"], "Covered")
        none = evaluate_atr(make(claim, qm_designation="none"))
        self.assertFalse({"ATR-CONSIDER-INCOME", "ATR-CONSIDER-DEBTS", "ATR-CONSIDER-DTI", "ATR-VERIFY-INCOME",
                          "ATR-VERIFY-DEBTS"} & set(outcomes(none)))
        self.assertEqual(none["final_classification"], "Covered")

    def test_refinance_with_an_unrecorded_payment_is_unable_to_determine(self):
        claim = make(refinance=refinance_claim())
        self.check("ATR-APPLIES-REFINANCE", "unable_to_determine", make(claim, refinance__new_monthly_payment=DROP))
        self.check("ATR-APPLIES-REFINANCE", "unable_to_determine", make(claim, refinance__old_monthly_payment=DROP))

    def test_failure_with_coverage_not_determined_is_a_potential_issue(self):
        # Suite convention S-1 and P19: the file does not show that the duty exists.
        for case in (make(primary_purpose=DROP, credit_history_considered=False),
                     make(secured_by_dwelling=DROP, credit_history_considered=False)):
            record = evaluate_atr(case)
            validate_atr_decision_record(record)
            self.assertEqual(record["final_classification"], "Unable To Determine")
            self.assertEqual((record["compliance_result"], record["determination_status"]),
                             ("Potential Issue", "Unable To Determine"))
        record = evaluate_atr(make(primary_purpose=DROP))
        self.assertEqual((record["compliance_result"], record["determination_status"]), ("Unable To Determine", "Unable To Determine"))

    def test_empty_case_is_never_compliance(self):
        record = evaluate_atr({"case_id": "E", "review_date": "2026-11-30"})
        self.assertEqual(record["compliance_result"], "Unable To Determine")
        self.assertNotIn("satisfied", outcomes(record).values())
        self.assertTrue(record["missing_facts"])

    def test_record_carries_the_authorities(self):
        record = evaluate_atr(good_case())
        self.assertTrue(record["authorities"])
        self.assertTrue(all(r["authority"] for r in record["rule_results"]))


class ApplicabilityTests(_Base):
    def test_purpose(self):
        rid = "ATR-APPLIES-PURPOSE"
        self.check(rid, "applies", good_case())
        self.check(rid, "does_not_apply", make(primary_purpose="agricultural"))
        self.check(rid, "does_not_apply", make(borrower_is_natural_person=False, primary_purpose=DROP))
        self.check(rid, "unable_to_determine", make(primary_purpose=DROP))

    def test_scope(self):
        rid = "ATR-APPLIES-SCOPE"
        self.check(rid, "applies", good_case())
        self.check(rid, "does_not_apply", make(is_home_equity_line_of_credit=True))
        self.check(rid, "does_not_apply", make(security_is_timeshare_interest=True))
        self.check(rid, "unable_to_determine", make(secured_by_dwelling=DROP))

    def test_repayment(self):
        rid = "ATR-APPLIES-REPAYMENT"
        self.check(rid, "applies", good_case())
        self.check(rid, "applies", make(repayment_exemption="nonprofit_501c3"))
        self.check(rid, "applies", make(repayment_exemption="bridge_loan", exemption_term_months=13))
        self.check(rid, "does_not_apply", make(repayment_exemption="construction_phase", exemption_term_months=12))
        self.check(rid, "does_not_apply", make(repayment_exemption="community_housing_development_organization",
                                               chdo_commitment_and_home_project=True))
        self.check(rid, "applies", make(repayment_exemption="community_housing_development_organization",
                                        chdo_commitment_and_home_project=False))
        self.check(rid, "unable_to_determine", make(repayment_exemption="community_housing_development_organization"))
        self.check(rid, "unable_to_determine", make(repayment_exemption=DROP))
        self.check(rid, "unable_to_determine", make(repayment_exemption="bridge_loan"))

    def test_refinance(self):
        rid = "ATR-APPLIES-REFINANCE"
        claim = make(refinance=refinance_claim())
        self.check(rid, "applies", good_case())
        self.check(rid, "review_required", claim)
        self.check(rid, "applies", make(claim, refinance__new_monthly_payment=2200))
        self.check(rid, "applies", make(claim, refinance__application_date="2026-10-02"))
        self.check(rid, "applies", make(claim, refinance__late_payments_30_days_last_6_months=1))
        self.check(rid, "applies", make(claim, refinance__old_made_under_paragraph_c_or_e=False))
        self.check(rid, "review_required", make(claim, refinance__old_consummation_date="2013-12-31",
                                                refinance__old_made_under_paragraph_c_or_e=DROP))
        self.check(rid, "unable_to_determine", make(claim, refinance__recast_date=DROP))
        self.check(rid, "unable_to_determine", make(refinance={}))

    def test_refinance_boundaries(self):
        rid = "ATR-APPLIES-REFINANCE"
        claim = make(refinance=refinance_claim())
        # P22a: the application exactly two months after the recast.
        self.check(rid, "review_required", make(claim, refinance__application_date="2026-10-01"))
        # P22b: one late payment in 12 months is within the limit; two are not.
        self.check(rid, "review_required", make(claim, refinance__late_payments_30_days_last_12_months=1))
        self.check(rid, "applies", make(claim, refinance__late_payments_30_days_last_12_months=2))
        # The introductory fixed period of the old loan: 12 months is enough, 11 is not.
        self.check(rid, "review_required", make(claim, refinance__old_introductory_fixed_months=12))
        self.check(rid, "applies", make(claim, refinance__old_introductory_fixed_months=11))
        # The new term: 480 months is the limit.
        self.check(rid, "review_required", make(claim, refinance__new_term_months=480))
        self.check(rid, "applies", make(claim, refinance__new_term_months=481))
        # The fixed period of the new rate: 60 months is the minimum.
        self.check(rid, "review_required", make(claim, refinance__new_rate_fixed_months=60))
        self.check(rid, "applies", make(claim, refinance__new_rate_fixed_months=59))
        # An old loan consummated on 2014-01-10.
        self.check(rid, "review_required", make(claim, refinance__old_consummation_date="2014-01-09",
                                                refinance__old_made_under_paragraph_c_or_e=DROP))
        self.check(rid, "unable_to_determine", make(claim, refinance__old_consummation_date="2014-01-10",
                                                    refinance__old_made_under_paragraph_c_or_e=DROP))


class AbilityTests(_Base):
    def test_determination(self):
        rid = "ATR-DETERMINATION"
        self.check(rid, "satisfied", good_case())
        self.check(rid, "not_satisfied", make(determination__made=False))
        self.check(rid, "not_satisfied", make(determination__date="2026-11-17"))
        self.check(rid, "not_satisfied", make(determination__conclusion="cannot_repay"))
        self.check(rid, "unable_to_determine", make(determination__date=DROP))
        # P13: a determination on the consummation date is at or before consummation.
        self.check(rid, "satisfied", make(determination__date="2026-11-16"))

    def test_income(self):
        rid = "ATR-CONSIDER-INCOME"
        self.check(rid, "satisfied", good_case())
        self.check(rid, "not_satisfied", make(dwelling_value_counted_as_asset=True))
        self.check(rid, "unable_to_determine", make(income_or_assets_considered=DROP))

    def test_employment(self):
        rid = "ATR-CONSIDER-EMPLOYMENT"
        self.check(rid, "satisfied", good_case())
        self.check(rid, "not_satisfied", make(employment_status_considered=False))
        self.check(rid, "unable_to_determine", make(relies_on_employment_income=DROP))
        self.check(rid, "does_not_apply", make(relies_on_employment_income=False))

    def test_payment_amortizing(self):
        rid = "ATR-PAYMENT-CALCULATION"
        self.check(rid, "satisfied", good_case())
        self.check(rid, "not_satisfied", make(payment__considered=False))
        self.check(rid, "not_satisfied", make(payment__fully_indexed_rate=7.0))
        self.check(rid, "not_satisfied", make(payment__fully_amortizing=False))
        self.check(rid, "unable_to_determine", make(payment__introductory_rate=DROP))
        self.check(rid, "unable_to_determine", make(payment__features=DROP))

    def test_payment_balloon(self):
        rid = "ATR-PAYMENT-CALCULATION"
        balloon = make(payment={"considered": True, "features": ["balloon"], "monthly_payment": 2000,
                                "maximum_payment_first_five_years": 2000, "maximum_payment_in_schedule": 90000})
        self.check(rid, "satisfied", balloon)
        self.check(rid, "not_satisfied", make(balloon, payment__monthly_payment=1999))
        self.check(rid, "not_satisfied", make(balloon, apr=7.9))  # Higher-priced: the whole schedule counts.
        self.check(rid, "satisfied", make(balloon, apr=7.9, payment__monthly_payment=90000))
        self.check(rid, "unable_to_determine", make(balloon, apor=DROP))
        self.check(rid, "unable_to_determine", make(balloon, apr=8.0, qm_designation=DROP))
        # P21: the designation small_creditor is not tested, so the band of 1.5 to less than 3.5 points needs a reviewer.
        self.check(rid, "review_required", make(balloon, apr=8.0, qm_designation="small_creditor"))
        self.check(rid, "satisfied", make(balloon, apr=8.0, qm_designation="small_creditor", payment__monthly_payment=90000))
        self.check(rid, "not_satisfied", make(balloon, apr=8.0, qm_designation="small_creditor", payment__monthly_payment=1999))
        self.check(rid, "not_satisfied", make(balloon, apr=8.0, qm_designation="agency"))
        self.check(rid, "not_satisfied", make(balloon, apr=8.0, qm_designation="seasoned"))
        self.check(rid, "satisfied", make(balloon, apr=7.0, qm_designation="small_creditor"))
        self.check(rid, "satisfied", make(balloon, apr=9.0, lien_position="subordinate"))

    def test_payment_interest_only_and_negative_amortization(self):
        rid = "ATR-PAYMENT-CALCULATION"
        payment = {**good_case()["payment"], "features": ["interest_only"], "principal_repaid": 300000,
                   "term_repaid_months": 240, "term_remaining_at_recast_months": 240}
        self.check(rid, "satisfied", make(payment=payment))
        # P7b: paragraph (c)(5)(ii)(B)(2) does not name "fully amortizing", so the fact is not read.
        self.check(rid, "satisfied", make(payment={**payment, "fully_amortizing": False}))
        self.check(rid, "satisfied", make(payment={k: v for k, v in payment.items() if k != "fully_amortizing"}))
        self.check(rid, "not_satisfied", make(payment={**payment, "substantially_equal": False}))
        self.check(rid, "not_satisfied", make(payment={**payment, "term_repaid_months": 360}))
        negative = {**payment, "features": ["negative_amortization"]}
        self.check(rid, "not_satisfied", make(payment=negative, maximum_loan_amount=330000))
        self.check(rid, "unable_to_determine", make(payment=negative))

    def test_simultaneous(self):
        rid = "ATR-SIMULTANEOUS-LOAN"
        line = {"known": True, "type": "home_equity_line_of_credit", "payment_considered": True,
                "mortgage_obligations_taken_into_account": True, "uses_periodic_payment_of_the_plan": True,
                "uses_amount_drawn_at_or_before_consummation": True}
        self.check(rid, "does_not_apply", good_case())
        self.check(rid, "satisfied", make(simultaneous_loan=line))
        self.check(rid, "satisfied", make(simultaneous_loan={
            "known": True, "type": "covered_transaction", "payment_considered": True,
            "calculated_per_paragraph_c5": True, "mortgage_obligations_taken_into_account": True}))
        self.check(rid, "not_satisfied", make(simultaneous_loan={**line, "uses_periodic_payment_of_the_plan": False}))
        self.check(rid, "not_satisfied", make(simultaneous_loan={"known": True, "payment_considered": False}))
        self.check(rid, "unable_to_determine", make(simultaneous_loan={"known": True, "payment_considered": True}))
        self.check(rid, "unable_to_determine", make(simultaneous_loan={}))

    def test_mortgage_obligations(self):
        rid = "ATR-MORTGAGE-OBLIGATIONS"
        self.check(rid, "satisfied", good_case())
        self.check(rid, "not_satisfied",
                   make(mortgage_related_obligations=[{"kind": "hoa", "monthly_amount": 90, "included_amount": 0}]))
        self.check(rid, "unable_to_determine", make(mortgage_related_obligations=[{"kind": "hoa", "monthly_amount": 90}]))
        self.check(rid, "unable_to_determine", make(mortgage_related_obligations=[]))

    def test_debts_considered(self):
        rid = "ATR-CONSIDER-DEBTS"
        self.check(rid, "satisfied", good_case())
        self.check(rid, "not_satisfied", make(debts_considered=False))
        self.check(rid, "not_satisfied", make(total_monthly_debt_obligations=400, dti__value=5))
        self.check(rid, "unable_to_determine", make(total_monthly_debt_obligations=DROP))

    def test_credit_report_debt_left_out_of_the_total_fails(self):
        """Probe P2: a debt that only the credit report shows is tested like a debt of the application."""
        report_debt = {"id": "d2", "kind": "debt", "monthly_amount": 900, "stated_on_application": False,
                       "shown_on_credit_report": True, "included_in_total": False,
                       "record_type": "other_record", "record_prepared_by": "third_party"}
        case = make(debts=[*good_case()["debts"], report_debt])
        self.check("ATR-CONSIDER-DEBTS", "not_satisfied", case)
        record = self.check("ATR-CONSIDER-DTI", "satisfied", case)
        self.assertNotEqual(record["compliance_result"], "Compliant")

    def test_debt_left_out_with_a_reason_is_review_required(self):
        for reason in ("paid_off_at_or_before_consummation", "likely_paid_off_soon_after_consummation",
                       "credit_report_item_inaccurate_or_disputed"):
            left_out = {"id": "d2", "kind": "debt", "monthly_amount": 900, "stated_on_application": False,
                        "shown_on_credit_report": True, "included_in_total": False, "exclusion_reason": reason}
            case = make(debts=[*good_case()["debts"], left_out])
            self.check("ATR-CONSIDER-DEBTS", "review_required", case)
        # A reason has no effect on an item that is in the total.
        in_total = {"id": "d2", "monthly_amount": 0, "included_in_total": True,
                    "exclusion_reason": "paid_off_at_or_before_consummation"}
        self.check("ATR-CONSIDER-DEBTS", "satisfied", make(debts=[*good_case()["debts"], in_total]))
        # A recorded failure wins over a reason.
        two = [{"id": "a", "included_in_total": False, "exclusion_reason": "credit_report_item_inaccurate_or_disputed"},
               {"id": "b", "included_in_total": False}]
        self.check("ATR-CONSIDER-DEBTS", "not_satisfied", make(debts=two))

    def test_total_less_than_its_parts_fails(self):
        """Probe P3: a total of 500 cannot hold a debt of 500, a tax of 300 and a loan payment."""
        rid = "ATR-CONSIDER-DTI"
        self.check(rid, "not_satisfied", make(total_monthly_debt_obligations=500, dti__value=6.25))
        self.check(rid, "not_satisfied", make(total_monthly_debt_obligations=2799, dti__value=35))
        self.check(rid, "satisfied", make(total_monthly_debt_obligations=2800))
        line = {"known": True, "type": "covered_transaction", "payment_considered": True, "monthly_payment": 400}
        self.check(rid, "not_satisfied", make(simultaneous_loan=line))
        self.check(rid, "satisfied", make(simultaneous_loan=line, total_monthly_debt_obligations=3200, dti__value=40))

    def test_part_that_is_not_recorded_is_unable_to_determine(self):
        rid = "ATR-CONSIDER-DTI"
        self.check(rid, "unable_to_determine", make(payment__monthly_payment=DROP))
        self.check(rid, "unable_to_determine",
                   make(simultaneous_loan={"known": True, "type": "covered_transaction", "payment_considered": True}))
        self.check(rid, "unable_to_determine",
                   make(mortgage_related_obligations=[{"kind": "hoa", "monthly_amount": 90}]))
        self.check(rid, "unable_to_determine", make(debts=[{"id": "d", "included_in_total": True}]))
        # A recorded failure wins over a part that is not recorded.
        self.check(rid, "not_satisfied", make(payment__monthly_payment=DROP, total_monthly_debt_obligations=700, dti__value=9))

    def test_dti(self):
        rid = "ATR-CONSIDER-DTI"
        self.check(rid, "satisfied", good_case())
        self.check(rid, "satisfied", make(dti={"measure": "residual_income", "value": 5200}))
        self.check(rid, "satisfied", make(dti__value=34))  # The agreement is tested by ATR-DTI-AGREEMENT.
        self.check(rid, "not_satisfied", make(dti={"measure": "none"}))
        self.check(rid, "unable_to_determine", make(total_monthly_income=DROP))
        self.check(rid, "unable_to_determine", make(total_monthly_income=0))
        # P20: both sides of the tolerance are the business of ATR-DTI-AGREEMENT; this rule passes on both.
        self.check(rid, "satisfied", make(dti__value=35.05))
        self.check(rid, "satisfied", make(dti__value=35.06))

    def test_dti_agreement_is_a_question_for_a_reviewer(self):
        """Probes Q1 and P20: a rounding difference is not a failure of the regulation."""
        rid = "ATR-DTI-AGREEMENT"
        self.check(rid, "satisfied", good_case())
        # Q1: debts 2800, income 8057, computed 34.7511; the recorded whole percent is 35.
        rounded = make(total_monthly_income=8057, dti__value=35)
        record = self.check(rid, "review_required", rounded)
        self.assertEqual(record["compliance_result"], "Potential Issue")
        self.check("ATR-CONSIDER-DTI", "satisfied", rounded)
        # P20: computed 35; the tolerance is 0.05 points.
        self.check(rid, "satisfied", make(dti__value=35.05))
        self.check(rid, "satisfied", make(dti__value=34.95))
        self.check(rid, "review_required", make(dti__value=35.06))
        self.check(rid, "review_required", make(dti__value=34.94))
        # A residual income: the tolerance is 0.50 dollars.
        residual = {"measure": "residual_income", "value": 5200}
        self.check(rid, "satisfied", make(dti={**residual, "value": 5200.5}))
        self.check(rid, "review_required", make(dti={**residual, "value": 5200.51}))
        self.check(rid, "unable_to_determine", make(total_monthly_income=DROP))
        self.check(rid, "unable_to_determine", make(dti={"measure": "none"}))

    def test_dti_does_not_depend_on_the_pack_year(self):
        """Probe P14: a consummation date outside the pack years does not make the ratio rules unknown."""
        for day in ("2024-05-01", "2025-12-31", "2027-01-04"):
            case = make(consummation_date=day, determination__date="2024-04-01")
            for rid in ("ATR-CONSIDER-DTI", "ATR-DTI-AGREEMENT"):
                record = self.check(rid, "satisfied", case)
                self.assertNotIn(("consummation_date", f"needed to test {rid}"),
                                 [(m["field"], m["reason"]) for m in record["missing_facts"]])
        self.check("ATR-DTI-AGREEMENT", "review_required", make(consummation_date="2025-12-31", dti__value=36,
                                                                determination__date="2025-12-01"))

    def test_credit_history(self):
        rid = "ATR-CONSIDER-CREDIT-HISTORY"
        self.check(rid, "satisfied", good_case())
        self.check(rid, "not_satisfied", make(credit_history_considered=False))
        self.check(rid, "unable_to_determine", make(credit_history_considered=DROP))

    def test_verify_income(self):
        rid = "ATR-VERIFY-INCOME"
        self.check(rid, "satisfied", good_case())
        self.check(rid, "not_satisfied", make(income_items=[{"id": "i", "record_type": "stated"}]))
        self.check(rid, "not_satisfied",
                   make(income_items=[{"id": "i", "record_type": "other_record", "record_prepared_by": "consumer",
                                       "record_reviewed_by": "none"}]))
        with self.assertRaises(EvaluatorValidationError):  # The schema holds the closed list of record types.
            evaluate_atr(make(income_items=[{"id": "i", "record_type": "letter", "record_prepared_by": "consumer"}]))
        self.check(rid, "unable_to_determine", make(income_items=[{"id": "i"}]))
        self.check(rid, "unable_to_determine", make(income_items=DROP))

    def test_records_that_the_text_counts_as_third_party_records(self):
        def income(kind, preparer, item="income"):
            return make(income_items=[{"id": "i", "kind": item, "record_type": kind, "record_prepared_by": preparer,
                                       "record_reviewed_by": "none"}])

        self.check("ATR-VERIFY-INCOME", "satisfied", income("filed_tax_return", "consumer"))
        self.check("ATR-VERIFY-INCOME", "satisfied", income("creditor_account_record", "creditor"))
        self.check("ATR-VERIFY-INCOME", "satisfied", income("creditor_employee_record", "creditor"))
        self.check("ATR-VERIFY-INCOME", "not_satisfied", income("creditor_employee_record", "creditor", "asset"))
        self.check("ATR-VERIFY-EMPLOYMENT", "satisfied", make(employment_verification={
            "method": "third_party_record", "record_type": "creditor_employee_record", "record_prepared_by": "creditor"}))
        debt = {"id": "d", "stated_on_application": True, "record_type": "creditor_account_record",
                "record_prepared_by": "creditor"}
        self.check("ATR-VERIFY-DEBTS", "satisfied", make(debts=[debt], relies_on_credit_report=False))

    def test_reviewed_record_is_a_third_party_record(self):
        """Probe P6: a record that the consumer prepared and a third-party accountant reviewed (1026.43(b)(13)(i))."""
        def income(**record):
            return make(income_items=[{"id": "i", "kind": "income", "record_type": "other_record", **record}])

        self.check("ATR-VERIFY-INCOME", "satisfied", income(record_prepared_by="consumer", record_reviewed_by="third_party"))
        self.check("ATR-VERIFY-INCOME", "satisfied",
                   income(record_prepared_by="mortgage_broker_agent", record_reviewed_by="third_party"))
        self.check("ATR-VERIFY-EMPLOYMENT", "satisfied", make(employment_verification={
            "method": "third_party_record", "record_type": "other_record", "record_prepared_by": "consumer",
            "record_reviewed_by": "third_party"}))
        debt = {"id": "d", "stated_on_application": True, "record_type": "other_record",
                "record_prepared_by": "consumer", "record_reviewed_by": "third_party"}
        self.check("ATR-VERIFY-DEBTS", "satisfied", make(debts=[debt], relies_on_credit_report=False))

    def test_record_with_no_third_party_reviewer_is_not_a_third_party_record(self):
        def income(**record):
            return make(income_items=[{"id": "i", "kind": "income", "record_type": "other_record", **record}])

        for reviewer in ("none", "consumer", "creditor_agent", "mortgage_broker_agent"):
            self.check("ATR-VERIFY-INCOME", "not_satisfied",
                       income(record_prepared_by="consumer", record_reviewed_by=reviewer))
        self.check("ATR-VERIFY-INCOME", "unable_to_determine", income(record_prepared_by="consumer"))
        debt = {"id": "d", "stated_on_application": True, "record_type": "other_record",
                "record_prepared_by": "creditor", "record_reviewed_by": "none"}
        self.check("ATR-VERIFY-DEBTS", "not_satisfied", make(debts=[debt], relies_on_credit_report=False))

    def test_filed_tax_return_that_the_consumer_prepared_is_a_third_party_record(self):
        """Probe Q4: (b)(13)(ii) counts a filed tax return. A word outside the closed list is a missing fact."""
        def income(kind):
            return make(income_items=[{"id": "i", "kind": "income", "record_type": kind,
                                       "record_prepared_by": "consumer", "record_reviewed_by": "none"}])

        self.check("ATR-VERIFY-INCOME", "satisfied", income("filed_tax_return"))
        with self.assertRaises(EvaluatorValidationError):
            evaluate_atr(income("tax_return"))

    def test_verify_obligations(self):
        rid = "ATR-VERIFY-OBLIGATIONS"

        def tax(**record):
            return make(mortgage_related_obligations=[{"kind": "property_tax", "monthly_amount": 300, "included_amount": 300, **record}])

        self.check(rid, "satisfied", good_case())
        self.check(rid, "satisfied", tax(record_type="other_record", record_prepared_by="consumer", record_reviewed_by="third_party"))
        self.check(rid, "not_satisfied", tax(record_type="stated"))
        self.check(rid, "not_satisfied", tax(record_type="none"))
        self.check(rid, "not_satisfied", tax(record_type="other_record", record_prepared_by="creditor", record_reviewed_by="none"))
        self.check(rid, "unable_to_determine", tax())
        self.check(rid, "unable_to_determine", tax(record_type="other_record"))
        with self.assertRaises(EvaluatorValidationError):  # The schema holds the closed list of record types.
            evaluate_atr(tax(record_type="unlisted_record"))
        self.check(rid, "unable_to_determine", make(mortgage_related_obligations=[]))
        self.check(rid, "unable_to_determine", make(mortgage_related_obligations=DROP))

    def test_verify_simultaneous_loan(self):
        rid = "ATR-VERIFY-SIMULTANEOUS-LOAN"

        def loan(**record):
            return make(simultaneous_loan={"known": True, **record})

        self.check(rid, "does_not_apply", good_case())
        self.check(rid, "satisfied", loan(record_type="other_record", record_prepared_by="third_party"))
        self.check(rid, "satisfied", loan(record_type="other_record", record_prepared_by="creditor", record_reviewed_by="third_party"))
        self.check(rid, "not_satisfied", loan(record_type="stated"))
        self.check(rid, "not_satisfied", loan(record_type="other_record", record_prepared_by="creditor", record_reviewed_by="none"))
        self.check(rid, "unable_to_determine", loan())
        with self.assertRaises(EvaluatorValidationError):
            evaluate_atr(loan(record_type="unlisted_record"))
        self.check(rid, "unable_to_determine", make(simultaneous_loan={}))

    def test_verify_credit_history(self):
        rid = "ATR-VERIFY-CREDIT-HISTORY"
        self.check(rid, "satisfied", good_case())
        self.check(rid, "satisfied", make(credit_history_record={
            "record_type": "other_record", "record_prepared_by": "consumer", "record_reviewed_by": "third_party"}))
        self.check(rid, "not_satisfied", make(credit_history_record={"record_type": "stated"}))
        self.check(rid, "not_satisfied", make(credit_history_record={
            "record_type": "other_record", "record_prepared_by": "creditor", "record_reviewed_by": "none"}))
        self.check(rid, "unable_to_determine", make(credit_history_record={"record_type": "other_record"}))
        with self.assertRaises(EvaluatorValidationError):
            evaluate_atr(make(credit_history_record={"record_type": "unlisted_record"}))
        self.check(rid, "unable_to_determine", make(credit_history_record={}))
        self.check(rid, "unable_to_determine", make(credit_history_record=DROP))

    def test_verify_employment(self):
        rid = "ATR-VERIFY-EMPLOYMENT"
        self.check(rid, "satisfied", good_case())
        self.check(rid, "satisfied", make(employment_verification={"method": "third_party_record",
                                                                  "record_prepared_by": "third_party"}))
        self.check(rid, "not_satisfied", make(employment_verification={"method": "none"}))
        self.check(rid, "not_satisfied", make(employment_verification__creditor_prepared_record=False))
        self.check(rid, "unable_to_determine", make(employment_verification=DROP))
        self.check(rid, "does_not_apply", make(relies_on_employment_income=False))

    def test_verify_debts(self):
        rid = "ATR-VERIFY-DEBTS"
        stated_only = {"id": "d2", "stated_on_application": True, "shown_on_credit_report": False, "record_type": "none"}
        self.check(rid, "satisfied", good_case())
        self.check(rid, "satisfied", make(debts=[stated_only]))
        self.check(rid, "not_satisfied", make(debts=[stated_only], relies_on_credit_report=False))
        self.check(rid, "unable_to_determine", make(debts=DROP))
        self.check(rid, "unable_to_determine", make(debts=[{"id": "d3"}]))

    def test_verify_debts_alimony_and_child_support(self):
        rid = "ATR-VERIFY-DEBTS"
        for kind in ("alimony", "child_support"):
            item = {"id": "d4", "kind": kind, "stated_on_application": True, "shown_on_credit_report": False}
            self.check(rid, "satisfied", make(debts=[{**item, "record_type": "other_record", "record_prepared_by": "third_party"}]))
            self.check(rid, "not_satisfied", make(debts=[{**item, "record_type": "stated"}], relies_on_credit_report=False))
            self.check(rid, "unable_to_determine", make(debts=[item], relies_on_credit_report=False))


class QualifiedMortgageTests(_Base):
    def gate(self, rid):
        self.check(rid, "does_not_apply", make(qm_designation="none"))
        self.check(rid, "review_required", make(qm_designation="small_creditor"))
        self.check(rid, "unable_to_determine", make(qm_designation=DROP))

    def test_payments(self):
        rid = "ATR-QM-PAYMENTS"
        self.gate(rid)
        self.check(rid, "satisfied", good_case())
        self.check(rid, "not_satisfied", make(balloon_payment=True))

    def test_term(self):
        rid = "ATR-QM-TERM"
        self.gate(rid)
        self.check(rid, "satisfied", good_case())
        self.check(rid, "not_satisfied", make(loan_term_months=361))

    def test_points_and_fees_tiers(self):
        rid = "ATR-QM-POINTS-FEES"
        self.gate(rid)
        self.check(rid, "satisfied", good_case())
        self.check(rid, "not_satisfied", make(total_points_and_fees=8851))
        tiers = ((140000, 100000, 3000), (137958, 100000, 3000), (137957, 100000, 4139), (100000, 18000, 4139),
                 (82775, 18000, 4139), (82774, 18000, 900), (30000, 18000, 900), (27592, 18000, 900),
                 (27591, 18000, 1380), (20000, 18000, 1380), (17245, 18000, 1380), (17244, 18000, 1440))
        for loan, total, limit in tiers:
            with self.subTest(loan=loan):
                case = make(loan_amount=loan, total_loan_amount=total, total_points_and_fees=limit)
                self.check(rid, "satisfied", case)
                self.check(rid, "not_satisfied", make(case, total_points_and_fees=limit + 1))

    def test_points_and_fees_probes(self):
        rid = "ATR-QM-POINTS-FEES"
        # R1 and R2: the 5 percent and 8 percent tiers of 2026.
        self.check(rid, "not_satisfied", make(loan_amount=60000, total_loan_amount=58000, total_points_and_fees=2950))
        self.check(rid, "not_satisfied", make(loan_amount=12500, total_loan_amount=12000, total_points_and_fees=990))
        # P5a and P5b: the dollar limit of 2026 is 4139.
        self.check(rid, "satisfied", make(loan_amount=120000, total_loan_amount=118000, total_points_and_fees=4000))
        self.check(rid, "satisfied", make(loan_amount=90000, total_loan_amount=88000, total_points_and_fees=3500))

    def test_amounts_for_each_year(self):
        rid = "ATR-QM-POINTS-FEES"
        # Each year: a loan in the low dollar tier. The limit is the low dollar limit of the year.
        for date, loan, limit in (("2024-05-01", 20000, 1305), ("2025-06-15", 20000, 1348),
                                  ("2026-06-15", 20000, 1380), ("2027-06-15", 20000, 1432)):
            with self.subTest(date=date):
                case = make(consummation_date=date, loan_amount=loan, total_loan_amount=18000, total_points_and_fees=limit)
                self.check(rid, "satisfied", case)
                self.check(rid, "not_satisfied", make(case, total_points_and_fees=limit + 1))
        # 2024: loan 100000 is in the dollar tier (78277 to 130460). 2027: 143215 is the 3 percent tier.
        self.check(rid, "satisfied", make(consummation_date="2024-05-01", loan_amount=100000, total_loan_amount=98000,
                                          total_points_and_fees=3914))
        self.check(rid, "not_satisfied", make(consummation_date="2024-05-01", loan_amount=100000, total_loan_amount=98000,
                                              total_points_and_fees=3915))
        self.check(rid, "satisfied", make(consummation_date="2027-06-15", loan_amount=143215, total_loan_amount=140000,
                                          total_points_and_fees=4200))
        self.check(rid, "not_satisfied", make(consummation_date="2027-06-15", loan_amount=143214, total_loan_amount=140000,
                                              total_points_and_fees=4297))

    def test_no_amounts_outside_the_years(self):
        for date in ("2023-12-31", "2028-01-01"):
            with self.subTest(date=date):
                for rid in ("ATR-QM-POINTS-FEES", "ATR-QM-PRICE"):
                    record = self.check(rid, "unable_to_determine", make(consummation_date=date))
                    fields = [m["field"] for m in record["missing_facts"]]
                    self.assertIn("pack_amounts_for_consummation_date", fields)
                    self.assertNotIn("consummation_date", fields)

    def test_underwriting(self):
        rid = "ATR-QM-UNDERWRITING"
        self.gate(rid)
        self.check(rid, "satisfied", good_case())
        self.check(rid, "not_satisfied", make(underwriting__maximum_rate_first_five_years=8.5))
        self.check(rid, "unable_to_determine", make(underwriting=DROP))

    def test_price(self):
        rid = "ATR-QM-PRICE"
        self.gate(rid)
        self.check(rid, "satisfied", good_case())
        self.check(rid, "not_satisfied", make(apr=8.65))
        self.check(rid, "not_satisfied", make(rate_can_change_in_first_five_years=True, apr_at_maximum_rate=9.0))
        self.check(rid, "unable_to_determine", make(rate_can_change_in_first_five_years=True))
        # The APOR is 6.4. A loan of 100000 is in the middle tier of 2026 (82775 to 137957): the limit is 3.5.
        middle = make(loan_amount=100000, total_loan_amount=100000, total_points_and_fees=1000)
        self.check(rid, "satisfied", make(middle, apr=9.89))
        self.check(rid, "not_satisfied", make(middle, apr=9.9))
        self.check(rid, "satisfied", make(middle, apr=12.89, manufactured_home=True))
        self.check(rid, "unable_to_determine", make(middle, apr=10.4, manufactured_home=DROP))
        self.check(rid, "not_satisfied", make(middle, apr=9.9, lien_position="subordinate"))
        # A loan of 80000 is below 82775: the limit is 6.5, so a spread of 3.5 and of 4.0 is satisfied (P5d).
        small = make(loan_amount=80000, total_loan_amount=80000, total_points_and_fees=1000)
        self.check(rid, "satisfied", make(small, apr=9.9))
        self.check(rid, "satisfied", make(small, apr=10.4))
        self.check(rid, "satisfied", make(small, apr=12.89))
        self.check(rid, "not_satisfied", make(small, apr=12.9))
        # A subordinate lien below the lower tier: the limit is 6.5.
        self.check(rid, "satisfied", make(small, apr=12.89, lien_position="subordinate"))
        self.check(rid, "not_satisfied", make(small, apr=12.9, lien_position="subordinate"))
        # The loan equal to a tier amount (2026) takes the tier above it.
        self.check(rid, "not_satisfied", make(loan_amount=137958, total_loan_amount=137958, apr=8.65))
        self.check(rid, "satisfied", make(loan_amount=137957, total_loan_amount=137957, apr=8.65))
        self.check(rid, "not_satisfied", make(loan_amount=82775, total_loan_amount=82775, apr=9.9))
        self.check(rid, "satisfied", make(loan_amount=82774, total_loan_amount=82774, apr=9.9))
        # A manufactured home at the high tier amount.
        high = make(loan_amount=137958, total_loan_amount=137958, manufactured_home=True)
        self.check(rid, "satisfied", make(high, apr=8.64))
        self.check(rid, "not_satisfied", make(high, apr=8.65))
        self.check(rid, "not_satisfied", make(small, apr=9.9, lien_position="subordinate", loan_amount=82775))

    def test_price_probes_and_years(self):
        rid = "ATR-QM-PRICE"
        # P5c: loan 120000, spread 2.5 (APR 8.9), first lien, 2026: the tier limit is 3.5.
        self.check(rid, "satisfied", make(loan_amount=120000, total_loan_amount=120000, apr=8.9))
        # The 2.25 tier starts at 137958 in 2026, 130461 in 2024, 134841 in 2025 and 143215 in 2027.
        for date, loan in (("2024-05-01", 130461), ("2025-06-15", 134841), ("2026-06-15", 137958), ("2027-06-15", 143215)):
            with self.subTest(date=date):
                case = make(consummation_date=date, loan_amount=loan, total_loan_amount=loan)
                self.check(rid, "not_satisfied", make(case, apr=8.65))
                self.check(rid, "satisfied", make(case, apr=8.64))
                below = make(case, loan_amount=loan - 1, total_loan_amount=loan - 1, apr=8.65)
                self.check(rid, "satisfied", below)

    def test_pace(self):
        rid = "ATR-QM-PACE"
        self.check(rid, "does_not_apply", good_case())
        self.check(rid, "satisfied", make(pace_transaction=True, qm_designation="none"))
        self.check(rid, "not_satisfied", make(pace_transaction=True))
        self.check(rid, "unable_to_determine", make(pace_transaction=DROP))
        # P8: (i)(2) does not list (e)(4); it lists (e)(7).
        self.check(rid, "review_required", make(pace_transaction=True, qm_designation="agency"))
        self.check(rid, "not_satisfied", make(pace_transaction=True, qm_designation="seasoned"))
        self.check(rid, "not_satisfied", make(pace_transaction=True, qm_designation="small_creditor"))


class PrepaymentTests(_Base):
    def test_permitted(self):
        rid = "ATR-PREPAY-PERMITTED"
        self.check(rid, "does_not_apply", good_case())
        self.check(rid, "satisfied", penalty_case())
        self.check(rid, "not_satisfied", make(penalty_case(), apr_can_increase=True))
        self.check(rid, "not_satisfied", make(penalty_case(), repayment_exemption="reverse_mortgage"))
        self.check(rid, "not_satisfied", make(penalty_case(), credit_history_considered=True, loan_term_months=480))
        self.check(rid, "review_required", make(penalty_case(), qm_designation="agency"))
        self.check(rid, "review_required", make(penalty_case(), qm_designation="small_creditor"))
        self.check(rid, "not_satisfied", make(penalty_case(), qm_designation="seasoned"))
        self.check(rid, "unable_to_determine", make(penalty_case(), higher_priced_mortgage_loan=DROP))
        self.check(rid, "not_satisfied", make(penalty_case(), higher_priced_mortgage_loan=True))
        self.check(rid, "not_satisfied", make(penalty_case(), qm_designation="none"))
        # Each of the five income and debt results must be satisfied.
        for name, change in (("income", {"income_or_assets_considered": False}), ("debts", {"debts_considered": False}),
                             ("dti", {"dti": {"measure": "none"}}),
                             ("verify income", {"income_items": [{"id": "i", "record_type": "stated"}]}),
                             ("verify debts", {"debts": [{"id": "d2", "stated_on_application": True, "shown_on_credit_report": False,
                                                          "record_type": "none"}], "relies_on_credit_report": False})):
            with self.subTest(name):
                self.check(rid, "not_satisfied", make(penalty_case(), **change))

    def test_penalty_needs_the_other_law_fact(self):
        # P16: the evaluator reads the fact and does not decide the other law.
        rid = "ATR-PREPAY-PERMITTED"
        self.check(rid, "not_satisfied", penalty_case(permitted_by_other_law=False))
        record = self.check(rid, "unable_to_determine", make(penalty_case(), prepayment_penalty__permitted_by_other_law=DROP))
        self.assertIn("prepayment_penalty.permitted_by_other_law", [m["field"] for m in record["missing_facts"]])
        # A recorded failure wins over a missing fact.
        self.check(rid, "not_satisfied", make(penalty_case(), prepayment_penalty__permitted_by_other_law=DROP, apr_can_increase=True))

    def test_no_consummation_date_gives_review_required(self):
        # P9: paragraph (g)(6) says that paragraph (g) is not violated by a loan that is not consummated.
        record = self.check("ATR-PREPAY-PERMITTED", "review_required",
                            make(penalty_case(), qm_designation="none", consummation_date=DROP))
        self.assertEqual(record["compliance_result"], "Potential Issue")
        self.check("ATR-PREPAY-PERMITTED", "review_required", make(penalty_case(permitted_by_other_law=False), consummation_date=DROP))
        self.check("ATR-PREPAY-LIMITS", "review_required", make(penalty_case(period_months=37), consummation_date=DROP))
        self.check("ATR-PREPAY-ALTERNATIVE", "review_required",
                   make(penalty_case(alternative={"offered": False}), consummation_date=DROP))
        # With a consummation date the same facts stay not_satisfied.
        self.check("ATR-PREPAY-PERMITTED", "not_satisfied", make(penalty_case(), qm_designation="none"))

    def test_limits(self):
        rid = "ATR-PREPAY-LIMITS"
        self.check(rid, "does_not_apply", good_case())
        self.check(rid, "satisfied", penalty_case())
        self.check(rid, "not_satisfied", penalty_case(period_months=37))
        self.check(rid, "not_satisfied", penalty_case(max_percent_year_3=1.5))
        self.check(rid, "unable_to_determine", make(penalty_case(), prepayment_penalty__max_percent_year_2=DROP))
        self.check(rid, "unable_to_determine", make(prepayment_penalty={}))
        # Year 2: 2 percent is the limit, 2.01 is over it.
        self.check(rid, "satisfied", penalty_case(max_percent_year_2=2))
        self.check(rid, "not_satisfied", penalty_case(max_percent_year_2=2.01))
        # A period of 12 months needs no value for the years 2 and 3.
        short = make(penalty_case(period_months=12), prepayment_penalty__max_percent_year_2=DROP,
                     prepayment_penalty__max_percent_year_3=DROP)
        self.check(rid, "satisfied", short)

    def test_alternative(self):
        rid = "ATR-PREPAY-ALTERNATIVE"
        self.check(rid, "does_not_apply", good_case())
        self.check(rid, "satisfied", penalty_case())
        self.check(rid, "not_satisfied", penalty_case(alternative={"offered": False}))
        self.check(rid, "not_satisfied", make(penalty_case(), prepayment_penalty__alternative__loan_term_months=180))
        self.check(rid, "unable_to_determine", penalty_case(alternative={"offered": True}))

    def test_broker(self):
        rid = "ATR-PREPAY-BROKER"
        broker = {"offered_through_mortgage_broker": True, "broker_given_alternative": True,
                  "broker_agreement_to_present_alternative": True}
        self.check(rid, "does_not_apply", good_case())
        self.check(rid, "does_not_apply", penalty_case(offered_through_mortgage_broker=False))
        self.check(rid, "satisfied", penalty_case(**broker))
        self.check(rid, "not_satisfied", penalty_case(**{**broker, "broker_given_alternative": False}))
        self.check(rid, "not_satisfied", penalty_case(**{**broker, "broker_agreement_to_present_alternative": False}))
        self.check(rid, "unable_to_determine", penalty_case())
        self.check(rid, "unable_to_determine", make(penalty_case(**broker), prepayment_penalty__broker_given_alternative=DROP))
        self.check(rid, "unable_to_determine",
                   make(penalty_case(**broker), prepayment_penalty__broker_agreement_to_present_alternative=DROP))
        self.check(rid, "unable_to_determine", make(penalty_case(**broker), prepayment_penalty__has_penalty=DROP))
        # A recorded failure wins over a missing fact.
        self.check(rid, "not_satisfied", make(penalty_case(**{**broker, "broker_given_alternative": False}),
                                              prepayment_penalty__broker_agreement_to_present_alternative=DROP))
        self.check(rid, "review_required", make(penalty_case(**{**broker, "broker_given_alternative": False}), consummation_date=DROP))

    def test_originator(self):
        rid = "ATR-PREPAY-ORIGINATOR"
        table = {"table_funded_for_assignee": True, "assignee_alternative_presented": True}
        self.check(rid, "does_not_apply", good_case())
        self.check(rid, "does_not_apply", penalty_case(table_funded_for_assignee=False))
        self.check(rid, "satisfied", penalty_case(**table))
        self.check(rid, "not_satisfied", penalty_case(**{**table, "assignee_alternative_presented": False}))
        self.check(rid, "unable_to_determine", penalty_case())
        self.check(rid, "unable_to_determine", make(penalty_case(**table), prepayment_penalty__assignee_alternative_presented=DROP))
        self.check(rid, "unable_to_determine", make(penalty_case(**table), prepayment_penalty__has_penalty=DROP))
        self.check(rid, "review_required",
                   make(penalty_case(**{**table, "assignee_alternative_presented": False}), consummation_date=DROP))


if __name__ == "__main__":
    unittest.main()

class ATRContinuityTests(unittest.TestCase):
    def test_2027_term_grace_and_explicit_demo_apor(self):
        from compliance_mcp.atr.continuity import evaluate_portfolio_term_snapshot, select_small_creditor_asset, select_demo_apor
        term = {'event_date':'2027-03-03', 'term_months':360, 'term_verified':True, 'portfolio_qm_documented':True}
        self.assertEqual(evaluate_portfolio_term_snapshot(term)['term_comparison'], 'within_limit')
        term['term_months'] = 361
        self.assertEqual(evaluate_portfolio_term_snapshot(term)['term_comparison'], 'over_limit')
        self.assertIsNone(select_small_creditor_asset('2027-03-03'))
        self.assertEqual(select_small_creditor_asset('2027-12-01', '2027-03-31')['value'], '2785000000')
        self.assertEqual(select_small_creditor_asset('2027-12-01', '2027-04-01')['value'], '2885000000')
        product = 'ref-apor-fixed-30-year'
        self.assertIsNone(select_demo_apor('2027-03-03', product))
        self.assertIsNone(select_demo_apor('2027-03-03', 'ref-apor-fixed-15-year', demo_evidence=True))
        self.assertIsNone(select_demo_apor('2028-01-01', product, demo_evidence=True))
        self.assertEqual(select_demo_apor('2027-03-03', product, demo_evidence=True)['rate'], '7.280')

    def test_2027_published_qm_tier_and_cent_boundary(self):
        from compliance_mcp.atr.continuity import evaluate_fee_arithmetic
        e = {'consummation_date':'2027-03-03','loan_amount':'100000','points_fees':'4296'}
        self.assertEqual(evaluate_fee_arithmetic(e)['fee_arithmetic'], 'within_limit')
        e['points_fees'] = '4296.01'
        self.assertEqual(evaluate_fee_arithmetic(e)['fee_arithmetic'], 'over_limit')
        e['consummation_date'] = '2028-03-03'
        self.assertEqual(evaluate_fee_arithmetic(e)['fee_arithmetic'], 'unable_to_determine')

    def test_demo_benchmark_drives_spread_without_creating_qm_decision(self):
        from compliance_mcp.atr.continuity import evaluate_demo_small_creditor_spread, select_atr_rule_settings
        product = 'ref-apor-fixed-30-year'
        selected = select_atr_rule_settings('2027-03-03')
        self.assertEqual(selected['atr.qm.small_creditor.transfer_count']['value'], '2000')
        self.assertEqual(evaluate_demo_small_creditor_spread('2027-03-03', product, '10.78', demo_evidence=True, apr_verified=True)['comparison'], 'at_or_above')
        self.assertEqual(evaluate_demo_small_creditor_spread('2027-03-03', product, '10.77', demo_evidence=True, apr_verified=True)['comparison'], 'below')
        self.assertEqual(evaluate_demo_small_creditor_spread('2027-03-03', product, '10.78', apr_verified=True)['reason'], 'evidence_gap')
        self.assertEqual(evaluate_demo_small_creditor_spread('2027-03-03', 'ref-apor-fixed-15-year', '10.78', demo_evidence=True, apr_verified=True)['reason'], 'evidence_gap')

    def test_asset_comparison_requires_application_and_correct_reporting_year(self):
        from compliance_mcp.atr.continuity import evaluate_small_creditor_assets
        e = {'consummation_date':'2027-12-01', 'application_date':'2027-03-31', 'assets_as_of':'2025-12-31',
             'assets':'2784999999.99', 'verified':True, 'source_ref':'ref-assets'}
        self.assertEqual(evaluate_small_creditor_assets(e)['comparison'], 'within_limit')
        e['assets'] = '2785000000'
        self.assertEqual(evaluate_small_creditor_assets(e)['comparison'], 'at_or_above_limit')
        e.update(application_date='2027-04-01', assets_as_of='2026-12-31', assets='2884999999.99')
        self.assertEqual(evaluate_small_creditor_assets(e)['comparison'], 'within_limit')
        e['assets'] = '2885000000'
        self.assertEqual(evaluate_small_creditor_assets(e)['comparison'], 'at_or_above_limit')
        e['assets_as_of'] = '2025-12-31'
        self.assertEqual(evaluate_small_creditor_assets(e)['comparison'], 'review')
        e.pop('application_date')
        self.assertEqual(evaluate_small_creditor_assets(e)['comparison'], 'review')

    def test_current_native_path_preserves_financial_evidence_gap(self):
        from compliance_mcp.atr.continuity import review_atr_current
        result = review_atr_current(good_case())
        self.assertEqual(result['d17_evidence']['reason'], 'evidence_gap')
        self.assertEqual(result['asset_evidence']['reason'], 'evidence_gap')
        self.assertIn('rule_results', result['historical_native_decision'])

    def test_d17_reconciliation_policy_is_dated_separately_from_reference(self):
        from compliance_common.rdd_continuity import select_setting_with_continuity
        from compliance_mcp.atr.current import evaluate_d17_evidence, ROOT
        from test_atr_current_reader import case as evidence_case
        data = evidence_case()
        self.assertEqual(evaluate_d17_evidence(data)['reconciliation'], 'met')
        self.assertEqual(select_setting_with_continuity(ROOT, 'reference.atr.native_dti_agreement_tolerance_points', '2027-03-01')['value'], '0.05')
        data['event_date'] = '2027-03-01'
        self.assertIsNone(evaluate_d17_evidence(data))
