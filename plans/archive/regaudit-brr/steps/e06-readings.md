---
id: e06-readings
status: done
depends_on: [e05-loan-sale]
touches:
  - compliance_mcp/brr/*
  - tests/test_brr_evaluator.py
  - tests/fixtures/regimes/brr.json
  - specs/regimes/issues/brr.md
  - compliance_common/templates/catalog/brr.yaml
lane: none
gate: python3 scripts/check_regime_spec.py brr --current && PYTHONPATH=tests python3 -m unittest tests.test_brr_evaluator
requirements: [R2]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T00:26:17Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The stock risk, the collateral evaluation and the last day for an existing borrower follow the decided readings

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-brr/goal.md` and `plans/archive/regaudit-brr/plan.md`.
- `plans/archive/regaudit/reference/audits/brr.md`: the findings BRR-F06, BRR-F07, BRR-F08, BRR-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/brr.md`, part "Known issues review", and `specs/regimes/issues/brr.md`: the deferred issues "BRR-EIR-TIMING for an existing borrower with no recorded event". The audit says that each one gives a wrong answer now.
- `specs/regimes/brr.md` and `specs/regimes/issues/brr.md`. The specification decides. Do not change it.
- `compliance_mcp/brr/` and `tests/test_brr_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add the fact of the stock that the borrower holds to `input.schema.json`. Change BRR-EIR-STOCK-RISK in `rules.py` and the row of probe P10: an absent statement with no new purchase is `not_satisfied` when the borrower holds stock, and `unable_to_determine` when that fact is not recorded.
- BRR-CRC-EVALUATION keeps `not_satisfied` for a refused request (probe P7). Add no fact for the kind of collateral (the schema still refuses the input of probe P7b). Give `crc.evaluator_count` the description "independent evaluators approved by the lender on the list" (BRR-F08 item 5).
- BRR-EIR-TIMING, existing borrower - the last day is the earlier of the closing date and the earliest event date. Add the row of probe P13 (`not_satisfied`) and a row for a closed loan with an event date and no closing date (`unable_to_determine`).

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export brr` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/brr.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py brr --current && PYTHONPATH=tests python3 -m unittest tests.test_brr_evaluator`. Result: both parts pass (45 tests OK). Date: 2026-12-12.

## Resume notes

(none)
