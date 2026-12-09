---
id: 04-checkpoint-resume
status: done
depends_on: [03-graph-engine]
touches:
  - orchestrator/graph_engine.py
  - orchestrator/batch.py
lane: none
gate: COMPLIANCE_REQUIRE_LANGGRAPH=1 python3 -m unittest tests.test_graph_resume tests.test_graph_engine tests.test_batch_concurrency
requirements: [R2, R3]
agent: claude
fallback: claude
claimed_by: claude sonnet
claimed_at: "2026-12-09T19:40:10Z"
evidence: gate passed 2026-12-09 (driver-verified)
---

# Save a run in a checkpoint so that it can stop and continue

Write for an agent with no chat history.

## Read first

- `plans/langgraph-trial/spec.md`, requirements R2 and R3.
- `plans/langgraph-trial/reference/findings.md`, the sections "Checkpoint and resume" and "One design that passed the protected tests".
- `tests/test_graph_resume.py`. It decides what this step must do.
- `orchestrator/graph_engine.py` as step 03 left it.

## Change

- `orchestrator/graph_engine.py`: make `checkpoint`, `run_id` and `resume` of `run_graph` work.
  - `checkpoint` is the path of a SQLite file. `run_id` names one run in that file. One file can hold many runs.
  - With both, the engine saves the run as it goes. With `resume=True` it continues the run:
    1. If the run stopped in the middle, finish the domain calls that did not finish. Do not call the auditor or the narrative role in this part.
    2. Call again each domain role whose saved result is failed (no parsed output and no text).
    3. Call the auditor again only if its input changed or its own saved result is failed.
    4. When the narrative is asked for, call the narrative role only if its input changed or its own saved result is failed or absent.
  - A role with a good saved result is never called again in the same run id. A resume of a complete run calls no agent and returns the saved results.
  - Refuse with `RunError`, before any agent call, each case that R2 lists. The tests check a word of each message: the run id for a known or an unknown run id, `loan` for other loan data, the saved roles for another selection, `checkpoint` or `run id` when one is absent, `folder` for a folder that does not exist.
  - Do not save the loan payload. Save a digest and compare it on resume.
  - Make the checkpoint file with mode `0600` before LangGraph opens it.
- `orchestrator/batch.py`: only if you need one more shared helper. The behavior of `run_batch` must not change.

## Do not change

- `tests/` and the gate.
- The results of a run with no checkpoint (step 03).

## Already done by earlier steps

- 03-graph-engine: the graph, `run_graph` with no checkpoint, `RunError`, `mermaid()`.

## Done when

- The gate passes with no skipped test. The test `test_a_killed_process_continues_in_a_new_process` starts two child processes and takes about 3 seconds.
- Run the gate three times. The stopped-run tests must pass each time.

## Record

When the gate passes, write the gate command, the result of the three runs and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `COMPLIANCE_REQUIRE_LANGGRAPH=1 python3 -m unittest tests.test_graph_resume tests.test_graph_engine tests.test_batch_concurrency`
Result: three runs, each "Ran 76 tests ... OK", no skipped test. Date: 2026-12-09.

## Resume notes

(none)
