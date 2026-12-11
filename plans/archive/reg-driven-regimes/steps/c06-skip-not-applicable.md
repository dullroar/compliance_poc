---
id: c06-skip-not-applicable
status: done
depends_on: [c05-rebuild-prompts]
touches:
  - agents/runner.py
  - agents.yaml
  - tests/test_not_applicable_skip.py
  - tests/response_fixtures.py
  - tests/test_response_catalog.py
  - tests/test_response_runtime.py
  - tests/test_examiner_finding.py
  - tests/test_loan_officer_sheet.py
  - tests/test_report_assembly.py
  - tests/test_every_regime_fixture.py
  - tests/test_agent_parity.py
  - tests/test_agent_runner.py
  - tests/test_mcp_contract.py
  - tests/test_auditor_evaluator.py
  - tests/test_a2a.py
  - tests/fixtures/*
lane: none
gate: python3 -m unittest tests.test_not_applicable_skip && python3 plans/reg-driven-regimes/tools/plan_tool.py suite
requirements: [R8]
claimed_by: claude sonnet
claimed_at: "2026-12-10T06:06:50Z"
evidence: gate passed 2026-12-10 (driver-verified)
---

# Let code answer for a regime that does not apply, with no model call

Write for an agent with no chat history.

## Read first

- `plans/reg-driven-regimes/spec.md`, requirement R8, and `docs/design/absence-is-never-compliance.md`.
- `agents/runner.py`: the tool modes, and the path on which code writes the narrative after a failed retry.

## Change

- `agents/runner.py`: a new option `skip_model_when_not_applicable` (default `true`). The runner gets the decision record from the evaluator first. When the compliance result is `Not Applicable` and the record has no missing fact and no validation error, the runner makes no model call: code writes the narrative and the templates, as it does today when a model text is rejected. The result says that code wrote it and why, and it has the same structure as a result with a model text.
- A record with a missing fact, with `Unable To Determine` or with a review outcome is never skipped.
- With the option `false`, or with a tool mode in which the model calls the tool, the behavior of today stays. Document in `agents.yaml` how the option and the tool mode go together.
- `tests/test_not_applicable_skip.py` (new), with a fake backend that counts calls: a not-applicable record gives a complete result and zero model calls; a not-applicable record with a missing fact calls the model; the option `false` calls the model; the result of a skipped agent passes the checks of the auditor input.

## Do not change

- A result of an evaluator. `orchestrator/` (step `e01-graph`).

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- 2026-12-09: `python3 -m unittest tests.test_not_applicable_skip && python3 plans/reg-driven-regimes/tools/plan_tool.py suite` exited with 0.
- Open decision for the owner: the skip works only with `tool_mode: seeded`, as this step says. The default is `model`, and no entry of `agents.yaml` sets `seeded`. Thus the shipped batch skips no model call yet. To get requirement R8 in the batch, set `tool_mode: seeded` on the entries of `agents.yaml`. This step did not change the mode of an agent.
- An entry of `agents.yaml` cannot set `skip_model_when_not_applicable`: `orchestrator/launcher.py` does not pass it, and `tests/test_batch_concurrency.py` does not permit the key.
- `SAMPLE` in `tests/test_agent_parity.py` now has HPML and flood cases that apply, so each role calls its model in the parity tests. The opt-in live tests that import `SAMPLE` send these cases too.
- The live-parity check counts a result with `deterministic_not_applicable` as a failed narrative. A live run in seeded mode with a loan that is outside a regime shows this (step `e06-live-check`).
- `tests/test_report_assembly.py` expected narrative prompt version 0.3.0. Step `c05` made it 0.3.1. The test now expects 0.3.1.

## Resume notes

(none)
