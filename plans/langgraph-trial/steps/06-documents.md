---
id: 06-documents
status: done
depends_on: [05-command-line]
touches:
  - docs/langgraph-engine.md
  - docs/README.md
  - docs/design/optional-graph-engine.md
  - docs/design/README.md
  - README.md
  - .gitignore
lane: none
gate: COMPLIANCE_REQUIRE_LANGGRAPH=1 python3 -m unittest tests.test_graph_delivery.DocumentTests tests.test_graph_delivery.PinTests && python3 scripts/build_indexes.py --check && python3 scripts/check_context.py
requirements: [R3, R7]
agent: claude
fallback: claude
claimed_by: claude sonnet
claimed_at: "2026-12-09T19:42:24Z"
evidence: gate passed 2026-12-09 (driver-verified)
---

# Write the operator guide, the README section and the design premise of the LangGraph engine

Write for an agent with no chat history. Write the documents in Simplified Technical English: short sentences, active voice, the same word for the same thing.

## Read first

- `plans/langgraph-trial/spec.md`, requirements R2, R3, R5 and R7. The documents must say what the code does, not more.
- `tests/test_graph_delivery.py`, class `DocumentTests`. It decides the file names, the headings and the words that must be there.
- `docs/design/registry-driven-a2a-orchestration.md` and one more file in `docs/design/`, for the form of a premise.
- `README.md`, the section "Batch mode" under "CLI Usage".

## Change

- `docs/langgraph-engine.md` (new): the operator guide. It starts with `gist` front matter (`Read when: ...`). It has these headings in this order: `## Install`, `## Run`, `## Resume`, `## What the checkpoint holds`, `## Tracing`, `## The graph`, `## Limits`.
  - Install: the one `pip` command with `requirements.txt` and `requirements-langgraph.txt`.
  - Run and Resume: the commands with `--engine langgraph`, `--checkpoint`, `--run-id` and `--resume`. Say what a resume calls again and what it does not. Say what the engine refuses.
  - What the checkpoint holds: the results of the agents and a digest of the loan file, not the loan file. The file is private data. A resume needs the same loan file.
  - Tracing: the engine does not run when `LANGSMITH_TRACING` or one of the three other variables is on, and why.
  - The graph: one fenced `mermaid` block with the exact output of `python3 -m orchestrator.cli graph`. Do not edit the diagram by hand.
  - Limits: one process writes one run at a time; the work inside one agent does not use LangGraph; no stop for human review.
- `docs/README.md`: one table row that links `./langgraph-engine.md`.
- `docs/design/optional-graph-engine.md` (new): one premise, with `gist` front matter. The constraint, the choice, the reason, and what would contradict it: the asyncio engine is the reference; the LangGraph engine is optional and must give the same batch; one module imports LangGraph; the agents stay behind A2A; the checkpoint never holds the loan payload.
- `docs/design/README.md`: do not edit the list by hand. Run `python3 scripts/build_indexes.py`.
- `README.md`: a short section under "CLI Usage", after "Batch mode". It names `--engine langgraph` and `requirements-langgraph.txt` and links `docs/langgraph-engine.md`. Keep it under 15 lines. The guide has the detail.
- `.gitignore`: the lines `*.sqlite`, `*.sqlite-wal`, `*.sqlite-shm` and `*.sqlite-journal`, with one comment line that says why.

## Do not change

- `tests/` and the gate.
- Code. If the documents and the code differ, the code and the tests are right.

## Already done by earlier steps

- 05-command-line: `python3 -m orchestrator.cli graph` prints the diagram.

## Done when

- The gate passes. The test of the diagram is not skipped.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `COMPLIANCE_REQUIRE_LANGGRAPH=1 python3 -m unittest tests.test_graph_delivery.DocumentTests tests.test_graph_delivery.PinTests && python3 scripts/build_indexes.py --check && python3 scripts/check_context.py`
Result: 9 tests ran, all OK, none skipped; both scripts exit 0. Date: 2026-12-09.

## Resume notes

(none)
