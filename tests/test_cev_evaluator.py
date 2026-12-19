"""The collateral evaluation evaluator against specs/regimes/cev.md. A test states the facts and the expected outcome."""
import copy
import json
import unittest
from pathlib import Path

import yaml

from compliance_common.pack import EvaluatorValidationError
from compliance_common.templates import examiner
from compliance_common.templates.catalog import resolve_field, resolve_rule
from compliance_mcp.cev import evaluate_cev, validate_cev_decision_record, validate_cev_rule_pack
from compliance_mcp.cev.adapter import tool_arguments, unavailable
from compliance_mcp.cev.server import server as cev_server
from evaluator_contract import contract_tests, outcomes

SAT, FAIL, UNKNOWN, NA = "satisfied", "not_satisfied", "unable_to_determine", "does_not_apply"
DROP = object()  # A change with this value removes the fact.

REPORT = dict(written=True, basis_of_value="market_value", purpose_and_highest_best_use=True,
              supports_estimate_and_rationale=True, property_identified_and_described=True, depth_of_analysis=True,
              value_date_stated=True, income_producing_capacity="present", marketing_period="present", market_conditions_and_trends="present",
              deductions_and_discounts="present", potential_liabilities_environmental="not_appropriate_with_reason",
              certification_no_requested_value=True)
PERSON = dict(person_id="evaluator-a", qualified_for_property_type=True, interest_in_loan_or_property=False,
              is_director=False, is_officer_or_employee=False, part_in_credit_decision=False,
              fee_appraiser=True, engaged_by="institution")


def change(base, **changes):
    value = {**copy.deepcopy(base), **changes}
    return {k: v for k, v in value.items() if v is not DROP}


def real(item=None, evaluation=None, person=None):
    """A real property item that meets each rule. `item`, `evaluation` and `person` change it."""
    who = change(dict(PERSON, credential="state_certified", credential_state="IA", qualified_real_estate_appraiser=True,
                      in_marketing_lending_collection_or_credit=False), **(person or {}))
    report = change(dict(REPORT, kind="appraisal", approaches_considered=True, unused_approaches_explained=True,
                         values_reconciled=True, nonagricultural_influences_identified=True,
                         highest_best_use_reasoning=True, evaluator=who), **(evaluation or {}))
    return change(dict(id="farm", kind="real", property_state="IA", primary_security=True, lien_statutorily_required=False,
                       lien_taken_for_other_purpose=False, supports_principal_repayment=True, rental_market_appeal=False,
                       agricultural_or_aquatic_operation=True, income_capacity_developed=True,
                       income_capacity_in_credit_analysis=True, evaluation_in_file=True, evaluation=report), **(item or {}))


def personal(item=None, evaluation=None, person=None):
    who = change(dict(PERSON, deemed_qualified_uspap=True), **(person or {}))
    report = change(dict(REPORT, kind="valuation", comparison_source=True, property_description=True,
                         property_location=True, quantity="present", species_or_variety="not_applicable",
                         measure_or_weight="not_applicable", value_per_unit_and_total="present",
                         identification_type="present", quality=True, condition=True, date_stated=True,
                         under_institution_procedures=True, evaluator=who), **(evaluation or {}))
    return change(dict(id="equipment", kind="personal", appraisal_deemed_necessary=False, evaluation_in_file=True,
                       evaluation=report), **(item or {}))


def intangible(item=None, evaluation=None, person=None):
    who = change(PERSON, **(person or {}))
    report = change(dict(REPORT, kind="valuation", documents_reviewed_and_described=True, marketability_with_terms=True,
                         evaluator=who), **(evaluation or {}))
    return change(dict(id="rights", kind="intangible", appraisal_deemed_necessary=False, evaluation_in_file=True,
                       evaluation=report), **(item or {}))


def case(**changes):
    """A covered loan of $400,000 with a State certified appraisal of the real estate and two other items."""
    return change(dict(case_id="cev-1", transaction_date="2026-06-01", lender_is_system_institution=True,
                       property_taken_as_security_or_leased=True, transaction_type="new_loan", transaction_value=400000,
                       business_loan=True, repayment_depends_on_real_estate_income=True,
                       interstate_appraisal_policy=True, internal_controls_require_prior_approval_or_post_review=True,
                       collateral=[real(), personal(), intangible()]), **changes)


def one(**changes):
    """The case with one real property item."""
    parts = {k: changes.pop(k) for k in ("item", "evaluation", "person") if k in changes}
    return case(collateral=[real(**parts)], **changes)


class CevCase(unittest.TestCase):
    def check(self, rule_id, expected, value):
        record = evaluate_cev(value)
        self.assertEqual(outcomes(record)[rule_id], expected)
        return record

    def missing(self, record):
        return {m["field"] for m in record["missing_facts"]}


