---
id: 05a-borrower-rights
status: pending
depends_on: [04a-authorities]
touches:
  - compliance_mcp/brr/**
  - specs/regimes/brr.md
  - specs/regimes/issues/brr.md
  - compliance_common/templates/catalog/brr.yaml
  - prompts/brr.md
  - tests/test_brr_evaluator.py
  - tests/fixtures/regimes/brr/**
  - docs/rdd-borrower-rights.csv
lane: none
gate: python3 scripts/check_regime_spec.py --current brr && PYTHONPATH=tests python3 scripts/trace_spec.py brr && PYTHONPATH=tests python3 -m unittest -v test_brr_evaluator
requirements: [R2]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Align borrower rights and notice timing

Read the repository instructions and [the family step](05-farm.md).
Apply its Work and Acceptance sections to BRR. The family
step retains the protected combined gate and owns its final mapping
fragment and shared tests.

Reproduce the named baseline probes for these domains before changing
the evaluator. Keep the original issue identities, native source and
test references, and unresolved scope. Follow the policy and proof
requirements in [alignment](../reference/alignment.md). Record each
assigned entry once in `docs/rdd-borrower-rights.csv`. Use shared release values for
changed settings and show the effect with isolated cases. Add boundary,
missing-evidence and mutation cases to the named evaluator tests. Use
generated exports for pack authorities and prompts.

## Acceptance

Run the exact gate. Record the executed tests and the result of each
assigned proof. Preserve the protected rule outcomes and report any
material discrepancy with its source and remaining decision.

## Resume notes

None yet.
