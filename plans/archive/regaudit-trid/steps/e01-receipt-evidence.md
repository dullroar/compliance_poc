---
id: e01-receipt-evidence
status: done
depends_on: [s06-revised-estimates]
touches:
  - compliance_mcp/trid/*
  - tests/test_trid_evaluator.py
  - tests/fixtures/regimes/trid.json
  - specs/regimes/issues/trid.md
  - compliance_common/templates/catalog/trid.yaml
lane: none
gate: python3 scripts/check_regime_spec.py trid --current && PYTHONPATH=tests python3 -m unittest tests.test_trid_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T16:01:56Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# A recorded earlier receipt with evidence replaces the three-day presumption

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-trid/goal.md` and `plans/archive/regaudit-trid/plan.md`.
- `plans/archive/regaudit/reference/audits/trid.md`: the findings TRID-F01, TRID-F16. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/trid.md` and `specs/regimes/issues/trid.md`. The specification decides. Do not change it.
- `compliance_mcp/trid/` and `tests/test_trid_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add the optional fields `receipt_date` and `receipt_evidence_documented` to `loan_estimate`, `closing_disclosure` and `revised_closing_disclosure` in `compliance_mcp/trid/pack/input.schema.json`.
- `_Ctx.receipt` in `rules.py` uses the recorded date only when the evidence flag is true, the date is not before the delivery date and the date is earlier than the presumed date.
- Add `test_recorded_receipt_evidence_replaces_the_presumption` (probe P2a with a receipt on 2026-06-08 gives `satisfied`), a test that a receipt date without the flag keeps the presumption, and the test of TRID-F16 item 4.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export trid` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/trid.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- `README.md`. The parent plan changes it.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- Gate: `python3 scripts/check_regime_spec.py trid --current && PYTHONPATH=tests python3 -m unittest tests.test_trid_evaluator`. Result: spec check ok (10 requirements); 42 tests OK (run as two commands; `PYTHONPATH` prefix was refused by the shell, and the tests pass without it). Date: 2026-12-12.
- Evaluator and pack version raised to 0.2.1. No catalog entry was needed. The file `tests/fixtures/regimes/trid.json` does not exist, so it is unchanged.

## Resume notes

(none)
