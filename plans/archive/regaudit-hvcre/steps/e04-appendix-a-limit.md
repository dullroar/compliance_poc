---
id: e04-appendix-a-limit
status: done
depends_on: [e03-exposure-date]
touches:
  - compliance_mcp/hvcre/*
  - tests/test_hvcre_evaluator.py
  - tests/fixtures/regimes/hvcre.json
  - specs/regimes/issues/hvcre.md
  - compliance_common/templates/catalog/hvcre.yaml
lane: none
gate: python3 scripts/check_regime_spec.py hvcre --current && PYTHONPATH=tests python3 -m unittest tests.test_hvcre_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T22:18:57Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# HVCRE-EXCL-CAPITAL takes the limit from the pinned Appendix A table and the record shows it

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hvcre/goal.md` and `plans/archive/regaudit-hvcre/plan.md`.
- `plans/archive/regaudit/reference/audits/hvcre.md`: the findings HVCRE-F07, HVCRE-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/hvcre.md`, part "Known issues review", and `specs/regimes/issues/hvcre.md`: the deferred issues "HVCRE-EXCL-CAPITAL Appendix A limit". The audit says that each one gives a wrong answer now.
- `specs/regimes/hvcre.md` and `specs/regimes/issues/hvcre.md`. The specification decides. Do not change it.
- `compliance_mcp/hvcre/` and `tests/test_hvcre_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add the loan category to `capital` in `pack/input.schema.json`, put the six limits of the pinned table in `pack/thresholds.yaml`, and take the limit in `rules.py` from the table.
- Write the loan category, the limit used and its source to `hvcre_evaluation` and `pack/decision-record.schema.json`.
- Add tests for each category, for a missing category, for the limit of the final phase, and for the probe P3 of the "Known issues review" (limit 100, source "x").
- Suite convention S-4 (HVCRE-F15): set `source_type` in `thresholds.yaml` and the type of `pack-hvcre-thresholds` in the manifest to `reference_data`. The citation names paragraphs (2)(i)(A), (2)(iv)(B), (2)(v) and (3) of the definition and Table A of Appendix A.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export hvcre` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/hvcre.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The probe P3 no longer gives `applies`.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py hvcre --current && PYTHONPATH=tests python3 -m unittest tests.test_hvcre_evaluator`. Result: passed (47 tests). Date: 2026-12-12.
Shared files that can now fail: `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json` may still hold `capital.ltv_limit`. The closing steps of plan `regaudit` repair them. The catalog entry for `capital.loan_category` is added. The facts `value_basis` are left to step e05.

## Resume notes

(none)
