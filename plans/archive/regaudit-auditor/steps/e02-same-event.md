---
id: e02-same-event
status: done
depends_on: [e01-not-clean-result]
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
claimed_at: "2026-12-13T06:15:11Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The amount, date and pricing checks read each field of the table of shared facts

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-auditor/goal.md` and `plans/archive/regaudit-auditor/plan.md`.
- `plans/archive/regaudit/reference/audits/auditor.md`: the findings AUD-F02, AUD-F03, AUD-F04. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/auditor.md`, part "Known issues review", and `specs/regimes/issues/auditor.md`: the deferred issues "AUD-DATES decision date". The audit says that each one gives a wrong answer now.
- `specs/regimes/auditor.md` and `specs/regimes/issues/auditor.md`. The specification decides. Do not change it.
- `compliance_mcp/auditor/` and `tests/test_auditor_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Change `rules.py:165-178` to read the fields from the table of shared facts in `pack/audit-policy.yaml`, with the decision date comparison.
- Make `adapter.py` pass each case field that the table names. Plan `regaudit` made the audit input hold only what a rule reads.
- Add one test for each new field, for example `test_the_atr_loan_amount_is_compared`. Set the ATR date of test line 252 to a date that agrees, and keep the ATR pack year by another means.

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

Gate: `python3 scripts/check_regime_spec.py auditor --current && PYTHONPATH=tests python3 -m unittest tests.test_auditor_evaluator`
Result: both commands pass (spec: 30 requirements; tests: 51 tests OK). Date: 2026-12-12.
Versions: `EVALUATOR_VERSION` and the pack version are 0.3.2.
The sample loan gives the CEV and ELIG `transaction_date` as the closing date. The audit tests set it to the decision date in the audit view only (`decision_dates_agree`). Plan `regaudit` repairs `sample_loan.json`. A shared test that audits the sample loan can now show an AUD-DATES decision date finding.

## Resume notes

(none)
