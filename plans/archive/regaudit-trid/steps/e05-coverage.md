---
id: e05-coverage
status: done
depends_on: [e04-failed-cure]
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
claimed_at: "2026-12-12T16:07:22Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# TRID-SCOPE tests the natural person and the partial exemption of 1026.3(h), and the window starts on 2018-10-01

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-trid/goal.md` and `plans/archive/regaudit-trid/plan.md`.
- `plans/archive/regaudit/reference/audits/trid.md`: the findings TRID-F05, TRID-F07, TRID-F16. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/trid.md` and `specs/regimes/issues/trid.md`. The specification decides. Do not change it.
- `compliance_mcp/trid/` and `tests/test_trid_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add the natural-person fact and the fact of 1026.3(h) to `input.schema.json` and to TRID-SCOPE in `rules.py`, with the outcomes of the specification.
- Add the catalog field entries, a test for each outcome (recorded true, recorded false, not recorded, a trust), and the test of TRID-F16 item 10. Add the new fact to `tests/fixtures/regimes/trid.json` where a case needs it.
- `thresholds.yaml`: `effective_start: "2018-10-01"`, and the `authority_note` names both dates; update its hash in `manifest.yaml`. TRID-APPLICATION-WINDOW in `rules.py` has the basis `regulatory`, and its message names the period: before 2015-10-03, or from 2015-10-03 to 2018-09-30.
- Tests: `test_pre_trid_applications_are_not_guessed` stays; an application of 2018-09-30 gives TRID-APPLICATION-WINDOW `unable_to_determine` and no other rule; an application of 2018-10-01 is decided. Update the catalog entry and the field entry `application_received_date`.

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

Gate: `python3 scripts/check_regime_spec.py trid --current && PYTHONPATH=tests python3 -m unittest tests.test_trid_evaluator`. Result: both parts pass (61 tests). Date: 2026-12-12.
Evaluator and pack version 0.2.5. `tests/fixtures/regimes/trid.json` does not exist, so no change was made there.

## Resume notes

(none)
