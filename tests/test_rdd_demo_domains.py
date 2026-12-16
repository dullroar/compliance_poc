"""Offline checks for the released synthetic native replay."""
import copy
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from compliance_common.suite_data import verify_release
from compliance_mcp.elig import evaluate_elig
from scripts import check_rdd_demo_domains as demo


class DomainReplayTests(unittest.TestCase):
    def test_released_vectors_and_auditor_matrix(self):
        with patch("compliance_mcp.elig.evaluate_elig", wraps=evaluate_elig) as actual:
            result = demo.replay()
        self.assertEqual(actual.call_count, 2)
        repeated = demo.replay()
        self.assertEqual(result["kind"], "synthetic_standalone_native_replay")
        self.assertEqual(len(result["domains"]), 18)
        self.assertEqual([[d[k]["decision_id"] for k in ("complete", "changed")] for d in result["domains"]],
                         [[d[k]["decision_id"] for k in ("complete", "changed")] for d in repeated["domains"]])
        for domain in result["domains"]:
            for variant in ("complete", "changed"):
                with self.subTest(domain=domain["domain"], variant=variant):
                    self.assertEqual(domain[variant]["status"], "match")
                    self.assertEqual(len(domain[variant]["decision_id"]), 64)
                    self.assertEqual(domain[variant]["rule_pack"]["id"], domain["domain"])
            self.assertEqual(domain["insufficient"]["status"], "match")
            self.assertEqual(domain["insufficient"]["native_execution"], "not_run")
            self.assertTrue(domain["insufficient"]["wire_validated"])
        ybs = next(d for d in result["domains"] if d["domain"] == "ybs")
        self.assertEqual(ybs["complete"]["observed"], "eligible")
        self.assertEqual(ybs["complete"]["determination"], "Unable To Determine")
        scenarios = result["auditor"]["scenarios"]
        self.assertEqual([s["status"] for s in scenarios], ["match"] * 4)
        self.assertEqual([s["observed"] for s in scenarios], ["satisfied", "not_satisfied", "not_run", "not_run"])
        self.assertTrue(all(s["checks_not_run"] for s in scenarios))

    def test_real_failure_is_scoped_and_redacted(self):
        vectors = json.loads((demo.ROOT / "suite_data/vectors/domain-cases.json").read_bytes())["domains"]
        elig = next(row for row in vectors if row["domain"] == "elig")
        wrong = copy.deepcopy(elig["complete"])
        wrong["expected"] = "different"
        self.assertEqual(demo._evaluate("elig", wrong)["status"], "mismatch")
        with patch("compliance_mcp.elig.evaluate_elig", side_effect=ValueError("private input")):
            failed = demo._evaluate("elig", elig["complete"])
        self.assertEqual(failed["status"], "error")
        self.assertNotIn("private input", repr(failed))
        self.assertEqual(demo._evaluate("elig", elig["changed"])["status"], "match")

    def test_verified_file_is_rechecked_after_release_verification(self):
        lock = verify_release(demo.ROOT)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "suite_data/vectors").mkdir(parents=True)
            (root / "suite_data/manifest.json").write_bytes((demo.ROOT / "suite_data/manifest.json").read_bytes())
            path = root / "suite_data/vectors/domain-cases.json"
            path.write_bytes((demo.ROOT / "suite_data/vectors/domain-cases.json").read_bytes() + b" ")
            with patch.object(demo, "ROOT", root), self.assertRaisesRegex(ValueError, "release file changed"):
                demo.released_file(lock, "vectors/domain-cases.json")

    def test_trace_hook_is_not_run(self):
        with patch.dict(os.environ, {"COMPLIANCE_RULE_TRACE": "/tmp/not-used"}):
            with self.assertRaisesRegex(ValueError, "native trace is active"):
                demo.replay()


if __name__ == "__main__":
    unittest.main()
