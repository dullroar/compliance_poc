---
id: e02-consumer-purpose
status: done
depends_on: [e01-hardware-and-cites]
touches:
  - compliance_mcp/esign/*
  - tests/test_esign_evaluator.py
  - tests/fixtures/regimes/esign.json
  - specs/regimes/issues/esign.md
  - compliance_common/templates/catalog/esign.yaml
lane: none
gate: python3 scripts/check_regime_spec.py esign --current && PYTHONPATH=tests python3 -m unittest tests.test_esign_evaluator
requirements: [R2]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T03:22:37Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The coverage rule reads the individual and the primary purpose of the loan

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-esign/goal.md` and `plans/archive/regaudit-esign/plan.md`.
- `plans/archive/regaudit/reference/audits/esign.md`: the findings ESIGN-F01, ESIGN-F17. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/esign.md` and `specs/regimes/issues/esign.md`. The specification decides. Do not change it.
- `compliance_mcp/esign/` and `tests/test_esign_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Replace `recipient_is_consumer` in `compliance_mcp/esign/pack/input.schema.json` with `recipient_is_individual` and `primary_purpose`, each with a description in the words of 15 U.S.C. 7006(1). Change `_coverage` in `compliance_mcp/esign/rules.py` to the outcomes of the specification.
- Change CoverageTests and `tests/fixtures/regimes/esign.json`. Add `test_an_agricultural_loan_to_an_individual_is_not_covered` (probe P13: `does_not_apply`, result Not Applicable), `test_a_business_purpose_is_not_covered` and `test_no_recorded_purpose_is_unable`.
- Replace the catalog field entry `recipient_is_consumer` with entries for the two new facts, so that `test_each_missing_fact_has_words` passes.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export esign` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/esign.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py esign --current && PYTHONPATH=tests python3 -m unittest tests.test_esign_evaluator`. Result: passed (57 tests OK). Date: 2026-12-12.
Shared files `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json` still hold `recipient_is_consumer`. Tests that read them can fail until the closing steps of plan `regaudit` repair them.

## Resume notes

(none)
