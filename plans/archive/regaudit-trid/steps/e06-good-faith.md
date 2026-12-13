---
id: e06-good-faith
status: done
depends_on: [e05-coverage]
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
claimed_at: "2026-12-12T16:09:06Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Lender credits and the charges of (e)(3)(iii) get a result only from recorded facts

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-trid/goal.md` and `plans/archive/regaudit-trid/plan.md`.
- `plans/archive/regaudit/reference/audits/trid.md`: the findings TRID-F06, TRID-F17. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/trid.md`, part "Known issues review", and `specs/regimes/issues/trid.md`: the deferred issues "TRID charges of (e)(3)(iii)". The audit says that each one gives a wrong answer now.
- `specs/regimes/trid.md` and `specs/regimes/issues/trid.md`. The specification decides. Do not change it.
- `compliance_mcp/trid/` and `tests/test_trid_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add `lender_credits` (`disclosed_total`, `actual_total`, `revised_total`, `revision_reason`, `revision_documented`) to `input.schema.json`. `_excess` counts a shortfall as a zero tolerance excess.
- A charge of the category `no_tolerance_bona_fide` without the new recorded fact gives `unable_to_determine`. Change `test_no_tolerance_bona_fide_charges_are_not_tested`: the issue says its old outcome is wrong (probe P9).
- TRID-F17 item 3: a charge with `recording_fee: true` and `category: zero_tolerance` gives `unable_to_determine` with the reason "conflicting evidence". Item 5: the description of `paid_to_creditor_or_affiliate` names the mortgage broker case.
- Tests: `test_reduced_lender_credit_is_a_zero_tolerance_excess` (probe P4), the item 3 case, and the catalog field entries.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export trid` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/trid.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- The baseline of a revised amount in `_excess`. The step evaluator `revised-estimates` changes it.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py trid --current && PYTHONPATH=tests python3 -m unittest tests.test_trid_evaluator`. Result: passed (63 tests). Date: 2026-12-12.

## Resume notes

- Evaluator and pack version are 0.2.6. `tests/fixtures/regimes/trid.json` does not exist, so it was not changed.
- Charges of `no_tolerance_bona_fide` need the facts `estimate_best_information` and `bona_fide`, as the specification says (`bona_fide` is not needed when `paid_to_creditor_or_affiliate` is false).
- A lender credit baseline follows the specification line on lender credits: a rate lock replaces the disclosed total; another documented revision lowers it.
- A recording fee with the category `zero_tolerance` is tried in both groups. It gives `unable_to_determine` when the result would be `satisfied`. A firm `not_satisfied` stays.
