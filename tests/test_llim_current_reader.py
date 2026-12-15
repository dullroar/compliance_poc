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
        from compliance_mcp.llim import current
        original = current.select_setting_with_continuity
        def matching_exposure(root, selected_key, day):
            selected = original(root, selected_key, day)
            if selected_key in ('llim.exposure_and_base', 'llim.borrower.maximum_fraction'):
                selected = copy.deepcopy(selected)
                if selected_key == 'llim.exposure_and_base':
                    selected['value']['percent'] = '10'
                else:
                    selected['value'] = '10'
            return selected
        with patch('compliance_mcp.llim.current.release_limit_settings', return_value=(lock, changed)):
            self.assertIsNone(evaluate_llim_current(self.case(), self.evidence()))
            with patch.object(current, 'select_setting_with_continuity', side_effect=matching_exposure):
                self.assertEqual(evaluate_llim_current(self.case(), self.evidence())['rule']['outcome'], 'not_satisfied')
        row['value'] = '15'
        changed[key]['rows'].append(copy.deepcopy(row))
        with patch('compliance_mcp.llim.current.release_limit_settings', return_value=(lock, changed)):
            self.assertIsNone(evaluate_llim_current(self.case(), self.evidence()))


class CurrentLimitProcessTests(unittest.TestCase):
    def run_cli(self, value, *args, trace=None, module='compliance_mcp.llim.current_cli'):
        import json
        import os
        from pathlib import Path
        import subprocess
        import sys
        env = dict(os.environ)
        env.pop('COMPLIANCE_RULE_TRACE', None)
        if trace is not None: env['COMPLIANCE_RULE_TRACE'] = trace
        return subprocess.run([sys.executable, '-m', module, *args],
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

class CurrentExceptionReader(unittest.TestCase):
    def setUp(self):
        self.fixture = CurrentLimitReader()
        self.evidence = self.fixture.evidence()

    def review(self, case, field=None, value=None):
        from compliance_mcp.llim import current
        original = current.select_setting_with_continuity
        def select(root, key, day):
            result = original(root, key, day)
            if key == 'llim.merger_and_violation.conditions' and field:
                result = copy.deepcopy(result)
                result['value'][field] = value
            return result
        with patch.object(current, 'select_setting_with_continuity', side_effect=select):
            return current.evaluate_llim_exceptions(case, self.evidence)

    def outcome(self, result, rule):
        return next(r['outcome'] for r in result['rules'] if r['rule_id'] == rule)

    def test_merger_term_and_advance_mutations(self):
        for changes, field, value in [
            ({}, 'merger_extension_max_years', '2'),
            ({'merger_or_acquisition_date': '2026-06-15', 'extension_or_renewal_end_date': '2026-12-07',
              'advances_in_merger_period': 111}, 'merger_advance_percent', '120')]:
            facts = fixture.merger(**changes)
            case = self.fixture.case(new_amount=2, **facts)
            with self.subTest(field=field):
                before = self.review(case)
                after = self.review(case, field, value)
                self.assertEqual(self.outcome(before, 'LLIM-MERGER-ADVANCE'), 'not_satisfied')
                self.assertEqual(self.outcome(after, 'LLIM-MERGER-ADVANCE'), 'satisfied')
                self.assertEqual(before['source_row']['id'], 'llim-merger-violation-snapshot')

    def test_violation_deadline_mutation(self):
        case = self.fixture.case(new_amount=2, violation_identified=True,
                                 violation_identified_date='2026-08-01', violation_plan_date='2026-10-31',
                                 violation_plan_in_loan_file=True, violation_plan_has_specific_actions=True)
        before = self.review(case)
        after = self.review(case, 'violation_plan_days', '92')
        self.assertEqual(self.outcome(before, 'LLIM-VIOLATION-PLAN'), 'not_satisfied')
        self.assertEqual(self.outcome(after, 'LLIM-VIOLATION-PLAN'), 'satisfied')

    def test_continuity_source_on_march_event_date(self):
        from compliance_mcp.llim.current import evaluate_llim_exceptions
        case = self.fixture.case(loan_date='2027-03-03', review_date='2027-03-03',
                                 limit_base_as_of_date='2027-02-28', new_amount=2,
                                 **fixture.merger())
        evidence = self.fixture.evidence(portfolio_as_of='2027-03-03')
        result = evaluate_llim_exceptions(case, evidence)
        self.assertEqual(result['source'], 'continuity')
        self.assertEqual(result['source_row']['row_id'], 'continuity-llim-merger-violation-snapshot')
        self.assertEqual(self.outcome(result, 'LLIM-MERGER-ADVANCE'), 'not_satisfied')

    def test_missing_source_and_native_threshold_hold(self):
        from compliance_mcp.llim import current
        original = current.select_setting_with_continuity
        def missing(root, key, day):
            return None if key == 'llim.merger_and_violation.conditions' else original(root, key, day)
        with patch.object(current, 'select_setting_with_continuity', side_effect=missing):
            self.assertIsNone(current.evaluate_llim_exceptions(self.fixture.case(), self.evidence))
        for bad in ('invalid', '1.5', 1.5, True, 0, '-1', ''):
            with self.subTest(value=bad):
                self.assertIsNone(self.review(self.fixture.case(), 'violation_plan_days', bad))
        with patch('compliance_common.pack.threshold_record', return_value=None):
            self.assertIsNone(current.evaluate_llim_exceptions(self.fixture.case(), self.evidence))
        self.assertIsNone(current.evaluate_llim_exceptions(self.fixture.case(), self.fixture.evidence(portfolio_complete_attested=False)))

    def test_cli_mode(self):
        import json
        case = self.fixture.case(case_id='private-case-id', new_amount=2, **fixture.merger())
        evidence = self.fixture.evidence(portfolio_ref='ref-private-attestation')
        request = {'case': case, 'evidence': evidence}
        process = CurrentLimitProcessTests().run_cli(request, '--current-exceptions', module='compliance_mcp.llim.current_exceptions_cli')
        self.assertEqual((process.returncode, process.stderr), (0, b''))
        output = json.loads(process.stdout)
        self.assertEqual(output['state'], 'evaluated')
        self.assertNotIn(b'private-case-id', process.stdout)
        self.assertNotIn(b'ref-private-attestation', process.stdout)
        traced = CurrentLimitProcessTests().run_cli(request, '--current-exceptions', trace='1', module='compliance_mcp.llim.current_exceptions_cli')
        self.assertNotEqual(traced.returncode, 0)
        self.assertEqual(traced.stdout, b'')
        self.assertEqual(traced.stderr, b'LLIM limit unavailable.\n')
        self.assertEqual({r['rule_id'] for r in output['rules']}, {'LLIM-MERGER-ADVANCE', 'LLIM-VIOLATION-PLAN'})


class ExposureBindingTests(unittest.TestCase):
    def test_released_sources_and_each_exposure_semantic(self):
        from compliance_mcp.llim import current

        fixture = CurrentLimitReader()
        exposure_key = 'llim.exposure_and_base'
        maximum_key = 'llim.borrower.maximum_fraction'
        select = current.select_setting_with_continuity
        for day, month_end, source in (
            ('2026-12-07', '2026-11-30', 'foundation'),
            ('2027-03-03', '2027-02-28', 'continuity'),
        ):
            with self.subTest(day=day):
                exposure = select(current.ROOT, exposure_key, day)
                maximum = select(current.ROOT, maximum_key, day)
                self.assertEqual((exposure['source'], maximum['source']), (source, source))
                self.assertEqual((exposure['value']['percent'], maximum['value']), ('15', '15'))
                loan = fixture.case(loan_date=day, review_date=day, limit_base_as_of_date=month_end)
                evidence = fixture.evidence(portfolio_as_of=day)
                result = current.evaluate_llim_current(loan, evidence)
                self.assertEqual(result['rule']['outcome'], 'satisfied')
                self.assertEqual(result['portfolio_completeness'], 'attested_not_independently_verified')
                self.assertEqual(result['policy_warning'], 'not_evaluated')

                for field, changed in (
                    ('base', 'wrong base'), ('exposure', 'wrong exposure'),
                    ('percent', '14'), ('operator', 'ge'),
                ):
                    def mutated(root, key, event_date):
                        item = select(root, key, event_date)
                        if key == exposure_key:
                            item = copy.deepcopy(item)
                            item['value'][field] = changed
                        return item

                    with self.subTest(field=field), patch.object(current, 'select_setting_with_continuity', side_effect=mutated):
                        self.assertIsNone(current.evaluate_llim_current(loan, evidence))

                def missing(root, key, event_date):
                    return None if key == exposure_key else select(root, key, event_date)

                with patch.object(current, 'select_setting_with_continuity', side_effect=missing):
                    self.assertIsNone(current.evaluate_llim_current(loan, evidence))
                self.assertIsNone(current.evaluate_llim_current({**loan, 'related_borrowers': [{'id': 'other'}]}, evidence))
                self.assertIsNone(current.evaluate_llim_current(loan, {**evidence, 'portfolio_complete_attested': False}))
