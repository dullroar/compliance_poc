---
id: 05b-farm-eligibility
status: blocked
depends_on: [04a-authorities]
touches:
  - compliance_mcp/elig/**
  - specs/regimes/elig.md
  - specs/regimes/issues/elig.md
  - compliance_common/templates/catalog/elig.yaml
  - prompts/elig.md
  - tests/test_elig_evaluator.py
  - tests/fixtures/regimes/elig/**
  - compliance_mcp/terr/**
  - specs/regimes/terr.md
  - specs/regimes/issues/terr.md
  - compliance_common/templates/catalog/terr.yaml
  - prompts/terr.md
  - tests/test_terr_evaluator.py
  - tests/fixtures/regimes/terr/**
  - compliance_mcp/llim/**
  - specs/regimes/llim.md
  - specs/regimes/issues/llim.md
  - compliance_common/templates/catalog/llim.yaml
  - prompts/llim.md
  - tests/test_llim_evaluator.py
  - tests/fixtures/regimes/llim/**
  - docs/rdd-farm-eligibility.csv
lane: none
gate: python3 scripts/check_regime_spec.py --current elig terr llim && PYTHONPATH=tests python3 scripts/trace_spec.py elig terr llim && PYTHONPATH=tests python3 -m unittest -v test_elig_evaluator test_terr_evaluator test_llim_evaluator
requirements: [R2]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Align eligibility, territory and lending limits

Read the repository instructions and [the family step](05-farm.md).
Apply its Work and Acceptance sections to ELIG, TERR, LLIM. The family
step retains the protected combined gate and owns its final mapping
fragment and shared tests.

Reproduce the named baseline probes for these domains before changing
the evaluator. Keep the original issue identities, native source and
test references, and unresolved scope. Follow the policy and proof
requirements in [alignment](../reference/alignment.md). Record each
assigned entry once in `docs/rdd-farm-eligibility.csv`. Use shared release values for
changed settings and show the effect with isolated cases. Add boundary,
missing-evidence and mutation cases to the named evaluator tests. Use
generated exports for pack authorities and prompts.

## Acceptance

Run the exact gate. Record the executed tests and the result of each
assigned proof. Preserve the protected rule outcomes and report any
material discrepancy with its source and remaining decision.

## Resume notes

The worker checkpoint is `a5bc6aa` on `step/rdd-review/05b-farm-eligibility`.
It preserves the 38 original issue IDs and covered local D05 and D15
policy evidence, dated legal snapshot checks and D16 reconciliation.
The verified Compliance projection lacks P-3 and P-9, which are LOS
only in this release. It also has no applicable legal 15 percent row
on the 2027 demonstration date. This blocks D16's separate 20 and
30 million dollar boundary checks on that date. The Compliance legal
check proves the 15 percent boundary at the verified 2026 snapshot
with separately supplied synthetic case evidence.

The owner decision on a Foundation change is pending. Preserve the
worker checkpoint. Reconcile and run the current and legal variants
after verified applicable source and consumer coverage are supplied.
Keep the exact gate and the original acceptance.
