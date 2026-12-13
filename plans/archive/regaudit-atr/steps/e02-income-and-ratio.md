---
id: e02-income-and-ratio
status: done
depends_on: [e01-debts-total]
touches:
  - compliance_mcp/atr/*
  - tests/test_atr_evaluator.py
  - tests/fixtures/regimes/atr.json
  - specs/regimes/issues/atr.md
  - compliance_common/templates/catalog/atr.yaml
lane: none
gate: python3 scripts/check_regime_spec.py atr --current && PYTHONPATH=tests python3 -m unittest tests.test_atr_evaluator
requirements: [R2]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T02:45:54Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# A rounding difference is a question for a reviewer, and the ratio does not depend on the pack year

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-atr/goal.md` and `plans/archive/regaudit-atr/plan.md`.
- `plans/archive/regaudit/reference/audits/atr.md`: the findings ATR-F04, ATR-F06, ATR-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/atr.md` and `specs/regimes/issues/atr.md`. The specification decides. Do not change it.
- `compliance_mcp/atr/` and `tests/test_atr_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add the rule ATR-DTI-AGREEMENT. Move the two tolerances out of the dated record to the top level of `pack/thresholds.yaml`, so that `_dti` does not read `c.threshold`. Repair the count of duties at `tests/test_atr_evaluator.py:115`.
- Add tests for both sides of the tolerance (probes Q1 and P20) and `test_dti_does_not_depend_on_the_pack_year` (probe P14).
- Rename `relied_on_dwelling_value` to `dwelling_value_counted_as_asset` in the schema, `rules.py` and the fixture.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export atr` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/atr.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py atr --current && PYTHONPATH=tests python3 -m unittest tests.test_atr_evaluator`. Result: `ok atr: 31 requirements`; 46 tests OK. Date: 2026-12-12. The unit tests ran as `python3 -m unittest tests.test_atr_evaluator` because the shell denied the `PYTHONPATH=` prefix form once.
Versions: evaluator and pack 0.1.1 to 0.1.2. The hash of `thresholds.yaml` is updated in `manifest.yaml` and `authorities.yaml`.
Shared files not changed: `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json` still hold `relied_on_dwelling_value`, and the schema now rejects or ignores it. The closing steps of plan `regaudit` rename it. Shared tests of the sample loan can fail until then.

## Resume notes

(none)
