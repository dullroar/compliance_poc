from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from compliance_mcp.records.current import evaluate_committee_record, release_committee_settings


def case():
    return {'record_class': 'committee_disposition', 'event_date': '2027-03-03',
            'disposition_date': '2027-03-03', 'disposition_final': True,
            'disposition_ref': 'ref-committee', 'disposition_version': 'ref-v1',
            'later_floors': [], 'floor_inventory_complete': True, 'legal_hold': False}


class CommitteeRecordTests(unittest.TestCase):
    def test_schedule_later_floor_and_hold_never_authorize_destruction(self):
        data = case()
        result = evaluate_committee_record(data)
        self.assertEqual(result['review_date'], '2034-03-03')
        self.assertEqual(result['destruction_authorization'], 'not_authorized')
        data['later_floors'] = [{'date': '2036-01-01', 'source_ref': 'ref-floor', 'source_version': 'ref-v1'}]
        data['legal_hold'] = True
        result = evaluate_committee_record(data)
        self.assertEqual(result['review_date'], '2036-01-01')
        self.assertEqual(result['legal_hold'], 'attested_active')
        self.assertEqual(result['legal_sufficiency'], 'not_evaluated')
        self.assertEqual(result['destruction_authorization'], 'not_authorized')

    def test_missing_wrong_and_future_triggers_hold(self):
        for key, value in [('disposition_date', None), ('disposition_date', '2027-03-04'),
                           ('disposition_date', '2024-02-29'), ('disposition_final', False),
                           ('record_class', 'loan'), ('floor_inventory_complete', False),
                           ('legal_hold', None), ('disposition_ref', '')]:
            data = case(); data[key] = value
            self.assertIsNone(evaluate_committee_record(data), key)
        data = case(); data['later_floors'] = [{'date': '2036-01-01'}]
        self.assertIsNone(evaluate_committee_record(data))
        data = case(); data['event_date'] = '2027-03-02'
        self.assertIsNone(evaluate_committee_record(data))

    def test_changed_missing_and_ambiguous_source_row(self):
        lock, setting = release_committee_settings()
        changed = deepcopy(setting); changed['rows'][0]['value'] = '8'
        with patch('compliance_mcp.records.current.release_committee_settings', return_value=(lock, changed)):
            self.assertEqual(evaluate_committee_record(case())['review_date'], '2035-03-03')
        for rows in ([], setting['rows'] * 2):
            changed = deepcopy(setting); changed['rows'] = rows
            with patch('compliance_mcp.records.current.release_committee_settings', return_value=(lock, changed)):
                self.assertIsNone(evaluate_committee_record(case()))

    def test_source_projection_mismatch_holds(self):
        original = Path.read_bytes
        def altered(path):
            raw = original(path)
            if path.name == 'lending.json':
                source = json.loads(raw)
                next(s for s in source['settings'] if s['key'] == 'lender.d21.committee_disposition_years')['rows'][0]['value'] = '8'
                return json.dumps(source).encode()
            return raw
        with patch('compliance_mcp.records.current.verify_release', return_value={'bundle_id': 'test'}), patch.object(Path, 'read_bytes', altered):
            self.assertIsNone(evaluate_committee_record(case()))


class ATRRecordTests(unittest.TestCase):
    def evidence(self):
        return {'record_class': 'origination_snapshot', 'record_purpose': 'atr_determination',
                'event_date': '2027-03-03', 'trigger_kind': 'loan_ownership_ended',
                'trigger_date': '2027-03-03', 'trigger_ref': 'ref-payoff',
                'trigger_version': 'ref-v1', 'floor_inventory_complete': True,
                'legal_hold': False, 'later_floors': [
                    {'date': '2030-03-03', 'source_ref': 'ref-floor', 'source_version': 'ref-v1'},
                    {'date': '2034-05-01', 'source_ref': 'ref-later', 'source_version': 'ref-v2'}]}

    def test_atr_attested_longest_floor_and_no_legal_or_purge_claim(self):
        from compliance_mcp.records.current import evaluate_atr_record
        result = evaluate_atr_record(self.evidence())
        self.assertEqual((result['status'], result['review_date']), ('review_scheduled', '2034-05-01'))
        self.assertEqual(result['floor_inventory'], 'attested_not_independently_verified')
        self.assertEqual(result['legal_minimum'], 'not_verified')
        self.assertEqual(result['destruction_authorization'], 'not_authorized')
        data = self.evidence(); data['later_floors'][1]['date'] = '2029-04-01'
        self.assertEqual(evaluate_atr_record(data)['review_date'], '2030-03-03')

    def test_atr_missing_mismatched_and_active_hold_never_schedule(self):
        from compliance_mcp.records.current import evaluate_atr_record
        for key, value in [('trigger_date', None), ('trigger_date', '2027-03-02'),
                           ('trigger_kind', 'committee_decision_made'), ('trigger_ref', ''),
                           ('record_class', 'committee_disposition'), ('floor_inventory_complete', False),
                           ('legal_hold', None), ('legal_hold', True), ('later_floors', []),
                           ('event_date', '2027-03-02')]:
            data = self.evidence(); data[key] = value
            with self.subTest(key=key, value=value):
                result = evaluate_atr_record(data)
                self.assertEqual(result['status'], 'hold')
                self.assertEqual(result['destruction_authorization'], 'not_authorized')
        data = self.evidence(); data['later_floors'][0]['date'] = '2027-03-02'
        self.assertEqual(evaluate_atr_record(data)['reason'], 'floor_before_trigger')
        data = self.evidence(); data['later_floors'][0]['source_version'] = ''
        self.assertEqual(evaluate_atr_record(data)['status'], 'hold')

    def test_atr_changed_or_missing_policy_and_class_anchor_hold(self):
        from compliance_mcp.records.current import evaluate_atr_record, select_setting_with_continuity
        for target in ('lender.d21.class_retention', 'lender.d21.no_automatic_purge',
                       'policy.native.retention_class_anchors'):
            def changed(root, key, day):
                found = select_setting_with_continuity(root, key, day)
                return None if key == target else found
            with self.subTest(target=target), patch('compliance_mcp.records.current.select_setting_with_continuity', side_effect=changed):
                self.assertEqual(evaluate_atr_record(self.evidence())['status'], 'hold')
        def changed_value(root, key, day):
            found = select_setting_with_continuity(root, key, day)
            return dict(found, value='unsupported') if key == 'lender.d21.longest_legal_floor' else found
        with patch('compliance_mcp.records.current.select_setting_with_continuity', side_effect=changed_value):
            self.assertEqual(evaluate_atr_record(self.evidence())['status'], 'hold')
