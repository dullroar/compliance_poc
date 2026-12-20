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
evidence: "2026-12-19: PYTHONPATH=tests python3 -m unittest -v test_sample_loan_case on Linux: Ran 5 tests, OK, after the repair of the auditor row. See the Result."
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
- The step did not change the narrative, the case file or an evaluator. The test had the mark `expectedFailure` for the auditor row.

## Repair of the auditor row

Date: 2026-12-19. The owner asked for the repair.

- Cause: the narrative came from a run that gave the auditor the results of the domain roles and no loan. With no loan, the checks `AUD-RATE-SPREAD` and `AUD-DEMOGRAPHICS` cannot run, so the auditor gave `Isolated Findings` and 0 findings. A batch gives the auditor the loan too (`orchestrator.batch.auditor_input`). The evaluator was correct, and the narrative was wrong.
- Proof: the report that code writes with no loan for the auditor was equal to the old narrative, line for line. With the loan, only the lines of the auditor differ.
- Correction: `sample_loan_narrative.md` is made again offline, with the loan for the auditor. No model call and no network call. Only these parts changed: the last sentence of the summary, the auditor row, the auditor in the part of the open findings and the part "Cross-regime findings". The 18 domain rows did not change.
- The auditor row is now `Multiple Cross-Regime Deficiencies`, `Non-Compliant`, 2 findings. `sample_loan_results.json` gives the same classification.
- `tests/test_sample_loan_case.py` has no `expectedFailure` mark now. A new test compares the full narrative, from the heading "Summary" on, with the report that code writes. The function `write_narrative` of that test file makes the narrative again.
- `SAMPLE_LOAN.md` gives 2 findings for the auditor and names them.
