"""Protected tests of the regime specification method (plan reg-driven-regimes).

They test the two checkers (`scripts/check_regime_spec.py`, `scripts/trace_spec.py`), the rule trace of
`compliance_common.decision.rule` and the function that puts the authorities into a decision record.
No test calls a model or the network.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import check_regime_spec as specs  # noqa: E402
import trace_spec  # noqa: E402

SOURCE = b"<DIV8><HEAD>Sec. 1.1 Demo.</HEAD><P>(a) A lender must give the notice to the applicant before the loan closes.</P></DIV8>"
QUOTE = "A lender must give the notice to the applicant before the loan closes."
GOOD = """basis: regulatory
mark: V
authority:
  - source: demo-reg
    cite: "1 CFR 1.1(a)"
    quote: "{quote}"
outcomes: [satisfied, not_satisfied]
"""
POLICY = """basis: institution_policy
mark: P
authority:
  - source: demo-policy
    cite: "Demo policy v1"
outcomes: [review_required]
"""


def make_repo(folder: str, blocks: dict[str, str], source_name: str = "1-cfr-1-1.xml", sha: str | None = None) -> Path:
    root = Path(folder)
    pack = root / "compliance_mcp" / "demo" / "pack"
    (pack / "sources").mkdir(parents=True)
    (root / "specs" / "regimes").mkdir(parents=True)
    (pack / "sources" / source_name).write_bytes(SOURCE)
    (pack / "policy.yaml").write_text("limit: 1\n", encoding="utf-8")
    manifest = {"id": "demo", "sources": [
        {"id": "demo-reg", "type": "regulatory", "citation": "1 CFR 1.1", "issue_date": "2026-01-01",
         "local_path": f"compliance_mcp/demo/pack/sources/{source_name}", "sha256": sha or hashlib.sha256(SOURCE).hexdigest()},
        {"id": "demo-policy", "type": "institution_policy", "citation": "Demo policy v1",
         "local_path": "compliance_mcp/demo/pack/policy.yaml", "sha256": "0" * 64},
    ]}
    (pack / "manifest.yaml").write_text(json.dumps(manifest), encoding="utf-8")       # JSON is YAML
    lines = ["---", 'gist: "Read me when: you test."', "regime: demo", "prefix: DEMO", "title: Demo regime", "revision: 1", "---",
             "", "# Demo", "", "## Scope", "", "Text.", "", "## Out of scope", "", "Text.", "", "## Requirements", ""]
    for rid, block in blocks.items():
        lines += [f"### {rid}", "", "Text.", "", "```yaml", block.rstrip(), "```", ""]
    (root / "specs" / "regimes" / "demo.md").write_text("\n".join(lines), encoding="utf-8")
    return root


class SpecCheckTests(unittest.TestCase):
    def errors(self, blocks: dict[str, str], **kwargs) -> list[str]:
        with tempfile.TemporaryDirectory() as folder:
            return specs.check("demo", make_repo(folder, blocks, **kwargs))

    def test_a_good_specification_has_no_error(self):
        self.assertEqual(self.errors({"DEMO-NOTICE": GOOD.format(quote=QUOTE), "DEMO-REVIEW-*": POLICY}), [])

    def test_a_quote_that_is_not_in_the_pinned_source_fails(self):
        errors = self.errors({"DEMO-NOTICE": GOOD.format(quote="A lender must give the notice to the applicant after the loan closes.")})
        self.assertTrue(any("quote is not in the pinned text" in e for e in errors), errors)

    def test_a_regulatory_requirement_needs_a_quote(self):
        block = "basis: regulatory\nmark: V\nauthority:\n  - source: demo-reg\n    cite: \"1 CFR 1.1(a)\"\noutcomes: [satisfied]\n"
        self.assertTrue(any("must have a quote" in e for e in self.errors({"DEMO-NOTICE": block})))

    def test_a_changed_source_file_fails(self):
        errors = self.errors({"DEMO-NOTICE": GOOD.format(quote=QUOTE)}, sha="1" * 64)
        self.assertTrue(any("sha256 of the pack manifest" in e for e in errors), errors)

    def test_a_summary_file_is_not_a_regulatory_source(self):
        errors = self.errors({"DEMO-NOTICE": GOOD.format(quote=QUOTE)}, source_name="extract.md")
        self.assertTrue(any("Markdown file" in e for e in errors), errors)

    def test_the_basis_decides_the_mark_and_the_source_type(self):
        wrong_mark = GOOD.format(quote=QUOTE).replace("mark: V", "mark: P")
        wrong_source = POLICY.replace("demo-policy", "demo-reg")
        errors = self.errors({"DEMO-A": wrong_mark, "DEMO-B": wrong_source})
        self.assertTrue(any(e.startswith("DEMO-A: 'mark'") for e in errors), errors)
        self.assertTrue(any(e.startswith("DEMO-B: authority 1: source 'demo-reg' has type regulatory") for e in errors), errors)

    def test_the_citation_starts_with_the_citation_of_the_source(self):
        errors = self.errors({"DEMO-NOTICE": GOOD.format(quote=QUOTE).replace("1 CFR 1.1(a)", "1 CFR 9.9(a)")})
        self.assertTrue(any("must start with the citation of the source" in e for e in errors), errors)

    def test_unknown_fields_outcomes_and_ids_fail(self):
        errors = self.errors({"DEMO-A": POLICY + "kind: rule\n", "DEMO-B": POLICY.replace("review_required", "fine"),
                              "OTHER-C": POLICY, "DEMO-d": POLICY})
        for part in ("DEMO-A: unknown field 'kind'", "DEMO-B: 'outcomes'", "OTHER-C: the ID", "DEMO-d: the ID"):
            self.assertTrue(any(e.startswith(part) for e in errors), (part, errors))

    def test_the_export_holds_the_quote_and_the_source_hash(self):
        with tempfile.TemporaryDirectory() as folder:
            root = make_repo(folder, {"DEMO-NOTICE": GOOD.format(quote=QUOTE), "DEMO-REVIEW-*": POLICY})
            text = specs.export_text("demo", root)
        self.assertTrue(text.startswith("# Generated from specs/regimes/demo.md"))
        import yaml
        data = yaml.safe_load(text)
        entry = data["rules"]["DEMO-NOTICE"]["authority"][0]
        self.assertEqual((entry["cite"], entry["quote"], entry["source_sha256"]), ("1 CFR 1.1(a)", QUOTE, hashlib.sha256(SOURCE).hexdigest()))
        self.assertTrue(entry["id"].startswith("demo-reg:"))
        self.assertNotIn("quote", data["rules"]["DEMO-REVIEW-*"]["authority"][0])
        self.assertEqual(data["spec_revision"], 1)


class TraceLogicTests(unittest.TestCase):
    def test_a_rule_id_belongs_to_the_most_specific_requirement(self):
        ids = ["DEMO-ITEM-*", "DEMO-ITEM-INCOME", "DEMO-*-PRODUCER"]
        self.assertEqual(specs.select("DEMO-ITEM-INCOME", ids), "DEMO-ITEM-INCOME")
        self.assertEqual(specs.select("DEMO-ITEM-AGE", ids), "DEMO-ITEM-*")
        self.assertEqual(specs.select("DEMO-YOUNG-PRODUCER", ids), "DEMO-*-PRODUCER")
        self.assertIsNone(specs.select("DEMO-OTHER", ids))

    def test_patterns_cover_and_overlap(self):
        self.assertTrue(trace_spec.covers("DEMO-ITEM-*", "DEMO-ITEM-INCOME"))
        self.assertTrue(trace_spec.covers("DEMO-ITEM-*", "DEMO-ITEM-*"))
        self.assertFalse(trace_spec.covers("DEMO-ITEM-INCOME", "DEMO-ITEM-*"))
        self.assertTrue(trace_spec.overlap("DEMO-*-B", "DEMO-C-*"))
        self.assertTrue(trace_spec.overlap("DEMO-ENTITY-*-*", "DEMO-ENTITY-*-TRUST"))
        self.assertFalse(trace_spec.overlap("DEMO-A-*", "DEMO-B-*"))

    def test_rule_id_texts_are_found_in_the_code(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "compliance_mcp" / "demo").mkdir(parents=True)
            (root / "compliance_mcp" / "demo" / "rules.py").write_text(
                'A = "DEMO-FIXED"\n\ndef f(x):\n    return [f"DEMO-PART-{x}-END", "demo-lower", "DEMO not an id", "OTHER-ID"]\n', encoding="utf-8")
            self.assertEqual(sorted(trace_spec.code_ids("demo", "DEMO", root)), ["DEMO-FIXED", "DEMO-PART-*-END"])


class RuleTraceHookTests(unittest.TestCase):
    def test_each_rule_is_written_when_the_variable_is_set(self):
        from compliance_common.decision import rule
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "rules.jsonl"
            with mock.patch.dict(os.environ, {"COMPLIANCE_RULE_TRACE": str(path)}):
                result = rule("DEMO-A", "satisfied", "regulatory", "Text.", value=3)
                rule("DEMO-B", "review_required", "institution_policy", "Text.")
            rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(result, {"rule_id": "DEMO-A", "outcome": "satisfied", "basis": "regulatory", "message": "Text.", "value": 3})
        self.assertEqual(rows, [{"rule_id": "DEMO-A", "outcome": "satisfied", "basis": "regulatory"},
                                {"rule_id": "DEMO-B", "outcome": "review_required", "basis": "institution_policy"}])

    def test_nothing_is_written_when_the_variable_is_not_set(self):
        from compliance_common.decision import rule
        with tempfile.TemporaryDirectory() as folder, mock.patch.dict(os.environ):
            os.environ.pop("COMPLIANCE_RULE_TRACE", None)
            rule("DEMO-A", "satisfied", "regulatory", "Text.")
            self.assertEqual(list(Path(folder).iterdir()), [])


class AuthorityRecordTests(unittest.TestCase):
    """`compliance_common.authority.attach(record, table)` puts into a record the authorities of the rules that it holds, and no other."""
    ONE = {"id": "s:1", "source": "s", "cite": "1 CFR 1.1(a)", "source_sha256": "h", "quote": "q one"}
    TWO = {"id": "s:2", "source": "s", "cite": "1 CFR 1.1(b)", "source_sha256": "h", "quote": "q two"}
    THREE = {"id": "s:3", "source": "s", "cite": "1 CFR 1.1(c)", "source_sha256": "h", "quote": "q three"}

    def table(self):
        return {"DEMO-A-*": {"basis": "regulatory", "mark": "V", "authority": [self.ONE]},
                "DEMO-B": {"basis": "regulatory", "mark": "V", "authority": [self.TWO, self.ONE]},
                "DEMO-UNUSED": {"basis": "regulatory", "mark": "V", "authority": [self.THREE]}}

    def test_only_the_authorities_of_the_rules_in_the_record_are_added(self):
        from compliance_common import authority
        nested = {"rule_id": "DEMO-B", "outcome": "satisfied"}
        record = {"rule_results": [{"rule_id": "DEMO-A-X", "outcome": "not_satisfied"}, nested, {"rule_id": "DEMO-NONE", "outcome": "satisfied"}],
                  "subject_results": [{"rule_results": [nested]}]}
        result = authority.attach(record, self.table())
        self.assertIs(result, record)
        self.assertEqual([r["authority"] for r in record["rule_results"]], [["s:1"], ["s:2", "s:1"], []])
        self.assertEqual(record["authorities"], [self.ONE, self.TWO])
        self.assertEqual(record["subject_results"][0]["rule_results"][0]["authority"], ["s:2", "s:1"])

    def test_a_record_without_rules_gets_an_empty_list(self):
        from compliance_common import authority
        self.assertEqual(authority.attach({"rule_results": []}, self.table())["authorities"], [])

    def test_a_regime_without_an_authority_file_has_an_empty_table(self):
        from compliance_common import authority
        self.assertEqual(authority.table("no-such-regime"), {})


if __name__ == "__main__":
    unittest.main()
