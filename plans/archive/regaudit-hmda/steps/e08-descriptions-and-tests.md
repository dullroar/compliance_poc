---
id: e08-descriptions-and-tests
status: done
depends_on: [e07-small-differences]
touches:
  - compliance_mcp/hmda/*
  - tests/test_hmda_evaluator.py
  - tests/fixtures/regimes/hmda.json
  - specs/regimes/issues/hmda.md
  - compliance_common/templates/catalog/hmda.yaml
lane: none
gate: python3 scripts/check_regime_spec.py hmda --current && PYTHONPATH=tests python3 scripts/trace_spec.py hmda --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_hmda_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T20:28:30Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The schema descriptions name the legal tests, and the test gaps of the audit are closed

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hmda/goal.md` and `plans/archive/regaudit-hmda/plan.md`.
- `plans/archive/regaudit/reference/audits/hmda.md`: the findings HMDA-F07, HMDA-F08, HMDA-F13, HMDA-F18, HMDA-F19. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/hmda.md` and `specs/regimes/issues/hmda.md`. The specification decides. Do not change it.
- `compliance_mcp/hmda/` and `tests/test_hmda_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add a `description` to `property_in_msa_with_office` (it counts the deemed branch office of 1003.2(c)(2)) and `subject_to_cra_data_reporting` (false - the institution is not a bank or savings association), to `application_mode` (appendix B paragraph 3), and to `loan_purpose`, the loan counts and `amount` (class 2 answers).
- Check that each missing-fact reason of HMDA-COVERAGE (`rules.py` lines 82 and 130-132) and of item 9 cites an authority of its rule (HMDA-F13).
- Add the tests that HMDA-F18 lists and that no earlier step added, among them an open-end line through the register items, age 0 and 150, and a ULI of 46 characters.
- Make the county facts of `LAR` and `CTX` in the test file agree with the address (HMDA-F19).

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export hmda` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- This is the last evaluator step. Run `PYTHONPATH=tests python3 scripts/trace_spec.py hmda --no-catalog`. Each line that it prints is also work of this step: a requirement with no rule, a rule with no requirement, an outcome with no test.
- Suite convention S-1: make the result mapping of the evaluator equal to the mapping that the specification states, and add one test for a recorded failure with coverage not determined (expected: Potential Issue, status Unable To Determine).
- Suite convention S-3: if the regime has a rule with the basis `institution_policy`, add one test in which only such a rule is `not_satisfied` (expected: Potential Issue).
- Suite convention S-4: a pack value file that holds only numbers that the regulation prints has the source type `reference_data` in the manifest, not `institution_policy`, and its citation names the paragraphs. A value that the institution chooses keeps `institution_policy`. If the regime has no such file, change nothing.

## Do not change

- `specs/regimes/hmda.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- `sample_loan.json`. The parent plan changes it.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py hmda --current && PYTHONPATH=tests python3 scripts/trace_spec.py hmda --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_hmda_evaluator`
Result: all three parts pass (80 tests OK). Date: 2026-12-12.
Version: `EVALUATOR_VERSION` and the pack version are 0.3.8.
Shared tests: not run. The S-1 change can alter results of shared loan files that have an open coverage fact.

## Resume notes

- S-3: the pack has no rule with the basis `institution_policy`, so no test was added.
- S-4: the pack has no value file of the kind, so nothing changed.
- HMDA-COVERAGE has no authority for 1003.3(c)(3). The missing-fact reason for temporary financing cites no paragraph. The issue file records this.
- The specification states no result for a failure while coverage is open. S-1 is built and recorded in the issue file.
- `catalog/hmda.yaml` and `tests/fixtures/regimes/hmda.json` needed no change (the latter does not exist).
