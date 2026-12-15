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

class D03SelectionTests(unittest.TestCase):
    def test_each_policy_mutation_and_missing_window_holds(self):
        from compliance_mcp.ecoa import current as ecoa
        evidence = {'decision_date': '2027-03-03', 'review_date': '2027-03-04',
                    'requested_amount': '425000', 'decision_amount': '400000', 'amount_conflict': False,
                    'notice_written': True, 'notice_document_id': 'notice-1', 'specific_reasons': True,
                    'lawful_reasons_reviewed': True, 'review_rights_documented': True,
                    'notice_content_reviewed': True, 'sent_date': '2027-03-03', 'delivery_date': '2027-03-04',
                    'primary_or_sole': True, 'response_status': 'pending', 'expiry_date': '2027-05-01'}
        original = ecoa.select_setting_with_continuity
        baseline = ecoa.review_counteroffer_policy(evidence)
        self.assertEqual(baseline['outcome'], 'supported_policy_only')
        self.assertEqual(len(baseline['policy_rows']), 4)
        for key in baseline['policy_rows']:
            for replacement in (None, 'unsupported'):
                def select(root, selected_key, day):
                    row = original(root, selected_key, day)
                    if selected_key != key:
                        return row
                    return None if replacement is None else dict(row, value=replacement)
                with self.subTest(key=key, replacement=replacement), patch.object(ecoa, 'select_setting_with_continuity', side_effect=select):
                    result = ecoa.review_counteroffer_policy(evidence)
                    self.assertEqual(result['outcome'], 'review_required')
                    self.assertNotIn(key, result['policy_rows'])
