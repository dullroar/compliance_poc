---
id: e05-value-basis
status: done
depends_on: [e04-appendix-a-limit]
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
claimed_at: "2026-12-12T22:20:07Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The capital exclusion tests the basis of the value, rejects a zero value and names the missing field

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hvcre/goal.md` and `plans/archive/regaudit-hvcre/plan.md`.
- `plans/archive/regaudit/reference/audits/hvcre.md`: the findings HVCRE-F11, HVCRE-F12. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/hvcre.md`, part "Known issues review", and `specs/regimes/issues/hvcre.md`: the deferred issues "HVCRE-EXCL-CAPITAL appraisal and evaluation rules". The audit says that each one gives a wrong answer now.
- `specs/regimes/hvcre.md` and `specs/regimes/issues/hvcre.md`. The specification decides. Do not change it.
- `compliance_mcp/hvcre/` and `tests/test_hvcre_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add the facts for the basis of the value and the 614.4260(c) permission to `capital` in the schema and to HVCRE-EXCL-CAPITAL in `rules.py`.
- Test `as_completed_value_not_available` with `is None`, and report the one missing field of `ltv_ratio` and `ltv_limit` (`rules.py:148-164`). The catalog patterns `capital.ltv_ratio**` and `capital.as_completed_value**` still match.
- Set `exclusiveMinimum` 0 for `as_completed_value`, `as_is_value` and `ltv_limit`. Add one test for each change.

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

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py hvcre --current && PYTHONPATH=tests python3 -m unittest tests.test_hvcre_evaluator`
Result: both parts pass (53 tests) on 2026-12-12. Evaluator and pack version are 0.7.0.

Notes:
- `ltv_limit` left the schema in step e04, so `exclusiveMinimum` applies to `as_completed_value` and `as_is_value` only. The single-field report for `ltv_ratio` and `loan_category` was already in place; a test now covers it.
- `CAPITAL` in the tests now holds `value_basis: appraisal`. The specification makes an unrecorded basis `unable_to_determine`. The expected outcomes of the old tests did not change.
- Shared loan files hold no `value_basis`, so shared tests that expect the capital exclusion to apply can fail. The closing steps of plan `regaudit` repair them.
- The permission fact is a supplied fact. The evaluator does not test the seven conditions of 614.4260(c).

## Resume notes

(none)
