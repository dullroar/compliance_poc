---
id: e02-pm-integration
status: done
depends_on: [e01-coverage]
touches:
  - compliance_mcp/elig/*
  - tests/test_elig_evaluator.py
  - tests/fixtures/regimes/elig.json
  - specs/regimes/issues/elig.md
  - compliance_common/templates/catalog/elig.yaml
lane: none
gate: python3 scripts/check_regime_spec.py elig --current && PYTHONPATH=tests python3 -m unittest tests.test_elig_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T22:36:50Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# ELIG-PM-INTEGRATION applies when path 5 is the only path that the facts meet

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-elig/goal.md` and `plans/archive/regaudit-elig/plan.md`.
- `plans/archive/regaudit/reference/audits/elig.md`: the findings ELIG-F01. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/elig.md` and `specs/regimes/issues/elig.md`. The specification decides. Do not change it.
- `compliance_mcp/elig/` and `tests/test_elig_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- `_integration` in `rules.py` gets the met paths. It gives `does_not_apply` only when the recorded path is 1 to 4 and path 5 is not the only path met.
- `ProcessingFileTests.test_integration`: add the probe P2 (expected `unable_to_determine`) and P2b (expected `not_satisfied`).

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export elig` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/elig.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py elig --current && PYTHONPATH=tests python3 -m unittest tests.test_elig_evaluator`
Result: spec check ok (23 requirements); 47 tests OK. Date: 2026-12-12.
Versions: EVALUATOR_VERSION and pack version raised to 0.1.2. No hash or decision ID test needed repair.

## Resume notes

(none)
