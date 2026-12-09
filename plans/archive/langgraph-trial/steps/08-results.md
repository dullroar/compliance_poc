---
id: 08-results
status: done
depends_on: [07-test-image]
touches:
  - plans/langgraph-trial/results.md
lane: none
gate: python3 plans/langgraph-trial/tools/plan_tool.py verify && python3 scripts/check_context.py && python3 scripts/plan_preflight.py plans/langgraph-trial
requirements: [R8]
agent: script
run: python3 plans/langgraph-trial/tools/plan_tool.py measure
claimed_by: script cli-default
claimed_at: "2026-12-09T20:01:31Z"
evidence: gate passed 2026-12-09 (driver-verified)
---

# Measure both engines, write the results for the owner and run the combined validation

A script does this step. `plan_tool.py measure`:

1. checks that the protected files are exact copies;
2. runs the protected tests with LangGraph required, and stops if one fails or is skipped;
3. measures the added packages, the code lines, the import times, the time that each engine adds to one batch (with instant fake agents) and the size of one checkpoint;
4. writes `plans/langgraph-trial/results.md`. The file holds facts and the options of the owner. It holds no verdict.

The gate then runs the full offline test suite with LangGraph required (about 6 minutes) and the repository checks. Step 07 ran the tests in Docker.

## Do not change

- `results.md` by hand. If a fact is wrong, the fault is in the code or in the tool: record it under "Resume notes".

## Done when

- The gate passes.

## After this step (operator)

The plan is done. The owner reads `results.md` and decides at the pull request of the plan branch: keep the engine, keep it and plan the stop for human review, or remove it.

## Record

The driver records the evidence when the gate passes.

## Resume notes

(none)
