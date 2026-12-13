---
id: e02-exempt-items
status: done
depends_on: [e01-abundance-caution]
touches:
  - compliance_mcp/cev/*
  - tests/test_cev_evaluator.py
  - tests/fixtures/regimes/cev.json
  - specs/regimes/issues/cev.md
  - compliance_common/templates/catalog/cev.yaml
lane: none
gate: python3 scripts/check_regime_spec.py cev --current && PYTHONPATH=tests python3 -m unittest tests.test_cev_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T23:53:52Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# In a loan that needs an appraisal, an exempt real property item needs only a valuation

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-cev/goal.md` and `plans/archive/regaudit-cev/plan.md`.
- `plans/archive/regaudit/reference/audits/cev.md`: the findings CEV-F02. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/cev.md` and `specs/regimes/issues/cev.md`. The specification decides. Do not change it.
- `compliance_mcp/cev/` and `tests/test_cev_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- `rules.py`: when CEV-APPRAISAL-REQUIRED is `applies`, `_appraiser`, `_certified`, `_interstate` and `_independence` read only the real property items that are not exempt (exception 3 or 4). If each item is exempt, the present outcome stays.
- `_exception_documented` applies to an exempt item with no appraisal by a State licensed or State certified appraiser, also when another item needs an appraisal.
- Add tests for a loan of $600,000 with one item that is not exempt and one exempt item with a valuation: CEV-APPRAISAL-REQUIRED `applies`, CEV-APPRAISER-LICENSED reads the first item only, and a missing justification gives CEV-EXCEPTION-DOCUMENTED `not_satisfied`.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export cev` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/cev.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- A valuation of the exempt item gives no `not_satisfied` appraiser rule, and a valuation of the other item gives CEV-APPRAISER-LICENSED `not_satisfied`.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- Gate: `python3 scripts/check_regime_spec.py cev --current && PYTHONPATH=tests python3 -m unittest tests.test_cev_evaluator`
- Result: `ok cev: 24 requirements`; 56 tests, OK (the test run used `env PYTHONPATH=tests` because the shell refused the bare prefix).
- Date: 2026-12-12
- Evaluator 0.1.2 and pack 0.1.2. Exception 3 and 4 are read for each item. No catalog entry changed.

## Resume notes

(none)
