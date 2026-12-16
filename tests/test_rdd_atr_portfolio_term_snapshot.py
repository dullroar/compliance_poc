from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from compliance_mcp.atr.portfolio_term_snapshot import evaluate_portfolio_term_snapshot, release_term_snapshot

KEY = 'atr.qm.portfolio.maximum_term_months'


class PortfolioTermSnapshotTests(unittest.TestCase):
    def test_snapshot_boundary_and_scope(self):
        for term, expected in ((359, 'met'), (360, 'met'), (361, 'not_met')):
            result = evaluate_portfolio_term_snapshot('2026-12-07', term)
            self.assertEqual(result['term_condition'], expected)
            self.assertEqual(result['portfolio_qm'], 'not_evaluated')
            self.assertEqual(result['creditor_eligibility'], 'not_evaluated')
        for event, term in (('2026-12-06', 360), ('2026-12-08', 360), ('2027-03-03', 360),
                            ('2026-12-07', None), ('2026-12-07', True), ('2026-12-07', 0)):
            with self.subTest(event=event, term=term):
                self.assertIsNone(evaluate_portfolio_term_snapshot(event, term))

    def test_changed_missing_duplicate_and_wrong_scope(self):
        lock, setting = release_term_snapshot()
        for action in ('changed', 'missing', 'duplicate', 'wrong_scope', 'wrong_unit', 'longer_window'):
            changed = deepcopy(setting); rows = changed['rows']
            if action == 'changed': rows[0]['value'] = '359'
            elif action == 'missing': rows.clear()
            elif action == 'duplicate': rows.append(deepcopy(rows[0]))
            elif action == 'wrong_scope': changed['scope'] = 'other'
            elif action == 'wrong_unit': changed['unit'] = 'year'
            else: rows[0]['end'] = 'ongoing'
            with self.subTest(action=action), patch('compliance_mcp.atr.portfolio_term_snapshot.release_term_snapshot', return_value=(lock, changed)):
                result = evaluate_portfolio_term_snapshot('2026-12-07', 360)
                if action == 'changed': self.assertEqual(result['term_condition'], 'not_met')
                else: self.assertIsNone(result)

    def test_source_projection_and_operator_drift_hold(self):
        original = Path.read_bytes
        for field, value in (('operator', 'lt'), ('reference', 'other'), ('value', '359')):
            def altered(path):
                raw = original(path)
                if path.name == 'lending.json':
                    registry = json.loads(raw)
                    item = next(item for item in registry['settings'] if item['key'] == KEY)
                    if field == 'value': item['rows'][0]['value'] = value
                    else: item[field] = value
                    return json.dumps(registry).encode()
                return raw
            with self.subTest(field=field), patch('compliance_mcp.atr.portfolio_term_snapshot.verify_release', return_value={'bundle_id': 'test'}), patch.object(Path, 'read_bytes', altered):
                self.assertIsNone(evaluate_portfolio_term_snapshot('2026-12-07', 360))
