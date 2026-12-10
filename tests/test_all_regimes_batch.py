"""R8: both batch engines run all registered regimes, and a code-written result is a good result.

The asyncio engine and the LangGraph engine run against the fake A2A transport of `test_batch_concurrency` (no network, no model).
The results of the roles that code answers come from the real agent runner, with a backend that fails if a role calls a model.
The LangGraph tests are skipped when the optional packages are absent, unless COMPLIANCE_REQUIRE_LANGGRAPH=1.
"""
import asyncio
import contextlib
import copy
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))      # sibling test modules are imported by bare name

from agents.runner import run_agent
from compliance_common import regimes
from compliance_mcp.auditor.adapter import tool_arguments
from live_parity_common import parts
from orchestrator import batch, cli
from test_batch_concurrency import CONFIG_ALL, DOMAINS, Transport

try:
    from orchestrator import graph_engine
except ImportError:
    if os.getenv("COMPLIANCE_REQUIRE_LANGGRAPH") == "1":
        raise
    graph_engine = None

ROOT = Path(__file__).resolve().parent.parent
TRACING_VARIABLES = ("LANGSMITH_TRACING", "LANGSMITH_TRACING_V2", "LANGCHAIN_TRACING_V2", "LANGCHAIN_TRACING")
# An agricultural operating loan is not consumer credit, so these regimes do not apply to it.
NOT_APPLICABLE = ("atr", "respa", "mla")
CODE_LINE = "answered by code, the regime does not apply"


def agricultural_loan():
    loan = json.loads((ROOT / "sample_loan.json").read_text(encoding="utf-8"))
    for key in NOT_APPLICABLE:
        loan[f"{key}_case"]["primary_purpose"] = "agricultural"
    return loan


class NoModel:
    """A backend that fails the test when the runner calls a model."""
    provider, model = "fake", "fake-1"

    def __getattr__(self, name):
        raise AssertionError(f"the runner called a model: {name}")


class RegimeTransport(Transport):
    """The fake transport, which gives the real code-written result for the roles in `answers`."""

    def __init__(self, answers, fail=()):
        super().__init__(fail)
        self.answers = answers

    async def __call__(self, url, payload, httpx_client=None):
        result = await super().__call__(url, payload, httpx_client)      # records the call and raises for a failed role
        key = url.rstrip("/").rsplit("/", 1)[1]
        return copy.deepcopy(self.answers[key]) if key in self.answers else result


def strip(results):
    return {key: {field: value for field, value in result.items() if field != "elapsed_seconds"} for key, result in results.items()}


def exact(value):
    return json.dumps(value)


class AllRegimesCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.loan = agricultural_loan()
        cls.answers = {}
        for key in NOT_APPLICABLE:
            result = run_agent(key, cls.loan, NoModel(), tool_target=parts(key)[0], options={"tool_mode": "seeded"})
            cls.answers[key] = json.loads(json.dumps(result, default=str))      # as it arrives over A2A

    def setUp(self):
        env = mock.patch.dict(os.environ)
        env.start()
        self.addCleanup(env.stop)
        for name in TRACING_VARIABLES:
            os.environ.pop(name, None)

    def need_graph(self):
        if graph_engine is None:
            self.skipTest("the optional LangGraph packages are not installed (requirements-langgraph.txt)")

    def transport(self, fail=()):
        return RegimeTransport(self.answers, fail)

    def run_engine(self, engine, transport, narrative=True, **kw):
        """Run one batch. Returns (results, narrative result or None, the lines of standard error)."""
        async def asyncio_engine():
            results = await batch.run_batch(self.loan, CONFIG_ALL, **kw)
            return results, (await batch.run_narrative(results, CONFIG_ALL, verbose=kw["verbose"]) if narrative else None)

        kw.setdefault("verbose", False)
        captured = io.StringIO()
        with mock.patch.object(batch, "send", transport), contextlib.redirect_stderr(captured):
            if engine == "asyncio":
                results, report = asyncio.run(asyncio_engine())
            else:
                results, report = asyncio.run(graph_engine.run_graph(self.loan, CONFIG_ALL, narrative=narrative, **kw))
        return results, report, captured.getvalue().splitlines()


class SetupTests(AllRegimesCase):
    def test_the_roles_are_all_the_registered_domain_regimes(self):
        self.assertEqual(sorted(DOMAINS), sorted(key for key in regimes.keys() if key != "auditor"))
        self.assertEqual(batch.domain_keys(CONFIG_ALL), DOMAINS)

    def test_code_answers_the_regimes_that_do_not_apply(self):
        for key, result in self.answers.items():
            with self.subTest(role=key):
                self.assertEqual(result["parsed"]["narrative_source"], "deterministic_not_applicable")
                self.assertEqual(result["decision"]["compliance_result"], "Not Applicable")
        self.assertEqual(sorted(batch.code_answered_roles(self.answers)), sorted(NOT_APPLICABLE))


class DefaultToolModeTests(AllRegimesCase):
    def test_both_engines_give_code_written_results_with_the_default_tool_mode(self):
        answers = {key: json.loads(json.dumps(run_agent(key, self.loan, NoModel(), tool_target=parts(key)[0]), default=str))
                   for key in NOT_APPLICABLE}
        for engine in ("asyncio", "langgraph"):
            with self.subTest(engine=engine):
                if engine == "langgraph":
                    self.need_graph()
                results, _, lines = self.run_engine(engine, RegimeTransport(answers))
                for key in NOT_APPLICABLE:
                    self.assertEqual(results[key]["tool_mode"], "model")
                    self.assertEqual(results[key]["tool_calls"], [{"name": f"{key}_evaluate", "by": "code"}])
                    self.assertEqual(results[key]["parsed"]["narrative_source"], "deterministic_not_applicable")
                self.assertEqual(sorted(batch.code_answered_roles(results)), sorted(NOT_APPLICABLE))
                self.assertEqual(len([line for line in lines if CODE_LINE in line]), 1)


