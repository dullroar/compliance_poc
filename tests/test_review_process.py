"""Real local process and role projection against the installed release."""
import copy
import os
from pathlib import Path
import subprocess
import sys
import unittest

from compliance_common import review, review_views, review_wire as wire

ROOT = Path(__file__).resolve().parents[1]


class ReviewProcessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.vector = wire.loads((wire.DATA / "vectors/exchange-1.1.json").read_bytes())["examiner"]["request"]
        cls.lock = wire.verify_release(wire.ROOT)

    def request(self, role):
        request = copy.deepcopy(self.vector)
        request.update(role=role, bundle_digest=self.lock["bundle_id"], config_digest=self.lock["config_sha256"])
        request["input_digest"] = wire.input_digest(request)
        return request

    def run_process(self, data):
        env = {"PATH": os.environ.get("PATH", ""), "PYTHONPATH": str(ROOT), "PYTHONNOUSERSITE": "1"}
        return subprocess.run([sys.executable, "-m", "orchestrator.los_review"], cwd=ROOT, env=env,
                              input=data, capture_output=True, timeout=10)

    def test_both_roles_use_real_native_ybs_and_equal_commitments(self):
        responses = []
        for role in ("examiner", "loan_officer"):
            request = self.request(role)
            result = self.run_process(wire.canonical(request))
            self.assertEqual(result.returncode, 0, result.stderr.decode())
            self.assertEqual(result.stderr, b"")
            response = wire.loads(result.stdout)
            wire.validate_response(response, request, [])
            ybs = next(x for x in response["domains"] if x["domain"] == "ybs")
            self.assertEqual(ybs["state"], "unable_to_determine")
            self.assertEqual(ybs["comparison"], "not_run")
            self.assertEqual(response["auditor"]["state"], "not_run")
            self.assertNotIn("decision", response["view"])
            self.assertNotIn(b"349999.99", result.stdout)
            self.assertEqual(response["view"]["kind"], role)
            responses.append(response)
        for field in ("input_digest", "decision_digest", "decisions_digest", "comparison_digest"):
            self.assertEqual(responses[0][field], responses[1][field])
        self.assertNotIn("findings", responses[1]["view"])

    def test_invalid_and_oversized_input_is_sanitized(self):
        for data in (b'{"secret":"private"}', b"x" * (wire.MAX_BYTES + 1)):
            result = self.run_process(data)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, b"")
            self.assertEqual(result.stderr, b"Review unavailable.\n")

    def test_hpml_actual_native_result_is_committed(self):
        from test_review_dispatch import DispatchTests
        DispatchTests.setUpClass()
        request = DispatchTests().request(consumer_purpose=False)
        response, decisions, proofs = review_views.assemble(wire.canonical(request))
        hpml = next(row for row in response["domains"] if row["domain"] == "hpml")
        self.assertEqual(hpml["state"], "not_applicable")
        self.assertEqual(decisions["hpml"]["rules"], [{"rule_id": "HPML-SCOPE", "outcome": "does_not_apply"}])
        wire.validate_response(response, request, proofs)

    def test_unproved_route_and_native_error_are_not_passes(self):
        request = self.request("examiner")
        results = review.dispatch(wire.canonical(request))
        item = next(x for x in results["domains"] if x["domain"] == "ybs")
        item.update(state="unavailable", reason="native_evaluation_failed")
        item.pop("decision")
        response, decisions, _ = review_views.project(request, results)
        self.assertEqual(next(x for x in response["domains"] if x["domain"] == "ybs")["state"], "unavailable")
        self.assertNotIn("ybs", decisions)

    def test_ybs_rule_family_is_bounded_and_ambiguous_fails(self):
        catalog = wire._catalog(self.lock)
        self.assertEqual(wire.catalog_rule(catalog, "ybs", "YBS-CASE-SMALL-OBLIGORS")["id"], "YBS-CASE-*-OBLIGORS")
        for name in ("YBS-CASE-OTHER-OBLIGORS", "YBS-CASE-SMALL-OBLIGORS-EXTRA"):
            with self.assertRaises(wire.ContractError):
                wire.catalog_rule(catalog, "ybs", name)
        with self.assertRaises(wire.ContractError):
            wire.catalog_rule(catalog, "hpml", "YBS-CASE-SMALL-OBLIGORS")


if __name__ == "__main__":
    unittest.main()
