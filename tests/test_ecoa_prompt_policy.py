"""D01 operating targets use actual event dates and dated lender settings."""
import copy
import unittest
from unittest.mock import patch
from compliance_mcp.ecoa.prompt_policy import evaluate_prompt_policy, release_prompt_settings


KEYS = (
    'lender.d01.decision_target_days', 'lender.d01.outer_control_days',
    'lender.d01.decision_day_dispatch', 'lender.d01.next_day_escalation',
)


class PromptPolicyTests(unittest.TestCase):
    def case(self, **changes):
        value = {'application_complete_date': '2027-03-03', 'decision_date': '2027-03-18',
                 'dispatch_date': '2027-03-18', 'review_date': '2027-03-18',
                 'notice_sent': True, 'notice_written': True}
        value.update(changes)
        return value

    def test_released_15_30_and_same_day_boundaries(self):
        result = evaluate_prompt_policy(self.case())
        self.assertEqual(result['basis'], 'institution_policy')
        self.assertEqual((result['decision_target'], result['outer_notice_control'], result['decision_day_dispatch']),
                         ('satisfied', 'satisfied', 'satisfied'))
        late_decision = evaluate_prompt_policy(self.case(decision_date='2027-03-19', dispatch_date='2027-03-19', review_date='2027-03-19'))
        self.assertEqual(late_decision['decision_target'], 'not_satisfied')
        outer_edge = evaluate_prompt_policy(self.case(decision_date='2027-03-18', dispatch_date='2027-04-02', review_date='2027-04-02'))
        self.assertEqual(outer_edge['outer_notice_control'], 'satisfied')
        outer_late = evaluate_prompt_policy(self.case(decision_date='2027-03-18', dispatch_date='2027-04-03', review_date='2027-04-03'))
        self.assertEqual(outer_late['outer_notice_control'], 'not_satisfied')
        self.assertEqual(outer_late['escalation'], 'review_required')
        next_day = evaluate_prompt_policy(self.case(dispatch_date='2027-03-19', review_date='2027-03-19'))
        self.assertEqual((next_day['decision_day_dispatch'], next_day['escalation']), ('not_satisfied', 'required'))
        self.assertEqual(evaluate_prompt_policy(self.case(notice_written=False))['decision_day_dispatch'], 'not_satisfied')

    def test_missing_conflicting_or_pre_adoption_acts_hold(self):
        for changed in ({'notice_sent': False}, {'notice_written': None}, {'dispatch_date': None},
                        {'review_date': None}, {'decision_date': '2027-03-02'},
                        {'dispatch_date': '2027-03-17'}, {'review_date': '2027-03-17'},
                        {'application_complete_date': '20270303'}, {'review_date': '2027-02-31'},
                        {'application_complete_date': '2027-03-02'}, {'notice_sent': 1}):
            with self.subTest(changed=changed): self.assertIsNone(evaluate_prompt_policy(self.case(**changed)))

    def test_changed_outer_limit_changes_observed_dispatch_result(self):
        lock, settings = release_prompt_settings()
        changed = copy.deepcopy(settings)
        changed['lender.d01.outer_control_days']['rows'][0]['value'] = '29'
        case = self.case(dispatch_date='2027-04-02', review_date='2027-04-02')
        self.assertEqual(evaluate_prompt_policy(case)['outer_notice_control'], 'satisfied')
        with patch('compliance_mcp.ecoa.prompt_policy.release_prompt_settings', return_value=(lock, changed)):
            self.assertEqual(evaluate_prompt_policy(case)['outer_notice_control'], 'not_satisfied')

    def test_source_projection_mismatch_is_rejected(self):
        from pathlib import Path
        import json
        original = Path.read_bytes
        def changed(path):
            raw = original(path)
            if path.as_posix().endswith('/suite_data/projections/compliance.json'):
                projection = json.loads(raw)
                row = next(x for x in projection['settings'] if x['key'] == 'lender.d01.decision_target_days')
                row['rows'][0]['value'] = '14'
                return json.dumps(projection).encode()
            return raw
        with patch('compliance_mcp.ecoa.prompt_policy.verify_release', return_value={'bundle_id': 'test'}), \
                patch.object(Path, 'read_bytes', changed):
            with self.assertRaisesRegex(ValueError, 'projection differs'):
                release_prompt_settings()

    def test_setting_metadata_and_unknown_row_fail_closed(self):
        lock, settings = release_prompt_settings()
        key = KEYS[0]
        for field, value in (("selector", "different"), ("reference", "different"),
                             ("scope", "different"), ("type", "text"), ("unit", "month")):
            changed = copy.deepcopy(settings)
            changed[key][field] = value
            with self.subTest(field=field), patch('compliance_mcp.ecoa.prompt_policy.release_prompt_settings', return_value=(lock, changed)):
                self.assertIsNone(evaluate_prompt_policy(self.case()))
        changed = copy.deepcopy(settings)
        changed[key]['rows'][0]['status'] = 'unknown'
        with patch('compliance_mcp.ecoa.prompt_policy.release_prompt_settings', return_value=(lock, changed)):
            self.assertIsNone(evaluate_prompt_policy(self.case()))

    def test_missing_source_setting_is_rejected(self):
        from pathlib import Path
        import json
        original = Path.read_bytes
        def changed(path):
            raw = original(path)
            if path.as_posix().endswith('/suite_data/config/lending.json'):
                registry = json.loads(raw)
                registry['settings'] = [x for x in registry['settings'] if x['key'] != KEYS[0]]
                return json.dumps(registry).encode()
            return raw
        with patch('compliance_mcp.ecoa.prompt_policy.verify_release', return_value={'bundle_id': 'test'}), \
                patch.object(Path, 'read_bytes', changed):
            with self.assertRaisesRegex(ValueError, 'source unavailable'):
                release_prompt_settings()

    def test_each_changed_policy_and_missing_or_ambiguous_rows(self):
        lock, settings = release_prompt_settings()
        for key in KEYS:
            suffix = key.rsplit('.', 1)[1]
            for mode in ('changed', 'missing', 'ambiguous'):
                modified = copy.deepcopy(settings)
                rows = modified[key]['rows']
                if mode == 'missing': rows.clear()
                elif mode == 'ambiguous': rows.append(copy.deepcopy(rows[0]))
                elif suffix == 'decision_target_days': rows[0]['value'] = '14'
                elif suffix == 'outer_control_days': rows[0]['value'] = '14'
                else: rows[0]['value'] = 'unsupported alternative'
                with self.subTest(key=key, mode=mode), patch('compliance_mcp.ecoa.prompt_policy.release_prompt_settings', return_value=(lock, modified)):
                    value = evaluate_prompt_policy(self.case())
                    if mode != 'changed' or suffix in ('decision_day_dispatch', 'next_day_escalation', 'outer_control_days'):
                        self.assertIsNone(value)
                    else:
                        self.assertEqual(value['decision_target'], 'not_satisfied')


