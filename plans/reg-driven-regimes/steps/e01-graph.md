---
id: e01-graph
status: pending
depends_on: [d90-register]
touches:
  - orchestrator/batch.py
  - orchestrator/graph_engine.py
  - orchestrator/cli.py
  - tests/test_all_regimes_batch.py
  - docs/langgraph-engine.md
lane: none
gate: COMPLIANCE_REQUIRE_LANGGRAPH=1 python3 -m unittest tests.test_all_regimes_batch tests.test_graph_engine tests.test_graph_resume tests.test_graph_cli tests.test_graph_delivery tests.test_batch_concurrency
requirements: [R8]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Run all regimes through both batch engines, and show the result of a regime that does not apply

Write for an agent with no chat history.

## Read first

- `plans/reg-driven-regimes/spec.md`, requirement R8, and `reference/owner-decisions.md`, decisions 2 and 8.
- `orchestrator/batch.py`, `orchestrator/graph_engine.py`, `orchestrator/cli.py` and `docs/langgraph-engine.md`.
- The protected tests of plan `langgraph-trial`: `tests/test_graph_engine.py`, `tests/test_graph_resume.py`.

## Facts

The graph takes its regimes from the registry, so the new regimes need no new node. What changes: a batch has 18 domain roles, and some results are written by code with no model call (step `c06-skip-not-applicable`).

## Change

- `tests/test_all_regimes_batch.py` (new), with the fake transport of `tests/test_batch_concurrency.py` and the roles of `agents.yaml`: both engines run all registered domain roles, then the auditor, then the narrative role; the two engines give the same results and the same payloads; a result that code wrote for a regime that does not apply is a good result (a resume does not call that role again, and the auditor gets it as a normal result); a failed role among 18 fails alone.
- Both engines: repair what the test shows. The operator output of a batch names the roles that code answered (for example a count in the summary line), the same in both engines.
- `orchestrator/cli.py`: `graph` and the batch summary, if they hold a count or a list of roles.
- `docs/langgraph-engine.md`: the number of regimes, the code-written results, and the Mermaid block if the graph text changed.

## Do not change

- The four `tests/test_graph_*.py` files and `tests/test_batch_concurrency.py`. They must pass as they are.
- The default engine. The work inside an agent.

## Done when

- The gate passes, with no skipped LangGraph test.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Open owner decision (orchestrator, 2026-12-10)

`tests/test_batch_concurrency.py` line 94 requires 8 domain regimes. Step `d90-register` registered 18. The gate of this step runs that file. The owner decides how the line changes; until then do not change it. If the decision is not recorded on the plan branch when this step starts, do the rest of the step and record under "Resume notes" that the gate waits for that decision.

## Resume notes

2026-12-10. The work of the step is done. The gate waits for the owner decision above. The decision was not on the plan branch when the step started, and `tests/test_batch_concurrency.py` did not change.

- Failing command: `env COMPLIANCE_REQUIRE_LANGGRAPH=1 python3 -m unittest tests.test_all_regimes_batch tests.test_graph_engine tests.test_graph_resume tests.test_graph_cli tests.test_graph_delivery tests.test_batch_concurrency` (exit 1, 110 tests, 1 failure: `tests/test_batch_concurrency.py` line 94, `AssertionError: 18 != 8`)
- Working revision: `e3b3ee1` (base of the step)
- Observed phase: gate
- Saved work: the commit of this note (`orchestrator/batch.py`, `orchestrator/graph_engine.py`, `orchestrator/cli.py`, `tests/test_all_regimes_batch.py`, `docs/langgraph-engine.md`)
- Missing permission or path: owner decision on line 94 of `tests/test_batch_concurrency.py` (count 8, registry 18)
- Next verification: put the owner decision on the plan branch, merge it into the step branch, and run the gate.

Finding for the owner (not in the scope of this step): code answers for a regime that does not apply only with `tool_mode: seeded`. `agents.yaml` sets no `tool_mode`, so the default `model` applies and each agent calls its model. The example of requirement R8 does not occur with the committed file.
