"""Dated mortgage policy reader regression checks."""
import unittest
from unittest.mock import patch

from compliance_mcp.atr.current import evaluate_d17_evidence
from test_atr_current_reader import case


class D17ContinuityTests(unittest.TestCase):
    def test_supported_policy_and_missing_window(self):
        self.assertEqual(evaluate_d17_evidence(case())['reconciliation'], 'met')
        with patch('compliance_mcp.atr.current.select_setting_with_continuity', return_value=None):
            self.assertIsNone(evaluate_d17_evidence(case()))

    def test_uninterpretable_continuity_policy_holds(self):
        from compliance_mcp.atr.current import select_setting_with_continuity

        def select(root, key, event):
            if key == 'lender.d17.general_atr':
                return {'source': 'continuity', 'value': 'unsupported policy',
                        'row': {'row_id': 'test-policy'}}
            return select_setting_with_continuity(root, key, event)

        with patch('compliance_mcp.atr.current.select_setting_with_continuity', side_effect=select):
            self.assertIsNone(evaluate_d17_evidence(case()))

    def test_each_foundation_policy_mutation_holds(self):
        from compliance_mcp.atr.current import TEXT, select_setting_with_continuity

        self.assertEqual(evaluate_d17_evidence(case())['reconciliation'], 'met')
        for name in TEXT:
            with self.subTest(policy=name):
                def select(root, key, event):
                    result = select_setting_with_continuity(root, key, event)
                    if key == 'lender.d17.' + name:
                        self.assertEqual(result['source'], 'foundation')
                        return dict(result, value='unsupported changed policy')
                    return result

                with patch('compliance_mcp.atr.current.select_setting_with_continuity', side_effect=select):
                    self.assertIsNone(evaluate_d17_evidence(case()))
