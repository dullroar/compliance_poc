import asyncio
import hashlib
import unittest
from decimal import Decimal
from fnmatch import fnmatchcase
from pathlib import Path

import yaml

from compliance_common.mcp_client import call_tool
from compliance_common.templates.catalog import resolve_field
from compliance_common.pack import EvaluatorValidationError
from compliance_mcp.hpml import evaluate_hpml, validate_hpml_decision_record, validate_hpml_rule_pack
from compliance_mcp.hpml.rules import _FLIP_CONDITIONS
from compliance_mcp.hpml.server import server as hpml_server

_CRITERIA = ("refinance_credit_risk_criterion_met", "refinance_payment_criterion_met", "refinance_proceeds_criterion_met")
REF = {"table_date": "2026-05-28", "product": "30-year fixed", "source": "FFIEC APOR table"}


def case(**changes):
    value = dict(rate_set_date="2026-06-01", consumer_purpose=True, closed_end=True, secured_by_principal_dwelling=True,
                 lien_position="first", principal_obligation=400000, apr=7.25, apor=5.75, apor_reference=REF,
                 escrow_established_before_consummation=True, appraisal_requirements_met=True,
                 application_date="2026-05-01", consummation_date="2026-07-01",
                 creditor_open_days=["mon", "tue", "wed", "thu", "fri"],
                 second_appraisal={"finances_acquisition": True, "seller_acquisition_date": "2020-03-02",
                                   "seller_acquisition_price": 300000, "consumer_agreement_date": "2026-04-20",
                                   "consumer_agreement_price": 450000, "prior_sale_source_documents": True},
                 appraisal_disclosure={"provided": True, "date": "2026-05-04", "in_writing": True, "business_days": 1},
                 appraisal_copy={"appraisal_performed": True, "copies": [copy_record()]})
    value.update(changes)
    if value["creditor_open_days"] is None:  # None removes the open days
        del value["creditor_open_days"]
    return value


def copy_record(**changes):
    value = {"provided": True, "date": "2026-06-22", "delivery_basis": "actual_receipt",
             "business_days_before_consummation": 7, "consumer_charged": False}
    value.update(changes)
    return {k: v for k, v in value.items() if v is not None}


def two_appraisals(first=None, second=None):
    """Two appraisals that meet 1026.35(c)(4); `first` and `second` change one of them (None removes a fact)."""
    items = [{"date": "2026-06-10", "appraiser": "appraiser-a", "written": True, "requirements_met": True,
              "price_analysis_included": True, "consumer_charged": True},
             {"date": "2026-06-11", "appraiser": "appraiser-b", "written": True, "requirements_met": True,
              "price_analysis_included": False, "consumer_charged": False}]
    return [{k: v for k, v in {**item, **(changes or {})}.items() if v is not None}
            for item, changes in zip(items, (first, second))]


def flip(**changes):
    """A purchase 61 days after the seller acquired the property, at a price that is 20 percent higher."""
    value = {"finances_acquisition": True, "seller_acquisition_date": "2026-02-18", "seller_acquisition_price": 300000,
             "consumer_agreement_date": "2026-04-20", "consumer_agreement_price": 360000, "appraisals": two_appraisals()}
    value.update(changes)
    return {k: v for k, v in value.items() if v is not None}


def outcomes(result):
    return {r["rule_id"]: r["outcome"] for r in result["rule_results"]}


def outcome_of(rule_id, **changes):
    return outcomes(evaluate_hpml(case(**changes)))[rule_id]


def missing_fields(result):
    return {m["field"] for m in result["missing_facts"]}


class HPMLCoverageTests(unittest.TestCase):
    def classify(self, **changes):
        return evaluate_hpml(case(**changes))["final_classification"]

    def test_first_lien_conforming_boundary(self):
        self.assertEqual(self.classify(apr=7.24), "Not HPML")   # 1.49
        self.assertEqual(self.classify(apr=7.25), "HPML")       # exactly 1.50 ("or more")
        self.assertEqual(self.classify(apr=7.26), "HPML")

    def test_decimal_arithmetic_has_no_float_error(self):
        # 0.1 + 0.2 style traps: 5.65 + 1.5 must equal 7.15 exactly.
        self.assertEqual(self.classify(apor=5.65, apr=7.15), "HPML")

    def test_first_lien_above_freddie_limit_needs_2_5(self):
        jumbo = dict(principal_obligation=900000, applicable_conforming_limit=832750, conforming_limit_source="FHFA 2026")
        self.assertEqual(self.classify(apr=7.74, **jumbo), "Not HPML")  # 1.99
        self.assertEqual(self.classify(apr=8.24, **jumbo), "Not HPML")  # 2.49
        self.assertEqual(self.classify(apr=8.25, **jumbo), "HPML")      # 2.50

    def test_amount_over_pinned_baseline_without_limit_is_unable_to_determine(self):
        result = evaluate_hpml(case(principal_obligation=900000))
        self.assertEqual(result["final_classification"], "Unable To Determine")
        self.assertEqual(result["missing_facts"][0]["field"], "applicable_conforming_limit")

    def test_amount_at_pinned_baseline_is_conforming_without_supplied_limit(self):
        result = evaluate_hpml(case(principal_obligation=832750, apr=7.25))
        self.assertEqual(result["hpml_evaluation"]["conforming_limit_source"], "pinned_baseline")
        self.assertEqual(result["final_classification"], "HPML")

    def test_subordinate_lien_needs_3_5(self):
        self.assertEqual(self.classify(lien_position="subordinate", apr=9.24), "Not HPML")  # 3.49
        self.assertEqual(self.classify(lien_position="subordinate", apr=9.25), "HPML")      # 3.50

    def test_out_of_scope_transactions_are_not_covered(self):
        for field in ("consumer_purpose", "closed_end", "secured_by_principal_dwelling"):
            with self.subTest(field=field):
                result = evaluate_hpml(case(**{field: False}))
                self.assertEqual(result["final_classification"], "Not Covered")
                self.assertEqual(result["compliance_result"], "Not Applicable")

    def test_missing_or_unsupported_inputs_never_guess(self):
        for label, changes in {"no apor": {"apor": None}, "rate set before pack window": {"rate_set_date": "2013-12-01"}}.items():
            with self.subTest(label):
                value = case(**changes)
                value = {k: v for k, v in value.items() if v is not None}
                result = evaluate_hpml(value)
                self.assertEqual(result["final_classification"], "Unable To Determine")
                self.assertEqual(result["compliance_result"], "Unable To Determine")
                self.assertTrue(result["missing_facts"])

    def test_non_hpml_has_no_obligations(self):
        result = evaluate_hpml(case(apr=6.0))
        self.assertEqual(set(outcomes(result)), {"HPML-SCOPE", "HPML-SPREAD"})
        self.assertEqual(result["compliance_result"], "Not Applicable")


