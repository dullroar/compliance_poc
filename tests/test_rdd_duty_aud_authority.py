"""Evidence for AUD-AUTHORITY and the pinned LOS authority-registry boundary."""
import copy
import json
import os
from pathlib import Path
import subprocess
import unittest

from compliance_common.assemble import assemble
from compliance_mcp.auditor import evaluate_auditor
from compliance_mcp.ecoa import evaluate_ecoa
from compliance_mcp.ecoa.adapter import extras
from agent_prompts import AGENTS

ROOT = Path(__file__).resolve().parents[1]


def outcome(result):
    return next(r['outcome'] for r in result['rule_results'] if r['rule_id'] == 'AUD-AUTHORITY')


class AuthorityDutyTests(unittest.TestCase):
    def test_native_authority_result_and_changed_source(self):
        loan = json.loads((ROOT / 'sample_loan.json').read_text())
        decision = evaluate_ecoa(loan['ecoa_case'])
        assembled = assemble(AGENTS['ecoa'], decision, {}, extras(decision))
        # The auditor takes agent results through its native adapter.
        from compliance_mcp.auditor.adapter import tool_arguments
        args, reason = tool_arguments({'loan_data': loan, 'agent_results': {'ecoa': assembled}})
        self.assertIsNotNone(args, reason)
        self.assertEqual(outcome(evaluate_auditor(args['case'])), 'satisfied')
        changed = copy.deepcopy(assembled)
        self.assertTrue(changed['authorities'])
        changed['authorities'][0]['source_sha256'] = '0' * 64
        args, reason = tool_arguments({'loan_data': loan, 'agent_results': {'ecoa': changed}})
        self.assertIsNotNone(args, reason)
        self.assertEqual(outcome(evaluate_auditor(args['case'])), 'not_satisfied')

    def test_pinned_los_has_no_equivalent_authority_id_registry(self):
        los = os.environ.get('RDD_LOS_REPO')
        if not los:
            self.skipTest('requires the clean Foundation-pinned LOS checkout')
        pin = json.loads((ROOT / 'suite_data/manifest.json').read_text())['core']['native_pins']['los']
        self.assertEqual(subprocess.check_output(['git', '-C', los, 'rev-parse', 'HEAD'], text=True).strip(), pin)
        self.assertEqual(subprocess.check_output(['git', '-C', los, 'status', '--porcelain', '--untracked-files=all'], text=True), '')
        issue = (Path(los) / 'docs/spec/issues/audit-cross-regime-evidence.md').read_text()
        self.assertIn('no separate registry of authority IDs equivalent to the sibling pack', issue)
        self.assertIn('unknown configured rule ID is different from a citation string', issue)
