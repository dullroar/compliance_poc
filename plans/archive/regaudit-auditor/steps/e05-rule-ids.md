---
id: e05-rule-ids
status: done
depends_on: [e04-shared-gap]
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
claimed_at: "2026-12-13T06:21:48Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Each comparison has its own rule ID, and the explained results name real HMDA rules

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-auditor/goal.md` and `plans/archive/regaudit-auditor/plan.md`.
- `plans/archive/regaudit/reference/audits/auditor.md`: the findings AUD-F09, AUD-F16. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/auditor.md` and `specs/regimes/issues/auditor.md`. The specification decides. Do not change it.
- `compliance_mcp/auditor/` and `tests/test_auditor_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Give each comparison of AUD-PRICING, AUD-DATES and AUD-SHARED-GAP the rule ID of the specification, in `rules.py`, the catalog entries and the tests.
- Change `EXPLAINS` in `rules.py:40` to the rule IDs of the specification, and test lines 59-63 to assert that `HMDA-LAR-12` and `HMDA-LAR-10` are absent from the isolated summary.
- The entry `HMDA-LAR-FIELDS` of `tests/test_response_catalog.py:26-27` is in a shared test. Name it under "Record" for plan `regaudit`.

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
Result: spec check ok (30 requirements); 65 tests OK (run as `python3 -m unittest tests.test_auditor_evaluator`). Date: 2026-12-12.
Changes: seven rule IDs in `rules.py` and the catalog (`AUD-PRICING-*`, `AUD-DATES-*`); `EXPLAINS` names `HMDA-LAR-12` and `HMDA-LAR-10`; `EVALUATOR_VERSION` and pack version 0.3.5.
Shared test `tests/test_response_catalog.py:26-27` (`HMDA-LAR-FIELDS` in `NEVER_EMITTED`): not changed. Plan `regaudit` must remove it.

## Resume notes

(none)
