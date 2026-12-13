---
id: e03-start-date-and-fields
status: done
depends_on: [e02-incomplete-application]
touches:
  - compliance_mcp/ecoa/*
  - tests/test_ecoa_evaluator.py
  - tests/fixtures/regimes/ecoa.json
  - specs/regimes/issues/ecoa.md
  - compliance_common/templates/catalog/ecoa.yaml
lane: none
gate: python3 scripts/check_regime_spec.py ecoa --current && PYTHONPATH=tests python3 -m unittest tests.test_ecoa_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T20:59:55Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# A denial of an incomplete application has a start date, and each missing fact has one name and a catalog entry

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-ecoa/goal.md` and `plans/archive/regaudit-ecoa/plan.md`.
- `plans/archive/regaudit/reference/audits/ecoa.md`: the findings ECOA-F05, ECOA-F14. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/ecoa.md` and `specs/regimes/issues/ecoa.md`. The specification decides. Do not change it.
- `compliance_mcp/ecoa/` and `tests/test_ecoa_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- In `_timing`, a denial with no `application_complete_date` uses the two last days of the specification. Add tests for the probe P4 and for a notice between the two last days with `incomplete_matters_applicant_can_complete` true, false and not recorded.
- Split each combined missing-fact name (for example `notice.date / application_complete_date`) so that the record names the one fact that is absent.
- Add a test that resolves each field name that `rules.py` can report to a catalog field entry. Add the entries `notice.date` (rule ECOA-NOTICE-TIMING-COUNTEROFFER), `spouse_signature.required` and `incompleteness_notice.sent`.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export ecoa` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/ecoa.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py ecoa --current && PYTHONPATH=tests python3 -m unittest tests.test_ecoa_evaluator`
Result: both parts pass (43 tests ok). Date: 2026-12-12.

Changes: `EVALUATOR_VERSION` and the pack version are 0.2.3. `_never_complete_denial` gives a denial with no `application_complete_date` the two last days. Each missing fact has one name. The catalog has entries for the split names.

Shared tests were not run (out of scope for this step).

## Resume notes

- The exact `notice.date` entry maps to ECOA-NOTICE-TIMING-COUNTEROFFER, as the step says. ECOA-NOTICE-TIMING also reports `notice.date`, so its missing notice date shows the counteroffer rule. A later step (`c01-catalog`) can decide this.
- The exact `counteroffer.notice_date` entry maps to ECOA-NOTICE-TIMING.
- A not-sent notice with an open period still lists the start-date field as missing (earlier behavior, not changed).
- `tests/fixtures/regimes/ecoa.json` does not exist, so it was not changed.
