---
id: z08-live-check
status: done
depends_on: [z07-verify]
touches:
  - plans/archive/regaudit/results.md
  - plans/archive/openai-smoketest/runs.jsonl
  - plans/archive/live-parity/runs-openai.jsonl
  - plans/archive/parallelize/runs-openai.jsonl
  - tests/logs/*
lane: none
gate: test -s plans/archive/regaudit/results.md && grep -q 'gpt-6-luna' plans/archive/regaudit/results.md && python3 scripts/check_context.py
requirements: [R13]
agent: operator
claimed_by: operator
claimed_at: "2026-12-13T13:31:57Z"
evidence: gate passed 2026-12-13 (operator step, driver-verified)
---

# OPERATOR: check the tight forms with a real model narrator

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit/goal.md`, `plan.md` and `spec.md`.
- `AGENTS.md`, part "OpenAI API spending". Each rule there applies.
- `tests/test_live_every_regime.py` and `tests/test_openai_live_parity.py`: the guarded live run and its bounds.

## Change

- This is an operator step. It makes model calls, so the loop does not do it.
- Owner decision, 2026-12-13: the Anthropic API has no funds, so the narrator is `gpt-6-luna` through the OpenAI Responses API. Use no local model. The owner's OpenAI account holds about USD 18.
- Verify the rates at the `PRICING_URL` of `tests/test_openai_live_smoke.py` on the day of the run and set its `PRICE_CHECKED` to that Denver date.
- Before each run: `python3 scripts/openai_cost_estimator.py --model gpt-6-luna --requests 116 --profile parity`. Stop if it does not fit. The guarded test reserves the whole run in `plans/archive/openai-smoketest/runs.jsonl` and settles it. Do not reset the ledger.
- Run the guarded live check for both shared loans: the sample loan (`RUN_LIVE_OPENAI_PARITY=1`, `tests/test_openai_live_parity.py`) and the every-regime fixture (`RUN_LIVE_EVERY_REGIME=openai`, `tests/test_live_every_regime.py`).
- Write `plans/archive/regaudit/results.md` (with a `gist`): the model, the date, the requests and the largest request in bytes for each role, how many narratives the guard accepted at the first attempt, after the retry, and how many code wrote; the words of each narrative; the cost. Compare the largest request with the record of 2026-12-10 (171 000 to 244 000 bytes for the auditor). Put no request body and no response body in the file.

## Done when

- `plans/archive/regaudit/results.md` holds the numbers of a run with `gpt-6-luna`.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- 2026-12-13, operator (orchestrator, on the owner's decision to use OpenAI): `test -s plans/archive/regaudit/results.md && grep -q 'gpt-6-luna' plans/archive/regaudit/results.md && python3 scripts/check_context.py` passed. Two guarded `gpt-6-luna` runs (sample loan passed; every-regime fixture: one code-written narrative, `respa/seeded`, recorded in `results.md`). Ledger USD 0.6436 to 1.0856 of 20.

## Resume notes

(none)
