---
id: e06-appraisal-exemptions
status: done
depends_on: [e05-prior-sale-source]
touches:
  - compliance_mcp/hpml/*
  - tests/test_hpml_evaluator.py
  - tests/fixtures/regimes/hpml.json
  - specs/regimes/issues/hpml.md
  - compliance_common/templates/catalog/hpml.yaml
lane: none
gate: python3 scripts/check_regime_spec.py hpml --current && PYTHONPATH=tests python3 -m unittest tests.test_hpml_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T15:45:04Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# A small credit amount or refinance exemption counts only with its amount or criteria

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hpml/goal.md` and `plans/archive/regaudit-hpml/plan.md`.
- `plans/archive/regaudit/reference/audits/hpml.md`, part "Known issues review", and `specs/regimes/issues/hpml.md`: the deferred issues "HPML-APPRAISAL exemption amounts and criteria". The audit says that each one gives a wrong answer now.
- `specs/regimes/hpml.md` and `specs/regimes/issues/hpml.md`. The specification decides. Do not change it.
- `compliance_mcp/hpml/` and `tests/test_hpml_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add the pack value file of the small credit amounts by year that the specification names, from the pinned comment 35(c)(2)(ii)-3, with its manifest entry. `_exemption` compares the principal obligation with the amount of the consummation year.
- `input.schema.json`: add the three refinance criteria of (c)(2)(vii)(A) to (C) as facts. An unrecorded amount or criterion gives `unable_to_determine`.
- Add tests for probes P2 (`small_credit_amount` on a 400,000 loan) and P3 (`refinance` with no criteria), and extend `HPMLObligationTests.test_exemption_conditions`.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export hpml` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/hpml.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py hpml --current && PYTHONPATH=tests python3 -m unittest tests.test_hpml_evaluator`
Result: both parts passed (59 tests OK), 2026-12-12.
Version: EVALUATOR_VERSION and pack 0.3.5. Pack file `appraisal_exemption_amounts.yaml` (2015 to 2026, comment 35(c)(2)(ii)-3).
New facts: `refinance_credit_risk_criterion_met`, `refinance_payment_criterion_met`, `refinance_proceeds_criterion_met`.

## Resume notes

(none)