class HPMLObligationTests(unittest.TestCase):
    def test_satisfied_obligations_are_compliant(self):
        result = evaluate_hpml(case())
        self.assertEqual((outcomes(result)["HPML-ESCROW"], outcomes(result)["HPML-APPRAISAL"]), ("satisfied", "satisfied"))
        self.assertEqual(result["compliance_result"], "Compliant")

    def test_missing_escrow_is_non_compliant(self):
        result = evaluate_hpml(case(escrow_established_before_consummation=False))
        self.assertEqual(outcomes(result)["HPML-ESCROW"], "not_satisfied")
        self.assertEqual(result["compliance_result"], "Non-Compliant")
        self.assertEqual(result["final_classification"], "HPML")

    def test_s1_recorded_failure_with_coverage_not_determined_is_a_potential_issue(self):
        # Suite convention S-1: the coverage is unable_to_determine (no conforming limit), and the escrow duty failed.
        result = evaluate_hpml(case(principal_obligation=900000, escrow_established_before_consummation=False))
        self.assertEqual(result["final_classification"], "Unable To Determine")
        self.assertEqual(outcomes(result)["HPML-SPREAD"], "unable_to_determine")
        self.assertEqual(outcomes(result)["HPML-ESCROW"], "not_satisfied")
        self.assertEqual(result["compliance_result"], "Potential Issue")
        self.assertEqual(result["determination_status"], "Unable To Determine")

    def test_s3_does_not_apply_every_failing_rule_is_regulatory(self):
        # Suite convention S-3 does not apply: the only institution_policy rule never fails.
        result = evaluate_hpml(case(escrow_established_before_consummation=False, appraisal_requirements_met=False))
        failed = [r for r in result["rule_results"] if r["outcome"] == "not_satisfied"]
        self.assertTrue(failed)
        self.assertEqual({r["basis"] for r in failed}, {"regulatory"})
        self.assertEqual(result["compliance_result"], "Non-Compliant")

    def test_unknown_obligation_facts_are_a_potential_issue(self):
        value = case()
        del value["appraisal_requirements_met"]
        result = evaluate_hpml(value)
        self.assertEqual(outcomes(result)["HPML-APPRAISAL"], "unable_to_determine")
        self.assertEqual(result["compliance_result"], "Potential Issue")

    def test_escrow_exemptions_and_subordinate_lien(self):
        for kind in ("cooperative", "initial_construction", "bridge_loan_12_months_or_less", "reverse_mortgage", "pace"):
            result = evaluate_hpml(case(escrow_exemption=kind, escrow_established_before_consummation=False))
            self.assertEqual(outcomes(result)["HPML-ESCROW"], "does_not_apply", kind)
        documented = evaluate_hpml(case(escrow_exemption_documented=True, escrow_commitment_to_nonexempt_acquirer=False,
                                        escrow_established_before_consummation=False))
        self.assertEqual(outcomes(documented)["HPML-ESCROW"], "does_not_apply")
        sub = evaluate_hpml(case(lien_position="subordinate", apr=9.25, escrow_established_before_consummation=False))
        self.assertEqual(outcomes(sub)["HPML-ESCROW"], "does_not_apply")

    def test_documented_appraisal_exemption(self):
        result = evaluate_hpml(case(appraisal_requirements_met=False, appraisal_exemption_documented=True,
                                    appraisal_exemption="qualified_mortgage"))
        for rule_id in ("HPML-APPRAISAL", "HPML-APPRAISAL-SECOND", "HPML-APPRAISAL-DISCLOSURE", "HPML-APPRAISAL-COPY"):
            self.assertEqual(outcomes(result)[rule_id], "does_not_apply", rule_id)
        self.assertEqual(result["compliance_result"], "Compliant")

    def test_appraisal_not_met_is_non_compliant(self):
        result = evaluate_hpml(case(appraisal_requirements_met=False))
        self.assertEqual(outcomes(result)["HPML-APPRAISAL"], "not_satisfied")
        self.assertEqual(result["compliance_result"], "Non-Compliant")

    def test_unnamed_exemption_does_not_remove_the_duty(self):
        result = evaluate_hpml(case(appraisal_requirements_met=False, appraisal_exemption_documented=True))
        self.assertEqual(outcomes(result)["HPML-APPRAISAL"], "unable_to_determine")
        self.assertIn("appraisal_exemption", missing_fields(result))
        self.assertEqual(outcome_of("HPML-APPRAISAL", appraisal_exemption_documented=True), "satisfied")

    def test_exemption_conditions(self):
        not_met = dict(appraisal_requirements_met=False)
        for name in ("reverse_mortgage", "bridge_loan_12_months_or_less"):
            self.assertEqual(outcome_of("HPML-APPRAISAL", appraisal_exemption=name, **not_met), "does_not_apply", name)
        criteria = dict.fromkeys(_CRITERIA, True)
        refinance = dict(appraisal_exemption="refinance", **not_met)
        self.assertEqual(outcome_of("HPML-APPRAISAL", **refinance, **criteria), "does_not_apply")
        self.assertEqual(outcome_of("HPML-APPRAISAL", lien_position="subordinate", apr=9.25, **refinance, **criteria),
                         "not_satisfied")
        for field in _CRITERIA:  # One criterion recorded as not met removes the exemption.
            self.assertEqual(outcome_of("HPML-APPRAISAL", **refinance, **{**criteria, field: False}), "not_satisfied", field)
            partial = {k: v for k, v in criteria.items() if k != field}  # One criterion not recorded.
            result = evaluate_hpml(case(**refinance, **partial))
            self.assertEqual(outcomes(result)["HPML-APPRAISAL"], "unable_to_determine", field)
            self.assertEqual(missing_fields(result), {field})
        # A recorded failure wins over a criterion that is not recorded.
        self.assertEqual(outcome_of("HPML-APPRAISAL", **refinance, refinance_payment_criterion_met=False), "not_satisfied")
        # Probe P2: a small credit amount exemption counts only up to the amount of the year of consummation.
        small = dict(appraisal_exemption="small_credit_amount", **not_met)
        self.assertEqual(outcome_of("HPML-APPRAISAL", **small), "not_satisfied")  # 400,000
        self.assertEqual(outcome_of("HPML-APPRAISAL", principal_obligation=34200, **small), "does_not_apply")
        self.assertEqual(outcome_of("HPML-APPRAISAL", principal_obligation=34201, **small), "not_satisfied")
        self.assertEqual(outcome_of("HPML-APPRAISAL", principal_obligation=33500, consummation_date="2025-12-30", **small),
                         "does_not_apply")
        self.assertEqual(outcome_of("HPML-APPRAISAL", principal_obligation=34200, consummation_date="2025-12-30", **small),
                         "not_satisfied")
        for changes, field in (({"consummation_date": "2014-12-30"}, "appraisal_exemption"), ({"consummation_date": None}, "consummation_date")):
            value = case(principal_obligation=20000, **small)
            if changes["consummation_date"] is None:
                del value["consummation_date"]
            else:
                value.update(changes)
            result = evaluate_hpml(value)
            self.assertEqual(outcomes(result)["HPML-APPRAISAL"], "unable_to_determine", changes)
            self.assertIn(field, missing_fields(result))
        # The other duties follow the same exemption state.
        self.assertEqual(outcome_of("HPML-APPRAISAL-DISCLOSURE", principal_obligation=34200, **small), "does_not_apply")
        self.assertNotEqual(outcome_of("HPML-APPRAISAL-DISCLOSURE", **small), "does_not_apply")
        self.assertEqual(outcome_of("HPML-APPRAISAL", appraisal_exemption="new_manufactured_home_and_land", **not_met),
                         "not_satisfied")
        home = dict(appraisal_exemption="manufactured_home_without_land", **not_met)
        self.assertEqual(outcome_of("HPML-APPRAISAL", manufactured_home_value_copy_timely=True, **home), "does_not_apply")
        self.assertEqual(outcome_of("HPML-APPRAISAL", manufactured_home_value_copy_timely=False, **home), "not_satisfied")
        result = evaluate_hpml(case(**home))
        self.assertEqual(outcomes(result)["HPML-APPRAISAL"], "unable_to_determine")
        self.assertIn("manufactured_home_value_copy_timely", missing_fields(result))

    def test_escrow_commitment_to_a_non_exempt_acquirer(self):
        base = dict(escrow_exemption_documented=True)
        no_account = dict(base, escrow_established_before_consummation=False)
        self.assertEqual(outcome_of("HPML-ESCROW", escrow_commitment_to_nonexempt_acquirer=False, **no_account), "does_not_apply")
        self.assertEqual(outcome_of("HPML-ESCROW", escrow_commitment_to_nonexempt_acquirer=True, **no_account), "not_satisfied")
        self.assertEqual(outcome_of("HPML-ESCROW", **base), "satisfied")
        result = evaluate_hpml(case(**no_account))
        self.assertEqual(outcomes(result)["HPML-ESCROW"], "unable_to_determine")
        self.assertIn("escrow_commitment_to_nonexempt_acquirer", missing_fields(result))


