---
id: e07-test-gaps
status: done
depends_on: [e06-appraisal-exemptions]
touches:
  - compliance_mcp/hpml/*
  - tests/test_hpml_evaluator.py
  - tests/fixtures/regimes/hpml.json
  - specs/regimes/issues/hpml.md
  - compliance_common/templates/catalog/hpml.yaml
lane: none
gate: python3 scripts/check_regime_spec.py hpml --current && PYTHONPATH=tests python3 scripts/trace_spec.py hpml --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_hpml_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T15:47:47Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The tests cover each boundary and the pack notes agree with the pack

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hpml/goal.md` and `plans/archive/regaudit-hpml/plan.md`.
- `plans/archive/regaudit/reference/audits/hpml.md`: the findings HPML-F14, HPML-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/hpml.md`, part "Known issues review", and `specs/regimes/issues/hpml.md`: the deferred issues "HPML-ESCROW contents of the account". The audit says that each one gives a wrong answer now.
- `specs/regimes/hpml.md` and `specs/regimes/issues/hpml.md`. The specification decides. Do not change it.
- `compliance_mcp/hpml/` and `tests/test_hpml_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add the cases of HPML-F14 to `tests/test_hpml_evaluator.py`, and a test that the constants 90, 180, 10 percent, 20 percent, 3 business days and 30 days of `rules.py` match the pinned text.
- `input.schema.json`: describe `rate_set_date` (comment 35(a)(1)-2), `escrow_established_before_consummation` (the contents of the account from (b)(1) and (b)(2)(ii)) and `units` (not read by the evaluator).
- Repair `pack/APOR.md` (the sample APOR and the quote of (a)(2)), add `issue_date` 2025-11-25 to the FHFA source of `pack/manifest.yaml`, and make the code read `operator` of `pack/thresholds.yaml` or add a test that it equals `gte`.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export hpml` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- This is the last evaluator step. Run `PYTHONPATH=tests python3 scripts/trace_spec.py hpml --no-catalog`. Each line that it prints is also work of this step: a requirement with no rule, a rule with no requirement, an outcome with no test.
- Suite convention S-1: make the result mapping of the evaluator equal to the mapping that the specification states, and add one test for a recorded failure with coverage not determined (expected: Potential Issue, status Unable To Determine).
- Suite convention S-3: if the regime has a rule with the basis `institution_policy`, add one test in which only such a rule is `not_satisfied` (expected: Potential Issue).
- Suite convention S-4: a pack value file that holds only numbers that the regulation prints has the source type `reference_data` in the manifest, not `institution_policy`, and its citation names the paragraphs. A value that the institution chooses keeps `institution_policy`. If the regime has no such file, change nothing.

## Do not change

- `specs/regimes/hpml.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py hpml --current && PYTHONPATH=tests python3 scripts/trace_spec.py hpml --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_hpml_evaluator`. Result: all three parts passed (74 tests). Date: 2026-12-12.

## Resume notes

- Suite convention S-1: the specification states no result mapping for HPML. The evaluator now reads the duties when HPML-SPREAD is `unable_to_determine`. A recorded failure gives "Potential Issue" with status Unable To Determine. Without a recorded failure the record is unchanged. Counsel or the spec owner can confirm this reading.
- S-3: no rule has the basis `institution_policy` and `not_satisfied`, so no test was added. S-4: `thresholds.yaml` mixes regulatory spreads with the pack window choice, so its source type stays `institution_policy`.
- A seller acquisition date after the agreement date with one appraisal gives `not_satisfied` today. The dates cannot be true, and `unable_to_determine` may fit better. The test covers only the two-appraisal case.
- `EVALUATOR_VERSION` and the pack version are 0.3.6.
