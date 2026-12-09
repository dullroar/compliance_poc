"""Protected acceptance tests of plan langgraph-trial: the LangGraph engine gives the same batch as the asyncio engine.

Both engines run against the same fake A2A transport (no network, no model). The asyncio engine (`batch.run_batch`, then
`batch.run_narrative`) is the reference. A step of the plan must not change this file.
The tests are skipped when the optional LangGraph packages are absent, unless COMPLIANCE_REQUIRE_LANGGRAPH=1.
"""
import asyncio
import contextlib
import io
import json
import os
import random
import socket
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))      # sibling test modules are imported by bare name

from orchestrator import batch
from test_batch_concurrency import CONFIG_ALL, DOMAINS, RateLimitError, TimedTransport, Transport, with_provider

try:
    from orchestrator import graph_engine
except ImportError:
    if os.getenv("COMPLIANCE_REQUIRE_LANGGRAPH") == "1":
        raise
    graph_engine = None

LOAN = {"case_information": {"case_id": "T-1"}, "amount": 250000, "rate": 6.5, "units": 1, "term_months": 360.0}
TRACING_VARIABLES = ("LANGSMITH_TRACING", "LANGSMITH_TRACING_V2", "LANGCHAIN_TRACING_V2", "LANGCHAIN_TRACING")


class NumberTransport(TimedTransport):
    """Results that carry integers, floats and nested values, to show that the engine changes no value and no type."""

    @staticmethod
    def parsed(key):
        return {"agent": key, "count": 3, "ratio": 3.0, "large": 2 ** 53 + 1, "share": 0.1, "flags": [True, None, "x"],
                "domain_determination": {"classification": "Fake"}, "determination_status": {"result": "Compliant"}}


def strip(results):
    """Drop the one field that differs between two runs of the same batch."""
    return {key: {field: value for field, value in result.items() if field != "elapsed_seconds"} for key, result in results.items()}


def exact(value):
    """JSON text: it separates 3 from 3.0 and keeps the key order."""
    return json.dumps(value)


def no_tracing():
    env = mock.patch.dict(os.environ)
    env.start()
    for name in TRACING_VARIABLES:
        os.environ.pop(name, None)
    return env


def run_asyncio(transport, config=CONFIG_ALL, narrative=False, loan=LOAN, verbose=False, **kw):
    async def go():
        results = await batch.run_batch(loan, config, verbose=verbose, **kw)
        return results, (await batch.run_narrative(results, config, verbose=verbose) if narrative else None)

    with mock.patch.object(batch, "send", transport):
        return asyncio.run(go())


def run_graph(transport, config=CONFIG_ALL, narrative=False, loan=LOAN, verbose=False, **kw):
    with mock.patch.object(batch, "send", transport):
        return asyncio.run(graph_engine.run_graph(loan, config, verbose=verbose, narrative=narrative, **kw))


class EngineCase(unittest.TestCase):
    def setUp(self):
        if graph_engine is None:
            self.skipTest("the optional LangGraph packages are not installed (requirements-langgraph.txt)")
        self.addCleanup(no_tracing().stop)

    def assert_same_batch(self, reference, graph, narrative=False, **kw):
        """Run both engines and compare the results, the payload that each role got and the call order rules."""
        expected, expected_report = run_asyncio(reference, narrative=narrative, **kw)
        results, report = run_graph(graph, narrative=narrative, **kw)
        self.assertEqual(list(results), list(expected))
        self.assertEqual(exact(strip(results)), exact(strip(expected)))
        self.assertTrue(all("elapsed_seconds" in result for result in results.values()))
        self.assertEqual(sorted(graph.order), sorted(reference.order))                  # the same roles, each called once
        for key in set(reference.order):
            self.assertEqual(exact(graph.payload(key)), exact(reference.payload(key)), key)
        domains = [key for key in graph.order if key not in ("auditor", "narrative")]
        self.assertEqual(graph.order, domains + ["auditor"] + (["narrative"] if narrative else []))      # the stage order
        if narrative:
            self.assertEqual(exact(strip({"n": report})), exact(strip({"n": expected_report})))
        else:
            self.assertIsNone(report)
        return results, report