class HPMLSecondAppraisalTests(unittest.TestCase):
    def second(self, **changes):
        return outcome_of("HPML-APPRAISAL-SECOND", second_appraisal=flip(**changes))

    def test_two_appraisals_that_meet_the_conditions(self):
        self.assertEqual(self.second(), "satisfied")
        self.assertEqual(self.second(finances_acquisition=None), "satisfied")

    def test_price_and_date_conditions(self):
        one = two_appraisals()[:1]
        for days_date, price, expected in (("2026-01-20", 330000, "does_not_apply"),   # 90 days, exactly 10 percent
                                           ("2026-01-20", 330001, "not_satisfied"),    # 90 days, more than 10 percent
                                           ("2026-01-19", 360000, "does_not_apply"),   # 91 days, exactly 20 percent
                                           ("2026-01-19", 360001, "not_satisfied"),    # 91 days, more than 20 percent
                                           ("2025-10-22", 360001, "not_satisfied"),    # 180 days
                                           ("2025-10-21", 600000, "does_not_apply")):  # 181 days
            with self.subTest(days_date=days_date, price=price):
                self.assertEqual(self.second(seller_acquisition_date=days_date, consumer_agreement_price=price,
                                             prior_sale_source_documents=True, appraisals=one), expected)

    def test_prior_sale_source_documents(self):
        # 181 days and a 100 percent rise: the dates and prices show that two appraisals are not necessary.
        far = {"seller_acquisition_date": "2025-10-21", "consumer_agreement_price": 600000}
        one = two_appraisals()[:1]
        self.assertEqual(self.second(**far, prior_sale_source_documents=True, appraisals=one), "does_not_apply")
        for label, value in (("false", False), ("not recorded", None)):
            with self.subTest(label):
                result = evaluate_hpml(case(second_appraisal=flip(**far, prior_sale_source_documents=value, appraisals=one)))
                self.assertEqual(outcomes(result)["HPML-APPRAISAL-SECOND"], "unable_to_determine")
                self.assertIn("second_appraisal.prior_sale_source_documents", missing_fields(result))
                # Two appraisals that meet all conditions still satisfy the rule.
                self.assertEqual(self.second(**far, prior_sale_source_documents=value), "satisfied")

    def test_does_not_apply(self):
        self.assertEqual(self.second(finances_acquisition=False), "does_not_apply")
        self.assertEqual(self.second(exemption="relocation", appraisals=None), "does_not_apply")

    def test_a_condition_that_is_not_met(self):
        for label, items in {"same appraiser": two_appraisals(second={"appraiser": "appraiser-a"}),
                             "no analysis": two_appraisals(first={"price_analysis_included": False}),
                             "two charges": two_appraisals(second={"consumer_charged": True}),
                             "not written": two_appraisals(second={"written": False}),
                             "interior visit": two_appraisals(first={"requirements_met": False}),
                             "after consummation": two_appraisals(second={"date": "2026-07-02"}),
                             "only one": two_appraisals()[:1]}.items():
            with self.subTest(label):
                self.assertEqual(self.second(appraisals=items), "not_satisfied")
        self.assertEqual(self.second(prior_sale_undeterminable_after_diligence=True, appraisals=[]), "not_satisfied")

    def test_unrecorded_facts_are_never_compliance(self):
        self.assertEqual(self.second(appraisals=None), "unable_to_determine")
        for key in ("date", "appraiser", "written", "requirements_met"):
            with self.subTest(key):
                self.assertEqual(self.second(appraisals=two_appraisals(second={key: None})), "unable_to_determine")
        self.assertEqual(self.second(appraisals=two_appraisals(second={"date": "2026-07-01"})), "unable_to_determine")
        result = evaluate_hpml(case(second_appraisal=flip(seller_acquisition_price=None, appraisals=None)))
        self.assertEqual(outcomes(result)["HPML-APPRAISAL-SECOND"], "unable_to_determine")
        self.assertIn("second_appraisal.seller_acquisition_price", missing_fields(result))
        value = case()
        del value["second_appraisal"]
        self.assertEqual(outcomes(evaluate_hpml(value))["HPML-APPRAISAL-SECOND"], "unable_to_determine")


