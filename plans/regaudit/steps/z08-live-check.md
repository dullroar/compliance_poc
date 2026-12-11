---
id: z08-live-check
status: pending
depends_on: [z07-verify]
touches:
  - plans/regaudit/results.md
  - usage/anthropic-api-ledger.jsonl
  - tests/logs/*
lane: none
gate: test -s plans/regaudit/results.md && grep -q 'claude-' plans/regaudit/results.md && python3 scripts/check_context.py
requirements: [R13]
agent: operator
claimed_by: ""
claimed_at: ""
evidence: ""
---

# OPERATOR: check the tight forms with a real Claude narrator

Write for an agent with no chat history.

## Read first

- `plans/regaudit/goal.md`, `plan.md` and `spec.md`.
- `AGENTS.md`, part "Anthropic API spending". Each rule there applies.
- `tests/test_live_every_regime.py` and `tests/test_anthropic_live_parity.py`: the guarded live run and its bounds.

## Change

- This is an operator step. It makes model calls, so the loop does not do it.
- Claude only: the narrator is `claude-haiku-5-5` through the Anthropic API. Use no local model and no OpenAI model.
- Before the run: `python3 scripts/anthropic_cost_estimator.py status`, then `estimate` with the bounds that the test prints, then `reserve`. Stop if the reservation does not fit in the budget of USD 20. Do not reset the ledger.
- Run the guarded live check of each regime for both shared loans (`RUN_LIVE_EVERY_REGIME=anthropic`, as the docstring of `tests/test_live_every_regime.py` says). Settle the reservation from the usage that the run reports.
- Write `plans/regaudit/results.md` (with a `gist`): the model, the date, the requests and the largest request in bytes for each role, how many narratives the guard accepted at the first attempt, after the retry, and how many code wrote; the words of each narrative; the cost. Compare the largest request with the record of 2026-12-10 (171 000 to 244 000 bytes for the auditor). Put no request body and no response body in the file.

## Done when

- `plans/regaudit/results.md` holds the numbers of a run with a Claude model.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
