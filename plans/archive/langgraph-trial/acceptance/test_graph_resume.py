"""Protected acceptance tests of plan langgraph-trial: a run with a checkpoint can stop and continue.

The rule under test: within one run id, a role with a good saved result is never called again. A resume calls each role
with a failed result again, and the auditor and the narrative role run again only if their input changed or their own
result failed. A step of the plan must not change this file.
The tests are skipped when the optional LangGraph packages are absent, unless COMPLIANCE_REQUIRE_LANGGRAPH=1.
"""
import asyncio
import json
import os
import socket
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))      # sibling test modules are imported by bare name

from orchestrator import batch
from test_batch_concurrency import CONFIG_ALL, DOMAINS, Transport

try:
    from orchestrator import graph_engine
except ImportError:
    if os.getenv("COMPLIANCE_REQUIRE_LANGGRAPH") == "1":
        raise
    graph_engine = None

ROOT = Path(__file__).resolve().parent.parent
LOAN = {"case_information": {"case_id": "T-1"}, "amount": 250000, "rate": 6.5, "units": 1, "term_months": 360.0}
TRACING_VARIABLES = ("LANGSMITH_TRACING", "LANGSMITH_TRACING_V2", "LANGCHAIN_TRACING_V2", "LANGCHAIN_TRACING")


class NumberTransport(Transport):
    @staticmethod
    def parsed(key):
        return {"agent": key, "count": 3, "ratio": 3.0, "large": 2 ** 53 + 1, "share": 0.1, "flags": [True, None, "x"],
                "domain_determination": {"classification": "Fake"}, "determination_status": {"result": "Compliant"}}


class Died(BaseException):
    """Stands in for the end of the process: `batch._one` turns an Exception into a failed result, but not this."""


class DyingTransport(NumberTransport):
    """Raises Died when `die_at` is called. `finished` lists the roles whose call returned or failed before that."""

    def __init__(self, die_at, fail=()):
        super().__init__(fail)
        self.die_at, self.finished = die_at, []

    async def __call__(self, url, payload, httpx_client=None):
        key = url.rstrip("/").rsplit("/", 1)[1]
        if key == self.die_at:
            raise Died(key)
        try:
            return await super().__call__(url, payload, httpx_client)
        finally:
            if not asyncio.current_task().cancelling():
                self.finished.append(key)


def strip(results):
    return {key: {field: value for field, value in result.items() if field != "elapsed_seconds"} for key, result in results.items()}


def exact(value):
    return json.dumps(value)


def clean_run(narrative=False, agents=None):
    """The reference: one asyncio batch in which every role answers."""
    async def go():
        results = await batch.run_batch(LOAN, CONFIG_ALL, agents=agents, verbose=False)
        return results, (await batch.run_narrative(results, CONFIG_ALL, verbose=False) if narrative else None)

    with mock.patch.object(batch, "send", NumberTransport()):
        return asyncio.run(go())


class ResumeCase(unittest.TestCase):
    def setUp(self):
        if graph_engine is None:
            self.skipTest("the optional LangGraph packages are not installed (requirements-langgraph.txt)")
        env = mock.patch.dict(os.environ)
        env.start()
        self.addCleanup(env.stop)
        for name in TRACING_VARIABLES:
            os.environ.pop(name, None)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name
        self.checkpoint = os.path.join(folder.name, "runs.sqlite")

    def run_graph(self, transport, run_id="run-1", loan=LOAN, **kw):
        kw.setdefault("checkpoint", self.checkpoint)
        with mock.patch.object(batch, "send", transport):
            return asyncio.run(graph_engine.run_graph(loan, CONFIG_ALL, verbose=False, run_id=run_id, **kw))

    def assert_refused(self, pattern, **kw):
        transport = NumberTransport()
        with self.assertRaisesRegex(graph_engine.RunError, pattern):
            self.run_graph(transport, **kw)
        self.assertEqual(transport.calls, [])


