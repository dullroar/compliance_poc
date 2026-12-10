#!/usr/bin/env python3
"""Deterministic tool of plan reg-driven-regimes: environment, protected files, pinned sources, combined checks.

Run me from the repository root. No step of the plan may change this file.

  plan_tool.py pin-dependencies     set the patched versions of mcp and anyio in the requirement files and in the version test
  plan_tool.py check-pins           those files hold the patched versions (no package is necessary for this check)
  plan_tool.py check-env            the Python that runs me has the packages with the pinned versions, and the LangGraph engine is there
  plan_tool.py install              copy the two checkers and the protected tests to their places, and update the script index
  plan_tool.py check-install        those files are exact copies of the files in this plan
  plan_tool.py fetch-sources        OPERATOR, needs the network: fetch the regulation text of the new regimes and pin it
  plan_tool.py check-sources        each pinned source file is there and has the recorded sha256 (no network)
  plan_tool.py check-ybs-source     the regulatory source of the YBS pack is the fetched text, not a summary
  plan_tool.py check-group GROUP    GROUP is existing, new or all: each regime has a good specification and a full trace
  plan_tool.py check-registry       each regime is in agents.yaml and has a prompt and a template catalog file
  plan_tool.py suite                the full offline test suite (no live provider, LangGraph tests required)
  plan_tool.py suite --except NAME...  the same suite without the tests whose ID ends with a NAME (orchestrator: a check
                                    that moves to a later step; that step runs the full suite again)
  plan_tool.py verify               check-install, check-sources, check-group all, the traceability file, the registry, then suite
"""
from __future__ import annotations

import filecmp
import hashlib
import os
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

import yaml

PLAN = Path(__file__).resolve().parent.parent
ROOT = PLAN.parent.parent
REGIMES = PLAN / "reference" / "regimes.yaml"
FETCHED = PLAN / "reference" / "fetched-sources.yaml"
COPIES = [(PLAN / "acceptance" / "check_regime_spec.py", ROOT / "scripts" / "check_regime_spec.py"),
          (PLAN / "acceptance" / "trace_spec.py", ROOT / "scripts" / "trace_spec.py"),
          (PLAN / "acceptance" / "test_regime_method.py", ROOT / "tests" / "test_regime_method.py")]
GRAPH_TESTS = ("test_graph_engine.py", "test_graph_resume.py", "test_graph_cli.py", "test_graph_delivery.py")
BASE_MODULES = ("a2a", "mcp", "anthropic", "openai", "yaml", "jsonschema", "httpx", "dotenv", "langgraph")
# The security alerts of 2026-12-09 (reference/dependency-alerts.md): package -> (version with the alerts, first patched version).
PATCHED = {"mcp": ("2.0.0", "2.2.0"), "mcp-types": ("2.0.0", "2.2.0"), "anyio": ("4.13.0", "4.14.2")}
PIN_FILES = {"requirements.txt": ("mcp", "anyio"), "requirements-mcp.lock": ("mcp", "mcp-types", "anyio")}
VERSION_TEST = "tests/test_mcp_dependency_compat.py"
SWITCHES = ("LANGSMITH_TRACING", "LANGSMITH_TRACING_V2", "LANGCHAIN_TRACING_V2", "LANGCHAIN_TRACING")


def fail(message: str) -> int:
    print(f"FAIL {message}", file=sys.stderr)
    return 1


def regimes() -> dict:
    return yaml.safe_load(REGIMES.read_text(encoding="utf-8"))


def group_keys(group: str) -> list[str]:
    data = regimes()
    return {"existing": list(data["existing"]), "new": list(data["new"]), "all": list(data["existing"]) + list(data["new"])}[group]


def offline_env() -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("RUN_LIVE_") and k not in SWITCHES}
    env["COMPLIANCE_REQUIRE_LANGGRAPH"] = "1"
    return env


def run(*command: str) -> int:
    return subprocess.run([sys.executable, *command], cwd=ROOT, env=offline_env()).returncode


