---
id: e01-exemptions
status: done
depends_on: [s06-escrow-force]
touches:
  - compliance_mcp/fzd/*
  - tests/test_fzd_evaluator.py
  - tests/fixtures/regimes/fzd.json
  - specs/regimes/issues/fzd.md
  - compliance_common/templates/catalog/fzd.yaml
lane: none
gate: python3 scripts/check_regime_spec.py fzd --current && PYTHONPATH=tests python3 -m unittest tests.test_fzd_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T21:51:58Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Exempt small loans and State-owned self-insured property get does_not_apply from FZD-INSURANCE

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-fzd/goal.md` and `plans/archive/regaudit-fzd/plan.md`.
- `plans/archive/regaudit/reference/audits/fzd.md`: the findings FZD-F01, FZD-F17. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/fzd.md`, part "Known issues review", and `specs/regimes/issues/fzd.md`: the deferred issues "FZD-INSURANCE with no insurance record". The audit says that each one gives a wrong answer now.
- `specs/regimes/fzd.md` and `specs/regimes/issues/fzd.md`. The specification decides. Do not change it.
- `compliance_mcp/fzd/` and `tests/test_fzd_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add `original_principal_balance` and `collateral.state_owned_self_insured` to `pack/input.schema.json`. Change `_insurance`, `_escrow` and `_monitoring` in `rules.py` as the specification says.
- Add `test_small_loan_and_state_property_are_exempt` - exempt at 5,000 and 12 months, not exempt at 5,000.01 or 13 months - and a case with `in_force` false and valid dates.
- With no `insurance` object, list the missing fact `insurance.type` (probe P7); the outcome stays `not_satisfied`.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export fzd` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/fzd.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)

Record: gate `python3 scripts/check_regime_spec.py fzd --current && PYTHONPATH=tests python3 -m unittest tests.test_fzd_evaluator` - spec check ok (8 requirements); 29 tests OK; 2026-12-12. The `PYTHONPATH=tests` prefix was denied in this session, so the tests ran as `python3 -m unittest tests.test_fzd_evaluator`.
Reading used: exemption (b) with `term_months` 12 or less and no `original_principal_balance` gives `unable_to_determine` (also when a coverage problem exists). Escrow and force placement give `does_not_apply` for an exempt loan. `tests/fixtures/regimes/fzd.json` does not exist, so it is unchanged.
