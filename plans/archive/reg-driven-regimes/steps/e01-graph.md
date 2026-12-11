---
id: e01-graph
status: done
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
claimed_by: claude sonnet
claimed_at: "2026-12-10T13:14:36Z"
evidence: gate passed 2026-12-10 (driver-verified)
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

2026-12-10. `env COMPLIANCE_REQUIRE_LANGGRAPH=1 python3 -m unittest tests.test_all_regimes_batch tests.test_graph_engine tests.test_graph_resume tests.test_graph_cli tests.test_graph_delivery tests.test_batch_concurrency`: exit 0, 110 tests, no skipped test. Working revision `f640e4d` (holds the owner decision).

## Owner decision (recorded by the orchestrator, 2026-12-10)

`tests/test_batch_concurrency.py` line 94 required 8 domain regimes. Step `d90-register` registered 18. The owner approved the change of that line to 18. The change is on the plan branch. Do not change that file in this step.

## Resume notes

No work remains in this step. The owner decision cleared the earlier blocker (the regime count in `tests/test_batch_concurrency.py`).

Finding (not in the scope of this step): code answers for a regime that does not apply only with `tool_mode: seeded`. `agents.yaml` sets no `tool_mode`, so the default `model` applies and each agent calls its model. Step `r01-skip-in-model-mode` repairs this.
