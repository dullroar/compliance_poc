---
id: 10c-mortgage-readers
status: done
depends_on: [07-mortgage]
touches:
  - compliance_mcp/atr/continuity.py
  - compliance_mcp/atr/current.py
  - compliance_mcp/atr/current_*.py
  - compliance_mcp/hpml/current.py
  - compliance_mcp/hpml/current_*.py
  - compliance_mcp/hpml/rules.py
  - compliance_mcp/timing/current.py
  - compliance_mcp/timing/current_*.py
  - compliance_mcp/trid/current.py
  - compliance_mcp/trid/current_*.py
  - tests/test_rdd_mortgage_current_settings.py
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_rdd_mortgage_current_settings test_atr_current_reader test_timing_current_reader test_atr_evaluator test_hpml_evaluator test_trid_evaluator
requirements: [R1, R2]
claimed_by: codex cli-default
claimed_at: "2026-12-15T19:23:38Z"
evidence: gate passed 2026-12-15 (driver-verified)
---

# Apply dated mortgage and timing settings

Implement the ATR, TRID, HPML and deadline settings assigned in
[10a-dated-readers](10a-dated-readers.md), including D09, D10, D17 and D19.
Read its inputs, boundaries and acceptance. Check existing dynamic lookups
and reuse their behavior where supported. Use the actual event and
appropriate calendar. Preserve historical replay and hold for missing
evidence or a released text policy the evaluator cannot interpret.

Use the existing HPML current evaluator in `compliance_mcp/hpml/rules.py`
to apply the D09 and D10 selections. Limit edits there to the current
path. Use the correct event, rate-set or consummation date for each key.
Keep the result of each supported sibling check.

Add mutation and missing-window proofs in the named new test module.
Exercise evaluator inputs and outcomes. Keep existing assertions.
Run the exact gate and record the observed evidence.
