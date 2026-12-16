"""Exact malformed native rule guard candidates and dispatch evidence."""
import ast
from pathlib import Path
import unittest
from scripts.check_rdd_coverage import digest
import test_march_rule_validation

GUARDS = {
    'ad8d5a8ca0efd4a47b4f1bb556e9d0ab295a13f5d6feac2940ce00a383c0dad8',
    'c2f45a4f2b12b85f9bdc659d2118f071f042e8ed271bc35c3278efdb530da7c9',
}


class MarchRuleCandidates(unittest.TestCase):
    def test_exact_guards(self):
        tree = ast.parse((Path(__file__).resolve().parents[1] / 'compliance_common/review.py').read_text())
        found = [digest(ast.dump(n, include_attributes=False)) for n in ast.walk(tree) if isinstance(n, ast.Compare)]
        for identity in GUARDS:
            with self.subTest(identity=identity): self.assertEqual(found.count(identity), 1)

    def test_valid_and_malformed_results(self):
        fixture = test_march_rule_validation.MarchRuleValidationTests()
        fixture.setUpClass()
        fixture.test_complete_and_malformed_native_results()
