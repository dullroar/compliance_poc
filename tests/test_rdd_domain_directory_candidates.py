"""Exact native domain directory identities and locked-order validation."""
import ast
from collections import Counter
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from compliance_common import review_wire
from scripts.check_rdd_coverage import digest

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    '286569fecc37de86c5e5712f1722efba5f1c676d189628f9b3b28ee400d35d86': 1,
    '3f6f801f077608fa33f2a97669b3aae36c220efd1450553bd59a1e2becaf230b': 1,
    '4969706a417e28658ec534f5c2015844ff3fa042a7714a38f809d21b12340099': 1,
    '57b79599981bbd71b4396aa3f0c4134471f755f29dea3c56cc9558f5b1fbdaea': 1,
    '701314717bee24920c853bb612af5e6ec2c911c39b1db09b754436cb20e5f6dc': 1,
    '79d1f509c4f1a42a45532fff11659b7d26631e8356742d86ba4f831cf661e345': 1,
    'b1a900a0f98bd29bd21d2c6974492b6aee97105deb03f0728e4a06316b64ca09': 1,
    'b320ec213cccdd64f2823c98f86a5212d7c9b4ee5d2fef2cbc68b0f580060f77': 1,
    'b3372d3d08d846847f474ae3bd982096f99ea46d11153a1b657509bfb41ab81e': 1,
    'b5b80e7abdd65c10a1e58e54dea342e8c9a05c67a4bbc3201ec934f1a3324762': 1,
    'fcb9f0d0040452cf23fc8bd2709b1aefd89bb8425ec21c488c48c72c2124aa3b': 1,
}

class DomainDirectoryCandidates(unittest.TestCase):
    def test_exact_directory_literals(self):
        tree = ast.parse((ROOT / "compliance_common/review_wire.py").read_text())
        literals = Counter(digest(n.value) for n in ast.walk(tree) if isinstance(n, ast.Constant))
        node = next(n for n in tree.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "DOMAIN_KEYS" for t in n.targets))
        selected = Counter(digest(n.value) for n in ast.walk(node.value) if isinstance(n, ast.Constant))
        for identity, count in EXPECTED.items():
            with self.subTest(identity=identity):
                self.assertEqual(literals[identity], count)
                self.assertEqual(selected[identity], count)

    def test_locked_directory_and_changed_missing_domain(self):
        directory = json.loads((ROOT / "suite_data/contracts/directory.json").read_text())
        self.assertEqual(review_wire.DOMAIN_KEYS, tuple(item["key"] for item in directory["domains"]))
        self.assertIn("request", review_wire._wire_contract())
        for changed in (review_wire.DOMAIN_KEYS[:-1], ("changed",) + review_wire.DOMAIN_KEYS[1:]):
            with self.subTest(changed=changed), patch.object(review_wire, "DOMAIN_KEYS", changed):
                with self.assertRaisesRegex(review_wire.ContractError, "wire directory mismatch"):
                    review_wire._wire_contract()
