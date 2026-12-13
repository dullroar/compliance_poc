---
id: e07-tests-schema
status: done
depends_on: [e06-results-missing-facts]
touches:
  - compliance_mcp/vmi/*
  - tests/test_vmi_evaluator.py
  - tests/fixtures/regimes/vmi.json
  - specs/regimes/issues/vmi.md
  - compliance_common/templates/catalog/vmi.yaml
lane: none
gate: python3 scripts/check_regime_spec.py vmi --current && PYTHONPATH=tests python3 scripts/trace_spec.py vmi --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_vmi_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T21:30:41Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The input schema defines each field, and the tests cover each open case

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-vmi/goal.md` and `plans/archive/regaudit-vmi/plan.md`.
- `plans/archive/regaudit/reference/audits/vmi.md`: the findings VMI-F14, VMI-F16. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/vmi.md` and `specs/regimes/issues/vmi.md`. The specification decides. Do not change it.
- `compliance_mcp/vmi/` and `tests/test_vmi_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add a `description` to each field of `input.schema.json` from the words of the regulation. Remove `terms_valid` from the items other than marital status, and `observation_or_surname_noted` from marital status and age.
- Add the tests of VMI-F14: an absent item object, `requested: null`, VMI-COVERAGE with only `dwelling_units` absent, the determination status of each classification, VMI-MARITAL-TERMS with coverage unknown.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export vmi` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- This is the last evaluator step. Run `PYTHONPATH=tests python3 scripts/trace_spec.py vmi --no-catalog`. Each line that it prints is also work of this step: a requirement with no rule, a rule with no requirement, an outcome with no test.
- Suite convention S-1: make the result mapping of the evaluator equal to the mapping that the specification states, and add one test for a recorded failure with coverage not determined (expected: Potential Issue, status Unable To Determine).
- Suite convention S-3: if the regime has a rule with the basis `institution_policy`, add one test in which only such a rule is `not_satisfied` (expected: Potential Issue).
- Suite convention S-4: a pack value file that holds only numbers that the regulation prints has the source type `reference_data` in the manifest, not `institution_policy`, and its citation names the paragraphs. A value that the institution chooses keeps `institution_policy`. If the regime has no such file, change nothing.

## Do not change

- `specs/regimes/vmi.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py vmi --current && PYTHONPATH=tests python3 scripts/trace_spec.py vmi --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_vmi_evaluator`
Result: all three parts pass (16 requirements traced; 56 tests OK). Date: 2026-12-12.
Change: schema descriptions added; `terms_valid` kept only on marital status; `observation_or_surname_noted` removed from marital status and age; six tests added for VMI-F14; `EVALUATOR_VERSION` and pack version are 0.9.0. S-1 and S-3 tests already existed. No pack value file needed S-4.

## Resume notes

(none)
