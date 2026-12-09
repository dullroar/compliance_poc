---
id: 01-environment
status: done
depends_on: []
touches:
  - plans/langgraph-trial/steps/01-environment.md
lane: none
gate: python3 plans/langgraph-trial/tools/plan_tool.py check-env
requirements: [R6]
agent: operator
claimed_by: operator
claimed_at: "2026-12-09T19:36:52Z"
evidence: gate passed 2026-12-09 (operator step, driver-verified)
---

# The operator gives the run a Python that has the pinned LangGraph packages

This is an operator step. No agent does it. The driver runs the gate. An agent must not install a package.

## Operator action

1. Make a Python 3.12 environment outside the repository.
2. From the repository root, install the packages of the test image and the pinned LangGraph packages into it:
   `python3 -m pip install -r requirements.txt -c plans/langgraph-trial/reference/requirements-langgraph.lock.txt langgraph==1.3.0 langgraph-checkpoint-sqlite==3.1.3 anthropic==0.109.1`
3. Put the `bin` folder of that environment first on `PATH` in the shell that starts the driver.
4. Make sure that no `RUN_LIVE_*` variable and no `LANGSMITH_TRACING`, `LANGSMITH_TRACING_V2`, `LANGCHAIN_TRACING_V2` or `LANGCHAIN_TRACING` variable is set in that shell.
5. Make sure that Docker runs. Step `07-test-image` builds the test image.

## Do not change

- A file of the repository.

## Done when

- The gate prints `ok   environment` for the Python that the driver uses.

## Record

The driver records the evidence when the gate passes.

## Resume notes

(none)
