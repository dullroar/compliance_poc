---
id: e03-exposure-date
status: done
depends_on: [e02-precedence-and-result]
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
claimed_at: "2026-12-12T22:17:42Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The date rules read the exposure date, and the FCA implementation date is a policy rule of the pack

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hvcre/goal.md` and `plans/archive/regaudit-hvcre/plan.md`.
- `plans/archive/regaudit/reference/audits/hvcre.md`: the findings HVCRE-F13. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/hvcre.md` and `specs/regimes/issues/hvcre.md`. The specification decides. Do not change it.
- `compliance_mcp/hvcre/` and `tests/test_hvcre_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add `material_change_after_closing` (boolean or null) and `material_change_date` (date or null) to `pack/input.schema.json`. In `rules.py`, compute the exposure date and give HVCRE-EFFECTIVE the three outcomes of the specification.
- Add the pack file `policy.yaml` (source type `institution_policy`, listed in `pack/manifest.yaml`) with `implementation_date: '2026-01-01'` and the name, the date and the URL of the FCA memorandum from the issue file.
- Add the rule HVCRE-IMPLEMENTATION (basis `institution_policy`) after HVCRE-EFFECTIVE. `does_not_apply` gives Non-HVCRE and Not Applicable. When a date rule is `unable_to_determine`, the other rules run, and the classification is not more favorable than Potential HVCRE.
- Add tests: the closing dates 2024-12-31, 2025-01-01, 2025-12-31 and 2026-01-01 with no material change; a loan of 2024 with a material change in 2026 (both rules `applies`); the same loan with the fact not recorded, and with no date (`unable_to_determine`).
- Change the base case of `tests/test_hvcre_evaluator.py` from the closing date 2025-06-01 to 2026-06-01, so that the other tests still reach the definition. The catalog field entries of the two new facts have `route: refer`.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export hvcre` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/hvcre.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- `sample_loan.json`, `tests/fixtures/loan_every_regime_fails.json` and the shared tests. The parent plan adds the new fact and moves the closing date there.
- A file outside `touches`. The gate command.

## Done when

- A loan that closed on 2025-06-30 with no material change is Non-HVCRE by HVCRE-IMPLEMENTATION, and its rule result has the basis `institution_policy`.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py hvcre --current && PYTHONPATH=tests python3 -m unittest tests.test_hvcre_evaluator`. Result: both parts passed (42 tests OK). Date: 2026-12-12.

Notes: `tests/fixtures/regimes/hvcre.json` does not exist, so it is unchanged. Two old tests changed: a loan of 2024-12-31 now needs `material_change_after_closing=False` to be Non-HVCRE, because the specification says an unrecorded fact never gives `does_not_apply`. Shared tests that use the old closing date can fail until the closing steps of plan `regaudit` run.

## Resume notes

(none)
