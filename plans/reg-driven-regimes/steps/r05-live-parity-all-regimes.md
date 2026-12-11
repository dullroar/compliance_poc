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

The owner decision after attempt 1 removed the first block. Attempt 2 applied all of it. No live test ran. One old test in a file outside `touches` stops the gate.

- Failing command: `python3 plans/reg-driven-regimes/tools/plan_tool.py suite` (exit 1, `test_invalid_cycle_bounds_are_refused_without_writing` in `tests/test_openai_smoke_accounting.py`: `AssertionError: BudgetError not raised` for 81 requests)
- Working revision: `7db7f96` (base of the commit of this note)
- Observed phase: gate
- Saved work: the commit of this note. The change is complete.
- Missing permission or path: `tests/test_openai_smoke_accounting.py` is not in `touches`
- Next verification: add the file to `touches`. In line 295, change `81` to `PARITY_MAX_REQUESTS + 1` and import that name from `test_openai_live_smoke`. Then run the gate.

The test uses 81 as one more than the old limit of 80. The owner decision sets the limit to 116, so 81 is now a valid cycle. A direct offline call shows that 117 requests are refused.

Check results on 2026-12-10:

- `python3 -m unittest tests.test_live_parity_common`: pass.
- Full suite: 1436 tests, 2 failures and 1 error, all in `tests/test_openai_smoke_accounting.py`. The error was `KeyError: 'released'` from this change. It is repaired.
- After the repair, `tests.test_openai_smoke_accounting`, `tests.test_openai_cost_estimator` and `tests.test_openai_live_parity_accounting`: 62 tests, only the 81 case fails. The full suite did not run again after the repair.

### Largest request of a run (bytes, role `auditor`, measured offline)

| Provider | `sample_loan.json` | `tests/fixtures/loan_every_regime_fails.json` |
|---|---|---|
| anthropic | 171094 | 222629 |
| openai | 189987 | 243968 |

Each other role is at or below 98513 bytes (`fcra`, openai, every-regime loan). The largest auditor request is 6032 bytes under the new bound, so a longer loan or a larger case section can pass it. The guard then refuses the request.

### Constants changed

| Constant | Provider | Old | New |
|---|---|---|---|
| `RUN_REQUEST_LIMIT`, now `RUN_REQUEST_LIMITS` | anthropic | 80 | 135 |
| `RUN_REQUEST_LIMIT`, now `RUN_REQUEST_LIMITS` | openai | 80 | 116 |
| `LIVE_PARITY_DOMAINS` | both | 8 regimes | all 18, from the registry |
| `RUN_LIMIT` (derived) | anthropic | 65 | 135 |
| `RUN_LIMIT` (derived) | openai | 56 | 116 |
| `PARITY_RUN_CEILING` | openai | USD 5 | USD 8 (run bound 7.6589744) |
| `RUN_RESERVATION_CEILING` | anthropic | USD 5 | USD 7 (run bound 6.2098256) |
| `PARITY_MAX_REQUESTS` | openai | 80 | 116 |
| `AUDITOR_BYTE_BOUND` | both | none (100000) | 250000 |
| `AUDITOR_LIMIT` (derived) | anthropic | none | 7 |
| `OTHER_LIMIT` (derived) | anthropic | none | 128 |
| `AUDITOR_LIMIT`, `PARITY_MAX_AUDITOR_REQUESTS` | openai | none | 6 |
| `PARITY_AUDITOR_REQUEST_BOUND` | openai | none | USD 0.1442584 |

No price, `BUDGET`, `BYTE_BOUND` or `PARITY_REQUEST_BOUND` changed.

### How the two bounds are reserved

- Anthropic: `estimate` and `reserve` take `extra` groups of requests. One run makes one ledger row for 128 requests at 100000 bytes and 7 auditor requests at 250000 bytes.
- OpenAI: a cycle can hold auditor slots, each with its own bound. Old ledger rows replay with the same totals.
- Each guard refuses an auditor request over 250000 bytes, any other request over 100000 bytes, and more auditor requests than the reservation holds.

### Facts for the owner before a live run

- The price check date of both estimators is 2026-11-08. A live run and the OpenAI preflight refuse on another date. Verify the rates first.
- Anthropic: USD 18.87 of 20 remains in the ledger on 2026-12-10. Three runs at the bound fit, if each stays unsettled.
- OpenAI: USD 19.36 of 20 remains. Two runs at the bound fit, if each stays unsettled.
