---
id: e04-third-party-records
status: done
depends_on: [e03-annual-amounts]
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
claimed_at: "2026-12-13T02:49:12Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# A record that a third party reviewed is a third-party record

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-atr/goal.md` and `plans/archive/regaudit-atr/plan.md`.
- `plans/archive/regaudit/reference/audits/atr.md`: the findings ATR-F03, ATR-F19. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/atr.md` and `specs/regimes/issues/atr.md`. The specification decides. Do not change it.
- `compliance_mcp/atr/` and `tests/test_atr_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add `record_reviewed_by` to the three record places of `input.schema.json`, add `mortgage_broker_agent` to the party enum, make `record_type` an enum of the words that the specification lists, and change `_third_party`.
- Add `test_reviewed_record_is_a_third_party_record` (probe P6), a test for a record with no third-party reviewer, and a test for a filed tax return that the consumer prepared (probe Q4).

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

Gate: `python3 scripts/check_regime_spec.py atr --current && PYTHONPATH=tests python3 -m unittest tests.test_atr_evaluator`. Result: both pass (53 tests OK). Date: 2026-12-12.

## Resume notes

- `record_type` is now a schema enum. A word outside the list fails the input schema (a validation error), so the "unable_to_determine" outcome of the specification applies only to a missing `record_type`. The step tests state this.
- A record of type `other_record` or a non-employment `creditor_employee_record` with a preparer from the own-party group and no `record_reviewed_by` gives `unable_to_determine` (the fact is missing). Record `none` for "no reviewer".
- Evaluator and pack version are 0.1.4.
- Shared files (`sample_loan.json`, `tests/fixtures/loan_every_regime_fails.json`) were not checked for old record words; the closing steps of `regaudit` repair them.
