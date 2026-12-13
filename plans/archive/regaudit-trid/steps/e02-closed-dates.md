---
id: e02-closed-dates
status: done
depends_on: [e01-receipt-evidence]
touches:
  - compliance_mcp/trid/*
  - tests/test_trid_evaluator.py
  - tests/fixtures/regimes/trid.json
  - specs/regimes/issues/trid.md
  - compliance_common/templates/catalog/trid.yaml
lane: none
gate: python3 scripts/check_regime_spec.py trid --current && PYTHONPATH=tests python3 -m unittest tests.test_trid_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T16:03:08Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# A holiday inside the three creditor business days is not guessed

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-trid/goal.md` and `plans/archive/regaudit-trid/plan.md`.
- `plans/archive/regaudit/reference/audits/trid.md`: the findings TRID-F03, TRID-F16, TRID-F17. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/trid.md` and `specs/regimes/issues/trid.md`. The specification decides. Do not change it.
- `compliance_mcp/trid/` and `tests/test_trid_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- `rules.py` (`_Ctx`, `_loan_estimate`): when `creditor_closed_dates` is not recorded and a pack holiday is inside the count, compute the deadline both ways; when the outcome changes, TRID-LE-3DAY gives `unable_to_determine` with that missing fact.
- Add the schema descriptions of `creditor_open_days` and `creditor_closed_dates`, and the catalog field entry `creditor_closed_dates`.
- TRID-F17 item 2: a Loan Estimate dated before the application gives `unable_to_determine` with the reason "conflicting evidence".
- Tests: `test_holiday_inside_the_three_creditor_days_is_not_guessed` (probe P1a), probe P1b with the closed date, item 2 of TRID-F17 (probe P11), and TRID-F16 items 1, 2 (probe P12) and 3.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export trid` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/trid.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py trid --current && PYTHONPATH=tests python3 -m unittest tests.test_trid_evaluator`
Result: pass (46 tests OK). Date: 2026-12-12.
Evaluator version and pack version are 0.2.2.

## Resume notes

(none)
- The recorded `creditor_closed_dates` list, also an empty list, turns off the holiday check. A holiday that falls on a Saturday is not moved to the Friday for the holiday check, as in the calendar.
- No change to `specs/regimes/trid.md`. The specification does not yet name `creditor_closed_dates`; step `s03-business-days` of this plan holds that change.
