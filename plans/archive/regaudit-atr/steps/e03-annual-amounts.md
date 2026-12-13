---
id: e03-annual-amounts
status: done
depends_on: [e02-income-and-ratio]
touches:
  - compliance_mcp/atr/*
  - tests/test_atr_evaluator.py
  - tests/fixtures/regimes/atr.json
  - specs/regimes/issues/atr.md
  - compliance_common/templates/catalog/atr.yaml
lane: none
gate: python3 scripts/check_regime_spec.py atr --current && PYTHONPATH=tests python3 -m unittest tests.test_atr_evaluator
requirements: [R2]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T02:47:40Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The pack holds the amounts of the official interpretation for 2024 to 2027 as reference data

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-atr/goal.md` and `plans/archive/regaudit-atr/plan.md`.
- `plans/archive/regaudit/reference/audits/atr.md`: the findings ATR-F05. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/atr.md` and `specs/regimes/issues/atr.md`. The specification decides. Do not change it.
- `compliance_mcp/atr/` and `tests/test_atr_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add `pack/annual_amounts.yaml` (manifest file key `annual_amounts`, source `pack-atr-annual-amounts`, type `reference_data`) with one dated record for each year from 2024 to 2027, with the amounts of "Pack values" of the specification. Its note names the source `fr-91-80837`.
- Remove the dated record from `pack/thresholds.yaml`; the file and its manifest citation name only the two tolerances. `_qm_points` and `_qm_price` read the record of the new file for the consummation date.
- A consummation date before 2024 or after 2027 gives `unable_to_determine` with the missing fact `pack_amounts_for_consummation_date`. Add a test for a date in 2023 and in 2028.
- Change `test_points_and_fees_tiers`, `test_price` (line 387 - loan 80000 with a spread of 3.5 is now `satisfied`) and the contract strings at lines 100-101 to the 2026 amounts. Add tests for the probes R1, R2 and P5a to P5d.
- Add one test for each of 2024, 2025 and 2027. The 2025 test uses a loan amount of 20000 and expects the limit 1348.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export atr` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/atr.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- No amount of the pack differs from the quotes of the source `fr-91-80837` in the specification.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py atr --current && PYTHONPATH=tests python3 -m unittest tests.test_atr_evaluator`
Result: passed (spec check ok, 50 tests OK). Date: 2026-12-12.
Shared tests that can fail now: tests that use the 2024 sample loan or the old 2026 demonstration amounts (for example `tests/test_agent_runner.py`, `tests/test_auditor_evaluator.py`). Not run.

## Resume notes

(none)