class CEVCurrentThresholdTests(unittest.TestCase):
    def test_dated_cents_and_distinct_thresholds(self):
        from compliance_mcp.cev.current import select_valuation_limits as check
        for value, licensed, certified, business in (("249999.99", False, False, True),
                                                      ("250000", False, False, True),
                                                      ("250000.01", True, False, True),
                                                      ("1000000", True, False, True),
                                                      ("1000000.01", True, True, False)):
            result = check("2026-12-07", value)
            self.assertEqual((result["above_licensed_threshold"], result["above_certified_threshold"],
                              result["within_business_limit"]), (licensed, certified, business))
            self.assertEqual(result["above_income_capacity_threshold"], licensed)
        for day in ("1994-09-11", None):
            self.assertEqual(check(day, "250000")["outcome"], "unable_to_determine")
        self.assertEqual(check("2026-12-07", None)["outcome"], "unable_to_determine")

    def test_isolated_registry_mutation(self):
        from unittest.mock import patch
        from compliance_mcp.cev import current
        original = current._release
        def changed():
            lock, settings = original()
            settings["cev.fca.appraisal_thresholds"]["rows"][0]["value"]["licensed_above_usd"] = "260000"
            return lock, settings
        with patch.object(current, "_release", side_effect=changed):
            result = current.select_valuation_limits("2026-12-07", "255000")
        self.assertFalse(result["above_licensed_threshold"])
        self.assertTrue(result["above_income_capacity_threshold"])

    def test_revision_d08_material_and_independent_clerical_review(self):
        from compliance_mcp.cev.current import evaluate_revision
        evidence = {"prior_version": "v1", "successor_version": "v2", "reason_id": "reason",
                    "evidence_id": "support", "document_id": "document", "assigned_evaluator": "a",
                    "issuing_evaluator": "a", "value_date": "2027-03-02", "evidence_date": "2027-03-02", "document_date": "2027-03-03", "original_retained": True,
                    "independent_of_origination": True, "independent_of_approval": True, "no_financial_interest": True,
                    "prior_value": "250000.00", "successor_value": "250000.01", "calculation_changed": False,
                    "method_changed": False, "underwriting_reopened": True, "delivery_reopened": True,
                    "market_disruption": False, "unusual_without_comparables": False, "material_collateral_dispute": False,
                    "prescribed_evaluation": True, "stricter_legal_trigger_reviewed": True}
        result = evaluate_revision("2027-03-03", evidence)
        self.assertEqual((result["outcome"], result["material_change"], result["board_bank_approvals"]), ("supported", True, "unverified"))
        from compliance_mcp.cev.current import review_cev_current
        joined = review_cev_current(one(transaction_date="2027-03-03"), evidence, "2027-03-03")
        self.assertEqual(joined["revision_review"]["outcome"], "supported")
        self.assertEqual(joined["threshold_review"]["outcome"], "selected")
        self.assertEqual(joined["outcome"], "review_required")
        evidence["delivery_reopened"] = False
        self.assertEqual(evaluate_revision("2027-03-03", evidence)["outcome"], "review_required")
        evidence.update(successor_value="250000.00", clerical_classified=True, clerical_reviewer="b")
        self.assertEqual(evaluate_revision("2027-03-03", evidence)["outcome"], "supported")
        evidence["clerical_reviewer"] = "a"
        self.assertEqual(evaluate_revision("2027-03-03", evidence)["outcome"], "review_required")
        self.assertEqual(evaluate_revision("2027-03-02", evidence)["outcome"], "review_required")

    def test_native_schema_rejects_revision_lineage(self):
        with self.assertRaises(EvaluatorValidationError):
            evaluate_cev(case(revision_lineage={"prior_version": "v1", "successor_version": "v2"}))

    def test_unidentified_evaluation_kind_does_not_satisfy_licensed_rule(self):
        result = evaluate_cev(one(evaluation={"kind": "not_identified"}))
        self.assertEqual(outcomes(result)["CEV-APPRAISER-LICENSED"], "not_satisfied")

    def test_current_review_keeps_native_failure_and_source_hold(self):
        from compliance_mcp.cev.current import review_cev_current
        value = one(transaction_date="2027-03-03", item={"income_capacity_developed": False})
        result = review_cev_current(value)
        self.assertEqual(result["outcome"], "review_required")
        self.assertEqual(result["threshold_review"]["outcome"], "selected")
        self.assertEqual(outcomes(result["historical_native_decision"])["CEV-REAL-INCOME-CAPACITY"], "not_satisfied")

    def test_unsupported_revision_policy_change_fails_closed(self):
        from unittest.mock import patch
        from compliance_mcp.cev import current
        original = current._release
        def changed():
            lock, settings = original()
            settings["lender.d08.material_review"]["rows"][0]["value"] = "different method"
            return lock, settings
        with patch.object(current, "_release", side_effect=changed), self.assertRaisesRegex(EvaluatorValidationError, "unsupported D08 policy"):
            current.evaluate_revision("2027-03-03", {})


class CoverageTests(CevCase):
    def test_applies(self):
        record = self.check("CEV-COVERAGE", "applies", case())
        self.assertEqual((record["final_classification"], record["compliance_result"]), ("Covered", "Compliant"))
        self.assertEqual(record["missing_facts"], [])
        self.assertTrue(record["authorities"])

    def test_the_loan_purpose_does_not_remove_the_loan(self):
        self.check("CEV-COVERAGE", "applies", case(business_loan=False))

    def test_does_not_apply(self):
        for value in (case(lender_is_system_institution=False),
                      case(property_taken_as_security_or_leased=False, collateral=DROP)):
            record = evaluate_cev(value)
            self.assertEqual(outcomes(record), {"CEV-COVERAGE": NA})
            self.assertEqual((record["final_classification"], record["compliance_result"]), ("Not Covered", "Not Applicable"))

    def test_unable_to_determine_gives_the_other_rules(self):
        record = self.check("CEV-COVERAGE", UNKNOWN, case(lender_is_system_institution=DROP))
        self.assertEqual(record["compliance_result"], "Unable To Determine")
        self.assertEqual(len(record["rule_results"]), 24)
        self.assertIn("lender_is_system_institution", self.missing(record))

    def test_a_recorded_failure_with_coverage_not_determined_is_a_potential_issue(self):
        """Suite convention S-1: the record names the failure and is not Non-Compliant."""
        record = self.check("CEV-EVALUATION-WRITTEN", FAIL, one(
            lender_is_system_institution=DROP, evaluation={"written": False}))
        self.assertEqual(outcomes(record)["CEV-COVERAGE"], UNKNOWN)
        self.assertEqual((record["final_classification"], record["compliance_result"]),
                         ("Unable To Determine", "Potential Issue"))

    def test_a_conflict_about_the_collateral_is_not_a_removal(self):
        self.check("CEV-COVERAGE", UNKNOWN, case(property_taken_as_security_or_leased=False))


