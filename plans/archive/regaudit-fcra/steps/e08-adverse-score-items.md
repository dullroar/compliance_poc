---
id: e08-adverse-score-items
status: done
depends_on: [e07-affiliate-conditions]
touches:
  - compliance_mcp/fcra/*
  - tests/test_fcra_evaluator.py
  - tests/fixtures/regimes/fcra.json
  - specs/regimes/issues/fcra.md
  - compliance_common/templates/catalog/fcra.yaml
lane: none
gate: python3 scripts/check_regime_spec.py fcra --current && PYTHONPATH=tests python3 -m unittest tests.test_fcra_evaluator
requirements: [R2]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T02:19:00Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# FCRA-ADVERSE-SCORE tests each item of 15 U.S.C. 1681g(f)(1)(B) to (E)

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-fcra/goal.md` and `plans/archive/regaudit-fcra/plan.md`.
- `plans/archive/regaudit/reference/audits/fcra.md`, part "Known issues review", and `specs/regimes/issues/fcra.md`: the deferred issues "Content of 15 U.S.C. 1681g(f)(1)". The audit says that each one gives a wrong answer now.
- `specs/regimes/fcra.md` and `specs/regimes/issues/fcra.md`. The specification decides. Do not change it.
- `compliance_mcp/fcra/` and `tests/test_fcra_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- In `pack/input.schema.json`, replace `adverse_action_notice.score_information_complete` with one fact for each item, in the form of `risk_based_pricing_notice.score` - `range`, `key_factors`, `date`, `provider_name`, `key_factor_count`, `enquiries_is_key_factor`. Add the field entries to the catalog.
- Change `_adverse_score` in `rules.py` - an item recorded as absent, or more key factors than the pack value permits, gives `not_satisfied`; an item that is not recorded gives `unable_to_determine` and names the item.
- Name 15 U.S.C. 1681g in the `authority_note` of `pack/thresholds.yaml`. Change `AdverseTests.test_score` to one case for each item, a case with 5 key factors with and without the enquiries factor, and a case with one item not recorded.
- Update the builders and the `fails` case of `tests/fixtures/regimes/fcra.json` to the new facts.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export fcra` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/fcra.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- No test and no schema entry names `score_information_complete`.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py fcra --current && PYTHONPATH=tests python3 -m unittest tests.test_fcra_evaluator`
Result: spec check ok (22 requirements); 55 tests OK. Date: 2026-12-12.
Version: evaluator and pack 0.1.8. `loan_every_regime_fails.json` still holds the old field (shared file, out of scope).

## Resume notes

(none)
