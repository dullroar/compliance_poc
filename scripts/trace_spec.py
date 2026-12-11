#!/usr/bin/env python3
"""Trace each requirement of a regime specification to the evaluator code, its tests and its response templates.

Run me when: you changed a regime specification, an evaluator, an evaluator test or a template catalog file.

The requirement ID in specs/regimes/<key>.md is the rule ID that the evaluator emits. This script runs the evaluator tests
of the regime with COMPLIANCE_RULE_TRACE set, so that each call of `compliance_common.decision.rule` is written to a file.
Then it compares what the tests produced with the specification.

Stage `spec` (the specification is new, the code is not changed yet):
  - each rule ID that the tests produce belongs to a requirement, or the issue file of the regime names it.
Stage `code` (the default):
  - each rule ID that the tests produce belongs to a requirement, with the basis and an outcome of that requirement;
  - each outcome of each requirement is produced by a test;
  - each rule ID text in the evaluator code belongs to a requirement;
  - each rule entry of the template catalog belongs to a requirement, has its basis and has its citations;
  - each requirement has a catalog entry;
  - pack/authorities.yaml is equal to the export of the specification.

Commands:
  trace_spec.py KEY ... [--stage spec|code] [--no-catalog]
  trace_spec.py --all
  trace_spec.py --matrix [--check]     write (or compare) docs/traceability.md for all regimes
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import re
import subprocess
import sys
import tempfile
from fnmatch import fnmatchcase
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_regime_spec as specs  # noqa: E402

CATALOG_BASIS = {"regulation": "regulatory", "institution policy": "institution_policy"}
MATRIX = ROOT / "docs" / "traceability.md"
MATRIX_HEAD = """---
gist: "Read me when: you want to see which requirement of a regime specification has which basis, citation and tested outcomes."
---

# Traceability of the regime specifications

This file is generated. Run `python3 scripts/trace_spec.py --matrix`. Do not edit it.

Each row is one requirement of `specs/regimes/<regime>.md`. "Tested outcomes" are the outcomes that the evaluator tests produced.

