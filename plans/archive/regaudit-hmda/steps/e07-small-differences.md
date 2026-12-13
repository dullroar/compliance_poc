---
id: e07-small-differences
status: done
depends_on: [e06-agricultural]
touches:
  - compliance_mcp/hmda/*
  - tests/test_hmda_evaluator.py
  - tests/fixtures/regimes/hmda.json
  - specs/regimes/issues/hmda.md
  - compliance_common/templates/catalog/hmda.yaml
lane: none
gate: python3 scripts/check_regime_spec.py hmda --current && PYTHONPATH=tests python3 -m unittest tests.test_hmda_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T20:25:47Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The code, the pack files and the specification agree on the denial limit, the unit count, the numbers and the NMLSR name

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hmda/goal.md` and `plans/archive/regaudit-hmda/plan.md`.
- `plans/archive/regaudit/reference/audits/hmda.md`: the findings HMDA-F09, HMDA-F11, HMDA-F16, HMDA-F17. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/hmda.md` and `specs/regimes/issues/hmda.md`. The specification decides. Do not change it.
- `compliance_mcp/hmda/` and `tests/test_hmda_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- HMDA-LAR-DENIAL-REASON-LIMIT has basis `regulatory` in `rules.py` (line 209). Change and rename the test at line 448.
- Item 31 gives `not_satisfied` for a multifamily dwelling with fewer than 5 total units (HMDA-F16). Add the test.
- Move the numbers of `lar.py` that HMDA-F17 names into a pack file, and make the manifest `type` of the pack files agree with the specification.
- Use "NMLSR identifier" in `compliance_mcp/hmda/pack/lar_items.yaml` (item 34).

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export hmda` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/hmda.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py hmda --current && PYTHONPATH=tests python3 -m unittest tests.test_hmda_evaluator`. Result: spec check ok (58 requirements); 71 tests OK (run without the `PYTHONPATH` prefix, which the shell refused). Date: 2026-12-12.

## Resume notes

(none)
