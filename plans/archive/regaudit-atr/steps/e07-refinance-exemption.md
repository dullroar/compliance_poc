---
id: e07-refinance-exemption
status: done
depends_on: [e06-applicability-and-results]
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
claimed_at: "2026-12-13T02:53:49Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# A refinancing with a payment that is 10 percent lower and each condition met is exempt from paragraph (c)

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-atr/goal.md` and `plans/archive/regaudit-atr/plan.md`.
- `plans/archive/regaudit/reference/audits/atr.md`, part "Known issues review", and `specs/regimes/issues/atr.md`: the deferred issues "Refinancing of a non-standard mortgage". The audit says that each one gives a wrong answer now.
- `specs/regimes/atr.md` and `specs/regimes/issues/atr.md`. The specification decides. Do not change it.
- `compliance_mcp/atr/` and `tests/test_atr_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- In `_refinance`, give `does_not_apply` when each condition is met and the new payment is at least 10 percent lower than the old payment (compare with `Decimal`, no rounding). A lower payment with a smaller reduction keeps `review_required`.
- In `_evaluate_rules`, with this `does_not_apply` do not run the rules that only paragraph (c) requires; run the five income and debt rules only when the designation is not `none`. The classification stays `Covered`.
- Add `test_refinance_with_a_ten_percent_lower_payment_is_exempt_from_paragraph_c` (reductions of exactly 10 percent and of 9.99 percent), a test with the designation `general`, and a test that a fact that is not recorded still gives `unable_to_determine`.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export atr` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/atr.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- The result mapping for `review_required` of step `applicability-and-results`.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- Gate: `python3 scripts/check_regime_spec.py atr --current && PYTHONPATH=tests python3 -m unittest tests.test_atr_evaluator`
- Result: spec check ok (31 requirements). Evaluator tests: 64 ran, OK (run without the `PYTHONPATH=tests` prefix, which the shell denied).
- Date: 2026-12-12
- Evaluator and pack version raised to 0.1.7. The shared claim payment in the test file is now 2100 (a smaller reduction) so the `review_required` tests stay valid.

## Resume notes

(none)
