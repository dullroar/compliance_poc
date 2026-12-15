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
