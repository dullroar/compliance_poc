---
id: a09-claude-only-testing
status: done
depends_on: [a08-prompt-bodies]
touches:
  - tests/live_parity_common.py
  - tests/test_agent_parity.py
  - tests/test_ybs_gemma_integration.py
  - tests/test_live_parity_common.py
  - benchmarks/RESULTS.md
  - README.md
  - docs/design/provider-and-model-selection.md
  - scripts/test_docker.sh
lane: none
gate: grep -q 'LOCAL_MODELS_IN_TESTING = False' tests/live_parity_common.py && python3 plans/archive/regaudit/tools/plan_tool.py suite && python3 scripts/check_context.py
requirements: [R6]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T15:24:16Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# No local model is in a test, a live check or a benchmark until the owner says so

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit/goal.md`, `plan.md` and `spec.md`.
- `memory/claude-only-testing.md`: the decision of the owner of 2026-12-11.
- `tests/test_agent_parity.py`, `tests/test_ybs_gemma_integration.py`, `tests/live_parity_common.py`, `scripts/test_docker.sh`.

## Change

- `tests/live_parity_common.py`: add the constant `LOCAL_MODELS_IN_TESTING = False` with a comment that names the decision and `memory/claude-only-testing.md`. It is the one switch that puts local models back.
- Each opt-in live test that calls a local Ollama model is skipped when the constant is false, also when its `RUN_LIVE_*` variable is set. The skip reason names the constant. Add a test that proves the skip.
- Keep the Ollama backend, its code paths and each offline test that uses a fake backend. They cost nothing and they keep the code working.
- `README.md` and `docs/design/provider-and-model-selection.md`: say that testing uses Claude only for now (Anthropic API for a live check, inside the spending rules of `AGENTS.md`), that the local model code stays, and how to put local models back (the constant). `benchmarks/RESULTS.md`: add one line at the top that the local model results are history.
- `scripts/test_docker.sh`: if it starts or needs a local model service, remove that part. If it does not, make no change.

## Do not change

- The OpenAI code and tests. No plan step calls OpenAI, and the guarded tests stay as they are.
- A spending ledger.
- A file outside `touches`. The gate command. A file in `plans/archive/regaudit/acceptance/`, `reference/` or `tools/`.

## Done when

- With `RUN_LIVE_*` variables set for a local model test, the test is skipped.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `grep -q 'LOCAL_MODELS_IN_TESTING = False' tests/live_parity_common.py && python3 plans/archive/regaudit/tools/plan_tool.py suite && python3 scripts/check_context.py`
Result: passed (1458 tests, none failed; context checks ok). Date: 2026-12-12.
`scripts/test_docker.sh` starts no local model service, so it has no change.

## Resume notes

(none)
