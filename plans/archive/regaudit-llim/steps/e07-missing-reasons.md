---
id: e07-missing-reasons
status: done
depends_on: [e06-transition]
touches:
  - compliance_mcp/llim/*
  - tests/test_llim_evaluator.py
  - tests/fixtures/regimes/llim.json
  - specs/regimes/issues/llim.md
  - compliance_common/templates/catalog/llim.yaml
lane: none
gate: python3 scripts/check_regime_spec.py llim --current && PYTHONPATH=tests python3 -m unittest tests.test_llim_evaluator
requirements: [R2]
tier: standard
claimed_by: codex cli-default
claimed_at: "2026-12-13T04:25:52Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# A recorded fact is never reported as missing, and the pack values have the right label and start date

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-llim/goal.md` and `plans/archive/regaudit-llim/plan.md`.
- `plans/archive/regaudit/reference/audits/llim.md`: the findings LLIM-F15, LLIM-F16. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/llim.md` and `specs/regimes/issues/llim.md`. The specification decides. Do not change it.
- `compliance_mcp/llim/` and `tests/test_llim_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Give each entry of `missing_facts` that LLIM-F15 names a `reason` that states the condition (a conflict, a wrong value, a duty not yet due, no pack values for the date). Add one test for each reason. No outcome changes.
- In `compliance_mcp/llim/pack/thresholds.yaml`, set the source type to `reference_data` (suite convention S-4; the file holds only numbers that the regulation prints). Set `effective_start` to '2012-07-01', the effective date of the 15 percent limit in the pinned source `fr-77-39387`; the other values are older. Write this answer in the issue "Date of the pack values".
- A test for "no pack values for the date" uses a date of the loan before 2012-07-01.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export llim` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/llim.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
