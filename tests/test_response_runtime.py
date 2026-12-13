"""R3: a model writes one text for a regime, the examiner narrative. Code writes every other text.

Offline, with fake models, for every evaluator-backed role (the eight domains and the auditor): accepted, over-limit, ungrounded,
malformed and missing replies; one retry; the code fallback; and the retired option `templates: model`, which makes no other request
and no other text.
"""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import response_fixtures as rf  # noqa: E402
import test_agent_parity as parity  # noqa: E402
from agents.runner import DEFAULT_OPTIONS, run_agent  # noqa: E402
from compliance_common.narrative import deterministic_narrative  # noqa: E402
from compliance_common.narrative_schema import NARRATIVE_SCHEMA  # noqa: E402
from compliance_common.templates import examiner, loan_officer  # noqa: E402
from orchestrator.launcher import agent_options  # noqa: E402

ROLES = list(rf.DOMAINS)


def payload_for(key):
    """(payload, direct decision) with at least one finding for every role."""
    if key == "auditor":
        return parity.role_input("auditor")
    if key == "trid":                                    # a late Loan Estimate, so that the result is Non-Compliant
        case = rf.base_case(key, 1)                      # the sample case with its missing facts filled in
        case["loan_estimate"]["delivery_date"] = "2024-03-25"
    else:
        case = rf.failing_case(key)
    return {"case_information": {"case_id": "T-1"}, f"{key}_case": case}, rf.evaluate(key, case)


class Model:
    """A fake model. `script` is a list of functions (no argument -> reply dict or str), one per reply, in order: the tool turn, then each retry."""
    provider, model = "fake", "fake-1"

    def __init__(self, key, script):
        self.key, self.script = key, script
        self.decision, self.schemas, self.retry_prompts, self.requests, self.tool_results = None, [], [], 0, []

    def _reply(self):
        step = self.script[min(self.requests, len(self.script) - 1)]
        self.requests += 1
        reply = step()
        return reply if isinstance(reply, str) else json.dumps(reply)

    def narrative(self):
        return {"examiner_narrative": deterministic_narrative(self.decision, self.key)["examiner_narrative"]}

    def complete_with_tool(self, system, messages, spec, execute, calls_made, force_first=True, schema=None):
        result = execute(spec["name"], {})
        calls_made.append({"name": spec["name"], "arguments": {}, "result": result})
        self.decision = result
        self.tool_results.append(result)
        self.schemas.append(schema)
        return self._reply()

    def complete_seeded(self, system, messages, spec, execute, calls_made, arguments, result, schema=None):
        self.decision = result
        self.tool_results.append(result)
        self.schemas.append(schema)
        return self._reply()

    def complete(self, system, messages, json_mode=True, schema=None):
        self.retry_prompts.append(messages[-1]["content"])
        self.schemas.append(schema)
        return self._reply()


def faithful(model):
    """A reply with the examiner narrative that code would write."""
    return lambda: {"narrative": model.narrative()}


def run(key, script_factory, **options):
    payload, direct = payload_for(key)
    server, _, _ = parity.parts(key)
    model = Model(key, [])
    model.script = script_factory(model)
    result = run_agent(key, payload, model, tool_target=server, options=options or None)
    return result, model, direct


def examiner_of(result):
    return result["parsed"]["response_templates"]["examiner"]


def summary_of(result):
    return result["parsed"]["compliance_determination_summary"]


