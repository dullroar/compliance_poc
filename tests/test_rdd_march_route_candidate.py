"""The checked March route membership is opt-in and domain scoped."""
import ast
from pathlib import Path
import unittest
from unittest.mock import patch
from compliance_common import review, review_wire
from scripts.check_rdd_coverage import digest
import test_review_engine

GUARD = '65d109a0e408ea94b7b146402be3428e94658f83431dac6cc5304948b193a810'


class MarchRouteCandidate(unittest.TestCase):
    def test_exact_guard(self):
        tree = ast.parse((Path(__file__).resolve().parents[1] / 'compliance_common/review.py').read_text())
        found = [digest(ast.dump(n, include_attributes=False)) for n in ast.walk(tree) if isinstance(n, ast.Compare)]
        self.assertEqual(found.count(GUARD), 1)

    def test_opt_in_included_domains_and_ordinary_holds(self):
        fixture = test_review_engine.EngineTests()
        fixture.setUpClass()
        fixture.test_diagnostics_are_opt_in_and_keep_native_identities()
        fixture.test_decision_stage_allows_brr_and_ecoa_only()

    def test_removed_domain_is_held_even_with_opt_in(self):
        fixture = test_review_engine.EngineTests()
        fixture.setUpClass()
        request = fixture.request()
        routes = review._MARCH_DIAGNOSTIC_ROUTES - {"brr"}
        with patch.object(review, "_MARCH_DIAGNOSTIC_ROUTES", routes):
            result = review.dispatch(review_wire.canonical(request), march_fixture=True)
        self.assertEqual(next(row for row in result["domains"] if row["domain"] == "brr")["reason"], "current_route_unproved")
