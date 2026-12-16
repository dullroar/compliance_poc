from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from compliance_mcp.hvcre.current_adoption import review_adoption_date, release_adoption_setting

KEY = 'lender.d25.guidance_adoption_date'


class AdoptionTests(unittest.TestCase):
    def test_active_origination_and_historical_hold(self):
        for day in ('2026-01-01', '2027-03-03'):
            result = review_adoption_date(day)
            self.assertEqual(result['adoption_result'], 'applies')
            self.assertEqual(result['hvcre_classification'], 'not_evaluated')
            self.assertEqual(result['materiality'], 'not_evaluated')
        self.assertIsNone(review_adoption_date('2025-12-31', True, '2026-03-01'))
        self.assertIsNone(review_adoption_date('2026-01-01', True, '2025-12-31'))
        self.assertIsNone(review_adoption_date('2026-01-01', False, '2026-02-01'))

    def test_changed_missing_duplicate_and_native_cutoff(self):
        lock, setting = release_adoption_setting()
        changed = deepcopy(setting); changed['rows'][0]['value'] = '2026-02-01'
        with patch('compliance_mcp.hvcre.current_adoption.release_adoption_setting', return_value=(lock, changed)):
            self.assertEqual(review_adoption_date('2026-01-15', False)['adoption_result'], 'does_not_apply')
            self.assertEqual(review_adoption_date('2026-01-15', True, '2026-02-01')['adoption_result'], 'applies')
            self.assertEqual(review_adoption_date('2026-01-15')['adoption_result'], 'unable_to_determine')
        for action in ('missing', 'duplicate', 'unknown'):
            changed = deepcopy(setting)
            if action == 'missing': changed['rows'].clear()
            elif action == 'duplicate': changed['rows'].append(deepcopy(changed['rows'][0]))
            else: changed['rows'][0]['status'] = 'unknown'
            with self.subTest(action=action), patch('compliance_mcp.hvcre.current_adoption.release_adoption_setting', return_value=(lock, changed)):
                self.assertIsNone(review_adoption_date('2027-03-03'))

    def test_registry_projection_drift(self):
        original = Path.read_bytes
        def altered(path):
            raw = original(path)
            if path.name == 'lending.json':
                registry = json.loads(raw)
                next(item for item in registry['settings'] if item['key'] == KEY)['rows'][0]['value'] = '2026-02-01'
                return json.dumps(registry).encode()
            return raw
        with patch('compliance_mcp.hvcre.current_adoption.verify_release', return_value={'bundle_id': 'test'}), patch.object(Path, 'read_bytes', altered):
            self.assertIsNone(review_adoption_date('2027-03-03'))