class PromptPolicyProcessTests(unittest.TestCase):
    def run_cli(self, case, *args, trace=None):
        import json
        import os
        from pathlib import Path
        import subprocess
        import sys
        env = dict(os.environ)
        env.pop('COMPLIANCE_RULE_TRACE', None)
        if trace is not None:
            env['COMPLIANCE_RULE_TRACE'] = trace
        return subprocess.run([sys.executable, '-m', 'compliance_mcp.ecoa.current_cli', *args],
                              input=json.dumps(case).encode(), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              cwd=Path(__file__).resolve().parents[1], env=env, timeout=20)

    def test_explicit_opt_in_and_missing_evidence(self):
        import json
        case = PromptPolicyTests().case()
        result = self.run_cli(case, '--prompt-policy')
        self.assertEqual((result.returncode, result.stderr), (0, b''))
        output = json.loads(result.stdout)
        self.assertEqual((output['state'], output['basis'], output['decision_target']),
                         ('evaluated', 'institution_policy', 'satisfied'))
        case['dispatch_date'] = None
        self.assertEqual(json.loads(self.run_cli(case, '--prompt-policy').stdout),
                         {'state': 'unavailable', 'reason': 'unsupported_scope_or_date'})

    def test_trace_and_unapproved_mode_fail_closed(self):
        case = PromptPolicyTests().case()
        for args, trace in (((), None), (('--prompt-policy',), '1')):
            with self.subTest(args=args, trace=trace):
                result = self.run_cli(case, *args, trace=trace)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, b'')
                self.assertEqual(result.stderr, b'ECOA clock unavailable.\n')
