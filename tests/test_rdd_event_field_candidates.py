"""Locked event-field identities and native evidence validation."""
import ast
from collections import Counter
import copy
from pathlib import Path
import unittest
from compliance_common import review_wire
from scripts.check_rdd_coverage import digest
import test_review_engine

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    'cfde38a092185ff49077f6c1e1a8863458b9b322e6d65c4c697215f34c6d1ddd': 1,
    'b056dd96bf54b7f3dda5c607c70866667dc38763266503689d8ff5484004162d': 1,
    'b45106c91d4371d9ed95fe003a3ebe40e6f56f169b4dcdec2db32597c6707a6e': 1,
    '0807ce842aee519403b764131eee1dc3a4848c949a635ffabbf343abab61198e': 1,
    'dcd8f281121529a2936a20fdae644dfbbadbf2ff2f9fb80ada2e28c18c77e895': 1,
    '7016afe91be3abcb650161a4a62d29f46aaa685a1f3849bf13240d08847b6076': 1,
    'e08ea766d3f98deebe47d0faef1d2a614f3af8f4ab14ea438b8b0db4d1cd3584': 1,
}

class EventFieldCandidates(unittest.TestCase):
    def test_exact_event_map_sites(self):
        tree = ast.parse((ROOT / "compliance_common/review_wire.py").read_text())
        literals = Counter(digest(n.value) for n in ast.walk(tree) if isinstance(n, ast.Constant))
        node = next(n for n in tree.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "EVENT_FIELDS" for t in n.targets))
        selected = Counter(digest(n.value) for n in ast.walk(node.value) if isinstance(n, ast.Constant))
        for identity, count in EXPECTED.items():
            with self.subTest(identity=identity):
                self.assertEqual(literals[identity], count)
                self.assertEqual(selected[identity], count)

    def test_matching_changed_and_missing_event_evidence(self):
        fixture = test_review_engine.EngineTests()
        fixture.setUpClass()
        request = fixture.request()
        review_wire.validate_request(request)
        for field in ("application_received_date", "decision_date", "rate_set_date", "consummation_date"):
            entries = [e for e in request["evidence"] if e["field"].rsplit("/", 1)[-1] == field]
            event = next(e for e in entries if review_wire._pointer(next(c for c in request["cases"] if c["domain"] == e["domain"])["case"], e["field"]) is not None)
            for mode in ("changed", "missing"):
                changed = copy.deepcopy(request)
                row = next(e for e in changed["evidence"] if e["domain"] == event["domain"] and e["field"] == event["field"])
                if mode == "changed": row["event"] = "other"
                else: del row["event"]
                with self.subTest(field=field, mode=mode), self.assertRaises(review_wire.ContractError):
                    review_wire.validate_request(changed)
