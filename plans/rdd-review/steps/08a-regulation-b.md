---
id: 08a-regulation-b
status: pending
depends_on: [04a-authorities]
touches:
  - compliance_mcp/ecoa/**
  - specs/regimes/ecoa.md
  - specs/regimes/issues/ecoa.md
  - compliance_common/templates/catalog/ecoa.yaml
  - prompts/ecoa.md
  - tests/test_ecoa_evaluator.py
  - tests/fixtures/regimes/ecoa/**
  - compliance_mcp/vmi/**
  - specs/regimes/vmi.md
  - specs/regimes/issues/vmi.md
  - compliance_common/templates/catalog/vmi.yaml
  - prompts/vmi.md
  - tests/test_vmi_evaluator.py
  - tests/fixtures/regimes/vmi/**
  - docs/rdd-regulation-b.csv
lane: none
gate: python3 scripts/check_regime_spec.py --current ecoa vmi && PYTHONPATH=tests python3 scripts/trace_spec.py ecoa vmi && PYTHONPATH=tests python3 -m unittest -v test_ecoa_evaluator test_vmi_evaluator
requirements: [R2]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Align Regulation B notices and monitoring evidence

Read the repository instructions and [the family step](08-notices.md).
Apply its Work and Acceptance sections to ECOA, VMI. The family
step retains the protected combined gate and owns its final mapping
fragment and shared tests.

Reproduce the named baseline probes for these domains before changing
the evaluator. Keep the original issue identities, native source and
test references, and unresolved scope. Follow the policy and proof
requirements in [alignment](../reference/alignment.md). Record each
assigned entry once in `docs/rdd-regulation-b.csv`. Use shared release values for
changed settings and show the effect with isolated cases. Add boundary,
missing-evidence and mutation cases to the named evaluator tests. Use
generated exports for pack authorities and prompts.

## Acceptance

Run the exact gate. Record the executed tests and the result of each
assigned proof. Preserve the protected rule outcomes and report any
material discrepancy with its source and remaining decision.

## Resume notes

None yet.
