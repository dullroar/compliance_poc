---
id: a01-environment
status: pending
depends_on: []
touches:
  - plans/reg-driven-regimes/steps/a01-environment.md
lane: none
gate: python3 plans/reg-driven-regimes/tools/plan_tool.py check-env
requirements: [R8]
agent: operator
claimed_by: ""
claimed_at: ""
evidence: ""
---

# The operator gives the run a Python that has the packages of plan langgraph-trial

This is an operator step. No agent does it. The driver runs the gate. An agent must not install a package.

## Operator action

1. Read `plans/reg-driven-regimes/reference/owner-decisions.md`. To change a default of part 2, record the change in that file on the plan branch before the run. If the list of regimes changed, run `python3 plans/reg-driven-regimes/tools/make_steps.py`.
2. Use the Python environment of plan `langgraph-trial`: the packages of `requirements.txt` and the pinned LangGraph packages. Put its `bin` folder first on `PATH` in the shell that starts the driver.
3. Make sure that no `RUN_LIVE_*` variable and no LangSmith or LangChain tracing variable is set in that shell.
4. Make sure that Docker runs. The last script step builds the test image.

## Do not change

- A file of the repository, other than the two files of action 1.

## Done when

- The gate prints `ok   environment`.

## Record

The driver records the evidence when the gate passes.

## Resume notes

(none)