class RetryTests(ResumeCase):
    def test_a_run_with_a_checkpoint_gives_the_same_result_as_a_run_without(self):
        for narrative in (False, True):
            with self.subTest(narrative=narrative):
                expected, expected_report = clean_run(narrative)
                results, report = self.run_graph(NumberTransport(), run_id=f"n-{narrative}", narrative=narrative)
                self.assertEqual(exact(strip(results)), exact(strip(expected)))
                self.assertEqual(exact(strip({"n": report})) if narrative else report, exact(strip({"n": expected_report})) if narrative else None)

    def test_a_resume_calls_only_the_failed_roles_then_the_auditor_and_gives_the_clean_result(self):
        first = NumberTransport(fail=["ecoa", "vmi"])
        results, _ = self.run_graph(first)
        self.assertEqual(sorted(first.order), sorted(DOMAINS + ["auditor"]))
        self.assertEqual([key for key in results if results[key]["parsed"] is None], ["ecoa", "vmi"])
        second = NumberTransport()
        results, report = self.run_graph(second, resume=True)
        self.assertEqual(sorted(second.order[:-1]), ["ecoa", "vmi"])
        self.assertEqual(second.order[-1], "auditor")
        self.assertIsNone(report)
        expected, _ = clean_run()
        self.assertEqual(list(results), DOMAINS + ["auditor"])
        self.assertEqual(exact(strip(results)), exact(strip(expected)))
        self.assertEqual(exact(second.payload("auditor")), exact(NumberTransportPayloads.auditor()))

    def test_a_resume_with_narrative_writes_the_report_again_because_its_input_changed(self):
        self.run_graph(NumberTransport(fail=["hpml"]), narrative=True)
        second = NumberTransport()
        results, report = self.run_graph(second, resume=True, narrative=True)
        self.assertEqual(second.order, ["hpml", "auditor", "narrative"])
        expected, expected_report = clean_run(narrative=True)
        self.assertEqual(exact(strip(results)), exact(strip(expected)))
        self.assertEqual(exact(strip({"n": report})), exact(strip({"n": expected_report})))

    def test_a_resume_of_a_complete_run_calls_no_agent_and_returns_the_saved_results(self):
        first_results, first_report = self.run_graph(NumberTransport(), narrative=True)
        for _ in range(2):
            second = NumberTransport()
            results, report = self.run_graph(second, resume=True, narrative=True)
            self.assertEqual(second.calls, [])
            self.assertEqual(exact(results), exact(first_results))              # the saved results, with their saved timing
            self.assertEqual(exact(report), exact(first_report))

    def test_a_failed_auditor_alone_is_called_again(self):
        self.run_graph(NumberTransport(fail=["auditor"]))
        second = NumberTransport()
        results, _ = self.run_graph(second, resume=True)
        self.assertEqual(second.order, ["auditor"])
        self.assertEqual(results["auditor"]["parsed"], NumberTransport.parsed("auditor"))

    def test_a_failed_narrative_alone_is_called_again(self):
        _, report = self.run_graph(NumberTransport(fail=["narrative"]), narrative=True)
        self.assertEqual(report["parse_error"], "RuntimeError: narrative unreachable")
        second = NumberTransport()
        _, report = self.run_graph(second, resume=True, narrative=True)
        self.assertEqual(second.order, ["narrative"])
        self.assertEqual(report["raw_text"], "# Report")

    def test_a_resume_can_add_the_narrative_to_a_run_that_had_none(self):
        self.run_graph(NumberTransport())
        second = NumberTransport()
        _, report = self.run_graph(second, resume=True, narrative=True)
        self.assertEqual(second.order, ["narrative"])
        self.assertEqual(report["raw_text"], "# Report")
        third = NumberTransport()
        _, report = self.run_graph(third, resume=True)                          # no narrative asked: none returned, none called
        self.assertEqual((third.calls, report), ([], None))

    def test_a_role_that_fails_again_is_the_only_call_when_its_failure_evidence_is_the_same(self):
        self.run_graph(NumberTransport(fail=["ecoa"]))
        second = NumberTransport(fail=["ecoa"])
        results, _ = self.run_graph(second, resume=True)
        self.assertEqual(second.order, ["ecoa"])                                # the auditor's input did not change
        self.assertEqual(results["ecoa"]["parse_error"], "RuntimeError: ecoa unreachable")
        third = NumberTransport()
        results, _ = self.run_graph(third, resume=True)
        self.assertEqual(third.order, ["ecoa", "auditor"])
        self.assertEqual(exact(strip(results)), exact(strip(clean_run()[0])))

    def test_a_selection_is_kept_by_the_run(self):
        self.run_graph(NumberTransport(fail=["hmda"]), agents=["vmi", "hmda"])
        second = NumberTransport()
        results, _ = self.run_graph(second, resume=True)                        # the roles come from the saved run
        self.assertEqual(second.order, ["hmda", "auditor"])
        self.assertEqual(list(results), ["vmi", "hmda", "auditor"])
        self.assertEqual(exact(strip(results)), exact(strip(clean_run(agents=["vmi", "hmda"])[0])))
        third = NumberTransport()
        self.run_graph(third, resume=True, agents=["vmi", "hmda"])              # the same selection is accepted
        self.assertEqual(third.calls, [])

    def test_two_run_ids_in_one_file_do_not_mix(self):
        self.run_graph(NumberTransport(fail=["ecoa"]), run_id="a")
        self.run_graph(NumberTransport(fail=["vmi"]), run_id="b")
        second = NumberTransport()
        self.run_graph(second, run_id="a", resume=True)
        self.assertEqual(second.order, ["ecoa", "auditor"])
        third = NumberTransport()
        self.run_graph(third, run_id="b", resume=True)
        self.assertEqual(third.order, ["vmi", "auditor"])


