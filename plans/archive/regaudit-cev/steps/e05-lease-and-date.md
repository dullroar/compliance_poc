---
id: e05-lease-and-date
status: done
depends_on: [e04-property-classes]
touches:
  - compliance_mcp/cev/*
  - tests/test_cev_evaluator.py
  - tests/fixtures/regimes/cev.json
  - specs/regimes/issues/cev.md
  - compliance_common/templates/catalog/cev.yaml
lane: none
gate: python3 scripts/check_regime_spec.py cev --current && PYTHONPATH=tests python3 -m unittest tests.test_cev_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T23:58:15Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# A lease of real property is not tested against the loan amount, a report records its date of value, and the business loan fact is defined

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-cev/goal.md` and `plans/archive/regaudit-cev/plan.md`.
- `plans/archive/regaudit/reference/audits/cev.md`: the findings CEV-F05, CEV-F06, CEV-F11. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/cev.md` and `specs/regimes/issues/cev.md`. The specification decides. Do not change it.
- `compliance_mcp/cev/` and `tests/test_cev_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- CEV-APPRAISAL-REQUIRED gives `unable_to_determine` for a lease with real property collateral. Change the description of `transaction_value` in `pack/input.schema.json`. Add a lease test (probe P4) (CEV-F05).
- Add a date-of-value fact (the report names `value_date_stated`) to the evaluation in `input.schema.json` and to `_DESCRIPTION`. Add the catalog field entry, the tests, and the fact in `tests/fixtures/regimes/cev.json` (CEV-F06).
- The description of `business_loan` gives the words of 614.4240(e) and the reading of the specification: the credit finances a farming enterprise or another business activity, and a consumer purpose is not a business loan (CEV-F11).
- Add a test for a loan of $600,000 with `business_loan` not recorded. Exception 2 is not met and CEV-APPRAISAL-REQUIRED is not `does_not_apply`.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export cev` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/cev.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py cev --current && PYTHONPATH=tests python3 -m unittest tests.test_cev_evaluator`
Result: passed (spec check ok, 64 tests OK). Date: 2026-12-12.
Version: EVALUATOR_VERSION and pack version are 0.1.5.

## Resume notes

- The issue entries for the lease, the date of value and the business loan keep status `open`. The sample loan and the shared fixture still need the date-of-value fact and `business_loan`; plan `regaudit` repairs them in its closing steps.
- The lease reading is in `evaluate_cev`: for `transaction_type: lease` the amount is never tested against a threshold, so the thresholds rules give `unable_to_determine` for real property.
