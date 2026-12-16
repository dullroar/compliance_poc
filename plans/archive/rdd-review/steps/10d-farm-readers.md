---
id: 10d-farm-readers
status: done
depends_on: [05-farm, 06-collateral, 10-auditor]
touches:
  - compliance_mcp/auditor/native_reference.py
  - compliance_mcp/auditor/review_policy.py
  - compliance_mcp/cev/current.py
  - compliance_mcp/cev/current_*.py
  - compliance_mcp/elig/current.py
  - compliance_mcp/elig/current_*.py
  - compliance_mcp/hvcre/current.py
  - compliance_mcp/hvcre/current_*.py
  - compliance_mcp/llim/current.py
  - compliance_mcp/llim/current_*.py
  - compliance_mcp/llim/d16.py
  - compliance_mcp/stock/current.py
  - compliance_mcp/ybs/current.py
  - compliance_mcp/ybs/current_*.py
  - tests/test_rdd_farm_current_settings.py
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_rdd_farm_current_settings test_auditor_native_reference test_brr_evaluator test_cev_evaluator test_elig_evaluator test_hvcre_evaluator test_llim_evaluator test_ybs_evaluator
requirements: [R1, R2]
claimed_by: reconcile no-worker
claimed_at: "2026-12-15T19:24:42Z"
evidence: gate passed 2026-12-15 (driver-verified)
---

# Apply dated farm, valuation and auditor settings

Implement the HVCRE and YBS settings assigned in
[10a-dated-readers](10a-dated-readers.md), including D08, D15, D16, D20, D22 and
D25. Read its inputs, boundaries and acceptance. Preserve the separate
legal and lender determinations, the two HVCRE dates and the limits of
classification. Check existing dynamic lookups before adding readers.
Hold for missing evidence or unsupported policy values.

Use the D16 policy reviewer in `compliance_mcp/llim/d16.py` for the assigned
exclusion and legal-limit policies. The separate current legal calculator
does not evaluate the D16 policy evidence.

Use the stock and cost reviewer for the D22 loan-specific allocation.
Keep its shared-cost reconciliation and the BRR disclosure rules intact.

Add mutation and missing-window proofs in the named new test module.
Exercise evaluator inputs and outcomes. Keep existing assertions.
Run the exact gate and record the observed evidence.
