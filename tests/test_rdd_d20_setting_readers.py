"""The D20 comparison reader consumes each exact released setting fail-closed."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from compliance_common import rdd_continuity
from compliance_mcp.auditor import review_policy

ROOT = Path(__file__).resolve().parents[1]
KEYS = (
    'lender.d20.comparison_identity',
    'lender.d20.comparison_measure_event_version',
    'lender.d20.distinct_states',
    'lender.d20.no_unresolved_pass',
    'lender.d20.auditor_independent',
)


class D20SettingReaders(unittest.TestCase):
    def test_released_policy_and_date_boundary(self):
        self.assertTrue(review_policy.comparison_policy_active('2027-03-03'))
        self.assertFalse(review_policy.comparison_policy_active('2027-03-02'))
        self.assertFalse(review_policy.comparison_policy_active('not-a-date'))

    def test_each_changed_missing_and_ambiguous_setting_holds(self):
        registry = json.loads((ROOT / 'suite_data/config/lending.json').read_text())
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target = root / 'suite_data/config/lending.json'
            target.parent.mkdir(parents=True)
            # Give both readers the same mutable registry for the five independent policy checks.
            with (patch.object(review_policy, 'REPO_ROOT', root),
                  patch.object(review_policy, 'verify_release'),
                  patch.object(rdd_continuity, 'verified_lending_registry',
                               side_effect=lambda path: json.loads((path / 'suite_data/config/lending.json').read_text()))):
                target.write_text(json.dumps(registry))
                self.assertTrue(review_policy.comparison_policy_active('2027-03-03'))
                for key in KEYS:
                    for mode in ('changed', 'missing', 'ambiguous'):
                        changed = copy.deepcopy(registry)
                        setting = next(s for s in changed['settings'] if s['key'] == key)
                        if mode == 'changed': setting['rows'][0]['value'] = 'unsupported-change'
                        elif mode == 'missing': changed['settings'].remove(setting)
                        else: setting['rows'].append(copy.deepcopy(setting['rows'][0]))
                        target.write_text(json.dumps(changed))
                        with self.subTest(key=key, mode=mode):
                            self.assertFalse(review_policy.comparison_policy_active('2027-03-03'))
