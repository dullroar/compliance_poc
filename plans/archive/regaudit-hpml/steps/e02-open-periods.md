---
id: e02-open-periods
status: done
depends_on: [e01-business-days]
touches:
  - compliance_mcp/hpml/*
  - tests/test_hpml_evaluator.py
  - tests/fixtures/regimes/hpml.json
  - specs/regimes/issues/hpml.md
  - compliance_common/templates/catalog/hpml.yaml
lane: none
gate: python3 scripts/check_regime_spec.py hpml --current && PYTHONPATH=tests python3 -m unittest tests.test_hpml_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T15:40:21Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# A statement or copy that is not yet due gives unable_to_determine, not a failure

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hpml/goal.md` and `plans/archive/regaudit-hpml/plan.md`.
- `plans/archive/regaudit/reference/audits/hpml.md`: the findings HPML-F01, HPML-F11. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/hpml.md` and `specs/regimes/issues/hpml.md`. The specification decides. Do not change it.
- `compliance_mcp/hpml/` and `tests/test_hpml_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- `_disclosure`: a statement recorded as not given is `not_satisfied` only when the period has ended, as the specification states. Add two cases to `HPMLDisclosureTests`, one of them the probe of HPML-F01.
- `_copy`: when the review date is recorded and the 30 days of (c)(6)(ii)(B) have not ended, give `unable_to_determine` with no missing fact (probe P7).
- HPML-APPRAISAL-SECOND records `consummation_date` as a missing fact that the catalog does not route to it; let the catalog entries of `consummation_date` and `review_date` resolve to each rule that reports them (probe Q3).

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export hpml` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/hpml.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py hpml --current && PYTHONPATH=tests python3 -m unittest tests.test_hpml_evaluator`. Result: both pass (53 tests OK). Date: 2026-12-12.
Changes: `_disclosure` gives `unable_to_determine` until the period has ended; `_copy` gives `unable_to_determine` with no missing fact inside the 30 days; the catalog entries of `consummation_date` and `review_date` use `HPML-APPRAISAL-*`. `EVALUATOR_VERSION` and the pack version are 0.3.1.

## Resume notes

(none)
