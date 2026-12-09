---
id: a01-environment
status: done
depends_on: [a00-dependencies]
touches:
  - plans/reg-driven-regimes/steps/a01-environment.md
lane: none
gate: python3 plans/reg-driven-regimes/tools/plan_tool.py check-env && python3 -m unittest tests.test_mcp_dependency_compat tests.test_mcp_client_stdio tests.test_mcp_server_runtime tests.test_mcp_contract
requirements: [R8, R11]
agent: operator
claimed_by: operator
claimed_at: "2026-12-09T21:29:08Z"
evidence: gate passed 2026-12-09 (operator step, driver-verified)
---

# The operator gives the run a Python that has the packages with the patched versions

This is an operator step. No agent does it. The driver runs the gate. An agent must not install a package.

## Operator action

1. Step `a00-dependencies` changed the pins of `mcp` and `anyio`. From the worktree of this step, bring the Python environment of the run up to date:
   `python3 -m pip install -r requirements.txt -r requirements-langgraph.txt anthropic==0.109.1`
2. Read `plans/reg-driven-regimes/reference/owner-decisions.md`. To change a default of part 2, record the change in that file on the plan branch before the run. If the list of regimes changed, run `python3 plans/reg-driven-regimes/tools/make_steps.py`.
3. Use that Python environment (the packages of `requirements.txt` and the pinned LangGraph packages). Put its `bin` folder first on `PATH` in the shell that starts the driver.
4. Make sure that no `RUN_LIVE_*` variable and no LangSmith or LangChain tracing variable is set in that shell.
5. Make sure that Docker runs. The last script step builds the test image.

## Do not change

- A file of the repository, other than the two files of action 2.

## Done when

- The gate prints `ok   environment`, and the four test modules of the MCP path pass with the new versions.

If an MCP test fails with the new versions, do not go back to the old pins and do not change a test. Record the failed test under "Resume notes". The repair of the MCP path is then a new step for an agent, before step `a02-protected-files`.

## Record

The driver records the evidence when the gate passes.

## Resume notes

(none)
