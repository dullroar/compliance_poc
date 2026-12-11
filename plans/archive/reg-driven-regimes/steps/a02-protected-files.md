---
id: a02-protected-files
status: done
depends_on: [a01-environment]
touches:
  - scripts/check_regime_spec.py
  - scripts/trace_spec.py
  - tests/test_regime_method.py
  - scripts/AGENTS.md
lane: none
gate: python3 plans/reg-driven-regimes/tools/plan_tool.py check-install && python3 -m unittest tests.test_regime_method.SpecCheckTests tests.test_regime_method.TraceLogicTests
requirements: [R1, R2]
agent: script
run: python3 plans/reg-driven-regimes/tools/plan_tool.py install
claimed_by: script cli-default
claimed_at: "2026-12-09T21:29:10Z"
evidence: gate passed 2026-12-09 (driver-verified)
---

# Put the two checkers and their protected tests in place

A script does this step. It copies three files byte for byte from `plans/reg-driven-regimes/acceptance/`:

- `check_regime_spec.py` and `trace_spec.py` to `scripts/`;
- `test_regime_method.py` to `tests/`.

Then it updates the generated script index.

## Do not change

- The content of a copied file. From this step on, the three files are protected: no later step has them in `touches`.

## Done when

- The gate prints `ok   3 protected files are exact copies`, and the tests of the two checkers pass.

## Note for later steps

`tests/test_regime_method.py` has two more test classes. `RuleTraceHookTests` passes after step `a04-rule-trace`. `AuthorityRecordTests` passes after step `a06-authority-record`. Until then, `python3 -m unittest discover -s tests` fails on those two classes.

## Record

The driver records the evidence when the gate passes.

## Resume notes

(none)
