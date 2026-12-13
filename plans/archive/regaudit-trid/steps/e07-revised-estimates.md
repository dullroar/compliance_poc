---
id: e07-revised-estimates
status: done
depends_on: [e06-good-faith]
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
claimed_at: "2026-12-12T16:10:44Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# A lower revised estimate lowers the baseline only after a rate lock

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-trid/goal.md` and `plans/archive/regaudit-trid/plan.md`.
- `plans/archive/regaudit/reference/audits/trid.md`: the findings TRID-F09. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/trid.md` and `specs/regimes/issues/trid.md`. The specification decides. Do not change it.
- `compliance_mcp/trid/` and `tests/test_trid_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- `_excess` in `rules.py`, zero tolerance: the baseline of a documented revision is the larger of `disclosed_amount` and `revised_amount`. For `interest_rate_dependent` a lower `revised_amount` is the baseline, documented or not. A note names each revised amount that was not used.
- Ten percent group: `ten_base` is the larger of the total of the disclosed amounts and the total with each counted revision. `lender_credits`: the baseline is the smaller of `disclosed_total` and a documented `revised_total`; a rate lock `revised_total` replaces `disclosed_total`.
- A lower `revised_amount` with no `revision_reason`: test both baselines; a changed outcome gives `unable_to_determine` with the missing fact `revision_reason`. Add its catalog field entry and the schema description of `revised_amount`.
- Tests: probe P15 gives `satisfied`; P15 with `interest_rate_dependent` gives `not_satisfied`, excess 100; P15 with no reason gives `unable_to_determine`; lender credits 750, documented revised 900, actual 800 give no excess, and with a rate lock an excess of 100.
- Test `test_ten_percent_baseline_compares_totals`: shoppable charges 1000 revised to 1300 and 500 revised to 400 (both documented, `changed_circumstance_settlement`), actual total 1900: baseline 1700, limit 1870, excess 30.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export trid` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/trid.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- A documented revised amount above the disclosed amount gives the same outcome as before this step.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py trid --current && PYTHONPATH=tests python3 -m unittest tests.test_trid_evaluator`. Result: passed (66 tests). Date: 2026-12-12.

## Resume notes

(none)
