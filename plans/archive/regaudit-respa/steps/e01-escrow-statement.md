---
id: e01-escrow-statement
status: done
depends_on: [s08-exemption-result]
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
claimed_at: "2026-12-13T00:53:32Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Each escrow account at settlement has its initial statement test

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-respa/goal.md` and `plans/archive/regaudit-respa/plan.md`.
- `plans/archive/regaudit/reference/audits/respa.md`: the findings RESPA-F01, RESPA-F09, RESPA-F24. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/respa.md`, part "Known issues review", and `specs/regimes/issues/respa.md`: the deferred issues "Other escrow duties that are left out". The audit says that each one gives a wrong answer now.
- `specs/regimes/respa.md` and `specs/regimes/issues/respa.md`. The specification decides. Do not change it.
- `compliance_mcp/respa/` and `tests/test_respa_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Change `_statement_timing` and `_statement_content` in `compliance_mcp/respa/rules.py`, and add the schema facts for the separate document and the (h)(3) items.
- Change the test at `tests/test_respa_evaluator.py:486`. Add tests for probe P5, each new last day, and an analysis on the date of the account (RESPA-F24).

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

- Gate: `python3 scripts/check_regime_spec.py respa --current && PYTHONPATH=tests python3 -m unittest tests.test_respa_evaluator`
- Result: passed (spec check ok, 46 tests OK), run as two separate commands. Date: 2026-12-12.
- `EVALUATOR_VERSION` and the pack version are 0.2.0. New facts: `escrow.payee_with_several_payments` and `escrow.statement_content.{separate_document, part_of_hud_1, identifies_each_payee, shows_each_payment_and_disbursement_date}`.
- Shared tests that may now fail (not run): tests that use `sample_loan.json` or `tests/fixtures/loan_every_regime_fails.json` for respa, because their escrow statement lacks the new facts.

## Resume notes

(none)