class ParityTests(EngineCase):
    def test_the_whole_registry_gives_the_same_results_payloads_and_stage_order(self):
        for narrative in (False, True):
            with self.subTest(narrative=narrative):
                results, _ = self.assert_same_batch(NumberTransport(), NumberTransport(), narrative=narrative)
                self.assertEqual(list(results), DOMAINS + ["auditor"])

    def test_failed_roles_stay_visible_and_stop_nothing(self):
        for fail in (["ecoa"], ["hmda", "fzd"], ["auditor"], ["narrative"], ["trid", "auditor", "narrative"], DOMAINS):
            with self.subTest(fail=fail):
                results, report = self.assert_same_batch(Transport(fail=fail), Transport(fail=fail), narrative=True)
                for key in fail:
                    failed = report if key == "narrative" else results[key]
                    self.assertEqual((failed["parsed"], failed["raw_text"], failed["parse_error"]), (None, "", f"RuntimeError: {key} unreachable"))

    def test_the_auditor_and_the_narrative_role_get_failure_evidence_not_blanks(self):
        transport = Transport(fail=["trid"])
        run_graph(transport, narrative=True)
        self.assertEqual(transport.payload("auditor")["agent_results"]["trid"]["status"], "failed")
        given = transport.payload("narrative")
        self.assertEqual(list(given), DOMAINS + ["auditor"])
        self.assertEqual(given["trid"], {"agent_key": "trid", "status": "failed", "failure": "RuntimeError: trid unreachable"})
        self.assertNotIn("", given.values())

    def test_a_selection_runs_only_those_roles_in_the_order_given_and_unknown_keys_are_rejected(self):
        results, _ = self.assert_same_batch(Transport(), Transport(), agents=["vmi", "hmda"])
        self.assertEqual(list(results), ["vmi", "hmda", "auditor"])
        for bad in (["nope"], ["hmda", "nope"]):
            transport = Transport()
            with self.assertRaisesRegex(ValueError, "Unknown or unconfigured"):
                run_graph(transport, agents=bad)
            self.assertEqual(transport.calls, [])

    def test_without_narrative_the_narrative_role_is_never_called(self):
        transport = Transport()
        _, report = run_graph(transport)
        self.assertIsNone(report)
        self.assertNotIn("narrative", transport.order)

    def test_a_loan_that_is_not_a_json_object_is_passed_as_it_is(self):
        self.assert_same_batch(Transport(), Transport(), loan="A narrative description of a loan.")

    def test_order_and_shape_hold_for_random_latencies(self):
        for seed in range(8):
            with self.subTest(seed=seed):
                rng = random.Random(seed)
                delays = {key: rng.uniform(0.0, 0.03) for key in DOMAINS}
                fail = [rng.choice(DOMAINS)]
                self.assert_same_batch(TimedTransport(delays=delays, fail=fail), TimedTransport(delays=delays, fail=fail),
                                       narrative=True, remote_concurrency=8)


