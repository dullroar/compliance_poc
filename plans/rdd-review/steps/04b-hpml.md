---
id: 04b-hpml
status: pending
depends_on: [04a-authorities]
touches:
  - compliance_mcp/hpml/**
  - specs/regimes/hpml.md
  - specs/regimes/issues/hpml.md
  - compliance_common/templates/catalog/hpml.yaml
  - prompts/hpml.md
  - tests/test_hpml_evaluator.py
  - tests/fixtures/regimes/hpml/**
  - docs/rdd-hpml.csv
lane: none
gate: python3 scripts/check_regime_spec.py --current hpml && PYTHONPATH=tests python3 scripts/trace_spec.py hpml && PYTHONPATH=tests python3 -m unittest -v test_hpml_evaluator
requirements: [R2]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Prove HPML limits and appraisal timing

Read the repository instructions and [the family step](07-mortgage.md).
Apply its Work and Acceptance sections to HPML. The family
step retains the protected combined gate and owns its final mapping
fragment and shared tests.

Reproduce the named baseline probes for these domains before changing
the evaluator. Keep the original issue identities, native source and
test references, and unresolved scope. Follow the policy and proof
requirements in [alignment](../reference/alignment.md). Record each
assigned entry once in `docs/rdd-hpml.csv`. Use shared release values for
changed settings and show the effect with isolated cases. Add boundary,
missing-evidence and mutation cases to the named evaluator tests. Use
generated exports for pack authorities and prompts.

Use the existing calendar interfaces. Record new shared calendar needs for 07a-atr-trid.

## Acceptance

Run the exact gate. Record the executed tests and the result of each
assigned proof. Preserve the protected rule outcomes and report any
material discrepancy with its source and remaining decision.

## Resume notes

None yet.
