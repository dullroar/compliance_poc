#!/usr/bin/env python3
"""Deterministic tool of plan langgraph-trial: install the protected files, check the environment, measure, verify.

Run me from the repository root. Standard library only. No step of the plan may change this file.

  plan_tool.py check-env      the Python that runs me has the base packages and the pinned LangGraph packages
  plan_tool.py install        copy the pinned requirement files and the protected tests to their places
  plan_tool.py check-install  those files are exact copies of the files in this plan
  plan_tool.py measure        run the protected tests, measure both engines, write plans/langgraph-trial/results.md
  plan_tool.py check-results  results.md has each fact and no failed or skipped protected test
  plan_tool.py verify         check-install, check-results, then the full offline test suite with LangGraph required
"""
from __future__ import annotations

import filecmp
import json
import os
import platform
import re
import shutil
import statistics
import subprocess
import sys
from datetime import date
from importlib.metadata import PackageNotFoundError, distribution, version
from pathlib import Path

PLAN = Path(__file__).resolve().parent.parent
ROOT = PLAN.parent.parent
RESULTS = PLAN / "results.md"
PINS = ("requirements-langgraph.txt", "requirements-langgraph.lock")
TESTS = ("test_graph_engine.py", "test_graph_resume.py", "test_graph_cli.py", "test_graph_delivery.py")
# The controls forbid a tracked `*.lock` file under plans/, so the source of the lock has the suffix `.txt`.
LOCK_SOURCE = PLAN / "reference" / "requirements-langgraph.lock.txt"
COPIES = ([(PLAN / "reference" / PINS[0], ROOT / PINS[0]), (LOCK_SOURCE, ROOT / PINS[1])]
          + [(PLAN / "acceptance" / name, ROOT / "tests" / name) for name in TESTS])
PROTECTED_MODULES = [f"tests.{Path(name).stem}" for name in TESTS] + ["tests.test_batch_concurrency"]
BASE_MODULES = ("a2a", "mcp", "anthropic", "openai", "yaml", "jsonschema", "httpx", "dotenv")
INSTALL_HINT = ("Make a Python environment outside the repository, install into it with\n"
                "  python3 -m pip install -r requirements.txt -c plans/langgraph-trial/reference/requirements-langgraph.lock.txt langgraph==1.3.0 langgraph-checkpoint-sqlite==3.1.3 anthropic==0.109.1\n"
                "and put its bin folder first on PATH before you start the driver.")
FACTS = (
    "Packages that the optional engine adds",
    "Size of those packages on disk",
    "Code lines, orchestrator/batch.py",
    "Code lines, orchestrator/graph_engine.py",
    "Import time, orchestrator.batch",
    "Import time, orchestrator.graph_engine",
    "One batch, asyncio engine",
    "One batch, LangGraph engine, no checkpoint",
    "One batch, LangGraph engine, with checkpoint",
    "Checkpoint file after one run",
    "Protected tests",
)


def fail(message: str) -> int:
    print(f"FAIL {message}", file=sys.stderr)
    return 1


def lock() -> dict[str, str]:
    pins = {}
    for line in LOCK_SOURCE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            name, _, pin = line.partition("==")
            pins[name] = pin
    return pins


def offline_env() -> dict[str, str]:
    """The environment for a test run: no live-provider switch, no tracing switch, LangGraph tests required."""
    env = {key: value for key, value in os.environ.items()
           if not key.startswith("RUN_LIVE_") and key not in ("LANGSMITH_TRACING", "LANGSMITH_TRACING_V2", "LANGCHAIN_TRACING_V2", "LANGCHAIN_TRACING")}
    env["COMPLIANCE_REQUIRE_LANGGRAPH"] = "1"
    return env


def check_env() -> int:
    problems = []
    for name in BASE_MODULES:
        done = subprocess.run([sys.executable, "-c", f"import {name}"], capture_output=True, text=True)
        if done.returncode:
            problems.append(f"base package not importable: {name}")
    for name, pin in lock().items():
        try:
            found = version(name)
        except PackageNotFoundError:
            problems.append(f"{name} is not installed (need {pin})")
            continue
        if found != pin:
            problems.append(f"{name} is {found} (need {pin})")
    if problems:
        for problem in problems:
            print(f"  {problem}", file=sys.stderr)
        return fail(f"the Python at {Path(sys.executable).name} does not have the packages of this plan.\n{INSTALL_HINT}")
    print(f"ok   environment: Python {platform.python_version()}, {len(lock())} pinned LangGraph packages")
    return 0


def install() -> int:
    for source, target in COPIES:
        shutil.copyfile(source, target)
        print(f"copied {source.relative_to(ROOT)} -> {target.relative_to(ROOT)}")
    return 0


