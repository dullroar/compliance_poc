"""Booked synthetic audit retains real siblings and refuses mismatched evidence."""
import copy
import unittest
from unittest.mock import patch

from compliance_common import review, review_views, review_wire as wire
from compliance_mcp.auditor.march_wire import audit_booked_march
from compliance_mcp.auditor.rules import evaluate_auditor
import test_review_engine


class BookedSiblingsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        test_review_engine.EngineTests.setUpClass()

    def request(self):
        return test_review_engine.EngineTests().request()

    def check(self, request):
        dispatched = review.dispatch(wire.canonical(request), march_fixture=True)
        summary = audit_booked_march(request, dispatched)
        response, decisions, proofs = review_views.project(request, dispatched, march_fixture=True)
        return dispatched, summary, response, decisions, proofs

    def test_actual_siblings_match_scope_and_withdrawn_evidence(self):
        request = self.request()
        dispatched, audit, response, decisions, _ = self.check(request)
        for domain in ('trid', 'ecoa'):
            self.assertEqual(next(r for r in dispatched['domains'] if r['domain'] == domain)['state'], 'evaluated')
            self.assertIn(domain, audit['agents_reviewed'])
        self.assertIn('ybs', audit['agents_missing'])
        self.assertIn({'rule_id': 'AUD-AGENTS', 'outcome': 'unable_to_determine'}, audit['rules'])
        self.assertIn({'rule_id': 'AUD-DATES-APPLICATION', 'outcome': 'not_satisfied'}, decisions['auditor']['rules'])
        self.assertNotEqual(response['auditor']['state'], 'not_run')
        self.assertNotIn('ref-evidence', repr(response['auditor']))

        changed = copy.deepcopy(request)
        next(e for e in changed['evidence'] if e['domain'] == 'ecoa' and e['field'] == '/application_received_date')['source_ref'] = 'ref-distinct'
        changed['input_digest'] = wire.input_digest(changed)
        _, withdrawn, _, after, proofs = self.check(changed)
        self.assertFalse(any(r['rule_id'] == 'AUD-DATES-APPLICATION' for r in withdrawn['rules']))
        self.assertFalse(any(r['rule_id'] == 'AUD-DATES-APPLICATION' for r in after['auditor']['rules']))
        self.assertTrue(all(p['proof']['status'] == 'different_scope' for p in proofs))
        self.assertNotEqual(decisions['auditor']['decision_ref'], after['auditor']['decision_ref'])

    def test_failed_sibling_is_missing_and_does_not_compare(self):
        request = self.request()
        with (patch('compliance_mcp.ecoa.evaluate_ecoa', side_effect=ValueError('private case')),
                patch('compliance_mcp.auditor.march_wire.evaluate_auditor', wraps=evaluate_auditor) as evaluate):
            dispatched, audit, response, _, _ = self.check(request)
        arguments = evaluate.call_args.args[0]
        self.assertIn('ecoa', arguments['failed_agents'])
        self.assertIn('ybs', arguments['expected_agents'])
        self.assertNotIn('ybs', arguments['failed_agents'])
        self.assertEqual(next(r for r in dispatched['domains'] if r['domain'] == 'ecoa')['state'], 'unavailable')
        self.assertIn('ecoa', audit['agents_missing'])
        self.assertNotIn('ecoa', audit['agents_reviewed'])
        self.assertFalse(any(r['rule_id'] == 'AUD-DATES-APPLICATION' for r in audit['rules']))
        self.assertNotIn('private case', repr((audit, response)))

    def test_unprojectable_native_record_is_held_before_audit(self):
        request = self.request()
        dispatched = review.dispatch(wire.canonical(request), march_fixture=True)
        entry = next(row for row in dispatched['domains'] if row['domain'] == 'ecoa')
        entry['decision']['rule_results'][0]['rule_id'] = 'ECOA-UNKNOWN'
        with patch('compliance_mcp.auditor.march_wire.evaluate_auditor', wraps=evaluate_auditor) as evaluate:
            response, decisions, _ = review_views.project(request, dispatched, march_fixture=True)
        self.assertNotIn('ecoa', evaluate.call_args.args[0]['results'])
        self.assertIn('ecoa', evaluate.call_args.args[0]['expected_agents'])
        self.assertNotIn('ecoa', decisions)
        self.assertEqual(next(row for row in response['domains'] if row['domain'] == 'ecoa')['state'], 'unavailable')
        self.assertFalse(any(r['rule_id'] == 'AUD-DATES-APPLICATION' for r in decisions['auditor']['rules']))

    def test_default_stays_off_and_family_is_finite(self):
        request = self.request()
        response, decisions, _ = review_views.assemble(wire.canonical(request))
        self.assertEqual(response['auditor']['state'], 'not_run')
        self.assertNotIn('auditor', decisions)
        catalog = wire._catalog(wire.verify_release(wire.ROOT))
        self.assertEqual(wire.catalog_rule(catalog, 'auditor', 'AUD-DATES-APPLICATION')['id'], 'AUD-DATES-*')
        for name in ('AUD-DATES-*', 'AUD-DATES-UNKNOWN', 'AUD-DATES-APPLICATION-EXTRA'):
            with self.subTest(name=name), self.assertRaises(wire.ContractError):
                wire.catalog_rule(catalog, 'auditor', name)
