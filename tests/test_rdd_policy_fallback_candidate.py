"""The exact YBS missing-policy fallback is held, not treated as success."""
import ast
from pathlib import Path
import unittest
from unittest.mock import patch
from scripts.check_rdd_coverage import digest
from tests import test_ybs_wire

GUARD = 'cbffa7858fe34142d5434407450aabe6f824c69341e8151b18e7ad7bdbb04800'


class PolicyFallbackCandidate(unittest.TestCase):
    def test_exact_fallback(self):
        source = (Path(__file__).resolve().parents[1] / 'compliance_common/review.py').read_text()
        hashes = [digest(ast.dump(n, include_attributes=False)) for n in ast.walk(ast.parse(source))
                  if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                  and n.func.attr in {'get', 'setdefault'} and len(n.args) >= 2]
        self.assertEqual(hashes.count(GUARD), 1)

    def test_present_changed_and_missing_policy(self):
        fixture = test_ybs_wire.YbsWireTests()
        fixture.setUpClass()
        request = fixture.request()
        self.assertEqual(fixture.evaluate(request)['state'], 'evaluated')
        bundle = fixture.lock['bundle_id']
        for policy in ({'bundle_id': 'a' * 64}, None, {}):
            decision = {'current_policy': policy} if policy is not None else {}
            with self.subTest(policy=policy), patch('compliance_mcp.ybs.wire.evaluate_wire', return_value={
                'bundle_id': bundle, 'decision': decision, 'limitations': []}):
                self.assertEqual(fixture.evaluate(request)['reason'], 'native_release_mismatch')