class AppraisalRequiredTests(CevCase):
    rule = "CEV-APPRAISAL-REQUIRED"

    def test_applies_above_the_threshold(self):
        self.check(self.rule, "applies", case(transaction_value=250001))

    def test_no_real_property(self):
        self.check(self.rule, NA, case(collateral=[personal()]))

    def test_each_exception_removes_the_need(self):
        exceptions = {
            "transaction_value": dict(transaction_value=250000),
            "business_loan": dict(transaction_value=1000000, repayment_depends_on_real_estate_income=False),
            "abundance_of_caution": dict(collateral=[real(item={"lien_taken_in_abundance_of_caution": True})],
                                         five_credit_factors_support_without_real_estate=True),
            "lien_not_for_value": dict(collateral=[real(item={"lien_taken_for_other_purpose": True})]),
            "subsequent_transaction": dict(transaction_type="subsequent_transaction", new_funds_beyond_closing_costs=True,
                                           material_change_threatens_collateral_protection=False),
            "loan_purchase": dict(transaction_type="loan_purchase", purchased_appraisal_met_standards=True,
                                  material_change_threatens_collateral_position=False),
            "us_government_guarantee": dict(us_agency_guaranteed=True, appraisal_conforms_to_guaranteeing_agency=True),
        }
        for name, facts in exceptions.items():
            with self.subTest(exception=name):
                record = self.check(self.rule, NA, case(**facts))
                self.assertEqual(record["cev_evaluation"]["exceptions_met"], [name])

    def test_exception_c5i_alone_is_enough(self):
        """614.4260(c)(5)(i): no new funds beyond closing costs. A material change is not needed."""
        record = self.check(self.rule, NA, case(transaction_type="subsequent_transaction",
                                                new_funds_beyond_closing_costs=False))
        self.assertEqual(record["cev_evaluation"]["exceptions_met"], ["subsequent_transaction"])
        record = self.check(self.rule, NA, case(transaction_type="subsequent_transaction",
                                                new_funds_beyond_closing_costs=False,
                                                material_change_threatens_collateral_protection=True))
        self.assertEqual(record["cev_evaluation"]["exceptions_met"], ["subsequent_transaction"])

    def test_the_business_loan_exception_ends_above_1000000(self):
        facts = dict(repayment_depends_on_real_estate_income=False)
        self.check(self.rule, NA, case(transaction_value=1000000, **facts))
        record = self.check(self.rule, "applies", case(transaction_value=1000001, **facts))
        self.assertNotIn("business_loan", record["cev_evaluation"]["exceptions_met"])

    def test_an_exception_with_one_condition_not_recorded_is_not_met(self):
        self.check(self.rule, "applies", case(collateral=[real(item={"lien_taken_in_abundance_of_caution": True})]))
        self.check(self.rule, "applies", case(five_credit_factors_support_without_real_estate=True))
        self.check(self.rule, "applies", case(transaction_type="subsequent_transaction"))
        self.check(self.rule, "applies", case(transaction_type="loan_purchase", purchased_appraisal_met_standards=True))

    def test_a_statutorily_required_lien_is_not_an_abundance_of_caution(self):
        """Probe P2: the case flag and the credit factors do not defeat a lien that statute requires."""
        record = self.check(self.rule, "applies", one(
            transaction_value=600000, five_credit_factors_support_without_real_estate=True, exception_justification_in_file=True,
            item={"lien_taken_in_abundance_of_caution": True, "lien_statutorily_required": True},
            evaluation={"kind": "valuation"}, person={"credential": "none"}))
        self.assertNotIn("abundance_of_caution", record["cev_evaluation"]["exceptions_met"])
        self.check(self.rule, "applies", one(
            transaction_value=600000, five_credit_factors_support_without_real_estate=True,
            item={"lien_taken_in_abundance_of_caution": True, "lien_statutorily_required": DROP}))

    def test_the_abundance_of_caution_fact_is_on_each_real_property_item(self):
        """Probe P5: two real property items."""
        def two(first, second):
            return case(transaction_value=900000, five_credit_factors_support_without_real_estate=True,
                        collateral=[real(item={"id": "farm", "lien_taken_in_abundance_of_caution": first}),
                                    real(item={"id": "house", "primary_security": False,
                                               "lien_taken_in_abundance_of_caution": second})])
        self.check(self.rule, NA, two(True, True))
        self.check(self.rule, "applies", two(True, False))
        self.check(self.rule, "applies", two(True, DROP))
        self.check(self.rule, "applies", two(DROP, DROP))

    def test_a_lease_of_real_property_is_not_tested_against_the_loan_amount(self):
        """Probe P4 (CEV-F05): the case has no market value of the leased interest (614.4240(u)(2))."""
        lease = dict(transaction_type="lease", exception_justification_in_file=True,
                     evaluation={"kind": "valuation"}, person={"credential": "none"})
        for amount in (200000, 5000000):
            with self.subTest(amount=amount):
                record = self.check(self.rule, UNKNOWN, one(transaction_value=amount, **lease))
                self.assertNotIn("transaction_value", record["cev_evaluation"]["exceptions_met"])
                self.assertIn("transaction_value", self.missing(record))
                self.assertNotEqual(record["compliance_result"], "Compliant")
        record = self.check(self.rule, UNKNOWN, one(transaction_value=1000000, transaction_type="lease",
                                                    repayment_depends_on_real_estate_income=False))
        self.assertNotIn("business_loan", record["cev_evaluation"]["exceptions_met"])
        self.check(self.rule, NA, case(transaction_type="lease", collateral=[personal()]))

    def test_a_loan_of_600000_with_business_loan_not_recorded(self):
        """CEV-F11: exception 2 is not met, and the rule is not does_not_apply."""
        facts = dict(transaction_value=600000, repayment_depends_on_real_estate_income=False)
        self.check(self.rule, NA, one(business_loan=True, **facts))
        for value in (DROP, False):
            record = self.check(self.rule, "applies", one(business_loan=value, **facts))
            self.assertNotIn("business_loan", record["cev_evaluation"]["exceptions_met"])

    def test_unable_to_determine(self):
        record = self.check(self.rule, UNKNOWN, case(transaction_value=DROP))
        self.assertIn("transaction_value", self.missing(record))
        self.check(self.rule, UNKNOWN, one(item={"kind": DROP}))

    def test_a_date_with_no_threshold_record(self):
        """The thresholds start on 1995-01-04 (59 FR 46725, effective by 60 FR 2683)."""
        record = self.check(self.rule, UNKNOWN, case(transaction_date="1995-01-03", transaction_value=100))
        self.assertIn("transaction_date", self.missing(record))
        self.assertIsNone(record["threshold_record"])

    def test_the_values_are_compared_from_the_start_date(self):
        for date in ("1995-01-04", "2005-06-01"):
            with self.subTest(date=date):
                self.check(self.rule, NA, case(transaction_date=date, transaction_value=250000))
                record = self.check(self.rule, "applies", case(transaction_date=date, transaction_value=250001))
                self.assertEqual(record["threshold_record"]["effective_start"], "1995-01-04")

    def test_no_exception_for_a_loan_with_no_real_property(self):
        """CEV-F14 item 2: the exceptions are for real estate-related transactions."""
        record = self.check(self.rule, NA, case(transaction_value=90000, collateral=[personal()]))
        self.assertEqual(record["cev_evaluation"]["exceptions_met"], [])

    def test_the_exception_is_documented_only_when_every_kind_is_known(self):
        """CEV-F14 item 3: an item with no recorded kind can be real property."""
        record = self.check("CEV-EXCEPTION-DOCUMENTED", UNKNOWN, case(collateral=[real(), personal(item={"kind": DROP})]))
        self.assertIn("collateral.kind", self.missing(record))

    def test_the_schema_rejects_a_state_name_and_a_staff_fee_appraiser(self):
        """CEV-F14 items 4 and 5."""
        with self.assertRaises(EvaluatorValidationError):
            evaluate_cev(one(item={"property_state": "Iowa"}))
        with self.assertRaises(EvaluatorValidationError):
            evaluate_cev(one(person={"credential_state": "Nebraska"}))
        with self.assertRaises(EvaluatorValidationError):
            evaluate_cev(one(person={"fee_appraiser": True, "is_officer_or_employee": True}))


