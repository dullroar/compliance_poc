"""Dated notice policy selection exercises the actual inquiry review."""
import unittest
from unittest.mock import patch

from compliance_mcp.vmi import current
import compliance_common.rdd_continuity as continuity


class D23SelectionTests(unittest.TestCase):
    def test_each_policy_mutation_and_missing_window_holds(self):
        from test_vmi_evaluator import VMICurrentContextTests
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

class D24SelectionTests(unittest.TestCase):
    def test_policy_values_and_missing_windows_hold(self):
        from compliance_mcp.mla import current as mla
        from test_mla_evaluator import MLACurrentEvidenceTests
        evidence = MLACurrentEvidenceTests().status()
        evidence.update(event_date='2027-03-03', review_date='2027-03-03', application_date='2027-03-03',
                        obligation_date='2027-03-03', check_date='2027-03-03', status_as_of_date='2027-03-03', result='not_covered')
        original = mla.select_setting_with_continuity
        baseline = mla.review_status(evidence)
        self.assertEqual(baseline['outcome'], 'not_covered')
        self.assertEqual(len(baseline['policy_rows']), 5)
        for name in baseline['policy_rows']:
            key = 'lender.d24.' + name
            for replacement in (None, 'unsupported'):
                def select(root, selected_key, day):
                    row = original(root, selected_key, day)
                    if selected_key != key:
                        return row
                    return None if replacement is None else dict(row, value=replacement)
                with self.subTest(key=key, replacement=replacement), patch.object(mla, 'select_setting_with_continuity', side_effect=select):
                    result = mla.review_status(evidence)
                    self.assertEqual(result['outcome'], 'unable_to_determine')
                    self.assertEqual(result['safe_harbor'], 'not_established')

class D21SelectionTests(unittest.TestCase):
    def test_policy_values_and_missing_windows_hold(self):
        from compliance_mcp.records import current as records
        from test_records_current_reader import case
        original = records.select_setting_with_continuity
        self.assertEqual(records.evaluate_committee_record(case())['review_date'], '2034-03-03')
        keys = ('class_retention', 'longest_legal_floor', 'holds_and_loan_life',
                'no_automatic_purge', 'missing_trigger_review')
        for name in keys:
            key = 'lender.d21.' + name
            for replacement in (None, 'unsupported'):
                def select(root, selected_key, day):
                    row = original(root, selected_key, day)
                    if selected_key != key:
                        return row
                    return None if replacement is None else dict(row, value=replacement)
                with self.subTest(key=key, replacement=replacement), patch.object(records, 'select_setting_with_continuity', side_effect=select):
                    self.assertIsNone(records.evaluate_committee_record(case()))

class FCRAScoreSelectionTests(unittest.TestCase):
    def test_score_limit_mutation_and_missing_selection(self):
        from compliance_mcp.fcra.current import review_score_factors_current
        from test_fcra_evaluator import good_case
        data = good_case()
        data.update(review_date='2027-03-06', decision_date='2027-03-03', approval_communicated_date='2027-03-03', consummation_date='2027-03-05')
        data['risk_based_pricing_notice']['date'] = '2027-03-04'
        data['cutoff']['last_calculation_date'] = '2027-01-01'
        original = continuity.select_setting_with_continuity
        result = review_score_factors_current(data)
        self.assertEqual(result['rule']['outcome'], 'satisfied')
        def select(root, key, day):
            row = original(root, key, day)
            return dict(row, value={'ordinary_maximum': '3', 'maximum_with_enquiries': '3'})
        with patch.object(continuity, 'select_setting_with_continuity', side_effect=select):
            self.assertEqual(review_score_factors_current(data)['rule']['outcome'], 'not_satisfied')
        def malformed(root, key, day):
            row = original(root, key, day)
            return dict(row, value=dict(row['value'], ordinary_maximum=3.5))
        with patch.object(continuity, 'select_setting_with_continuity', side_effect=malformed):
            self.assertIsNone(review_score_factors_current(data))
        with patch.object(continuity, 'select_setting_with_continuity', return_value=None):
            self.assertIsNone(review_score_factors_current(data))

