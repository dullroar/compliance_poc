import unittest
from unittest.mock import patch


class CevDatedPolicyTests(unittest.TestCase):
    def test_each_policy_mutation_and_missing_window_holds(self):
        from compliance_mcp.cev import current
        keys = ("lender.d08.independent_clerical_review", "lender.d08.escalate_appraisal",
                "lender.d08.minimum_information_program", "lender.d08.secured_real_estate_evaluation",
                "lender.d08.stricter_legal_trigger", "lender.d08.board_bank_approvals")
        original = current.select_setting_with_continuity
        for target in keys:
            def changed(root, key, day):
                selected = original(root, key, day)
                return {**selected, "value": "unsupported"} if key == target and selected else selected
            with self.subTest(key=target), patch.object(current, "select_setting_with_continuity", side_effect=changed):
                result = current.evaluate_revision("2027-03-03", {})
                self.assertEqual(result["outcome"], "review_required")
                self.assertIn("Unsupported D08 policy " + target.rsplit(".", 1)[1] + ".", result["issues"])
        result = current.evaluate_revision("1900-01-01", {})
        self.assertEqual(result["outcome"], "review_required")
        for key in keys:
            self.assertIn("No effective policy row for " + key.rsplit(".", 1)[1] + ".", result["issues"])

class EligDatedPolicyTests(unittest.TestCase):
    def test_missing_and_mutated_values_hold(self):
        from compliance_mcp.elig import current
        evidence = {"event_date": "2027-03-03", "borrowers_complete": True, "borrowers": [{"id": "b",
                    "request": {"agricultural": "60", "total": "100", "as_of": "2027-03-03", "independently_reviewed": True},
                    "aggregate": {"agricultural": "60", "total": "100", "as_of": "2027-03-03", "independently_reviewed": True},
                    "part_time": {"applies": False}, "other_needs": {"applies": False}}]}
        self.assertEqual(current.evaluate_d15_screen(evidence)["overall_policy"], "met")
        original = current.select_setting_with_continuity
        keys = ("lender.d15.request_proceeds_screen", "lender.d15.aggregate_credit_screen", "lender.d15.borderline_review",
                "lender.d15.part_time_approval", "lender.d15.other_needs_cap", "lender.d15.measure_evidence",
                "lender.d15.repayment_source_verification", "lender.d15.coverage_separation")
        for target in keys:
            def changed(root, key, day):
                selected = original(root, key, day)
                return {**selected, "value": "unsupported"} if selected and key == target else selected
            with self.subTest(key=target), patch.object(current, "select_setting_with_continuity", side_effect=changed):
                self.assertEqual(current.evaluate_d15_screen(evidence)["overall_policy"], "review")
        evidence["event_date"] = "1900-01-01"
        self.assertEqual(current.evaluate_d15_screen(evidence)["overall_policy"], "review")

class LlimDatedPolicyTests(unittest.TestCase):
    def test_d16_policy_mutation_holds_warning_preserving_legal_result(self):
        from compliance_mcp.llim import d16
        from test_llim_evaluator import D16ContinuityEvidenceTest
        evidence = D16ContinuityEvidenceTest().evidence()
        self.assertEqual(d16.evaluate_d16_evidence(evidence)["policy_warning"], "within")
        original = d16.select_setting_with_continuity
        for target in ("lender.d16.separate_legal_limit", "lender.d16.exclusion_review"):
            def changed(root, key, day):
                selected = original(root, key, day)
                return {**selected, "value": "unsupported"} if selected and key == target else selected
            with self.subTest(key=target), patch.object(d16, "select_setting_with_continuity", side_effect=changed):
                result = d16.evaluate_d16_evidence(evidence)
                self.assertEqual((result["policy_warning"], result["legal_result"]), ("review", "within"))
        evidence["event_date"] = "1900-01-01"
        self.assertEqual(d16.evaluate_d16_evidence(evidence)["policy_warning"], "review")

