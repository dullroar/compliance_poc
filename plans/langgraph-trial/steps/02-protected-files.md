---
id: 02-protected-files
status: done
depends_on: [01-environment]
touches:
  - requirements-langgraph.txt
  - requirements-langgraph.lock
  - tests/test_graph_engine.py
  - tests/test_graph_resume.py
  - tests/test_graph_cli.py
  - tests/test_graph_delivery.py
lane: none
gate: python3 plans/langgraph-trial/tools/plan_tool.py check-install
requirements: [R4, R6]
agent: script
run: python3 plans/langgraph-trial/tools/plan_tool.py install
claimed_by: script cli-default
claimed_at: "2026-12-09T19:36:54Z"
evidence: gate passed 2026-12-09 (driver-verified)
---

# Put the pinned requirement files and the protected tests in place

A script does this step. It copies six files byte for byte:

- `plans/langgraph-trial/reference/requirements-langgraph.txt` to the repository root, and `requirements-langgraph.lock.txt` in the same folder to the repository root with the name `requirements-langgraph.lock`. (The controls forbid a tracked `*.lock` file under `plans/`.)
- The four files of `plans/langgraph-trial/acceptance/` to `tests/`.

The gate compares each copy with its source.

## Do not change

- The content of a copied file. From this step on, the four test files are protected: no later step has them in `touches`.

## Done when

- The gate prints `ok   6 protected files are exact copies`.

## Note for later steps

Until step 07 is done, `python3 -m unittest discover -s tests` fails, because the new tests describe code and documents that do not exist yet. Each step runs the tests of its own gate.

## Record

The driver records the evidence when the gate passes.

## Resume notes

(none)