def pin_edits() -> list[tuple[str, str, str]]:
    """Each change of a pin: (file, text with the old version, text with the patched version)."""
    edits = [(name, f"{package}=={PATCHED[package][0]}\n", f"{package}=={PATCHED[package][1]}\n")
             for name, packages in PIN_FILES.items() for package in packages]
    edits += [(VERSION_TEST, f'version("{package}"), "{PATCHED[package][0]}"', f'version("{package}"), "{PATCHED[package][1]}"')
              for package in ("mcp", "anyio")]
    return edits


def pin_dependencies() -> int:
    for name, old, new in pin_edits():
        path = ROOT / name
        text = path.read_text(encoding="utf-8")
        if new in text and old not in text:
            continue
        if text.count(old) != 1:
            return fail(f"{name}: expected one time the text {old.strip()!r}. Nothing more was changed.")
        path.write_text(text.replace(old, new), encoding="utf-8")
        print(f"changed {name}: {old.strip()} -> {new.strip()}")
    return check_pins()


def check_pins() -> int:
    wrong = [f"{name} does not have {new.strip()!r}" for name, old, new in pin_edits()
             if new not in (ROOT / name).read_text(encoding="utf-8") or old in (ROOT / name).read_text(encoding="utf-8")]
    for problem in wrong:
        print(f"FAIL {problem}", file=sys.stderr)
    if not wrong:
        print("ok   the requirement files and the version test hold mcp 2.2.0 and anyio 4.14.2")
    return 1 if wrong else 0


def check_env() -> int:
    missing = []
    for name in BASE_MODULES:
        try:
            __import__(name)
        except ImportError:
            missing.append(name)
    if missing:
        return fail(f"the Python at {sys.executable} lacks: {', '.join(missing)}. See 'Launch (operator)' in goal.md.")
    from importlib.metadata import version
    stale = [f"{package} {version(package)} (the requirement files pin {PATCHED[package][1]})"
             for package in ("mcp", "anyio") if version(package) != PATCHED[package][1]]
    if stale:
        return fail("the Python environment is older than the requirement files: " + ", ".join(stale)
                    + ". Run: python3 -m pip install -r requirements.txt -r requirements-langgraph.txt anthropic==0.109.1")
    if not (ROOT / "orchestrator" / "graph_engine.py").is_file():
        return fail("orchestrator/graph_engine.py does not exist. This plan follows plan langgraph-trial. "
                    "If the owner removed that engine, see decision 8 in reference/owner-decisions.md.")
    live = sorted(k for k in os.environ if k.startswith("RUN_LIVE_") or (k in SWITCHES and os.environ[k].lower() not in ("", "0", "false")))
    if live:
        return fail(f"unset these variables before the run: {', '.join(live)}")
    print("ok   environment")
    return 0


def install() -> int:
    for source, target in COPIES:
        shutil.copyfile(source, target)
        print(f"copied {target.relative_to(ROOT)}")
    return run("scripts/build_indexes.py")


def check_install() -> int:
    wrong = [str(target.relative_to(ROOT)) for source, target in COPIES if not target.is_file() or not filecmp.cmp(source, target, shallow=False)]
    if wrong:
        return fail("not an exact copy of the file in plans/reg-driven-regimes/acceptance/: " + ", ".join(wrong))
    for name in GRAPH_TESTS:
        for folder in (ROOT / "plans" / "langgraph-trial" / "acceptance", ROOT / "plans" / "archive" / "langgraph-trial" / "acceptance"):
            if (folder / name).is_file() and not ((ROOT / "tests" / name).is_file() and filecmp.cmp(folder / name, ROOT / "tests" / name, shallow=False)):
                wrong.append(f"tests/{name} (a protected test of plan langgraph-trial)")
    if wrong:
        return fail("a protected file was changed: " + ", ".join(wrong))
    if run("scripts/build_indexes.py", "--check") != 0:
        return fail("the generated indexes are not current")
    print(f"ok   {len(COPIES)} protected files are exact copies")
    return 0


def file_name(source: dict) -> str:
    if source["kind"] == "ecfr":
        return f"{source['title']}-cfr-{source['section'].replace('.', '-')}.xml"
    title, _, section = source["citation"].partition(" U.S.C. ")
    return f"{title}-usc-{section}.htm"


