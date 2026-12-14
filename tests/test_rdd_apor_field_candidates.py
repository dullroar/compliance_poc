"""Exact HPML provenance field literals and their behavioral boundaries."""
import ast
from collections import Counter
from pathlib import Path
import unittest
from scripts.check_rdd_coverage import digest
from compliance_common.review import _hpml_wire_case
from compliance_mcp.hpml.rules import _current_apor_product
from tests import test_rdd_dispatch_candidates, test_rdd_march_candidates

EXPECTED = {
    '0731924229ad1fb972741a2ef7d25b551325332bfcea5f70af4911b3af9f5f24': 1,
    'abc1428875e25a2ea6105681442fc2ff6fb1e9a5bee1649a393ac298f159b08b': 1,
    'e9a7059122ab7bcea741c41ca5ab5f1e5149722929debf49f960de71fa3d59b8': 1,

    '073171f7f5e1438ae632cb252bda87d19e1bfab1a0ba309e91bdd645886f24ea': 2,
    '12aff05139e917c8d6fe0daaa3e2191c2ee3434e51a6a5b5f67e001847ebd5aa': 1,
    '1835d0878b224170907509bcecd354dd30f4a5ff28803a84964cbbf9edcec866': 1,
    '4511ff51bc465aa3e971448f226b75527d6921eda42386c908ef19084ad35fb6': 2,
    '735a2c5e7899a9af2201383316043b46b8f8414450a8cb9f8bacda756c17d969': 3,
    'bf63f3468b3699035f433c00605d74f7ca766d32cf1af7967d7360f69508646b': 1,
    'ebd18aa44c7b695909d5163ebc45e03409d24a224ca676014a51f2881ddc820c': 2,
    'f372b572d462ab6895633878752a72ea2de62a8db7abf32f0b6e772d31359cb5': 1,

    '00205107fb3074b0298c52e5d4e20e22d6418c1c683abf8c81efc58f3dbcd067': 2,
    '1dd3f39d441f69f1779486ab6c1f4391e84f7d74aa558d289691e7feae5b9eba': 1,
    '474f7bdd733a34734e9e067b7018e84bdc9f8a9306b7b99184ab97fd395e28a2': 1,
    '7016afe91be3abcb650161a4a62d29f46aaa685a1f3849bf13240d08847b6076': 1,
    '74f387da423fa965d8029d1aa7ce732cf05f448ac8249ddb499440b42666208f': 1,
    'b33d34f485aa141880b4c886a9a627d38b7761c29d89ca9b1f954b01cf9a36fe': 5,
    'c552e3aea55fd89e9bf512c47b3587b671e9a4f4705674a4e0fa0ee853758558': 1,
    'cd9dae31be226111aec16afda620149850a8fba7701ac9a7e3286d59d1c5627c': 2,
    'd9aa02abdaa560f0bd5e8e28f468a4b24a375d5594fc62109e73c52a45ef6002': 2,
    'ec696d7da30390a24ae14e4b8ababb549b1e9ba80f60a0cbfd53cb661ec0a99d': 1,
}

class AporFieldCandidates(unittest.TestCase):
    def test_exact_literals(self):
        tree = ast.parse((Path(__file__).resolve().parents[1] / "compliance_common/review.py").read_text())
        actual = Counter(digest(n.value) for n in ast.walk(tree) if isinstance(n, ast.Constant))
        for identity, count in EXPECTED.items():
            with self.subTest(identity=identity): self.assertEqual(actual[identity], count)

    def test_fixed_product_mapping_and_changed_product(self):
        case = {"amortization_type": "fixed", "apor_term_years": 30, "apor_reference": {"source": "table", "product": "ref-apor-fixed-30-year"}}
        evidence = [{"domain": "hpml", "field": field, "source_ref": ref} for field, ref in (("/amortization_type", "terms"), ("/apor_term_years", "terms"), ("/apor_reference/product", "table"))]
        self.assertEqual(_hpml_wire_case(case, evidence)["pricing_product"], {"amortization_type": "fixed", "term_years": 30})
        mismatch = dict(case, apor_reference={"source": "table", "product": "ref-apor-fixed-31-year"})
        native = _hpml_wire_case(mismatch, evidence)
        missing = []
        self.assertFalse(_current_apor_product(native, [], missing))
        self.assertEqual(missing[0]["field"], "apor_reference.product")
        for product in ("ref-apor-variable-30-year", "ref-apor-fixed-30-month", None):
            bad = dict(case, apor_reference={"source": "table", "product": product})
            with self.subTest(product=product): self.assertEqual(_hpml_wire_case(bad, evidence), bad)

    def test_source_and_field_mutations_and_missing_evidence(self):
        test_rdd_dispatch_candidates.DispatchCandidateTests().test_apor_evidence_is_unique_distinct_and_matches_reference()
        fixture = test_rdd_march_candidates.MarchCandidateTests()
        fixture.setUp()
        fixture.test_complete_consistent_evidence_and_scope()
        fixture.test_march_window_is_half_open()