class EngineTests(AllRegimesCase):
    def test_both_engines_run_all_roles_then_the_auditor_then_the_narrative_with_the_same_results_and_payloads(self):
        self.need_graph()
        runs = {}
        for engine in ("asyncio", "langgraph"):
            transport = self.transport()
            results, report, _ = self.run_engine(engine, transport)
            self.assertEqual(list(results), DOMAINS + ["auditor"])
            self.assertEqual(sorted(transport.order[:-2]), sorted(DOMAINS))
            self.assertEqual(transport.order[-2:], ["auditor", "narrative"])
            runs[engine] = (results, report, transport)
        (results, report, graph), (expected, expected_report, reference) = runs["langgraph"], runs["asyncio"]
        self.assertEqual(exact(strip(results)), exact(strip(expected)))
        self.assertEqual(exact(strip({"n": report})), exact(strip({"n": expected_report})))
        for key in DOMAINS + ["auditor", "narrative"]:
            self.assertEqual(exact(graph.payload(key)), exact(reference.payload(key)), key)

    def test_the_auditor_and_the_narrative_get_a_code_written_result_as_a_normal_result(self):
        for engine in ("asyncio", "langgraph"):
            with self.subTest(engine=engine):
                if engine == "langgraph":
                    self.need_graph()
                transport = self.transport()
                self.run_engine(engine, transport)
                given = transport.payload("auditor")["agent_results"]
                for key in NOT_APPLICABLE:
                    self.assertEqual(given[key], self.answers[key]["parsed"])
                    self.assertEqual(transport.payload("narrative")[key], self.answers[key]["parsed"])
                canonical, _ = tool_arguments(transport.payload("auditor"))
                self.assertEqual(canonical["case"]["failed_agents"], [])
                for key in NOT_APPLICABLE:
                    self.assertEqual(canonical["case"]["results"][key]["compliance_result"], "Not Applicable")

    def test_each_failed_role_fails_alone(self):
        for engine in ("asyncio", "langgraph"):
            if engine == "langgraph" and graph_engine is None:
                continue
            for failed in DOMAINS:
                with self.subTest(engine=engine, failed=failed):
                    transport = self.transport(fail=[failed])
                    results, _, _ = self.run_engine(engine, transport, narrative=False)
                    self.assertEqual(results[failed]["parse_error"], f"RuntimeError: {failed} unreachable")
                    self.assertIsNone(results[failed]["parsed"])
                    self.assertEqual([key for key in DOMAINS + ["auditor"] if not results[key]["parsed"]], [failed])
                    self.assertEqual(transport.payload("auditor")["agent_results"][failed]["status"], "failed")


class ResumeTests(AllRegimesCase):
    def setUp(self):
        super().setUp()
        self.need_graph()
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.saved = {"checkpoint": os.path.join(folder.name, "runs.sqlite"), "run_id": "R1"}

    def test_a_resume_does_not_call_a_role_that_code_answered(self):
        self.run_engine("langgraph", self.transport(fail=["ecoa"]), **self.saved)
        transport = self.transport()
        results, _, lines = self.run_engine("langgraph", transport, resume=True, **self.saved)
        self.assertEqual(transport.order, ["ecoa", "auditor", "narrative"])
        for key in NOT_APPLICABLE:
            self.assertEqual(results[key]["narrative_guard"]["source"], "deterministic_not_applicable")
        self.assertTrue(any(CODE_LINE in line for line in lines))

    def test_a_resume_that_calls_no_role_still_names_the_roles_that_code_answered(self):
        _, _, first = self.run_engine("langgraph", self.transport(), **self.saved)
        transport = self.transport()
        _, _, lines = self.run_engine("langgraph", transport, resume=True, **self.saved)
        self.assertEqual(transport.calls, [])
        self.assertEqual([line for line in lines if CODE_LINE in line], [line for line in first if CODE_LINE in line])
        self.assertEqual(len(lines), 1)


class OperatorOutputTests(AllRegimesCase):
    def line(self):
        named = [key for key in DOMAINS if key in NOT_APPLICABLE]
        return f"  {len(named)} roles {CODE_LINE}: {', '.join(named)}"

    def test_both_engines_name_the_roles_that_code_answered_in_the_same_line(self):
        for engine in ("asyncio", "langgraph"):
            with self.subTest(engine=engine):
                if engine == "langgraph":
                    self.need_graph()
                _, _, lines = self.run_engine(engine, self.transport())
                self.assertEqual([line for line in lines if CODE_LINE in line], [self.line()])

    def test_a_batch_with_no_code_written_result_prints_no_such_line(self):
        for engine in ("asyncio", "langgraph"):
            with self.subTest(engine=engine):
                if engine == "langgraph":
                    self.need_graph()
                _, _, lines = self.run_engine(engine, Transport())
                self.assertEqual([line for line in lines if CODE_LINE in line], [])

    def test_the_usage_text_lists_every_domain_role(self):
        captured = io.StringIO()
        with contextlib.redirect_stdout(captured):
            cli._print_usage()
        line = next(line for line in captured.getvalue().splitlines() if line.startswith("Domain agents:"))
        self.assertEqual(sorted(line.split(":")[1].split()), sorted(DOMAINS))


if __name__ == "__main__":
    unittest.main()
