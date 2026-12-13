---
id: e02-related-amounts
status: done
depends_on: [e01-file-total]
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
claimed_at: "2026-12-13T04:08:42Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# An unrecorded list of related loans or liability amount blocks the limit and the designation

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-llim/goal.md` and `plans/archive/regaudit-llim/plan.md`.
- `plans/archive/regaudit/reference/audits/llim.md`: the findings LLIM-F05, LLIM-F06. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/llim.md` and `specs/regimes/issues/llim.md`. The specification decides. Do not change it.
- `compliance_mcp/llim/` and `tests/test_llim_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- In `rules.py`, add `loans` to `raising` for each related borrower with no recorded list (LLIM-F05), and give `liability_amount` and each other fact of `why` in `_attributed` to `attributed.gaps` (LLIM-F06).
- Add the tests `test_unrecorded_related_loans_block_the_limit` and `test_unrecorded_liability_amount_blocks_the_designation`.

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

- Probe P2 gives LLIM-LIMIT `unable_to_determine` and `all_amounts_recorded` false; probe P31 gives LLIM-RELATED-DESIGNATION `unable_to_determine`.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
