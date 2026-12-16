"""Evidence for the narrow one-sided AUD-AGENTS architecture distinction."""
import json
import os
from pathlib import Path
import subprocess
import unittest

from compliance_common.pack import load_yaml
from compliance_mcp.auditor import evaluate_auditor

ROOT = Path(__file__).resolve().parents[1]


def outcome(record):
    return next(r['outcome'] for r in record['rule_results'] if r['rule_id'] == 'AUD-AGENTS')


class ExpectedAgentDutyTests(unittest.TestCase):
    def test_complete_missing_and_added_agent(self):
        expected = load_yaml(ROOT / 'compliance_mcp/auditor/pack/thresholds.yaml')['expected_agents']
        self.assertIn('ecoa', expected)
        base = {'classification': 'Covered', 'compliance_result': 'Compliant', 'rules': []}
        results = {name: dict(base) for name in expected}
        self.assertEqual(outcome(evaluate_auditor({'results': results})), 'satisfied')
        missing = dict(results); missing.pop('ecoa')
        result = evaluate_auditor({'results': missing, 'expected_agents': ['hmda']})
        self.assertEqual(outcome(result), 'unable_to_determine')
        self.assertIn('ecoa', result['auditor_evaluation']['agents_missing'])
        result = evaluate_auditor({'results': results, 'expected_agents': ['additional']})
        self.assertEqual(outcome(result), 'unable_to_determine')
        self.assertIn('additional', result['auditor_evaluation']['agents_missing'])

    def test_pinned_los_architecture_distinguishes_determinations_from_agent_execution(self):
        los = os.environ.get('RDD_LOS_REPO')
        if not los:
            self.skipTest('requires the clean Foundation-pinned LOS checkout')
        manifest = json.loads((ROOT / 'suite_data/manifest.json').read_text())
        pin = manifest['core']['native_pins']['los']
        self.assertEqual(subprocess.check_output(['git', '-C', los, 'rev-parse', 'HEAD'], text=True).strip(), pin)
        self.assertEqual(subprocess.check_output(['git', '-C', los, 'status', '--porcelain', '--untracked-files=all'], text=True), '')
        issue = (Path(los) / 'docs/spec/issues/audit-cross-regime-evidence.md').read_text()
        self.assertIn('not the sibling\'s set of independent case objects and agent records', issue)
        self.assertIn('not a failed execution or a violation', issue)
        self.assertIn('No minimum count establishes completeness or a clean result', issue)
