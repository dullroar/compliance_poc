import unittest
from unittest.mock import patch

from compliance_mcp.hvcre import current
from test_hvcre_evaluator import case
from evaluator_contract import outcomes


class CurrentD25PolicyTests(unittest.TestCase):
    def setUp(self):
        self.case = case(loan_date='2027-03-03', material_change_after_closing=False)
        self.original = current.select_setting_with_continuity

    def run_review(self):
        return current.review_hvcre_current(self.case, '2027-03-03')

    def test_each_selected_policy_controls_affected_finding(self):
        baseline = self.run_review()
        self.assertEqual(baseline['transition_review']['outcome'], 'supported')
        self.assertEqual(baseline['ltv_review']['outcome'], 'within_limit')
        for key, finding in (('lender.d25.date_scope_review', 'transition_review'),
                             ('lender.d25.material_change_review', 'transition_review'),
                             ('lender.d25.property_ltv_evidence', 'ltv_review')):
            for missing in (False, True):
                def altered(root, selected_key, day, **kwargs):
                    selected = self.original(root, selected_key, day, **kwargs)
                    if selected_key == key:
                        return None if missing else {**selected, 'value': 'unsupported'}
                    return selected
                with self.subTest(key=key, missing=missing), patch.object(current, 'select_setting_with_continuity', side_effect=altered):
                    result = self.run_review()
                    self.assertEqual(result[finding]['outcome'], 'review_required')
                    sibling = 'ltv_review' if finding == 'transition_review' else 'transition_review'
                    self.assertEqual(result[sibling]['outcome'], baseline[sibling]['outcome'])
                    self.assertEqual(outcomes(result['historical_native_decision']), outcomes(baseline['historical_native_decision']))
                    self.assertEqual(result['ltv_review']['recorded_property']['ltv_ratio'], 70)
                    self.assertEqual(result['transition_review']['recorded_dates']['loan_date'], '2027-03-03')
                    if finding == 'transition_review':
                        self.assertEqual(result[finding]['legal_boundary'], baseline[finding]['legal_boundary'])
                        self.assertEqual(result[finding]['adoption'], baseline[finding]['adoption'])
                    else:
                        self.assertEqual(result[finding]['limit'], '80')

    def test_material_change_date_and_conflicts_remain_review(self):
        self.case.update(loan_date='2024-12-01', material_change_after_closing=True)
        for day, boundary, native in (('2024-12-31', 'before', 'does_not_apply'),
                                      ('2025-01-01', 'on_or_after', 'applies'),
                                      ('2025-01-02', 'on_or_after', 'applies')):
            self.case['material_change_date'] = day
            result = self.run_review()
            self.assertEqual(result['transition_review']['outcome'], 'review_required')
            self.assertEqual(result['transition_review']['exposure_legal_boundary'], boundary)
            self.assertEqual(outcomes(result['historical_native_decision'])['HVCRE-EFFECTIVE'], native)
        for day in (None, '2024-11-30', '2027-03-04'):
            self.case['material_change_date'] = day
            result = self.run_review()['transition_review']
            self.assertEqual(result['outcome'], 'review_required')
            self.assertNotIn('exposure_date', result)
        self.case.update(material_change_after_closing=False, material_change_date='2025-01-02')
        result = self.run_review()['transition_review']
        self.assertEqual(result['outcome'], 'review_required')
        self.assertIn('Material change date conflicts with the recorded absence of a change.', result['issues'])

    def test_same_day_material_change_stays_held(self):
        self.case.update(material_change_after_closing=True, material_change_date='2027-03-03')
        transition = self.run_review()['transition_review']
        self.assertEqual(transition['exposure_date'], '2027-03-03')
        self.assertEqual(transition['outcome'], 'review_required')
