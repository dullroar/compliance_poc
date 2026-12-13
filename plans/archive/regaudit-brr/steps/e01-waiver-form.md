---
id: e01-waiver-form
status: done
depends_on: [s07-scope-and-wording]
touches:
  - compliance_mcp/brr/*
  - tests/test_brr_evaluator.py
  - tests/fixtures/regimes/brr.json
  - specs/regimes/issues/brr.md
  - compliance_common/templates/catalog/brr.yaml
lane: none
gate: python3 scripts/check_regime_spec.py brr --current && PYTHONPATH=tests python3 -m unittest tests.test_brr_evaluator
requirements: [R2]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T00:19:32Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# A paragraph (b) waiver needs no counsel statement

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-brr/goal.md` and `plans/archive/regaudit-brr/plan.md`.
- `plans/archive/regaudit/reference/audits/brr.md`: the findings BRR-F01. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/brr.md` and `specs/regimes/issues/brr.md`. The specification decides. Do not change it.
- `compliance_mcp/brr/` and `tests/test_brr_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Change `_waiver` in `compliance_mcp/brr/rules.py`. The counsel statement is tested only when the waiver rests on 617.7010(c).
- Add the rows of probes P2 and P2b (SBA guarantee on a syndicated loan) to `test_waiver_form`.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export brr` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/brr.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py brr --current && PYTHONPATH=tests python3 -m unittest tests.test_brr_evaluator`.
Result: `ok brr: 28 requirements`; 39 tests, OK. Run as two commands on 2026-12-12. Evaluator version 0.1.1, pack version 0.1.1.
Reading: the counsel statement is decided only when the syndication path is open, the paragraph (b) paths are closed and the SBA fact is recorded. When both paragraphs are open or unrecorded, the outcome is `unable_to_determine`.
Test change: the `syndicated` fixture of `test_waiver_form` now records `sba_guaranteed: False`, so the old row for a missing counsel statement keeps its `not_satisfied` outcome. A new row with no SBA fact gives `unable_to_determine`.

## Resume notes

(none)
