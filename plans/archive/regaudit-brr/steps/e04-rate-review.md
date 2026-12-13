---
id: e04-rate-review
status: done
depends_on: [e03-conflicts]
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
claimed_at: "2026-12-13T00:23:21Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The rate review notice reads its written form, its recipients and the Truth in Lending fact

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-brr/goal.md` and `plans/archive/regaudit-brr/plan.md`.
- `plans/archive/regaudit/reference/audits/brr.md`: the findings BRR-F03, BRR-F08. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/brr.md` and `specs/regimes/issues/brr.md`. The specification decides. Do not change it.
- `compliance_mcp/brr/` and `tests/test_brr_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add the form facts and `recipients` to `rate_review_notice` in `compliance_mcp/brr/pack/input.schema.json`, and read them in `_rate_review_notice` as the specification says.
- A loan recorded as subject to the Truth in Lending Act gives `does_not_apply`. Change the row of probe P11 and the row of `test_rate_review_notice` that expects `not_satisfied` for such a loan (BRR-F14 names it).
- Add rows for more than one borrower: the designated person, a primarily liable borrower with no designation, no permitted recipient (`not_satisfied`), and recipients not recorded (`unable_to_determine`). Change `case()` and `tests/fixtures/regimes/brr.json`.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export brr` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/brr.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- `sample_loan.json`. If its `brr_case` needs the new facts, write it under "Resume notes" for the parent plan.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py brr --current && PYTHONPATH=tests python3 -m unittest tests.test_brr_evaluator`
Result: passed (43 tests, 28 requirements). Date: 2026-12-12.
Evaluator and pack version: 0.1.4.
The shared files `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json` are unchanged.

## Resume notes

- For the parent plan: the `brr_case` of `sample_loan.json` needs `rate_review_notice.in_writing`, `clear_and_conspicuous`, `easy_to_read`, `keepable` and `recipients`. Without them the rule gives `unable_to_determine`.
- `tests/fixtures/regimes/brr.json` holds the new facts. The prompt and the other regime files are for later steps.