class GateTests(EngineCase):
    """The same widths as the asyncio engine: a remote gate, a local gate of 1 and an optional overall cap."""

    def peak(self, config=CONFIG_ALL, classes=None, **kw):
        transport = TimedTransport(classes=classes or {})
        run_graph(transport, config=config, **kw)
        self.assertEqual(transport.order[-1], "auditor")
        return transport

    def test_an_all_remote_batch_runs_as_wide_as_the_remote_width(self):
        for width in (2, 4, 8):
            with self.subTest(width=width):
                self.assertEqual(self.peak(remote_concurrency=width).peak, width)

    def test_the_default_remote_width_is_two(self):
        self.assertEqual(self.peak().peak, 2)

    def test_local_agents_stay_serial_whatever_the_remote_width(self):
        self.assertEqual(self.peak(provider="ollama", remote_concurrency=8).peak, 1)
        self.assertEqual(self.peak(config=with_provider("ollama", DOMAINS), remote_concurrency=8).peak, 1)

    def test_a_mixed_batch_has_a_peak_per_class(self):
        local = ["hmda", "ecoa", "hpml"]
        transport = self.peak(config=with_provider("ollama", local), classes={key: "local" for key in local}, remote_concurrency=4)
        self.assertEqual(transport.class_peak, {"remote": 4, "local": 1})
        transport = self.peak(config=with_provider("ollama", local), classes={key: "local" for key in local},
                              local_concurrency=2, remote_concurrency=3)
        self.assertEqual(transport.class_peak, {"remote": 3, "local": 2})

    def test_an_explicit_concurrency_is_an_overall_cap(self):
        self.assertEqual(self.peak(concurrency=1, remote_concurrency=8).peak, 1)
        self.assertEqual(self.peak(concurrency=3, remote_concurrency=8).peak, 3)
        self.assertEqual(self.peak(concurrency=4).peak, 4)


class OperatorOutputTests(EngineCase):
    def test_the_rate_limit_summary_is_the_same_line(self):
        def lines(run):
            errors = {"hpml": RateLimitError("Error code: 429 - rate limit reached; retry-after: 7"), "vmi": RateLimitError("429 Too Many Requests")}
            captured = io.StringIO()
            with contextlib.redirect_stderr(captured):
                run(TimedTransport(errors=errors), verbose=True)
            return [line for line in captured.getvalue().splitlines() if "rate limits" in line]

        self.assertEqual(lines(run_graph), ["  2 roles failed on rate limits: hpml, vmi"])
        self.assertEqual(lines(run_graph), lines(run_asyncio))

    def test_verbose_progress_names_each_role(self):
        captured = io.StringIO()
        with contextlib.redirect_stderr(captured):
            run_graph(Transport(fail=["ecoa"]), verbose=True)
        text = captured.getvalue()
        for key in DOMAINS + ["auditor"]:
            self.assertIn(f"[{key}] running...", text)
        self.assertIn("[ecoa] FAILED: RuntimeError: ecoa unreachable", text)


class DataBoundaryTests(EngineCase):
    """Loan data and results go to the A2A agents and, if asked, to the checkpoint file. They go nowhere else."""

    def test_the_engine_refuses_to_run_with_langsmith_tracing_on(self):
        for name in TRACING_VARIABLES:
            for value in ("true", "TRUE", "1"):
                with self.subTest(name=name, value=value), mock.patch.dict(os.environ, {name: value}):
                    transport = Transport()
                    with self.assertRaisesRegex(graph_engine.RunError, name):
                        run_graph(transport)
                    self.assertEqual(transport.calls, [])

    def test_tracing_set_to_false_does_not_stop_the_run(self):
        with mock.patch.dict(os.environ, {"LANGSMITH_TRACING": "false"}):
            results, _ = run_graph(Transport())
        self.assertEqual(list(results), DOMAINS + ["auditor"])

    def test_a_run_opens_no_network_connection(self):
        def refuse(*args, **kwargs):
            raise AssertionError(f"the engine tried to open a network connection: {args[1:]}")

        with mock.patch.object(socket.socket, "connect", refuse), mock.patch.object(socket.socket, "connect_ex", refuse), \
                mock.patch.object(socket, "create_connection", refuse):
            results, report = run_graph(Transport(), narrative=True)
        self.assertEqual((list(results), report["raw_text"]), (DOMAINS + ["auditor"], "# Report"))

    def test_run_error_is_a_value_error(self):
        self.assertTrue(issubclass(graph_engine.RunError, ValueError))


class DiagramTests(EngineCase):
    def test_the_diagram_names_the_three_stages_and_is_stable(self):
        text = graph_engine.mermaid()
        self.assertEqual(text, graph_engine.mermaid())
        for name in ("domain", "auditor", "narrative", "__start__", "__end__"):
            self.assertIn(name, text)
        self.assertIn("domain --> auditor", text)


if __name__ == "__main__":
    unittest.main()