class HPMLDisclosureTests(unittest.TestCase):
    def disclosure(self, **changes):
        value = {"provided": True, "date": "2026-05-06", "in_writing": True, "business_days": 3}
        value.update(changes)
        return outcome_of("HPML-APPRAISAL-DISCLOSURE", appraisal_disclosure={k: v for k, v in value.items() if v is not None})

    def test_timing_and_form(self):
        self.assertEqual(self.disclosure(), "satisfied")
        self.assertEqual(self.disclosure(date="2026-05-07", business_days=4), "not_satisfied")
        self.assertEqual(self.disclosure(in_writing=False), "not_satisfied")
        self.assertEqual(self.disclosure(provided=False, date=None, business_days=None), "not_satisfied")

    def test_probe_hpml_f01_statement_not_given_before_the_period_ends(self):
        def outcome(**changes):
            value = case(application_date="2026-06-29", appraisal_disclosure={"provided": False}, **changes)
            del value["consummation_date"]
            return evaluate_hpml(value)
        probe = outcome(review_date="2026-06-30")
        self.assertEqual(outcomes(probe)["HPML-APPRAISAL-DISCLOSURE"], "unable_to_determine")
        self.assertNotIn("review_date", missing_fields(probe))
        self.assertNotEqual(probe["compliance_result"], "Non-Compliant")
        self.assertEqual(outcomes(outcome())["HPML-APPRAISAL-DISCLOSURE"], "unable_to_determine")
        self.assertIn("review_date", missing_fields(outcome()))

    def test_statement_not_given_after_the_period_ends(self):
        def outcome(**changes):
            value = case(application_date="2026-06-29", appraisal_disclosure={"provided": False}, **changes)
            del value["consummation_date"]
            return outcomes(evaluate_hpml(value))["HPML-APPRAISAL-DISCLOSURE"]
        self.assertEqual(outcome(review_date="2026-07-02"), "unable_to_determine")  # 3 business days: still open
        self.assertEqual(outcome(review_date="2026-07-03"), "not_satisfied")  # 4 business days
        self.assertEqual(outcome(review_date="2026-07-03", creditor_open_days=None), "unable_to_determine")

    def test_period_starts_at_a_later_determination(self):
        late = dict(date="2026-06-04", higher_priced_determination_date="2026-06-01")
        self.assertEqual(self.disclosure(**late), "satisfied")
        self.assertEqual(self.disclosure(date="2026-06-05", higher_priced_determination_date="2026-06-01", business_days=4),
                         "not_satisfied")

    def test_unrecorded_or_impossible_facts(self):
        for key in ("date", "in_writing"):
            with self.subTest(key):
                self.assertEqual(self.disclosure(**{key: None}), "unable_to_determine")
        self.assertEqual(self.disclosure(date="2026-04-30"), "unable_to_determine")

    def test_probe_p4_supplied_count_does_not_decide(self):
        # 30 calendar days after the application with a supplied count of 3.
        self.assertEqual(self.disclosure(date="2026-05-31", business_days=3), "unable_to_determine")
        self.assertEqual(self.disclosure(date="2026-05-31", business_days=None), "not_satisfied")

    def test_probe_p4b_calendar_days_decide_without_open_days(self):
        def outcome(**changes):
            value = {"provided": True, "in_writing": True, **changes}
            return outcome_of("HPML-APPRAISAL-DISCLOSURE", creditor_open_days=None, appraisal_disclosure=value)
        self.assertEqual(outcome(date="2026-05-04"), "satisfied")  # 3 calendar days
        self.assertEqual(outcome(date="2026-05-05"), "unable_to_determine")  # 4 calendar days

    def test_period_that_crosses_a_closed_day(self):
        # Application on Friday 2026-05-01. Mon to Fri open: Monday, Tuesday and Wednesday are days 1 to 3.
        self.assertEqual(self.disclosure(date="2026-05-06", business_days=None), "satisfied")
        self.assertEqual(self.disclosure(date="2026-05-07", business_days=None), "not_satisfied")
        # With Saturday open, Saturday is day 1 and Tuesday is day 3.
        saturday = ["mon", "tue", "wed", "thu", "fri", "sat"]
        for sent, expected in (("2026-05-05", "satisfied"), ("2026-05-06", "not_satisfied")):
            with self.subTest(sent):
                self.assertEqual(outcome_of("HPML-APPRAISAL-DISCLOSURE", creditor_open_days=saturday,
                                            appraisal_disclosure={"provided": True, "in_writing": True, "date": sent}), expected)

    def test_supplied_count_that_differs_from_the_computed_count(self):
        self.assertEqual(self.disclosure(date="2026-05-07", business_days=3), "unable_to_determine")
        self.assertEqual(self.disclosure(date="2026-05-06", business_days=2), "unable_to_determine")

    def test_exemption(self):
        self.assertEqual(outcome_of("HPML-APPRAISAL-DISCLOSURE", appraisal_exemption="initial_construction"), "does_not_apply")


