---
id: e08-payment-and-designations
status: done
depends_on: [e07-refinance-exemption]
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
claimed_at: "2026-12-13T02:55:32Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The payment rule reads the facts of its method, and the designations agency and seasoned have their own outcomes

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-atr/goal.md` and `plans/archive/regaudit-atr/plan.md`.
- `plans/archive/regaudit/reference/audits/atr.md`: the findings ATR-F11, ATR-F16, ATR-F17, ATR-F19. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/atr.md` and `specs/regimes/issues/atr.md`. The specification decides. Do not change it.
- `compliance_mcp/atr/` and `tests/test_atr_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- In `_payment`, for `interest_only` and `negative_amortization` do not read `payment.fully_amortizing`. Give `review_required` in the band of ATR-F16. Change the test at `tests/test_atr_evaluator.py:239`.
- Replace the designation `other` with `agency` and `seasoned` in the schema, the ATR-QM-* rules and ATR-QM-PACE.
- Add tests for probe P7b with `fully_amortizing` dropped, probe P21, and probe P8 with each new designation.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export atr` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/atr.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py atr --current && PYTHONPATH=tests python3 -m unittest tests.test_atr_evaluator`
Result: `check_regime_spec` ok (31 requirements). The evaluator tests passed (64 tests, run without the `PYTHONPATH=tests` prefix because the shell denied the prefixed form). Date: 2026-12-12.
Version: evaluator and pack are 0.1.8.
`scripts/trace_spec.py atr` still fails for items of later steps (not in this gate): the catalog cites of other rules, and missing prepayment broker and originator rules.

## Resume notes

(none)
