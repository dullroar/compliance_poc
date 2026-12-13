---
id: e01-origination-date
status: done
depends_on: [s05-primary-obligors]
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
claimed_by: claude sonnet
claimed_at: "2026-12-12T18:53:44Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The age, the experience and the threshold record use the date the loan is originally made

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-ybs/goal.md` and `plans/archive/regaudit-ybs/plan.md`.
- `plans/archive/regaudit/reference/audits/ybs.md`: the findings YBS-F04. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/ybs.md` and `specs/regimes/issues/ybs.md`. The specification decides. Do not change it.
- `compliance_mcp/ybs/` and `tests/test_ybs_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- `input.schema.json`: add `loan_origination_date` (a date or null, with a description from the Scope). `rules.py`: `_person_categories` calculates the age to this date, and `evaluate_ybs` takes the threshold record of this date.
- Date not recorded: the rules that the specification names give `unable_to_determine`, the missing fact is `loan_origination_date`, and no category is `eligible`. A date before 2024-01-01: "Unable To Determine", as for no threshold record.
- Add `loan_origination_date` to each fixture and to `sample_ybs_case.json`, so that their results do not change. Add a catalog field entry for the fact.
- Add the tests `test_age_is_measured_at_the_date_the_loan_is_made` (probe M3: age 34 on the origination date, 35 or more on the evaluation date), a case with the date not recorded, and the cases 2023-12-31 and 2024-01-01.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export ybs` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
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

Gate: `python3 scripts/check_regime_spec.py ybs --current && PYTHONPATH=tests python3 -m unittest tests.test_ybs_evaluator`. Result: pass (42 tests OK). Date: 2026-12-12.
Steps s02 to s05 had already added the schema fact, the rules, the fixtures and the catalog field. This step adds the named age test (probe M3), the 2024-01-01 case, and raises EVALUATOR_VERSION to 0.4.0 and the pack version to 0.3.0.

## Resume notes

(none)
