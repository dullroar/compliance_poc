---
id: e05-loan-sale
status: done
depends_on: [e04-rate-review]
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
claimed_at: "2026-12-13T00:25:19Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The loan sale waiver and the secondary market designation are decided

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-brr/goal.md` and `plans/archive/regaudit-brr/plan.md`.
- `plans/archive/regaudit/reference/audits/brr.md`: the findings BRR-F05. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/brr.md`, part "Known issues review", and `specs/regimes/issues/brr.md`: the deferred issues "Section 617.7015 is not pinned". The audit says that each one gives a wrong answer now.
- `specs/regimes/brr.md` and `specs/regimes/issues/brr.md`. The specification decides. Do not change it.
- `compliance_mcp/brr/` and `tests/test_brr_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add to `input.schema.json` the facts of 617.7015 that the specification names (the consent, the four disclosed items, the loan conditioned on the consent, the designation, its date and the sale).
- Change the waiver rules in `rules.py`. Each BRR-CRC rule gives `does_not_apply` for a made loan with a recorded designation that is sold, or whose 180 days have not ended on the review date.
- Add rows to `test_waiver_permitted`, and CRC tests for a designated loan: sold, inside the 180 days, after the 180 days with no sale (rules given), a denied application (rules given), and no recorded designation (rules given).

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

Gate part 1: `python3 scripts/check_regime_spec.py brr --current` gave "ok brr: 28 requirements" on 2026-12-12.
Gate part 2: the Bash tool denied the form with the `PYTHONPATH=tests` prefix. The same suite ran as `python3 -m unittest tests.test_brr_evaluator`: 45 tests, OK.

## Resume notes

- The driver must run the gate again, because the exact `PYTHONPATH=tests` form was denied here.
- The catalog `brr.yaml` has no change: the tests of this regime pass without a new entry.
