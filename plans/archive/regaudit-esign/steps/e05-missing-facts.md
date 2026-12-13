---
id: e05-missing-facts
status: done
depends_on: [e04-record-facts]
touches:
  - compliance_mcp/esign/*
  - tests/test_esign_evaluator.py
  - tests/fixtures/regimes/esign.json
  - specs/regimes/issues/esign.md
  - compliance_common/templates/catalog/esign.yaml
lane: none
gate: python3 scripts/check_regime_spec.py esign --current && PYTHONPATH=tests python3 -m unittest tests.test_esign_evaluator
requirements: [R2]
tier: standard
claimed_by: codex cli-default
claimed_at: "2026-12-13T03:33:17Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Each missing fact names the right field, a record that is not retainable needs a review, and the result follows the specification

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-esign/goal.md` and `plans/archive/regaudit-esign/plan.md`.
- `plans/archive/regaudit/reference/audits/esign.md`: the findings ESIGN-F10, ESIGN-F11, ESIGN-F12, ESIGN-F16, ESIGN-F17. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/esign.md` and `specs/regimes/issues/esign.md`. The specification decides. Do not change it.
- `compliance_mcp/esign/` and `tests/test_esign_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- `_access_demonstration` is `satisfied` only with `shows_access: true`. Equal forms without it give `unable_to_determine` (probe P9).
- Give the outcomes of the specification for each record also on paper (probe P5), an empty list (probes P4 and P4b), no consent (probe P6), and the timing and hardware rules with no consent.
- `_record_retainable` gives `review_required` for a record with `retainable: false` (result Potential Issue, status Review Required). Change RetainableTests and `test_the_failing_case`, and add `test_a_record_that_is_not_retainable_needs_review`.
- Change the result mapping in `evaluate_esign` to the section "Result" of the specification. Add a test for probe P7.
- Add one test for each probe that this step names.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export esign` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/esign.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- On 2026-12-12, `python3 scripts/check_regime_spec.py esign --current && PYTHONPATH=tests python3 -m unittest tests.test_esign_evaluator` exited 0. The check verified 20 requirements. All 76 evaluator tests passed.
- `PYTHONPATH=tests python3 scripts/trace_spec.py esign --no-catalog` traced 20 requirements and exited 0.
- The evaluator and pack are version 0.1.5.
- Incorrect test expectations were corrected under ESIGN-F10. The tests now expect `review_required` for a required record that a party cannot keep or reproduce. This result also applies when a different record lacks facts about retention.
- `tests/test_every_regime_fixture.py` and `tests/test_code_wording_citations.py` use the shared fixture with the loan-level `receipt_acknowledgment` field from before E04. The schema rejects that field. Step `z01-join` of plan `regaudit` updates the shared fixture. This step did not run those tests.

## Resume notes

(none)
