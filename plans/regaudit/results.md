---
gist: "Read when: checking whether a real model narrator works with the tight forms of plan regaudit, the live request sizes after the plan, or the cost of a live check on gpt-6-luna."
---

# Plan regaudit: live check of the tight forms

- Model: `gpt-6-luna` through the OpenAI Responses API (standard tier, `store=false`, at most 8192 output tokens, zero SDK retries, 120 s timeout).
- Date: 2026-12-13. Rates verified that day at https://developers.openai.com/api/docs/models/gpt-6-luna (USD 0.10 input, 0.01 cached input, 0.125 cache write, 0.50 output per million tokens; 2x input and 1.5x output above 272K input tokens). They are unchanged from 2026-11-08.
- Why OpenAI: owner decision, 2026-12-13. The Anthropic API has no funds, so specification rule R13 now allows a real model on either API, inside the spending rules of `AGENTS.md`. The OpenAI ledger is `plans/archive/openai-smoketest/runs.jsonl`.
- Runs: `RUN_LIVE_OPENAI_PARITY=1` (sample loan, passed) and `RUN_LIVE_EVERY_REGIME=openai` (every-regime fixture). Each run reserved its whole worst case (116 requests, USD 7.1639744) before the first request and settled it afterwards. The estimator preflight fitted before each run.
- This file holds metadata only: no request body and no response body.

## Outcome

- The tight forms work with a real narrator. Of 80 role narratives over both loans and both phases, the guard accepted 70 at the first attempt and 9 after the one retry. Code wrote 1.
- The one narrative that code wrote is `respa`, seeded phase, on the every-regime fixture. The guard rejected both attempts with the label `other`. The same role passed after a retry in the model phase. So the fixture run's own assertion (`failed_roles == []`) failed on `respa/seeded`. This is a finding for later work on the RESPA narrative or the guard, not a defect of the forms.
- The requests are small now. The largest auditor request was 14 082 bytes, against 171 000 to 244 000 bytes in the live runs of 2026-12-10, about 12 to 17 times smaller. The largest request of any role was 60 535 bytes (`atr`, seeded, on the fixture), under the 100 000-byte bound.
- Narrative word counts: the guarded harness records labels and counts, not narrative text, so it does not report words. Each narrative it accepted passed the guard's form checks, which include the limit of 80 words (`MAX_NARRATIVE_WORDS`).
- Cost: estimated USD 0.0255 + 0.0647 = USD 0.0902 at the verified rates. The conservative ledger charge was USD 0.1248 + 0.3172 = USD 0.4421. The ledger total went from USD 0.6436 to 1.0856 of the USD 20 budget.

## Sample loan (`sample_loan.json`)

- Run id `bc1dc99172d34d998946663b7b48d5b3`, 2026-12-13T13:28:37 UTC, 201 s, 61 requests, remote width 8.
- Narratives by source (all roles and both phases): first attempt 38, after the retry 2, written by code 0.
- Tokens: 182187 input (105368 cached), 29798 output (16653 reasoning).
- Cost: estimated USD 0.0255 at the verified rates; conservative ledger charge USD 0.1248. Ledger total after the run: USD 0.7684 of 20.
- Largest request: 38 375 bytes (hmda, seeded phase).

