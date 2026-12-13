---
id: a10-baseline
status: done
depends_on: [a09-claude-only-testing]
touches:
  - plans/archive/regaudit/records/measure-opening.json
lane: none
gate: test -s plans/archive/regaudit/records/measure-opening.json && python3 plans/archive/regaudit/tools/measure.py check --stage opening && python3 plans/archive/regaudit/tools/plan_tool.py check-markers 1 && python3 scripts/check_context.py
requirements: [R1]
agent: script
run: python3 plans/archive/regaudit/tools/measure.py record plans/archive/regaudit/records/measure-opening.json
claimed_by: script cli-default
claimed_at: "2026-12-12T15:24:42Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Record the sizes after the opening steps

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit/goal.md`, `plan.md` and `spec.md`.

## Change

- This is a script step. The driver records the words of each regime and the bytes of each model request for both shared loans, after the shared code changed and before a regime plan runs.
- The step `z07-verify` records the final numbers. The two files show what the regime plans gained.

## Done when

- `plans/archive/regaudit/records/measure-opening.json` holds both loans.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
