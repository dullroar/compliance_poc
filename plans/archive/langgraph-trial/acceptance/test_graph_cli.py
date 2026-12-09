"""Protected acceptance tests of plan langgraph-trial: the command line of the LangGraph engine.

`batch --engine langgraph` gives the same files as the default engine and adds `--checkpoint`, `--run-id` and `--resume`.
The default engine stays `asyncio` and needs no LangGraph package. A step of the plan must not change this file.
The tests that need LangGraph are skipped when the optional packages are absent, unless COMPLIANCE_REQUIRE_LANGGRAPH=1.
"""
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))      # sibling test modules are imported by bare name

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
LOAN = {"case_information": {"case_id": "T-1"}, "amount": 250000, "rate": 6.5}


def strip(results):
    return {key: {field: value for field, value in result.items() if field != "elapsed_seconds"} for key, result in results.items()}


class CliCase(unittest.TestCase):
    needs_langgraph = True

    def setUp(self):
        if self.needs_langgraph and graph_engine is None:
            self.skipTest("the optional LangGraph packages are not installed (requirements-langgraph.txt)")
        env = mock.patch.dict(os.environ)
        env.start()
        self.addCleanup(env.stop)
        for name in TRACING_VARIABLES:
            os.environ.pop(name, None)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name
        self.loan = self.path("loan.json")
        with open(self.loan, "w", encoding="utf-8") as handle:
            json.dump(LOAN, handle)

    def path(self, name):
        return os.path.join(self.folder, name)

    def main(self, *arguments, transport=None):
        """Run `python -m orchestrator.cli <arguments>` in this process. Returns (exit code or None, stdout, stderr, transport)."""
        transport = transport or Transport()
        out, err, code = io.StringIO(), io.StringIO(), None
        with mock.patch.object(sys, "argv", ["orchestrator.cli", *arguments]), mock.patch.object(batch, "send", transport), \
                mock.patch.object(cli, "load_agents", return_value=CONFIG_ALL), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                cli.main()
            except SystemExit as exit_:
                code = exit_.code
        return code, out.getvalue(), err.getvalue(), transport

    def load(self, name):
        with open(self.path(name), encoding="utf-8") as handle:
            return json.load(handle)


class EngineChoiceTests(CliCase):
    def test_both_engines_write_the_same_results_and_the_same_report(self):
        code, _, _, reference = self.main("batch", self.loan, "--json-out", self.path("a.json"), "--narrative-out", self.path("a.md"))
        self.assertIsNone(code)
        code, _, _, graph = self.main("batch", self.loan, "--engine", "langgraph", "--json-out", self.path("g.json"), "--narrative-out", self.path("g.md"))
        self.assertIsNone(code)
        self.assertEqual(json.dumps(strip(self.load("g.json"))), json.dumps(strip(self.load("a.json"))))
        self.assertEqual(list(self.load("g.json")), DOMAINS + ["auditor"])
        self.assertEqual(Path(self.path("g.md")).read_text(encoding="utf-8"), Path(self.path("a.md")).read_text(encoding="utf-8"))
        self.assertEqual(sorted(graph.order), sorted(reference.order))
        self.assertEqual(graph.order[-2:], ["auditor", "narrative"])

    def test_an_explicit_asyncio_engine_is_the_default_engine(self):
        code, _, _, transport = self.main("batch", self.loan, "--engine", "asyncio", "--agents", "hmda", "ybs", "--json-out", self.path("a.json"))
        self.assertEqual((code, transport.order), (None, ["hmda", "ybs", "auditor"]))

    def test_the_widths_and_the_selection_reach_the_langgraph_engine(self):
        code, _, _, transport = self.main("batch", self.loan, "--engine", "langgraph", "--agents", "vmi", "hmda", "--json-out", self.path("g.json"))
        self.assertEqual((code, list(self.load("g.json"))), (None, ["vmi", "hmda", "auditor"]))
        for flags, peak in ((["--concurrency", "1"], 1), (["--concurrency", "3"], 3), (["--remote-concurrency", "4"], 4)):
            with self.subTest(flags=flags):
                code, _, _, transport = self.main("batch", self.loan, "--engine", "langgraph", *flags, "--json-out", self.path("w.json"))
                self.assertEqual((code, transport.peak), (None, peak))

    def test_without_json_out_the_results_go_to_stdout(self):
        code, out, _, _ = self.main("batch", self.loan, "--engine", "langgraph", "--agents", "hmda")
        self.assertIsNone(code)
        self.assertEqual(list(json.loads(out)), ["hmda", "auditor"])

    def test_a_failed_narrative_exits_nonzero_writes_no_report_and_keeps_the_results(self):
        code, _, err, _ = self.main("batch", self.loan, "--engine", "langgraph", "--json-out", self.path("g.json"), "--narrative-out", self.path("g.md"),
                                    transport=Transport(fail=["narrative", "hmda"]))
        self.assertEqual(code, 1)
        self.assertIn("Narrative report NOT written", err)
        self.assertFalse(os.path.exists(self.path("g.md")))
        self.assertEqual(self.load("g.json")["hmda"]["parse_error"], "RuntimeError: hmda unreachable")


