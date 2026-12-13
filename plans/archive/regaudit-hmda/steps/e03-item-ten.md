---
id: e03-item-ten
status: done
depends_on: [e02-not-applicable]
touches:
  - compliance_mcp/hmda/*
  - tests/test_hmda_evaluator.py
  - tests/fixtures/regimes/hmda.json
  - specs/regimes/issues/hmda.md
  - compliance_common/templates/catalog/hmda.yaml
lane: none
gate: python3 scripts/check_regime_spec.py hmda --current && PYTHONPATH=tests python3 -m unittest tests.test_hmda_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T20:19:40Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Item 10 accepts a negative income, the entity reports and the absent co-applicant report

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hmda/goal.md` and `plans/archive/regaudit-hmda/plan.md`.
- `plans/archive/regaudit/reference/audits/hmda.md`: the findings HMDA-F02, HMDA-F18. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/hmda.md`, part "Known issues review", and `specs/regimes/issues/hmda.md`: the deferred issues "HMDA-LAR-10 age and income of an applicant who is not a natural person", "HMDA-LAR-10 appendix B duties not tested". The audit says that each one gives a wrong answer now.
- `specs/regimes/hmda.md` and `specs/regimes/issues/hmda.md`. The specification decides. Do not change it.
- `compliance_mcp/hmda/` and `tests/test_hmda_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- `lar.py` (income check near line 361): income is a number with no lower limit. Add `test_a_negative_income_is_a_valid_report`.
- Age and income of an applicant who is not a natural person are "not applicable"; add a co-applicant age field to the schema. Change `test_an_applicant_who_is_not_a_natural_person` (line 494).
- The absent co-applicant report of appendix B paragraph 5 is valid for each application mode. Add `test_an_absent_co_applicant` with `application_mode="in_person"`.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export hmda` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/hmda.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py hmda --current` passed (58 requirements). `python3 -m unittest tests.test_hmda_evaluator` passed (62 tests; run without the `PYTHONPATH=tests` prefix, which the shell denied). Date: 2026-12-12.

## Resume notes

- Built the more restrictive reading: for an applicant who is not a natural person, a numeric age or income is not valid; only "not applicable" is. The same holds for the co-applicant age. The audit probes call the numeric report wrong. The specification says "valid", not "required", for age and income.
- A co-applicant age field `co_applicant_age` is required when a co-applicant is present, unless the loan is purchased.
- The co-applicant "information not provided" report is valid in each application mode, because the case does not record that the co-applicant is absent.
- `EVALUATOR_VERSION` and the pack version are now 0.3.3.
