---
id: r01-skip-in-model-mode
status: done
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
claimed_by: claude sonnet
claimed_at: "2026-12-10T16:31:25Z"
evidence: gate passed 2026-12-10 (driver-verified)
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

2026-12-10. Local run of the `gate` command: `python3 -m unittest tests.test_not_applicable_skip tests.test_all_regimes_batch && python3 plans/reg-driven-regimes/tools/plan_tool.py suite`. Exit 0. First part: 21 tests, OK. Suite: 1419 tests, OK, 8 skipped. The suite takes about 26 minutes.

## Orchestrator decisions (2026-12-10, after attempt 2)

1. `tests/test_not_applicable_skip.py` is not a protected check. The protected checks are only the files that `goal.md` names. The words "do not weaken a test" in step 3 apply to tests that agree with R8. The test `test_the_tool_mode_model_calls_the_model` asserts the opposite of R8, so replace it. Keep its name out. Keep the new test `test_in_the_tool_mode_model_code_answers_with_no_backend_request`. If no other test shows that model mode still calls the model for a regime that applies, add one.
2. `tests/test_a2a.py` is now in `touches`. For the role `hpml` on the sample loan, expect an empty `raw_text` and the narrative source `deterministic_not_applicable`. Do not change the expectations of the other roles.
3. `agents.yaml` is now in `touches`, for its comment only. Correct the comment that says the skip works in `tool_mode: seeded` only.
4. `README.md`: step `e04-documents` corrects it. Do not change it here.
5. `benchmarks/floor_bar.py` counts a code-written result as a failure. Do not change it in this step. The owner decides the bar.
6. Rerun the full gate before you finish.

## Resume notes

2026-12-10. The task is built and the orchestrator decisions are applied. No work remains in this step.

Built:

- `agents/runner.py`: in `tool_mode: model`, code runs the evaluator before the first model request. A closed "does not apply" gives the code-written result. The call is listed as by `code`. For any other result, the model path does not change.
- New tests in `tests/test_not_applicable_skip.py` and `tests/test_all_regimes_batch.py`.
- Repaired: `tests/test_agent_runner.py` (HPML, FZD, MLA and ESIGN do not apply to the sample loan) and `tests/test_floor_bar.py` (the overlap test uses YBS, because some HVCRE runs are now answered by code).

Changed after the decisions:

- `tests/test_not_applicable_skip.py`: the test that expected a model call for a regime that does not apply is replaced. The new test shows that model mode calls the model for a regime that applies.
- `tests/test_a2a.py`: the role `hpml` expects an empty `raw_text` and `deterministic_not_applicable`.
- `agents.yaml`: the comment is correct now. It also no longer says that `tool_mode: model` keeps an agent calling its model.
- `tests/test_floor_bar.py`: the overlap test failed in the full suite (peak 2, not 3), also when it ran alone. Code now runs the evaluator before each model call, so a sleep of 10 ms did not make the calls overlap. Each fake call now waits, for 2 seconds at most, until the expected number of calls are in flight. The assertion did not change.

Found, not in the scope of this step:

- `README.md` still says that the skip works only with `tool_mode: seeded`. Step `e04-documents` corrects it.
- `benchmarks/floor_bar.py` does not count `deterministic_not_applicable` as a good source. A sweep run of a regime that does not apply now fails the bar in model mode too. Before this step it did so in seeded mode only.