class HPMLCopyTests(unittest.TestCase):
    def copy_outcome(self, record=None, **case_changes):
        record = {"appraisal_performed": True, "copies": [copy_record()]} if record is None else record
        return outcome_of("HPML-APPRAISAL-COPY", appraisal_copy=record, **case_changes)

    def one(self, **changes):
        return {"appraisal_performed": True, "copies": [copy_record(**changes)]}

    def test_timely_free_copy(self):
        self.assertEqual(self.copy_outcome(), "satisfied")
        self.assertEqual(self.copy_outcome(self.one(date="2026-06-26", business_days_before_consummation=3)), "satisfied")

    def test_late_charged_or_not_provided(self):
        self.assertEqual(self.copy_outcome(self.one(date="2026-06-29", business_days_before_consummation=2)), "not_satisfied")
        self.assertEqual(self.copy_outcome(self.one(date="2026-07-02")), "not_satisfied")
        self.assertEqual(self.copy_outcome(self.one(consumer_charged=True)), "not_satisfied")
        self.assertEqual(self.copy_outcome(self.one(provided=False, date=None)), "not_satisfied")

    def test_probe_p5b_calendar_days_decide_without_open_days(self):
        def outcome(**changes):
            return self.copy_outcome(self.one(business_days_before_consummation=None, **changes), creditor_open_days=None)
        self.assertEqual(outcome(date="2026-06-29"), "not_satisfied")  # 2 calendar days before consummation
        self.assertEqual(outcome(date="2026-06-28"), "unable_to_determine")  # 3 calendar days: the open days decide

    def test_period_that_crosses_a_closed_day(self):
        # Copy on Friday 2026-06-26, consummation on Wednesday 2026-07-01: 5 calendar days.
        def outcome(open_days):
            return self.copy_outcome(self.one(date="2026-06-26", business_days_before_consummation=None),
                                     creditor_open_days=open_days)
        self.assertEqual(outcome(["mon", "tue", "wed", "thu", "fri"]), "satisfied")  # Monday, Tuesday and Wednesday
        self.assertEqual(outcome(["mon", "wed", "fri"]), "not_satisfied")  # Monday and Wednesday: 2 days
        self.assertEqual(outcome(["mon", "tue", "wed", "sat"]), "satisfied")  # Saturday open: 4 days

    def test_probe_f03_mailed_copy_is_delivered_three_business_days_later(self):
        # Mailed Friday 2026-06-26, consummation Wednesday 2026-07-01: delivery is on the consummation date.
        mailed = self.one(date="2026-06-26", delivery_basis="mailed", business_days_before_consummation=None)
        self.assertEqual(self.copy_outcome(mailed), "not_satisfied")
        # Mailed Monday 2026-06-22: delivery on Thursday 2026-06-25, then Fri, Mon, Tue, Wed = 4 business days.
        early = self.one(date="2026-06-22", delivery_basis="mailed", business_days_before_consummation=None)
        self.assertEqual(self.copy_outcome(early), "satisfied")
        # Mailed Wednesday 2026-06-24: delivery Monday 2026-06-29, then Tue and Wed = 2 business days.
        late = self.one(date="2026-06-24", delivery_basis="mailed", business_days_before_consummation=None)
        self.assertEqual(self.copy_outcome(late), "not_satisfied")
        # Without the open days, a mailed copy that calendar days do not decide is unable_to_determine.
        self.assertEqual(self.copy_outcome(early, creditor_open_days=None), "unable_to_determine")

    def test_actual_receipt_date_is_the_delivery_date(self):
        received = self.one(date="2026-06-26", delivery_basis="actual_receipt", business_days_before_consummation=None)
        self.assertEqual(self.copy_outcome(received), "satisfied")

    def test_copy_date_without_a_basis_is_unable_to_determine(self):
        record = self.one(date="2026-06-22", delivery_basis=None)
        result = evaluate_hpml(case(appraisal_copy=record))
        self.assertEqual(outcomes(result)["HPML-APPRAISAL-COPY"], "unable_to_determine")
        self.assertIn("appraisal_copy.copies.delivery_basis", missing_fields(result))
        # A recorded date that is less than 3 calendar days before consummation fails on any basis.
        late = self.one(date="2026-06-29", delivery_basis=None, business_days_before_consummation=None)
        self.assertEqual(self.copy_outcome(late), "not_satisfied")

    def test_supplied_count_that_differs_from_the_computed_count(self):
        self.assertEqual(self.copy_outcome(self.one(date="2026-06-26", business_days_before_consummation=5)), "unable_to_determine")

    def test_loan_that_is_not_consummated(self):
        value = case(review_date="2026-08-01")
        del value["consummation_date"]
        for record, expected in ((copy_record(date="2026-07-01"), "satisfied"), (copy_record(date="2026-07-02"), "not_satisfied"),
                                 (copy_record(provided=False, date=None), "not_satisfied")):
            value["appraisal_copy"] = {"appraisal_performed": True, "not_consummated_determination_date": "2026-06-01",
                                       "copies": [record]}
            self.assertEqual(outcomes(evaluate_hpml(value))["HPML-APPRAISAL-COPY"], expected)
        del value["review_date"]
        self.assertEqual(outcomes(evaluate_hpml(value))["HPML-APPRAISAL-COPY"], "unable_to_determine")

    def test_probe_p7_copy_not_yet_due_has_no_missing_fact(self):
        value = case(review_date="2026-06-10")
        del value["consummation_date"]
        value["appraisal_copy"] = {"appraisal_performed": True, "not_consummated_determination_date": "2026-06-01",
                                   "copies": [copy_record(provided=False, date=None)]}
        result = evaluate_hpml(value)
        self.assertEqual(outcomes(result)["HPML-APPRAISAL-COPY"], "unable_to_determine")
        self.assertNotIn("review_date", missing_fields(result))

    def test_probe_q3_second_appraisal_missing_date_has_a_catalog_route(self):
        for field in ("consummation_date", "review_date"):
            for rule_id in ("HPML-APPRAISAL-SECOND", "HPML-APPRAISAL-COPY", "HPML-APPRAISAL-DISCLOSURE"):
                self.assertTrue(fnmatchcase(rule_id, resolve_field("hpml", field).rule), (field, rule_id))

    def test_unrecorded_or_impossible_facts(self):
        for key in ("date", "consumer_charged"):
            with self.subTest(key):
                self.assertEqual(self.copy_outcome(self.one(**{key: None})), "unable_to_determine")
        self.assertEqual(self.copy_outcome(self.one(business_days_before_consummation=10)), "unable_to_determine")
        self.assertEqual(self.copy_outcome(self.one(business_days_before_consummation=None)), "satisfied")
        self.assertEqual(self.copy_outcome({}), "unable_to_determine")
        self.assertEqual(self.copy_outcome(second_appraisal=flip()), "unable_to_determine")
        self.assertEqual(self.copy_outcome({"appraisal_performed": False}), "unable_to_determine")

    def test_probe_f02_no_appraisal_with_a_written_appraisal_recorded(self):
        result = evaluate_hpml(case(appraisal_requirements_met=False, appraisal_copy={"appraisal_performed": False},
                                    second_appraisal=flip()))
        self.assertEqual(outcomes(result)["HPML-APPRAISAL-COPY"], "unable_to_determine")
        self.assertIn("appraisal_copy.appraisal_performed", missing_fields(result))

    def test_does_not_apply_without_an_appraisal_or_with_an_exemption(self):
        self.assertEqual(self.copy_outcome({"appraisal_performed": False}, appraisal_requirements_met=False), "does_not_apply")
        self.assertEqual(self.copy_outcome(appraisal_exemption="reverse_mortgage"), "does_not_apply")


class HPMLSpreadFactTests(unittest.TestCase):
    def test_apor_table_date_must_be_current(self):
        for table_date, expected in (("2026-06-01", "applies"), ("2026-05-26", "applies"),
                                     ("2026-05-25", "unable_to_determine"), ("2026-06-02", "unable_to_determine")):
            with self.subTest(table_date):
                self.assertEqual(outcome_of("HPML-SPREAD", apor_reference={**REF, "table_date": table_date}), expected)

    def test_empty_apor_reference_is_not_a_record(self):
        self.assertEqual(outcome_of("HPML-SPREAD", apor_reference={**REF, "source": ""}), "unable_to_determine")

    def test_supplied_limit_below_the_baseline_changes_nothing(self):
        result = evaluate_hpml(case(applicable_conforming_limit=300000))
        self.assertEqual(result["hpml_evaluation"]["conforming_limit_source"], "pinned_baseline")
        self.assertEqual(result["final_classification"], "HPML")

    def test_probe_f13_supplied_limit_below_the_baseline_above_the_baseline(self):
        result = evaluate_hpml(case(principal_obligation=900000, applicable_conforming_limit=300000,
                                    conforming_limit_source="x", apr=7.75))
        self.assertEqual(outcomes(result)["HPML-SPREAD"], "unable_to_determine")
        self.assertIn("applicable_conforming_limit", missing_fields(result))

    def test_limit_above_the_baseline_needs_a_source(self):
        result = evaluate_hpml(case(principal_obligation=900000, applicable_conforming_limit=950000))
        self.assertEqual(outcomes(result)["HPML-SPREAD"], "unable_to_determine")
        self.assertIn("conforming_limit_source", missing_fields(result))

    def test_rate_window(self):
        result = evaluate_hpml(case(rate_set_date="2013-12-01"))
        self.assertEqual(outcomes(result), {"HPML-RATE-WINDOW": "unable_to_determine"})

    def test_record_carries_the_authorities_of_its_rules(self):
        record = evaluate_hpml(case())
        self.assertIn("authorities", record["rule_pack"]["file_sha256"])
        self.assertTrue(all(r["authority"] for r in record["rule_results"]))
        self.assertTrue(record["authorities"])


