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

- `agents.yaml`: do not set `tool_mode`.
- A spending limit, a byte bound, a request limit, a reservation or a price.
- A protected check (see `goal.md`).

## Done when

- The gate passes.

## Record

The driver records the evidence when the gate passes.

## Resume notes

(none)
