---
id: e04-section-8-payments
status: done
depends_on: [e03-counseling-list]
touches:
  - compliance_mcp/respa/*
  - tests/test_respa_evaluator.py
  - tests/fixtures/regimes/respa.json
  - specs/regimes/issues/respa.md
  - compliance_common/templates/catalog/respa.yaml
lane: none
gate: python3 scripts/check_regime_spec.py respa --current && PYTHONPATH=tests python3 -m unittest tests.test_respa_evaluator
requirements: [R2]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T00:57:57Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# A permitted payment passes, and a payment with missing facts is not a pass

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-respa/goal.md` and `plans/archive/regaudit-respa/plan.md`.
- `plans/archive/regaudit/reference/audits/respa.md`: the findings RESPA-F03, RESPA-F19. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/respa.md` and `specs/regimes/issues/respa.md`. The specification decides. Do not change it.
- `compliance_mcp/respa/` and `tests/test_respa_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Change `_return` and the `kind` enum of `affiliated_business.payments` in `input.schema.json`. Change `_referral_fee` and `_unearned_fee`.
- Add tests for probes P3, P26 and P8 in `ReturnTests`, `ReferralFeeTests` and `UnearnedFeeTests`.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export respa` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/respa.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. If a new required fact changes their result, write it under "Resume notes" for the parent plan.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py respa --current && PYTHONPATH=tests python3 -m unittest tests.test_respa_evaluator`. Result: both pass (47 tests). Date: 2026-12-12.

## Resume notes

- New schema names (counsel confirms): payment kind `bona_fide_loan_advance_or_contribution`; facts `ordinary_business_purpose`, `adjusted_on_previous_referrals`, `no_business_motive_other_than_referral_counts`.
- RESPA-UNEARNED-FEE now needs `added_service_by_referral_source` in each charge (the code has no fact for "a person who can refer business", so the more restrictive reading applies to each charge). RESPA-REFERRAL-FEE now needs `repeated_and_connected_to_volume` in each payment and the price fact for the kinds of 1024.14(g)(1)(i) to (iv).
- For the parent plan: `sample_loan.json` has `settlement_charges` that may lack `added_service_by_referral_source`, and `tests/fixtures/regimes/respa.json` was not changed. A shared test may need those facts.
- Versions raised to 0.5.0 (evaluator and pack).
