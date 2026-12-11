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

## Resume notes

Blocked on 2026-12-10 by the stop condition of change 4: the auditor request is more than `BYTE_BOUND` (100000 bytes). The owner must decide.

- Failing command: `python3 -m unittest tests.test_live_parity_common` (exit 1, `test_no_request_of_a_run_over_all_regimes_is_over_the_input_bound`)
- Working revision: `94af4ec` (base of the work in progress commit)
- Observed phase: implementation
- Saved work: the commit of this note. It is not complete and the gate does not pass.
- Missing permission or path: `tests/test_openai_live_smoke.py` and `tests/test_live_every_regime.py` are not in `touches`
- Next verification: `python3 -m unittest tests.test_live_parity_common`

### Largest request of a run (bytes, role `auditor`)

| Provider | `sample_loan.json` | `tests/fixtures/loan_every_regime_fails.json` |
|---|---|---|
| anthropic | 171094 | 222629 |
| openai | 189987 | 243968 |

Each other role is at or below 98513 bytes (`fcra`, openai, every-regime loan).

### Decision that the owner must make

Choose one:

1. Make the auditor input smaller (production code, outside this step). The bounds and the budget stay.
2. Give the auditor role its own larger input bound. For Anthropic, `claude-haiku-5-5` costs 5 times more above 100000 input tokens. At a 250000-byte bound for the 7 auditor requests only, the run bound is about USD 6.21. This is more than the per-run ceiling of USD 5. At that bound for all 135 requests, it is about USD 43, which is more than the USD 20 budget.

### Two files must be in `touches`

- `tests/test_openai_live_smoke.py`: `PARITY_MAX_REQUESTS` must change from 80 to 116. `Ledger.start_cycle` refuses a larger cycle, so no OpenAI run can start now.
- `tests/test_live_every_regime.py`: `test_the_sample_loan_alone_leaves_some_regimes_without_paragraphs` has a fixed list. With all regimes the list is `cev, elig, esign, fcra, fzd, hpml, hvcre, llim, mla, respa, terr, trid, ybs`. The OpenAI fixture test in the same file also fails because of the size bound.

### Constants changed so far

| Constant | Provider | Old | New |
|---|---|---|---|
| `RUN_REQUEST_LIMIT`, now `RUN_REQUEST_LIMITS` | anthropic | 80 | 135 |
| `RUN_REQUEST_LIMIT`, now `RUN_REQUEST_LIMITS` | openai | 80 | 116 |
| `LIVE_PARITY_DOMAINS` | both | 8 regimes | all 18, from the registry |
| `RUN_LIMIT` (derived) | anthropic | 65 | 135 |
| `RUN_LIMIT` (derived) | openai | 56 | 116 |
| `PARITY_RUN_CEILING` | openai | USD 5 | USD 8 (116 x 0.0617584 = 7.16) |
| `PARITY_MAX_REQUESTS` | openai | 80 | not changed (see above) |
| `RUN_RESERVATION_CEILING` | anthropic | USD 5 | not changed (the run bound is USD 4.19) |

### Tests that still fail

Measured with `PARITY_MAX_REQUESTS` set to 116 in memory only. No file outside `touches` changed.

- `tests.test_anthropic_live_accounting`: 5 failures, 1 error.
- `tests.test_openai_live_parity_accounting`: 5 failures, 1 error.

The oversized auditor request causes some of these. The others have old counts (18 fallbacks, 20 narratives, 4 cycles in the budget, a USD 5 cycle bound). Repair them after the owner decision. `tests.test_floor_bar` was not run in full.
