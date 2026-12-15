---
id: 10e-notice-readers
status: done
depends_on: [08-notices, 09-other]
touches:
  - compliance_mcp/ecoa/current.py
  - compliance_mcp/ecoa/current_*.py
  - compliance_mcp/fcra/current.py
  - compliance_mcp/fcra/current_*.py
  - compliance_mcp/mla/current.py
  - compliance_mcp/mla/current_*.py
  - compliance_mcp/records/current.py
  - compliance_mcp/records/current_*.py
  - compliance_mcp/vmi/current.py
  - compliance_mcp/vmi/current_*.py
  - tests/test_rdd_notice_current_settings.py
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_rdd_notice_current_settings test_ecoa_current_reader test_fcra_evaluator test_mla_current_reader test_records_current_reader test_vmi_evaluator
requirements: [R1, R2]
claimed_by: codex cli-default
claimed_at: "2026-12-15T19:25:26Z"
evidence: gate passed 2026-12-15 (driver-verified)
---

# Apply dated notice, consumer and record settings

Implement the FCRA settings and D03, D21, D23 and D24 assigned in
[10a-dated-readers](10a-dated-readers.md). Read its inputs, boundaries and
acceptance. Check existing dynamic lookups before adding readers. Use
documented subjects and event dates. Preserve the protected monitoring and
records boundaries. Hold for missing evidence or unsupported policy values.

Add mutation and missing-window proofs in the named new test module.
Exercise evaluator inputs and outcomes. Keep existing assertions.
Run the exact gate and record the observed evidence.
