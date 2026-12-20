"""The sample loan: the case file gives offline the report that the sample narrative shows.

`sample_loan.json` is the example loan of the documents (see `SAMPLE_LOAN.md`). `sample_loan_narrative.md` is its review report.
These tests run the real evaluators on the case file through the agent runner with a fake model, as `test_report_assembly.py`
does, and the auditor on those results and the loan, as a batch does. Code writes the report. The tests make no network call and
no model call. The Docker gate runs them, so the test image holds the sample loan.

When the case file, an evaluator, a template or the report builder changes, make the narrative again and read the difference:

    PYTHONPATH=tests python3 -c "import test_sample_loan_case as t; t.write_narrative()"
"""
import importlib
import json
import logging
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_response_runtime as runtime  # noqa: E402
from agents.runner import run  # noqa: E402
from compliance_common import regimes  # noqa: E402
from compliance_common.narrative import deterministic_narrative  # noqa: E402
from compliance_common.templates.report import build_report  # noqa: E402
from orchestrator.batch import auditor_input  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CASE = ROOT / "sample_loan.json"
NARRATIVE = ROOT / "sample_loan_narrative.md"
AUDITOR = "auditor"
DOMAINS = tuple(key for key in runtime.ROLES if key != AUDITOR)                # the order of the rows of the narrative
BODY = "## Summary"                                                           # code writes the report from this heading on


def table(text):
    """{role name: (classification, result, findings)} from the table "Results" of a report."""
    lines = text.split("## Results", 1)[1].split("\n## ", 1)[0].splitlines()
    rows = [[cell.strip() for cell in line.strip("|").split("|")] for line in lines if line.startswith("| ")]
    return {row[0]: tuple(row[1:]) for row in rows[1:] if set(row[0]) != {"-"}}


def one(key, payload):
    """The parsed result of one role: the real evaluator and the code templates, with a fake model for the wording."""
    server, _, _ = runtime.parity.parts(key)
    model = runtime.Model(key, [])
    model.script = [lambda model=model: {"narrative": model.narrative()}]
    return run(key, payload, model, tool_target=server, options={"templates": "code"})["parsed"]


def evaluated_report(loan):
    """The report that code writes for the loan: each domain role, then the auditor on the loan and on those results."""
    results = {key: one(key, loan) for key in DOMAINS}
    for key in DOMAINS:                     # the wording that code writes, not the wording of the fake model
        decision = getattr(importlib.import_module(f"compliance_mcp.{key}"), f"evaluate_{key}")(loan[f"{key}_case"])
        results[key]["compliance_determination_summary"] = deterministic_narrative(decision, key)
    # The auditor reads the loan too. With no loan, its checks of the rate spread and of the demographic data cannot run.
    results[AUDITOR] = one(AUDITOR, auditor_input(loan, {key: {"parsed": value} for key, value in results.items()}))
    return build_report(results)


def write_narrative():
    """Write the narrative again. The lines above the summary (the title and the note on the source) stay as they are."""
    logging.disable(logging.CRITICAL)
    head = NARRATIVE.read_text(encoding="utf-8").split(BODY, 1)[0]
    body = evaluated_report(json.loads(CASE.read_text(encoding="utf-8"))).split(BODY, 1)[1]
    with NARRATIVE.open("w", encoding="utf-8", newline="\n") as stream:
        stream.write(head + BODY + body)


class SampleLoanCaseTests(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        logging.disable(logging.CRITICAL)
        cls.addClassCleanup(logging.disable, logging.NOTSET)
        cls.loan = json.loads(CASE.read_text(encoding="utf-8"))
        cls.narrative = NARRATIVE.read_text(encoding="utf-8")
        cls.report = evaluated_report(cls.loan)

    def test_the_case_file_is_the_sample_loan(self):
        loan = self.loan
        self.assertEqual(loan["case_information"]["case_id"], "TEST-2024-001")
        self.assertEqual(loan["loan_information"]["loan_number"], "LN-2024-001")
        self.assertEqual(loan["borrower_information"]["borrower_name"], "John and Mary Smith")
        self.assertEqual(loan["loan_information"]["loan_amount"], 425000)
        self.assertEqual(loan["loan_information"]["interest_rate"], 7.85)
        for key in DOMAINS:
            self.assertIn(f"{key}_case", loan)

    def test_the_narrative_names_the_case_and_has_one_row_for_each_role(self):
        self.assertIn("case `TEST-2024-001` / loan `LN-2024-001`", self.narrative.split(BODY, 1)[0])
        self.assertEqual(set(regimes.keys()), {*DOMAINS, AUDITOR})
        self.assertEqual(len(table(self.narrative)), len(DOMAINS) + 1)

    def test_each_row_of_the_narrative_is_the_evaluator_result(self):
        narrative, evaluated = table(self.narrative), table(self.report)
        self.assertEqual(list(narrative), list(evaluated))
        for name in narrative:
            with self.subTest(role=name):
                self.assertEqual(narrative[name], evaluated[name])

    def test_the_auditor_read_the_loan(self):
        # The loan gives two rate spreads that differ, and demographic data that the HMDA register lacks.
        self.assertEqual(table(self.narrative)["Compliance Auditor"], ("Multiple Cross-Regime Deficiencies", "Non-Compliant", "2"))
        findings = self.narrative.split("## Cross-regime findings", 1)[1]
        for rule in ("AUD-RATE-SPREAD", "AUD-DEMOGRAPHICS"):
            self.assertIn(rule, findings)

    def test_the_narrative_is_the_report_that_code_writes(self):
        self.assertEqual(self.narrative.split(BODY, 1)[1], self.report.split(BODY, 1)[1])


if __name__ == "__main__":
    unittest.main()
