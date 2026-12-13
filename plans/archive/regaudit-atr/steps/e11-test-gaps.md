---
id: e11-test-gaps
status: done
depends_on: [e10-prepayment-offers]
touches:
  - compliance_mcp/atr/*
  - tests/test_atr_evaluator.py
  - tests/fixtures/regimes/atr.json
  - specs/regimes/issues/atr.md
  - compliance_common/templates/catalog/atr.yaml
lane: none
gate: python3 scripts/check_regime_spec.py atr --current && PYTHONPATH=tests python3 scripts/trace_spec.py atr --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_atr_evaluator
requirements: [R2]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T03:00:45Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Each boundary that the audit names has a test

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-atr/goal.md` and `plans/archive/regaudit-atr/plan.md`.
- `plans/archive/regaudit/reference/audits/atr.md`: the findings ATR-F18. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/atr.md` and `specs/regimes/issues/atr.md`. The specification decides. Do not change it.
- `compliance_mcp/atr/` and `tests/test_atr_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add each case that ATR-F18 lists to the existing test methods of `tests/test_atr_evaluator.py`. Where the DTI tolerance test of step `income-and-ratio` already exists, do not add it again.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export atr` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- This is the last evaluator step. Run `PYTHONPATH=tests python3 scripts/trace_spec.py atr --no-catalog`. Each line that it prints is also work of this step: a requirement with no rule, a rule with no requirement, an outcome with no test.
- Suite convention S-1: make the result mapping of the evaluator equal to the mapping that the specification states, and add one test for a recorded failure with coverage not determined (expected: Potential Issue, status Unable To Determine).
- Suite convention S-3: if the regime has a rule with the basis `institution_policy`, add one test in which only such a rule is `not_satisfied` (expected: Potential Issue).
- Suite convention S-4: a pack value file that holds only numbers that the regulation prints has the source type `reference_data` in the manifest, not `institution_policy`, and its citation names the paragraphs. A value that the institution chooses keeps `institution_policy`. If the regime has no such file, change nothing.

## Do not change

- `specs/regimes/atr.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- The expected outcome of an existing test. Each probe of ATR-F18 gave the answer that the text supports.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py atr --current && PYTHONPATH=tests python3 scripts/trace_spec.py atr --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_atr_evaluator`
Result: pass (31 requirements; 71 tests OK). Date: 2026-12-12.

- Added the boundary cases of ATR-F18 to the existing test methods.
- Fixed `ATR-DTI-AGREEMENT`: its `unable_to_determine` outcome now has the basis `institution_policy` (trace_spec failed on it).
- S-1: a `not_satisfied` rule with the classification `Unable To Determine` now gives `Potential Issue` (before: `Non-Compliant`), as the specification states. A test covers it.
- S-3: no test added. `ATR-DTI-AGREEMENT` never gives `not_satisfied` (specification, suite convention S-3), so the case cannot arise.
- S-4: `annual_amounts.yaml` is already `reference_data`; `thresholds.yaml` holds institution tolerances. No change.
- `EVALUATOR_VERSION` and the pack version are now 0.1.11.

## Resume notes

(none)
