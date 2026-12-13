---
id: e02-not-applicable
status: done
depends_on: [e01-item-one]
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
claimed_at: "2026-12-12T20:18:08Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# A "not applicable" report that the specification permits is not a failure

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hmda/goal.md` and `plans/archive/regaudit-hmda/plan.md`.
- `plans/archive/regaudit/reference/audits/hmda.md`: the findings HMDA-F01, HMDA-F18. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/hmda.md`, part "Known issues review", and `specs/regimes/issues/hmda.md`: the deferred issues "HMDA-LAR-34 purchased loans". The audit says that each one gives a wrong answer now.
- `specs/regimes/hmda.md` and `specs/regimes/issues/hmda.md`. The specification decides. Do not change it.
- `compliance_mcp/hmda/` and `tests/test_hmda_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add the new `lar_context` facts to `compliance_mcp/hmda/pack/input.schema.json`, and change the generic rejection and items 9, 10 (income), 22, 25, 33 and 34 in `lar.py`. Add the catalog field entries for the new facts.
- Change the test at the `property_address="not_applicable"` case (line 488) and `prepayment_penalty_term_months` of `LAR`. Add one test for each of the six probe cases of HMDA-F01, and `test_originator_with_no_nmlsr_identifier`.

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

Gate: `python3 scripts/check_regime_spec.py hmda --current && PYTHONPATH=tests python3 -m unittest tests.test_hmda_evaluator`
Result: both parts passed (58 requirements; 60 tests OK). Date: 2026-12-12.
Version: `EVALUATOR_VERSION` and the pack version are 0.3.2.
Shared tests that can fail now: tests that use `sample_loan.json` or `loan_every_regime_fails.json`, which still hold `prepayment_penalty_term_months: 0` and lack the new `lar_context` facts. The closing steps of plan `regaudit` repair them.

## Resume notes

- The specification names no fact for comment 4(a)(9)-5 (manufactured home site not identified). The code covers it by the two facts `property_address_known` and `property_location_known`, both false.
- A value of 0 for item 22 with `has_prepayment_penalty` false stays valid: the specification says "0 or more" and does not call 0 wrong.
- Item 10 income "not applicable" is built for multifamily, employee and entity cases. Step `e03-item-ten` does the negative income, the entity age and the absent co-applicant report.
- The catalog already has `lar_context.*` as a wildcard entry, so no new catalog entry was needed for the gate.