class ExemptItemTests(CevCase):
    """A loan of $600,000 with one item that is not exempt and one exempt item with a valuation."""

    def mixed(self, first=None, **changes):
        exempt = real(item={"id": "house", "primary_security": False, "lien_taken_for_other_purpose": True},
                      evaluation={"kind": "valuation"}, person={"credential": "none"})
        return case(**{"transaction_value": 600000, "collateral": [real(**(first or {})), exempt], **changes})

    def test_the_other_item_makes_the_appraisal_necessary(self):
        self.check("CEV-APPRAISAL-REQUIRED", "applies", self.mixed())

    def test_the_appraiser_rules_read_the_first_item_only(self):
        rule = "CEV-APPRAISER-LICENSED"
        self.check(rule, SAT, self.mixed())
        self.check(rule, FAIL, self.mixed(dict(evaluation={"kind": "valuation"})))
        self.check("CEV-APPRAISER-INDEPENDENCE", SAT, self.mixed())
        self.check("CEV-APPRAISER-INTERSTATE", NA, self.mixed())
        self.check("CEV-APPRAISER-CERTIFIED", NA, self.mixed())

    def test_the_certified_rule_reads_the_first_item_only(self):
        facts = dict(transaction_value=1200000)
        self.check("CEV-APPRAISER-CERTIFIED", SAT, self.mixed(**facts))
        self.check("CEV-APPRAISER-CERTIFIED", FAIL, self.mixed(dict(person={"credential": "state_licensed"}), **facts))

    def test_a_missing_justification_fails_the_documentation_rule(self):
        rule = "CEV-EXCEPTION-DOCUMENTED"
        self.check(rule, UNKNOWN, self.mixed())
        self.check(rule, FAIL, self.mixed(exception_justification_in_file=False))
        self.check(rule, SAT, self.mixed(exception_justification_in_file=True))

    def test_an_exempt_item_with_an_appraisal_needs_no_justification(self):
        item = real(item={"id": "house", "primary_security": False, "lien_taken_for_other_purpose": True})
        self.check("CEV-EXCEPTION-DOCUMENTED", NA, case(transaction_value=600000, collateral=[real(), item]))

    def test_each_item_exempt_keeps_the_present_outcome(self):
        value = case(transaction_value=600000, exception_justification_in_file=True, collateral=[
            real(item={"lien_taken_for_other_purpose": True}, evaluation={"kind": "valuation"}, person={"credential": "none"})])
        self.check("CEV-APPRAISAL-REQUIRED", NA, value)
        self.check("CEV-APPRAISER-LICENSED", NA, value)
        self.check("CEV-EXCEPTION-DOCUMENTED", SAT, value)


class ExceptionDocumentedTests(CevCase):
    rule = "CEV-EXCEPTION-DOCUMENTED"

    def excepted(self, **changes):
        """A loan of $200,000 with a valuation in place of an appraisal."""
        facts = dict(transaction_value=200000, business_loan=False, exception_justification_in_file=True)
        return one(evaluation={"kind": "valuation"}, **{**facts, **changes})

    def test_satisfied(self):
        self.check(self.rule, SAT, self.excepted())
        self.check(self.rule, SAT, self.excepted(business_loan=True, repayment_depends_on_real_estate_income=False,
                                                 business_loan_repayment_documented=True))

    def test_not_satisfied(self):
        self.check(self.rule, FAIL, self.excepted(exception_justification_in_file=False))
        self.check(self.rule, FAIL, self.excepted(business_loan=True, repayment_depends_on_real_estate_income=False,
                                                  business_loan_repayment_documented=False))

    def test_a_named_exception_decides_which_record_is_needed(self):
        facts = dict(business_loan=True, repayment_depends_on_real_estate_income=False)
        self.check(self.rule, SAT, self.excepted(appraisal_exception_relied_on="transaction_value", **facts))
        self.check(self.rule, UNKNOWN, self.excepted(appraisal_exception_relied_on="business_loan", **facts))

    def test_unable_to_determine(self):
        self.check(self.rule, UNKNOWN, self.excepted(exception_justification_in_file=DROP))
        self.check(self.rule, UNKNOWN, self.excepted(transaction_value=DROP))
        self.check(self.rule, UNKNOWN, one(item={"kind": DROP}))

    def test_does_not_apply(self):
        self.check(self.rule, NA, case(collateral=[personal()]))
        self.check(self.rule, NA, case())
        self.check(self.rule, NA, one(transaction_value=200000))


class AppraiserTests(CevCase):
    def test_licensed(self):
        rule = "CEV-APPRAISER-LICENSED"
        self.check(rule, SAT, one(person={"credential": "state_licensed"}))
        self.check(rule, FAIL, one(evaluation={"kind": "valuation"}))
        self.check(rule, FAIL, one(person={"credential": "none"}))
        self.check(rule, FAIL, one(item={"evaluation_in_file": False, "evaluation": DROP}))
        self.check(rule, UNKNOWN, one(person={"credential": DROP}))
        self.check(rule, UNKNOWN, one(transaction_value=DROP))
        self.check(rule, NA, one(transaction_value=200000))

    def test_certified(self):
        rule = "CEV-APPRAISER-CERTIFIED"
        self.check(rule, SAT, one(transaction_value=1000001))
        self.check(rule, FAIL, one(transaction_value=1000001, person={"credential": "state_licensed"}))
        self.check(rule, FAIL, one(transaction_value=1000001, item={"evaluation_in_file": False, "evaluation": DROP}))
        self.check(rule, UNKNOWN, one(transaction_value=1000001, person={"credential": DROP}))
        self.check(rule, UNKNOWN, one(transaction_value=DROP))
        self.check(rule, NA, one(transaction_value=1000000))
        self.check(rule, NA, case(collateral=[personal()], transaction_value=2000000))

    def test_interstate(self):
        rule = "CEV-APPRAISER-INTERSTATE"
        away = {"credential_state": "NE", "state_agency_recognizes_credential": True}
        self.check(rule, SAT, one(person=away))
        self.check(rule, FAIL, one(person=away, interstate_appraisal_policy=False))
        self.check(rule, FAIL, one(person={**away, "state_agency_recognizes_credential": False}))
        self.check(rule, FAIL, one(person={**away, "qualified_for_property_type": False}))
        self.check(rule, UNKNOWN, one(person={**away, "state_agency_recognizes_credential": DROP}))
        self.check(rule, UNKNOWN, one(person={"credential_state": DROP}))
        self.check(rule, UNKNOWN, one(person=away, transaction_value=DROP))
        self.check(rule, NA, one())
        self.check(rule, NA, one(person=away, transaction_value=200000))


