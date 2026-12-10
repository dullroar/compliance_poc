"""Each citation in wording that code wrote is a citation of an authority of the same decision record.

The narrative check lets a model copy rule messages, missing-fact and validation reasons and scope notes, and a model rephrases the
examiner drafts. So each paragraph that this wording names must have its text in the record. The records are those of the two
synthetic loans and of the evaluator tests of each regime. `compliance_common.decision.seal` sees each record, so the test reads the records there.
"""
from __future__ import annotations

import json
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

from compliance_common import decision as decisions
from compliance_common import narrative, regimes
from compliance_common.templates import examiner
from live_parity_common import parts
from test_auditor_evaluator import assembled

ROOT = Path(__file__).resolve().parents[1]
LOANS = ("sample_loan.json", "tests/fixtures/loan_every_regime_fails.json")


def records_of(key: str) -> list[dict[str, Any]]:
    """Each record that the evaluator of `key` seals for the two loans and in its evaluator tests."""
    found: list[dict[str, Any]] = []
    seal = decisions.seal

    def keep(record: dict[str, Any], **options: Any) -> dict[str, Any]:
        sealed = seal(record, **options)
        if sealed.get("evaluator", {}).get("name") == key:
            found.append(json.loads(json.dumps(sealed, default=str)))    # a test can change its record later
        return sealed

    _, evaluate, adapter = parts(key)
    with mock.patch.object(decisions, "seal", keep):
        for name in LOANS:
            loan = json.loads((ROOT / name).read_text(encoding="utf-8"))
            if key == "auditor":
                loan = {"loan_data": loan, "agent_results": assembled(loan)}
            canonical, _ = adapter.tool_arguments(loan)
            evaluate(canonical["case"])
        suite = unittest.defaultTestLoader.loadTestsFromName(f"test_{key}_evaluator")
        result = unittest.TestResult()
        suite.run(result)
    if result.errors or result.failures:
        raise AssertionError(f"the evaluator tests of {key} fail: {(result.errors + result.failures)[0][1]}")
    return found


def wording_of(record: dict[str, Any]) -> list[tuple[str, str]]:
    """[(where, text)] for each text of the record that code wrote, and the scope note of its regime."""
    results = list(record.get("rule_results", []))
    for subject in record.get("subject_results", []):
        results += subject.get("rule_results", [])
    texts = [(r["rule_id"], r.get("message", "")) for r in results]
    texts += [(f"{group} {f.get('field')}", f.get("reason", "")) for group in ("missing_facts", "validation_errors")
              for f in record.get(group, [])]
    key = record["evaluator"]["name"]
    texts.append(("scope note", narrative.SCOPE_NOTES[key]))
    # The examiner draft that a model rephrases. It is code-written wording too.
    texts += [(f"examiner draft {p['rule_id']}", p["text"]) for p in examiner.render(record, key, strict=False)]
    return [(where, str(text)) for where, text in texts]


class CodeWordingCitationTests(unittest.TestCase):
    def test_each_citation_in_code_wording_is_a_citation_of_an_authority_of_the_record(self):
        for key in regimes.keys():
            with self.subTest(regime=key):
                records = records_of(key)
                self.assertTrue(records, "the evaluator sealed no record")
                found: dict[str, None] = {}
                for record in records:
                    cites = narrative.record_citations(record.get("authorities") or [])
                    for where, text in wording_of(record):
                        for violation in narrative.citation_violations(text, cites):
                            found[f"{where}: {violation.split(chr(39))[1]} | {text}"] = None
                self.assertEqual(list(found), [], "\n" + "\n".join(found))


if __name__ == "__main__":
    unittest.main()
