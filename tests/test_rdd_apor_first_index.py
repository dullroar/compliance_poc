"""Exact zero indexes in the fixed APOR evidence bridge."""
import ast
from itertools import permutations
from pathlib import Path
import unittest

from compliance_common import review
from scripts.check_rdd_coverage import digest
from tests.test_rdd_dispatch_candidates import DispatchCandidateTests


class AporFirstIndex(unittest.TestCase):
    def test_exact_zero_uses(self):
        tree = ast.parse(Path(review.__file__).read_text())
        identity = '5feceb66ffc86f38d952786c6d696c79c2dbc239dd4e91b46729d73a27fb57e9'
        uses = [ast.unparse(n) for n in ast.walk(tree) if isinstance(n, ast.Subscript)
                and isinstance(n.slice, ast.Constant) and digest(n.slice.value) == identity]
        self.assertCountEqual(uses, ['found[0]', 'scoped[0]'])
        self.assertEqual(sum(isinstance(n, ast.Constant) and digest(n.value) == identity
                             for n in ast.walk(tree)), 2)

    def test_unique_evidence_and_distinct_loan_term_source(self):
        DispatchCandidateTests().test_apor_evidence_is_unique_distinct_and_matches_reference()
        case = {'amortization_type': 'fixed', 'apor_term_years': 30,
                'apor_reference': {'source': 'ref-table', 'product': 'ref-apor-fixed-30-year'}}
        evidence = [{'domain': 'hpml', 'field': field, 'source_ref': source}
                    for field, source in (('/amortization_type', 'ref-terms'),
                                          ('/apor_term_years', 'ref-term-years'),
                                          ('/apor_reference/product', 'ref-table'))]
        for order in permutations(evidence):
            with self.subTest(order=order):
                self.assertEqual(review._hpml_wire_case(case, list(order))['pricing_product'],
                                 {'amortization_type': 'fixed', 'term_years': 30})
        conflicting = [dict(row) for row in evidence]
        conflicting[2]['source_ref'] = 'ref-terms'
        case['apor_reference']['source'] = 'ref-terms'
        self.assertEqual(review._hpml_wire_case(case, conflicting), case)
