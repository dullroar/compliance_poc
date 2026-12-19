"""Behavioral evidence for exact dispatch and HPML bridge guard candidates."""
import ast
from pathlib import Path
import unittest
from unittest.mock import patch

from compliance_common import review
from scripts.check_rdd_coverage import digest
from tests import test_review_dispatch as dispatch_fixture


GUARDS = {
    "registry_members": "2c49df19f3645e3275c0d5694573c539d881e2aa2774bba867fa26766c41c052",
    "registry_unique": "3827c51a37501918f17c28f8c7082fd9e5858036bd084c985738e0447b28119b",
    "evidence_unique": "d25769116999a5a8c818e4f24c3c02aef38280fd389ee1b9b326de812ed9c044",
    "source_distinct": "e8949edb4b36547877445e157d15f4bca77992e64f200c2cf7c70ab64e0488b6",
    "source_matches": "627b8f732ed4d823c1903f70108a24d5c21b254b944ae17f84b1e9df27513540",
    "evidence_domain": "e48f09088e973ee61c2c544de50a2b068510a449be89fdf4e0ee4c72af17dd68",
    "evidence_field": "6e98475a389cdc3a76baa2c182d78ff2015df924193907bcf8f91fa5bd5975f5",
    "term_type": "7073f1b4c86b5b72da1a19aac9490e54a798a12ae2a2e905a7f4b8e9b0f69dbe",
    "term_range": "c86e13aeb4dbdafb31e517f7d94e32028664b99ffbe8ee5d6421353b6318a038",
}


class DispatchCandidateTests(unittest.TestCase):
    def test_exact_guard_identities(self):
        source = Path(__file__).resolve().parents[1] / "compliance_common/review.py"
        hashes = [digest(ast.dump(n, include_attributes=False)) for n in ast.walk(ast.parse(source.read_text()))
                  if isinstance(n, ast.Compare)]
        for value in GUARDS.values():
            self.assertEqual(hashes.count(value), 1)

    def test_registry_mismatch_rejected_before_native_dispatch(self):
        fixture = dispatch_fixture.DispatchTests()
        fixture.setUpClass()
        request = fixture.request()
        members = list(review.regimes.keys())
        for bad in (members[:-1], members + [members[0]]):
            with self.subTest(bad=bad), patch.object(review.regimes, "keys", return_value=bad), \
                 patch("compliance_mcp.hpml.rules.evaluate_hpml_current") as native:
                with self.assertRaisesRegex(review.DispatchError, "native registry mismatch"):
                    fixture.run_request(request)
                native.assert_not_called()

    def test_apor_evidence_is_unique_distinct_and_matches_reference(self):
        case = {"amortization_type": "fixed", "apor_term_years": 30,
                "apor_reference": {"source": "table", "product": "ref-apor-fixed-30-year"}}
        evidence = [{"domain": "hpml", "field": field, "source_ref": ref}
                    for field, ref in (("/amortization_type", "terms"),
                                       ("/apor_term_years", "terms"),
                                       ("/apor_reference/product", "table"))]
        self.assertIn("pricing_product", review._hpml_wire_case(case, evidence))
        duplicate = evidence + [dict(evidence[0])]
        shared = [dict(e) for e in evidence]
        shared[2]["source_ref"] = "terms"
        mismatch = [dict(e) for e in evidence]
        mismatch[2]["source_ref"] = "other-table"
        wrong_domain = [dict(e) for e in evidence]
        wrong_domain[0]["domain"] = "ybs"
        wrong_field = [dict(e) for e in evidence]
        wrong_field[0]["field"] = "/different"
        for bad in (evidence[:-1], duplicate, shared, mismatch, wrong_domain, wrong_field):
            with self.subTest(evidence=bad):
                self.assertEqual(review._hpml_wire_case(case, bad), case)
        for years in (True, 0, 51, "30"):
            bad = dict(case, apor_term_years=years)
            with self.subTest(years=years):
                self.assertEqual(review._hpml_wire_case(bad, evidence), bad)
        for years in (1, 50):
            self.assertIn("pricing_product", review._hpml_wire_case(dict(case, apor_term_years=years), evidence))
