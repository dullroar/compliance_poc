"""All-domain input state and sanitized dispatch result boundaries."""
import ast
from collections import Counter
import copy
from pathlib import Path
import unittest
from unittest.mock import patch

from compliance_common import review, review_wire as wire
from scripts.check_rdd_coverage import digest
from tests import test_review_dispatch, test_ybs_wire
import test_review_engine


class DispatchStates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        test_review_dispatch.DispatchTests.setUpClass()
        test_ybs_wire.YbsWireTests.setUpClass()
        test_review_engine.EngineTests.setUpClass()

    def test_exact_literals(self):
        tree = ast.parse(Path(review.__file__).read_text())
        counts = Counter(digest(n.value) for n in ast.walk(tree) if isinstance(n, ast.Constant))
        for identity, count in {
            '40ec7f71ea684c8b976e79e8e425f87779e6de57f4821dcfc8066dbcad2defe0': 1,
            '7d56264199ecb99c8bf92e8774ed71913048cec963618be3447badc0ba1f8fba': 3,
            '92b2ee3327905577ce624a25b66b0e721bbcc7f80180bd4118243d75f813f356': 1,
            '55af5b1d18b0d9ddda33273d987fd0579ef9b07af3a077c79d0accb6c8f17127': 20,  # state
            '5c92521b872208bbfee04e419a20347171b84e9d78f0023eff09cb5ae8507a8a': 16,  # reason
            'ec833b19d159ba681e50bda3b3397116bad0053bb383e42149b8ac22a17a580f': 12,  # unavailable
        }.items():
            with self.subTest(identity=identity):
                self.assertEqual(counts[identity], count)

    def test_non_ready_states_are_passed_through_in_order(self):
        states = [('missing', 'not_recorded'), ('restricted', 'restricted'), ('stale', 'stale'),
                  ('ambiguous', 'ambiguous'), ('unsupported', 'unsupported'), ('not_run', 'not_built')]
        for fixture in (test_review_dispatch.DispatchTests(), test_ybs_wire.YbsWireTests()):
            request = fixture.request()
            entries = [e for e in request['cases'] if e['state'] == 'not_run'][:len(states)]
            expected = []
            for entry, (state, reason) in zip(entries, states):
                entry.update(state=state, reason=reason)
                expected.append(dict(domain=entry['domain'], state=state, reason=reason))
            request['input_digest'] = wire.input_digest(request)
            result = review.dispatch(wire.canonical(request))
            actual = [next(r for r in result['domains'] if r['domain'] == e['domain']) for e in entries]
            self.assertEqual(actual, expected)
            self.assertEqual([r['domain'] for r in result['domains']], list(wire.DOMAIN_KEYS))

    def test_invalid_state_shapes_rejected_before_dispatch(self):
        fixture = test_review_dispatch.DispatchTests()
        for changes in ({'state': 'unknown'}, {'state': 'ready', 'case': {}}, {'state': 'missing'}):
            request = fixture.request()
            entry = next(e for e in request['cases'] if e['domain'] == 'terr')
            entry.update(changes)
            if changes == {'state': 'missing'}:
                entry.pop('reason')
            request['input_digest'] = wire.input_digest(request)
            with self.subTest(changes=changes), self.assertRaises(wire.ContractError):
                review.dispatch(wire.canonical(request))

    def test_native_errors_are_sanitized_on_each_dispatch_branch(self):
        march = test_review_engine.EngineTests().request()
        hpml = test_review_dispatch.DispatchTests().request()
        ybs = test_ybs_wire.YbsWireTests().request()
        cases = [('brr', march, 'compliance_mcp.brr.evaluate_brr', True),
                 ('hpml', hpml, 'compliance_mcp.hpml.rules.evaluate_hpml_current', False),
                 ('ybs', ybs, 'compliance_mcp.ybs.wire.evaluate_wire', False)]
        for domain, request, target, enabled in cases:
            with self.subTest(domain=domain), patch(target, side_effect=ValueError('private diagnostic text')):
                rows = review.dispatch(wire.canonical(request), march_fixture=enabled)['domains']
            row = next(r for r in rows if r['domain'] == domain)
            self.assertEqual(row, {'domain': domain, 'state': 'unavailable', 'reason': 'native_evaluation_failed'})
            self.assertNotIn('private diagnostic text', repr(rows))

    def test_ready_unsupported_default_is_unavailable(self):
        request = test_review_engine.EngineTests().request()
        result = review.dispatch(wire.canonical(request))
        self.assertEqual(next(r for r in result['domains'] if r['domain'] == 'brr'),
                         {'domain': 'brr', 'state': 'unavailable', 'reason': 'current_route_unproved'})
