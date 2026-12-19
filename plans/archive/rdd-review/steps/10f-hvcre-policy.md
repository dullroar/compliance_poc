---
id: 10f-hvcre-policy
status: done
depends_on: [10a-dated-readers]
touches:
  - compliance_mcp/hvcre/current.py
  - tests/test_rdd_hvcre_current_policy.py
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_rdd_hvcre_current_policy test_rdd_farm_current_settings test_hvcre_evaluator
requirements: [R1, R2]
claimed_by: codex cli-default
claimed_at: "2026-12-15T19:51:10Z"
evidence: gate passed 2026-12-15 (driver-verified)
---

# Apply the dated D25 policies to the current findings

Use [D25](../reference/lender-decisions.md#d25--capitalhvcre) and the
combined reader evidence in [10a](10a-dated-readers.md). A synthetic probe
on the verified current reader found that changing any of the three selected
policy values to unsupported text changed only the policy availability
record. The transition and LTV findings retained their positive results.

Hold the affected current finding when the date-scope, material-change or
property-LTV policy is missing or unsupported. Keep the two boundary dates
and the recorded evidence in that finding. Use the native
`material_change_date` when the case supplies it, with the loan and rule
event dates kept separate. Retain review for disputed applicability, absent
or conflicting timing, and insufficient property evidence. Preserve the
historical evaluator, pack and directly callable legal helpers. Keep the
wire and release pins intact.

Test the current wrapper with a supported case, each unsupported or absent
policy row, and valid and conflicting material-change dates. Assert that
the affected finding holds and preserves historical replay. Run the exact
gate with isolated synthetic data. Record proof before 11 binds these keys.
