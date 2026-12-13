---
id: e03-conflicting-facts
status: done
depends_on: [e02-open-periods]
touches:
  - compliance_mcp/hpml/*
  - tests/test_hpml_evaluator.py
  - tests/fixtures/regimes/hpml.json
  - specs/regimes/issues/hpml.md
  - compliance_common/templates/catalog/hpml.yaml
lane: none
gate: python3 scripts/check_regime_spec.py hpml --current && PYTHONPATH=tests python3 -m unittest tests.test_hpml_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T15:40:59Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Conflicting appraisal facts and a limit below the baseline give unable_to_determine

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hpml/goal.md` and `plans/archive/regaudit-hpml/plan.md`.
- `plans/archive/regaudit/reference/audits/hpml.md`: the findings HPML-F02, HPML-F13. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/hpml.md` and `specs/regimes/issues/hpml.md`. The specification decides. Do not change it.
- `compliance_mcp/hpml/` and `tests/test_hpml_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- `_copy`: `appraisal_performed: false` together with a written appraisal in `second_appraisal.appraisals` gives `unable_to_determine`. Add the probe of HPML-F02 to `HPMLCopyTests`.
- `_limit`: a supplied limit lower than the pinned baseline of the year gives `unable_to_determine` for a loan above the baseline. Add the probe of HPML-F13 to `HPMLSpreadFactTests`.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export hpml` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/hpml.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- `test_supplied_limit_below_the_baseline_changes_nothing`: a loan at or below the baseline still uses the pinned baseline.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py hpml --current && PYTHONPATH=tests python3 -m unittest tests.test_hpml_evaluator`. Result: both parts passed (55 tests). Date: 2026-12-12. Evaluator and pack version are 0.3.2.

## Resume notes

(none)
