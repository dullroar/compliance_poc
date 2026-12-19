"""Exact pointer escaping in the bounded native decimal path guard."""
import ast
from collections import Counter
from decimal import Decimal
from pathlib import Path
import unittest
from compliance_common.review import _unproved_decimal, _has_decimal
from scripts.check_rdd_coverage import digest

EXPECTED = {
    '093f97d967c86f9d30c7b61566f67e5a0a5d1bc9ca2768d5944e8f156e5c22c7': 2,
    '16c3d111bd01f76b3faee19640ce99a4c98c183c73ed04cce0e06bcc10d6aaa6': 2,
    '16eb8153916778ee5d314967029a338bc6e510c9972c48f1cffb93639389e7dd': 2,
    'df7e940f72aa93cbcb6d70cc35124b0767c7a0e353043c7c24b660ea9be7b952': 6,
}


class DecimalPathCandidates(unittest.TestCase):
    def test_exact_literals(self):
        tree = ast.parse((Path(__file__).resolve().parents[1] / 'compliance_common/review.py').read_text())
        found = Counter(digest(n.value) for n in ast.walk(tree) if isinstance(n, ast.Constant))
        for identity, count in EXPECTED.items():
            with self.subTest(identity=identity): self.assertEqual(found[identity], count)

    def test_exact_allowed_and_escaped_or_missing_paths(self):
        number = Decimal('1.25')
        self.assertFalse(_unproved_decimal({'apr': number}))
        self.assertFalse(_unproved_decimal({}))
        self.assertFalse(_has_decimal({"apr": number}, domain="hmda"))
        self.assertFalse(_has_decimal({}, domain="hmda"))
        for changed in ({'/apr': number}, {'~apr': number}, {'apr': {'x': number}}, {'apr': [number]}):
            with self.subTest(case=changed):
                self.assertTrue(_unproved_decimal(changed))
                self.assertTrue(_has_decimal(changed, domain="hmda"))
