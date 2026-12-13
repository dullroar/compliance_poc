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
  plan_tool.py check-counts       README.md, docs/ and specs/README.md give the number of domain regimes that compliance_mcp/
                                  holds (each folder with a regime.yaml, the auditor not counted), and README.md says it near
                                  the top. A line about an earlier measurement passes when it carries its year. Added by the
                                  orchestrator on 2026-12-12 (owner: the README and the documents give the current counts).
  plan_tool.py check-memory-sweep plans/archive/regaudit/records/memory-sweep.md names each file of memory/ (the index files aside)
                                  with its outcome (kept, corrected or retired) and has a line `Swept: YYYY-MM-DD`. Added by
                                  the orchestrator on 2026-12-12 (owner: sweep the memory before the plan is archived).
  plan_tool.py check-sample-cases each regime case of sample_loan.json and tests/fixtures/loan_every_regime_fails.json (and
                                  sample_ybs_case.json) passes the input schema of its evaluator. Added by the orchestrator on
                                  2026-12-12: the auditor tests build their input from these cases, so a regime plan that changes
                                  an input schema leaves the auditor plan blocked until the shared cases follow.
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
ROOT = next(p for p in PLAN.parents if (p / "compliance_mcp").is_dir())  # plans/<plan> or plans/archive/<plan>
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
        fail(f"{target.relative_to(ROOT)} is not an exact copy of the file in plans/archive/regaudit/acceptance/")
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
             lambda: run("plans/archive/regaudit/tools/measure.py", "check", "--stage", "final"),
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
                        "as plans/archive/regaudit/reference/owner-decisions.md says.")
    if not bad:
        print(f"ok   {key}: no repeated cite in a requirement; S-1 and S-3 are stated")
    return 1 if bad else 0


NUMBER_WORDS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
                                              "fifteen sixteen seventeen eighteen nineteen twenty".split())}
# A phrase that counts the whole suite. A count of a part ("ten regimes failed the audit") does not use one of these.
SUITE_COUNT = re.compile(r"\b(\d{1,3}|" + "|".join(NUMBER_WORDS) + r")\s+(?:deterministic-evaluator\s+)?"
                         r"(domain agents|domain regimes|evaluator-backed agents|regime agents)\b", re.I)
YEAR = re.compile(r"\b(19|20)\d\d\b")


def domain_regimes() -> int:
    return sum(1 for p in (ROOT / "compliance_mcp").glob("*/regime.yaml") if p.parent.name != "auditor")


def check_counts() -> int:
    n, bad = domain_regimes(), 0
    files = [ROOT / "README.md", ROOT / "specs" / "README.md", *sorted((ROOT / "docs").rglob("*.md"))]
    for path in (f for f in files if f.is_file()):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for m in SUITE_COUNT.finditer(line):
                said = int(m.group(1)) if m.group(1).isdigit() else NUMBER_WORDS[m.group(1).lower()]
                if said != n and not YEAR.search(line):
                    bad += fail(f"{path.relative_to(ROOT)}:{number}: says {m.group(0)!r}; the suite has {n} domain regimes. "
                                "Correct the count, or give the year of the measurement on the line.")
    head = "\n".join((ROOT / "README.md").read_text(encoding="utf-8").splitlines()[:8])
    if not re.search(rf"\b{n}\b", head):
        bad += fail(f"README.md: the first lines do not give the number of domain regimes ({n}).")
    if not bad:
        print(f"ok   counts: {n} domain regimes and the auditor; README.md and the documents agree")
    return 1 if bad else 0


def check_memory_sweep() -> int:
    record = PLAN / "records" / "memory-sweep.md"
    if not record.is_file():
        return fail(f"no record of the memory sweep at {record.relative_to(ROOT)}")
    text, bad = record.read_text(encoding="utf-8"), 0
    if not re.search(r"^Swept: \d{4}-\d\d-\d\d\b", text, re.M):
        bad += fail("the record has no line 'Swept: YYYY-MM-DD'")
    for path in sorted((ROOT / "memory").glob("*.md")):
        if path.name in ("README.md", "AGENTS.md"):
            continue
        if not re.search(rf"^.*{re.escape(path.name)}.*\b(kept|corrected|retired)\b", text, re.M | re.I):
            bad += fail(f"memory/{path.name} is not in the record with its outcome (kept, corrected or retired)")
    if not bad:
        print("ok   memory sweep: each memory file has an outcome")
    return 1 if bad else 0


SAMPLE_FILES = ("sample_loan.json", "tests/fixtures/loan_every_regime_fails.json")


def check_sample_cases() -> int:
    import importlib
    import json
    sys.path[:0] = [str(ROOT), str(ROOT / "tests")]
    bad, checked = 0, 0
    cases = [(name, key[: -len("_case")], case) for name in SAMPLE_FILES
             for key, case in json.loads((ROOT / name).read_text(encoding="utf-8")).items() if key.endswith("_case")]
    cases.append(("sample_ybs_case.json", "ybs", json.loads((ROOT / "sample_ybs_case.json").read_text(encoding="utf-8"))))
    for name, key, case in cases:
        evaluate = getattr(importlib.import_module(f"compliance_mcp.{key}"), f"evaluate_{key}")
        try:
            evaluate(case)
            checked += 1
        except Exception as error:  # the evaluator names the field that the schema rejects
            bad += fail(f"{name}: {key}_case: {str(error)[:300]}")
    if not bad:
        print(f"ok   sample cases: {checked} regime cases pass the input schemas of their evaluators")
    return 1 if bad else 0


def main(argv: list[str]) -> int:
    if len(argv) == 2 and argv[0] == "check-conventions":
        return check_conventions(argv[1])
    commands = {"install": install, "check-install": check_install, "check-versions": check_versions, "suite": suite, "verify": verify,
                "check-counts": check_counts, "check-memory-sweep": check_memory_sweep,
                "check-sample-cases": check_sample_cases}
    if len(argv) == 2 and argv[0] == "check-markers" and argv[1].isdigit():
        return check_markers(int(argv[1]))
    if len(argv) != 1 or argv[0] not in commands:
        print(__doc__)
        return 2
    return commands[argv[0]]()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