def wanted() -> list[tuple[str, dict, Path]]:
    """Each source that the plan pins: (regime key, source, file)."""
    data = regimes()
    rows = []
    for key, sources in list(data.get("extra_sources", {}).items()) + [(k, v["sources"]) for k, v in data["new"].items()]:
        for source in sources:
            rows.append((key, source, ROOT / "compliance_mcp" / key / "pack" / "sources" / file_name(source)))
    return rows


def fetch_sources() -> int:
    """Fetch each source, write it into the pack of its regime and record it. Write a first manifest for each new regime."""
    sys.path.insert(0, str(ROOT))
    import json
    from builders.sourcing import ECFR, LiveFetcher
    fetcher, today, dates = LiveFetcher(), date.today().isoformat(), {}
    titles = json.loads(fetcher._get(f"{ECFR}/titles.json"))["titles"]
    for title in titles:
        dates[title["number"]] = title["up_to_date_as_of"]
    records: dict[str, list[dict]] = {}
    for key, source, path in wanted():
        if source["kind"] == "ecfr":
            issue = dates[source["title"]]
            url = f"{ECFR}/full/{issue}/title-{source['title']}.xml?part={source['part']}&section={source['section']}"
        else:
            issue, url = "2024 edition of the United States Code", source["url"]
        raw = fetcher._get(url)
        number = source["citation"].split()[-1]
        if number.encode() not in raw:
            return fail(f"{source['id']}: the fetched text does not name {number}. Nothing more was written.")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        suffix = issue if source["kind"] == "ecfr" else "2024"
        records.setdefault(key, []).append({
            "id": f"{source['id']}-{suffix}", "type": "regulatory", "citation": source["citation"], "url": url,
            "retrieved_date": today, "issue_date": issue, "local_path": path.relative_to(ROOT).as_posix(),
            "sha256": hashlib.sha256(raw).hexdigest()})
        print(f"fetched {path.relative_to(ROOT)} ({len(raw)} bytes)")
    data = regimes()
    for key in data["new"]:
        manifest = ROOT / "compliance_mcp" / key / "pack" / "manifest.yaml"
        if manifest.is_file() and (yaml.safe_load(manifest.read_text(encoding="utf-8")) or {}).get("files"):
            return fail(f"{manifest.relative_to(ROOT)} has rule-pack files. The fetch does not change a pack that an evaluator uses.")
        body = {"id": key, "version": "0.1.0", "status": "draft_engineering_review", "git_revision": "uncommitted",
                "effective_date": today, "files": {}, "sources": records[key]}
        manifest.write_text(yaml.safe_dump(body, sort_keys=False, width=200), encoding="utf-8")
    text = ("# Written by plan_tool.py fetch-sources. The sources that the plan pinned, for each regime. Do not edit.\n"
            + yaml.safe_dump({"fetched_on": today, "regimes": records}, sort_keys=False, width=200))
    FETCHED.write_text(text, encoding="utf-8")
    print(f"ok   {sum(len(v) for v in records.values())} sources pinned for {len(records)} regimes")
    return 0


def check_sources() -> int:
    if not FETCHED.is_file():
        return fail(f"{FETCHED.relative_to(ROOT)} does not exist. The operator runs: python3 plans/reg-driven-regimes/tools/plan_tool.py fetch-sources")
    recorded = {r["local_path"]: r for rows in yaml.safe_load(FETCHED.read_text(encoding="utf-8"))["regimes"].values() for r in rows}
    problems = []
    for key, source, path in wanted():
        rel = path.relative_to(ROOT).as_posix()
        if rel not in recorded:
            problems.append(f"{rel}: not in the record of fetched sources")
        elif not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != recorded[rel]["sha256"]:
            problems.append(f"{rel}: the file is missing or does not have the recorded sha256")
    for problem in problems:
        print(f"FAIL {problem}", file=sys.stderr)
    if not problems:
        print(f"ok   {len(recorded)} pinned source files have the recorded sha256")
    return 1 if problems else 0


