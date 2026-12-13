---
id: z07-verify
status: done
depends_on: [z06a-finding-lines]
touches:
  - plans/archive/regaudit/records/measure-final.json
lane: none
gate: python3 plans/archive/regaudit/tools/plan_tool.py verify && bash scripts/test_docker.sh && python3 scripts/check_context.py && python3 scripts/plan_preflight.py plans/archive/regaudit
requirements: [R12]
agent: script
run: python3 plans/archive/regaudit/tools/measure.py record plans/archive/regaudit/records/measure-final.json
claimed_by: script cli-default
claimed_at: "2026-12-13T09:18:24Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Run the combined validation

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit/goal.md`, `plan.md` and `spec.md`.

## Change

- This is a script step. The driver records the final sizes. The gate runs each checker for each regime, the page limits of the final stage, the release versions, the full suite on the host and the suite in Docker.
- The gate needs Docker and about 90 minutes.

## Done when

- `python3 plans/archive/regaudit/tools/plan_tool.py verify` and `bash scripts/test_docker.sh` pass.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
