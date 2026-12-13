---
id: e06-escrow
status: done
depends_on: [e05-notice-terms]
touches:
  - compliance_mcp/fzd/*
  - tests/test_fzd_evaluator.py
  - tests/fixtures/regimes/fzd.json
  - specs/regimes/issues/fzd.md
  - compliance_common/templates/catalog/fzd.yaml
lane: none
gate: python3 scripts/check_regime_spec.py fzd --current && PYTHONPATH=tests python3 -m unittest tests.test_fzd_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T21:57:43Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# An unrecorded escrow exception fact gives unable_to_determine, and a date before the pack start is not judged

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-fzd/goal.md` and `plans/archive/regaudit-fzd/plan.md`.
- `plans/archive/regaudit/reference/audits/fzd.md`: the findings FZD-F05, FZD-F07, FZD-F19. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/fzd.md` and `specs/regimes/issues/fzd.md`. The specification decides. Do not change it.
- `compliance_mcp/fzd/` and `tests/test_fzd_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- In `rules.py` lines 222-233, when escrow is recorded as not set up and a necessary fact is absent, give `unable_to_determine` with the missing fact. Add tests for the probes P6a, P6b and P6c.
- Set `effective_start` and `authority_note` in `pack/thresholds.yaml` as the specification says, and `source_type` of the two regulatory values (FZD-F19 item 5). Test the result of `threshold_record` at `rules.py:296`.
- Change or remove the test of 2015-12-31 (lines 154-156); add the probes P12 and P12b. Write the description of `senior_lien_flood_insured` (FZD-F19 item 4).

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export fzd` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/fzd.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py fzd --current && PYTHONPATH=tests python3 -m unittest tests.test_fzd_evaluator`
Result: pass (spec check ok; 37 tests ok). Date: 2026-12-12.
Changes: evaluator 0.8.0 and pack 0.8.0. An escrow that is not set up, with `term_months`, `lien_position` or `senior_lien_flood_insured` (subordinate lien) absent, gives `unable_to_determine` (P6a, P6b, P6c). `effective_start` is 2019-07-01; an earlier transaction date gives Unable To Determine with one FZD-APPLICABILITY rule (P12, P12b). The thresholds file has `source_type: regulatory` and a corrected `authority_note`. The schema describes `senior_lien_flood_insured`. The test of 2015-12-31 is removed, because that date is now before the pack start.

## Resume notes

- No fixture file `tests/fixtures/regimes/fzd.json` and no catalog change were necessary. Catalog field entries for the new missing facts are left to step `c01-catalog`.
- The `source_type: regulatory` of the thresholds file covers the notice lead time (mark P) too; the `authority_note` says so.
