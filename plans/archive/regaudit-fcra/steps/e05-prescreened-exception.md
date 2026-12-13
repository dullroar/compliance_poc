---
id: e05-prescreened-exception
status: done
depends_on: [e04-tiered-top-group]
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
claimed_at: "2026-12-13T02:15:05Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The prescreened exception needs the recorded fact that no consumer report set the terms after the response

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-fcra/goal.md` and `plans/archive/regaudit-fcra/plan.md`.
- `plans/archive/regaudit/reference/audits/fcra.md`: the findings FCRA-F07. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/fcra.md` and `specs/regimes/issues/fcra.md`. The specification decides. Do not change it.
- `compliance_mcp/fcra/` and `tests/test_fcra_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add a fact such as `prescreened_terms_set_from_report_after_response` to `pack/input.schema.json`, with a description, and its field entry to the catalog. Add a description to `prescreened_firm_offer` that names both conditions of 1022.74(c)(1).
- Change the exception in `rules.py` (near `_method_due`) - it applies only when `prescreened_firm_offer` is true and the new fact is false. When the new fact is true or not recorded, the notice stays due by the method.
- Change `RequiredTests.test_exceptions`, and add tests for probe P5 with the new fact true, false and not recorded. Expected for true and for not recorded - `FCRA-RBP-REQUIRED` is `applies`.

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

- Probe P5 with the new fact true or not recorded does not give `Compliant`.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py fcra --current && PYTHONPATH=tests python3 -m unittest tests.test_fcra_evaluator`
Result: spec check ok (22 requirements); 53 tests ran, OK. Date: 2026-12-12.
Changes: new fact `prescreened_terms_set_from_report_after_response` (schema, catalog); the exception in `rules.py` needs it to be false; `EVALUATOR_VERSION` and pack version are 0.1.5; tests for P5 with the fact true, false and not recorded.

## Resume notes

(none)