class AcceptedTests(unittest.TestCase):
    def test_every_role_returns_both_templates_and_an_unchanged_decision(self):
        for key in ROLES:
            with self.subTest(role=key):
                result, model, direct = run(key, lambda m: [faithful(m)])
                templates = result["parsed"]["response_templates"]
                self.assertEqual(set(templates), {"templates", "loan_officer", "examiner", "over_page"})
                self.assertIsInstance(templates["over_page"], bool)
                self.assertEqual(set(templates["loan_officer"]), {"needed_from_customer", "refer_to_compliance"})
                self.assertTrue(templates["examiner"])
                self.assertEqual({p["source"] for p in templates["examiner"]}, {"code"})
                self.assertEqual(result["decision"]["decision_id"], direct["decision_id"])
                self.assertEqual(result["parsed"]["domain_determination"]["classification"], direct["final_classification"])
                self.assertEqual(result["parsed"]["determination_status"]["result"], direct["compliance_result"])
                self.assertEqual((model.requests, result["parsed"]["narrative_source"]), (1, "model"))
                self.assertNotIn("narrative_warnings", result["parsed"])
                self.assertEqual(result["narrative_guard"]["paragraphs"], {"code": len(templates["examiner"])})

    def test_the_model_writes_the_examiner_narrative_and_code_writes_the_other_texts(self):
        for key in ROLES:
            with self.subTest(role=key):
                text = "The review is complete. Code wrote the findings."
                # The code text can already have the most sentences that the check allows, so the model adds words to its last sentence.
                longer = lambda text: text[:-1] + ", and more text follows here."
                result, model, direct = run(key, lambda m: [lambda: {"narrative": {"examiner_narrative": longer(m.narrative()["examiner_narrative"])}}])
                written = deterministic_narrative(direct, key)
                summary = summary_of(result)
                self.assertEqual(summary["examiner_narrative"], longer(written["examiner_narrative"]))
                self.assertEqual((summary["reasoning"], summary["data_gaps_followups"]), (written["reasoning"], written["data_gaps_followups"]))
                self.assertLessEqual(len(written["examiner_narrative"].split()), 80, text)

    def test_no_request_asks_for_a_paragraph_or_a_finding_line(self):
        for key in ROLES:
            with self.subTest(role=key):
                result, model, _ = run(key, lambda m: [lambda: {"narrative": {"examiner_narrative": "x"}}, faithful(m)])
                for sent in [*model.tool_results, *model.retry_prompts]:
                    text = sent if isinstance(sent, str) else json.dumps(sent)
                    self.assertNotIn("examiner_paragraph", text)
                    self.assertNotIn("word_limit", text)
                for schema in model.schemas:
                    self.assertIn(schema, (None, NARRATIVE_SCHEMA), "the reply schema has the narrative only")

    def test_the_loan_officer_sheet_is_always_written_by_code(self):
        for key in ROLES:
            with self.subTest(role=key):
                result, _, direct = run(key, lambda m: [faithful(m)])
                self.assertEqual(result["parsed"]["response_templates"]["loan_officer"], loan_officer.render(direct))

    def test_the_examiner_paragraphs_are_the_code_paragraphs(self):
        for key in ROLES:
            with self.subTest(role=key):
                result, _, direct = run(key, lambda m: [faithful(m)])
                self.assertEqual([p["text"] for p in examiner_of(result)], [p["text"] for p in examiner.render(direct, key, strict=False)])


