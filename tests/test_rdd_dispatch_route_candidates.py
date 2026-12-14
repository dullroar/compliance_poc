"""Exact dispatch scope, missing-state and YBS release-match evidence."""
import ast
from pathlib import Path
import unittest
from unittest.mock import patch
from scripts.check_rdd_coverage import digest
from tests import test_review_dispatch, test_ybs_wire

LITERALS = {
    '0807ce842aee519403b764131eee1dc3a4848c949a635ffabbf343abab61198e': 6,
    '38508384ee7bbedd728878a13e82cb3dae92c21fff5f063c6f783a09e8bdbcd3': 2,
    '5861e9ffd686a765d3859531d734add7ab7424d0a99d737229f298f9dea5e192': 1,
    '7fc0b2bc72787c7e6facc50fbb84002b7cd4ba5ddb86b7feb8653e0015c6eb2f': 3,
    '90ffd6fdc1a0214911d01b3410fba7980fa773eb1c7072fdec4704d57cfab21a': 5,
    'e53c1a0275c669eacbdbc127a92853aece4ccf8d4d374a5b973b99ba2b1afd6e': 2,
}

GUARDS = {
    '8d5c19e5bb35ed8dee7b41cfa464a64ed9d3dfe75844232e538cc23e7ef808b8',
    '92ee137593bf2388d416ccfb050de313e693a1bed4109d826828208715f6f34a',
    'c12a223d7dd54edbc4113a0aa863dc0b4fd231045b8900fb12fefa8fa0dbd0fc',
    'cfe45381103a9782d280e789285580583574f9befdc0221fb4674a1e9312f074',
}


class DispatchRouteCandidates(unittest.TestCase):
    def test_exact_identities(self):
        tree = ast.parse((Path(__file__).resolve().parents[1] / 'compliance_common/review.py').read_text())
        hashes = [digest(ast.dump(n, include_attributes=False)) for n in ast.walk(tree) if isinstance(n, ast.Compare)]
        literals = [digest(n.value) for n in ast.walk(tree) if isinstance(n, ast.Constant)]
        for identity, count in LITERALS.items():
            with self.subTest(identity=identity): self.assertEqual(literals.count(identity), count)
        for identity in GUARDS:
            with self.subTest(identity=identity): self.assertEqual(hashes.count(identity), 1)

    def test_ready_hpml_and_unsupported_or_missing_domain(self):
        fixture = test_review_dispatch.DispatchTests()
        fixture.setUpClass()
        result = fixture.run_request(fixture.request())
        self.assertEqual(fixture.domain(result, 'hpml')['state'], 'evaluated')
        self.assertEqual(fixture.domain(result, 'elig')['reason'], 'current_route_unproved')
        self.assertEqual(fixture.domain(result, 'terr')['state'], 'not_run')

    def test_native_and_nested_bundle_must_match(self):
        fixture = test_ybs_wire.YbsWireTests()
        fixture.setUpClass()
        request = fixture.request()
        self.assertEqual(fixture.evaluate(request)['state'], 'evaluated')
        good = fixture.lock['bundle_id']
        for outer, inner in (('a' * 64, good), (good, 'a' * 64), (good, None)):
            decision = {'current_policy': {'bundle_id': inner}} if inner else {}
            with self.subTest(outer=outer, inner=inner), patch('compliance_mcp.ybs.wire.evaluate_wire', return_value={
                'bundle_id': outer, 'decision': decision, 'limitations': []}):
                self.assertEqual(fixture.evaluate(request)['reason'], 'native_release_mismatch')

    def test_hpml_release_marker_positive_changed_and_missing(self):
        fixture = test_review_dispatch.DispatchTests()
        fixture.setUpClass()
        fixture.test_current_hpml_scoped_and_missing_proof()
        fixture.test_native_release_marker_must_match_exactly_once()

    def test_march_diagnostic_dispatch_and_stage(self):
        import test_review_engine
        fixture = test_review_engine.EngineTests()
        fixture.setUpClass()
        fixture.test_diagnostics_are_opt_in_and_keep_native_identities()
        fixture.test_decision_stage_allows_brr_and_ecoa_only()