What this file proves: for the mark V, a script found the quote of each citation in the pinned regulation text. What it does not
prove: that the rule reads the regulation correctly. No lawyer reviewed these specifications. The mark P is a policy value of the
institution. The mark S is a value that was made up for the demonstration.
"""


def test_modules(key: str, meta: dict[str, Any], root: Path = ROOT) -> list[str]:
    if meta.get("tests"):
        return [str(m) for m in meta["tests"]]
    return [f"tests.test_{key}_evaluator"] if (root / "tests" / f"test_{key}_evaluator.py").is_file() else []


def produced(key: str, prefix: str, modules: list[str], root: Path = ROOT) -> tuple[list[dict[str, str]], list[str]]:
    """Run the evaluator tests and return the rule results that they made, with the prefix of this regime."""
    if not modules:
        return [], [f"no evaluator test module (expected tests/test_{key}_evaluator.py, or 'tests:' in the front matter)"]
    with tempfile.TemporaryDirectory() as folder:
        trace = Path(folder) / "rules.jsonl"
        env = {k: v for k, v in os.environ.items() if not k.startswith("RUN_LIVE_")}
        env["COMPLIANCE_RULE_TRACE"] = str(trace)
        run = subprocess.run([sys.executable, "-m", "unittest", *modules], cwd=root, env=env, capture_output=True, text=True)
        if run.returncode != 0:
            return [], [f"the tests failed: {' '.join(modules)}\n{run.stderr[-1500:]}"]
        if not trace.is_file():
            return [], ["the tests wrote no rule trace (does compliance_common.decision.rule obey COMPLIANCE_RULE_TRACE?)"]
        rows = [json.loads(line) for line in trace.read_text(encoding="utf-8").splitlines() if line.strip()]
    return [r for r in rows if str(r.get("rule_id", "")).startswith(prefix + "-")], []


def code_ids(key: str, prefix: str, root: Path = ROOT) -> dict[str, str]:
    """Each text in the evaluator code that has the form of a rule ID: {pattern: "file:line"}. An f-string part becomes '*'."""
    found: dict[str, str] = {}
    shape = re.compile(rf"^{re.escape(prefix)}(-(?:[A-Z0-9]+|\*))+$")
    for path in sorted((root / "compliance_mcp" / key).glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        inside: set[int] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.JoinedStr):
                inside.update(id(v) for v in node.values)
                text = "".join(v.value if isinstance(v, ast.Constant) else "*" for v in node.values)
            elif isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in inside:
                text = node.value
            else:
                continue
            text = re.sub(r"\*+", "*", text)
            if shape.fullmatch(text):
                found.setdefault(text, f"{path.relative_to(root)}:{node.lineno}")
    return found


def covers(requirement: str, pattern: str) -> bool:
    """True if each rule ID of `pattern` (which can have '*' parts) belongs to `requirement`."""
    return requirement == pattern or fnmatchcase(pattern.replace("*", "X"), requirement)


def overlap(a: str, b: str) -> bool:
    """True if one rule ID or more can match the two patterns."""
    done: dict[tuple[int, int], bool] = {}

    def step(i: int, j: int) -> bool:
        if (i, j) not in done:
            if i == len(a) and j == len(b):
                result = True
            elif i < len(a) and a[i] == "*":
                result = step(i + 1, j) or (j < len(b) and step(i, j + 1))
            elif j < len(b) and b[j] == "*":
                result = step(i, j + 1) or (i < len(a) and step(i + 1, j))
            else:
                result = i < len(a) and j < len(b) and a[i] == b[j] and step(i + 1, j + 1)
            done[(i, j)] = result
        return done[(i, j)]

    return step(0, 0)


def catalog_rules(key: str, root: Path = ROOT) -> list[dict[str, Any]]:
    path = root / "compliance_common" / "templates" / "catalog" / f"{key}.yaml"
    if not path.is_file():
        return []
    return (yaml.safe_load(path.read_text(encoding="utf-8")) or {}).get("rules", []) or []


def trace(key: str, stage: str = "code", catalog: bool = True, root: Path = ROOT) -> tuple[list[str], dict[str, set[str]]]:
    """Return (broken rules, {requirement: outcomes that the tests produced})."""
    errors = [f"specification: {e}" for e in specs.check(key, root)]
    if errors:
        return errors, {}
    spec = specs.parse(key, root)
    requirements, prefix = spec["requirements"], spec["meta"]["prefix"]
    ids = list(requirements)
    rows, run_errors = produced(key, prefix, test_modules(key, spec["meta"], root), root)
    errors += run_errors
    seen: dict[str, set[str]] = {i: set() for i in ids}
    issue_file = root / "specs" / "regimes" / "issues" / f"{key}.md"
    issues = issue_file.read_text(encoding="utf-8") if issue_file.is_file() else ""
    unknown: set[str] = set()
    for row in rows:
        owner = specs.select(row["rule_id"], ids)
        if owner is None:
            unknown.add(row["rule_id"])
            continue
        seen[owner].add(row["outcome"])
        if stage == "code" and row["basis"] != requirements[owner]["basis"]:
            errors.append(f"{row['rule_id']}: the code gives basis {row['basis']}, the specification gives {requirements[owner]['basis']}")
        if stage == "code" and row["outcome"] not in requirements[owner]["outcomes"]:
            errors.append(f"{row['rule_id']}: the code gives outcome {row['outcome']}, which {owner} does not list")
    for rule_id in sorted(unknown):
        if stage == "spec" and re.search(rf"(?<![A-Z0-9-]){re.escape(rule_id)}(?![A-Z0-9-])", issues):
            continue
        errors.append(f"{rule_id}: the tests produce this rule ID, and no requirement has it"
                      + (f" (add a requirement, or name the ID in {issue_file.relative_to(root)})" if stage == "spec" else ""))
    if stage == "spec":
        return sorted(set(errors)), seen
    for rid in ids:
        for outcome in requirements[rid]["outcomes"]:
            if outcome not in seen[rid]:
                errors.append(f"{rid}: no test produces the outcome {outcome}")
    for pattern, where in code_ids(key, prefix, root).items():
        if not any(overlap(i, pattern) for i in ids):
            errors.append(f"{pattern} ({where}): the code has this rule ID, and no requirement has it")
    if catalog:
        entries = catalog_rules(key, root)
        if not entries:
            errors.append(f"compliance_common/templates/catalog/{key}.yaml has no rule entry")
        for entry in entries:
            match = str(entry.get("match"))
            owners = [i for i in ids if covers(i, match)]
            if not owners:
                errors.append(f"catalog entry {match}: no requirement has it")
                continue
            owner = min(owners, key=lambda i: (i != match, i.count("*"), -len(i)))
            if CATALOG_BASIS.get(str(entry.get("basis"))) != requirements[owner]["basis"]:
                errors.append(f"catalog entry {match}: basis '{entry.get('basis')}' is not the basis of {owner}")
            cite = "; ".join(a["cite"] for a in requirements[owner]["authority"])
            if str(entry.get("cite")) != cite:
                errors.append(f"catalog entry {match}: 'cite' must be '{cite}' (the citations of {owner})")
        for rid in ids:
            if not any(overlap(rid, str(e.get("match"))) for e in entries):
                errors.append(f"{rid}: the template catalog has no entry for this requirement")
    path = specs.export_path(key, root)
    if not path.is_file() or path.read_text(encoding="utf-8") != specs.export_text(key, root):
        errors.append(f"{path.relative_to(root)} is not equal to the export of the specification")
    return sorted(set(errors)), seen


def matrix_text(root: Path = ROOT) -> tuple[str, list[str]]:
    lines, errors = [MATRIX_HEAD], []
    for key in specs.regime_keys(root):
        found, seen = trace(key, root=root)
        errors += [f"{key}: {e}" for e in found]
        if found:
            continue
        spec = specs.parse(key, root)
        lines.append(f"\n## {spec['meta']['title']} (`{key}`, revision {spec['meta']['revision']})\n")
        lines.append("| Requirement | Basis | Mark | Citations | Tested outcomes | Loan origination IDs |")
        lines.append("| --- | --- | --- | --- | --- | --- |")
        for rid, data in spec["requirements"].items():
            cites = "; ".join(a["cite"] for a in data["authority"])
            los = ", ".join(str(i) for i in data.get("los", []) or [])
            lines.append(f"| `{rid}` | {data['basis']} | {data['mark']} | {cites} | {', '.join(sorted(seen[rid]))} | {los} |")
    return "\n".join(lines) + "\n", errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("keys", nargs="*")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--stage", choices=["spec", "code"], default="code")
    parser.add_argument("--no-catalog", action="store_true", help="do not compare the template catalog (the catalog is a later step)")
    parser.add_argument("--matrix", action="store_true", help="write docs/traceability.md")
    parser.add_argument("--check", action="store_true", help="with --matrix: compare the file, do not write it")
    args = parser.parse_args(argv)
    if args.matrix:
        text, errors = matrix_text()
        for error in errors:
            print(f"FAIL {error}")
        if errors:
            return 1
        if args.check:
            if not MATRIX.is_file() or MATRIX.read_text(encoding="utf-8") != text:
                print("FAIL docs/traceability.md is not current (run: python3 scripts/trace_spec.py --matrix)")
                return 1
            print("ok   docs/traceability.md is current")
            return 0
        MATRIX.write_text(text, encoding="utf-8")
        print("ok   docs/traceability.md written")
        return 0
    keys = specs.regime_keys() if args.all else args.keys
    if not keys:
        parser.error("give one regime key or more, --all or --matrix")
    failed = False
    for key in keys:
        errors, seen = trace(key, args.stage, not args.no_catalog)
        for error in errors:
            print(f"FAIL {key}: {error}")
        if not errors:
            print(f"ok   {key}: {len(seen)} requirements traced (stage {args.stage})")
        failed = failed or bool(errors)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
