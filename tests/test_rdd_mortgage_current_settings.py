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

class ATRReferenceTests(unittest.TestCase):
    def test_review_date_and_mutated_tolerances(self):
        from compliance_mcp.atr.continuity import evaluate_native_agreement_current
        from test_atr_evaluator import good_case
        for measure, value, key in (
            ('debt_to_income', 35.04, 'reference.atr.native_dti_agreement_tolerance_points'),
            ('residual_income', 6499.6, 'reference.atr.native_residual_agreement_tolerance_dollars'),
        ):
            with self.subTest(measure=measure):
                data = good_case()
                data.update(review_date='2026-12-09', consummation_date='2025-01-01',
                            total_monthly_income=10000, total_monthly_debt_obligations=3500,
                            dti={'measure': measure, 'value': value})
                self.assertEqual(evaluate_native_agreement_current(data)['status'], 'satisfied')
                from compliance_mcp.atr.continuity import select_setting_with_continuity
                def select(root, setting, day):
                    result = select_setting_with_continuity(root, setting, day)
                    return dict(result, value='0.01') if setting == key and result else result
                with patch('compliance_mcp.atr.continuity.select_setting_with_continuity', side_effect=select):
                    self.assertEqual(evaluate_native_agreement_current(data)['status'], 'review_required')
                data['review_date'] = '2020-01-01'
                self.assertEqual(evaluate_native_agreement_current(data)['status'], 'review')

class TRIDPolicyTests(unittest.TestCase):
    def test_revision_policy_each_mutation_and_missing(self):
        from compliance_mcp.trid.current import evaluate_revision_policy, select_setting_with_continuity
        evidence = {'event_at': '2027-03-03T12:00:00-07:00', 'event_verified': True,
                    'original_terms_ref': 'ref-terms', 'rounded_aggregate_only': False}
        self.assertEqual(evaluate_revision_policy(evidence)['status'], 'recorded_not_independently_verified')
        for key in ('lender.d19.event_time_revision', 'lender.d19.no_automatic_reset'):
            for changed in ('unsupported', None):
                with self.subTest(key=key, changed=changed):
                    def select(root, setting, day):
                        row = select_setting_with_continuity(root, setting, day)
                        return (dict(row, value=changed) if changed else None) if setting == key else row
                    with patch('compliance_mcp.trid.current.select_setting_with_continuity', side_effect=select):
                        self.assertEqual(evaluate_revision_policy(evidence)['status'], 'review')
        evidence['rounded_aggregate_only'] = True
        self.assertEqual(evaluate_revision_policy(evidence)['status'], 'review')

    def test_native_weekday_recorded_date_mutation_and_missing(self):
        from compliance_mcp.trid.current import evaluate_native_weekday, select_setting_with_continuity
        evidence = {'event_date': '2027-03-06', 'recorded_date': '2026-12-13'}
        self.assertFalse(evaluate_native_weekday(evidence)['native_weekday_open'])
        def select(root, key, day):
            row = select_setting_with_continuity(root, key, day)
            return dict(row, value=row['value'] + [{'day': 'sat'}])
        with patch('compliance_mcp.trid.current.select_setting_with_continuity', side_effect=select):
            self.assertTrue(evaluate_native_weekday(evidence)['native_weekday_open'])
        evidence['recorded_date'] = '2020-01-01'
        self.assertEqual(evaluate_native_weekday(evidence)['status'], 'review')

class DeadlineTests(unittest.TestCase):
    def test_determination_window_and_duration_mutation(self):
        from compliance_mcp.timing.current import evaluate_not_closed_deadline, select_setting_with_continuity
        evidence = {'determination_date': '2027-03-03', 'determination_verified': True,
                    'review_date': '2027-04-03', 'notice_date': '2027-04-02', 'notice_verified': True}
        self.assertEqual(evaluate_not_closed_deadline(evidence)['status'], 'satisfied')
        def select(root, key, day):
            found = select_setting_with_continuity(root, key, day)
            return dict(found, value=dict(found['value'], clock='29 days'))
        with patch('compliance_mcp.timing.current.select_setting_with_continuity', side_effect=select):
            self.assertEqual(evaluate_not_closed_deadline(evidence)['status'], 'not_satisfied')
        evidence['determination_date'] = '2020-01-01'
        self.assertEqual(evaluate_not_closed_deadline(evidence)['status'], 'review')

