from copy import deepcopy
import unittest
from unittest.mock import patch
from compliance_mcp.timing.current import evaluate_creditor_day, release_calendar_settings


def case():
    return {'event_date': '2027-03-03', 'closure_dates': [], 'closures_complete': True,
            'calendar_ref': 'ref-calendar', 'calendar_version': 'ref-v1'}


class CreditorDayTests(unittest.TestCase):
    def test_weekday_weekend_and_attested_closure(self):
        data = case()
        self.assertTrue(evaluate_creditor_day(data)['creditor_open_day'])
        data['closure_dates'] = ['2027-03-03']
        result = evaluate_creditor_day(data)
        self.assertFalse(result['creditor_open_day'])
        self.assertEqual(result['precise_business_day'], 'not_evaluated')
        self.assertEqual(result['clock_reset'], 'not_evaluated')
        data['event_date'] = '2027-03-06'
        self.assertFalse(evaluate_creditor_day(data)['creditor_open_day'])

    def test_missing_and_duplicate_calendar_evidence_holds(self):
        for key, value in [('closures_complete', False), ('calendar_ref', ''),
                           ('closure_dates', ['2027-03-03', '2027-03-03']), ('event_date', '2027-03-02')]:
            data = case(); data[key] = value
            self.assertIsNone(evaluate_creditor_day(data))

    def test_changed_missing_and_ambiguous_setting_holds(self):
        lock, settings = release_calendar_settings()
        for key, alternate in (
            ('lender.d19.creditor_open_days', 'Monday through Saturday'),
            ('lender.d19.holidays_closures', 'count observed holidays as open'),
            ('lender.d19.precise_calendar_separate', 'use the creditor calendar for precise days'),
        ):
            self.assertEqual(evaluate_creditor_day(case())['policy_rows'][key], settings[key]['rows'][0]['id'])
            for mutation in ('changed', 'missing', 'duplicate'):
                with self.subTest(key=key, mutation=mutation):
                    changed = deepcopy(settings)
                    rows = changed[key]['rows']
                    if mutation == 'changed':
                        rows[0]['value'] = alternate
                    elif mutation == 'missing':
                        rows.clear()
                    else:
                        rows.append(deepcopy(rows[0]))
                    with patch('compliance_mcp.timing.current.release_calendar_settings', return_value=(lock, changed)):
                        self.assertIsNone(evaluate_creditor_day(case()))

    def test_source_mismatch_holds(self):
        import json
        from pathlib import Path
        original = Path.read_bytes
        def altered(path):
            raw = original(path)
            if path.name == 'lending.json':
                source = json.loads(raw)
                next(s for s in source['settings'] if s['key'] == 'lender.d19.creditor_open_days')['rows'][0]['value'] = 'Monday through Saturday'
                return json.dumps(source).encode()
            return raw
        with patch('compliance_mcp.timing.current.verify_release', return_value={'bundle_id': 'test'}), patch.object(Path, 'read_bytes', altered):
            self.assertIsNone(evaluate_creditor_day(case()))
