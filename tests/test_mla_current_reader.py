"""Released MLA MAPR ceiling is a conditional, source-date-only comparison."""
import copy
import unittest
from unittest.mock import patch
from compliance_mcp.mla.current import evaluate_mapr_current, release_mapr_settings


class CurrentMaprReader(unittest.TestCase):
    def evidence(self, **changes):
        value = {'obligation_date': '2026-12-07', 'review_date': '2026-12-07',
                 'credit_type': 'closed_end', 'mapr': '36', 'mapr_basis': 'documented_computed_mapr',
                 'mapr_ref': 'ref-mapr', 'mapr_version': 'ref-v1'}
        value.update(changes)
        return value

    def test_released_ceiling_and_exact_fractional_boundary(self):
        for value, outcome in (('35.999999999', 'satisfied'), ('36', 'satisfied'), ('36.000000001', 'not_satisfied')):
            with self.subTest(value=value):
                result = evaluate_mapr_current(self.evidence(mapr=value))
                self.assertEqual(result['rule']['outcome'], outcome)
                self.assertEqual(result['source_row'], 'mla-mapr-snapshot')
                self.assertEqual(result['coverage'], 'not_evaluated')
                self.assertEqual(result['safe_harbor'], 'not_evaluated')
                self.assertEqual(result['mapr_calculation'], 'attested_not_independently_verified')

    def test_ambient_precision_does_not_round_mapr_boundary(self):
        from decimal import localcontext
        with localcontext() as context:
            context.prec = 4
            result = evaluate_mapr_current(self.evidence(mapr='36.000000001'))
        self.assertEqual(result['rule']['outcome'], 'not_satisfied')

    def test_changed_source_value_and_ambiguous_row(self):
        lock, settings = release_mapr_settings()
        changed = copy.deepcopy(settings)
        key = 'mla.mapr.maximum'
        changed[key]['rows'][0]['value'] = '35'
        with patch('compliance_mcp.mla.current.release_mapr_settings', return_value=(lock, changed)):
            self.assertEqual(evaluate_mapr_current(self.evidence())['rule']['outcome'], 'not_satisfied')
        changed[key]['rows'].append(copy.deepcopy(changed[key]['rows'][0]))
        with patch('compliance_mcp.mla.current.release_mapr_settings', return_value=(lock, changed)):
            self.assertIsNone(evaluate_mapr_current(self.evidence()))
        changed[key]['rows'].clear()
        with patch('compliance_mcp.mla.current.release_mapr_settings', return_value=(lock, changed)):
            self.assertIsNone(evaluate_mapr_current(self.evidence()))

    def test_source_projection_mismatch_and_wrong_metadata_are_rejected(self):
        from pathlib import Path
        import json
        original = Path.read_bytes
        def changed(path):
            raw = original(path)
            if path.as_posix().endswith('/suite_data/projections/compliance.json'):
                projected = json.loads(raw)
                row = next(x for x in projected['settings'] if x['key'] == 'mla.mapr.maximum')
                row['rows'][0]['value'] = '35'
                return json.dumps(projected).encode()
            return raw
        with patch('compliance_mcp.mla.current.verify_release', return_value={'bundle_id': 'test'}), \
                patch.object(Path, 'read_bytes', changed):
            with self.assertRaisesRegex(ValueError, 'projection differs'):
                release_mapr_settings()
        lock, settings = release_mapr_settings()
        for field, value in (('selector', 'other'), ('operator', 'ge'), ('reference', 'other'), ('unit', 'day')):
            changed_settings = copy.deepcopy(settings)
            changed_settings['mla.mapr.maximum'][field] = value
            with self.subTest(field=field), patch('compliance_mcp.mla.current.release_mapr_settings', return_value=(lock, changed_settings)):
                self.assertIsNone(evaluate_mapr_current(self.evidence()))

    def test_outside_source_window_and_missing_or_unproved_inputs_hold(self):
        for changes in ({'obligation_date': '2026-12-06'}, {'obligation_date': '2026-12-08'},
                        {'obligation_date': '2027-03-03', 'review_date': '2027-03-03'},
                        {'review_date': '2026-12-06'}, {'credit_type': 'open_end'},
                        {'mapr': None}, {'mapr': 36}, {'mapr': '36.0000000001'},
                        {'mapr_basis': 'apr'}, {'mapr_ref': None}, {'mapr_version': 'unscoped'}):
            with self.subTest(changes=changes): self.assertIsNone(evaluate_mapr_current(self.evidence(**changes)))
        missing = self.evidence()
        del missing['mapr_ref']
        self.assertIsNone(evaluate_mapr_current(missing))


class CurrentMaprProcessTests(unittest.TestCase):
    def run_cli(self, evidence, *args, trace=None):
        import json
        import os
        from pathlib import Path
        import subprocess
        import sys
        env = dict(os.environ)
        env.pop('COMPLIANCE_RULE_TRACE', None)
        if trace is not None: env['COMPLIANCE_RULE_TRACE'] = trace
        return subprocess.run([sys.executable, '-m', 'compliance_mcp.mla.current_cli', *args],
                              input=json.dumps(evidence).encode(), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              cwd=Path(__file__).resolve().parents[1], env=env, timeout=20)

    def test_opt_in_conditional_result_and_date_hold(self):
        import json
        evidence = CurrentMaprReader().evidence()
        result = self.run_cli(evidence, '--current-mapr')
        self.assertEqual((result.returncode, result.stderr), (0, b''))
        output = json.loads(result.stdout)
        self.assertEqual((output['state'], output['rule']['outcome'], output['coverage'], output['safe_harbor']),
                         ('evaluated', 'satisfied', 'not_evaluated', 'not_evaluated'))
        self.assertNotIn(b'ref-mapr', result.stdout)
        evidence.update(obligation_date='2027-03-03', review_date='2027-03-03')
        self.assertEqual(json.loads(self.run_cli(evidence, '--current-mapr').stdout),
                         {'state': 'unavailable', 'reason': 'unsupported_scope_or_date'})

    def test_no_opt_in_and_trace_fail_closed(self):
        evidence = CurrentMaprReader().evidence(mapr_ref='ref-private-id')
        for args, trace in (((), None), (('--current-mapr',), '1')):
            with self.subTest(args=args, trace=trace):
                result = self.run_cli(evidence, *args, trace=trace)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, b'')
                self.assertEqual(result.stderr, b'MLA MAPR unavailable.\n')
                self.assertNotIn(b'ref-private-id', result.stderr)
