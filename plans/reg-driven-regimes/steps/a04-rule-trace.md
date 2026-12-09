---
id: a04-rule-trace
status: pending
depends_on: [a03-sources]
touches:
  - compliance_common/decision.py
lane: none
gate: python3 -m unittest tests.test_regime_method.RuleTraceHookTests tests.test_ybs_evaluator tests.test_ecoa_evaluator tests.test_auditor_evaluator
requirements: [R2]
agent: claude
fallback: claude
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Make each rule result leave a trace when a variable asks for it

Write for an agent with no chat history.

## Read first

- `plans/reg-driven-regimes/spec.md`, requirement R2.
- `compliance_common/decision.py`, the function `rule`.
- `tests/test_regime_method.py`, the class `RuleTraceHookTests`. It decides what this step must do.

## Change

- `compliance_common/decision.py`: when the environment variable `COMPLIANCE_RULE_TRACE` has a value, `rule(...)` appends one JSON line to the file of that path: `{"rule_id": ..., "outcome": ..., "basis": ...}`. With no value, `rule(...)` does what it does today and writes nothing. The return value does not change.

## Do not change

- Any other behavior of `compliance_common/decision.py`. No decision ID changes in this step.
- `tests/test_regime_method.py`.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
