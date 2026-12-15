"""Dated notice policy selection exercises the actual inquiry review."""
import unittest
from unittest.mock import patch

from compliance_mcp.vmi import current
from test_vmi_evaluator import VMICurrentContextTests
import compliance_common.rdd_continuity as continuity


class D23SelectionTests(unittest.TestCase):
    def test_each_policy_mutation_and_missing_window_holds(self):
        evidence = VMICurrentContextTests().evidence()
        original = continuity.select_setting_with_continuity
        self.assertEqual(current.review_inquiry_context(evidence)['outcome'], 'supported')
        keys = list(current.review_inquiry_context(evidence)['policy_rows'])
        self.assertEqual(len(keys), 7)
        for key in keys:
            for replacement in (None, 'unsupported'):
                def select(root, selected_key, day):
                    row = original(root, selected_key, day)
                    if selected_key != key:
                        return row
                    return None if replacement is None else dict(row, value=replacement)
                with self.subTest(key=key, replacement=replacement), patch.object(continuity, 'select_setting_with_continuity', side_effect=select):
                    result = current.review_inquiry_context(evidence)
                    self.assertEqual(result['outcome'], 'review_required')
                    self.assertNotIn(key, result['policy_rows'])
