---
id: v01-verify
status: done
depends_on: [a01-prompt]
touches:
  - plans/archive/regaudit-esign/records/verify.txt
lane: none
gate: python3 scripts/check_regime_spec.py esign --current && PYTHONPATH=tests python3 scripts/trace_spec.py esign && python3 scripts/check_wording.py esign --marker && PYTHONPATH=tests python3 -m unittest tests.test_esign_evaluator && python3 -m builders.build verify-prompts --domain esign && python3 scripts/check_context.py
requirements: [R5]
agent: script
run: python3 plans/archive/regaudit/tools/series.py stamp regaudit-esign
claimed_by: script cli-default
claimed_at: "2026-12-13T03:56:58Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Run each check of the regime

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-esign/goal.md` and `plans/archive/regaudit-esign/plan.md`.

## Change

- Do what the title says, for the whole regime.

## Rules of this kind of step

- This is a script step. The driver runs the gate: each check of this regime, the prompts and the context check.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
