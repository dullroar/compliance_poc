---
id: j01-sample-cases
status: blocked
depends_on: []
touches:
  - sample_loan.json
  - sample_ybs_case.json
  - tests/fixtures/loan_every_regime_fails.json
  - tests/test_auditor_evaluator.py
lane: none
gate: python3 plans/regaudit/tools/plan_tool.py check-sample-cases && PYTHONPATH=tests python3 -m unittest tests.test_auditor_evaluator tests.test_every_regime_fixture
requirements: [R1]
tier: standard
claimed_by: ""
claimed_at: ""
evidence: ""
---

# The shared regime cases follow the input schemas that the regime plans changed

Write for an agent with no chat history.

The orchestrator added this step by hand on 2026-12-12; the generator does not make it. Do not run the generator for this plan.

The auditor reads the results of the 18 domain regimes. Its tests build those results from the regime cases of `sample_loan.json`
(`<key>_case`). The regime plans of the series changed some input schemas, and the shared cases did not follow, so each step of this
plan was blocked at its first gate: `Invalid canonical YBS input at subjects.0: Additional properties are not allowed
('annual_gross_ag_sales' was unexpected)`. Step `z01-join` of plan `regaudit` repairs the rest of the shared tests later; this step
repairs only the shared cases, so that the auditor plan can run.

## Read first

- `python3 plans/regaudit/tools/plan_tool.py check-sample-cases`: the list of the cases that fail, with the field.
- For each failing regime: `compliance_mcp/<key>/pack/` (the input schema), `specs/regimes/<key>.md`, and the commits of its regime plan
  that changed the field (`git log --oneline -S<field> -- compliance_mcp/<key>`). The field may have a new name, a new place or a new
  set of values.
- `tests/test_every_regime_fixture.py` and `tests/test_auditor_evaluator.py`.

## Change

- `sample_loan.json`, `tests/fixtures/loan_every_regime_fails.json` and `sample_ybs_case.json`: bring each failing case to the current
  input schema. Keep the meaning of the case: the same facts, in the new fields. A case of `sample_loan.json` keeps its result where the
  rules allow it. Each case of `loan_every_regime_fails.json` still fails its regime.
- When a new field has no fact in the old case, take the value that keeps the meaning of the case, and say so in the record.
- `tests/test_auditor_evaluator.py`: change an expected value only when it follows from a regime change, and record each one with the
  regime and the rule.

## Do not change

- A specification, an evaluator, a rule pack, a catalog or a prompt. A regime test other than the two of the gate.
- `sample_loan_results.json` and the other shared tests: step `z01-join` of plan `regaudit` does them.
- A file outside `touches`. The gate command.

## Done when

- Each regime case of the shared files passes the input schema of its evaluator.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
