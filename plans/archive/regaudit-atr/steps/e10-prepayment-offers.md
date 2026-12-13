---
id: e10-prepayment-offers
status: done
depends_on: [e09-prepayment]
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
claimed_at: "2026-12-13T02:58:19Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# A penalty loan that a broker offers, or that is table-funded, needs the record of the alternative offer

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-atr/goal.md` and `plans/archive/regaudit-atr/plan.md`.
- `plans/archive/regaudit/reference/audits/atr.md`, part "Known issues review", and `specs/regimes/issues/atr.md`: the deferred issues "Prepayment penalty offers through a broker or an originator". The audit says that each one gives a wrong answer now.
- `specs/regimes/atr.md` and `specs/regimes/issues/atr.md`. The specification decides. Do not change it.
- `compliance_mcp/atr/` and `tests/test_atr_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add the rules ATR-PREPAY-BROKER and ATR-PREPAY-ORIGINATOR and their five facts to `prepayment_penalty` of the schema, as the specification states them. Both run with the other ATR-PREPAY-* rules and use `_penalty_gate`.
- Add a test for each outcome of each rule - no penalty, channel fact false, each fact true, one fact false, one fact not recorded (`unable_to_determine`), and a failed condition with no consummation date (`review_required`).
- Add the facts to the fixture, so that the fixture case with a penalty still has the result that its test expects.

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

Gate: `python3 scripts/check_regime_spec.py atr --current && PYTHONPATH=tests python3 -m unittest tests.test_atr_evaluator`. Result: both parts pass (68 tests OK). Date: 2026-12-12.
Evaluator and pack version are now 0.1.10. The fixture failing case now has 27 duties, and its test expects 27.

## Resume notes

(none)
