---
id: e05-verify
status: done
depends_on: [e04-documents]
touches:
  - plans/reg-driven-regimes/steps/e05-verify.md
lane: none
gate: python3 plans/reg-driven-regimes/tools/plan_tool.py verify && python3 scripts/check_context.py && python3 scripts/plan_preflight.py plans/reg-driven-regimes && bash scripts/test_docker.sh
requirements: [R1, R2, R3, R6, R8, R10]
agent: script
run: python3 plans/reg-driven-regimes/tools/plan_tool.py verify
claimed_by: script cli-default
claimed_at: "2026-12-11T07:50:20Z"
evidence: gate passed 2026-12-11 (driver-verified)
---

# Run the combined validation of the plan

A script does this step. It runs `python3 plans/reg-driven-regimes/tools/plan_tool.py verify`: the protected files, the pinned sources, the trace of each regime, the exports of the authorities, the traceability file, the registry and the full offline test suite. The gate runs it again, then the repository controls, the plan preflight and the Docker test image.

## Do not change

- Anything. If the gate fails, the step fails, and a person finds the step that caused it.

## Done when

- The gate passes.

## Record

The driver records the evidence when the gate passes.

## Resume notes

(none)