def check_install() -> int:
    wrong = [target.relative_to(ROOT).as_posix() for source, target in COPIES if not target.is_file() or not filecmp.cmp(source, target, shallow=False)]
    if wrong:
        return fail("these files are missing or differ from the copy in the plan: " + ", ".join(wrong))
    print(f"ok   {len(COPIES)} protected files are exact copies")
    return 0


def run_tests(modules: list[str] | None) -> tuple[int, dict[str, int], float, str]:
    """Run unittest in a child process. Returns (exit code, counts, seconds, tail of the output)."""
    command = [sys.executable, "-m", "unittest", *(modules or ["discover", "-s", "tests"])]
    done = subprocess.run(command, cwd=ROOT, env=offline_env(), capture_output=True, text=True)
    output = done.stderr + done.stdout
    ran = re.search(r"^Ran (\d+) tests? in ([\d.]+)s", output, re.M)
    counts = {"ran": int(ran.group(1)) if ran else 0, "failures": 0, "errors": 0, "skipped": 0}
    summary = re.search(r"^(?:OK|FAILED)(?: \((.*)\))?\s*$", output, re.M)
    for part in (summary.group(1) or "").split(", ") if summary else []:
        name, _, number = part.partition("=")
        if name in counts and number.isdigit():
            counts[name] = int(number)
    tail = "\n".join(line for line in output.splitlines() if not line.lstrip(".").startswith('{"component"'))[-3000:]
    return done.returncode, counts, float(ran.group(2)) if ran else 0.0, tail


def code_lines(path: str) -> int:
    lines = (ROOT / path).read_text(encoding="utf-8").splitlines()
    return sum(1 for line in lines if line.strip() and not line.strip().startswith("#"))


def package_bytes() -> int:
    total = 0
    for name in lock():
        for item in distribution(name).files or []:
            try:
                total += item.locate().stat().st_size
            except OSError:
                pass
    return total


def import_ms(module: str) -> float:
    probe = f"import time; start = time.perf_counter(); import {module}; print((time.perf_counter() - start) * 1000)"
    times = [float(subprocess.run([sys.executable, "-c", probe], cwd=ROOT, env=offline_env(), capture_output=True, text=True, check=True).stdout.split()[-1])
             for _ in range(5)]
    return statistics.median(times)


ENGINE_PROBE = r'''
import asyncio, json, os, statistics, sys, tempfile, time
from unittest import mock
from orchestrator import batch, graph_engine
from orchestrator.config import load_agents

config = load_agents()
loan = json.load(open("sample_loan.json", encoding="utf-8"))
sample = json.load(open("sample_loan_results.json", encoding="utf-8"))
by_url = {entry["url"]: key for key, entry in config.items()}


async def send(url, payload, httpx_client=None):
    """An instant fake agent that answers with a result of real size (the committed sample results)."""
    key = by_url[url]
    if key == "narrative":
        return {"parsed": None, "raw_text": "# Report"}
    return json.loads(json.dumps(sample.get(key) or sample["hmda"]))


def median_ms(run):
    times = []
    for number in range(5):
        start = time.perf_counter()
        asyncio.run(run(number))
        times.append((time.perf_counter() - start) * 1000)
    return statistics.median(times)


async def with_asyncio(number):
    results = await batch.run_batch(loan, config, verbose=False)
    await batch.run_narrative(results, config, verbose=False)


async def with_graph(number):
    await graph_engine.run_graph(loan, config, verbose=False, narrative=True)


with tempfile.TemporaryDirectory() as folder, mock.patch.object(batch, "send", send):
    os.environ["COMPLIANCE_LOG_DIR"] = os.path.join(folder, "logs")

    async def with_checkpoint(number):
        await graph_engine.run_graph(loan, config, verbose=False, narrative=True,
                                     checkpoint=os.path.join(folder, f"run-{number}.sqlite"), run_id="measure")

    facts = {"asyncio_ms": median_ms(with_asyncio), "graph_ms": median_ms(with_graph), "checkpoint_ms": median_ms(with_checkpoint)}
    facts["checkpoint_bytes"] = sum(os.path.getsize(os.path.join(folder, name)) for name in os.listdir(folder) if name.startswith("run-0."))
print(json.dumps(facts))
'''


