---
id: e06-pricing-method
status: done
depends_on: [e05-prescreened-exception]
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
claimed_at: "2026-12-13T02:16:29Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# A lender that gives the disclosure has no cutoff duty for that credit, and the proxy method conflicts with no score in the terms

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-fcra/goal.md` and `plans/archive/regaudit-fcra/plan.md`.
- `plans/archive/regaudit/reference/audits/fcra.md`: the findings FCRA-F06, FCRA-F16. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/fcra.md` and `specs/regimes/issues/fcra.md`. The specification decides. Do not change it.
- `compliance_mcp/fcra/` and `tests/test_fcra_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add the value `none` to `pricing.method` in `pack/input.schema.json`. `_cutoff` and `_method_due` give `does_not_apply` for it when the approach is the disclosure. Add a test for probe P4 that expects `Compliant`.
- `_cutoff` also gives `does_not_apply` when `notice_approach` is the credit score disclosure and `credit_score_disclosure.provided` is true. When that fact is false or not recorded, the present outcomes stay.
- Add tests for probe P4b - a cutoff score of 2020-01-01 with a provided disclosure gives `does_not_apply`; the same with `credit_score_disclosure.provided` not recorded gives the present outcome.
- Report `credit_score_used_in_terms` false with the proxy method and a recorded score as a conflict (probe P14).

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

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py fcra --current && PYTHONPATH=tests python3 -m unittest tests.test_fcra_evaluator`.
Result: both parts passed (55 tests OK). Date: 2026-12-12.
Changes: `pricing.method` value `none`; `_cutoff` gives `does_not_apply` when the disclosure approach has `credit_score_disclosure.provided` true; `FCRA-RBP-NOTICE-SCORE` gives `unable_to_determine` for the proxy method, a recorded score and `credit_score_used_in_terms` false (probe P14). `EVALUATOR_VERSION` and the pack version are 0.1.6.
The old test that expected `does_not_apply` for probe P14 now expects `unable_to_determine`: the audit finding FCRA-F16 says the old outcome was wrong.

## Resume notes

(none)
