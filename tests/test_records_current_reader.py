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