class ResumeCommandTests(CliCase):
    def run_args(self, *more):
        return ("batch", self.loan, "--engine", "langgraph", "--checkpoint", self.path("runs.sqlite"), "--run-id", "R1",
                "--json-out", self.path("r.json"), *more)

    def test_a_resume_calls_only_the_failed_role_and_writes_the_complete_results(self):
        code, _, _, _ = self.main(*self.run_args(), transport=Transport(fail=["ecoa"]))
        self.assertIsNone(code)
        self.assertEqual(self.load("r.json")["ecoa"]["parse_error"], "RuntimeError: ecoa unreachable")
        code, _, _, transport = self.main(*self.run_args("--resume"))
        self.assertEqual((code, transport.order), (None, ["ecoa", "auditor"]))
        saved = self.load("r.json")
        self.assertEqual(list(saved), DOMAINS + ["auditor"])
        self.assertTrue(all(saved[key]["parsed"] for key in saved))
        code, _, _, reference = self.main("batch", self.loan, "--json-out", self.path("a.json"))
        self.assertEqual(json.dumps(strip(saved)), json.dumps(strip(self.load("a.json"))))

    def test_a_resume_can_add_the_report(self):
        self.main(*self.run_args())
        code, _, _, transport = self.main(*self.run_args("--resume", "--narrative-out", self.path("r.md")))
        self.assertEqual((code, transport.order), (None, ["narrative"]))
        self.assertEqual(Path(self.path("r.md")).read_text(encoding="utf-8"), "# Report")

    def test_a_refused_run_exits_with_1_says_why_calls_no_agent_and_writes_no_results(self):
        self.main(*self.run_args())
        os.remove(self.path("r.json"))
        code, out, err, transport = self.main(*self.run_args())                 # the run id exists and --resume is absent
        self.assertEqual((code, transport.calls, out), (1, [], ""))
        self.assertIn("R1", err)
        self.assertFalse(os.path.exists(self.path("r.json")))
        with open(self.loan, "w", encoding="utf-8") as handle:
            json.dump({**LOAN, "amount": 1}, handle)
        code, _, err, transport = self.main(*self.run_args("--resume"))         # other loan data
        self.assertEqual((code, transport.calls), (1, []))
        self.assertIn("loan", err)

    def test_tracing_is_refused_at_the_command_line(self):
        with mock.patch.dict(os.environ, {"LANGSMITH_TRACING": "true"}):
            code, _, err, transport = self.main("batch", self.loan, "--engine", "langgraph")
        self.assertEqual((code, transport.calls), (1, []))
        self.assertIn("LANGSMITH_TRACING", err)


class OptionRuleTests(CliCase):
    needs_langgraph = False

    def test_the_run_options_need_the_langgraph_engine_and_fit_together(self):
        checkpoint = self.path("runs.sqlite")
        wrong = (
            ["--checkpoint", checkpoint, "--run-id", "R1"],                               # the default engine has no checkpoint
            ["--run-id", "R1"],
            ["--resume"],
            ["--engine", "asyncio", "--checkpoint", checkpoint, "--run-id", "R1"],
            ["--engine", "langgraph", "--checkpoint", checkpoint],                        # no run id
            ["--engine", "langgraph", "--run-id", "R1"],                                  # no checkpoint
            ["--engine", "langgraph", "--resume"],
            ["--engine", "other"],
        )
        for flags in wrong:
            with self.subTest(flags=flags):
                code, out, err, transport = self.main("batch", self.loan, *flags)
                self.assertEqual((code, transport.calls, out), (2, [], ""))
                self.assertIn("usage:", err)
        self.assertFalse(os.path.exists(checkpoint))

    def test_the_default_engine_loads_no_langgraph_package(self):
        """In a new process with every LangGraph import blocked, the default batch still runs."""
        child = r'''
import json, sys
for name in ("langgraph", "langchain_core", "langsmith"):
    sys.modules[name] = None                                  # an import of it now fails
sys.path.insert(0, "tests")
from unittest import mock
from orchestrator import batch, cli
from test_batch_concurrency import CONFIG_ALL, Transport
sys.argv = ["orchestrator.cli", "batch", sys.argv[1], "--agents", "hmda"]
with mock.patch.object(batch, "send", Transport()), mock.patch.object(cli, "load_agents", return_value=CONFIG_ALL):
    cli.main()
'''
        done = subprocess.run([sys.executable, "-c", child, self.loan], cwd=ROOT, capture_output=True, text=True, timeout=120)
        self.assertEqual(done.returncode, 0, done.stderr[-2000:])
        self.assertEqual(list(json.loads(done.stdout)), ["hmda", "auditor"])

    def test_the_langgraph_engine_without_its_packages_says_what_to_install(self):
        child = r'''
import sys
sys.modules["langgraph"] = None                               # an import of it now fails
from orchestrator import cli
sys.argv = ["orchestrator.cli", *sys.argv[1:]]
cli.main()
'''
        for arguments in (["batch", self.loan, "--engine", "langgraph"], ["graph"]):
            with self.subTest(arguments=arguments):
                done = subprocess.run([sys.executable, "-c", child, *arguments], cwd=ROOT, capture_output=True, text=True, timeout=120)
                self.assertEqual((done.returncode, done.stdout), (1, ""), done.stderr[-2000:])
                self.assertIn("requirements-langgraph.txt", done.stderr)
                self.assertNotIn("Traceback", done.stderr)


class GraphCommandTests(CliCase):
    def test_graph_prints_the_diagram_of_the_engine(self):
        code, out, _, transport = self.main("graph")
        self.assertEqual((code, transport.calls), (None, []))
        self.assertEqual(out.strip(), graph_engine.mermaid().strip())


if __name__ == "__main__":
    unittest.main()
