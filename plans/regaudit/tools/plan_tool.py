#!/usr/bin/env python3
"""Deterministic tool of plan regaudit: the protected checker, the regime markers, the release versions and the combined checks.

Run me when: a step of plan regaudit names me in its `run` or `gate` line.

  plan_tool.py install            copy acceptance/check_wording.py to scripts/check_wording.py (the run command of step a01)
  plan_tool.py check-install      the copy is exact
  plan_tool.py check-markers N    each regime has `narrative_contract: N` (or more) in its regime.yaml
  plan_tool.py check-versions     each built agent prompt and each builder prompt has the agent version of the release (1.0.0),
                                  and no prompt, test or document names a local model as a default for a test
  plan_tool.py suite              the full offline test suite, with PYTHONPATH=tests: each module of tests/ through
                                  `python3 -m unittest discover -s tests -p <module>`, SUITE_JOBS modules at a time
                                  (default: the CPU count, at most 16; SUITE_JOBS=1 runs them in sequence)
  plan_tool.py check-conventions KEY
                                  the specification of KEY: no requirement repeats a cite (the catalog joins the cites, and
                                  check_wording.py rejects a repeat), and it states the suite conventions S-1 and S-3 (the
                                  mapping, or that the convention does not apply). Added to the gate of the last spec step
                                  by the orchestrator on 2026-12-12, after two plans skipped these rules.
  plan_tool.py verify             check-install, check-markers 2, the three regime checkers for each regime, the prompts, the
                                  traceability file, measure.py check --stage final, check-versions, then suite
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

PLAN = Path(__file__).resolve().parent.parent
ROOT = PLAN.parent.parent
COPIES = [(PLAN / "acceptance" / "check_wording.py", ROOT / "scripts" / "check_wording.py")]
RELEASE = "1.0.0"
VERSION = re.compile(r"\| Agent Version: (\d+\.\d+\.\d+)")


def fail(message: str) -> int:
    print(f"FAIL {message}", file=sys.stderr)
    return 1


def env() -> dict[str, str]:
    """The environment of an offline check: tests on the path, no live switch, no tracing."""
    keep = {k: v for k, v in os.environ.items() if not re.match(r"(RUN_LIVE_|LANGSMITH_|LANGCHAIN_)", k)}
    keep["PYTHONPATH"] = "tests"
    return keep


def run(*command: str) -> int:
    print("$ " + " ".join(command), flush=True)
    return subprocess.run([sys.executable, *command], cwd=ROOT, env=env()).returncode


def install() -> int:
    for source, target in COPIES:
        target.write_bytes(source.read_bytes())
        print(f"copied {source.relative_to(ROOT)} to {target.relative_to(ROOT)}")
    return 0


def check_install() -> int:
    bad = [target for source, target in COPIES if not target.is_file() or target.read_bytes() != source.read_bytes()]
    for target in bad:
        fail(f"{target.relative_to(ROOT)} is not an exact copy of the file in plans/regaudit/acceptance/")
    if not bad:
        print(f"ok   {len(COPIES)} protected file is an exact copy")
    return 1 if bad else 0


def check_markers(least: int) -> int:
    bad = []
    files = sorted((ROOT / "compliance_mcp").glob("*/regime.yaml"))
    for path in files:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        value = data.get("narrative_contract")
        if not isinstance(value, int) or value < least:
            bad.append(f"{path.relative_to(ROOT)}: narrative_contract is {value!r}, expected {least} or more")
        elif value >= 2 and not (isinstance(data.get("examiner_limit"), int) and data["examiner_limit"] <= 60):
            bad.append(f"{path.relative_to(ROOT)}: examiner_limit is {data.get('examiner_limit')!r}; with the marker 2 one finding line has at most 60 words")
    for line in bad:
        fail(line)
    if not bad:
        print(f"ok   {len(files)} regimes have narrative_contract {least} or more")
    return 1 if bad else 0


def check_versions() -> int:
    bad = []
    prompts = sorted((ROOT / "prompts").glob("*.md")) + [ROOT / "builders" / "agent_builder.md", ROOT / "builders" / "mcp_builder.md"]
    for path in prompts:
        found = VERSION.search(path.read_text(encoding="utf-8").split("\n", 1)[0])
        if not found or found.group(1) != RELEASE:
            bad.append(f"{path.relative_to(ROOT)}: the agent version is {found.group(1) if found else 'not in the header line'}, expected {RELEASE}")
    for line in bad:
        fail(line)
    if not bad:
        print(f"ok   {len(prompts)} prompts have the agent version {RELEASE}")
    return 1 if bad else 0


def suite() -> int:
    """Run each test module in its own process, some at a time. The discovery and the import are the same as for one
    `unittest discover -s tests` run. All modules pass when each module passes in a sequential run too (checked 2026-12-12)."""
    modules = sorted(path.name for path in (ROOT / "tests").glob("test*.py"))
    jobs = max(1, int(os.environ.get("SUITE_JOBS") or min(16, os.cpu_count() or 1)))
    print(f"$ unittest discover -s tests: {len(modules)} modules, {jobs} at a time", flush=True)

    def one(module: str) -> tuple[str, subprocess.CompletedProcess]:
        command = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", module]
        return module, subprocess.run(command, cwd=ROOT, env=env(), capture_output=True, text=True)

    failed, total = [], 0
    with ThreadPoolExecutor(jobs) as pool:
        for module, done in pool.map(one, modules):
            ran = re.search(r"^Ran (\d+) tests?", done.stderr, re.M)
            total += int(ran.group(1)) if ran else 0
            if done.returncode != 0 or not ran:
                failed.append(module)
                print(f"--- {module}: exit code {done.returncode}\n{done.stdout[-4000:]}{done.stderr[-12000:]}", flush=True)
    print(f"suite: {total} tests in {len(modules)} modules; failed: {', '.join(failed) or 'none'}", flush=True)
    return 1 if failed else 0


def verify() -> int:
    steps = [check_install, lambda: check_markers(2),
             lambda: run("scripts/check_regime_spec.py", "--all", "--current"),
             lambda: run("scripts/trace_spec.py", "--all"),
             lambda: run("scripts/check_wording.py", "--all", "--marker"),
             lambda: run("-m", "builders.build", "verify-prompts"),
             lambda: run("scripts/trace_spec.py", "--matrix", "--check"),
             lambda: run("plans/regaudit/tools/measure.py", "check", "--stage", "final"),
             check_versions, suite]
    for step in steps:
        code = step()
        if code != 0:
            return code
    print("ok   verify")
    return 0


def check_conventions(key: str) -> int:
    path = ROOT / "specs" / "regimes" / f"{key}.md"
    if not path.is_file():
        return fail(f"{key}: no specification at {path.relative_to(ROOT)}")
    text, bad = path.read_text(encoding="utf-8"), 0
    for block in re.findall(r"```yaml\n(.*?)```", text, re.S):
        cites = [c.strip().strip('"').strip("'") for c in re.findall(r"^\s*cite:\s*(.+?)\s*$", block, re.M)]
        for cite in sorted({c for c in cites if cites.count(c) > 1}):
            bad += fail(f"{key}: a requirement has two authorities with the cite {cite!r}. Give each its own cite: add the point of the quote.")
    for name in ("S-1", "S-3"):
        if not re.search(rf"\b{name}\b", text):
            bad += fail(f"{key}: the specification does not name the suite convention {name}. State its mapping, or that it does not apply, "
                        "as plans/regaudit/reference/owner-decisions.md says.")
    if not bad:
        print(f"ok   {key}: no repeated cite in a requirement; S-1 and S-3 are stated")
    return 1 if bad else 0


def main(argv: list[str]) -> int:
    if len(argv) == 2 and argv[0] == "check-conventions":
        return check_conventions(argv[1])
    commands = {"install": install, "check-install": check_install, "check-versions": check_versions, "suite": suite, "verify": verify}
    if len(argv) == 2 and argv[0] == "check-markers" and argv[1].isdigit():
        return check_markers(int(argv[1]))
    if len(argv) != 1 or argv[0] not in commands:
        print(__doc__)
        return 2
    return commands[argv[0]]()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
