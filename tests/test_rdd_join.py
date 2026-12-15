"""Verify reviewed evidence at the join between native inputs and the release."""

from pathlib import Path
import unittest

import yaml

from builders.sourcing import FrozenFetcher, load_registry
from compliance_common import review
from compliance_common.suite_data import historical_source
from scripts.check_rdd_coverage import digest, python_candidates, structured_candidates


ROOT = Path(__file__).resolve().parents[1]
REVIEW_FILE = "compliance_common/review.py"
ONE = "6b86b273ff34fce19d6b804eff5a3f5747ada4eaa22f1d49c01e52ddb7875b4b"
FAQ_LABEL = "652d8b6117cca9ce6072d1755ce4dff0a3f8e88d4e269af6548c99cf99f01359"
FAQ_CANDIDATES = {
    "builders/sources.yaml": "5708ad454efb82fcea18987ee5127e24e8726250399fdd9b1f8fb9c9fa40d69a",
    "compliance_mcp/ybs/pack/manifest.yaml": "d9451056e91274acd09ec15a5d8a2bb6383b6c05f72e1af910e06916cfc7e510",
}


class ReviewJoinTests(unittest.TestCase):
    def test_apor_literal_occurs_five_times(self):
        source = (ROOT / REVIEW_FILE).read_text(encoding="utf-8")
        self.assertEqual(python_candidates(REVIEW_FILE, source)[REVIEW_FILE, "python_literal", ONE], 5)

    def test_apor_table_code_is_read_independently_of_the_loan_term(self):
        case = {
            "amortization_type": "fixed",
            "apor_term_years": 30,
            "apor_reference": {"source": "ref-table", "product": "ref-apor-fixed-25-year"},
        }
        fields = (
            ("/amortization_type", "ref-amortization"),
            ("/apor_term_years", "ref-loan-term"),
            ("/apor_reference/product", "ref-table"),
        )
        evidence = [{"domain": "hpml", "field": field, "source_ref": source} for field, source in fields]
        bridged = review._hpml_wire_case(case, evidence)
        self.assertEqual(bridged["pricing_product"], {"amortization_type": "fixed", "term_years": 30})
        self.assertEqual(bridged["apor_reference"]["product"], "fixed 25-year")
        self.assertEqual(case["apor_reference"]["product"], "ref-apor-fixed-25-year")

        shared = [*evidence[:2], dict(evidence[2], source_ref="ref-loan-term")]
        shared_case = dict(case, apor_reference=dict(case["apor_reference"], source="ref-loan-term"))
        self.assertEqual(review._hpml_wire_case(shared_case, shared), shared_case)

    def test_faq_source_label_points_to_the_pinned_html_in_both_consumers(self):
        registry_path, manifest_path = FAQ_CANDIDATES
        registry = load_registry(ROOT / registry_path)
        manifest = yaml.safe_load((ROOT / manifest_path).read_bytes())
        builder = next(source for source in registry["domains"]["ybs"]["sources"] if source["id"] == "fca-ybs-faq")
        pack = next(source for source in manifest["sources"] if source["id"] == builder["id"])
        fetched = FrozenFetcher(ROOT).fetch(builder)

        self.assertEqual(builder["snapshot"], pack["local_path"])
        self.assertEqual(fetched.url, pack["url"])
        self.assertEqual(fetched.raw, historical_source(ROOT, manifest_path, pack).read_bytes())
        self.assertIn(
            b"<title>Young, beginning, and small farmers and ranchers | Farm Credit Administration</title>",
            fetched.raw,
        )
        self.assertEqual(builder["citation"], "FCA Frequently Asked Questions, Young, beginning, and small farmers and ranchers")
        self.assertEqual(pack["citation"], builder["citation"])
        self.assertNotIn("issue_date", pack)
        for path, data in ((registry_path, registry), (manifest_path, manifest)):
            with self.subTest(path=path):
                count = structured_candidates(path, data)[path, "structured_leaf", FAQ_LABEL]
                self.assertEqual(count, 1)
                self.assertEqual(digest((path, "structured_leaf", FAQ_LABEL, str(count))), FAQ_CANDIDATES[path])
