#!/usr/bin/env python3
"""Write the plan folder of each regime from plans/archive/regaudit/reference/regimes/<key>.yaml.

Run me when: an input file of a regime changed, before the series starts. After a regime plan started, change its step files by hand.

  make_regime_plans.py            write plans/archive/regaudit-<key>/ for each input file, and plans/archive/regaudit/series.tsv
  make_regime_plans.py KEY ...    write the named regimes only (series.tsv is written from all input files)
  make_regime_plans.py --check    exit 1 if a written file differs from what the input gives, or a step file has no input

Input file (YAML): key, title, verdict (pass | needs-work), counts {S1..S4}, summary, optional owner_questions
[{question, default (the answer that the plan builds), optional basis [..] and confidence (an answer that the plan author decided
from sources), optional effect}], optional sources [{id, citation, kind: ecfr_section|ecfr_appendix|url, title, part, section,
appendix, url, file, reason, optional must_contain, optional type}], steps [{kind, slug, title, optional findings, optional issues, change, optional read,
optional keep, optional done_when, optional tier, optional touches, optional with_evaluator}]. The kinds and their order are in KINDS.
`with_evaluator: <slug>` on a spec step folds the evaluator step <slug> into it: use it when the spec step changes a pinned policy
file of the pack that the evaluator reads (thresholds.yaml, entity_policy.yaml). The quotes of the specification must be in that
file, and the evaluator tests break when it changes, so the two cannot be separate steps (orchestrator, 2026-12-12).
A plan always gets a step of the kinds messages, catalog, prompt and verify: the generator adds the ones that the input does not have.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

PLAN = Path(__file__).resolve().parent.parent
ROOT = next(p for p in PLAN.parents if (p / "compliance_mcp").is_dir())  # plans/<plan> or plans/archive/<plan>
INPUTS = PLAN / "reference" / "regimes"
SERIES = PLAN / "series.tsv"
ENV = "PYTHONPATH=tests"

# kind -> (letter of the step ID, requirement, files that the step changes, gate). {key} is the regime key, {plan} the plan name.
KINDS = {
    "spec": ("s", "R1", ["specs/regimes/{key}.md", "specs/regimes/issues/{key}.md", "compliance_mcp/{key}/pack/manifest.yaml"],
             "python3 scripts/check_regime_spec.py {key} && " + ENV + " python3 scripts/trace_spec.py {key} --stage spec"),
    "evaluator": ("e", "R2", ["compliance_mcp/{key}/*", "tests/test_{key}_evaluator.py", "tests/fixtures/regimes/{key}.json", "specs/regimes/issues/{key}.md",
                                "compliance_common/templates/catalog/{key}.yaml"],
                  "python3 scripts/check_regime_spec.py {key} --current && " + ENV + " python3 scripts/trace_spec.py {key} --no-catalog && "
                  + ENV + " python3 -m unittest tests.test_{key}_evaluator"),
    "messages": ("m", "R3", ["compliance_mcp/{key}/*", "tests/test_{key}_evaluator.py", "tests/fixtures/regimes/{key}.json", "compliance_common/templates/catalog/{key}.yaml"],
                 "python3 scripts/check_wording.py {key} --messages && " + ENV + " python3 scripts/trace_spec.py {key} --no-catalog && "
                 + ENV + " python3 -m unittest tests.test_{key}_evaluator"),
    "catalog": ("c", "R3", ["compliance_common/templates/catalog/{key}.yaml", "compliance_mcp/{key}/regime.yaml", "tests/test_{key}_evaluator.py", "tests/fixtures/regimes/{key}.json"],
                "python3 scripts/check_wording.py {key} --marker && " + ENV + " python3 scripts/trace_spec.py {key} && " + ENV + " python3 -m unittest tests.test_{key}_evaluator"),
    "prompt": ("a", "R4", ["prompts/{key}.md", "plans/{plan}/records/prompt-body.md"],
               "python3 -m builders.build verify-prompts --domain {key} && " + ENV + " python3 scripts/trace_spec.py {key}"),
    "verify": ("v", "R5", ["plans/{plan}/records/verify.txt"],
               "python3 scripts/check_regime_spec.py {key} --current && " + ENV + " python3 scripts/trace_spec.py {key} && python3 scripts/check_wording.py {key} --marker && "
               + ENV + " python3 -m unittest tests.test_{key}_evaluator && python3 -m builders.build verify-prompts --domain {key} && python3 scripts/check_context.py"),
}
ORDER = list(KINDS)
# An evaluator step that is not the last one of its kind does a part of the changed specification, so its gate does not trace each outcome.
EARLY_EVALUATOR_GATE = "python3 scripts/check_regime_spec.py {key} --current && " + ENV + " python3 -m unittest tests.test_{key}_evaluator"
LAST_EVALUATOR = ["This is the last evaluator step. Run `" + ENV + " python3 scripts/trace_spec.py {key} --no-catalog`. Each line that it prints is also work of this step: a requirement with no rule, a rule with no requirement, an outcome with no test."]
# Suite convention S-1 (reference/owner-decisions.md). Set SUITE_S1 to False if the owner keeps the old mapping, and write the plans again.
SUITE_S1 = True
S1_SPEC = ["Suite convention S-1 (`plans/archive/regaudit/reference/owner-decisions.md`): the specification states the mapping from the rule outcomes to the classification, the status and the compliance result. A recorded failure is a violation only when the record shows that the duty exists. When a rule is `not_satisfied` and the rule or the fact that decides whether the regime covers the transaction is `unable_to_determine`, the compliance result is Potential Issue and the status is Unable To Determine, not Non-Compliant. If the specification states another mapping, change it and add an issue entry that names the old mapping. If the regime has no coverage rule, state that S-1 does not apply."]
S1_EVALUATOR = ["Suite convention S-1: make the result mapping of the evaluator equal to the mapping that the specification states, and add one test for a recorded failure with coverage not determined (expected: Potential Issue, status Unable To Determine)."]
# Suite conventions S-3 and S-4 (reference/owner-decisions.md), decided by the plan author for the owner on 2026-12-11.
S3_SPEC = ["Suite convention S-3: when each `not_satisfied` rule of a record has the basis `institution_policy` (mark P or S), the compliance result is Potential Issue, not Non-Compliant. Non-Compliant needs one `not_satisfied` rule with the basis `regulatory`. State this in the mapping. If the regime has no requirement with the mark P or S, state that S-3 does not apply."]
S3_EVALUATOR = ["Suite convention S-3: if the regime has a rule with the basis `institution_policy`, add one test in which only such a rule is `not_satisfied` (expected: Potential Issue)."]
S4_EVALUATOR = ["Suite convention S-4: a pack value file that holds only numbers that the regulation prints has the source type `reference_data` in the manifest, not `institution_policy`, and its citation names the paragraphs. A value that the institution chooses keeps `institution_policy`. If the regime has no such file, change nothing."]
EARLY_EVALUATOR = ["A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it."]

READ = {
    "spec": ["`docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule \"the specification leads\".",
             "`specs/regimes/{key}.md` and `specs/regimes/issues/{key}.md`.",
             "The pinned text in `compliance_mcp/{key}/pack/sources/`. It is your only regulation text."],
    "evaluator": ["`specs/regimes/{key}.md` and `specs/regimes/issues/{key}.md`. The specification decides. Do not change it.",
                  "`compliance_mcp/{key}/` and `tests/test_{key}_evaluator.py`.",
                  "`YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`."],
    "messages": ["`plans/archive/regaudit/reference/formats.md`, part F1: what a rule message says.",
                 "`compliance_mcp/{key}/rules.py` and `tests/test_{key}_evaluator.py`."],
    "catalog": ["`plans/archive/regaudit/reference/formats.md`, parts F2, F3 and F4: the catalog and the two forms that it feeds.",
                "`compliance_common/templates/catalog/{key}.yaml` and the catalog tests in `tests/test_{key}_evaluator.py`."],
    "prompt": ["`builders/agent_builder.md`: the builder contract. You are the builder.", "`prompts/{key}.md` and `specs/regimes/{key}.md`."],
    "verify": [],
}
STANDARD = {
    "spec": ["Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.",
             "Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.",
             "If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under \"Resume notes\"."],
    "evaluator": ["Run `python3 scripts/check_regime_spec.py --export {key}` first: it writes the authorities of the pack from the specification.",
                  "Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.",
                  "When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.",
                  "Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID."],
    "messages": ["Bring each rule message of this evaluator to part F1: one sentence of at most 25 words that says what the record shows (the value, the date, the party, the fact that is not recorded, or what a reviewer judges). No \"must\", no \"shall\", no citation. A rule gives different messages for a finding outcome and for another outcome.",
                 "The sentence of a requirement stays in the catalog and the specification. Do not put it in a message.",
                 "Do not change an outcome, a classification or a result. Raise `EVALUATOR_VERSION` and repair the tests of this regime that hold a message, a hash or a decision ID."],
    "catalog": ["Bring each entry to part F2. Rule entry: `requirement` at most 25 words, `action` at most 14 words, `who` from the fixed list, `cite` with no repeat, and remove the key `refer`. Field entry: `label` at most 6 words, `source` from the fixed list, `why` at most 14 words that give the reason.",
                "Keep `basis` and `cite` equal to the specification (`scripts/trace_spec.py` checks them). Keep each `route`: a fact about what the institution did never becomes a request to the customer.",
                "In `compliance_mcp/{key}/regime.yaml`, set `narrative_contract: 2` and set `examiner_limit` to 60 or less: it is the word limit of one finding line."],
    "prompt": ["Write the prompt body to `plans/{plan}/records/prompt-body.md` as the builder contract says, then run `python3 -m builders.build body --domain {key} --file plans/{plan}/records/prompt-body.md`. The build adds the header and the standard blocks and refuses a body that breaks a hard rule.",
               "The body says what this agent knows about its regime. It does not hold the output format, a citation that the specification lacks, or a number of the rule pack.",
               "Raise the patch part of the agent version in the header line."],
    "verify": ["This is a script step. The driver runs the gate: each check of this regime, the prompts and the context check."],
}
KEEP = {
    "spec": ["Code, tests, the catalog and the prompt. A later step changes them.", "A requirement that no finding of this step names."],
    "evaluator": ["`specs/regimes/{key}.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under \"Resume notes\".",
                  "A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files."],
    "messages": ["An outcome, the order of the rules, the specification and the catalog.", "A shared test or a shared loan file."],
    "catalog": ["The evaluator and the specification.", "A shared test or a shared loan file."],
    "prompt": ["`builders/` and the prompt of another agent.", "A citation or a rule ID that the specification does not have."],
}


# Orchestrator, 2026-12-12: trace_spec.py needs the catalog cite of a rule to join every authority cite of its requirement, and
# check_wording.py (part F2) rejects a cite that repeats. A requirement with two authorities of the same cite blocks the catalog step.
DISTINCT_CITES = ["Distinct cites, for the whole specification (not only the requirements of this step): within one requirement, each "
                  "authority has its own `cite`. When two quotes come from the same paragraph, add the point of each quote to its cite, "
                  "for example \"12 CFR 1024.17(c)(1)(i), cushion\" and \"12 CFR 1024.17(c)(1)(i), escrow shortage\". Change only the cite, "
                  "never the quote. The catalog step joins these cites, and the wording check rejects a repeated cite."]
# A spec step with `with_evaluator`: it changes a pinned policy file of the pack that the evaluator reads.
COUPLED = ["This step changes a policy file of the pack that is also a pinned source of the specification and that the evaluator reads. "
           "The quotes of the specification must be in the new file, and the evaluator tests must pass with it. So this step changes the "
           "specification first, then the policy file, then the evaluator, the input schema, the catalog entries, the fixtures and the "
           "tests, in that order. The specification still leads: the code follows it, never the reverse."]
KEEP_COUPLED = ["The prompt. A later step changes it.", "A requirement that no finding of this step names."]


def fill(text: str, key: str, plan: str) -> str:
    return text.replace("{key}", key).replace("{plan}", plan)


def bullets(items: list[str]) -> str:
    return "\n".join(f"- {item}" for item in items) if items else "- (none)"


def step_ids(steps: list[dict]) -> list[str]:
    counts: dict[str, int] = {}
    out = []
    for step in steps:
        letter = KINDS[step["kind"]][0]
        counts[letter] = counts.get(letter, 0) + 1
        out.append(f"{letter}{counts[letter]:02d}-{step['slug']}")
    return out


def step_file(data: dict, step: dict, step_id: str, previous: str | None, last_of_kind: bool = True) -> str:
    key, plan, kind = data["key"], f"regaudit-{data['key']}", step["kind"]
    _, requirement, touches, gate = KINDS[kind]
    standard = STANDARD[kind]
    if kind == "evaluator":
        gate, standard = (gate, standard + LAST_EVALUATOR + (S1_EVALUATOR if SUITE_S1 else []) + S3_EVALUATOR + S4_EVALUATOR) if last_of_kind else (EARLY_EVALUATOR_GATE, standard + EARLY_EVALUATOR)
    if kind == "spec" and last_of_kind and SUITE_S1:
        standard = standard + S1_SPEC
    if kind == "spec" and last_of_kind:
        standard = standard + S3_SPEC + DISTINCT_CITES
        gate = gate + " && python3 plans/archive/regaudit/tools/plan_tool.py check-conventions {key}"   # orchestrator, 2026-12-12
    merged = step.get("merged")
    extra_touches, merged_change, merged_keep = [], [], []
    if merged:
        extra_touches = [t for t in KINDS["evaluator"][2] + (merged.get("touches") or []) if t not in touches + (step.get("touches") or [])]
        gate = gate + " && " + EARLY_EVALUATOR_GATE
        standard = standard + COUPLED + EARLY_EVALUATOR
        merged_change = ["Evaluator work of this step (it cannot wait for a later step: see the rules of this step): " + str(c) for c in merged.get("change") or []]
        merged_keep = merged.get("keep") or []
    # An agent step names no agent: the driver's --agent runs it, so series.py can hand the plan to Codex on a usage limit
    # (owner, 2026-12-12: the plan is model-neutral). A verify step is a script step.
    front = ["---", f"id: {step_id}", "status: pending", f"depends_on: [{previous or ''}]", "touches:"]
    front += [f"  - {fill(t, key, plan)}" for t in touches + (step.get("touches") or []) + extra_touches]
    front += ["lane: none", f"gate: {fill(gate, key, plan)}", f"requirements: [{requirement}]"]
    front += ["agent: script"] if kind == "verify" else [f"tier: {step.get('tier', 'standard')}"]
    if kind == "verify":
        front += [f"run: python3 plans/archive/regaudit/tools/series.py stamp {plan}"]
    front += ['claimed_by: ""', 'claimed_at: ""', 'evidence: ""', "---", ""]
    findings, issues = step.get("findings") or [], step.get("issues") or []
    body = [f"# {step['title']}", "", "Write for an agent with no chat history.", ""]
    read = [f"`plans/{plan}/goal.md` and `plans/{plan}/plan.md`."]
    if findings:
        read.append(f"`plans/archive/regaudit/reference/audits/{key}.md`: the findings {', '.join(findings)}. Each finding gives the regulation words, the place in the repository, the evidence and the fix.")
    if issues:
        read.append(f"`plans/archive/regaudit/reference/audits/{key}.md`, part \"Known issues review\", and `specs/regimes/issues/{key}.md`: the deferred issues "
                    + ", ".join(f'\"{i}\"' for i in issues) + ". The audit says that each one gives a wrong answer now.")
    read += [fill(r, key, plan) for r in READ[kind]] + (step.get("read") or [])
    body += ["## Read first", "", bullets(read), ""]
    body += ["## Change", "", bullets([fill(c, key, plan) for c in (step.get("change") or []) + merged_change] or ["Do what the title says, for the whole regime."]), ""]
    if standard:
        body += ["## Rules of this kind of step", "", bullets([fill(c, key, plan) for c in standard]), ""]
    keep = [fill(k, key, plan) for k in (KEEP_COUPLED if merged else KEEP.get(kind, []))] + (step.get("keep") or []) + merged_keep
    if keep:
        body += ["## Do not change", "", bullets(keep + ["A file outside `touches`. The gate command."]), ""]
    body += ["## Done when", "", bullets((step.get("done_when") or []) + ["The gate passes."]), ""]
    body += ["## Record", "", "When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.",
             "If work remains, or a blocker prevents progress, write it under \"Resume notes\" and commit.", "", "## Resume notes", "", "(none)", ""]
    return "\n".join(front + body)


def ordered(steps: list[dict]) -> list[dict]:
    for step in steps:
        if step["kind"] not in KINDS:
            raise SystemExit(f"unknown step kind {step['kind']!r}; the kinds are {', '.join(ORDER)}")
    return sorted(steps, key=lambda s: ORDER.index(s["kind"]))      # a stable sort: the order inside a kind stays


DEFAULTS = {
    "messages": {"slug": "messages", "title": "The rule messages state the fact of the case"},
    "catalog": {"slug": "catalog", "title": "The catalog entries feed the examiner line and the loan-officer sheet"},
    "prompt": {"slug": "prompt", "title": "Build the prompt of the agent again from the specification"},
    "verify": {"slug": "verify", "title": "Run each check of the regime"},
}
PINS = ["The operator pinned new regulation text for this regime (plan `regaudit`, step `a11-pin-sources`). Run `python3 plans/archive/regaudit/tools/fetch_sources.py manifest {key}`: it adds each new source to `compliance_mcp/{key}/pack/manifest.yaml`. Do not write a manifest entry or a source file by hand.",
        "If the command says that a source was not fetched, do not use that text: keep the more restrictive reading, and record the source and the open question in the issue file and under \"Resume notes\"."]


def files(data: dict) -> dict[Path, str]:
    key, plan = data["key"], f"regaudit-{data['key']}"
    folder = ROOT / "plans" / plan
    steps = [dict(s) for s in data.get("steps") or []]
    kinds = {s["kind"] for s in steps}
    if "spec" in kinds and "evaluator" not in kinds:        # the authorities of the pack follow each change of the specification
        steps.append({"kind": "evaluator", "slug": "follow-specification", "title": "The evaluator follows the changed specification"})
    steps += [dict(DEFAULTS[kind], kind=kind) for kind in DEFAULTS if kind not in kinds]
    for step in [s for s in steps if s.get("with_evaluator")]:
        found = [s for s in steps if s["kind"] == "evaluator" and s["slug"] == step["with_evaluator"]]
        if step["kind"] != "spec" or len(found) != 1:
            raise SystemExit(f"{key}: with_evaluator {step['with_evaluator']!r} must be on a spec step and name one evaluator step")
        step["merged"] = found[0]
        steps.remove(found[0])
    steps = ordered(steps)
    if data.get("sources"):
        if "spec" not in kinds:
            raise SystemExit(f"{key}: a plan with new sources needs a step of the kind spec")
        first = next(s for s in steps if s["kind"] == "spec")
        first["change"] = PINS + list(first.get("change") or [])
    ids = step_ids(steps)
    out: dict[Path, str] = {}
    for index, (step, step_id) in enumerate(zip(steps, ids)):
        last = index + 1 == len(steps) or steps[index + 1]["kind"] != step["kind"]
        out[folder / "steps" / f"{step_id}.md"] = step_file(data, step, step_id, ids[index - 1] if index else None, last)
    counts = data.get("counts") or {}
    count_text = ", ".join(f"{name} {counts.get(name, 0)}" for name in ("S1", "S2", "S3", "S4"))
    table = "\n".join(f"| `{step_id}` | {step['title']} | {', '.join((step.get('findings') or []) + [f'issue "{i}"' for i in step.get('issues') or []]) or '-'} | "
                      f"{'script' if step['kind'] == 'verify' else 'Sonnet'} |" for step, step_id in zip(steps, ids))
    questions = data.get("owner_questions") or []
    question_text = "\n".join(answer(n, q) for n, q in enumerate(questions, 1)) or "None."
    template = (PLAN / "reference" / "regime-plan-template.txt").read_text(encoding="utf-8")
    parts = template.split("\n=====FILE ")
    for part in parts[1:]:
        name, _, text = part.partition("=====\n")
        sources = "\n".join(f"- {s['citation']}: {s.get('reason', '')}".rstrip(": ") for s in data.get("sources") or []) or "None."
        left = "\n".join(f"- {n['finding']}: {n['reason']}" for n in data.get("not_planned") or []) or "None."
        text = (text.replace("{sources}", sources).replace("{not_planned}", left).replace("{summary}", str(data["summary"]).strip()).replace("{counts}", count_text).replace("{verdict}", data["verdict"])
                .replace("{step_table}", table).replace("{step_count}", str(len(steps))).replace("{questions}", question_text)
                .replace("{title}", data["title"]))
        out[folder / name.strip()] = fill(text, key, plan)
    return out


def answer(number: int, q: dict) -> str:
    """One question with the answer that the plan builds. `basis` is present when the plan author decided it from sources."""
    text = f"{number}. **{q['question']}** Answer: {q['default']}"
    if q.get("basis"):
        text += " Decided by the plan author for the owner (2026-12-11). Basis: " + " ".join(f"({i}) {b}" for i, b in enumerate(q["basis"], 1))
        text += f" Confidence: {q.get('confidence', 'not stated')}."
    else:
        text += " The owner accepted this default (2026-12-11)."
    if q.get("effect"):
        text += f" Note: {q['effect']}"
    return text


def open_questions(inputs: list[dict]) -> str:
    out = ["---", 'gist: "Read me when: you want the answer to a question of the regulation audit for one regime, with its basis, or a closing step of plan regaudit needs the findings that no regime plan does."',
           "---", "", "# Decisions by regime, and findings with no step", "",
           "`tools/make_regime_plans.py` wrote this file from the input files in `regimes/`. Do not edit it: change the input file and run the generator.", "",
           "## Decisions, by regime", "",
           "Each regime plan builds the answer. The owner accepted the defaults of the plan author on 2026-12-11. The owner gave the questions that were left open to the plan author, who decided them from the regulation text and from trusted sources; those answers have a basis and a confidence. No lawyer reviewed an answer: counsel must confirm each one. The suite decisions are in [owner-decisions.md](./owner-decisions.md).", ""]
    for data in inputs:
        questions = data.get("owner_questions") or []
        if questions:
            out += [f"### `{data['key']}`: {data['title']}", ""]
            out += [answer(n, q) for n, q in enumerate(questions, 1)] + [""]
    out += ["## Findings with no step", "", "A regime plan does not do these: each one needs a shared file, or needs no change. Step `z01-join` of plan `regaudit` reads this part.", ""]
    for data in inputs:
        for item in data.get("not_planned") or []:
            out.append(f"- `{data['key']}` {item['finding']}: {item['reason']}")
    return "\n".join(out) + "\n"


def series(inputs: list[dict]) -> str:
    rows = ["# The regime plans of the series. Written by tools/make_regime_plans.py. `series.py` reads it.",
            "# Stage 1: the regimes, in the order of the registry. Stage 2: the cross-regime auditor, after each plan of stage 1 is merged,",
            "# because its rules read the case facts of the other regimes.", "plan\tkey\tstage"]
    rows += [f"regaudit-{d['key']}\t{d['key']}\t{2 if d['key'] == 'auditor' else 1}" for d in inputs if d["verdict"] != "pass"]
    return "\n".join(rows) + "\n"


def dry(key: str) -> int:
    import re
    data = yaml.safe_load((INPUTS / f"{key}.yaml").read_text(encoding="utf-8"))
    problems = [f"the field {name!r} is missing" for name in ("key", "title", "verdict", "counts", "summary", "steps") if name not in data]
    if data.get("key") != key or data.get("verdict") not in ("pass", "needs-work"):
        problems.append("key must equal the file name, and verdict must be pass or needs-work")
    if problems:
        print("\n".join(f"FAIL {p}" for p in problems), file=sys.stderr)
        return 1
    written = files(data)
    for path in sorted(p for p in written if p.parent.name == "steps"):
        print(path.name)
    report = (PLAN / "reference" / "audits" / f"{key}.md").read_text(encoding="utf-8")
    found = sorted(set(re.findall(r"^### ([A-Z]+-F\d+)", report, re.M)))
    text = yaml.safe_dump(data)
    placed = {f for step in data["steps"] for f in step.get("findings") or []} | {n["finding"] for n in data.get("not_planned") or []}
    missing = [f for f in found if f not in placed]
    unknown = sorted(f for f in placed if f not in found)
    for source in data.get("sources") or []:
        need = {"ecfr_section": ("title", "part", "section"), "ecfr_appendix": ("title", "part", "appendix"), "url": ("url", "file")}.get(source.get("kind"))
        if need is None or any(n not in source for n in ("id", "citation") + need):
            problems.append(f"source {source.get('id')!r}: kind must be ecfr_section, ecfr_appendix or url, with id, citation and the fields of the kind")
    for step in data["steps"]:
        for bullet in step.get("change") or []:
            if len(str(bullet).split()) > 60:
                problems.append(f"step {step['slug']}: a change line has more than 60 words")
    if sum(s["kind"] == "messages" for s in data["steps"]) > 1 or sum(s["kind"] == "catalog" for s in data["steps"]) > 1:
        problems.append("at most one step of the kind messages and one of the kind catalog (their gates check the whole regime)")
    if "/home/" in text or "/tmp/" in text:
        problems.append("a path of a personal or temporary folder is in the file")
    problems += [f"finding {f} of the report is in no step and not in not_planned" for f in missing] + [f"{f} is not a finding of the report" for f in unknown]
    for problem in problems:
        print(f"FAIL {problem}", file=sys.stderr)
    print(f"{'ok  ' if not problems else 'FAIL'} {key}: {len(found)} findings in the report, {len(missing)} not placed, {len(problems)} problems")
    return 1 if problems else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("keys", nargs="*")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--dry", metavar="KEY", help="read one input file, write nothing, print its steps and the findings of the audit report that it does not place")
    args = parser.parse_args(argv)
    if args.dry:
        return dry(args.dry)
    inputs = [yaml.safe_load(p.read_text(encoding="utf-8")) for p in sorted(INPUTS.glob("*.yaml"))]
    order = {k: n for n, k in enumerate(sorted((p.parent.name for p in (ROOT / "compliance_mcp").glob("*/regime.yaml")),
                                               key=lambda k: (yaml.safe_load((ROOT / "compliance_mcp" / k / "regime.yaml").read_text())["order"], k)))}
    inputs.sort(key=lambda d: order.get(d["key"], 99))
    wanted: dict[Path, str] = {SERIES: series(inputs), PLAN / "reference" / "regime-decisions.md": open_questions(inputs)}
    for data in inputs:
        if data["verdict"] != "pass" and (not args.keys or data["key"] in args.keys):
            wanted.update(files(data))
    different = [p for p, text in wanted.items() if not p.is_file() or p.read_text(encoding="utf-8") != text]
    # A step file that the input no longer gives (a step was renamed or removed). The driver runs each file in `steps/`, so it must go.
    stale = sorted(p for folder in {q.parent for q in wanted if q.parent.name == "steps"} for p in folder.glob("*.md") if p not in wanted)
    if args.check:
        for path in different:
            print(f"FAIL {path.relative_to(ROOT)} differs from its input", file=sys.stderr)
        for path in stale:
            print(f"FAIL {path.relative_to(ROOT)} is a step file that no input gives", file=sys.stderr)
        return 1 if different or stale else 0
    for path in stale:
        path.unlink()
        print(f"removed {path.relative_to(ROOT)}")
    for path in different:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(wanted[path], encoding="utf-8")
        print(f"wrote {path.relative_to(ROOT)}")
    print(f"ok   {len(wanted)} files for {len(inputs)} regimes ({len(different)} written)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