class HvcreDatedPolicyTests(unittest.TestCase):
    def test_hvcre_dated_values_and_holds(self):
        from compliance_mcp.hvcre import current
        from test_hvcre_evaluator import case
        value = case(loan_date="2027-03-03")
        def run(recorded="2026-12-13"):
            return current.review_hvcre_current(value, "2027-03-03", recorded_date=recorded)
        baseline = run()
        self.assertEqual(baseline["lender_policy_review"]["outcome"], "supported")
        self.assertEqual(baseline["native_reference_review"]["implementation_date"], "2026-01-01")
        self.assertEqual(baseline["enhancement_review"]["base_ltv_percent"], "85")
        original = current.select_setting_with_continuity
        for key in ("lender.d25.date_scope_review", "lender.d25.material_change_review", "lender.d25.property_ltv_evidence"):
            def changed(root, selected_key, day):
                selected = original(root, selected_key, day)
                return {**selected, "value": "unsupported"} if selected and selected_key == key else selected
            with self.subTest(key=key), patch.object(current, "select_setting_with_continuity", side_effect=changed):
                self.assertEqual(run()["lender_policy_review"]["outcome"], "review")
        def changed(root, key, day):
            selected = original(root, key, day)
            if selected and key == "hvcre.appendix_a.credit_enhancement":
                return {**selected, "value": {**selected["value"], "base_ltv_percent": "84"}}
            if selected and key == "reference.hvcre.native_implementation_date":
                return {**selected, "value": "2026-01-02"}
            return selected
        with patch.object(current, "select_setting_with_continuity", side_effect=changed):
            altered = run()
        self.assertEqual(altered["enhancement_review"]["base_ltv_percent"], "84")
        self.assertEqual(altered["native_reference_review"]["implementation_date"], "2026-01-02")
        self.assertEqual(run("1900-01-01")["native_reference_review"]["outcome"], "review")
        value["loan_date"] = "1900-01-01"
        missing = run()
        self.assertEqual(missing["lender_policy_review"]["outcome"], "review")
        self.assertEqual(missing["enhancement_review"]["outcome"], "review")

class AuditorDatedPolicyTests(unittest.TestCase):
    def test_ybs_labels_mutation_and_missing_window(self):
        from compliance_mcp.auditor import review_policy
        self.assertTrue(review_policy.comparison_policy_active("2027-03-03"))
        original = review_policy.select_setting_with_continuity
        def changed(root, key, day):
            selected = original(root, key, day)
            return {**selected, "value": "unsupported"} if key == "lender.d20.ybs_labels" and selected else selected
        with patch.object(review_policy, "select_setting_with_continuity", side_effect=changed):
            self.assertFalse(review_policy.comparison_policy_active("2027-03-03"))
        self.assertFalse(review_policy.comparison_policy_active("1900-01-01"))

class YbsDatedGuidanceTests(unittest.TestCase):
    def test_selected_guidance_changes_comparison_and_missing_window_holds(self):
        from compliance_mcp.ybs import current
        from test_ybs_evaluator import YBSCurrentEvidenceTests
        fixture = YBSCurrentEvidenceTests()
        value, evidence = fixture.current_case(day="2024-06-01"), fixture.evidence()
        evidence["income"]["p1"]["assessment_date"] = "2024-05-01"
        evidence["income"]["p1"]["records_through"] = "2023-12-31"
        self.assertEqual(current.evaluate_ybs_current(value, evidence)["guidance_review"]["outcome"], "below")
        original = current.select_setting_with_continuity
        def changed(root, key, day):
            selected = original(root, key, day)
            if key == "ybs.fca.small_income_guidance" and selected:
                return {**selected, "value": {**selected["value"], "amount_usd": "100000"}}
            return selected
        with patch.object(current, "select_setting_with_continuity", side_effect=changed):
            self.assertEqual(current.evaluate_ybs_current(value, evidence)["guidance_review"]["outcome"], "at_or_above")
        value = fixture.current_case(day="2027-03-03")
        self.assertEqual(current.evaluate_ybs_current(value, fixture.evidence())["guidance_review"]["outcome"], "review")

class StockDatedPolicyTests(unittest.TestCase):
    def test_direct_allocation_dates_identity_and_policy(self):
        from compliance_mcp.stock import current
        evidence = {"event_date": "2027-03-03", "holder_ref": "ref-holder", "loan_ref": "ref-loan",
                    "loan_holder_ref": "ref-holder", "loan_as_of": "2027-03-03", "loan_source_ref": "ref-source",
                    "loan_source_version": "ref-v1", "cost_holder_ref": "ref-holder", "cost_loan_ref": "ref-loan",
                    "cost_as_of": "2027-03-03", "cost_source_ref": "ref-cost", "cost_source_version": "ref-v1",
                    "amount": "123.45", "allocated_amount": "123.45"}
        self.assertEqual(current.reconcile_direct_cost(evidence)["reconciliation"], "met")
        original = current.select_setting_with_continuity
        def changed(root, key, day):
            selected = original(root, key, day)
            return {**selected, "value": "unsupported"} if selected and key == "lender.d22.direct_cost_allocation" else selected
        with patch.object(current, "select_setting_with_continuity", side_effect=changed):
            self.assertIsNone(current.reconcile_direct_cost(evidence))
        for field, value in (("cost_loan_ref", "ref-other"), ("cost_as_of", "2027-03-02"), ("allocated_amount", "123.44")):
            self.assertIsNone(current.reconcile_direct_cost({**evidence, field: value}))
        old = {**evidence, "event_date": "1900-01-01", "loan_as_of": "1900-01-01", "cost_as_of": "1900-01-01"}
        self.assertIsNone(current.reconcile_direct_cost(old))
