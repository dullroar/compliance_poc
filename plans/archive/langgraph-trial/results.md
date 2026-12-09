---
gist: "Read when: you decide to keep, promote or remove the LangGraph batch engine, or you want the measured cost of the trial."
---

# LangGraph trial: results

`plans/langgraph-trial/tools/plan_tool.py measure` wrote this file on 2026-12-09. It records facts. It gives no verdict.
Environment: Python 3.12.3, langgraph 1.3.0, langgraph-checkpoint-sqlite 3.1.3.

## Facts

| Fact | Value |
| --- | --- |
| Packages that the optional engine adds | 21 |
| Size of those packages on disk | 50.2 MB |
| Code lines, orchestrator/batch.py | 101 |
| Code lines, orchestrator/graph_engine.py | 131 |
| Import time, orchestrator.batch | 990 ms |
| Import time, orchestrator.graph_engine | 1431 ms |
| One batch, asyncio engine | 1.6 ms |
| One batch, LangGraph engine, no checkpoint | 6.1 ms |
| One batch, LangGraph engine, with checkpoint | 49.2 ms |
| Checkpoint file after one run | 1668 KB |
| Protected tests | ran 100, failures 0, errors 0, skipped 0 (18 s) |

How to read the rows:

- Code lines are the lines that are not empty and not a comment. `orchestrator/batch.py` holds the asyncio engine and the helpers that both engines use.
- An import time is the median of 5 new Python processes.
- "One batch" is the median time of 5 batches of the sample loan with all registered roles and the narrative role. The agents are instant fakes that return the committed sample results. The time is the cost of the engine alone. A real batch takes tens of seconds, because the models are slow.
- The checkpoint file holds one run with those sample results.
- The protected tests are the four test files of this plan and `tests/test_batch_concurrency.py`.

## What the protected tests prove

- The LangGraph engine gives the same results, the same payload for each role and the same stage order as the asyncio engine.
- A run with a checkpoint continues after a stop, also after a killed process. A role with a good saved result is not called again.
- A resume calls each failed role again. The auditor and the narrative role run again only if their input changed or their own result failed.
- The engine opens no network connection of its own, refuses to run with LangSmith tracing on, and keeps the loan payload out of the checkpoint.
- The default engine needs no LangGraph package.

## Decision for the owner

The owner decides at the pull request of the plan branch. The options are:

1. Keep the LangGraph engine as an option. Merge the pull request.
2. Keep it and plan the next use: a stop for human review before the report. This needs a new plan.
3. Remove it. Close the pull request. The asyncio engine did not change its behavior.

## Owner decision (2026-12-09)

Option 1. The owner keeps the LangGraph engine as an option and merges the pull request. The owner does not want a plan for a stop for human review now.

Run notes: all 8 steps passed. The agent steps used Sonnet 5.5 at medium effort; the recorded cost was USD 1.48. The first full-suite run of step 08 failed once in `tests/test_anthropic_live_accounting.py`. The cause was an existing defect in `tests/live_parity_common.py` (a role context keyed by `id()`), not this plan. It was repaired in a separate pull request.
