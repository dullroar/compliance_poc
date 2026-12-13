---
id: e08-missing-tests
status: done
depends_on: [e07-small-corrections]
touches:
  - compliance_mcp/cev/*
  - tests/test_cev_evaluator.py
  - tests/fixtures/regimes/cev.json
  - specs/regimes/issues/cev.md
  - compliance_common/templates/catalog/cev.yaml
lane: none
gate: python3 scripts/check_regime_spec.py cev --current && PYTHONPATH=tests python3 scripts/trace_spec.py cev --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_cev_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T00:01:42Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Each path and boundary that the audit names has a test

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-cev/goal.md` and `plans/archive/regaudit-cev/plan.md`.
- `plans/archive/regaudit/reference/audits/cev.md`: the findings CEV-F13. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/cev.md` and `specs/regimes/issues/cev.md`. The specification decides. Do not change it.
- `compliance_mcp/cev/` and `tests/test_cev_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add the tests of CEV-F13: exception (c)(5)(i) alone, a business loan just above $1,000,000, CEV-REAL-INCOME-CAPACITY just above $250,000, and each "where applicable" item of CEV-PERSONAL-CONTENT as `not_applicable` and `quality`, `condition`, `date_stated` false.
- `test_officer` and `test_fee_appraiser` assert the compliance result.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export cev` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- This is the last evaluator step. Run `PYTHONPATH=tests python3 scripts/trace_spec.py cev --no-catalog`. Each line that it prints is also work of this step: a requirement with no rule, a rule with no requirement, an outcome with no test.
- Suite convention S-1: make the result mapping of the evaluator equal to the mapping that the specification states, and add one test for a recorded failure with coverage not determined (expected: Potential Issue, status Unable To Determine).
- Suite convention S-3: if the regime has a rule with the basis `institution_policy`, add one test in which only such a rule is `not_satisfied` (expected: Potential Issue).
- Suite convention S-4: a pack value file that holds only numbers that the regulation prints has the source type `reference_data` in the manifest, not `institution_policy`, and its citation names the paragraphs. A value that the institution chooses keeps `institution_policy`. If the regime has no such file, change nothing.

## Do not change

- `specs/regimes/cev.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py cev --current && PYTHONPATH=tests python3 scripts/trace_spec.py cev --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_cev_evaluator`
Result: passed (24 requirements traced, 72 tests OK). Date: 2026-12-12.
Changes: new tests for CEV-F13 and S-1; evaluator maps a recorded failure with coverage unknown to Potential Issue (spec result mapping); version 0.1.8. S-3 does not apply. S-4: `thresholds.yaml` already has `reference_data`.

## Resume notes

(none)
