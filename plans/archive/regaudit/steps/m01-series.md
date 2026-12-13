---
id: m01-series
status: done
depends_on: [a11-pin-sources]
touches:
  - plans/archive/regaudit/records/series.txt
lane: none
gate: python3 plans/archive/regaudit/tools/series.py verify
requirements: [R8]
agent: operator
claimed_by: operator
claimed_at: "2026-12-13T06:40:23Z"
evidence: gate passed 2026-12-13 (operator step, driver-verified)
---

# OPERATOR: run the regime plans of the series

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit/goal.md`, `plan.md` and `spec.md`.
- `plans/archive/regaudit/plan.md`, part "The series".
- `plans/archive/regaudit/series.tsv`: the regime plans.

## Change

- This is an operator step. The driver of this plan stops here with exit code 12.
- Run `python3 plans/archive/regaudit/tools/series.py run --width 3`. For each regime plan it makes the branch `plan/regaudit-<key>` from the head of `plan/regaudit`, runs the loop of that plan with `ralph-looper` and Claude (Sonnet at medium effort, `--on-limit wait`), and merges the finished plan into `plan/regaudit`. `--width` is the number of plans that run at the same time.
- You can stop it and start it again at any time. `python3 plans/archive/regaudit/tools/series.py list` shows the state.
- A regime plan that stops (exit code 10 or 11) needs the orchestrator: read the step file and the log of that plan, as for each ralph-looper plan (`docs/orchestration.md` of ralph-looper). The orchestrator is Claude Opus. It can correct a step file of a regime plan on its plan branch. It does not change a gate to get a pass, and it does not answer an owner question.
- When each plan is merged, start the driver of plan `regaudit` again. The gate of this step passes, and the closing steps run.
- You can write notes on the run in `plans/archive/regaudit/records/series.txt`. The step needs no file.

## Done when

- `python3 plans/archive/regaudit/tools/series.py verify` passes in the plan worktree: each step of each regime plan is done.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