class NumberTransportPayloads:
    @staticmethod
    def auditor():
        transport = NumberTransport()
        with mock.patch.object(batch, "send", transport):
            asyncio.run(batch.run_batch(LOAN, CONFIG_ALL, verbose=False))
        return transport.payload("auditor")


class StoppedRunTests(ResumeCase):
    def test_a_run_that_stops_in_the_fan_out_continues_and_calls_no_finished_role_again(self):
        first = DyingTransport(DOMAINS[3])
        with self.assertRaises(BaseException):
            self.run_graph(first, concurrency=1)
        self.assertEqual(first.finished[:3], DOMAINS[:3])                       # width 1: the roles ran in registry order
        self.assertNotIn("auditor", first.order)
        second = NumberTransport()
        results, _ = self.run_graph(second, resume=True, concurrency=1)
        self.assertEqual(sorted(second.order[:-1]), sorted(set(DOMAINS) - set(first.finished)))
        self.assertEqual(second.order[-1], "auditor")
        self.assertEqual(exact(strip(results)), exact(strip(clean_run()[0])))

    def test_a_run_that_stops_at_the_auditor_continues_with_the_auditor_only(self):
        with self.assertRaises(BaseException):
            self.run_graph(DyingTransport("auditor"), narrative=True)
        second = NumberTransport()
        results, report = self.run_graph(second, resume=True, narrative=True)
        self.assertEqual(second.order, ["auditor", "narrative"])
        self.assertEqual(report["raw_text"], "# Report")
        self.assertEqual(exact(strip(results)), exact(strip(clean_run()[0])))

    def test_a_stopped_run_with_a_failed_role_finishes_and_then_retries_that_role(self):
        first = DyingTransport(DOMAINS[5], fail=[DOMAINS[1]])
        with self.assertRaises(BaseException):
            self.run_graph(first, concurrency=1)
        self.assertIn(DOMAINS[1], first.finished)                               # it finished, with a failed result
        second = NumberTransport()
        results, _ = self.run_graph(second, resume=True, concurrency=1)
        self.assertEqual(sorted(key for key in second.order if key != "auditor"), sorted((set(DOMAINS) - set(first.finished)) | {DOMAINS[1]}))
        self.assertEqual(second.order[-1], "auditor")
        self.assertEqual(second.order.count("auditor"), 1)
        self.assertEqual(exact(strip(results)), exact(strip(clean_run()[0])))

    def test_a_killed_process_continues_in_a_new_process(self):
        """A real kill (os._exit) in a child process. Three roles finished one second before it; none of them runs again."""
        child = r'''
import asyncio, json, os, sys
sys.path.insert(0, "tests")
from unittest import mock
from orchestrator import batch, graph_engine
from test_batch_concurrency import CONFIG_ALL, Transport

log, checkpoint, die_at, resume = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] == "resume"


class Logged(Transport):
    async def __call__(self, url, payload, httpx_client=None):
        key = url.rstrip("/").rsplit("/", 1)[1]
        if key == die_at:
            await asyncio.sleep(1.0)
            os._exit(9)
        result = await super().__call__(url, payload, httpx_client)
        with open(log, "a", encoding="utf-8") as handle:
            handle.write(key + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        return result


with mock.patch.object(batch, "send", Logged()):
    results, _ = asyncio.run(graph_engine.run_graph({"loan": 1}, CONFIG_ALL, verbose=False, concurrency=1,
                                                    checkpoint=checkpoint, run_id="killed", resume=resume))
print(json.dumps({key: result["parsed"] is not None for key, result in results.items()}))
'''
        log = os.path.join(self.folder, "calls.log")

        def run(die_at, mode):
            return subprocess.run([sys.executable, "-c", child, log, self.checkpoint, die_at, mode], cwd=ROOT,
                                  capture_output=True, text=True, timeout=120)

        def calls():
            with open(log, encoding="utf-8") as handle:
                return handle.read().split()

        first = run(DOMAINS[3], "new")
        self.assertEqual(first.returncode, 9, first.stderr[-2000:])
        self.assertEqual(calls(), DOMAINS[:3])
        second = run("nobody", "resume")
        self.assertEqual(second.returncode, 0, second.stderr[-2000:])
        after = calls()[3:]
        self.assertEqual(sorted(after[:-1]), sorted(DOMAINS[3:]))
        self.assertEqual(after[-1], "auditor")
        self.assertEqual(json.loads(second.stdout.strip().splitlines()[-1]), {key: True for key in DOMAINS + ["auditor"]})


