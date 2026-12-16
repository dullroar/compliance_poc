---
id: 10b-flood-readers
status: done
depends_on: [06-collateral]
touches:
  - compliance_mcp/fzd/current.py
  - compliance_mcp/fzd/current_*.py
  - tests/test_fzd_evaluator.py
  - tests/test_fzd_current*.py
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_fzd_evaluator test_fzd_current_notice
requirements: [R1, R2]
claimed_by: codex cli-default
claimed_at: "2026-12-15T19:13:57Z"
evidence: gate passed 2026-12-15 (driver-verified)
---

# Apply dated flood settings

Implement group 1 in [10a-dated-readers](10a-dated-readers.md).
Read its inputs, boundaries and acceptance. Use the selected value at the
applicable event. Keep the original evaluator and pack replay intact.
Distinguish a recorded native reference from a lender notice decision.
If the input lacks facts to select a published coverage maximum or escrow
exception, return an explicit hold. Preserve the case's old result as history.
Do not infer classification from a recorded maximum or claim an exemption
from missing evidence.

Add mutation and missing-window tests to the named modules. Exercise day 46
against 45 and 46 days. Use typed evidence to exercise a selected value where
the current evidence contract supports it. Keep existing assertions.
Run the exact gate and record the observed evidence.