class FCRAOtherSelectionTests(unittest.TestCase):
    def test_proxy_and_tier_mutation_and_missing_selection(self):
        from compliance_mcp.fcra import current as fcra
        from test_fcra_evaluator import good_case
        data = good_case()
        data.update(decision_date='2027-03-03', review_date='2027-03-05')
        data['cutoff']['last_calculation_date'] = '2025-03-03'
        original = continuity.select_setting_with_continuity
        self.assertEqual(fcra.review_proxy_timing_current(data)['rule']['outcome'], 'satisfied')
        def proxy(root, key, day):
            row = original(root, key, day)
            return dict(row, value=dict(row['value'], recalculation_years='1'))
        with patch.object(continuity, 'select_setting_with_continuity', side_effect=proxy):
            self.assertEqual(fcra.review_proxy_timing_current(data)['rule']['outcome'], 'not_satisfied')
        data['pricing'] = {'method': 'tiered_pricing', 'number_of_tiers': 5, 'consumer_tier': 2}
        self.assertEqual(fcra.review_tiered_pricing_current(data)['rule']['outcome'], 'does_not_apply')
        def tier(root, key, day):
            row = original(root, key, day)
            return dict(row, value=dict(row['value'], one_top_tier_maximum_tiers='5'))
        with patch.object(continuity, 'select_setting_with_continuity', side_effect=tier):
            self.assertEqual(fcra.review_tiered_pricing_current(data)['rule']['outcome'], 'applies')
        with patch.object(continuity, 'select_setting_with_continuity', return_value=None):
            self.assertIsNone(fcra.review_proxy_timing_current(data))
            self.assertIsNone(fcra.review_tiered_pricing_current(data))

    def test_information_request_mutation_and_missing_selection(self):
        from compliance_mcp.fcra import current as fcra
        from test_fcra_evaluator import third_party_case, affiliate_case
        data = third_party_case()
        data.update(decision_date='2027-03-03', review_date='2027-03-30', action_communicated_date='2027-03-03')
        data['third_party'].update(right_disclosure_date='2027-03-03', consumer_learned_date='2027-03-03',
                                   request_received_date='2027-03-13', reasons_disclosure_date='2027-03-20')
        original = continuity.select_setting_with_continuity
        self.assertEqual(fcra.review_information_request_current(data, 'third_party')['rule']['outcome'], 'satisfied')
        def changed(root, key, day):
            row = original(root, key, day)
            return dict(row, value=dict(row['value'], third_party_request_days='5'))
        with patch.object(continuity, 'select_setting_with_continuity', side_effect=changed):
            self.assertEqual(fcra.review_information_request_current(data, 'third_party')['rule']['outcome'], 'does_not_apply')
        data = affiliate_case()
        data.update(decision_date='2027-03-03', review_date='2027-04-20', action_communicated_date='2027-03-03')
        data['affiliate_information'].update(notice_date='2027-03-03', request_received_date='2027-03-10', disclosure_date='2027-04-09')
        self.assertEqual(fcra.review_information_request_current(data, 'affiliate')['rule']['outcome'], 'satisfied')
        def changed_affiliate(root, key, day):
            row = original(root, key, day)
            return dict(row, value=dict(row['value'], affiliate_disclosure_days='20'))
        with patch.object(continuity, 'select_setting_with_continuity', side_effect=changed_affiliate):
            self.assertEqual(fcra.review_information_request_current(data, 'affiliate')['rule']['outcome'], 'not_satisfied')
        with patch.object(continuity, 'select_setting_with_continuity', return_value=None):
            self.assertIsNone(fcra.review_information_request_current(data, 'affiliate'))
            self.assertIsNone(fcra.review_information_request_current(data, 'third_party'))