class HPMLBoundaryTests(unittest.TestCase):
    """Cases of audit finding HPML-F14."""

    def classify(self, **changes):
        return evaluate_hpml(case(**changes))["final_classification"]

    def test_rdd_pricing_probe_with_synthetic_area_limit(self):
        # The $1m source and APOR here are synthetic test evidence, not a county lookup.
        changes = dict(principal_obligation=900000, apr=7.75)
        missing = evaluate_hpml(case(**changes))
        self.assertEqual(missing["final_classification"], "Unable To Determine")
        self.assertIn("applicable_conforming_limit", missing_fields(missing))
        high = evaluate_hpml(case(**changes, applicable_conforming_limit=1000000,
                                  conforming_limit_source="synthetic area limit"))
        self.assertEqual(high["final_classification"], "HPML")
        self.assertEqual(high["hpml_evaluation"]["threshold"], "1.5")
        baseline = evaluate_hpml(case(**changes, applicable_conforming_limit=832750,
                                      conforming_limit_source="synthetic baseline area"))
        self.assertEqual(baseline["final_classification"], "Not HPML")
        self.assertEqual(baseline["hpml_evaluation"]["threshold"], "2.5")

    def test_rdd_future_apor_is_synthetic_and_does_not_supply_limit(self):
        result = evaluate_hpml(case(rate_set_date="2027-03-01", principal_obligation=400000,
                                    apr=7.75, apor_reference={**REF, "table_date": "2027-02-26",
                                                              "source": "synthetic observation"}))
        self.assertEqual(result["final_classification"], "Unable To Determine")
        self.assertIn("applicable_conforming_limit", missing_fields(result))

    def test_rdd_verified_county_workbooks(self):
        from datetime import date
        from compliance_mcp.hpml.current import county_limit, release_settings
        _, settings = release_settings()
        for year, state, county, units, expected in (
            (2026, "01", "001", 1, 832750), (2027, "01", "001", 1, 855400),
            (2026, "15", "003", 1, 1249125), (2027, "15", "003", 1, 1283100),
            (2026, "15", "003", 2, 1599375), (2027, "15", "003", 2, 1642875),
        ):
            with self.subTest(year=year, state=state, county=county, units=units):
                self.assertEqual(county_limit(settings, date(year, 6, 1), state, county, units)["value"], expected)
        self.assertIsNone(county_limit(settings, date(2027, 6, 1), "99", "999", 1))
        self.assertIsNone(county_limit(settings, date(2027, 6, 1), "1", "001", 1))
        self.assertIsNone(county_limit(settings, date(2028, 6, 1), "01", "001", 1))

    def test_rdd_current_release_uses_separate_annual_clocks_and_holds_future_apor(self):
        from compliance_mcp.hpml.rules import evaluate_hpml_current
        value = case(rate_set_date="2027-03-01", principal_obligation=400000, units=1,
                     pricing_product={"amortization_type": "fixed", "term_years": 30},
                     consummation_date="2027-03-05", apr=7.75,
                     apor_reference={**REF, "table_date": "2027-02-26", "source": "synthetic"})
        result = evaluate_hpml_current(value)
        self.assertEqual(result["final_classification"], "Unable To Determine")
        facts = {item["field"]: item["value"] for item in result["facts_used"]}
        self.assertEqual(facts["hpml.fhfa.national_one_unit"]["value"], "855400")
        self.assertEqual(facts["hpml.appraisal.small_loan_exemption"]["value"], "35500")
        self.assertIn("apor", missing_fields(result))
        self.assertIn("rate_set_date", missing_fields(result))
        value["rate_set_date"] = "2026-12-30"
        value["apor_reference"]["table_date"] = "2026-12-25"
        result = evaluate_hpml_current(value)
        facts = {item["field"]: item["value"] for item in result["facts_used"]}
        self.assertEqual(facts["hpml.fhfa.national_one_unit"]["value"], "832750")
        self.assertEqual(facts["hpml.appraisal.small_loan_exemption"]["value"], "35500")

    def test_rdd_current_county_limit_and_conflict(self):
        from compliance_mcp.hpml.rules import evaluate_hpml_current
        changes = dict(rate_set_date="2026-10-07", principal_obligation=900000, apr=7.75,
                       pricing_product={"amortization_type": "fixed", "term_years": 30},
                       apor_reference={**REF, "table_date": "2026-10-01", "source": "synthetic"},
                       property_state_fips="15", property_county_fips="003", units=1)
        high = evaluate_hpml_current(case(**changes))
        self.assertEqual(high["final_classification"], "HPML")
        self.assertEqual(high["hpml_evaluation"]["conforming_limit"], "1249125")
        low = evaluate_hpml_current(case(**{**changes, "property_state_fips": "01", "property_county_fips": "001"}))
        self.assertEqual(low["final_classification"], "Not HPML")
        conflict = evaluate_hpml_current(case(**changes, applicable_conforming_limit=1000000,
                                               conforming_limit_source="synthetic"))
        self.assertEqual(conflict["final_classification"], "Unable To Determine")
        self.assertIn("applicable_conforming_limit", missing_fields(conflict))
        missing = evaluate_hpml_current(case(**{**changes, "property_state_fips": "99", "property_county_fips": "999"}))
        self.assertEqual(missing["final_classification"], "Unable To Determine")
        for identity in ({"property_state_fips": "99", "property_county_fips": "999"},
                         {"property_state_fips": "01", "property_county_fips": None},
                         {"property_state_fips": "1", "property_county_fips": "001"}):
            value = {**changes, **identity, "principal_obligation": 400000}
            if value["property_county_fips"] is None:
                del value["property_county_fips"]
            self.assertEqual(evaluate_hpml_current(case(**value))["final_classification"], "Unable To Determine")

    def test_rdd_current_appraisal_and_escrow_use_separate_evidence(self):
        from compliance_mcp.hpml.rules import evaluate_hpml_current
        base = dict(rate_set_date="2026-10-07", consummation_date="2027-01-04", principal_obligation=35000, units=1,
                    pricing_product={"amortization_type": "fixed", "term_years": 30},
                    apor_reference={**REF, "table_date": "2026-10-01", "source": "synthetic"},
                    appraisal_exemption="small_credit_amount", appraisal_exemption_documented=True,
                    escrow_exemption_documented=True, escrow_commitment_to_nonexempt_acquirer=False,
                    escrow_established_before_consummation=False)
        unresolved = evaluate_hpml_current(case(**base))
        self.assertEqual(outcomes(unresolved)["HPML-APPRAISAL"], "does_not_apply")
        self.assertEqual(outcomes(unresolved)["HPML-ESCROW"], "unable_to_determine")
        approved = evaluate_hpml_current(case(**base, escrow_exemption_review_date="2026-12-01",
                                              escrow_exemption_review_independent=True))
        self.assertEqual(outcomes(approved)["HPML-ESCROW"], "does_not_apply")
        later = evaluate_hpml_current(case(**base, escrow_exemption_review_date="2027-01-05",
                                           escrow_exemption_review_independent=True))
        self.assertEqual(outcomes(later)["HPML-ESCROW"], "unable_to_determine")

    def test_rdd_current_projection_mutation_changes_spread_and_appraisal(self):
        import copy
        from unittest.mock import patch
        from compliance_mcp.hpml.current import release_settings
        from compliance_mcp.hpml.rules import evaluate_hpml_current
        lock, settings = release_settings()
        changed = copy.deepcopy(settings)
        changed["hpml.rate_spread_thresholds"]["rows"][0]["value"]["first_lien_at_or_below_limit"] = "2.5"
        changed["hpml.appraisal.small_loan_exemption"]["rows"][-1]["value"] = "34000"
        value = case(rate_set_date="2026-10-07", consummation_date="2027-01-04", principal_obligation=35000, units=1,
                     pricing_product={"amortization_type": "fixed", "term_years": 30},
                     apr=7.75, apor_reference={**REF, "table_date": "2026-10-01", "source": "synthetic"},
                     appraisal_exemption="small_credit_amount", appraisal_exemption_documented=True)
        original = evaluate_hpml_current(value)
        self.assertEqual(original["final_classification"], "HPML")
        self.assertEqual(outcomes(original)["HPML-APPRAISAL"], "does_not_apply")
        with patch("compliance_mcp.hpml.current.release_settings", return_value=(lock, changed)):
            self.assertEqual(evaluate_hpml_current(value)["final_classification"], "Not HPML")
            changed["hpml.rate_spread_thresholds"]["rows"][0]["value"]["first_lien_at_or_below_limit"] = "1.5"
            self.assertEqual(outcomes(evaluate_hpml_current(value))["HPML-APPRAISAL"], "satisfied")

    def test_rdd_current_office_closure_changes_disclosure_clock(self):
        from compliance_mcp.hpml.rules import evaluate_hpml_current
        changes = dict(rate_set_date="2026-10-07", units=1, application_date="2026-10-05",
                       pricing_product={"amortization_type": "fixed", "term_years": 30},
                       apor_reference={**REF, "table_date": "2026-10-01", "source": "synthetic"},
                       appraisal_disclosure={"provided": True, "in_writing": True, "date": "2026-10-09"})
        no_calendar = evaluate_hpml_current(case(**changes))
        self.assertEqual(outcomes(no_calendar)["HPML-APPRAISAL-DISCLOSURE"], "unable_to_determine")
        closed = evaluate_hpml_current(case(**changes, creditor_closed_dates=["2026-10-08"]))
        self.assertEqual(outcomes(closed)["HPML-APPRAISAL-DISCLOSURE"], "satisfied")
        open_all = evaluate_hpml_current(case(**changes, creditor_closed_dates=[]))
        self.assertEqual(outcomes(open_all)["HPML-APPRAISAL-DISCLOSURE"], "not_satisfied")

    def test_rdd_apor_hold_tracks_release_acquisition_status(self):
        from unittest.mock import patch
        from compliance_mcp.hpml.current import apor_observation_unavailable
        self.assertTrue(apor_observation_unavailable("2027-02-26"))
        self.assertFalse(apor_observation_unavailable("2026-10-01"))
        with patch("compliance_mcp.hpml.current.json.loads", return_value={"requests": [
            {"request_id": "apor-2027-02", "status": "acquired"}]}):
            self.assertFalse(apor_observation_unavailable("2027-02-26"))

    def test_rdd_current_apor_requires_matching_independent_product(self):
        from compliance_mcp.hpml.rules import evaluate_hpml_current
        value = case(rate_set_date="2026-10-07", units=1,
                     apor_reference={**REF, "table_date": "2026-10-01", "source": "synthetic"},
                     pricing_product={"amortization_type": "fixed", "term_years": 30})
        matched = evaluate_hpml_current(value)
        self.assertEqual(matched["final_classification"], "HPML")
        self.assertIn("pricing_product", {fact["field"] for fact in matched["facts_used"]})
        for changed in ({"pricing_product": {"amortization_type": "fixed", "term_years": 15}},
                        {"pricing_product": {"amortization_type": "adjustable", "term_years": 30}},
                        {"pricing_product": {"amortization_type": "other", "term_years": 30}},
                        {"pricing_product": {}}, {"apor_term_years": 15}):
            with self.subTest(changed=changed):
                result = evaluate_hpml_current({**value, **changed})
                self.assertEqual(result["final_classification"], "Unable To Determine")
                self.assertTrue({"pricing_product", "apor_reference.product"} & missing_fields(result))
        absent = {key: item for key, item in value.items() if key != "pricing_product"}
        self.assertIn("pricing_product", missing_fields(evaluate_hpml_current(absent)))
        for product in ("15-year fixed", "unrecognized product"):
            conflict = {**value, "apor_reference": {**value["apor_reference"], "product": product}}
            result = evaluate_hpml_current(conflict)
            self.assertEqual(result["final_classification"], "Unable To Determine")
            self.assertIn("apor_reference.product", missing_fields(result))
        stale = {**value, "apor_reference": {**value["apor_reference"], "table_date": "2026-09-30"}}
        self.assertIn("apor_reference.table_date", missing_fields(evaluate_hpml_current(stale)))
        adjustable = {**value, "pricing_product": {"amortization_type": "adjustable", "term_years": 5},
                      "apor_reference": {**value["apor_reference"], "product": "adjustable 5-year (years to first adjustment)"}}
        self.assertEqual(evaluate_hpml_current(adjustable)["final_classification"], "HPML")

    def test_principal_equal_to_a_supplied_limit_above_the_baseline_is_within_the_limit(self):
        limit = dict(applicable_conforming_limit=900000, conforming_limit_source="FHFA 2026", apr=7.25)
        result = evaluate_hpml(case(principal_obligation=900000, **limit))
        self.assertEqual(result["hpml_evaluation"]["threshold"], "1.5")
        self.assertEqual(result["final_classification"], "HPML")
        result = evaluate_hpml(case(principal_obligation=900001, **limit))
        self.assertEqual(result["hpml_evaluation"]["threshold"], "2.5")
        self.assertEqual(result["final_classification"], "Not HPML")

    def test_pinned_baseline_of_2025_and_a_year_with_no_baseline(self):
        base = dict(rate_set_date="2025-06-02", apor_reference={**REF, "table_date": "2025-05-28"})
        self.assertEqual(evaluate_hpml(case(principal_obligation=806500, **base))["hpml_evaluation"]["conforming_limit_source"],
                         "pinned_baseline")
        over = evaluate_hpml(case(principal_obligation=806501, **base))
        self.assertEqual(over["final_classification"], "Unable To Determine")
        self.assertIn("applicable_conforming_limit", missing_fields(over))
        for year, table in (("2024-06-03", "2024-05-29"), ("2027-06-07", "2027-06-02")):
            with self.subTest(year):
                value = dict(rate_set_date=year, apor_reference={**REF, "table_date": table})
                result = evaluate_hpml(case(**value))
                self.assertEqual(result["final_classification"], "Unable To Determine")
                self.assertIn("applicable_conforming_limit", missing_fields(result))
                supplied = evaluate_hpml(case(applicable_conforming_limit=766550, conforming_limit_source="FHFA", **value))
                self.assertEqual(supplied["final_classification"], "HPML")

    def test_window_boundary(self):
        def classify(rate_set, table):
            return self.classify(rate_set_date=rate_set, apor_reference={**REF, "table_date": table},
                                 applicable_conforming_limit=417000, conforming_limit_source="FHFA")
        self.assertEqual(classify("2014-01-09", "2014-01-06"), "Unable To Determine")
        self.assertEqual(classify("2014-01-10", "2014-01-06"), "HPML")

    def test_subordinate_lien_above_the_baseline_needs_no_limit(self):
        result = evaluate_hpml(case(lien_position="subordinate", principal_obligation=900000, apr=9.25))
        self.assertEqual(result["final_classification"], "HPML")
        self.assertNotIn("applicable_conforming_limit", missing_fields(result))

    def test_exemption_that_is_not_documented_does_not_count(self):
        for name in ("reverse_mortgage", "mobile_home_boat_trailer", "small_credit_amount"):
            with self.subTest(name):
                self.assertEqual(outcome_of("HPML-APPRAISAL", appraisal_requirements_met=False, appraisal_exemption=name,
                                            appraisal_exemption_documented=False, principal_obligation=20000), "not_satisfied")

    def test_each_appraisal_exemption_name_removes_the_duty(self):
        for name in ("qualified_mortgage", "mobile_home_boat_trailer", "initial_construction",
                     "bridge_loan_12_months_or_less", "reverse_mortgage"):
            with self.subTest(name):
                for rule_id in ("HPML-APPRAISAL", "HPML-APPRAISAL-SECOND", "HPML-APPRAISAL-DISCLOSURE", "HPML-APPRAISAL-COPY"):
                    self.assertEqual(outcome_of(rule_id, appraisal_requirements_met=False, appraisal_exemption=name),
                                     "does_not_apply", rule_id)

    def test_each_second_appraisal_exemption_name_removes_the_duty(self):
        names = ("government_agency", "foreclosure_acquirer", "nonprofit_program", "inheritance_or_court_order",
                 "relocation", "servicemember_orders", "disaster_area", "rural_county")
        for name in names:
            with self.subTest(name):
                self.assertEqual(outcome_of("HPML-APPRAISAL-SECOND", second_appraisal=flip(exemption=name, appraisals=None)),
                                 "does_not_apply")

    def test_seller_acquisition_date_after_the_agreement_date(self):
        # The dates cannot be true. Two appraisals that meet all conditions still satisfy the rule.
        value = flip(seller_acquisition_date="2026-05-01")
        self.assertEqual(outcome_of("HPML-APPRAISAL-SECOND", second_appraisal=value), "satisfied")

    def test_prior_sale_undeterminable_after_diligence_with_two_good_appraisals(self):
        value = flip(prior_sale_undeterminable_after_diligence=True)
        self.assertEqual(outcome_of("HPML-APPRAISAL-SECOND", second_appraisal=value), "satisfied")

    def test_disclosure_on_the_application_date(self):
        value = {"provided": True, "in_writing": True, "date": "2026-05-01"}
        self.assertEqual(outcome_of("HPML-APPRAISAL-DISCLOSURE", appraisal_disclosure=value), "satisfied")

    def test_disclosure_before_a_later_determination_date(self):
        value = {"provided": True, "in_writing": True, "date": "2026-05-04", "higher_priced_determination_date": "2026-06-01"}
        self.assertEqual(outcome_of("HPML-APPRAISAL-DISCLOSURE", appraisal_disclosure=value), "satisfied")

    def test_commitment_to_a_non_exempt_acquirer_with_an_established_account(self):
        self.assertEqual(outcome_of("HPML-ESCROW", escrow_exemption_documented=True,
                                    escrow_commitment_to_nonexempt_acquirer=True), "satisfied")

    def test_suite_s1_recorded_failure_with_coverage_not_determined_is_a_potential_issue(self):
        def without_apor(**changes):
            return evaluate_hpml({k: v for k, v in case(**changes).items() if k != "apor"})
        result = without_apor(escrow_established_before_consummation=False)
        self.assertEqual(outcomes(result)["HPML-SPREAD"], "unable_to_determine")
        self.assertEqual(outcomes(result)["HPML-ESCROW"], "not_satisfied")
        self.assertEqual(result["final_classification"], "Unable To Determine")
        self.assertEqual(result["determination_status"], "Unable To Determine")
        self.assertEqual(result["compliance_result"], "Potential Issue")
        # Without a recorded failure the record stays Unable To Determine and holds no duty line.
        quiet = without_apor()
        self.assertEqual(quiet["compliance_result"], "Unable To Determine")
        self.assertNotIn("HPML-ESCROW", outcomes(quiet))


