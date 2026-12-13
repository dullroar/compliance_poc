---
id: e07-small-corrections
status: done
depends_on: [e06-report-values]
touches:
  - compliance_mcp/cev/*
  - tests/test_cev_evaluator.py
  - tests/fixtures/regimes/cev.json
  - specs/regimes/issues/cev.md
  - compliance_common/templates/catalog/cev.yaml
lane: none
gate: python3 scripts/check_regime_spec.py cev --current && PYTHONPATH=tests python3 -m unittest tests.test_cev_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T00:00:28Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The exceptions, the schema and the threshold record agree with the specification

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-cev/goal.md` and `plans/archive/regaudit-cev/plan.md`.
- `plans/archive/regaudit/reference/audits/cev.md`: the findings CEV-F13, CEV-F14. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/cev.md` and `specs/regimes/issues/cev.md`. The specification decides. Do not change it.
- `compliance_mcp/cev/` and `tests/test_cev_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- `rules.py`: `exceptions_met` lists no exception when no item is real property (probe Q1), and `_exception_documented` gives `unable_to_determine` for the probe P7 (CEV-F14 items 2 and 3).
- `input.schema.json`: a two-letter pattern for the States; reject `fee_appraiser` true with `is_officer_or_employee` true (614.4240(h)); the description of `fee_appraiser` excludes a staff evaluator of another institution under joint management (CEV-F14 items 4 and 5).
- Correct the person of the `fails` case of `tests/fixtures/regimes/cev.json`, who is director, employee and fee appraiser (CEV-F13).
- `pack/thresholds.yaml`: `effective_start` is '1995-01-04', and the note cites 59 FR 46725 and 60 FR 2683. The `source_type` follows suite convention S-4 (`reference_data`) (CEV-F14 items 7 and 9).
- Change the tests of the old start date: the transaction date 1995-01-03 gives `unable_to_determine` with `transaction_date` as a missing fact, and the dates 1995-01-04 and 2005-06-01 compare the values.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export cev` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/cev.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- No file of the regime names the start date 2010-06-24 as the start of the thresholds.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py cev --current && PYTHONPATH=tests python3 -m unittest tests.test_cev_evaluator`
Result: pass (68 tests OK; spec check ok). Date: 2026-12-12.
Changes: evaluator and pack 0.1.7; no exceptions for a loan with no real property; CEV-EXCEPTION-DOCUMENTED gives `unable_to_determine` for an item with no kind; schema pattern for States and fee appraiser/employee rule; fixture person fixed; thresholds start 1995-01-04 with `reference_data`.
The issue file `specs/regimes/issues/cev.md` states the new code start date. No catalog change was needed. CEV-F14 item 8 (`sample_loan.json`) is outside `touches` and stays open.

## Resume notes

(none)
