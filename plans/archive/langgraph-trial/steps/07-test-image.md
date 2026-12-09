---
id: 07-test-image
status: done
depends_on: [06-documents]
touches:
  - Dockerfile
lane: none
gate: COMPLIANCE_REQUIRE_LANGGRAPH=1 python3 -m unittest tests.test_graph_delivery.ImageTests tests.test_graph_delivery.PinTests && bash scripts/test_docker.sh
requirements: [R6]
agent: claude
fallback: claude
claimed_by: claude sonnet
claimed_at: "2026-12-09T19:48:42Z"
evidence: gate passed 2026-12-09 (driver-verified)
---

# Make the test image install the optional packages and require their tests

Write for an agent with no chat history.

## Read first

- `Dockerfile` and `scripts/test_docker.sh`.
- `tests/test_graph_delivery.py`, class `ImageTests`.

## Change

- `Dockerfile`:
  - The `COPY` line of the requirement files also copies `requirements-langgraph.txt` and `requirements-langgraph.lock`.
  - The `pip install` line also has `-r requirements-langgraph.txt`. Keep `anthropic==0.109.1` and `--no-cache-dir`.
  - Add `ENV COMPLIANCE_REQUIRE_LANGGRAPH=1`. With it, a missing LangGraph package is an error in the tests, not a skip.
  - Add one comment line that says why the optional packages are in the test image.

## Do not change

- `scripts/test_docker.sh`, the workflows, `tests/` and the gate.
- The base image and the other lines of the `Dockerfile`.

## Already done by earlier steps

- 02-protected-files: the requirement files are at the repository root.
- 03 to 06: the code and the documents that the tests in the image check.

## Done when

- The gate passes. `scripts/test_docker.sh` builds the image (the build needs the network) and runs all tests with no network. It takes about 10 minutes.
- If Docker is refused in your sandbox, run the first part of the gate, record that Docker was not available to you, and leave the full gate to the driver.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
