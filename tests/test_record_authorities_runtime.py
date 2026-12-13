"""The narrators use the authorities of the record and no other regulation text (plan reg-driven-regimes, R4).

A fake backend stands in for the model. No provider call.
"""
from __future__ import annotations

import json
import unittest

from agent_prompts import AGENTS
from agents.runner import run_agent, run_narrative_agent
from compliance_common.narrative import citation_violations
from compliance_mcp.ecoa import evaluate_ecoa
from compliance_mcp.ecoa.server import server as ecoa_server

from test_ecoa_evaluator import case

# One finding (a marital status inquiry), so that the record has one finding to narrate.
PAYLOAD = {"case_information": {"case_id": "AUTH-TEST"},
           "ecoa_case": case(marital_status_inquiry={"asked": True, "credit_type": "individual_unsecured"})}
RECORD = evaluate_ecoa(PAYLOAD["ecoa_case"])
CITES = [a["cite"] for a in RECORD["authorities"]]
MARITAL = "12 CFR 1002.5(d)(1)"
OTHER = "12 CFR 1002.4(a)"          # a paragraph that no authority of the record names
TEXT = (f"The deterministic review classified this case as '{RECORD['final_classification']}' with the result "
        f"'{RECORD['compliance_result']}'. The record states each rule outcome.")


def reply(cite: str) -> dict:
    return {"narrative": {"examiner_narrative": f"{TEXT} See ({cite})."}}


class Backend:
    provider, model = "fake", "fake-1"

    def __init__(self, output: dict):
        self.output = output
        self.systems: list[str] = []
        self.shown: list[dict] = []
        self.retries: list[str] = []

    def complete_with_tool(self, system, messages, spec, execute, calls_made, force_first=True):
        self.systems.append(system)
        result = execute(spec["name"], {})
        self.shown.append(result)
        calls_made.append({"name": spec["name"], "arguments": {}, "result": result})
        return json.dumps(self.output)

    def complete(self, system, messages, json_mode=True, schema=None):
        self.retries.append(messages[-1]["content"])
        return json.dumps(self.output)


def run(cite: str):
    backend = Backend(reply(cite))
    return backend, run_agent("ecoa", PAYLOAD, backend, tool_target=ecoa_server)


class RunnerTests(unittest.TestCase):
    def test_no_pinned_text_is_in_the_system_prompt_by_default(self):
        backend, result = run(MARITAL)
        self.assertEqual(backend.systems[0], AGENTS["ecoa"]["system_prompt"])
        self.assertEqual(result["regulations_given"], [])

    def test_the_comparison_run_still_adds_the_pinned_text(self):
        backend = Backend(reply(MARITAL))
        result = run_agent("ecoa", PAYLOAD, backend, tool_target=ecoa_server, options={"include_regulations": True})
        self.assertIn("## Regulations As Given", backend.systems[0])
        self.assertTrue(result["regulations_given"])

    def test_the_record_that_the_model_sees_has_the_authorities_with_their_quotes(self):
        backend, _ = run(MARITAL)
        shown = backend.shown[0]["authorities"]
        self.assertEqual(shown, RECORD["authorities"])
        self.assertTrue(shown and all(a["quote"] for a in shown))

    def test_the_result_reports_which_authorities_were_given(self):
        _, result = run(MARITAL)
        self.assertEqual([a["id"] for a in result["authorities_given"]], [a["id"] for a in RECORD["authorities"]])
        self.assertEqual(result["parsed"]["authorities"], RECORD["authorities"])

    def test_a_citation_of_the_record_is_accepted(self):
        for cite in (MARITAL, "§ 1002.5(d)(1)", "1002.5(d)(1)"):
            with self.subTest(cite=cite):
                backend, result = run(cite)
                self.assertEqual(result["narrative_guard"]["violations"], [])
                self.assertEqual((result["parsed"]["narrative_source"], backend.retries), ("model", []))

    def test_a_citation_that_the_record_lacks_is_rejected_retried_once_then_written_by_code(self):
        self.assertNotIn(OTHER, CITES)
        backend, result = run(OTHER)
        self.assertEqual(len(backend.retries), 1)
        self.assertIn(OTHER, backend.retries[0])
        for cite in CITES:
            self.assertIn(cite, backend.retries[0])
        self.assertEqual(result["parsed"]["narrative_source"], "deterministic_fallback")
        self.assertNotIn(OTHER, result["parsed"]["compliance_determination_summary"]["reasoning"])

    def test_the_examiner_paragraphs_are_written_by_code_whatever_the_model_cites(self):
        _, result = run(OTHER)
        paragraphs = result["parsed"]["response_templates"]["examiner"]
        self.assertTrue(paragraphs)
        self.assertEqual({p["source"] for p in paragraphs}, {"code"})
        self.assertNotIn(OTHER, " ".join(p["text"] for p in paragraphs))


class CitationTests(unittest.TestCase):
    def test_a_parent_paragraph_a_section_and_another_title_are_other_citations(self):
        for text in ("12 CFR 1002.5(d)", "12 CFR 1002.5", "§ 1002.5", "15 CFR 1002.5(d)(1)", "12 U.S.C. 1002.5(d)(1)",
                     "15 U.S.C. 1691", "section 701(a) of the Act", "12 CFR part 1002", "12 CFR 1002.5(d)(1) and (2)"):
            with self.subTest(text=text):
                self.assertTrue(citation_violations(f"See {text}.", [MARITAL]))

    def test_each_form_of_a_pack_cite_names_itself(self):
        for cite in ("12 CFR 628.2, HVCRE exposure paragraph (2)(iv)(A)", "12 CFR part 1003 Appendix B, paragraph 9.ii",
                     "12 CFR 1003.4(a)(1), (4), (15)", "15 U.S.C. 1691(a)"):
            with self.subTest(cite=cite):
                self.assertEqual(citation_violations(f"See {cite}.", [cite]), [])
        self.assertTrue(citation_violations("See 12 CFR 628.2, paragraph (3).", ["12 CFR 628.2, HVCRE exposure paragraph (2)(v)"]))
        self.assertTrue(citation_violations("See 12 CFR part 1003 Appendix B, paragraph 5.", ["12 CFR part 1003 Appendix B, paragraph 6"]))

    def test_a_number_or_a_rule_id_is_not_a_citation(self):
        self.assertEqual(citation_violations("The amount is $1002.50 (HPML-SPREAD). There are 3 (three) items.", []), [])


class NarrativeRoleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = {"ecoa": run(MARITAL)[1]["parsed"]}

    def summarise(self, cite: str) -> dict:
        class Summary(Backend):
            def complete(self, system, messages, json_mode=True, schema=None):
                return self.output

        return run_narrative_agent("narrative", self.results, Summary(f"The ECOA role has a result to review under {cite}."))

    def test_a_citation_of_a_record_of_the_batch_is_accepted(self):
        out = self.summarise(MARITAL)
        self.assertEqual((out["summary_source"], out["summary_violations"]), ("model", []))

    def test_a_citation_that_no_record_of_the_batch_has_is_rejected(self):
        out = self.summarise(OTHER)
        self.assertEqual(out["summary_source"], "code")
        self.assertTrue(any(OTHER in v for v in out["summary_violations"]))
        self.assertNotIn(OTHER, out["raw_text"])


if __name__ == "__main__":
    unittest.main()
