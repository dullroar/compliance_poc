"""Each decision record carries the authorities of the rules that it holds (plan reg-driven-regimes, R3).

The test uses the ECOA evaluator and a temporary `authorities.yaml` in a copy of its pack folder.
No test calls a model or the network.
"""
from __future__ import annotations

import copy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import check_regime_spec as specs  # noqa: E402
from compliance_common import authority  # noqa: E402
from compliance_common.pack import EvaluatorValidationError, validate_instance  # noqa: E402
from compliance_common.schema import decision_record_schema  # noqa: E402
from compliance_mcp.ecoa.rules import evaluate_ecoa, validate_ecoa_decision_record  # noqa: E402

CASE = {"application_received_date": "2024-03-01", "application_complete_date": "2024-03-01", "decision_date": "2024-03-20",
        "decision_type": "approved_as_requested", "notice": {"sent": True, "date": "2024-03-31", "written": True},
        "age_public_assistance": {"age_use": "none", "public_assistance_use": "none"},
        "marital_status_inquiry": {"asked": False}, "spouse_signature": {"required": False}}


def entry(number: int, quote: str) -> dict[str, str]:
    return {"id": f"s:{number}", "source": "s", "cite": f"1 CFR 1.{number}", "source_sha256": "h", "quote": quote}


class EvaluatorRecordTests(unittest.TestCase):
    def evaluate(self, rules: dict | None = None) -> dict:
        """Run the evaluator. With `rules`, the pack has a temporary authority file."""
        if rules is None:
            return evaluate_ecoa(copy.deepcopy(CASE))
        with tempfile.TemporaryDirectory() as folder:
            pack = Path(folder) / "compliance_mcp" / "ecoa" / "pack"
            pack.mkdir(parents=True)
            body = {rid: {"basis": "regulatory", "mark": "V", "authority": items} for rid, items in rules.items()}
            (pack / "authorities.yaml").write_text(yaml.safe_dump({"rules": body}), encoding="utf-8")
            with mock.patch.object(authority, "REPO_ROOT", Path(folder)):
                return evaluate_ecoa(copy.deepcopy(CASE))

    def test_a_pack_without_an_authority_file_gives_empty_lists(self):
        # A later step exports the real file, so use an empty table here.
        with mock.patch.object(authority, "table", return_value={}):
            record = self.evaluate()
        self.assertEqual(record["authorities"], [])
        self.assertTrue(record["rule_results"])
        self.assertEqual([r["authority"] for r in record["rule_results"]], [[]] * len(record["rule_results"]))
        validate_ecoa_decision_record(record)

    def test_the_record_has_the_authorities_of_its_rules_and_no_other(self):
        first = self.evaluate({})["rule_results"][0]["rule_id"]
        record = self.evaluate({first: [entry(1, "quote one")], "ECOA-NOT-IN-THE-RECORD": [entry(2, "quote two")]})
        self.assertEqual(record["authorities"], [entry(1, "quote one")])
        self.assertEqual({r["rule_id"]: r["authority"] for r in record["rule_results"] if r["authority"]}, {first: ["s:1"]})
        validate_ecoa_decision_record(record)

    def test_the_decision_id_changes_when_a_quote_changes(self):
        one = self.evaluate({"ECOA-*": [entry(1, "quote one")]})
        again = self.evaluate({"ECOA-*": [entry(1, "quote one")]})
        changed = self.evaluate({"ECOA-*": [entry(1, "quote two")]})
        self.assertEqual(one["decision_id"], again["decision_id"])
        self.assertNotEqual(one["decision_id"], changed["decision_id"])


class ContractTests(unittest.TestCase):
    def test_the_requirement_choice_is_that_of_the_checker(self):
        ids = ["DEMO-ITEM-*", "DEMO-ITEM-INCOME", "DEMO-*-PRODUCER", "DEMO-*-*"]
        rules = {rid: {"authority": []} for rid in ids}
        for rule_id in ("DEMO-ITEM-INCOME", "DEMO-ITEM-AGE", "DEMO-YOUNG-PRODUCER", "DEMO-A-B", "DEMO-OTHER"):
            self.assertEqual(authority._requirement(rule_id, rules), specs.select(rule_id, ids), rule_id)

    def test_each_schema_allows_the_fields_and_refuses_a_bad_authority(self):
        schemas = {p.parts[-3]: yaml.safe_load(p.read_text(encoding="utf-8"))
                   for p in (ROOT / "compliance_mcp").glob("*/pack/decision-record.schema.json")}
        schemas["generated"] = decision_record_schema("Demo", ["Pass"])
        for name, schema in schemas.items():
            properties = schema["properties"]
            with self.subTest(name=name):
                validate_instance([entry(1, "q")], properties["authorities"], name)
                self.assertIn("authority", properties["rule_results"]["items"]["properties"])
                for bad in ({"id": "s:1"}, {**entry(1, "q"), "other": "x"}):
                    with self.assertRaises(EvaluatorValidationError):
                        validate_instance([bad], properties["authorities"], name)


if __name__ == "__main__":
    unittest.main()