class EachEvaluationTests(CevCase):
    def test_written(self):
        rule = "CEV-EVALUATION-WRITTEN"
        self.check(rule, SAT, case())
        self.check(rule, FAIL, one(evaluation={"written": False}))
        self.check(rule, FAIL, one(evaluation={"kind": "not_identified"}))
        self.check(rule, FAIL, case(collateral=[real(), personal(item={"evaluation_in_file": False, "evaluation": DROP})]))
        self.check(rule, UNKNOWN, one(item={"evaluation_in_file": DROP, "evaluation": DROP}))
        self.check(rule, UNKNOWN, case(collateral=DROP))

    def test_one_failure_wins_over_an_unknown(self):
        self.check("CEV-EVALUATION-WRITTEN", FAIL,
                   case(collateral=[real(evaluation={"written": DROP}), personal(evaluation={"written": False})]))

    def test_qualified(self):
        rule = "CEV-EVALUATOR-QUALIFIED"
        self.check(rule, SAT, case())
        self.check(rule, FAIL, one(person={"qualified_for_property_type": False}))
        self.check(rule, UNKNOWN, one(person={"qualified_for_property_type": DROP}))
        self.check(rule, UNKNOWN, one(item={"evaluation_in_file": False, "evaluation": DROP}))

    def test_market_value(self):
        rule = "CEV-MARKET-VALUE"
        self.check(rule, SAT, case())
        self.check(rule, FAIL, one(evaluation={"basis_of_value": "other"}))
        self.check(rule, UNKNOWN, one(evaluation={"basis_of_value": DROP}))

    def test_report_description(self):
        rule = "CEV-REPORT-DESCRIPTION"
        self.check(rule, SAT, case())
        self.check(rule, FAIL, one(evaluation={"depth_of_analysis": False}))
        self.check(rule, FAIL, one(item={"evaluation_in_file": False, "evaluation": DROP}))
        self.check(rule, UNKNOWN, one(evaluation={"depth_of_analysis": DROP}))

    def test_report_description_needs_the_date_of_value(self):
        """CEV-F06: 614.4240(b) and (w) give a value as of a date."""
        rule = "CEV-REPORT-DESCRIPTION"
        for kind in ("appraisal", "valuation"):
            with self.subTest(kind=kind):
                self.check(rule, FAIL, one(evaluation={"kind": kind, "value_date_stated": False}))
                record = self.check(rule, UNKNOWN, one(evaluation={"kind": kind, "value_date_stated": DROP}))
                self.assertIn("evaluation.value_date_stated", self.missing(record))

    def test_report_analysis(self):
        rule = "CEV-REPORT-ANALYSIS"
        self.check(rule, SAT, case())
        self.check(rule, FAIL, one(evaluation={"marketing_period": "absent"}))
        self.check(rule, SAT, one(evaluation={"marketing_period": "not_appropriate"}))
        self.check(rule, FAIL, one(item={"evaluation_in_file": False, "evaluation": DROP}))
        self.check(rule, UNKNOWN, one(evaluation={"marketing_period": DROP}))

    def test_certification(self):
        rule = "CEV-CERTIFICATION"
        self.check(rule, SAT, case())
        record = self.check(rule, FAIL, one(evaluation={"certification_no_requested_value": False}))
        self.assertEqual(record["compliance_result"], "Non-Compliant")
        record = self.check(rule, UNKNOWN, one(evaluation={"certification_no_requested_value": DROP}))
        self.assertEqual(record["compliance_result"], "Potential Issue")


class PropertyKindTests(CevCase):
    def test_real_approaches(self):
        rule = "CEV-REAL-APPROACHES"
        self.check(rule, SAT, case())
        self.check(rule, FAIL, one(evaluation={"values_reconciled": False}))
        self.check(rule, FAIL, one(evaluation={"values_reconciled": False, "one_approach_applicable": False}))
        self.check(rule, SAT, one(evaluation={"values_reconciled": False, "one_approach_applicable": True}))
        self.check(rule, SAT, one(evaluation={"values_reconciled": DROP, "one_approach_applicable": True}))
        self.check(rule, FAIL, one(item={"evaluation_in_file": False, "evaluation": DROP}))
        self.check(rule, UNKNOWN, one(evaluation={"values_reconciled": DROP}))
        self.check(rule, UNKNOWN, one(item={"kind": DROP}))
        self.check(rule, NA, case(collateral=[personal()]))

    def test_income_capacity(self):
        rule = "CEV-REAL-INCOME-CAPACITY"
        self.check(rule, SAT, case())
        self.check(rule, SAT, one(item={"supports_principal_repayment": False, "rental_market_appeal": True,
                                        "lien_statutorily_required": True}))
        self.check(rule, FAIL, one(item={"income_capacity_developed": False}))
        self.check(rule, FAIL, one(item={"income_capacity_in_credit_analysis": False}))
        self.check(rule, UNKNOWN, one(item={"supports_principal_repayment": DROP}))
        self.check(rule, UNKNOWN, one(item={"income_capacity_developed": DROP}))
        self.check(rule, UNKNOWN, one(transaction_value=DROP))
        self.check(rule, NA, one(transaction_value=250000))
        self.check(rule, SAT, one(transaction_value=250001))
        self.check(rule, FAIL, one(transaction_value=250001, item={"income_capacity_developed": False}))
        self.check(rule, NA, one(item={"supports_principal_repayment": False}))
        self.check(rule, NA, case(collateral=[personal()]))

    def test_influences(self):
        rule = "CEV-REAL-INFLUENCES"
        self.check(rule, SAT, case())
        self.check(rule, FAIL, one(evaluation={"highest_best_use_reasoning": False}))
        self.check(rule, UNKNOWN, one(evaluation={"nonagricultural_influences_identified": DROP}))
        self.check(rule, NA, case(collateral=[intangible()]))

    def test_personal_content(self):
        rule = "CEV-PERSONAL-CONTENT"
        self.check(rule, SAT, case())
        self.check(rule, FAIL, case(collateral=[personal(evaluation={"quantity": "absent"})]))
        self.check(rule, FAIL, case(collateral=[personal(item={"evaluation_in_file": False, "evaluation": DROP})]))
        self.check(rule, UNKNOWN, case(collateral=[personal(evaluation={"condition": DROP})]))
        self.check(rule, NA, one())

    def test_personal_content_where_applicable_items(self):
        rule = "CEV-PERSONAL-CONTENT"
        absent = {"species_or_variety": "not_applicable", "measure_or_weight": "not_applicable"}
        self.check(rule, SAT, case(collateral=[personal(evaluation=absent)]))
        for name in ("species_or_variety", "measure_or_weight"):
            with self.subTest(item=name):
                self.check(rule, SAT, case(collateral=[personal(evaluation={name: "present"})]))
                self.check(rule, FAIL, case(collateral=[personal(evaluation={name: "absent"})]))
        for name in ("quality", "condition", "date_stated"):
            with self.subTest(item=name):
                self.check(rule, FAIL, case(collateral=[personal(evaluation={name: False})]))

    def test_intangible_content(self):
        rule = "CEV-INTANGIBLE-CONTENT"
        self.check(rule, SAT, case())
        self.check(rule, FAIL, case(collateral=[intangible(evaluation={"marketability_with_terms": False})]))
        self.check(rule, UNKNOWN, case(collateral=[intangible(evaluation={"marketability_with_terms": DROP})]))
        self.check(rule, NA, one())

    def test_personal_appraisal(self):
        rule = "CEV-PERSONAL-APPRAISAL"
        needed = {"appraisal_deemed_necessary": True}
        self.check(rule, SAT, case(collateral=[personal(item=needed, evaluation={"kind": "appraisal"})]))
        self.check(rule, FAIL, case(collateral=[personal(item=needed)]))
        self.check(rule, FAIL, case(collateral=[personal(item=needed, evaluation={"kind": "appraisal"},
                                                         person={"deemed_qualified_uspap": False})]))
        self.check(rule, UNKNOWN, case(collateral=[personal(item={"appraisal_deemed_necessary": DROP})]))
        self.check(rule, NA, case())
        self.check(rule, NA, one())


