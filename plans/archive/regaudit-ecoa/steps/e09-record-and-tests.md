---
id: e09-record-and-tests
status: done
depends_on: [e08-approved-withdrawal]
touches:
  - compliance_mcp/ecoa/*
  - tests/test_ecoa_evaluator.py
  - tests/fixtures/regimes/ecoa.json
  - specs/regimes/issues/ecoa.md
  - compliance_common/templates/catalog/ecoa.yaml
lane: none
gate: python3 scripts/check_regime_spec.py ecoa --current && PYTHONPATH=tests python3 scripts/trace_spec.py ecoa --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_ecoa_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T21:08:47Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The record states the classification, the facts used and the review date, and the test gaps are closed

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-ecoa/goal.md` and `plans/archive/regaudit-ecoa/plan.md`.
- `plans/archive/regaudit/reference/audits/ecoa.md`: the findings ECOA-F09, ECOA-F17, ECOA-F18. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/ecoa.md`, part "Known issues review", and `specs/regimes/issues/ecoa.md`: the deferred issues "ECOA-NOTICE-RECIPIENT facts". The audit says that each one gives a wrong answer now.
- `specs/regimes/ecoa.md` and `specs/regimes/issues/ecoa.md`. The specification decides. Do not change it.
- `compliance_mcp/ecoa/` and `tests/test_ecoa_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- The classification table and `determination_status` in `rules.py` follow the section "Classification and result". Add tests for the probes P3 and P17. Change `pack/decision-record.schema.json` only if a value changes.
- `facts_used` holds each fact that a rule read. `evaluation_date` is the review date when it is recorded (ECOA-F18).
- ECOA-NOTICE-RECIPIENT gives `unable_to_determine` when `joint_application` is not recorded. Change the test at lines 32 to 35 and add a test for the probe P19.
- Add the test gaps of ECOA-F17 that no earlier step added: the counteroffer notification on day 30 and day 31, a large business approval, the recipient rule with an action notice and a counteroffer notice in one case, and `creditor_applications_prior_year: 0`.
- Suite convention S-4 answers the note of ECOA-F18 on `pack/thresholds.yaml` - each value is a number of 12 CFR 1002.9, so `source_type` and the manifest type of `pack-ecoa-thresholds` become `reference_data`, and the citation names the paragraphs.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export ecoa` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- This is the last evaluator step. Run `PYTHONPATH=tests python3 scripts/trace_spec.py ecoa --no-catalog`. Each line that it prints is also work of this step: a requirement with no rule, a rule with no requirement, an outcome with no test.
- Suite convention S-1: make the result mapping of the evaluator equal to the mapping that the specification states, and add one test for a recorded failure with coverage not determined (expected: Potential Issue, status Unable To Determine).
- Suite convention S-3: if the regime has a rule with the basis `institution_policy`, add one test in which only such a rule is `not_satisfied` (expected: Potential Issue).
- Suite convention S-4: a pack value file that holds only numbers that the regulation prints has the source type `reference_data` in the manifest, not `institution_policy`, and its citation names the paragraphs. A value that the institution chooses keeps `institution_policy`. If the regime has no such file, change nothing.

## Do not change

- `specs/regimes/ecoa.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py ecoa --current && PYTHONPATH=tests python3 scripts/trace_spec.py ecoa --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_ecoa_evaluator`. Result: pass (65 tests OK). Date: 2026-12-12.

## Resume notes

- Classification, status and result follow the section "Classification and result". `EVALUATOR_VERSION` and the pack version are 0.2.9. The decision-record schema did not change.
- `facts_used` lists each recorded input fact. `evaluation_date` is the review date when it is recorded.
- ECOA-NOTICE-RECIPIENT gives `unable_to_determine` for a notification sent with `joint_application` not recorded. The test helper `case()` now records `joint_application: false`. The catalog has an entry for `joint_application`.
- `pack-ecoa-thresholds` has the type `reference_data`.
- This step did not change the file `tests/fixtures/regimes/ecoa.json`: it does not exist. The shared files (`sample_loan.json`, the every-regime loan) may now give Potential Issue for ECOA when they record no `joint_application`. Step `z01-join` of plan `regaudit` must repair them.
