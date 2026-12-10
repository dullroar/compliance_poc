---
id: r01-skip-in-model-mode
status: pending
depends_on: [e01-graph]
touches:
  - agents/runner.py
  - tests/test_not_applicable_skip.py
  - tests/test_all_regimes_batch.py
  - tests/test_agent_runner.py
  - tests/test_agent_parity.py
  - tests/response_fixtures.py
  - tests/test_response_runtime.py
  - tests/test_every_regime_fixture.py
  - tests/test_live_every_regime.py
  - tests/live_parity_common.py
  - tests/test_live_parity_common.py
  - tests/test_anthropic_live_accounting.py
  - tests/test_openai_live_parity_accounting.py
  - tests/test_floor_bar.py
  - tests/test_a2a.py
  - agents.yaml
lane: none
gate: python3 -m unittest tests.test_not_applicable_skip tests.test_all_regimes_batch && python3 plans/reg-driven-regimes/tools/plan_tool.py suite
requirements: [R8]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Let code answer for a regime that does not apply in the default tool mode too

Write for an agent with no chat history. The orchestrator added this repair step on 2026-12-10.

## Why

Requirement R8 of `plans/reg-driven-regimes/spec.md`: when the evaluator gives the compliance result `Not Applicable` with no missing fact, the agent returns the record with a code-written narrative and makes no model call. The rule has no condition on the tool mode.

Step `c06-skip-not-applicable` built the skip for `tool_mode: seeded` only (`skip_model_when_not_applicable`, `_needs_no_model` in `agents/runner.py`). `agents.yaml` sets no `tool_mode`, so each agent uses the default `model`, and the shipped batch skips no model call. Step `e01-graph` found this. The example of R8 (an agricultural operating loan: MLA, RESPA and ATR answer by code) does not occur.

## Task

1. In `agents/runner.py`, in `tool_mode: model`, before the first model request: run the evaluator of the regime with the canonical arguments of the case (the same call that seeded mode makes). If `_needs_no_model` is true for that result, and `skip_model_when_not_applicable` is true, return the code-written result exactly as seeded mode does (`narrative_source` `deterministic_not_applicable`, no model request, no authorities given). Record the call with `"by": "code"` or the label that seeded mode uses, so that the tool provenance stays true.
2. If the result is not a closed "does not apply", the model path does not change: the model makes its own tool call as before. Do not keep the result of the pre-check in the conversation.
3. Add tests to `tests/test_not_applicable_skip.py`: in model mode, a regime that does not apply makes no backend request and gives the code-written result; a regime with a missing fact, or with an open judgment, still calls the model. Add one test to `tests/test_all_regimes_batch.py`: with the default tool mode, the agricultural operating loan of that module gives code-written results for the regimes that do not apply, in both engines. Do not weaken a test that is there: these two modules are protected for R8.
4. Repair the other tests in `touches` that count requests or narratives, if the change makes them differ. Live parity: the role list (`LIVE_PARITY_DOMAINS`) and `RUN_REQUEST_LIMIT` do not change. A role that code answered makes fewer requests, never more.

## Do not change

- `agents.yaml`: do not set `tool_mode`. Change only the comment that says the skip works in `tool_mode: seeded` only.
- A spending limit, a byte bound, a request limit, a reservation or a price.
- A protected check (see `goal.md`).

## Done when

- The gate passes.

## Record

The driver records the evidence when the gate passes.

## Orchestrator decisions (2026-12-10, after attempt 2)

1. `tests/test_not_applicable_skip.py` is not a protected check. The protected checks are only the files that `goal.md` names. The words "do not weaken a test" in step 3 apply to tests that agree with R8. The test `test_the_tool_mode_model_calls_the_model` asserts the opposite of R8, so replace it. Keep its name out. Keep the new test `test_in_the_tool_mode_model_code_answers_with_no_backend_request`. If no other test shows that model mode still calls the model for a regime that applies, add one.
2. `tests/test_a2a.py` is now in `touches`. For the role `hpml` on the sample loan, expect an empty `raw_text` and the narrative source `deterministic_not_applicable`. Do not change the expectations of the other roles.
3. `agents.yaml` is now in `touches`, for its comment only. Correct the comment that says the skip works in `tool_mode: seeded` only.
4. `README.md`: step `e04-documents` corrects it. Do not change it here.
5. `benchmarks/floor_bar.py` counts a code-written result as a failure. Do not change it in this step. The owner decides the bar.
6. Rerun the full gate before you finish.

## Resume notes

2026-12-10. The task is built. The step is blocked: two tests that are there expect the old behaviour. An owner or orchestrator decision is necessary.

Built:

- `agents/runner.py`: in `tool_mode: model`, code runs the evaluator before the first model request. A closed "does not apply" gives the code-written result. The call is listed as by `code`. For any other result, the model path does not change.
- New tests in `tests/test_not_applicable_skip.py` and `tests/test_all_regimes_batch.py`.
- Repaired: `tests/test_agent_runner.py` (HPML, FZD, MLA and ESIGN do not apply to the sample loan) and `tests/test_floor_bar.py` (the overlap test uses YBS, because some HVCRE runs are now answered by code).

Decision 1 (protected test). `tests/test_not_applicable_skip.py`, `test_the_tool_mode_model_calls_the_model`, expects one backend call in model mode for a regime that does not apply. R8 and this step require none. No code can satisfy both. Step `c06-skip-not-applicable` wrote the test, and `spec.md` protects it, so it was not changed. Recommendation: let the next agent remove this one test. The new test `test_in_the_tool_mode_model_code_answers_with_no_backend_request` replaces it with the opposite assertion.

Decision 2 (file outside `touches`). `tests/test_a2a.py`, `test_tool_backed_roles_return_result_and_decision_artifacts_and_the_narrative_returns_a_report`, role `hpml`, expects a `raw_text` that is not empty. HPML does not apply to the sample loan, so no model writes text. Seeded mode also gives an empty `raw_text`. Recommendation: add `tests/test_a2a.py` to `touches`. For `hpml`, expect an empty `raw_text` and the narrative source `deterministic_not_applicable`.

Found, not in the scope of this step:

- `agents.yaml` (comment) and `README.md` still say that the skip works only with `tool_mode: seeded`. Step `e04-documents` or an added `touches` entry must correct them.
- `benchmarks/floor_bar.py` does not count `deterministic_not_applicable` as a good source. A sweep run of a regime that does not apply now fails the bar in model mode too. Before this step it did so in seeded mode only.

- Failing command: `python3 -m unittest tests.test_not_applicable_skip tests.test_all_regimes_batch` (exit 1, `AssertionError: 0 != 1` in `test_the_tool_mode_model_calls_the_model`)
- Working revision: the commit that adds these notes
- Observed phase: gate
- Saved work: `agents/runner.py` and four test modules
- Missing permission or path: `tests/test_a2a.py` in `touches`; approval to remove one protected test
- Next verification: after the two changes, run the `gate` command