class IndependenceTests(CevCase):
    def test_interest(self):
        rule = "CEV-EVALUATOR-INTEREST"
        self.check(rule, SAT, case())
        self.check(rule, FAIL, one(person={"interest_in_loan_or_property": True}))
        self.check(rule, UNKNOWN, one(person={"interest_in_loan_or_property": DROP}))

    def test_interest_by_property_class(self):
        rule = "CEV-EVALUATOR-INTEREST"
        interest = {"interest_in_loan_or_property": True}
        exempt = {"lien_taken_for_other_purpose": True}
        other = {"primary_security": False}
        # Class 1: personal property, intangible property and exempt real property (614.4255(a)(1)).
        self.check(rule, FAIL, case(collateral=[personal(person=interest)]))
        self.check(rule, FAIL, case(collateral=[intangible(person=interest)]))
        self.check(rule, FAIL, one(item=exempt, person=interest))
        # Class 2: the primary security that is not exempt (614.4255(c)).
        self.check(rule, FAIL, one(person=interest))
        # Class 3: other real property that is not exempt has no interest ban.
        self.check(rule, NA, one(item=other, person=interest))
        self.check(rule, NA, one(item=other))
        # An item of class 3 does not hide the interest of an item of class 1.
        self.check(rule, FAIL, case(collateral=[real(item=other, person=interest), personal(person=interest)]))
        self.check(rule, SAT, case(collateral=[real(item=other, person=interest), personal()]))
        # The class is not recorded.
        self.check(rule, FAIL, one(item={"primary_security": DROP}, person=interest))
        self.check(rule, UNKNOWN, one(item={"primary_security": DROP}))
        self.check(rule, UNKNOWN, one(item={**other, "kind": DROP}))
        record = self.check(rule, UNKNOWN, one(item=other, transaction_value=DROP))
        self.assertIn("transaction_value", self.missing(record))

    def test_director(self):
        rule = "CEV-DIRECTOR-ROLE"
        voted = {"is_director": True, "part_in_credit_decision": True}
        self.check(rule, SAT, case())
        self.check(rule, SAT, case(collateral=[personal(person={"is_director": True})]))
        self.check(rule, FAIL, case(collateral=[personal(person=voted)]))
        self.check(rule, UNKNOWN, case(collateral=[personal(person={"is_director": True, "part_in_credit_decision": DROP})]))

    def test_director_by_property_class(self):
        rule = "CEV-DIRECTOR-ROLE"
        voted = {"is_director": True, "part_in_credit_decision": True}
        # Class 1: also exempt real property (614.4255(a)(2)-(3)).
        self.check(rule, FAIL, case(collateral=[intangible(person=voted)]))
        self.check(rule, FAIL, one(item={"lien_taken_for_other_purpose": True}, person=voted))
        # Class 2: CEV-APPRAISER-INDEPENDENCE decides.
        record = self.check(rule, NA, one(person=voted))
        self.assertEqual(outcomes(record)["CEV-APPRAISER-INDEPENDENCE"], FAIL)
        # Class 3, probe Q4: a director who appraised other real property and voted.
        self.check(rule, NA, one(item={"primary_security": False}, person=voted))
        # The class is not recorded.
        self.check(rule, FAIL, one(item={"primary_security": False}, transaction_value=DROP, person=voted))
        record = self.check(rule, UNKNOWN, one(item={"primary_security": False}, transaction_value=DROP))
        self.assertIn("transaction_value", self.missing(record))

    def test_officer(self):
        rule = "CEV-OFFICER-ROLE"
        both = {"is_officer_or_employee": True, "part_in_credit_decision": True, "fee_appraiser": False}
        self.check(rule, NA, case())
        record = self.check(rule, NA, one(person=both))
        # 614.4255(b) is no exception to 614.4255(c): CEV-APPRAISER-INDEPENDENCE fails for the primary security.
        self.assertEqual(outcomes(record)["CEV-APPRAISER-INDEPENDENCE"], FAIL)
        self.assertEqual(record["compliance_result"], "Non-Compliant")
        self.check(rule, SAT, case(collateral=[personal(person=both)]))
        no_review = {"internal_controls_require_prior_approval_or_post_review": False}
        record = self.check(rule, FAIL, case(collateral=[personal(person=both)], **no_review))
        self.assertEqual(record["compliance_result"], "Non-Compliant")
        record = self.check(rule, SAT, case(collateral=[personal(person=both)]))
        self.assertEqual(record["compliance_result"], "Compliant")
        self.check(rule, UNKNOWN, case(collateral=[personal(person=both)],
                                       internal_controls_require_prior_approval_or_post_review=DROP))
        self.check(rule, UNKNOWN, case(collateral=[personal(person={"is_officer_or_employee": True, "fee_appraiser": False,
                                                                    "part_in_credit_decision": DROP})]))
        self.check(rule, UNKNOWN, case(collateral=[real(person=both), personal(person={"is_officer_or_employee": DROP,
                                                                                       "part_in_credit_decision": True})]))

    def test_officer_by_property_class(self):
        rule = "CEV-OFFICER-ROLE"
        both = {"is_officer_or_employee": True, "part_in_credit_decision": True, "fee_appraiser": False}
        no_review = {"internal_controls_require_prior_approval_or_post_review": False}
        # Class 1: exempt real property.
        self.check(rule, SAT, one(item={"lien_taken_for_other_purpose": True}, person=both))
        self.check(rule, FAIL, one(item={"lien_taken_for_other_purpose": True}, person=both, **no_review))
        # Class 3: other real property that is not exempt has no officer ban.
        self.check(rule, NA, one(item={"primary_security": False}, person=both, **no_review))
        # The class is not recorded.
        self.check(rule, FAIL, one(item={"primary_security": False}, transaction_value=DROP, person=both, **no_review))
        record = self.check(rule, UNKNOWN, one(item={"primary_security": False}, transaction_value=DROP, person=both))
        self.assertIn("transaction_value", self.missing(record))

    def test_appraiser_independence(self):
        rule = "CEV-APPRAISER-INDEPENDENCE"
        self.check(rule, SAT, case())
        self.check(rule, FAIL, one(person={"in_marketing_lending_collection_or_credit": True}))
        self.check(rule, FAIL, one(person={"qualified_real_estate_appraiser": False}))
        self.check(rule, FAIL, one(item={"evaluation_in_file": False, "evaluation": DROP}))
        self.check(rule, UNKNOWN, one(item={"primary_security": DROP}))
        self.check(rule, UNKNOWN, one(person={"in_marketing_lending_collection_or_credit": DROP}))
        self.check(rule, NA, one(item={"primary_security": False}))
        self.check(rule, NA, one(transaction_value=200000))

    def test_part_in_the_credit_decision_fails_the_independence_rule(self):
        """Probe P1: a staff appraiser who made the credit decision on the primary security (614.4255(c))."""
        rule = "CEV-APPRAISER-INDEPENDENCE"
        both = {"is_officer_or_employee": True, "part_in_credit_decision": True, "fee_appraiser": False,
                "engaged_by": DROP}
        record = self.check(rule, FAIL, one(person=both))
        self.assertEqual(record["compliance_result"], "Non-Compliant")
        self.check(rule, UNKNOWN, one(person={"part_in_credit_decision": DROP}))

    def test_independence_is_unknown_when_it_is_not_known_that_it_applies(self):
        """Probes P3a and P3b."""
        rule = "CEV-APPRAISER-INDEPENDENCE"
        lending = {"in_marketing_lending_collection_or_credit": True}
        record = self.check(rule, UNKNOWN, one(item={"primary_security": DROP}, person=lending))  # P3a
        self.assertEqual(record["compliance_result"], "Potential Issue")
        self.assertIn("primary_security", {m["field"].split(".")[-1] for m in record["missing_facts"]})
        record = self.check(rule, UNKNOWN, one(transaction_value=DROP, person=lending))  # P3b
        self.assertEqual(record["compliance_result"], "Potential Issue")
        self.check(rule, UNKNOWN, one(item={"primary_security": DROP}, person={"qualified_real_estate_appraiser": False}))
        self.check(rule, UNKNOWN, one(transaction_value=DROP, person={"part_in_credit_decision": True}))
        self.check(rule, UNKNOWN, one(item={"primary_security": DROP, "evaluation_in_file": False, "evaluation": DROP}))
        # A recorded interest in the primary security stays a failure, and the rule does not apply to a small loan.
        self.check(rule, FAIL, one(transaction_value=DROP, person={"interest_in_loan_or_property": True}))
        self.check(rule, UNKNOWN, one(item={"primary_security": DROP}, person={"interest_in_loan_or_property": True}))
        self.check(rule, NA, one(transaction_value=200000, person=lending))

    def test_fee_appraiser(self):
        rule = "CEV-FEE-APPRAISER-ENGAGEMENT"
        self.check(rule, SAT, case())
        self.check(rule, SAT, one(person={"engaged_by": "us_government_agency"}))
        self.check(rule, FAIL, one(person={"engaged_by": "borrower"}))
        self.check(rule, FAIL, one(person={"interest_in_loan_or_property": True}))
        self.check(rule, FAIL, case(collateral=[personal(person={"engaged_by": "other_system_institution"})]))
        self.check(rule, UNKNOWN, one(person={"engaged_by": DROP}))
        self.check(rule, UNKNOWN, one(person={"fee_appraiser": DROP}))
        self.check(rule, NA, one(person={"fee_appraiser": False, "engaged_by": DROP}))
        record = self.check(rule, FAIL, one(person={"engaged_by": "borrower"}))
        self.assertEqual(record["compliance_result"], "Non-Compliant")
        record = self.check(rule, SAT, one(person={"engaged_by": "us_government_agency"}))
        self.assertEqual(record["compliance_result"], "Compliant")

    def test_purchase_role(self):
        rule = "CEV-PURCHASE-APPRAISER-ROLE"
        bought = {"transaction_type": "loan_purchase"}
        employee = {"is_officer_or_employee": True, "fee_appraiser": False}
        self.check(rule, NA, case())
        self.check(rule, SAT, one(person={**employee, "participated_in_purchase_decision": False}, **bought))
        self.check(rule, SAT, one(**bought))
        self.check(rule, FAIL, one(person={**employee, "participated_in_purchase_decision": True}, **bought))
        self.check(rule, UNKNOWN, one(person=employee, **bought))
        self.check(rule, UNKNOWN, one(transaction_type=DROP))