| Role | Phase | Requests | Largest request (bytes) | Narrative source | Guard rejections (labels) |
|---|---|---|---|---|---|
| atr | model | 2 | 17182 | model | - |
| auditor | model | 2 | 14082 | model | - |
| brr | model | 2 | 11800 | model | - |
| cev | model | 2 | 15483 | model | - |
| ecoa | model | 2 | 12454 | model | - |
| elig | model | 2 | 11048 | model | - |
| esign | model | 2 | 12615 | model | - |
| fcra | model | 2 | 16355 | model | - |
| fzd | model | 2 | 10124 | model | - |
| hmda | model | 2 | 38365 | model | - |
| hpml | model | 2 | 10857 | model | - |
| hvcre | model | 2 | 10028 | model | - |
| llim | model | 2 | 11186 | model | - |
| mla | model | 3 | 15720 | model_retry | other |
| narrative | model | 1 | 5327 | model | - |
| respa | model | 2 | 15760 | model | - |
| terr | model | 2 | 10823 | model | - |
| trid | model | 2 | 12448 | model | - |
| vmi | model | 2 | 14156 | model | - |
| ybs | model | 2 | 9355 | model | - |
| atr | seeded | 1 | 17185 | model | - |
| auditor | seeded | 1 | 14025 | model | - |
| brr | seeded | 1 | 11684 | model | - |
| cev | seeded | 1 | 15417 | model | - |
| ecoa | seeded | 1 | 12309 | model | - |
| elig | seeded | 1 | 10907 | model | - |
| esign | seeded | 1 | 12531 | model | - |
| fcra | seeded | 1 | 16311 | model | - |
| fzd | seeded | 1 | 10029 | model | - |
| hmda | seeded | 1 | 38375 | model | - |
| hpml | seeded | 1 | 10711 | model | - |
| hvcre | seeded | 1 | 9868 | model | - |
| llim | seeded | 1 | 11041 | model | - |
| mla | seeded | 2 | 15670 | model_retry | other |
| narrative | seeded | 1 | 5327 | model | - |
| respa | seeded | 1 | 15732 | model | - |
| terr | seeded | 1 | 10662 | model | - |
| trid | seeded | 1 | 12324 | model | - |
| vmi | seeded | 1 | 14040 | model | - |
| ybs | seeded | 1 | 9203 | model | - |

## Every-regime fixture (`tests/fixtures/loan_every_regime_fails.json`)

- Run id `2c95b3442605418eac3f752a436b6060`, 2026-12-13T13:30:21 UTC, 93 s, 67 requests, remote width 8.
- Narratives by source (all roles and both phases): first attempt 32, after the retry 7, written by code 1.
- Tokens: 474637 input (248154 cached), 68100 output (49275 reasoning).
- Cost: estimated USD 0.0647 at the verified rates; conservative ledger charge USD 0.3172. Ledger total after the run: USD 1.0856 of 20.
- Largest request: 60 535 bytes (atr, seeded phase).

| Role | Phase | Requests | Largest request (bytes) | Narrative source | Guard rejections (labels) |
|---|---|---|---|---|---|
| atr | model | 2 | 58785 | model | - |
| auditor | model | 2 | 13510 | model | - |
| brr | model | 3 | 42783 | model_retry | other,other |
| cev | model | 3 | 39676 | model_retry | other |
| ecoa | model | 2 | 12454 | model | - |
| elig | model | 2 | 19393 | model | - |
| esign | model | 2 | 22226 | model | - |
| fcra | model | 2 | 55591 | model | - |
| fzd | model | 2 | 24375 | model | - |
| hmda | model | 2 | 38365 | model | - |
| hpml | model | 2 | 27169 | model | - |
| hvcre | model | 2 | 16721 | model | - |
| llim | model | 2 | 28158 | model | - |
| mla | model | 3 | 40374 | model_retry | other |
| narrative | model | 1 | 10884 | model | - |
| respa | model | 3 | 52260 | model_retry | other |
| terr | model | 2 | 14226 | model | - |
| trid | model | 2 | 31170 | model | - |
| vmi | model | 2 | 14156 | model | - |
| ybs | model | 2 | 14569 | model | - |
| atr | seeded | 2 | 60535 | model_retry | other |
| auditor | seeded | 1 | 13453 | model | - |
| brr | seeded | 1 | 42689 | model | - |
| cev | seeded | 1 | 39464 | model | - |
| ecoa | seeded | 1 | 12309 | model | - |
| elig | seeded | 1 | 19266 | model | - |
| esign | seeded | 1 | 22151 | model | - |
| fcra | seeded | 2 | 56615 | model_retry | other |
| fzd | seeded | 1 | 24235 | model | - |
| hmda | seeded | 1 | 38375 | model | - |
| hpml | seeded | 1 | 27041 | model | - |
| hvcre | seeded | 1 | 16567 | model | - |
| llim | seeded | 1 | 28166 | model | - |
| mla | seeded | 2 | 40460 | model_retry | other,other |
| narrative | seeded | 1 | 10884 | model | - |
| respa | seeded | 2 | 52030 | deterministic_fallback | other; other |
| terr | seeded | 1 | 14080 | model | - |
| trid | seeded | 1 | 31036 | model | - |
| vmi | seeded | 1 | 14040 | model | - |
| ybs | seeded | 1 | 14415 | model | - |

