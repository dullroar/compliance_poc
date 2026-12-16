"""Regression evidence for the fixed-rate APOR bridge candidate."""
import ast
from pathlib import Path
import unittest

from compliance_common.review import _hpml_wire_case
from scripts.check_rdd_coverage import digest


class FixedBridgeCandidateTest(unittest.TestCase):
    def test_fixed_guard_and_nonfixed_hold(self):
        source = Path(__file__).resolve().parents[1] / "compliance_common/review.py"
        tree = ast.parse(source.read_text(encoding="utf-8"))
        comparison = "1e0329270786f7a3b79ef9532307067b170a2aafe86ae795eddd8c3ceecc7713"
        self.assertEqual(sum(digest(ast.dump(node, include_attributes=False)) == comparison
                             for node in ast.walk(tree) if isinstance(node, ast.Compare)), 1)
        case = {"amortization_type": "fixed", "apor_term_years": 30,
                "apor_reference": {"source": "table", "product": "ref-apor-fixed-30-year"}}
        evidence = [{"domain": "hpml", "field": field, "source_ref": source_ref}
                    for field, source_ref in (("/amortization_type", "terms"),
                                              ("/apor_term_years", "terms"),
                                              ("/apor_reference/product", "table"))]
        self.assertEqual(_hpml_wire_case(case, evidence)["pricing_product"],
                         {"amortization_type": "fixed", "term_years": 30})
        adjustable = dict(case, amortization_type="adjustable")
        self.assertEqual(_hpml_wire_case(adjustable, evidence), adjustable)


if __name__ == "__main__":
    unittest.main()
