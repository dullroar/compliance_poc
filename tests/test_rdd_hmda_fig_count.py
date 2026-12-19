from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from compliance_mcp.hmda.fig_denial_count import review_denial_reason_count, release_fig_count_settings

FIG = 'hmda.fig.overview_by_reporting_year'
MAXIMUM = 'hmda.fig.maximum_denial_reasons'


class FigCountTests(unittest.TestCase):
    def test_year_specific_guide_and_count(self):
        for year in (2026, 2027):
            for count, expected in ((4, 'within_maximum'), (5, 'over_maximum')):
                result = review_denial_reason_count(year, count)
                self.assertEqual(result['count_result'], expected)
                self.assertEqual(result['fig_row'], f'hmda-fig-overview-{year}')
                self.assertEqual(result['maximum_row'], f'hmda-denial-reasons-{year}')
                self.assertEqual(result['filing'], 'not_performed')
                self.assertEqual(result['regulator_acceptance'], 'not_evaluated')
        for year, count in ((2025, 4), (2028, 4), (True, 4), (2027, None), (2027, -1), (2027, True)):
            self.assertIsNone(review_denial_reason_count(year, count))

    def test_changed_missing_duplicate_and_year_boundary(self):
        lock, settings = release_fig_count_settings()
        for key in (FIG, MAXIMUM):
            for action in ('changed', 'missing', 'duplicate'):
                changed = deepcopy(settings); rows = changed[key]['rows']
                if action == 'changed':
                    if key == FIG: rows[1]['value']['sha256'] = '0' * 64
                    else: rows[1]['value'] = '3'
                elif action == 'missing': rows.pop(1)
                else: rows.append(deepcopy(rows[1]))
                with self.subTest(key=key, action=action), patch('compliance_mcp.hmda.fig_denial_count.release_fig_count_settings', return_value=(lock, changed)):
                    result = review_denial_reason_count(2027, 4)
                    if key == MAXIMUM and action == 'changed': self.assertEqual(result['count_result'], 'over_maximum')
                    else: self.assertIsNone(result)
                    self.assertEqual(review_denial_reason_count(2026, 4)['count_result'], 'within_maximum')

    def test_registry_projection_mismatch_holds_each_key(self):
        original = Path.read_bytes
        for key in (FIG, MAXIMUM):
            def altered(path):
                raw = original(path)
                if path.name == 'lending.json':
                    registry = json.loads(raw); row = next(item for item in registry['settings'] if item['key'] == key)['rows'][1]
                    if key == FIG: row['value']['sha256'] = '0' * 64
                    else: row['value'] = '3'
                    return json.dumps(registry).encode()
                return raw
            with self.subTest(key=key), patch('compliance_mcp.hmda.fig_denial_count.verify_release', return_value={'bundle_id': 'test'}), patch.object(Path, 'read_bytes', altered):
                self.assertIsNone(review_denial_reason_count(2027, 4))
