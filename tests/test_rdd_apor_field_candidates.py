"""Exact HPML provenance field literals and their behavioral boundaries."""
import ast
from collections import Counter
from pathlib import Path
import unittest
from scripts.check_rdd_coverage import digest
from tests import test_rdd_dispatch_candidates, test_rdd_march_candidates

EXPECTED = {
    '00205107fb3074b0298c52e5d4e20e22d6418c1c683abf8c81efc58f3dbcd067': 2,
    '1dd3f39d441f69f1779486ab6c1f4391e84f7d74aa558d289691e7feae5b9eba': 1,
    '474f7bdd733a34734e9e067b7018e84bdc9f8a9306b7b99184ab97fd395e28a2': 1,
    '7016afe91be3abcb650161a4a62d29f46aaa685a1f3849bf13240d08847b6076': 1,
    '74f387da423fa965d8029d1aa7ce732cf05f448ac8249ddb499440b42666208f': 1,
    'b33d34f485aa141880b4c886a9a627d38b7761c29d89ca9b1f954b01cf9a36fe': 5,
    'c552e3aea55fd89e9bf512c47b3587b671e9a4f4705674a4e0fa0ee853758558': 1,
    'cd9dae31be226111aec16afda620149850a8fba7701ac9a7e3286d59d1c5627c': 2,
    'd9aa02abdaa560f0bd5e8e28f468a4b24a375d5594fc62109e73c52a45ef6002': 2,
    'ec696d7da30390a24ae14e4b8ababb549b1e9ba80f60a0cbfd53cb661ec0a99d': 1,
}

class AporFieldCandidates(unittest.TestCase):
    def test_exact_literals(self):
        tree = ast.parse((Path(__file__).resolve().parents[1] / "compliance_common/review.py").read_text())
        actual = Counter(digest(n.value) for n in ast.walk(tree) if isinstance(n, ast.Constant))
        for identity, count in EXPECTED.items():
            with self.subTest(identity=identity): self.assertEqual(actual[identity], count)

    def test_source_and_field_mutations_and_missing_evidence(self):
        test_rdd_dispatch_candidates.DispatchCandidateTests().test_apor_evidence_is_unique_distinct_and_matches_reference()
        fixture = test_rdd_march_candidates.MarchCandidateTests()
        fixture.setUp()
        fixture.test_complete_consistent_evidence_and_scope()
        fixture.test_march_window_is_half_open()
