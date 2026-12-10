"""R8: code answers for a regime that does not apply, with no model call, in each tool mode."""
import json
import unittest
from unittest import mock

from agents.runner import run_agent
from compliance_mcp.auditor import adapter as auditor_adapter
from compliance_mcp.auditor.rules import evaluate_auditor
from compliance_mcp.trid import evaluate_trid
from compliance_mcp.trid.server import server as trid_server

from test_trid_evaluator import case


def loan(**changes):
    return {"case_information": {"case_id": "SKIP-TEST"}, "trid_case": case(**changes)}


TEXT = ("The deterministic review classified this case as Not Covered with the result Not Applicable. "
        "The loan is outside the scope of the rule, and the record lists no missing facts.")
REPLY = json.dumps({"narrative": {"reasoning": TEXT, "examiner_narrative": TEXT, "data_gaps_followups": []}, "examiner_paragraphs": []})


class CountingBackend:
    """Counts each way the runner can reach a model."""
    provider, model = "fake", "fake-1"

    def __init__(self):
        self.calls = 0

    def complete(self, system, messages, json_mode=True, schema=None):
        self.calls += 1
        return REPLY

    def complete_seeded(self, system, messages, spec, execute, calls_made, arguments, result, schema=None):
        self.calls += 1
        return REPLY

    def complete_with_tool(self, system, messages, spec, execute, calls_made, schema=None):
        self.calls += 1
        calls_made.append({"name": spec["name"], "arguments": {}, "result": execute(spec["name"], {})})
        return REPLY


def run(payload, **options):
    backend = CountingBackend()
    result = run_agent("trid", payload, backend, tool_target=trid_server, options={"tool_mode": "seeded", **options})
    return result, backend


def with_record(**changes):
    """Run a not-applicable case, but the evaluator returns the record with these changes."""
    record = evaluate_trid(case(consumer_purpose=False))
    record.update(changes)

    async def tool(target, name, arguments):
        return dict(record)

    with mock.patch("agents.runner.call_tool", tool):
        return run(loan(consumer_purpose=False))


class NotApplicableSkipTests(unittest.TestCase):
    def test_a_not_applicable_record_gives_a_complete_result_with_no_model_call(self):
        result, backend = run(loan(consumer_purpose=False))
        modelled, _ = run(loan(consumer_purpose=False), skip_model_when_not_applicable=False)
        self.assertEqual(backend.calls, 0)
        self.assertEqual(result["decision"]["compliance_result"], "Not Applicable")
        self.assertEqual(result["decision"]["decision_id"], evaluate_trid(case(consumer_purpose=False))["decision_id"])
        self.assertEqual(set(result), set(modelled))
        self.assertEqual(set(result["parsed"]), set(modelled["parsed"]))
        self.assertEqual(set(result["narrative_guard"]), set(modelled["narrative_guard"]))
        parsed = result["parsed"]
        self.assertEqual((parsed["narrative_source"], result["narrative_guard"]["source"]), ("deterministic_not_applicable",) * 2)
        self.assertEqual(result["narrative_guard"]["attempts"], 0)
        self.assertEqual({p["source"] for p in parsed["response_templates"]["examiner"]} - {"code"}, set())
        self.assertTrue(parsed["compliance_determination_summary"]["reasoning"])
        self.assertNotIn("narrative_warnings", parsed)
        self.assertEqual((result["parse_error"], result["raw_text"], result["authorities_given"], result["regulations_given"]), (None, "", [], []))
        self.assertEqual(result["tool_calls"], [{"name": "trid_evaluate", "by": "seeded"}])

    def test_the_option_false_calls_the_model(self):
        result, backend = run(loan(consumer_purpose=False), skip_model_when_not_applicable=False)
        self.assertEqual(backend.calls, 1)
        self.assertEqual(result["parsed"]["narrative_source"], "model")

    def test_in_the_tool_mode_model_a_record_that_applies_calls_the_model(self):
        result, backend = run(loan(), tool_mode="model")
        self.assertGreater(backend.calls, 0)
        self.assertEqual(result["tool_calls"], [{"name": "trid_evaluate", "by": "model"}])

    def test_a_record_that_applies_calls_the_model(self):
        self.assertEqual(run(loan())[1].calls, 1)

    def test_a_missing_scope_fact_calls_the_model(self):
        value = loan()
        del value["trid_case"]["consumer_purpose"]
        self.assertGreater(run(value)[1].calls, 0)

    def test_a_not_applicable_record_that_is_not_closed_calls_the_model(self):
        open_records = {
            "missing fact": {"missing_facts": [{"field": "consumer_purpose", "reason": "required fact is absent"}]},
            "validation error": {"validation_errors": [{"field": "trid_case", "reason": "invalid"}]},
            "unable to determine": {"determination_status": "Unable To Determine"},
            "review required": {"determination_status": "Review Required"},
            "open rule outcome": {"rule_results": [{"rule_id": "TRID-SCOPE", "outcome": "review_required", "basis": "regulatory", "message": "m"}]},
        }
        for name, changes in open_records.items():
            with self.subTest(name=name):
                result, backend = with_record(**changes)
                self.assertGreater(backend.calls, 0)
                self.assertNotEqual(result["parsed"]["narrative_source"], "deterministic_not_applicable")

    def test_in_the_tool_mode_model_code_answers_with_no_backend_request(self):
        for templates in ("model", "code"):
            with self.subTest(templates=templates):
                result, backend = run(loan(consumer_purpose=False), tool_mode="model", templates=templates)
                self.assertEqual(backend.calls, 0)
                self.assertEqual(result["parsed"]["narrative_source"], "deterministic_not_applicable")
                self.assertEqual(result["tool_calls"], [{"name": "trid_evaluate", "by": "code"}])
                self.assertEqual((result["tool_mode"], result["raw_text"], result["authorities_given"], result["regulations_given"]),
                                 ("model", "", [], []))

    def test_in_the_tool_mode_model_a_missing_fact_calls_the_model(self):
        value = loan()
        del value["trid_case"]["consumer_purpose"]
        result, backend = run(value, tool_mode="model")
        self.assertGreater(backend.calls, 0)
        self.assertEqual(result["tool_calls"], [{"name": "trid_evaluate", "by": "model"}])

    def test_in_the_tool_mode_model_an_open_judgment_calls_the_model(self):
        record = evaluate_trid(case(consumer_purpose=False))
        record["rule_results"] = [{"rule_id": "TRID-SCOPE", "outcome": "review_required", "basis": "regulatory", "message": "m"}]

        async def tool(target, name, arguments):
            return dict(record)

        with mock.patch("agents.runner.call_tool", tool):
            result, backend = run(loan(consumer_purpose=False), tool_mode="model")
        self.assertGreater(backend.calls, 0)
        self.assertEqual(result["tool_calls"], [{"name": "trid_evaluate", "by": "model"}])

    def test_the_result_of_a_skipped_agent_passes_the_checks_of_the_auditor_input(self):
        result, _ = run(loan(consumer_purpose=False))
        arguments, reason = auditor_adapter.tool_arguments({"loan_data": loan(consumer_purpose=False),
                                                            "agent_results": {"trid": result["parsed"]}})
        self.assertEqual(reason, "")
        self.assertEqual(arguments["case"]["failed_agents"], [])
        self.assertEqual(arguments["case"]["results"]["trid"]["compliance_result"], "Not Applicable")
        audit = evaluate_auditor(arguments["case"])
        outcomes = {r["rule_id"]: r["outcome"] for r in audit["rule_results"]}
        self.assertEqual(outcomes["AUD-AUTHORITY"], "satisfied")


if __name__ == "__main__":
    unittest.main()