class RefusalTests(ResumeCase):
    """Each refusal is a RunError and calls no agent."""

    def test_a_run_id_that_exists_is_not_started_again(self):
        self.run_graph(NumberTransport())
        self.assert_refused("run-1")
        results, _ = self.run_graph(NumberTransport(), resume=True)             # the refusal did not damage the saved run
        self.assertEqual(list(results), DOMAINS + ["auditor"])

    def test_a_resume_needs_a_known_run_id_and_an_existing_checkpoint(self):
        self.assert_refused("checkpoint", resume=True)                           # no file yet
        self.assertFalse(os.path.exists(self.checkpoint))
        self.run_graph(NumberTransport())
        self.assert_refused("other-run", run_id="other-run", resume=True)

    def test_a_resume_with_other_loan_data_is_refused(self):
        self.run_graph(NumberTransport(fail=["ecoa"]))
        self.assert_refused("loan", resume=True, loan={**LOAN, "amount": 250001})
        self.assert_refused("loan", resume=True, loan={**LOAN, "units": 1.0, "amount": 250000.5})

    def test_a_resume_with_another_selection_is_refused(self):
        self.run_graph(NumberTransport(fail=["hmda"]), agents=["vmi", "hmda"])
        self.assert_refused("vmi", resume=True, agents=["hmda", "vmi"])
        self.assert_refused("vmi", resume=True, agents=["hmda"])

    def test_a_checkpoint_and_a_run_id_go_together(self):
        self.assert_refused("run id", run_id=None)
        self.assert_refused("checkpoint", checkpoint=None)
        self.assert_refused("checkpoint", checkpoint=None, run_id=None, resume=True)

    def test_the_folder_of_the_checkpoint_must_exist(self):
        self.assert_refused("folder", checkpoint=os.path.join(self.folder, "missing", "runs.sqlite"))


class CheckpointFileTests(ResumeCase):
    @unittest.skipIf(os.name == "nt", "POSIX file modes")
    def test_the_checkpoint_file_is_readable_by_its_owner_only(self):
        self.run_graph(NumberTransport())
        for name in os.listdir(self.folder):
            mode = stat.S_IMODE(os.stat(os.path.join(self.folder, name)).st_mode)
            self.assertEqual(mode & 0o077, 0, f"{name} has mode {oct(mode)}")

    def test_a_run_with_a_checkpoint_opens_no_network_connection(self):
        def refuse(*args, **kwargs):
            raise AssertionError(f"the engine tried to open a network connection: {args[1:]}")

        with mock.patch.object(socket.socket, "connect", refuse), mock.patch.object(socket.socket, "connect_ex", refuse), \
                mock.patch.object(socket, "create_connection", refuse):
            self.run_graph(NumberTransport(fail=["ecoa"]), narrative=True)
            results, report = self.run_graph(NumberTransport(), narrative=True, resume=True)
        self.assertEqual((list(results), report["raw_text"]), (DOMAINS + ["auditor"], "# Report"))

    def test_the_checkpoint_does_not_hold_the_loan_payload(self):
        marker = "ZZ-UNIQUE-LOAN-MARKER-7731"
        self.run_graph(NumberTransport(), loan={**LOAN, "borrower_note": marker})
        for name in os.listdir(self.folder):
            with open(os.path.join(self.folder, name), "rb") as handle:
                self.assertNotIn(marker.encode(), handle.read(), name)


if __name__ == "__main__":
    unittest.main()
