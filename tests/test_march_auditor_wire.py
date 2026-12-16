"""Booked March audit of actual dispatched domain results."""
import copy
import unittest

from compliance_common import review, review_wire as wire
from compliance_mcp.auditor.march_wire import audit_booked_march
import test_review_process


class MarchAuditorWireTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.request = test_review_process.ReviewProcessTests().hpml_request()
        cls.request['stage'] = 'booked'
        cls.request['input_digest'] = wire.input_digest(cls.request)
        cls.dispatched = review.dispatch(wire.canonical(cls.request))

    def test_native_auditor_reports_missing_without_exposing_cases(self):
        self.assertEqual(next(d for d in self.dispatched['domains'] if d['domain'] == 'hpml')['state'], 'evaluated')
        summary = audit_booked_march(self.request, self.dispatched)
        self.assertEqual(summary['agents_reviewed'], ['hpml'])
        self.assertIn('hmda', summary['agents_missing'])
        self.assertIn({'rule_id': 'AUD-AGENTS', 'outcome': 'unable_to_determine'}, summary['rules'])
        self.assertEqual(summary['decision']['evaluator']['name'], 'auditor')
        self.assertEqual(summary['decision']['rule_results'][0]['rule_id'], 'AUD-AGENTS')
        self.assertIn('AUD-AMOUNT', summary['checks_not_run'])
        self.assertFalse(any(r['rule_id'] == 'AUD-AMOUNT' for r in summary['rules']))
        text = repr(summary)
        for value in ('35000', '7.75', 'ref-apor', 'ref-subject', 'ref-request'):
            self.assertNotIn(value, text)

    def test_stage_date_and_dispatch_binding(self):
        request = copy.deepcopy(self.request)
        request['stage'] = 'decision'
        self.assertEqual(audit_booked_march(request, self.dispatched)['state'], 'not_run')
        request['stage'], request['as_of'] = 'booked', '2027-04-01T00:00:00Z'
        self.assertEqual(audit_booked_march(request, self.dispatched)['state'], 'not_run')
        request = copy.deepcopy(self.request)
        dispatched = copy.deepcopy(self.dispatched)
        dispatched['input_digest'] = '0' * 64
        with self.assertRaises(ValueError):
            audit_booked_march(request, dispatched)

    def test_no_successful_domain_does_not_run(self):
        dispatched = copy.deepcopy(self.dispatched)
        hpml = next(d for d in dispatched['domains'] if d['domain'] == 'hpml')
        hpml.clear()
        hpml.update(domain='hpml', state='unavailable', reason='unsupported')
        self.assertEqual(audit_booked_march(self.request, dispatched)['state'], 'not_run')


if __name__ == '__main__':
    unittest.main()
