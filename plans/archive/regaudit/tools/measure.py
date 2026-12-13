#!/usr/bin/env python3
"""Measure the printed size of each regime result and the size of each model request, against plans/archive/regaudit/reference/formats.md.

Run me when: you changed a response template, the runner, a catalog or a rule message, or a gate of plan regaudit calls me.

  measure.py report                    print the table for both shared loans (exit 0)
  measure.py check --stage opening     the structure of F3, F4 and F5, and the request bound of F6 (the gate of the opening steps)
  measure.py check --stage final       also the word limits of F3 and F4 and the one-page rule (the gate of the closing steps)
  measure.py record FILE               write the table as JSON (a baseline, or the final numbers)
  options: --part findings|sheet|narrative|requests   check one part only (the gate of one opening step)
           --no-requests               do not measure the model requests (faster; not for a gate)

No model call and no network. The words come from a run of each regime with a backend that answers with no text, so code writes the
narrative. The request sizes come from the scripted provider clients of the tests (Anthropic and OpenAI wire formats).

It reads one interface of the product (formats.md, part F7):
  compliance_common.templates.report.regime_view(key, result) ->
      {"heading": str, "narrative": str, "findings": [str], "finding_count": int, "sheet": [str], "over_page": bool}
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

PLAN = Path(__file__).resolve().parent.parent
ROOT = next(p for p in PLAN.parents if (p / "compliance_mcp").is_dir())  # plans/<plan> or plans/archive/<plan>
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

LOANS = {"sample": ROOT / "sample_loan.json", "every-regime-fails": ROOT / "tests" / "fixtures" / "loan_every_regime_fails.json"}
NARRATIVE_WORDS, LINE_WORDS, SHEET_LINE_WORDS, SHEET_WORDS = 80, 60, 30, 250
FINDING_WORDS_SMALL, SMALL, FINDING_WORDS = 420, 12, 900
PAGE_WORDS = 500                     # sample loan: sheet + narrative + finding lines of one regime
REQUEST_BYTES = 60_000
OLD_LABELS = re.compile(r"\b(Requirement|Condition|Basis|Effect):")
SHEET_FORM = re.compile(r"(\*\*[^*]+\*\*|Get:|Do:|With others:|- .+)$")
LINE_FORM = re.compile(r"- (\*\*[A-Z][A-Z0-9-]+\*\*|Unable to determine, \d+ rules:|\*\*[^*]+\*\*)")   # a rule, the group line, or a register section


def words(text: str) -> int:
    return len(str(text).split())


class NoText:
    """A backend that calls the tool when the runner asks and answers with no text: code then writes the narrative."""
    provider, model = "none", "none"

    def complete_with_tool(self, system, messages, spec, execute, calls, schema=None, **_):
        calls.append({"name": spec["name"], "arguments": {}, "result": execute(spec["name"], {})})
        return ""

    def __getattr__(self, name):
        if name.startswith("complete"):
            return lambda *args, **kwargs: ""
        raise AttributeError(name)


def run(loan: dict) -> dict:
    """The result of each role for one loan, in the order of the registry."""
    from agents.runner import run_agent
    from compliance_common import regimes
    from live_parity_common import parts
    from orchestrator import batch
    results = {}
    for key in [k for k in regimes.keys() if k != "auditor"]:
        results[key] = run_agent(key, loan, NoText(), tool_target=parts(key)[0], options={"tool_mode": "seeded"})
    results["auditor"] = run_agent("auditor", batch.auditor_input(loan, results), NoText(), tool_target=parts("auditor")[0], options={"tool_mode": "seeded"})
    return batch._as_text_or_parsed(results)


def request_sizes(loan: dict) -> dict[str, int]:
    """The largest request of each role, over both provider wire formats and both tool modes."""
    from live_parity_common import PHASES, ScriptedProvider, run_registry
    from orchestrator.config import load_agents
    largest: dict[str, int] = {}
    for provider in ("anthropic", "openai"):
        for phase in PHASES:
            script = ScriptedProvider(provider=provider)
            run_registry(script.backend(), phase, payload=loan, config=load_agents())
            for request in script.requests:
                largest[request["role"]] = max(largest.get(request["role"], 0), request["bytes"])
    return largest


def measure(requests: bool = True) -> dict:
    from compliance_common.templates import report
    table: dict = {}
    for name, path in LOANS.items():
        loan = json.loads(path.read_text(encoding="utf-8"))
        rows = {}
        for key, result in run(loan).items():
            if not isinstance(result, dict):
                rows[key] = {"error": "no result object"}
                continue
            view = report.regime_view(key, result)
            rows[key] = {"findings": view["finding_count"], "lines": len(view["findings"]), "finding_words": sum(map(words, view["findings"])),
                         "longest_line": max(map(words, view["findings"]), default=0), "narrative_words": words(view["narrative"]),
                         "sheet_words": sum(map(words, view["sheet"])), "longest_sheet_line": max(map(words, view["sheet"]), default=0),
                         "over_page": bool(view["over_page"]), "old_labels": sum(bool(OLD_LABELS.search(line)) for line in view["findings"]),
                         "bad_lines": sum(not LINE_FORM.match(line) for line in view["findings"]),
                         "bad_sheet_lines": sum(not SHEET_FORM.match(line.strip()) for line in view["sheet"] if line.strip())}
        table[name] = {"regimes": rows, "requests": request_sizes(loan) if requests else {}}
    return table


def problems(table: dict, stage: str, part: str | None = None) -> list[str]:
    from compliance_common import regimes
    marker = {r.key: getattr(r, "narrative_contract", 1) for r in regimes.load()}
    out: list[tuple[str, str]] = []
    for loan, data in table.items():
        for key, row in data["regimes"].items():
            where = f"{loan}/{key}"
            if "error" in row:
                out.append(("findings", f"{where}: {row['error']}"))
                continue
            if row["old_labels"] or row["bad_lines"]:
                out.append(("findings", f"{where}: {row['old_labels']} finding lines have a label of the old paragraph, {row['bad_lines']} do not have the line form of F3"))
            if row["bad_sheet_lines"]:
                out.append(("sheet", f"{where}: {row['bad_sheet_lines']} lines of the sheet do not have the form of F4"))
            if row["narrative_words"] > NARRATIVE_WORDS:
                out.append(("narrative", f"{where}: the code-written narrative has {row['narrative_words']} words (limit {NARRATIVE_WORDS})"))
            limit = FINDING_WORDS_SMALL if row["findings"] <= SMALL else FINDING_WORDS
            over = row["finding_words"] > limit
            if over != row["over_page"]:
                out.append(("findings", f"{where}: over_page is {row['over_page']}, but the finding lines have {row['finding_words']} words (limit {limit})"))
            if stage == "final" or marker.get(key, 1) >= 2:
                if row["longest_line"] > LINE_WORDS:
                    out.append(("findings", f"{where}: a finding line has {row['longest_line']} words (limit {LINE_WORDS})"))
                if row["longest_sheet_line"] > SHEET_LINE_WORDS or row["sheet_words"] > SHEET_WORDS:
                    out.append(("sheet", f"{where}: the sheet has {row['sheet_words']} words and a line of {row['longest_sheet_line']} (limits {SHEET_WORDS} and {SHEET_LINE_WORDS})"))
            if stage == "final":
                if over:
                    out.append(("findings", f"{where}: the finding lines have {row['finding_words']} words (limit {limit} for {row['findings']} findings)"))
                page = row["sheet_words"] + row["narrative_words"] + row["finding_words"]
                if loan == "sample" and page > PAGE_WORDS:
                    out.append(("findings", f"{where}: the sheet, the narrative and the finding lines have {page} words together (one page is {PAGE_WORDS})"))
        for role, size in data["requests"].items():
            if size > REQUEST_BYTES:
                out.append(("requests", f"{loan}/{role}: the largest model request has {size} bytes (limit {REQUEST_BYTES})"))
    if stage == "final":
        out += [("findings", f"{key}: narrative_contract is {value}, not 2") for key, value in marker.items() if value != 2]
    return [text for tag, text in out if part in (None, tag)]


def show(table: dict) -> None:
    for loan, data in table.items():
        print(f"\n{loan}\n{'regime':9}{'findings':>9}{'lines':>7}{'words':>7}{'longest':>9}{'narrative':>11}{'sheet':>7}{'page':>7}{'request':>9}")
        total = 0
        for key, row in data["regimes"].items():
            if "error" in row:
                print(f"{key:9}{row['error']}")
                continue
            page = row["sheet_words"] + row["narrative_words"] + row["finding_words"]
            total += page
            print(f"{key:9}{row['findings']:>9}{row['lines']:>7}{row['finding_words']:>7}{row['longest_line']:>9}{row['narrative_words']:>11}"
                  f"{row['sheet_words']:>7}{page:>7}{data['requests'].get(key, 0):>9}{'  over a page' if row['over_page'] else ''}")
        print(f"{'total':9}{'':>50}{total:>7}   (about {total / PAGE_WORDS:.1f} pages; the largest request: {max(data['requests'].values(), default=0)} bytes)")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("command", choices=["report", "check", "record"])
    parser.add_argument("file", nargs="?")
    parser.add_argument("--stage", choices=["opening", "final"], default="opening")
    parser.add_argument("--no-requests", action="store_true")
    parser.add_argument("--part", choices=["findings", "sheet", "narrative", "requests"])
    args = parser.parse_args(argv)
    table = measure(not args.no_requests and args.part in (None, "requests"))
    if args.command == "record":
        if not args.file:
            parser.error("record needs a file")
        Path(args.file).parent.mkdir(parents=True, exist_ok=True)
        Path(args.file).write_text(json.dumps(table, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        print(f"wrote {args.file}")
        return 0
    show(table)
    if args.command == "report":
        return 0
    found = problems(table, args.stage, args.part)
    for problem in found:
        print(f"FAIL {problem}", file=sys.stderr)
    print(f"{'ok  ' if not found else 'FAIL'} stage {args.stage}{', part ' + args.part if args.part else ''}: {len(found)} problems")
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(main())
