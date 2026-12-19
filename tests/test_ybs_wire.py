"""Real native dispatch from the released synthetic v1.1 exchange."""
import copy
from decimal import Decimal
from datetime import date
from pathlib import Path
import unittest
from unittest.mock import patch

from compliance_common import review, review_wire as wire
from compliance_mcp.ybs import current
from compliance_mcp.ybs.wire import evaluate_wire


class YbsWireTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.vector = wire.loads((wire.DATA / "vectors/exchange-1.1.json").read_bytes())["examiner"]["request"]
        cls.lock = wire.verify_release(wire.ROOT)

    def request(self):
        result = copy.deepcopy(self.vector)
        result.update(bundle_digest=self.lock["bundle_id"], config_digest=self.lock["config_sha256"])
        result["input_digest"] = wire.input_digest(result)
        return result

    def evaluate(self, request):
        result = review.dispatch(wire.canonical(request))
        self.assertEqual(result["input_digest"], request["input_digest"])
        return next(item for item in result["domains"] if item["domain"] == "ybs")

    def test_actual_evaluator_and_canonical_amount(self):
        request = self.request()
        first = self.evaluate(request)
        self.assertEqual(first["state"], "evaluated")
        decision = first["decision"]
        self.assertEqual(decision["current_policy"]["bundle_id"], self.lock["bundle_id"])
        self.assertEqual(decision["evaluator"]["name"], "ybs")
        self.assertEqual(len(decision["decision_id"]), 64)
        self.assertIn("Young evidence is not transferred in this review.", first["limitations"])
        self.assertNotIn("date of birth is not recorded", repr(decision).lower())
        encoded = wire.canonical(request)
        self.assertIn(b'349999.99', encoded)
        other = review.dispatch(encoded.replace(b'349999.99', b'349999.9900'))
        second = next(item for item in other["domains"] if item["domain"] == "ybs")
        self.assertEqual(second["decision"]["decision_id"], decision["decision_id"])

    def test_scoped_hold_and_release_mismatch(self):
        request = self.request()
        with patch("compliance_mcp.ybs.wire.evaluate_ybs_current", return_value={"bundle_id": "a" * 64,
                   "policy_rows": {"lender.d06.unique_normal_income": "ref"}, "decision": {}}):
            self.assertEqual(self.evaluate(request)["reason"], "native_evaluation_failed")
        with patch("compliance_mcp.ybs.wire.evaluate_wire", return_value={"bundle_id": "a" * 64,
                   "policy_rows": {"lender.d06.unique_normal_income": "ref"}, "decision": {}, "limitations": []}):
            self.assertEqual(self.evaluate(request)["reason"], "native_release_mismatch")
        with patch("compliance_mcp.ybs.wire.evaluate_ybs_current", return_value={"policy_rows": {}}):
            self.assertEqual(self.evaluate(request)["reason"], "typed_ybs_policy_not_active")

    def test_real_pre_adoption_does_not_discard_supplement_as_success(self):
        entry = self.request()["cases"][5]
        entry["case"]["loan_origination_date"] = "2027-03-01"
        self.assertIsNone(evaluate_wire(entry["case"], entry["supplement"]))

    def test_native_mapping_holds_conflicting_shared_source(self):
        entry = self.request()["cases"][5]
        entry["case"]["primary_obligor_ids"].append("ref-person")
        second = copy.deepcopy(entry["supplement"]["income"][0])
        second["subject_ref"] = "ref-person"
        second["sources"][0]["amount"] = Decimal("350000")
        entry["supplement"]["income"].append(second)
        result = evaluate_wire(entry["case"], entry["supplement"])
        self.assertTrue(any("conflicting income source" in item for item in result["limitations"]))

    def test_unknown_wire_version_rejected_before_dispatch(self):
        request = self.request()
        request["version"] = "2.0"
        request["input_digest"] = wire.input_digest(request)
        with self.assertRaises(wire.ContractError):
            self.evaluate(request)

    def test_exact_total_above_boundary(self):
        self.assertEqual(current._exact_sum([Decimal("99"), Decimal("1.00000000000000000000000000001")]),
                         Decimal("100.00000000000000000000000000001"))

    def test_actual_income_boundary_and_missing_review(self):
        for amount, expected in ((Decimal("349999.99"), "eligible"), (Decimal("350000"), "not_eligible")):
            request = self.request()
            request["cases"][5]["supplement"]["income"][0]["sources"][0]["amount"] = amount
            request["input_digest"] = wire.input_digest(request)
            result = self.evaluate(request)
            self.assertEqual(result["state"], "evaluated")
            small = next(row for row in result["decision"]["rule_results"] if row["rule_id"] == "YBS-CASE-SMALL-OBLIGORS")
            self.assertEqual(small["outcome"], expected)
        request = self.request()
        request["cases"][5]["supplement"]["income"][0]["signed"] = False
        request["input_digest"] = wire.input_digest(request)
        result = self.evaluate(request)
        self.assertEqual(result["state"], "evaluated")
        self.assertTrue(any("normal-year" in item for item in result["limitations"]))

    def test_native_owner_and_source_mapping_through_wire(self):
        request = self.request()
        entry = request["cases"][5]
        native = evaluate_wire(entry["case"], entry["supplement"])
        self.assertEqual(native["evidence"]["income"]["ref-entity"]["sources"],
                         [{"id": "ref-income", "amount": "349999.99"}])
        owner = native["evidence"]["entities"]["ref-entity"]["owners"][0]
        self.assertEqual((owner["subject_id"], owner["votes"], owner["beneficial_ownership"]),
                         ("ref-person", "100", "100"))
        self.assertFalse(any("specialist review" in item for item in native["limitations"]))
        for field in ("votes", "beneficial_ownership"):
            changed = self.request()
            changed["cases"][5]["supplement"]["entities"][0]["owners"][0][field] = 99
            changed["input_digest"] = wire.input_digest(changed)
            held = self.evaluate(changed)
            self.assertEqual(held["state"], "evaluated")
            self.assertTrue(any("specialist review" in item for item in held["limitations"]))

    def test_young_missing_from_wire_is_not_described_as_missing_in_native_record(self):
        request = self.request()
        request["cases"][5]["case"]["subjects"][1]["is_agricultural_producer"] = True
        example = next(e for e in request["evidence"] if e["domain"] == "ybs" and e["field"] == "/subjects/1/id")
        request["evidence"].append(dict(example, field="/subjects/1/is_agricultural_producer"))
        request["input_digest"] = wire.input_digest(request)
        result = self.evaluate(request)
        self.assertEqual(result["state"], "evaluated")
        person = next(s for s in result["decision"]["subject_results"] if s["subject_id"] == "ref-person")
        rule = next(r for r in person["rule_results"] if r["rule_id"] == "YBS-PERSON-YOUNG-DOB")
        self.assertEqual(rule["outcome"], "unable_to_determine")
        self.assertEqual(rule["message"], "Young evidence is not transferred in this review.")
        missing = next(f for f in result["decision"]["missing_facts"] if f["field"] == "date_of_birth")
        self.assertEqual(missing["reason"], "Young evidence is not transferred in this review.")

    def test_registry_bytes_are_rechecked_after_release_verification(self):
        original_read = Path.read_bytes
        registry = current.REPO_ROOT / "suite_data/config/lending.json"

        def changed(path):
            data = original_read(path)
            return data + b" " if path == registry else data

        with patch.object(current, "verify_release", return_value=self.lock), patch.object(Path, "read_bytes", changed):
            with self.assertRaisesRegex(ValueError, "release registry changed"):
                current._release(date(2027, 3, 3))


if __name__ == "__main__":
    unittest.main()
