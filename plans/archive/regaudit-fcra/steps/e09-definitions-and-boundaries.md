---
id: e09-definitions-and-boundaries
status: done
depends_on: [e08-adverse-score-items]
touches:
  - compliance_mcp/fcra/*
  - tests/test_fcra_evaluator.py
  - tests/fixtures/regimes/fcra.json
  - specs/regimes/issues/fcra.md
  - compliance_common/templates/catalog/fcra.yaml
lane: none
gate: python3 scripts/check_regime_spec.py fcra --current && PYTHONPATH=tests python3 scripts/trace_spec.py fcra --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_fcra_evaluator
requirements: [R2]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T02:20:54Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The schema names the definitions, the pack values start on 2011-12-30, and the tests hold the boundary days

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-fcra/goal.md` and `plans/archive/regaudit-fcra/plan.md`.
- `plans/archive/regaudit/reference/audits/fcra.md`: the findings FCRA-F04, FCRA-F13, FCRA-F14, FCRA-F15, FCRA-F17. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/fcra.md` and `specs/regimes/issues/fcra.md`. The specification decides. Do not change it.
- `compliance_mcp/fcra/` and `tests/test_fcra_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add descriptions that name the definitions of 1022.71 to `pricing.terms_materially_less_favorable`, `credit_type` and `consummation_date`, and descriptions that name 15 U.S.C. 1681a(c) and (k)(1)(A) to `applicant_is_consumer` and `action_is_adverse` in `pack/input.schema.json` (FCRA-F04, FCRA-F17).
- Set `effective_start` to "2011-12-30" in `pack/thresholds.yaml` and correct its `authority_note`: the date is the effective date of 76 FR 79308 (FCRA-F15). A decision date before `effective_start` gives the same outcome as a review date before it.
- Change `test_a_review_date_outside_the_pack_values_is_not_a_pass` to the review date 2011-12-29. Add a test of probe P13 (review date 2025-12-31) that expects no missing pack value, and a test of a decision date of 2011-12-29.
- Add the boundary tests of FCRA-F14 - a request on day 60 and day 61 (third party, affiliate), the two-year limit of an external cutoff score.
- Add a test of a covered loan with no notice due and a current cutoff score, with the result of the specification (FCRA-F13, probe P6).

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export fcra` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- This is the last evaluator step. Run `PYTHONPATH=tests python3 scripts/trace_spec.py fcra --no-catalog`. Each line that it prints is also work of this step: a requirement with no rule, a rule with no requirement, an outcome with no test.
- Suite convention S-1: make the result mapping of the evaluator equal to the mapping that the specification states, and add one test for a recorded failure with coverage not determined (expected: Potential Issue, status Unable To Determine).
- Suite convention S-3: if the regime has a rule with the basis `institution_policy`, add one test in which only such a rule is `not_satisfied` (expected: Potential Issue).
- Suite convention S-4: a pack value file that holds only numbers that the regulation prints has the source type `reference_data` in the manifest, not `institution_policy`, and its citation names the paragraphs. A value that the institution chooses keeps `institution_policy`. If the regime has no such file, change nothing.

## Do not change

- `specs/regimes/fcra.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate (run as three separate commands; the `PYTHONPATH=tests` prefix was refused by the shell, and the checks passed without it), 2026-12-12:

- `python3 scripts/check_regime_spec.py fcra --current`: ok, 22 requirements.
- `python3 scripts/trace_spec.py fcra --no-catalog`: ok, 22 requirements traced.
- `python3 -m unittest tests.test_fcra_evaluator`: 60 tests, OK.

Changes: schema descriptions of the definitions; `effective_start` 2011-12-30; a decision date before it gives `unable_to_determine` (new missing fact `pack_values_for_decision_date`, with a catalog entry); evaluator and pack version 0.1.9; new boundary tests. Suite conventions S-1 (tests exist), S-3 (not applicable: no `institution_policy` rule) and S-4 (no change: the values file is already `regulatory_values`).

## Resume notes

(none)