def check_ybs_source() -> int:
    manifest = yaml.safe_load((ROOT / "compliance_mcp" / "ybs" / "pack" / "manifest.yaml").read_text(encoding="utf-8"))
    sources = [s for s in manifest["sources"] if s.get("type") == "regulatory"]
    path = "compliance_mcp/ybs/pack/sources/12-cfr-614-4165.xml"
    good = [s for s in sources if s.get("local_path") == path
            and (ROOT / path).is_file() and hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == s.get("sha256")]
    if len(sources) != 1 or not good:
        return fail(f"the YBS pack must have one regulatory source, the file {path}, with its sha256")
    print("ok   the regulatory source of the YBS pack is the fetched text of 12 CFR 614.4165")
    return 0


def check_group(group: str) -> int:
    keys = group_keys(group)
    missing = [k for k in keys if not (ROOT / "specs" / "regimes" / f"{k}.md").is_file()]
    if missing:
        return fail("no specification in specs/regimes/ for: " + ", ".join(missing))
    return run("scripts/trace_spec.py", *keys)


def check_registry() -> int:
    """Each regime is in the agent registry and has a runtime prompt and a template catalog file."""
    agents = yaml.safe_load((ROOT / "agents.yaml").read_text(encoding="utf-8")).get("agents", {})
    problems = []
    for key in group_keys("all"):
        if key not in agents:
            problems.append(f"agents.yaml does not name the regime {key}")
        for path in (ROOT / "prompts" / f"{key}.md", ROOT / "compliance_common" / "templates" / "catalog" / f"{key}.yaml"):
            if not path.is_file():
                problems.append(f"{path.relative_to(ROOT)} does not exist")
    for problem in problems:
        print(f"FAIL {problem}", file=sys.stderr)
    if not problems:
        print(f"ok   {len(group_keys('all'))} regimes are in the registry, with a prompt and a template catalog file")
    return 1 if problems else 0


def suite() -> int:
    return run("-m", "unittest", "discover", "-s", "tests")


SUITE_EXCEPT = """
import sys, unittest
names = sys.argv[1:]
def flat(suite):
    for item in suite:
        yield from (flat(item) if isinstance(item, unittest.TestSuite) else [item])
tests = list(flat(unittest.defaultTestLoader.discover("tests")))
kept = [t for t in tests if not any(t.id().endswith(n) for n in names)]
left_out = sorted(t.id() for t in tests if t not in kept)
if len(left_out) != len(names):
    sys.exit(f"--except matched {len(left_out)} tests, expected {len(names)}: {left_out}")
print("left out (moved to a later step): " + ", ".join(left_out), file=sys.stderr)
result = unittest.TextTestRunner().run(unittest.TestSuite(kept))
sys.exit(0 if result.wasSuccessful() else 1)
"""


def suite_except(names: list[str]) -> int:
    return run("-c", SUITE_EXCEPT, *names)


def verify() -> int:
    steps = [check_pins, check_install, check_sources, lambda: check_group("all"),
             lambda: run("scripts/check_regime_spec.py", "--all", "--current"),
             lambda: run("scripts/trace_spec.py", "--matrix", "--check"), check_registry, suite]
    for step in steps:
        code = step()
        if code != 0:
            return code
    print("ok   plan reg-driven-regimes verified")
    return 0


def main() -> int:
    commands = {"pin-dependencies": pin_dependencies, "check-pins": check_pins, "check-env": check_env, "install": install, "check-install": check_install, "fetch-sources": fetch_sources,
                "check-sources": check_sources, "check-ybs-source": check_ybs_source, "check-registry": check_registry,
                "suite": suite, "verify": verify}
    args = sys.argv[1:]
    if len(args) >= 3 and args[:2] == ["suite", "--except"]:
        return suite_except(args[2:])
    if len(args) == 2 and args[0] == "check-group" and args[1] in ("existing", "new", "all"):
        return check_group(args[1])
    if len(args) != 1 or args[0] not in commands:
        print(__doc__, file=sys.stderr)
        return 2
    return commands[args[0]]()


if __name__ == "__main__":
    sys.exit(main())
