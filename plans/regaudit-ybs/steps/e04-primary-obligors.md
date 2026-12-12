---
id: e04-primary-obligors
status: pending
depends_on: [e03-entity-rules]
touches:
  - compliance_mcp/ybs/*
  - tests/test_ybs_evaluator.py
  - tests/fixtures/regimes/ybs.json
  - specs/regimes/issues/ybs.md
  - compliance_common/templates/catalog/ybs.yaml
  - tests/fixtures/ybs/scenarios.json
  - tests/fixtures/ybs/representative_loan_cases.json
  - sample_ybs_case.json
lane: none
gate: python3 scripts/check_regime_spec.py ybs --current && PYTHONPATH=tests python3 -m unittest tests.test_ybs_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: ""
claimed_at: ""
evidence: ""
---

# The record classifies the loan from its primary obligors

Write for an agent with no chat history.

## Read first

- `plans/regaudit-ybs/goal.md` and `plans/regaudit-ybs/plan.md`.
- `plans/regaudit/reference/audits/ybs.md`: the findings YBS-F07. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/regaudit/reference/audits/ybs.md`, part "Known issues review", and `specs/regimes/issues/ybs.md`: the deferred issues "YBS different results for requested subjects". The audit says that each one gives a wrong answer now.
- `specs/regimes/ybs.md` and `specs/regimes/issues/ybs.md`. The specification decides. Do not change it.
- `compliance_mcp/ybs/` and `tests/test_ybs_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- `input.schema.json`: `primary_obligor_ids` replaces `determination_subject_ids`. `rules.py` `evaluate_ybs`: add the rules YBS-CASE-*-OBLIGORS and take the classification of the record from them. An unknown ID is a validation error. Add the catalog entries.
- Rename the field in each fixture and in `sample_ybs_case.json`. Give a list to each fixture that has none. A list that is not recorded gives "Unable To Determine", never a category.
- Add the fixtures `joint-borrowers-one-young` (the loan is Young), `joint-borrowers-combined-income` (each income under the limit, the sum is not: not Small), `guarantor-not-counted` and `primary-obligors-not-recorded`.
- Add a test that each record with the result "Potential Issue" has one finding or more (probes P4, P8, P12).

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export ybs` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/ybs.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