def measure() -> int:
    problem = check_install()
    if problem:
        return problem
    code, counts, seconds, tail = run_tests(PROTECTED_MODULES)
    if code or counts["failures"] or counts["errors"] or counts["skipped"] or not counts["ran"]:
        print(tail, file=sys.stderr)
        return fail(f"the protected tests did not all pass: {counts}. No results were written.")
    probe = subprocess.run([sys.executable, "-c", ENGINE_PROBE], cwd=ROOT, env=offline_env(), capture_output=True, text=True)
    if probe.returncode:
        print(probe.stderr[-3000:], file=sys.stderr)
        return fail("the engine probe failed. No results were written.")
    engine = json.loads(probe.stdout.strip().splitlines()[-1])
    pins = lock()
    values = {
        FACTS[0]: f"{len(pins)}",
        FACTS[1]: f"{package_bytes() / 1e6:.1f} MB",
        FACTS[2]: f"{code_lines('orchestrator/batch.py')}",
        FACTS[3]: f"{code_lines('orchestrator/graph_engine.py')}",
        FACTS[4]: f"{import_ms('orchestrator.batch'):.0f} ms",
        FACTS[5]: f"{import_ms('orchestrator.graph_engine'):.0f} ms",
        FACTS[6]: f"{engine['asyncio_ms']:.1f} ms",
        FACTS[7]: f"{engine['graph_ms']:.1f} ms",
        FACTS[8]: f"{engine['checkpoint_ms']:.1f} ms",
        FACTS[9]: f"{engine['checkpoint_bytes'] / 1024:.0f} KB",
        FACTS[10]: f"ran {counts['ran']}, failures {counts['failures']}, errors {counts['errors']}, skipped {counts['skipped']} ({seconds:.0f} s)",
    }
    rows = "\n".join(f"| {name} | {values[name]} |" for name in FACTS)
    RESULTS.write_text(f'''---
gist: "Read when: you decide to keep, promote or remove the LangGraph batch engine, or you want the measured cost of the trial."
---

# LangGraph trial: results

`plans/langgraph-trial/tools/plan_tool.py measure` wrote this file on {date.today().isoformat()}. It records facts. It gives no verdict.
Environment: Python {platform.python_version()}, langgraph {pins["langgraph"]}, langgraph-checkpoint-sqlite {pins["langgraph-checkpoint-sqlite"]}.

## Facts

| Fact | Value |
| --- | --- |
{rows}

How to read the rows:

- Code lines are the lines that are not empty and not a comment. `orchestrator/batch.py` holds the asyncio engine and the helpers that both engines use.
- An import time is the median of 5 new Python processes.
- "One batch" is the median time of 5 batches of the sample loan with all registered roles and the narrative role. The agents are instant fakes that return the committed sample results. The time is the cost of the engine alone. A real batch takes tens of seconds, because the models are slow.
- The checkpoint file holds one run with those sample results.
- The protected tests are the four test files of this plan and `tests/test_batch_concurrency.py`.

## What the protected tests prove

- The LangGraph engine gives the same results, the same payload for each role and the same stage order as the asyncio engine.
- A run with a checkpoint continues after a stop, also after a killed process. A role with a good saved result is not called again.
- A resume calls each failed role again. The auditor and the narrative role run again only if their input changed or their own result failed.
- The engine opens no network connection of its own, refuses to run with LangSmith tracing on, and keeps the loan payload out of the checkpoint.
- The default engine needs no LangGraph package.

## Decision for the owner

The owner decides at the pull request of the plan branch. The options are:

1. Keep the LangGraph engine as an option. Merge the pull request.
2. Keep it and plan the next use: a stop for human review before the report. This needs a new plan.
3. Remove it. Close the pull request. The asyncio engine did not change its behavior.
''', encoding="utf-8")
    print(f"wrote {RESULTS.relative_to(ROOT)}")
    return 0


def check_results() -> int:
    if not RESULTS.is_file():
        return fail(f"{RESULTS.relative_to(ROOT)} does not exist: run `plan_tool.py measure`")
    text = RESULTS.read_text(encoding="utf-8")
    rows = dict(re.findall(r"^\| ([^|]+?) \| ([^|]+?) \|$", text, re.M))
    missing = [name for name in FACTS if not re.search(r"\d", rows.get(name, ""))]
    if missing:
        return fail("results.md has no value for: " + ", ".join(missing))
    tests = re.match(r"ran (\d+), failures (\d+), errors (\d+), skipped (\d+)", rows["Protected tests"])
    if not tests or int(tests.group(1)) < 60 or any(int(tests.group(n)) for n in (2, 3, 4)):
        return fail(f"results.md does not record a clean run of the protected tests: {rows['Protected tests']}")
    if "## Decision for the owner" not in text:
        return fail("results.md has no section 'Decision for the owner'")
    print("ok   results.md has each fact and a clean run of the protected tests")
    return 0


def verify() -> int:
    for check in (check_install, check_results):
        problem = check()
        if problem:
            return problem
    code, counts, seconds, tail = run_tests(None)
    if code or counts["failures"] or counts["errors"] or not counts["ran"]:
        print(tail, file=sys.stderr)
        return fail(f"the full test suite did not pass: {counts}")
    print(f"ok   full offline suite: {counts} in {seconds:.0f} s (live tests stay skipped; LangGraph tests were required)")
    return 0


COMMANDS = {"check-env": check_env, "install": install, "check-install": check_install, "measure": measure,
            "check-results": check_results, "verify": verify}


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] not in COMMANDS:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    os.chdir(ROOT)
    return COMMANDS[sys.argv[1]]()


if __name__ == "__main__":
    sys.exit(main())
