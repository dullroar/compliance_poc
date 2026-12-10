---
id: e02-spec-revision
status: pending
depends_on: [r01-skip-in-model-mode]
touches:
  - specs/regimes/*
  - plans/reg-driven-regimes/spec.md
  - compliance_mcp/*
  - compliance_common/templates/catalog/*
  - tests/*
lane: none
gate: python3 plans/reg-driven-regimes/tools/plan_tool.py check-group all && ! grep -rl '^Status: open' specs/regimes/issues/ && python3 plans/reg-driven-regimes/tools/plan_tool.py check-install && python3 plans/reg-driven-regimes/tools/plan_tool.py suite
requirements: [R1, R2, R10]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Revise the regime specifications to what was decided, and close the issue files

Write for an agent with no chat history.

## Read first

- `plans/reg-driven-regimes/reference/method.md`, all of it. It has the format of a specification and the rules of the checkers.
- Each file in `specs/regimes/issues/`.
- `plans/reg-driven-regimes/spec.md`.

## Why

The specification leads the code. During the plan, code steps recorded unclear points in the issue files and built the more restrictive reading. This step puts each decided point into the specification, so that the specification says what the product does and why.

## Change

- For each issue entry with the status `open`: decide it from the pinned regulation text. If the text decides it, change the specification (with a verified quote), set `Status: applied`, and make the code and the tests follow in this step. If the text does not decide it, set `Status: deferred` and say which decision it needs and from whom (the institution, counsel, a vendor). A deferred entry is not a defect: it is a question for the start of a project. Do not change a specification to match the code where the regulation text says something else.
- A specification that changed gets `revision` raised by one, and a new export of its authorities.
- `specs/regimes/README.md` (new, with `gist` front matter): what a regime specification is, the marks V, P and S, the rule that the specification leads, and the list of regimes with the count of deferred issues of each. It says plainly what the mark V proves (the quote is in the pinned text) and what it does not prove (that the rule reads the regulation correctly; no lawyer reviewed it).
- `plans/reg-driven-regimes/spec.md`: set the status line to what is true now, and record under "Exceptions and retirements" each rule ID that a specification step removed and each requirement of this plan that was not met, with the reason. Do not change a requirement.
- Repair the tests that hold a hash or a decision ID of a changed pack.

## Do not change

- The protected checks. A pinned source.

## Done when

- The gate passes: each regime has a full trace, no issue entry is `open`, and the full offline suite passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Handoff from step c01 (orchestrator, 2026-12-10)

Some code-written wording (rule messages, missing-fact and validation reasons, scope notes) cites a paragraph that no authority of the record has, for example "12 CFR 1002.13" in the ECOA scope note and "1003.4(a)(12)" in an HMDA message. The narrator check does not judge a verbatim copy of that wording (`_without_code_wording` in `compliance_common/narrative.py`). Find each such citation in the code-written wording of all regimes. For each, record an issue in the issue file of the regime: either the requirement needs that authority, or the wording must change. Give the owner the list at the end.

## Resume notes

(none)
