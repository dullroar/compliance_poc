---
id: e04-record-facts
status: done
depends_on: [e03-time-order]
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
claimed_at: "2026-12-13T03:28:22Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# A record carries its exemption and its receipt facts, and the schema describes each fact that a person judges

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-esign/goal.md` and `plans/archive/regaudit-esign/plan.md`.
- `plans/archive/regaudit/reference/audits/esign.md`: the findings ESIGN-F05, ESIGN-F14, ESIGN-F15, ESIGN-F18. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/esign.md` and `specs/regimes/issues/esign.md`. The specification decides. Do not change it.
- `compliance_mcp/esign/` and `tests/test_esign_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add an exemption fact (for example `consent_exempt` with the citation of the regulation) to the items of `electronic_records`. `_Run.only_electronic` does not count an exempt record. Add `test_an_exempt_record_before_consent_does_not_fail` (probe P14).
- Move the two facts of `receipt_acknowledgment` to the items of `electronic_records`. Change `_receipt_acknowledgment` and ReceiptTests.
- Add schema descriptions: `consent.given` (consent to the use of the record), `required_by_prior_law` (the words of 7001(c)(2)(B) that ESIGN-F14 lists), and `states_paper_option` (a lender with no paper option, as the owner question says).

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

- Gate: `python3 scripts/check_regime_spec.py esign --current && PYTHONPATH=tests python3 -m unittest tests.test_esign_evaluator`
- Result: both commands exited 0. The spec check verified 20 requirements. All 68 evaluator tests passed.
- Date: 2026-12-12.
- Version: the evaluator and pack are 0.1.4.
- Input: `electronic_records[].consent_exemption_cite` records the pinned Regulation B citation. The two receipt facts now belong to each item in `electronic_records`.
- Shared tests: `tests/test_every_regime_fixture.py` and `tests/test_code_wording_citations.py` read a fixture that still has the loan-level `receipt_acknowledgment`. The current schema rejects that field. These tests were not run here. Step `z01-join` of plan `regaudit` updates the shared fixture.

## Resume notes

(none)
