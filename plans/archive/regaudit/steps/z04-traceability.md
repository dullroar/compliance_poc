---
id: z04-traceability
status: done
depends_on: [z03-spec-revision]
touches:
  - docs/traceability.md
lane: none
gate: PYTHONPATH=tests python3 scripts/trace_spec.py --matrix --check && python3 scripts/check_context.py
requirements: [R9]
agent: script
run: env PYTHONPATH=tests python3 scripts/trace_spec.py --matrix
claimed_by: script cli-default
claimed_at: "2026-12-13T08:30:18Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Write the traceability file again

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit/goal.md`, `plan.md` and `spec.md`.

## Change

- This is a script step. The driver writes `docs/traceability.md` from the specifications, the evaluators and the tests.

## Done when

- `docs/traceability.md` lists each requirement of each regime.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
