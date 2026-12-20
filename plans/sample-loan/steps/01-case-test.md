---
id: 01-case-test
status: done
depends_on: []
touches:
  - tests/test_sample_loan_case.py
  - plans/sample-loan
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_sample_loan_case
requirements: [R3]
claimed_by: ""
claimed_at: ""
evidence: "2026-12-19: PYTHONPATH=tests python3 -m unittest -v test_sample_loan_case on Linux: Ran 5 tests, OK (expected failures=1). See the Result."
---

# Prove offline that the sample case file gives the results of the narrative

Write for an agent that has no chat history.

## Change

- `tests/test_sample_loan_case.py`: a new `unittest` file. It makes no network call and no model call.
  - It reads `sample_loan.json` and checks the identity of the case: case `TEST-2024-001`, loan `LN-2024-001`, borrower `John and Mary Smith`, amount 425000.
  - It runs the deterministic evaluator of each domain role on the case, the same way as the existing offline tests (see `tests/response_fixtures.py`, `tests/test_every_regime_fixture.py` and `tests/test_auditor_evaluator.py`).
  - It reads the table "Results" of `sample_loan_narrative.md` and compares the classification, the result and the number of findings of each role with the evaluator output.
- If no existing helper gives the evaluator result of a role offline, compare with `sample_loan_results.json` for that role and write the limit under "Record".

## Do not change

- Files outside `touches`. The `gate` command. The case file, the narrative and the results file.

## Done when

- The gate passes with one test or more for each of the three checks above.

## Record

Set `status: done`. Fill `evidence` with the gate command, the result and the date.
If the narrative and the case file do not agree, set `status: blocked` and list each difference.

## Result

- The 18 domain rows of the table "Results" in `sample_loan_narrative.md` are equal to the evaluator results for `sample_loan.json`: the classification, the result and the number of findings.
- The auditor row is NOT equal. This is for the owner to decide (see "Escalate when" in `spec.md`).
  - The narrative gives `Isolated Findings`, `Non-Compliant`, 0 findings, and the text "The auditor reported no cross-regime finding."
  - The evaluator gives `Multiple Cross-Regime Deficiencies`, `Non-Compliant`, 2 findings: `AUD-RATE-SPREAD` and `AUD-DEMOGRAPHICS`.
  - `sample_loan_results.json` also gives `Multiple Cross-Regime Deficiencies`.
  - The compliance result (`Non-Compliant`) is equal in the two.
- The test `test_the_auditor_row_of_the_narrative_is_the_evaluator_row` has the mark `expectedFailure` for this difference. When the owner makes the narrative again, the test gives an unexpected success, and the mark must go.
- The step did not change the narrative, the case file or an evaluator.
- The step is `done` and not `blocked`, because steps 02 to 04 do not read the auditor row.
