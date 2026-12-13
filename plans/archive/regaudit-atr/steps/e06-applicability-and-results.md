---
id: e06-applicability-and-results
status: done
depends_on: [e05-other-verification]
touches:
  - compliance_mcp/atr/*
  - tests/test_atr_evaluator.py
  - tests/fixtures/regimes/atr.json
  - specs/regimes/issues/atr.md
  - compliance_common/templates/catalog/atr.yaml
lane: none
gate: python3 scripts/check_regime_spec.py atr --current && PYTHONPATH=tests python3 -m unittest tests.test_atr_evaluator
requirements: [R2]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T02:52:37Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The right rules run, and a qualified mortgage or a claimed refinance with a paragraph (c) finding is a question for a reviewer

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-atr/goal.md` and `plans/archive/regaudit-atr/plan.md`.
- `plans/archive/regaudit/reference/audits/atr.md`: the findings ATR-F08, ATR-F10, ATR-F19. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/atr.md`, part "Known issues review", and `specs/regimes/issues/atr.md`: the deferred issues "Safe harbor and presumption of compliance", "Refinancing of a non-standard mortgage". The audit says that each one gives a wrong answer now.
- `specs/regimes/atr.md` and `specs/regimes/issues/atr.md`. The specification decides. Do not change it.
- `compliance_mcp/atr/` and `tests/test_atr_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add `permanent_phase_in_this_case` to the schema and `_repayment`. Run `_refinance` only when the loan is not exempt from repayment ability.
- Change `_compliance_result` for the result mapping of the two class 3 issues. The higher-priced test of the mapping reads `underwriting.maximum_rate_first_five_years` when the rate can change (ATR-F19).
- Add `test_exempt_loan_does_not_run_the_refinance_rule` (probes P4a, P4b), a test for probe P10, `test_general_qm_with_a_paragraph_c_finding_is_a_potential_issue` (probes Q2, Q3) and `test_claimed_refinance_with_a_paragraph_c_finding_is_review_required` (probe P22c).

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export atr` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/atr.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py atr --current && PYTHONPATH=tests python3 -m unittest tests.test_atr_evaluator`. Result: both parts pass (61 tests, OK; run without the `PYTHONPATH` prefix because the shell denied the prefix). Date: 2026-12-12.

## Resume notes

- The step text says the higher-priced test reads `underwriting.maximum_rate_first_five_years`. The specification (line 37) says it reads the APR at the maximum rate. I built the specification: `_higher_priced` reads `apr_at_maximum_rate` when `rate_can_change_in_first_five_years` is true. A missing value means the test is not met, so no relief.
- Not done (later steps): the `does_not_apply` outcome of `ATR-APPLIES-REFINANCE` for a payment reduction of 10 percent or more, the `agency` and `seasoned` designations, and the status rule of suite convention S-1.
- Pack version and `EVALUATOR_VERSION` are 0.1.6.
