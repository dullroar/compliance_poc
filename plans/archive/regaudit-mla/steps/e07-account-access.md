---
id: e07-account-access
status: done
depends_on: [e06-coverage-exception]
touches:
  - compliance_mcp/mla/*
  - tests/test_mla_evaluator.py
  - tests/fixtures/regimes/mla.json
  - specs/regimes/issues/mla.md
  - compliance_common/templates/catalog/mla.yaml
lane: none
gate: python3 scripts/check_regime_spec.py mla --current && PYTHONPATH=tests python3 -m unittest tests.test_mla_evaluator
requirements: [R2]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T01:42:37Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The account access rule fails only the uses that the Department reads as prohibited

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-mla/goal.md` and `plans/archive/regaudit-mla/plan.md`.
- `plans/archive/regaudit/reference/audits/mla.md`: the findings MLA-F02, MLA-F18, MLA-F20. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/mla.md`, part "Known issues review", and `specs/regimes/issues/mla.md`: the deferred issues "MLA-PROHIBIT-ACCOUNT-ACCESS: exceptions that the statute does not have". The audit says that each one gives a wrong answer now.
- `specs/regimes/mla.md` and `specs/regimes/issues/mla.md`. The specification decides. Do not change it.
- `compliance_mcp/mla/` and `tests/test_mla_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Set the values of `account_access.type` in `input.schema.json`: `electronic_fund_transfer_repayment`, `direct_deposit_salary`, `security_interest_in_deposits`, `borrower_authorized_payment`, `remotely_created_check_or_payment_order`, `post_dated_check`, `other_method`. Remove `check_or_other`, `funds_deposited_after_credit` and `account_established_for_credit`.
- Replace the boolean `other_law_prohibits` with `other_law` (`does_not_prohibit`, `prohibits`, `may_prohibit`) (item 4 of MLA-F18). Change `_account_access` to the outcomes of the changed MLA-PROHIBIT-ACCOUNT-ACCESS. A `type` or an `other_law` that is not recorded is `unable_to_determine`.
- The MAPR limit applies to the required transfer, the required direct deposit and the security interest, not to `borrower_authorized_payment`.
- Change the test rows at lines 373 and 375 and add probes P14 and P14b, with a row for each new value and each value of `other_law`. In `tests/fixtures/regimes/mla.json`, replace `check_or_other` with `remotely_created_check_or_payment_order`. Change the catalog field entries.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export mla` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/mla.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- Probe P14 gives `satisfied`, and the fixture case `fails` still gives `not_satisfied` for MLA-PROHIBIT-ACCOUNT-ACCESS.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py mla --current && PYTHONPATH=tests python3 -m unittest tests.test_mla_evaluator`
Result: both parts passed (36 tests OK), run as two commands. Date: 2026-12-12.
Evaluator and pack version are now 0.1.7.

## Resume notes

(none)
