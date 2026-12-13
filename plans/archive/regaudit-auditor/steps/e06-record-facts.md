---
id: e06-record-facts
status: done
depends_on: [e05-rule-ids]
touches:
  - compliance_mcp/auditor/*
  - tests/test_auditor_evaluator.py
  - tests/fixtures/regimes/auditor.json
  - specs/regimes/issues/auditor.md
  - compliance_common/templates/catalog/auditor.yaml
lane: none
gate: python3 scripts/check_regime_spec.py auditor --current && PYTHONPATH=tests python3 -m unittest tests.test_auditor_evaluator
requirements: [R2]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T06:23:58Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The record has a valid evaluation date, the loan file case ID, the checks that did not run and the authority check

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-auditor/goal.md` and `plans/archive/regaudit-auditor/plan.md`.
- `plans/archive/regaudit/reference/audits/auditor.md`: the findings AUD-F07, AUD-F08, AUD-F19. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/auditor.md`, part "Known issues review", and `specs/regimes/issues/auditor.md`: the deferred issues "Checks that do not run". The audit says that each one gives a wrong answer now.
- `specs/regimes/auditor.md` and `specs/regimes/issues/auditor.md`. The specification decides. Do not change it.
- `compliance_mcp/auditor/` and `tests/test_auditor_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Make `adapter.py:49-52` pass `case_information.review_date` as `review_date`, and remove `DATE_KEYS` from `rules.py:224-225`. Add `test_a_bad_date_in_a_case_does_not_stop_the_audit`.
- AUD-CASE-ID compares the loan file case ID (`rules.py:179`). Add `test_the_loan_file_case_id_is_compared`.
- Record each check that did not run in `auditor_evaluation` (`rules.py`, `pack/decision-record.schema.json`, `adapter.extras`). Add `test_a_check_with_one_value_is_recorded_as_not_run`.
- Add the fourth condition of AUD-AUTHORITY (`rules.py:117-139`) and the test of probe A1.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export auditor` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/auditor.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py auditor --current` gave `ok auditor: 30 requirements`. `PYTHONPATH=tests python3 -m unittest tests.test_auditor_evaluator` ran 71 tests, OK (run as `env PYTHONPATH=tests ...` because the shell refused the plain prefix form). Date: 2026-12-12.

## Resume notes

- The record lists each check that did not run in `auditor_evaluation.checks_not_run`. Only the comparisons that read a table of values (`_compare`) and the evaluation date are listed. A rule whose run condition is false (for example AUD-DEMOGRAPHICS, AUD-RATE-SPREAD, AUD-SCOPE) is not listed.
- The narrative count of the checks that did not run is not built here: the narrative code is in `compliance_common/`, outside `touches`. A later step must state the count.
- A bad or absent `review_date` gives `evaluation_date: null` in the record (the base record code needs a date, so the evaluator overwrites it).
- Shared tests may fail because `DATE_KEYS` is gone: the adapter now keeps only the fields of the table of shared facts and `CASE_FIELDS`. Not checked outside this regime.