class RejectedTests(unittest.TestCase):
    LONG = " ".join(["The record lists the open rules in order."] * 12)

    def test_an_over_limit_narrative_is_retried_once_and_then_accepted(self):
        for key in ROLES:
            with self.subTest(role=key):
                result, model, _ = run(key, lambda m: [lambda: {"narrative": {"examiner_narrative": self.LONG}}, faithful(m)])
                self.assertEqual((model.requests, len(model.retry_prompts)), (2, 1))
                self.assertIn("limit is 80", model.retry_prompts[0])
                self.assertEqual(result["parsed"]["narrative_source"], "model_retry")
                self.assertEqual({p["source"] for p in examiner_of(result)}, {"code"})

    def test_an_over_limit_narrative_twice_is_written_by_code(self):
        for key in ROLES:
            with self.subTest(role=key):
                result, model, direct = run(key, lambda m: [lambda: {"narrative": {"examiner_narrative": self.LONG}}])
                self.assertEqual(model.requests, 2, "one retry, no more")
                self.assertEqual(result["parsed"]["narrative_source"], "deterministic_fallback")
                self.assertEqual(summary_of(result), {k: v for k, v in deterministic_narrative(direct, key).items() if k in summary_of(result)})
                self.assertLessEqual(len(summary_of(result)["examiner_narrative"].split()), 80)
                self.assertTrue(any("rejected twice" in w for w in result["parsed"]["narrative_warnings"]))

    def test_the_guard_records_the_violations_of_each_attempt(self):
        result, _, _ = run("hmda", lambda m: [lambda: {"narrative": {"examiner_narrative": self.LONG}}, faithful(m)])
        self.assertTrue(any("limit is 80" in v for v in result["narrative_guard"]["violations"]))
        self.assertEqual(result["narrative_guard"]["retry_violations"], [])
        self.assertNotIn("paragraph_violations", result["narrative_guard"])

    def test_an_ungrounded_narrative_is_rejected_and_replaced_by_code(self):
        invented = lambda: {"narrative": {"examiner_narrative": "The customer owes 987654321 dollars. File ZZ-987654321 is open."}}        # noqa: E731
        for key in ROLES:
            with self.subTest(role=key):
                result, model, _ = run(key, lambda m: [invented])
                self.assertEqual(result["parsed"]["narrative_source"], "deterministic_fallback")
                self.assertIn("987654321", model.retry_prompts[0])
                self.assertNotIn("987654321", json.dumps(result["parsed"]["compliance_determination_summary"]))

    def test_a_narrative_that_contradicts_the_result_is_rejected(self):
        wrong = lambda: {"narrative": {"examiner_narrative": "The loan is fully compliant and meets all criteria. The file has no open item."}}        # noqa: E731
        for key in ("vmi", "trid"):
            with self.subTest(role=key):
                result, model, direct = run(key, lambda m: [wrong])
                self.assertEqual(direct["compliance_result"], "Non-Compliant")
                self.assertEqual(result["parsed"]["narrative_source"], "deterministic_fallback")
                self.assertIn("claims compliance", model.retry_prompts[0])

    def test_malformed_replies_are_retried_then_written_by_code(self):
        for label, bad in (("not json", lambda: "this is not json"),
                           ("no narrative key", lambda: {"examiner_paragraphs": []}),
                           ("an empty text", lambda: {"narrative": {"examiner_narrative": ""}}),
                           ("old keys only", lambda: {"narrative": {"reasoning": "x" * 200, "data_gaps_followups": []}})):
            with self.subTest(reply=label):
                result, model, _ = run("hmda", lambda m: [bad])
                self.assertEqual(model.requests, 2)
                self.assertEqual(result["parsed"]["narrative_source"], "deterministic_fallback")
                self.assertEqual({p["source"] for p in examiner_of(result)}, {"code"})

    def test_a_malformed_first_reply_that_the_retry_repairs_is_marked_model_retry(self):
        result, model, _ = run("hmda", lambda m: [lambda: "not json", faithful(m)])
        self.assertEqual(result["parsed"]["narrative_source"], "model_retry")
        self.assertEqual(model.requests, 2)

    def test_a_paragraph_that_a_model_volunteers_is_ignored(self):
        result, model, direct = run("hmda", lambda m: [lambda: {**faithful(m)(), "examiner_paragraphs": [{"rule_id": "HMDA-COVERAGE", "text": "x"}]}])
        self.assertEqual(model.requests, 1)
        self.assertEqual({p["source"] for p in examiner_of(result)}, {"code"})
        self.assertEqual([p["text"] for p in examiner_of(result)], [p["text"] for p in examiner.render(direct, "hmda", strict=False)])


