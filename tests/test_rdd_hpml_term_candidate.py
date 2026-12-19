"""The native HPML bridge accepts only fixed whole-year terms 1 through 50."""
import ast
from collections import Counter
from pathlib import Path
import unittest
from compliance_common.review import _hpml_wire_case
from scripts.check_rdd_coverage import digest

IDENTITY = '1a6562590ef19d1045d06c4055742d38288e9e6dcd71ccde5cee80f1d5a774eb'


class HpmlTermCandidate(unittest.TestCase):
    def test_exact_limit(self):
        tree = ast.parse((Path(__file__).resolve().parents[1] / 'compliance_common/review.py').read_text())
        counts = Counter(digest(n.value) for n in ast.walk(tree) if isinstance(n, ast.Constant))
        self.assertEqual(counts[IDENTITY], 1)

    def test_boundaries_and_missing_term(self):
        evidence = [{'domain': 'hpml', 'field': path, 'source_ref': ref} for path, ref in
                    (('/amortization_type', 'terms'), ('/apor_term_years', 'terms'), ('/apor_reference/product', 'table'))]
        for term, accepted in ((0, False), (1, True), (49, True), (50, True), (51, False), (None, False)):
            case = {'amortization_type': 'fixed', 'apor_reference': {'source': 'table', 'product': f'ref-apor-fixed-{term}-year'}}
            if term is not None: case['apor_term_years'] = term
            with self.subTest(term=term):
                native = _hpml_wire_case(case, evidence)
                if accepted: self.assertEqual(native['pricing_product']['term_years'], term)
                else: self.assertEqual(native, case)
