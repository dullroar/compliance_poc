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
  - tests/test_openai_live_smoke.py
  - tests/test_openai_smoke_accounting.py
  - tests/test_live_every_regime.py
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
- A price or `BUDGET`. `BYTE_BOUND` and the per-request bounds change only as the owner decision of attempt 1 says.

## Done when

- The gate passes.

## Record

The driver records the evidence when the gate passes. Under "Resume notes", list the old and new value of each constant that changed, for each provider.

## Owner decision (2026-12-10, after attempt 1)

Attempt 1 measured the auditor request of a run over all regimes: 171 094 to 243 968 bytes. Every other role stays under 100 000 bytes. The owner approved:

1. A separate input bound for the auditor role only: 250 000 bytes, in both live parity tests (Anthropic and OpenAI). Every other role keeps `BYTE_BOUND` = 100 000. The guarded client refuses an auditor request over 250 000 bytes and any other request over 100 000 bytes.
2. The worst-case estimate of one run uses 100 000 bytes for each request of the other roles and 250 000 bytes for each auditor request, with the price tier that each bound selects (`rates_for`).
3. The Anthropic per-run reservation ceiling goes from $5 to $7. If the worst-case estimate of one run is more than $7, stop and write the figure under "Resume notes".
4. The OpenAI per-run ceiling of attempt 1 ($8) stays, if the OpenAI worst case with item 1 fits it. If not, stop and write the figure.
5. `BUDGET` (the total, $20 for Anthropic) and every price do not change.
6. `tests/test_openai_live_smoke.py` is now in `touches`: make its parity cycle limit follow the new OpenAI request limit (`PARITY_MAX_REQUESTS`), and add the auditor bound if the OpenAI estimate reads its bounds there. `tests/test_live_every_regime.py` is now in `touches`: make its list of regimes come from the registry.
7. The test `test_no_request_of_a_run_over_all_regimes_is_over_the_input_bound` checks the auditor against the auditor bound and every other role against `BYTE_BOUND`.

Keep the work of attempt 1. Run the full gate before you finish.

## Orchestrator decision (2026-12-10, after attempt 2)

`tests/test_openai_smoke_accounting.py` is now in `touches`, for one change only: line 295 uses `81`, the old cycle limit plus one. Change it to `PARITY_MAX_REQUESTS + 1`, with the name imported from `test_openai_live_smoke`. Then run the full gate.

## Resume notes

(none)