class RetiredOptionTests(unittest.TestCase):
    def test_templates_model_makes_no_other_request_and_no_other_text(self):
        for key in ROLES:
            for mode in ("model", "seeded"):
                with self.subTest(role=key, tool_mode=mode):
                    with self.assertLogs(f"compliance.agent.{key}", level="WARNING") as logs:
                        a, model_a, direct = run(key, lambda m: [faithful(m)], templates="model", tool_mode=mode)
                    self.assertEqual(sum("retired" in line for line in logs.output), 1, "one warning")
                    b, model_b, _ = run(key, lambda m: [faithful(m)], templates="code", tool_mode=mode)
                    self.assertEqual((model_a.requests, model_b.requests), (1, 1))
                    self.assertEqual(model_a.retry_prompts, [])
                    self.assertEqual(model_a.schemas, model_b.schemas)
                    self.assertEqual(a["parsed"]["response_templates"], b["parsed"]["response_templates"])
                    self.assertEqual(a["parsed"]["response_templates"]["templates"], "code")
                    self.assertEqual({p["source"] for p in examiner_of(a)}, {"code"})
                    self.assertEqual(summary_of(a), summary_of(b))
                    self.assertEqual(a["decision"]["decision_id"], direct["decision_id"])

    def test_the_option_is_validated_defaults_to_code_and_reaches_the_server_options(self):
        with self.assertRaisesRegex(ValueError, "templates"):
            run("ybs", lambda m: [faithful(m)], templates="psychic")
        self.assertEqual(agent_options({"url": "http://127.0.0.1:1/", "templates": "code"}), {"templates": "code"})
        self.assertEqual(agent_options({"url": "http://127.0.0.1:1/"}), {})
        self.assertEqual(DEFAULT_OPTIONS["templates"], "code")


class BackendWithNoTextTests(unittest.TestCase):
    def test_a_backend_that_answers_with_no_text_gives_a_result_in_which_code_wrote_each_text(self):
        for key in ROLES:
            with self.subTest(role=key):
                result, model, direct = run(key, lambda m: [lambda: ""])
                written = deterministic_narrative(direct, key)
                summary = summary_of(result)
                self.assertEqual(result["parsed"]["narrative_source"], "deterministic_fallback")
                self.assertEqual((summary["reasoning"], summary["examiner_narrative"], summary["data_gaps_followups"]),
                                 (written["reasoning"], written["examiner_narrative"], written["data_gaps_followups"]))
                self.assertEqual({p["source"] for p in examiner_of(result)}, {"code"})
                self.assertLessEqual(len(summary["examiner_narrative"].split()), 80)


class NoInputTests(unittest.TestCase):
    def test_an_unavailable_input_still_gets_both_templates_and_makes_no_model_call(self):
        server, _, _ = parity.parts("trid")
        model = Model("trid", [lambda: self.fail("the model was called")])
        result = run_agent("trid", {"case_information": {"case_id": "T-9"}}, model, tool_target=server)
        templates = result["parsed"]["response_templates"]
        self.assertEqual(model.requests, 0)
        self.assertEqual(templates["loan_officer"]["needed_from_customer"], [])
        self.assertTrue(templates["loan_officer"]["refer_to_compliance"])
        self.assertEqual(templates["examiner"], [])


class RegistryTests(unittest.TestCase):
    def test_the_roles_covered_are_exactly_the_registry_roles_with_an_evaluator(self):
        self.assertEqual(set(ROLES), set(parity.DOMAINS) | {"auditor"})

    def test_the_schema_and_the_contract_name_the_one_text_and_no_paragraph(self):
        contract = (Path(__file__).resolve().parents[1] / "builders/narrative_contract.md").read_text(encoding="utf-8")
        self.assertEqual(NARRATIVE_SCHEMA["properties"]["narrative"]["required"], ["examiner_narrative"])
        self.assertNotIn("examiner_paragraphs", NARRATIVE_SCHEMA["properties"])
        self.assertIn('"examiner_narrative"', contract)
        self.assertNotIn('"reasoning"', contract)
        self.assertNotIn('"examiner_paragraphs"', contract)
        self.assertIn("at most 80 words", contract)


if __name__ == "__main__":
    unittest.main()
