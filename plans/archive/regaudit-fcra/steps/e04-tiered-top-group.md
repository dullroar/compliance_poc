---
id: e04-tiered-top-group
status: done
depends_on: [e03-notice-or-disclosure]
touches:
  - compliance_mcp/fcra/*
  - tests/test_fcra_evaluator.py
  - tests/fixtures/regimes/fcra.json
  - specs/regimes/issues/fcra.md
  - compliance_common/templates/catalog/fcra.yaml
lane: none
gate: python3 scripts/check_regime_spec.py fcra --current && PYTHONPATH=tests python3 -m unittest tests.test_fcra_evaluator
requirements: [R2]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T02:14:12Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The tiered method tests the lender's top group against the range of the text

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-fcra/goal.md` and `plans/archive/regaudit-fcra/plan.md`.
- `plans/archive/regaudit/reference/audits/fcra.md`: the findings FCRA-F16. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/fcra.md`, part "Known issues review", and `specs/regimes/issues/fcra.md`: the deferred issues "Tiered pricing with five or more tiers". The audit says that each one gives a wrong answer now.
- `specs/regimes/fcra.md` and `specs/regimes/issues/fcra.md`. The specification decides. Do not change it.
- `compliance_mcp/fcra/` and `tests/test_fcra_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add the fact of the top group to `pack/input.schema.json` and its field entry to the catalog. Add `top_group_minimum_tiers` with the value 2 to `pack/thresholds.yaml` (FCRA-F16).
- Change the tier test in `rules.py` as the specification says. A tier between the smallest and the largest permitted group with no recorded top group gives `unable_to_determine`, not `applies` and not `does_not_apply`.
- Change `RequiredTests.test_tiered_pricing` to cases with 7, 10, 13, 15 and 20 tiers (probe P2). Seven tiers - tier 2 is due no notice, and tier 3 is due a notice also with a recorded top group of three.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export fcra` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/fcra.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- Gate part 1: `python3 scripts/check_regime_spec.py fcra --current` gave "ok fcra: 22 requirements" (2026-12-12).
- Gate part 2: `python3 -m unittest tests.test_fcra_evaluator` ran 53 tests, OK (2026-12-12). The Bash tool refused the form with the `PYTHONPATH=tests` prefix, so I ran it without the prefix. The driver runs the full gate.
- Evaluator and pack version are now 0.1.4. No fixture hash or decision ID in `touches` needed a repair.

## Resume notes

(none)
