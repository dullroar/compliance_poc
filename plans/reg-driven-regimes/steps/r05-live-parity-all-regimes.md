---
id: r05-live-parity-all-regimes
status: pending
depends_on: [r04-code-citations]
touches:
  - tests/live_parity_common.py
  - tests/test_live_parity_common.py
  - tests/test_anthropic_live_parity.py
  - tests/test_openai_live_parity.py
  - tests/test_anthropic_live_accounting.py
  - tests/test_openai_live_parity_accounting.py
  - tests/test_anthropic_live_parallel.py
  - tests/test_openai_cost_estimator.py
  - tests/test_anthropic_cost_estimator.py
  - tests/test_floor_bar.py
  - scripts/anthropic_cost_estimator.py
  - scripts/openai_cost_estimator.py
lane: none
gate: python3 -m unittest tests.test_live_parity_common && python3 plans/reg-driven-regimes/tools/plan_tool.py suite
requirements: [R1]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Add the ten new regimes to the live parity run

Write for an agent with no chat history. The orchestrator added this step on 2026-12-10.

## Owner decision (2026-12-10)

The owner approved: the live parity run covers every registered domain regime (18), the auditor and the narrative role. The request limit of one run goes up to what that needs. Step `d90-register` estimated about 135 requests for Anthropic and 116 for OpenAI.

## Read first

- `tests/live_parity_common.py`: `RUN_REQUEST_LIMIT`, `LIVE_PARITY_DOMAINS`, `worst_case_requests`, `worst_case_table`, `run_loan`.
- `scripts/anthropic_cost_estimator.py` and `scripts/openai_cost_estimator.py`, and the constants that they import (for example `PARITY_MAX_REQUESTS` and the per-run ceiling).

## Change

1. Remove the restriction of `LIVE_PARITY_DOMAINS`: a live parity run uses every registered domain regime. Keep the order of the registry.
2. Compute the worst case of one run for each provider with `worst_case_table`. Give each provider its own request limit, equal to its worst case. If the worst case is more than 140 for Anthropic or more than 120 for OpenAI, stop: write the figures under "Resume notes" and do not change the limits.
3. Change the constants that follow from the request count (for example `PARITY_MAX_REQUESTS`, a per-run reservation or ceiling) to the new count, with the same formula as now. Do not change a price, the total budget (`BUDGET`) or a per-request bound.
4. `run_loan` and the auditor input: with all regimes, the auditor request holds every case of the loan. Measure the largest request of a run on `tests/fixtures/loan_every_regime_fails.json` and on `sample_loan.json`, offline, with the request builders. Do not change `BYTE_BOUND`: above that bound a request can reach a higher price tier, and the owner decides that. If a request is more than `BYTE_BOUND`, stop: write the role, the fixture and the size under "Resume notes".
5. Repair the tests that count roles, requests or reservations of a live run.
6. Write the comment above the limits again: the figures, the formula and "owner decision 2026-12-10".

Do not run a live test. Live runs cost money, and the owner starts them.

## Do not change

- The protected checks (see `goal.md`).
- A price, `BUDGET`, `BYTE_BOUND` or a per-request bound.

## Done when

- The gate passes.

## Record

The driver records the evidence when the gate passes. Under "Resume notes", list the old and new value of each constant that changed, for each provider.

## Resume notes

(none)
