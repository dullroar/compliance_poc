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

class ECOAReasonResponseEvidenceTests(unittest.TestCase):
    def request(self):
        return {'branch':'general_disclosure', 'branch_verified':True, 'notice_ref':'ref-notice',
                'request_ref':'ref-request', 'request_notice_ref':'ref-notice', 'recipient_ref':'ref-person',
                'notice_recipient_ref':'ref-person', 'request_recipient_ref':'ref-person',
                'notice_verified':True, 'request_verified':True, 'notice_date':'2026-10-07',
                'request_date':'2026-10-08', 'review_date':'2026-11-20'}

    def response(self):
        return {'response_ref':'ref-response', 'response_request_ref':'ref-request',
                'response_recipient_ref':'ref-person', 'response_verified':True,
                'response_method':'oral', 'response_date':'2026-10-09'}

    def test_response_and_written_confirmation_are_separate_from_request_window(self):
        from compliance_mcp.ecoa.current import review_ecoa_current
        case = test_ecoa_evaluator.case()
        valuation = test_ecoa_evaluator.ECOAValuationCurrentTests().evidence()
        request, response = self.request(), self.response()
        old = review_ecoa_current(case, valuation, reason_evidence=request)
        result = review_ecoa_current(case, valuation, reason_evidence=request, response_evidence=response)
        self.assertEqual(result['reason_request_review'], old['reason_request_review'])
        self.assertEqual(result['reason_request_review']['window'], 'within')
        self.assertEqual((result['reason_response_review']['status'], result['reason_response_review']['timing'],
                          result['reason_response_review']['confirmation'], result['reason_response_review']['legal_response']),
                         ('recorded_not_independently_verified', 'review', 'review', 'not_evaluated'))
        response['confirmation'] = {'request_ref':'ref-confirm-request', 'request_response_ref':'ref-response',
            'request_recipient_ref':'ref-person', 'confirmation_ref':'ref-confirmation',
            'confirmation_request_ref':'ref-confirm-request', 'confirmation_recipient_ref':'ref-person',
            'request_written':True, 'request_verified':True, 'confirmation_written':True,
            'confirmation_verified':True, 'request_date':'2026-10-10', 'confirmation_date':'2026-10-11'}
        review = review_ecoa_current(case, valuation, reason_evidence=request, response_evidence=response)
        self.assertEqual(review['reason_response_review']['confirmation'], 'recorded_timing_review')
        self.assertEqual(review['reason_response_review']['legal_response'], 'not_evaluated')
        self.assertEqual({k:v for k,v in old['historical_native_decision'].items() if k != 'evaluation_timestamp'},
                         {k:v for k,v in review['historical_native_decision'].items() if k != 'evaluation_timestamp'})

    def test_response_identity_chronology_and_scope_fail_closed(self):
        from compliance_mcp.ecoa.current import review_reason_response, review_reason_request
        request = self.request()
        for field, value in (('response_request_ref','ref-other'), ('response_recipient_ref','ref-other'),
                             ('response_verified',False), ('response_date','2026-10-08'),
                             ('response_date','2026-11-21'), ('response_method','email')):
            with self.subTest(field=field):
                response = self.response(); response[field] = value
                self.assertEqual(review_reason_response(request, response)['status'], 'review')
        request['branch'] = 'large_business_written'; request['request_written'] = True
        self.assertEqual(review_reason_request(request)['window'], 'within')
        self.assertEqual(review_reason_response(request, self.response())['status'], 'review')
        response = self.response(); response['response_method'] = 'written'
        self.assertEqual(review_reason_response(request, response)['confirmation'], 'not_applicable')
        request['request_date'] = '2027-01-01'; request['review_date'] = '2027-01-03'
        self.assertEqual(review_reason_response(request, response)['status'], 'review')

    def test_snapshot_response_boundary_and_unverified_future_hold(self):
        from compliance_mcp.ecoa.current import review_reason_response
        request = self.request()
        request.update(request_date='2026-10-07', sequence_verified=True, sequence_source_ref='ref-sequence',
                       sequence_notice_ref='ref-notice', sequence_request_ref='ref-request',
                       sequence_recipient_ref='ref-person', notice_sequence=1, request_sequence=2)
        response = self.response(); response['response_date'] = '2026-11-06'
        self.assertEqual(review_reason_response(request, response)['timing'], 'within_30_days')
        response['response_date'] = '2026-11-07'
        result = review_reason_response(request, response)
        self.assertEqual((result['timing'], result['legal_response']), ('after_30_days', 'not_evaluated'))
        request['request_date'] = '2026-10-08'; response['response_date'] = '2026-11-07'
        self.assertEqual(review_reason_response(request, response)['timing'], 'review')
        request['branch'] = 'large_business_written'; request['request_written'] = True
        response['response_method'] = 'written'
        self.assertEqual(review_reason_response(request, response)['timing'], 'review')

    def test_confirmation_clock_uses_verified_receipt_snapshot(self):
        from compliance_mcp.ecoa.current import review_reason_response
        request = self.request(); request.update(notice_date='2026-10-01', request_date='2026-10-02')
        response = self.response(); response['response_date'] = '2026-10-03'
        response['confirmation'] = {'request_ref':'ref-confirm-request', 'request_response_ref':'ref-response',
            'request_recipient_ref':'ref-person', 'confirmation_ref':'ref-confirmation',
            'confirmation_request_ref':'ref-confirm-request', 'confirmation_recipient_ref':'ref-person',
            'request_written':True, 'request_verified':True, 'confirmation_written':True,
            'confirmation_verified':True, 'request_date':'2026-10-06', 'receipt_date':'2026-10-07',
            'receipt_verified':True, 'receipt_ref':'ref-receipt', 'receipt_request_ref':'ref-confirm-request',
            'confirmation_date':'2026-11-06'}
        confirmation = response['confirmation']
        self.assertEqual(review_reason_response(request, response)['confirmation'], 'within_30_days')
        confirmation['confirmation_date'] = '2026-11-07'
        result = review_reason_response(request, response)
        self.assertEqual((result['confirmation'], result['legal_response']), ('after_30_days', 'not_evaluated'))
        confirmation['receipt_verified'] = False
        self.assertEqual(review_reason_response(request, response)['confirmation'], 'recorded_timing_review')
        confirmation.pop('receipt_date'); confirmation['receipt_verified'] = True
        self.assertEqual(review_reason_response(request, response)['confirmation'], 'recorded_timing_review')
        confirmation['receipt_date'] = '2026-10-08'
        self.assertEqual(review_reason_response(request, response)['confirmation'], 'recorded_timing_review')
        confirmation['receipt_request_ref'] = 'ref-other'
        self.assertEqual(review_reason_response(request, response)['confirmation'], 'recorded_timing_review')
        confirmation['receipt_request_ref'] = 'ref-confirm-request'
        confirmation['receipt_date'] = '2026-10-05'
        self.assertEqual(review_reason_response(request, response)['status'], 'review')
