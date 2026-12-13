---
id: e05-notice-terms
status: done
depends_on: [e04-receipt]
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
claimed_at: "2026-12-12T21:56:14Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# FZD-NOTICE requires (b)(3) only where insurance is available and judges a short lead time

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-fzd/goal.md` and `plans/archive/regaudit-fzd/plan.md`.
- `plans/archive/regaudit/reference/audits/fzd.md`: the findings FZD-F13, FZD-F17. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/fzd.md`, part "Known issues review", and `specs/regimes/issues/fzd.md`: the deferred issues "FZD-NOTICE element (b)(3)", "FZD-NOTICE reasonable time". The audit says that each one gives a wrong answer now.
- `specs/regimes/fzd.md` and `specs/regimes/issues/fzd.md`. The specification decides. Do not change it.
- `compliance_mcp/fzd/` and `tests/test_fzd_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Require element (b)(3) only when `sfha.flood_insurance_available` is true. Add `test_b3_statement_only_where_insurance_is_available` (probe P3).
- Add the pack value of the notice days to `pack/thresholds.yaml` with the mark of the specification. Add `test_notice_days_before_the_transaction` with the probe P10.
- Write the schema descriptions of `compare_policies_statement` (both statements of (b)(5)) and of `notice.borrower_date` (the date of mailing or delivery) (FZD-F13 items 2 and 9).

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

Gate: `python3 scripts/check_regime_spec.py fzd --current && PYTHONPATH=tests python3 -m unittest tests.test_fzd_evaluator`. Result: both pass (35 tests). Date: 2026-12-12.
Changes: (b)(3) is due only where availability is not false; pack value `notice_days_before_transaction: 10`; schema descriptions; evaluator and pack version 0.7.0; the two issue entries are `applied`. The catalog entry was not changed: no new rule or field needed it.

## Resume notes

(none)