class MessageTests(CevCase):
    """A message states the item, the failed condition and the amounts of the record."""

    @staticmethod
    def message(record, rule_id):
        return next(r["message"] for r in record["rule_results"] if r["rule_id"] == rule_id)

    def test_a_failure_names_the_item_the_condition_and_the_amounts(self):
        licensed = real(person={"credential": "state_licensed"})
        record = self.check("CEV-APPRAISER-CERTIFIED", FAIL, case(transaction_value=1200000, collateral=[licensed]))
        text = self.message(record, "CEV-APPRAISER-CERTIFIED")
        for part in ("farm", "1,200,000", "1,000,000", "evaluator.credential"):
            self.assertIn(part, text)
        self.assertLessEqual(len(text.split()), 25)

    def test_the_required_message_gives_the_value_and_the_threshold(self):
        text = self.message(evaluate_cev(case()), "CEV-APPRAISAL-REQUIRED")
        self.assertIn("real estate-related financial transaction", text)
        self.assertIn("400,000", text)
        self.assertIn("250,000", text)

    def test_each_rule_that_needs_a_missing_fact_names_it(self):
        record = evaluate_cev(case(transaction_value=DROP))
        for rule_id in ("CEV-APPRAISAL-REQUIRED", "CEV-APPRAISER-LICENSED", "CEV-APPRAISER-CERTIFIED"):
            self.assertIn("transaction_value", self.message(record, rule_id))
        reason = next(m["reason"] for m in record["missing_facts"] if m["field"] == "transaction_value")
        self.assertIn("CEV-APPRAISER-LICENSED", reason)

    def test_a_failure_in_one_item_names_that_item(self):
        absent = personal(item={"id": "tractor", "evaluation_in_file": False})
        record = self.check("CEV-PERSONAL-CONTENT", FAIL, case(collateral=[real(), absent]))
        text = self.message(record, "CEV-PERSONAL-CONTENT")
        self.assertIn("tractor", text)
        self.assertNotIn("must", text)

    def test_a_rule_gives_one_message_for_each_outcome(self):
        texts = {self.message(evaluate_cev(value), "CEV-APPRAISER-CERTIFIED") for value in (
            case(), case(transaction_value=1200000), case(transaction_value=DROP),
            case(transaction_value=1200000, collateral=[real(person={"credential": "state_licensed"})]))}
        self.assertEqual(len(texts), 4)


