---
id: 03-graph-engine
status: done
depends_on: [02-protected-files]
touches:
  - orchestrator/graph_engine.py
  - orchestrator/batch.py
lane: none
gate: COMPLIANCE_REQUIRE_LANGGRAPH=1 python3 -m unittest tests.test_graph_engine tests.test_batch_concurrency tests.test_a2a
requirements: [R1, R3, R4]
agent: claude
fallback: claude
claimed_by: claude sonnet
claimed_at: "2026-12-09T19:38:03Z"
evidence: gate passed 2026-12-09 (driver-verified)
---

# Build the LangGraph engine that runs one batch and gives the same batch as the asyncio engine

Write for an agent with no chat history.

## Read first

- `plans/langgraph-trial/spec.md`, requirements R1, R3 and R4.
- `plans/langgraph-trial/reference/findings.md`, all of it. It has the LangGraph facts for the pinned version and one design that passed the tests.
- `orchestrator/batch.py`, all of it (about 120 lines). It is the asyncio engine and the reference.
- `tests/test_graph_engine.py`. It decides what this step must do.

## Change

- `orchestrator/graph_engine.py` (new): the module of the LangGraph engine. It is the only module that imports LangGraph.
  - `async def run_graph(loan_data, config, agents=None, verbose=True, concurrency=None, remote_concurrency=None, local_concurrency=None, provider=None, narrative=False, checkpoint=None, run_id=None, resume=False)`. It returns `(results, narrative_result_or_None)`. `results` has the domain roles in the order of the selection, then `auditor`: the value of `batch.run_batch`. The narrative result is the value of `batch.run_narrative`, or `None` when `narrative` is false.
  - The graph has three nodes with the names `domain`, `auditor` and `narrative`. The start fans out one `domain` task for each selected role. `domain` goes to `auditor`. `auditor` goes to `narrative` only when the narrative is asked for.
  - Each node calls the agent through `batch._one`, with the same gates as `run_batch`. Do not call `orchestrator.a2a_client.send` directly: the tests replace `batch.send`.
  - `class RunError(ValueError)`. The engine raises it, before any agent call, when a LangSmith tracing variable is on (R3). The message names the variable.
  - `def mermaid() -> str`: the Mermaid text of the graph. Two calls give the same text.
  - In this step the engine can ignore `checkpoint`, `run_id` and `resume`, or refuse them with `RunError`. Step 04 builds them.
- `orchestrator/batch.py`: you may move parts of `run_batch` into helper functions (the role selection, the gates, the rate-limit line, the auditor input), so that the engine does not copy them. The behavior of `run_batch`, `run_narrative`, `_one` and `_as_text_or_parsed` must not change.

## Do not change

- `tests/` and the gate. `tests/test_batch_concurrency.py` must pass as it is.
- `requirements.txt`. LangGraph stays optional.
- `orchestrator/cli.py` (step 05).

## Already done by earlier steps

- 01-environment: the Python on `PATH` has `langgraph` 1.3.0.
- 02-protected-files: the tests are in `tests/`.

## Done when

- The gate passes with no skipped test in `tests.test_graph_engine`.
- `python3 -c "import orchestrator.batch, sys; assert 'langgraph' not in sys.modules"` exits with 0.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `COMPLIANCE_REQUIRE_LANGGRAPH=1 python3 -m unittest tests.test_graph_engine tests.test_batch_concurrency tests.test_a2a`
Result: OK, 61 tests (19 in `tests.test_graph_engine`, none skipped). The `langgraph` import check also passes. Date: 2026-12-09.

## Resume notes

(none)
