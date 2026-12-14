"""Exact empty defaults for decimal paths and the HPML product bridge."""
import ast
from collections import Counter
from decimal import Decimal
from pathlib import Path
import unittest
from compliance_common import review
from scripts.check_rdd_coverage import digest

IDENTITY = '12ae32cb1ec02d01eda3581b127c1fee3b0dc53572ed6baf239721a03d82e126'


class EmptyDefaultCandidate(unittest.TestCase):
    def test_exact_empty_string_occurrences(self):
        tree = ast.parse((Path(__file__).resolve().parents[1] / 'compliance_common/review.py').read_text())
        found = Counter(digest(n.value) for n in ast.walk(tree) if isinstance(n, ast.Constant))
        self.assertEqual(found[IDENTITY], 4)
        scopes = Counter()
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                scopes[node.name] += sum(isinstance(n, ast.Constant) and digest(n.value) == IDENTITY for n in ast.walk(node))
        self.assertEqual(+scopes, {"_unproved_decimal": 1, "_hpml_wire_case": 1, "_has_decimal": 2})

    def test_empty_paths_and_domain_remain_scoped(self):
        value = {'apr': Decimal('1.25')}
        self.assertFalse(review._unproved_decimal(value))
        self.assertTrue(review._unproved_decimal(value, path='/different'))
        self.assertFalse(review._has_decimal(value, domain='hmda'))
        self.assertTrue(review._has_decimal(value))
        self.assertTrue(review._has_decimal(value, domain='hmda', path='/different'))
        self.assertFalse(review._has_decimal({}, domain='hmda'))

    def test_missing_and_changed_product_do_not_bridge(self):
        case = {'amortization_type': 'fixed', 'apor_term_years': 30,
                'apor_reference': {'source': 'table', 'product': 'ref-apor-fixed-30-year'}}
        evidence = [{'domain': 'hpml', 'field': field, 'source_ref': ref} for field, ref in (
            ('/amortization_type', 'terms'), ('/apor_term_years', 'terms'), ('/apor_reference/product', 'table'))]
        self.assertIn('pricing_product', review._hpml_wire_case(case, evidence))
        for product in (None, '', 'ref-apor-variable-30-year'):
            changed = dict(case, apor_reference={'source': 'table', 'product': product})
            with self.subTest(product=product):
                self.assertEqual(review._hpml_wire_case(changed, evidence), changed)
        missing = dict(case, apor_reference={'source': 'table'})
        self.assertEqual(review._hpml_wire_case(missing, evidence), missing)
