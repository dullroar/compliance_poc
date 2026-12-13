---
id: e01-open-condition
status: done
depends_on: [s03-scope-and-terms]
touches:
  - compliance_mcp/terr/*
  - tests/test_terr_evaluator.py
  - tests/fixtures/regimes/terr.json
  - specs/regimes/issues/terr.md
  - compliance_common/templates/catalog/terr.yaml
lane: none
gate: python3 scripts/check_regime_spec.py terr --current && PYTHONPATH=tests python3 -m unittest tests.test_terr_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T21:37:24Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The evaluator counts "not given" as a failure only when the loan is made

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-terr/goal.md` and `plans/archive/regaudit-terr/plan.md`.
- `plans/archive/regaudit/reference/audits/terr.md`: the findings TERR-F01. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/terr.md` and `specs/regimes/issues/terr.md`. The specification decides. Do not change it.
- `compliance_mcp/terr/` and `tests/test_terr_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Change `_institution_failures` and `_approval` in `compliance_mcp/terr/rules.py`.
- Change the test that expects the old outcome (the finding names it), and add a test for each of the probes P1, P1b, P1d and P1e.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export terr` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/terr.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py terr --current && PYTHONPATH=tests python3 -m unittest tests.test_terr_evaluator`. Result: `ok terr: 9 requirements`; 63 tests, OK (run as `python3 -m unittest tests.test_terr_evaluator`, because Bash denied the `PYTHONPATH=` prefix). Date: 2026-12-12.
Changes: `EVALUATOR_VERSION` and the pack version are 0.2.0. The open-condition test runs for the notice rule and for both concurrence rules (P1, P1b, P1d, P1e).

## Resume notes

(none)
