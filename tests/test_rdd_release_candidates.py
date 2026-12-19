"""Candidate identity and fail-closed dispatch regression evidence."""
import ast
import copy
from decimal import Decimal
from pathlib import Path
import unittest
from unittest.mock import patch

from compliance_common import review
from compliance_mcp.hpml.rules import evaluate_hpml_current
from scripts.check_rdd_coverage import digest
from tests import test_review_dispatch as fixtures


GUARDS = {
    "decimal_path": "c930a4834c3ae7dc25546ac33a906c5c02ca49b6775c9be2b47bcd67eb372862",
    "marker_field": "cad1bd5933175eede3d46d7ce34917c82e8d8acef061cd1a88f3c9b72d4517ed",
    "marker_exact": "852c11b3caa5603d717ec92ed57d523de896fa939fba85b48d92cfa55a26fe26",
}


class ReleaseCandidateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture = fixtures.DispatchTests()
        cls.fixture.setUpClass()

    def test_exact_guard_identities(self):
        source = Path(__file__).resolve().parents[1] / "compliance_common/review.py"
        hashes = [digest(ast.dump(n, include_attributes=False)) for n in ast.walk(ast.parse(source.read_text()))
                  if isinstance(n, ast.Compare)]
        for value in GUARDS.values():
            self.assertEqual(hashes.count(value), 1)

    def test_unproved_fractional_path_is_held(self):
        request = self.fixture.request(applicable_conforming_limit=Decimal("832750.01"))
        result = self.fixture.run_request(request)
        self.assertEqual(self.fixture.domain(result, "hpml")["reason"], "fractional_path_unproved")

    def test_hpml_release_marker_must_be_present_once_and_equal(self):
        request = self.fixture.request()
        for mode in ("changed", "missing", "duplicate"):
            def evaluate(case):
                result = evaluate_hpml_current(case)
                facts = result["facts_used"]
                marker = next(f for f in facts if f["field"] == "foundation_bundle_id")
                if mode == "changed":
                    marker["value"] = "a" * 64
                elif mode == "missing":
                    facts.remove(marker)
                else:
                    facts.append(copy.deepcopy(marker))
                return result
            with self.subTest(mode=mode), patch("compliance_mcp.hpml.rules.evaluate_hpml_current", side_effect=evaluate):
                result = self.fixture.run_request(request)
                self.assertEqual(self.fixture.domain(result, "hpml")["reason"], "native_release_mismatch")