class HPMLPolicyTests(unittest.TestCase):
    def test_current_policy_facts_are_committed_and_hold_independently(self):
        import hashlib
        import json
        from compliance_common.rdd_continuity import select_setting_with_continuity
        from compliance_mcp.hpml.rules import evaluate_hpml_current
        from compliance_mcp.hpml import validate_hpml_decision_record
        from test_hpml_evaluator import case
        data = case(rate_set_date='2027-03-03', consummation_date='2027-03-04',
                    review_date='2027-03-05', escrow_exemption='none')
        def checks(result):
            return {item['field']: item['value'] for item in result['facts_used']
                    if item['field'].startswith(('lender.d09.', 'lender.d10.'))}
        def verify(result):
            validate_hpml_decision_record(result)
            body = {k: v for k, v in result.items() if k not in ('decision_id', 'evaluation_timestamp')}
            digest = hashlib.sha256(json.dumps(body, sort_keys=True, default=str, separators=(',', ':')).encode()).hexdigest()
            self.assertEqual(result['decision_id'], digest)
        baseline = evaluate_hpml_current(data)
        verify(baseline)
        original = checks(baseline)
        self.assertEqual(len(original), 9)
        self.assertEqual(original['lender.d09.default_exemption']['status'], 'supported')
        self.assertEqual(original['lender.d09.qm_separate']['status'], 'review')
        for key in original:
            for missing in (False, True):
                with self.subTest(key=key, missing=missing):
                    def select(root, setting, day):
                        row = select_setting_with_continuity(root, setting, day)
                        return (None if missing else dict(row, value='unsupported')) if setting == key else row
                    with patch('compliance_common.rdd_continuity.select_setting_with_continuity', side_effect=select):
                        result = evaluate_hpml_current(data)
                    verify(result)
                    actual = checks(result)
                    self.assertEqual(actual[key]['status'], 'review')
                    self.assertEqual(actual[key]['reason'], 'no applicable policy window' if missing else 'unsupported policy text')
                    self.assertNotEqual(result['decision_id'], baseline['decision_id'])
                    self.assertTrue(all(actual[k] == original[k] for k in original if k != key))
                    self.assertEqual(result['final_classification'], baseline['final_classification'])

    def test_policy_clocks_are_transaction_dates_not_review_date(self):
        from compliance_mcp.hpml.rules import evaluate_hpml_current
        from test_hpml_evaluator import case
        data = case(rate_set_date='2027-03-03', consummation_date='2027-03-04', review_date='2020-01-01', escrow_exemption='none')
        checks = {x['field']: x['value'] for x in evaluate_hpml_current(data)['facts_used'] if x['field'].startswith('lender.d')}
        self.assertEqual(checks['lender.d09.default_exemption']['event_date'], '2027-03-04')
        self.assertEqual(checks['lender.d10.apor_product_date']['event_date'], '2027-03-03')
        self.assertEqual(checks['lender.d09.default_exemption']['reason'], 'policy event follows review cutoff')

    def test_conflicting_limit_does_not_support_policy(self):
        from compliance_mcp.hpml.rules import evaluate_hpml_current
        from test_hpml_evaluator import case, REF
        data = case(rate_set_date='2026-10-07', consummation_date='2027-03-04', review_date='2027-03-05',
                    principal_obligation=900000, apr=7.75, units=1,
                    pricing_product={'amortization_type': 'fixed', 'term_years': 30},
                    apor_reference={**REF, 'table_date': '2026-10-01', 'source': 'synthetic'},
                    property_state_fips='15', property_county_fips='003')
        # Policy rows are selected at rate set, so substitute applicable policy windows
        # without changing the evaluator's released county evidence.
        from compliance_common.rdd_continuity import select_setting_with_continuity
        def select(root, key, day):
            return select_setting_with_continuity(root, key, '2027-03-03' if key.startswith('lender.d10.') else day)
        def checks(result):
            return {x['field']: x['value'] for x in result['facts_used'] if x['field'].startswith('lender.d10.')}
        with patch('compliance_common.rdd_continuity.select_setting_with_continuity', side_effect=select):
            accepted = checks(evaluate_hpml_current(data))
            conflict = checks(evaluate_hpml_current({**data, 'applicable_conforming_limit': 1000000,
                                                       'conforming_limit_source': 'synthetic'}))
        self.assertEqual(accepted['lender.d10.rate_set_limit']['status'], 'supported')
        self.assertEqual(conflict['lender.d10.rate_set_limit']['status'], 'review')
        self.assertIn('conflicts', conflict['lender.d10.verified_sources']['reason'])
        self.assertIn('independent annual source', accepted['lender.d10.verified_sources']['reason'])
