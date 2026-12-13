---
id: e04-applicability-facts
status: done
depends_on: [e03-item-ten]
touches:
  - compliance_mcp/hmda/*
  - tests/test_hmda_evaluator.py
  - tests/fixtures/regimes/hmda.json
  - specs/regimes/issues/hmda.md
  - compliance_common/templates/catalog/hmda.yaml
lane: none
gate: python3 scripts/check_regime_spec.py hmda --current && PYTHONPATH=tests python3 -m unittest tests.test_hmda_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T20:21:26Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# A reverse mortgage, Regulation Z or assumption fact that is not recorded leaves the item open

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hmda/goal.md` and `plans/archive/regaudit-hmda/plan.md`.
- `plans/archive/regaudit/reference/audits/hmda.md`: the findings HMDA-F04, HMDA-F17. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/hmda.md`, part "Known issues review", and `specs/regimes/issues/hmda.md`: the deferred issues "HMDA-RATE-SPREAD applicability facts not recorded". The audit says that each one gives a wrong answer now.
- `specs/regimes/hmda.md` and `specs/regimes/issues/hmda.md`. The specification decides. Do not change it.
- `compliance_mcp/hmda/` and `tests/test_hmda_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Change `rules.py` (lines 165-166), `lar.py` (lines 421 and 449) so that a fact not recorded gives `unable_to_determine` with the field in `missing_facts`, and the business purpose conflict of the specification.
- Make HMDA-RATE-SPREAD and item 12 agree with the specification for a valid partial exemption with a wrong rate spread (probe3 B of HMDA-F17).
- The base `case()` records the three facts. Add `test_applicability_facts_not_recorded_leave_the_items_open` with one case for each fact, and the probe of the deferred issue.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export hmda` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/hmda.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py hmda --current && PYTHONPATH=tests python3 -m unittest tests.test_hmda_evaluator`. Result: spec check ok (58 requirements); 64 tests OK. Date: 2026-12-12.
Version raised to 0.3.4 (evaluator and manifest). No catalog change was needed: no new rule or input field.

## Resume notes

(none)