class RecordTests(unittest.TestCase):
    def test_two_items_with_one_id_are_rejected(self):
        with self.assertRaisesRegex(EvaluatorValidationError, "different id"):
            evaluate_cev(case(collateral=[real(), real()]))

    def test_the_adapter_reads_cev_case(self):
        self.assertEqual(tool_arguments({"cev_case": case()})[0], {"case": case()})
        self.assertIsNone(tool_arguments({})[0])
        self.assertEqual(unavailable("no case", {})["compliance_result"], "Unable To Determine")


class SampleCaseTests(unittest.TestCase):
    """The sample cases of the fixture. The shared loan files get them in a later step."""

    @classmethod
    def setUpClass(cls):
        cls.cases = json.loads((Path(__file__).parent / "fixtures" / "regimes" / "cev.json").read_text(encoding="utf-8"))

    def test_the_failing_case(self):
        record = evaluate_cev(self.cases["fails"])
        self.assertEqual((record["final_classification"], record["compliance_result"]), ("Covered", "Non-Compliant"))
        found = outcomes(record)
        self.assertEqual((found.pop("CEV-COVERAGE"), found.pop("CEV-APPRAISAL-REQUIRED")), ("applies", UNKNOWN))
        self.assertEqual({rule_id: o for rule_id, o in found.items() if o not in (FAIL, UNKNOWN)}, {})
        self.assertEqual([m["field"] for m in record["missing_facts"] if resolve_field("cev", m["field"]).generic], [])
        self.assertEqual([r for r in outcomes(record) if resolve_rule(r).generic], [])
        examiner.render(record, "cev")  # Raises LimitError when a paragraph does not fit the word limit of the regime.

    def test_the_catalog_text_is_short(self):
        path = Path(__file__).parents[1] / "compliance_common" / "templates" / "catalog" / "cev.yaml"
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        rules = {entry["match"] for entry in data["rules"]}
        for entry in data["rules"]:
            self.assertNotIn("refer", entry, entry["match"])
            self.assertLessEqual(len(entry["requirement"].split()), 25, entry["match"])
            self.assertLessEqual(len(entry["action"].split()), 14, entry["match"])
        for entry in data["fields"]:
            self.assertIn(entry["rule"], rules, entry["match"])
            self.assertLessEqual(len(entry["label"].split()), 6, entry["match"])
            self.assertLessEqual(len(entry["why"].split()), 14, entry["match"])

    def test_the_case_that_is_not_covered(self):
        record = evaluate_cev(self.cases["not_applicable"])
        self.assertEqual((record["final_classification"], record["compliance_result"]), ("Not Covered", "Not Applicable"))


CevContractTests =contract_tests("cev", evaluate_cev, validate_cev_rule_pack, validate_cev_decision_record, cev_server, case,
                                  ("more than $250,000", "$1,000,000 or less", "more than $1,000,000", "exceeds $250,000"))


if __name__ == "__main__":
    unittest.main()

class CEVContinuityEvidenceTests(unittest.TestCase):
    def test_march_threshold_and_board_adoption_remain_distinct_from_bank_proof(self):
        from compliance_mcp.cev.current import select_valuation_limits, evaluate_revision
        result = select_valuation_limits('2027-03-03', '250000.01')
        self.assertEqual(result['outcome'], 'selected')
        self.assertTrue(result['above_licensed_threshold'])
        evidence = {'prior_version':'v1','successor_version':'v2','reason_id':'r','evidence_id':'e','document_id':'d',
                    'assigned_evaluator':'a','issuing_evaluator':'a','value_date':'2027-03-02',
                    'evidence_date':'2027-03-02','document_date':'2027-03-03','original_retained':True,
                    'independent_of_origination':True,'independent_of_approval':True,'no_financial_interest':True,
                    'prior_value':'1','successor_value':'2','calculation_changed':False,'method_changed':False,
                    'underwriting_reopened':True,'delivery_reopened':True,'market_disruption':False,
                    'unusual_without_comparables':False,'material_collateral_dispute':False,
                    'prescribed_evaluation':True,'stricter_legal_trigger_reviewed':True,
                    'qualified_independent_uspap_appraisal':True}
        result = evaluate_revision('2027-03-03', evidence)
        self.assertEqual(result['demo_board_adoption']['record_id'], 'BRD-2026-CEV-01')
        self.assertEqual(result['board_bank_approvals'], 'unverified')
        self.assertEqual(result['uspap_review'], 'met')
        evidence.pop('qualified_independent_uspap_appraisal')
        self.assertEqual(evaluate_revision('2027-03-03', evidence)['uspap_review'], 'review')
