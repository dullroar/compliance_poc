---
id: e08-coverage-result
status: done
depends_on: [e07-disclosure-record]
touches:
  - compliance_mcp/respa/*
  - tests/test_respa_evaluator.py
  - tests/fixtures/regimes/respa.json
  - specs/regimes/issues/respa.md
  - compliance_common/templates/catalog/respa.yaml
lane: none
gate: python3 scripts/check_regime_spec.py respa --current && PYTHONPATH=tests python3 -m unittest tests.test_respa_evaluator
requirements: [R2]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T01:03:37Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Coverage reads the creditor condition and the refinancing limits, and an uncovered failure is not Non-Compliant

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-respa/goal.md` and `plans/archive/regaudit-respa/plan.md`.
- `plans/archive/regaudit/reference/audits/respa.md`: the findings RESPA-F10, RESPA-F11, RESPA-F22, RESPA-F24. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/respa.md` and `specs/regimes/issues/respa.md`. The specification decides. Do not change it.
- `compliance_mcp/respa/` and `tests/test_respa_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- RESPA-F10: add the kind `change_not_a_refinancing` and the facts `transaction.same_lender`, `transaction.refinancing_exclusion` (one value for each of the five paragraphs) and `transaction.exclusion_conditions_met` to the schema. Change `_transaction` to the outcomes of the specification.
- Add the two creditor facts of RESPA-F11 and change `_lender`.
- Change the mapping in `rules.py:649-692` for RESPA-F22.
- Add tests for probes P1 and P10 in `ClassificationTests` and `LenderTests`, and the coverage cases of RESPA-F24 (a construction loan of 23 months, a home 25 months after settlement).
- Add tests for RESPA-F10: a renewal with the same lender and conditions met (`does_not_apply`, Not Covered), the same change with a new lender (`applies`), and the kind with no recorded exclusion (`unable_to_determine`).

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export respa` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/respa.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
