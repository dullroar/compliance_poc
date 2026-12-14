"""Exact HMDA decimal-path exception for March diagnostics."""
import ast
from decimal import Decimal
from pathlib import Path
import unittest
from compliance_common import review
from scripts.check_rdd_coverage import digest

DOMAIN_GUARD = '4dfc7c3fc4a65441086ee0b7cbff1064740a7f171760bbd2501e3184b9d7ae3b'
GUARD = '25bd9f4baffc027d5d40761976324cdc6724f2f57411bc441c8a05ba76f2808a'


class MarchDecimalCandidate(unittest.TestCase):
    def test_exact_guard(self):
        tree = ast.parse((Path(__file__).resolve().parents[1] / 'compliance_common/review.py').read_text())
        found = [digest(ast.dump(n, include_attributes=False)) for n in ast.walk(tree) if isinstance(n, ast.Compare)]
        self.assertEqual(found.count(GUARD), 1)
        self.assertEqual(found.count(DOMAIN_GUARD), 1)

    def test_exact_supported_fields_and_changed_missing_paths(self):
        value = Decimal('1.26000001')
        for field in ('apr', 'apor', 'reported_rate_spread'):
            with self.subTest(field=field):
                self.assertFalse(review._has_decimal({field: value}, domain='hmda'))
                self.assertTrue(review._has_decimal({field: value}, domain='brr'))
                self.assertTrue(review._has_decimal({field: {'nested': value}}, domain='hmda'))
        self.assertTrue(review._has_decimal({'apr/extra': value}, domain='hmda'))
        self.assertTrue(review._has_decimal({'other': value}, domain='hmda'))
        self.assertFalse(review._has_decimal({}, domain='hmda'))
