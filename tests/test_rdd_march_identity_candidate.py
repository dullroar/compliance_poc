"""Proof of the exact native identity guard on March diagnostics."""
import ast
import copy
from pathlib import Path
import unittest
from unittest.mock import patch
from compliance_common import review
from scripts.check_rdd_coverage import digest
import test_review_engine

FALLBACKS = {
    '71d2ef3682e10543a6fe010c33514398267e8babee29931a642fb052620f600a',
    'de8eec6fba5e2955cf60d136e4169645e0e7aa2cbca2f3f07c961018cc4b7696',
}
PACK_GUARD = '72d6e9b8a58c5bcbdbdee306ece68af14fc7cec41923ebc1a0a6f99c61822125'
GUARD = '002a9118c1785236b5ab78011ececf52229942238735082712ce322e6c95f629'


class MarchIdentityCandidate(unittest.TestCase):
    def test_exact_guard(self):
        tree = ast.parse((Path(__file__).resolve().parents[1] / 'compliance_common/review.py').read_text())
        identities = [digest(ast.dump(n, include_attributes=False)) for n in ast.walk(tree) if isinstance(n, ast.Compare)]
        self.assertEqual(identities.count(GUARD), 1)
        self.assertEqual(identities.count(PACK_GUARD), 1)
        calls = [digest(ast.dump(n, include_attributes=False)) for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in {"get", "setdefault"} and len(n.args) >= 2]
        for identity in FALLBACKS:
            with self.subTest(identity=identity): self.assertEqual(calls.count(identity), 1)

    def test_matching_changed_and_missing_evaluator_identity(self):
        fixture = test_review_engine.EngineTests()
        fixture.setUpClass()
        request = fixture.request()
        case = copy.deepcopy(next(v['complete']['case'] for v in fixture.fixture.cases if v['domain'] == 'brr'))
        decision = review._march_diagnostic('brr', case, request)
        self.assertEqual(decision['evaluator']['name'], 'brr')
        for identity in ('ecoa', None):
            mutated = copy.deepcopy(decision)
            if identity is None:
                mutated.pop('evaluator')
            else:
                mutated['evaluator']['name'] = identity
            with self.subTest(identity=identity), patch('compliance_mcp.brr.evaluate_brr', return_value=mutated):
                with self.assertRaisesRegex(review.DispatchError, 'native identity mismatch'):
                    review._march_diagnostic('brr', case, request)

    def test_matching_changed_and_missing_pack_identity(self):
        fixture = test_review_engine.EngineTests()
        fixture.setUpClass()
        request = fixture.request()
        case = copy.deepcopy(next(v["complete"]["case"] for v in fixture.fixture.cases if v["domain"] == "brr"))
        decision = review._march_diagnostic("brr", case, request)
        self.assertEqual(decision["rule_pack"]["id"], "brr")
        for identity in ("ecoa", None):
            mutated = copy.deepcopy(decision)
            if identity is None:
                mutated.pop("rule_pack")
            else:
                mutated["rule_pack"]["id"] = identity
            with self.subTest(identity=identity), patch("compliance_mcp.brr.evaluate_brr", return_value=mutated):
                with self.assertRaisesRegex(review.DispatchError, "native identity mismatch"):
                    review._march_diagnostic("brr", case, request)
