---
id: 05-command-line
status: done
depends_on: [04-checkpoint-resume]
touches:
  - orchestrator/cli.py
lane: none
gate: COMPLIANCE_REQUIRE_LANGGRAPH=1 python3 -m unittest tests.test_graph_cli tests.test_graph_resume tests.test_graph_engine tests.test_batch_concurrency
requirements: [R4, R5]
agent: claude
fallback: claude
claimed_by: claude sonnet
claimed_at: "2026-12-09T19:41:33Z"
evidence: gate passed 2026-12-09 (driver-verified)
---

# Add the engine choice, the run options and the graph command to the command line

Write for an agent with no chat history.

## Read first

- `plans/langgraph-trial/spec.md`, requirements R4 and R5.
- `orchestrator/cli.py`: the functions `_batch`, `_widths` and `main`.
- `tests/test_graph_cli.py`. It decides what this step must do.

## Change

- `orchestrator/cli.py`:
  - `batch` gets `--engine` with the choices `asyncio` and `langgraph` (default `asyncio`), `--checkpoint PATH`, `--run-id ID` and `--resume`.
  - `--checkpoint`, `--run-id` and `--resume` need `--engine langgraph`. `--checkpoint` and `--run-id` go together. `--resume` needs both. An option set that does not fit is a usage error of the parser (exit 2, the text `usage:` on stderr), before the loan file is used and before any agent call.
  - With `--engine langgraph`, `_batch` calls `graph_engine.run_graph` with the same selection, provider and widths that it gives to `run_batch`, and `narrative=True` when `--narrative-out` is given. The code after the run (the result file, the report file, the messages, the exit codes) is the same for both engines.
  - A `RunError` prints `Error: <reason>` on stderr and exits with 1. It writes no result file.
  - Import `orchestrator.graph_engine` only when the engine is `langgraph` or the command is `graph`. If the import fails, print one line that names `requirements-langgraph.txt` and exit with 1, with no traceback.
  - A new command `graph` prints `graph_engine.mermaid()`.
  - `_batch` is also called by tests with an `argparse.Namespace` that has no `engine` attribute. Treat a missing attribute as the default.
  - Add the new commands to the usage text at the top of the module and in `_print_usage`.

## Do not change

- `tests/` and the gate. `tests/test_batch_concurrency.py` calls `cli._batch` and must pass as it is.
- `orchestrator/graph_engine.py` and `orchestrator/batch.py`. If a test of this step needs a change there, record it under "Resume notes" and stop.
- The behavior of `serve`, `serve-one` and `chat`.

## Already done by earlier steps

- 03-graph-engine and 04-checkpoint-resume: `graph_engine.run_graph`, `RunError` and `mermaid()`.

## Done when

- The gate passes with no skipped test.
- `python3 -m orchestrator.cli graph` prints a Mermaid diagram.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `COMPLIANCE_REQUIRE_LANGGRAPH=1 python3 -m unittest tests.test_graph_cli tests.test_graph_resume tests.test_graph_engine tests.test_batch_concurrency`.
Result on 2026-12-09: the four modules ran as two commands without the variable (the shell policy refused the variable prefix). 13 and 76 tests, all OK, none skipped (the LangGraph packages are installed). The driver runs the full gate.

## Resume notes

(none)