class HPMLContractTests(unittest.TestCase):
    def test_pack_sources_and_contracts_validate(self):
        validate_hpml_rule_pack()
        root = Path(__file__).resolve().parents[1]
        manifest = yaml.safe_load((root / "compliance_mcp/hpml/pack/manifest.yaml").read_text(encoding="utf-8"))
        for source in manifest["sources"]:
            with self.subTest(source=source["id"]):
                self.assertEqual(hashlib.sha256((root / source["local_path"]).read_bytes()).hexdigest(), source["sha256"])

    def test_spread_thresholds_match_the_pinned_regulation_text(self):
        root = Path(__file__).resolve().parents[1]
        text = (root / "compliance_mcp/hpml/pack/sources/12-cfr-1026-35.xml").read_text(encoding="utf-8")
        for needle in ("By 1.5 or more percentage points", "By 2.5 or more percentage points", "By 3.5 or more percentage points"):
            self.assertIn(needle, text)

    def test_constants_of_the_evaluator_match_the_pinned_text(self):
        root = Path(__file__).resolve().parents[1]
        text = (root / "compliance_mcp/hpml/pack/sources/12-cfr-1026-35.xml").read_text(encoding="utf-8")
        # 1026.35(c)(4)(i): 90 or fewer days and more than 10 percent; 91 to 180 days and more than 20 percent.
        self.assertEqual(_FLIP_CONDITIONS, ((90, Decimal("0.10")), (180, Decimal("0.20"))))
        for needle in ("90 or fewer days", "by more than 10 percent", "91 to 180 days", "by more than 20 percent"):
            self.assertIn(needle, text)
        # 1026.35(c)(5)(ii) and (c)(6)(ii): the third business day, three business days and 30 days.
        for needle in ("no later than the third business day after the creditor receives", "No later than three business days prior to consummation",
                       "no later than 30 days after the creditor determines that the loan will not be con"):
            self.assertIn(needle, text)
        # 1026.35(a)(2): the table of the average prime offer rate is updated at least weekly (the 7 days of the APOR age).
        self.assertIn("updated at least weekly", text)

    def test_threshold_operator_of_the_pack_is_gte(self):
        # The code compares with >= ("or more"); the pack states the same operator.
        root = Path(__file__).resolve().parents[1]
        records = yaml.safe_load((root / "compliance_mcp/hpml/pack/thresholds.yaml").read_text(encoding="utf-8"))["records"]
        self.assertEqual({r["operator"] for r in records}, {"gte"})

    def test_schema_rejects_malformed_input_and_output(self):
        with self.assertRaisesRegex(EvaluatorValidationError, "Additional properties"):
            evaluate_hpml(case(surprise=1))
        with self.assertRaisesRegex(EvaluatorValidationError, "required"):
            evaluate_hpml({"rate_set_date": "2026-06-01"})
        record = evaluate_hpml(case())
        del record["rule_pack"]
        with self.assertRaisesRegex(EvaluatorValidationError, "rule_pack"):
            validate_hpml_decision_record(record)

    def test_replay_and_mcp_parity(self):
        value = case()
        direct = evaluate_hpml(value)
        self.assertEqual(direct["decision_id"], evaluate_hpml(dict(value))["decision_id"])
        over_mcp = asyncio.run(call_tool(hpml_server, "hpml_evaluate", {"case": value}))
        self.assertEqual(over_mcp["decision_id"], direct["decision_id"])


if __name__ == "__main__":
    unittest.main()
