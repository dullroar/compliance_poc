---
id: e01-hardware-and-cites
status: done
depends_on: [s07-cites-and-result]
touches:
  - compliance_mcp/esign/*
  - tests/test_esign_evaluator.py
  - tests/fixtures/regimes/esign.json
  - specs/regimes/issues/esign.md
  - compliance_common/templates/catalog/esign.yaml
lane: none
gate: python3 scripts/check_regime_spec.py esign --current && PYTHONPATH=tests python3 -m unittest tests.test_esign_evaluator
requirements: [R2]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T03:21:48Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The hardware rule reads its own statement, and the catalog cites follow the changed authorities

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-esign/goal.md` and `plans/archive/regaudit-esign/plan.md`.
- `plans/archive/regaudit/reference/audits/esign.md`: the findings ESIGN-F04, ESIGN-F13, ESIGN-F17. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/esign.md` and `specs/regimes/issues/esign.md`. The specification decides. Do not change it.
- `compliance_mcp/esign/` and `tests/test_esign_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Remove the second condition of `_hardware_statement` in `compliance_mcp/esign/rules.py` (`run.statement.get("provided") is False`).
- `test_no_statement_fails_each_rule` expects `satisfied` for ESIGN-HARDWARE-SOFTWARE-STATEMENT (probe P2). Add a case with no requirements statement.
- Set the catalog `cite` of each requirement whose authorities the spec steps changed (the subclauses of ESIGN-F13, and the new authorities of ESIGN-COVERAGE, ESIGN-CHANGE-NEW-DEMONSTRATION and ESIGN-CONSENT-AFFIRMATIVE), so that `test_each_catalog_cite_is_the_citations_of_the_requirement` passes.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export esign` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/esign.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- The catalog keys other than `cite`. The catalog step changes them.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py esign --current && PYTHONPATH=tests python3 -m unittest tests.test_esign_evaluator`
Result: both parts pass (20 requirements; 54 tests OK). Date: 2026-12-12.
Changes: `_hardware_statement` no longer reads the requirements statement; new test `test_hardware_rule_reads_only_its_own_statement`; `test_no_statement_fails_each_rule` now expects satisfied for the hardware rule; evaluator and pack version 0.1.1; authorities exported. The catalog cites already matched the specification, so `esign.yaml` is unchanged.

## Resume notes

(none)
