"""A release-backed LLIM screen uses the actual source date and explicit evidence."""
import copy
import unittest
from unittest.mock import patch
from compliance_mcp.llim.current import evaluate_llim_current, release_limit_settings
import test_llim_evaluator as fixture


class CurrentLimitReader(unittest.TestCase):
    def case(self, **changes):
        values = dict(review_date='2026-12-07', loan_date='2026-12-07', limit_base_amount=200000000,
            limit_base_as_of_date='2026-11-30', new_amount=1, total_in_file=29999999,
            borrower_loans=[fixture.loan(unpaid_balance=29999999, undisbursed_commitment=0,
                                         charged_off_uncollected=0)], purchased_interests=[], related_borrowers=[],
            excess_from_merger_or_acquisition=False)
        values.update(changes)
        return fixture.case(**values)

    def evidence(self, **changes):
        value = {'portfolio_as_of': '2026-12-07', 'portfolio_complete_attested': True,
                 'reported_existing_total': '29999999.00', 'portfolio_ref': 'ref-portfolio',
                 'portfolio_version': 'ref-v1', 'base_ref': 'ref-base', 'base_version': 'ref-v1'}
        value.update(changes)
        return value

    def test_released_limit_equality_and_one_cent_over(self):
        equal = evaluate_llim_current(self.case(), self.evidence())
        self.assertEqual((equal['rule']['outcome'], equal['legal_row']), ('satisfied', 'llim-snapshot'))
        self.assertEqual(equal['portfolio_completeness'], 'attested_not_independently_verified')
        self.assertEqual(equal['policy_warning'], 'not_evaluated')
        over = evaluate_llim_current(self.case(new_amount=1.01), self.evidence())
        self.assertEqual(over['rule']['outcome'], 'not_satisfied')

    def test_ambient_decimal_precision_does_not_change_cent_boundary(self):
        from decimal import localcontext
        with localcontext() as context:
            context.prec = 6
            equal = evaluate_llim_current(self.case(), self.evidence())
            over = evaluate_llim_current(self.case(new_amount=1.01), self.evidence())
        self.assertEqual(equal['rule']['outcome'], 'satisfied')
        self.assertEqual(over['rule']['outcome'], 'not_satisfied')

    def test_internal_warning_is_not_inferred_from_legal_screen(self):
        existing = fixture.loan(unpaid_balance=19999999, undisbursed_commitment=0, charged_off_uncollected=0)
        evidence = self.evidence(reported_existing_total='19999999.00')
        for new_amount in (1, 1.01):
            with self.subTest(new_amount=new_amount):
                result = evaluate_llim_current(self.case(borrower_loans=[existing], total_in_file=19999999,
                                                         new_amount=new_amount), evidence)
                self.assertEqual(result['rule']['outcome'], 'satisfied')
                self.assertEqual(result['policy_warning'], 'not_evaluated')

    def test_source_projection_mismatch_is_rejected(self):
        from pathlib import Path
        import json
        original = Path.read_bytes
        def changed(path):
            raw = original(path)
            if path.as_posix().endswith('/suite_data/projections/compliance.json'):
                projection = json.loads(raw)
                row = next(x for x in projection['settings'] if x['key'] == 'llim.borrower.maximum_fraction')
                row['rows'][-1]['value'] = '10'
                return json.dumps(projection).encode()
            return raw
        with patch('compliance_mcp.llim.current.verify_release', return_value={'bundle_id': 'test'}), \
                patch.object(Path, 'read_bytes', changed):
            with self.assertRaisesRegex(ValueError, 'projection differs'):
                release_limit_settings()

    def test_missing_or_unsupported_evidence_and_dates_hold(self):
        for changes in ({'portfolio_complete_attested': False}, {'portfolio_as_of': None},
                        {'reported_existing_total': None}, {'reported_existing_total': '29999998.99'},
                        {'portfolio_ref': None}, {'portfolio_version': 'unscoped'}, {'base_ref': None}):
            with self.subTest(changes=changes): self.assertIsNone(evaluate_llim_current(self.case(), self.evidence(**changes)))
        missing = self.evidence()
        del missing['portfolio_version']
        self.assertIsNone(evaluate_llim_current(self.case(), missing))
        for changes in ({'loan_date': '2026-12-08'}, {'loan_date': '2027-03-03'},
                        {'limit_base_as_of_date': '2026-11-29'}, {'borrower_loans': []},
                        {'borrower_loans': [fixture.loan(), fixture.loan()]},
                        {'borrower_loans': [fixture.loan(unpaid_balance=None)]},
                        {'related_borrowers': None}, {'purchased_interests': None}, {'exclusion_claims': [{}]}):
            with self.subTest(changes=changes): self.assertIsNone(evaluate_llim_current(self.case(**changes), self.evidence()))

    def test_changed_selected_legal_value_and_ambiguous_row(self):
        lock, settings = release_limit_settings()
        key = 'llim.borrower.maximum_fraction'
        changed = copy.deepcopy(settings)
        row = next(r for r in changed[key]['rows'] if r['id'] == 'llim-snapshot')
        row['value'] = '10'
        with patch('compliance_mcp.llim.current.release_limit_settings', return_value=(lock, changed)):
            self.assertEqual(evaluate_llim_current(self.case(), self.evidence())['rule']['outcome'], 'not_satisfied')
        row['value'] = '15'
        changed[key]['rows'].append(copy.deepcopy(row))
        with patch('compliance_mcp.llim.current.release_limit_settings', return_value=(lock, changed)):
            self.assertIsNone(evaluate_llim_current(self.case(), self.evidence()))


class CurrentLimitProcessTests(unittest.TestCase):
    def run_cli(self, value, *args, trace=None):
        import json
        import os
        from pathlib import Path
        import subprocess
        import sys
        env = dict(os.environ)
        env.pop('COMPLIANCE_RULE_TRACE', None)
        if trace is not None: env['COMPLIANCE_RULE_TRACE'] = trace
        return subprocess.run([sys.executable, '-m', 'compliance_mcp.llim.current_cli', *args],
                              input=json.dumps(value).encode(), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              cwd=Path(__file__).resolve().parents[1], env=env, timeout=20)

    def test_opt_in_source_window_and_privacy(self):
        import json
        fixture_case = CurrentLimitReader()
        request = {'case': fixture_case.case(case_id='private-case-id'), 'evidence': fixture_case.evidence()}
        result = self.run_cli(request, '--current-limit')
        self.assertEqual((result.returncode, result.stderr), (0, b''))
        output = json.loads(result.stdout)
        self.assertEqual((output['state'], output['rule']['outcome'], output['policy_warning']),
                         ('evaluated', 'satisfied', 'not_evaluated'))
        self.assertNotIn(b'private-case-id', result.stdout)
        request['case']['loan_date'] = '2027-03-03'
        self.assertEqual(json.loads(self.run_cli(request, '--current-limit').stdout),
                         {'state': 'unavailable', 'reason': 'unsupported_scope_or_date'})

    def test_missing_opt_in_and_trace_fail_closed(self):
        fixture_case = CurrentLimitReader()
        request = {'case': fixture_case.case(case_id='private-case-id'), 'evidence': fixture_case.evidence()}
        for args, trace in (((), None), (('--current-limit',), '1')):
            with self.subTest(args=args, trace=trace):
                result = self.run_cli(request, *args, trace=trace)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, b'')
                self.assertEqual(result.stderr, b'LLIM limit unavailable.\n')
                self.assertNotIn(b'private-case-id', result.stderr)
