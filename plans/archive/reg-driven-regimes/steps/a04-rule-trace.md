---
id: a04-rule-trace
status: done
depends_on: [a03-sources]
touches:
  - compliance_common/decision.py
lane: none
gate: python3 -m unittest tests.test_regime_method.RuleTraceHookTests tests.test_ybs_evaluator tests.test_ecoa_evaluator tests.test_auditor_evaluator
requirements: [R2]
claimed_by: claude sonnet
claimed_at: "2026-12-09T21:34:56Z"
evidence: gate passed 2026-12-09 (driver-verified)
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

- Date: 2026-12-09. Revision: `e24e018`.
- Command: `python3 -m unittest tests.test_regime_method.RuleTraceHookTests tests.test_ybs_evaluator tests.test_ecoa_evaluator tests.test_auditor_evaluator`
- Result: exit 0, 56 tests, OK. The launcher supplies the import path (see the orchestrator decision under "Resume notes"). The failures that the notes below record occurred before that setting.

## Resume notes

Date: 2026-12-09. The code change is complete. The gate command does not pass as written, and the cause is outside `touches`.

- Failing command: `python3 -m unittest tests.test_regime_method.RuleTraceHookTests tests.test_ybs_evaluator tests.test_ecoa_evaluator tests.test_auditor_evaluator` (exit 1, first error line: `ImportError: Failed to import test module: test_ecoa_evaluator`)
- Working revision: `b8c48f7`
- Observed phase: gate
- Saved work: commit `b8c48f7` (`compliance_common/decision.py`)
- Missing permission or path: a change to the gate of this step, or to the import path of the tests (owner decision)
- Next verification: `PYTHONPATH=tests python3 -m unittest tests.test_regime_method.RuleTraceHookTests tests.test_ybs_evaluator tests.test_ecoa_evaluator tests.test_auditor_evaluator`

Cause: `tests/test_ecoa_evaluator.py` and `tests/test_auditor_evaluator.py` import `evaluator_contract` by its bare name. A run by module name does not put `tests/` on the import path. `python3 -m unittest tests.test_ecoa_evaluator` fails alone with the same error, so the change of this step is not the cause. The agent did not run the next verification: the permission mode refused it. The agent could not read the environment of the driver, so it is not known if the driver sets `PYTHONPATH`.

Other checks of the same tests, which pass but do not replace the gate:

- `python3 -m unittest tests.test_regime_method.RuleTraceHookTests tests.test_ybs_evaluator`: 13 tests, OK.
- `python3 -m unittest discover -s tests -p "test_[ea]*_evaluator.py"` (ECOA and auditor): 43 tests, OK.

Second run, 2026-12-09, working revision `716aa11`:

- The gate command failed again with exit 1. `test_ecoa_evaluator` and `test_auditor_evaluator` raise `ModuleNotFoundError: No module named 'evaluator_contract'`.
- A diagnostic run with `tests.response_fixtures` as the first module (option 2) ran 56 tests, OK. This shows that option 2 repairs the gate with no code change. It does not replace the gate.
- A search of the step files found this gate pattern (a run by module name of these test modules) in this step only.

Decision necessary (one of these):

1. Run the gate with `PYTHONPATH=tests`.
2. Put `tests.response_fixtures` before the two modules in the gate. That module adds `tests/` to the import path.
3. Add `tests/__init__.py` or the two test modules to `touches`, and add `tests/` to the import path there.

Orchestrator decision, 2026-12-09: option 1. The launcher of the run exports `PYTHONPATH=tests` for the driver, its gates and `scripts/trace_spec.py` (which runs the same kind of command and cannot change). `goal.md` records it on the plan branch. The orchestrator ran the gate with that setting on revision `61da78d`: 56 tests, OK. Do not change the code; run the gate and finish.
