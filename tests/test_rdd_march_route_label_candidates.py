"""Exact March route labels and native released-case behavior."""
import ast
from collections import Counter
from pathlib import Path
import unittest
from compliance_common import review
from scripts.check_rdd_coverage import digest
import test_review_engine
import test_rdd_march_route_candidate

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    'elig': ('79d1f509c4f1a42a45532fff11659b7d26631e8356742d86ba4f831cf661e345', 1),
    'terr': ('3f6f801f077608fa33f2a97669b3aae36c220efd1450553bd59a1e2becaf230b', 1),
    'llim': ('286569fecc37de86c5e5712f1722efba5f1c676d189628f9b3b28ee400d35d86', 1),
    'cev': ('fcb9f0d0040452cf23fc8bd2709b1aefd89bb8425ec21c488c48c72c2124aa3b', 1),
    'hvcre': ('57b79599981bbd71b4396aa3f0c4134471f755f29dea3c56cc9558f5b1fbdaea', 1),
    'trid': ('63d03015c9afc5fb664967eb6c7b2e0f6b923dd143a63acb19e15b4d8393bf63', 1),
    'atr': ('b3372d3d08d846847f474ae3bd982096f99ea46d11153a1b657509bfb41ab81e', 1),
    'fcra': ('4969706a417e28658ec534f5c2015844ff3fa042a7714a38f809d21b12340099', 1),
    'esign': ('b5b80e7abdd65c10a1e58e54dea342e8c9a05c67a4bbc3201ec934f1a3324762', 1),
    'respa': ('b320ec213cccdd64f2823c98f86a5212d7c9b4ee5d2fef2cbc68b0f580060f77', 1),
    'fzd': ('701314717bee24920c853bb612af5e6ec2c911c39b1db09b754436cb20e5f6dc', 1),
    'mla': ('b1a900a0f98bd29bd21d2c6974492b6aee97105deb03f0728e4a06316b64ca09', 1),
    'vmi': ('3890afb4fa16ab1642941d869f9b5184b30b27ec20992b984bb06f4e44080f14', 1),
}

class MarchRouteLabelCandidates(unittest.TestCase):
    def test_exact_route_label_occurrences(self):
        tree = ast.parse((ROOT / "compliance_common/review.py").read_text())
        literals = Counter(digest(n.value) for n in ast.walk(tree) if isinstance(n, ast.Constant))
        assignment = next(n for n in tree.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "_MARCH_DIAGNOSTIC_ROUTES" for t in n.targets))
        selected = Counter(digest(n.value) for n in ast.walk(assignment.value) if isinstance(n, ast.Constant))
        for name, (identity, count) in EXPECTED.items():
            with self.subTest(domain=name):
                self.assertIn(name, review._MARCH_DIAGNOSTIC_ROUTES)
                self.assertEqual(literals[identity], count)
                self.assertEqual(selected[identity], count)

    def test_released_cases_and_opt_in_removal(self):
        fixture = test_review_engine.EngineTests()
        fixture.setUpClass()
        fixture.test_all_diagnostic_native_routes_against_released_cases()
        route = test_rdd_march_route_candidate.MarchRouteCandidate()
        route.test_removed_domain_is_held_even_with_opt_in()
