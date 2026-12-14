"""Released, event-dated ECOA completed-application notice clock."""
import copy
import unittest
from unittest.mock import patch

from compliance_mcp.ecoa.current import evaluate_ecoa_current, release_settings
import test_ecoa_evaluator


class CurrentECOAClockTests(unittest.TestCase):
    def case(self, **changes):
        values = dict(business_credit=False, application_received_date='2026-10-07',
                      application_complete_date='2026-10-07', decision_date='2026-10-08',
                      notice={'sent': True, 'date': '2026-11-06', 'written': True},
                      status_inquiry={'contemplated': False})
        values.update(changes)
        return test_ecoa_evaluator.case(**values)

    def test_real_released_row_boundary_and_provenance(self):
        current = evaluate_ecoa_current(self.case())
        self.assertEqual(current['setting'], 'ecoa.action_notice_timing')
        self.assertEqual(current['row_id'], 'ecoa-action-notice-snapshot')
        self.assertEqual(current['days'], 30)
        self.assertEqual(current['rule']['outcome'], 'satisfied')
        late = evaluate_ecoa_current(self.case(notice={'sent': True, 'date': '2026-11-07', 'written': True}))
        self.assertEqual(late['rule']['outcome'], 'not_satisfied')
        self.assertEqual(current['scope'], 'completed_approval_notice_timing_only')
        self.assertEqual(current['source_reference'], 'ecfr-12-cfr-1002-9-2026-10-07')
        self.assertNotIn('authority', current['rule'])
        self.assertEqual(len(current['native_decision_id']), 64)
        lock, _ = release_settings()
        self.assertEqual(current['bundle_id'], lock['bundle_id'])

    def test_row_mutation_changes_actual_rule_outcome(self):
        lock, settings = release_settings()
        changed = copy.deepcopy(settings)
        changed['ecoa.action_notice_timing']['rows'][0]['value']['completed_application_days'] = '29'
        with patch('compliance_mcp.ecoa.current.release_settings', return_value=(lock, changed)):
            result = evaluate_ecoa_current(self.case())
        self.assertEqual(result['days'], 29)
        self.assertEqual(result['rule']['outcome'], 'not_satisfied')

    def test_event_date_scope_and_other_paths_hold(self):
        for changes in ({'application_complete_date': '2026-10-06', 'application_received_date': '2026-10-06'},
                        {'application_complete_date': '2026-10-08'}, {'application_complete_date': None},
                        {'status_inquiry': {'contemplated': True}}, {'business_credit': True},
                        {'decision_type': 'denied'}, {'decision_date': '2026-10-06'},
                        {'notice': {'sent': True, 'date': '2026-10-07'}},
                        {'review_date': '2026-10-31'}):
            with self.subTest(changes=changes):
                self.assertIsNone(evaluate_ecoa_current(self.case(**changes)))

    def test_wrong_source_semantics_and_ambiguous_rows_hold(self):
        lock, settings = release_settings()
        for mutation in ('trigger', 'overlap', 'source'):
            with self.subTest(mutation=mutation):
                changed = copy.deepcopy(settings)
                row = changed['ecoa.action_notice_timing']['rows'][0]
                if mutation == 'trigger':
                    row['value']['completed_application_trigger'] = 'different_event'
                elif mutation == 'source':
                    changed['ecoa.action_notice_timing']['reference'] = 'different-source'
                else:
                    changed['ecoa.action_notice_timing']['rows'].append(copy.deepcopy(row))
                with patch('compliance_mcp.ecoa.current.release_settings', return_value=(lock, changed)):
                    self.assertIsNone(evaluate_ecoa_current(self.case()))


class CurrentECOAProcessTests(unittest.TestCase):
    def run_cli(self, value, *args, trace=None):
        import json
        import os
        import subprocess
        import sys
        from pathlib import Path
        env = dict(os.environ)
        env.pop('COMPLIANCE_RULE_TRACE', None)
        if trace:
            env['COMPLIANCE_RULE_TRACE'] = trace
        return subprocess.run([sys.executable, '-m', 'compliance_mcp.ecoa.current_cli', *args],
                              input=json.dumps(value).encode(), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              cwd=Path(__file__).resolve().parents[1], env=env, timeout=20)

    def test_opt_in_released_result_and_scope_hold(self):
        import json
        case = CurrentECOAClockTests().case()
        result = self.run_cli(case, '--current-clock')
        self.assertEqual((result.returncode, result.stderr), (0, b''))
        output = json.loads(result.stdout)
        self.assertEqual((output['state'], output['rule']['outcome'], output['row_id']),
                         ('evaluated', 'satisfied', 'ecoa-action-notice-snapshot'))
        case['application_complete_date'] = '2026-10-08'
        result = self.run_cli(case, '--current-clock')
        self.assertEqual(json.loads(result.stdout), {'state': 'unavailable', 'reason': 'unsupported_scope_or_date'})

    def test_no_opt_in_and_trace_are_sanitized(self):
        case = CurrentECOAClockTests().case(case_id='private-case-id')
        for args, trace in (((), None), (('--current-clock',), '/tmp/trace-not-written')):
            with self.subTest(args=args, trace=trace):
                result = self.run_cli(case, *args, trace=trace)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, b'')
                self.assertEqual(result.stderr, b'ECOA clock unavailable.\n')
                self.assertNotIn(b'private-case-id', result.stderr)
