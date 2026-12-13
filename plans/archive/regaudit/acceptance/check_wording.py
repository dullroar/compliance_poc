#!/usr/bin/env python3
"""Check the wording of a regime against the tight forms: the rule messages of the evaluator and the template catalog.

Run me when: you changed a rule message of an evaluator or an entry of a template catalog file.

The contract is in plans/archive/regaudit/reference/formats.md, parts F1 and F2 (after the plan is archived: plans/archive/regaudit/).
The rule is: point to the regulation, do not explain it. A message says what the record shows. The catalog says what to get and why.

Messages (F1). The script runs the evaluator tests of the regime and reads the message of each rule result that they make:
  - a message has at most 25 words, and does not have the words "must" or "shall";
  - a message has no citation (code prints the citation of the requirement);
  - a rule does not give one message for a finding outcome and for another outcome.

Catalog (F2), compliance_common/templates/catalog/<key>.yaml:
  - rule entry: `requirement` at most 25 words, `action` at most 14 words, `who` from the fixed list, `cite` with no repeat, no `refer` key;
  - field entry: `label` at most 6 words, `why` at most 14 words and a reason (not an instruction), `source` from the fixed list.

Marker: `narrative_contract: 2` in compliance_mcp/<key>/regime.yaml says that the regime follows the forms. `--marker` requires it.

Commands:
  check_wording.py KEY ...            check the named regimes
  check_wording.py --all              check each registered regime
  check_wording.py --all --marker     also require the marker 2 for each regime (the closing check of the plan)
  check_wording.py --report KEY       print the counts and each finding, and exit with 0 (to measure before a change)
  check_wording.py KEY --messages     the rule messages only (the gate of an evaluator step)
  check_wording.py KEY --catalog      the template catalog only

What this script does not prove: that a message is true, or that a reason is the right reason. A person reads them.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent
if not (ROOT / "compliance_mcp").is_dir():            # run from the plan folder, before the install step copies it to scripts/
    ROOT = Path(__file__).resolve().parents[3]

MESSAGE_WORDS, REQUIREMENT_WORDS, ACTION_WORDS, LABEL_WORDS, WHY_WORDS = 25, 25, 14, 6, 14
FINDING_OUTCOMES = {"not_satisfied", "unable_to_determine", "review_required", "not_eligible"}
WHO = ("loan officer", "loan operations", "credit analyst", "closing staff", "underwriting", "credit operations", "compliance reviewer")
SOURCES = ("customer", "loan file", "closing file", "appraisal", "credit report", "other institution", "institution records")
ROUTES = ("customer", "refer")
MODAL = re.compile(r"\b(must|shall)\b", re.IGNORECASE)
# A citation in a message: "12 CFR", "15 U.S.C.", a section sign, or a section number with a paragraph, for example 1003.4(a).
CITATION = re.compile(r"\b\d+\s+(?:CFR|U\.S\.C\.)|§|\b\d{3,4}\.\d+[a-z]?\(", re.IGNORECASE)
INSTRUCTION = re.compile(r"^(the\s+)?(loan officer|loan operations|credit analyst|closing staff|underwriting|credit operations|"
                         r"compliance|a reviewer|reviewer)\b.*\bmust\b|\bmust record\b", re.IGNORECASE)

# Wraps compliance_common.decision.rule before a test module imports an evaluator, so each rule result is written with its message.
BOOTSTRAP = r'''
import json, os, sys, unittest
import compliance_common.decision as decision
_rule = decision.rule
def rule(rule_id, outcome, basis, message, **extra):
    with open(os.environ["WORDING_TRACE"], "a", encoding="utf-8") as trace:
        trace.write(json.dumps({"rule_id": rule_id, "outcome": outcome, "message": message}) + "\n")
    return _rule(rule_id, outcome, basis, message, **extra)
decision.rule = rule
unittest.main(module=None, argv=["unittest", *sys.argv[1:]])
'''


def words(text: Any) -> int:
    return len(str(text).split())


def regime(key: str) -> dict[str, Any]:
    path = ROOT / "compliance_mcp" / key / "regime.yaml"
    if not path.is_file():
        raise SystemExit(f"check_wording: {key} is not a registered regime (no {path.relative_to(ROOT)})")
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def keys() -> list[str]:
    return sorted(p.parent.name for p in (ROOT / "compliance_mcp").glob("*/regime.yaml"))


def test_modules(key: str) -> list[str]:
    spec = ROOT / "specs" / "regimes" / f"{key}.md"
    if spec.is_file():
        text = spec.read_text(encoding="utf-8")
        if text.startswith("---"):
            meta = yaml.safe_load(text.split("---", 2)[1]) or {}
            if meta.get("tests"):
                return [str(m) for m in meta["tests"]]
    return [f"tests.test_{key}_evaluator"] if (ROOT / "tests" / f"test_{key}_evaluator.py").is_file() else []


def produced(key: str, prefix: str) -> tuple[list[dict[str, str]], list[str]]:
    """The rule results (rule ID, outcome, message) that the evaluator tests of the regime make."""
    modules = test_modules(key)
    if not modules:
        return [], [f"no evaluator test module (expected tests/test_{key}_evaluator.py)"]
    with tempfile.TemporaryDirectory() as folder:
        trace = Path(folder) / "wording.jsonl"
        env = {k: v for k, v in os.environ.items() if not k.startswith("RUN_LIVE_")}
        env["WORDING_TRACE"] = str(trace)
        env["PYTHONPATH"] = os.pathsep.join([str(ROOT), str(ROOT / "tests"), env.get("PYTHONPATH", "")]).rstrip(os.pathsep)
        run = subprocess.run([sys.executable, "-c", BOOTSTRAP, *modules], cwd=ROOT, env=env, capture_output=True, text=True)
        if run.returncode != 0:
            return [], [f"the tests failed: {' '.join(modules)}\n{run.stderr[-1500:]}"]
        if not trace.is_file():
            return [], ["the tests made no rule result"]
        rows = [json.loads(line) for line in trace.read_text(encoding="utf-8").splitlines() if line.strip()]
    return [r for r in rows if str(r["rule_id"]).startswith(prefix + "-")], []


def check_messages(key: str, prefix: str) -> list[str]:
    rows, problems = produced(key, prefix)
    if problems:
        return problems
    out: list[str] = []
    seen: set[tuple[str, str]] = set()
    by_rule: dict[str, dict[str, set[str]]] = {}
    for row in rows:
        rule_id, outcome, message = row["rule_id"], row["outcome"], str(row["message"]).strip()
        by_rule.setdefault(rule_id, {"finding": set(), "other": set()})["finding" if outcome in FINDING_OUTCOMES else "other"].add(message)
        if (rule_id, message) in seen:
            continue
        seen.add((rule_id, message))
        where = f"message of {rule_id} ({outcome}): {message!r}"
        if words(message) > MESSAGE_WORDS:
            out.append(f"{where}: {words(message)} words, the limit is {MESSAGE_WORDS}")
        if MODAL.search(message):
            out.append(f"{where}: it has 'must' or 'shall'; say what the record shows, not the requirement")
        if CITATION.search(message):
            out.append(f"{where}: it has a citation; code prints the citation of the requirement")
    for rule_id, found in sorted(by_rule.items()):
        same = sorted(found["finding"] & found["other"])
        if same:
            out.append(f"{rule_id}: one message for a finding outcome and for another outcome: {same[0]!r}")
    return out


def check_catalog(key: str) -> list[str]:
    path = ROOT / "compliance_common" / "templates" / "catalog" / f"{key}.yaml"
    if not path.is_file():
        return [f"{path.relative_to(ROOT)} does not exist"]
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    out: list[str] = []
    for entry in data.get("rules") or []:
        where = f"catalog rule {entry.get('match')}"
        for name, limit in (("requirement", REQUIREMENT_WORDS), ("action", ACTION_WORDS)):
            if words(entry.get(name, "")) > limit:
                out.append(f"{where}: {name} has {words(entry.get(name, ''))} words, the limit is {limit}")
        if entry.get("who") not in WHO:
            out.append(f"{where}: who is {entry.get('who')!r}, not one of {', '.join(WHO)}")
        cites = [c.strip() for c in str(entry.get("cite", "")).split(";")]
        repeated = sorted({c for c in cites if cites.count(c) > 1})
        if repeated:
            out.append(f"{where}: cite repeats {', '.join(repeated)}")
        if "refer" in entry:
            out.append(f"{where}: the key refer is retired; the loan-officer sheet uses action")
    for entry in data.get("fields") or []:
        where = f"catalog field {entry.get('match')}"
        if words(entry.get("label", "")) > LABEL_WORDS:
            out.append(f"{where}: label has {words(entry.get('label', ''))} words, the limit is {LABEL_WORDS}")
        why = str(entry.get("why", ""))
        if words(why) > WHY_WORDS:
            out.append(f"{where}: why has {words(why)} words, the limit is {WHY_WORDS}")
        if INSTRUCTION.search(why):
            out.append(f"{where}: why is an instruction ({why!r}); give the reason: what the fact decides")
        if entry.get("source") not in SOURCES:
            out.append(f"{where}: source is {entry.get('source')!r}, not one of {', '.join(SOURCES)}")
        if entry.get("route") not in ROUTES:
            out.append(f"{where}: route is {entry.get('route')!r}")
    return out


def check(key: str, marker: bool = False, parts: tuple[str, ...] = ("messages", "catalog")) -> list[str]:
    meta = regime(key)
    out = (check_messages(key, str(meta.get("prefix", ""))) if "messages" in parts else []) + (check_catalog(key) if "catalog" in parts else [])
    if marker and meta.get("narrative_contract") != 2:
        out.append(f"compliance_mcp/{key}/regime.yaml: narrative_contract is {meta.get('narrative_contract')!r}, the closing check needs 2")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("keys", nargs="*")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--marker", action="store_true")
    parser.add_argument("--report", action="store_true")
    parser.add_argument("--messages", action="store_true", help="check the rule messages only")
    parser.add_argument("--catalog", action="store_true", help="check the template catalog only")
    args = parser.parse_args(argv)
    wanted = keys() if args.all else args.keys
    if not wanted:
        parser.error("give a regime key or --all")
    failed = 0
    for key in wanted:
        parts = tuple(p for p in ("messages", "catalog") if getattr(args, p)) or ("messages", "catalog")
        found = check(key, args.marker, parts)
        for line in found:
            print(f"{'note' if args.report else 'FAIL'} {key}: {line}", file=sys.stdout if args.report else sys.stderr)
        if found:
            failed += 1
            print(f"{'note' if args.report else 'FAIL'} {key}: {len(found)} wording findings")
        else:
            print(f"ok   {key}: the messages and the catalog follow the tight forms")
    return 0 if args.report or not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
