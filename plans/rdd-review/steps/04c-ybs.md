---
id: 04c-ybs
status: done
depends_on: [04a-authorities]
touches:
  - compliance_mcp/ybs/**
  - specs/regimes/ybs.md
  - specs/regimes/issues/ybs.md
  - compliance_common/templates/catalog/ybs.yaml
  - prompts/ybs.md
  - tests/test_ybs_evaluator.py
  - tests/fixtures/regimes/ybs/**
  - tests/fixtures/ybs/**
  - docs/rdd-ybs.csv
lane: none
gate: python3 scripts/check_regime_spec.py --current ybs && PYTHONPATH=tests python3 scripts/trace_spec.py ybs && PYTHONPATH=tests python3 -m unittest -v test_ybs_evaluator
requirements: [R2]
claimed_by: codex cli-default
claimed_at: "2026-12-14T01:16:14Z"
evidence: gate passed 2026-12-14 (driver-verified)
---

# Preserve exact YBS amounts and classification evidence

Read the repository instructions and [the family step](06-collateral.md).
Apply its Work and Acceptance sections to YBS. The family
step retains the protected combined gate and owns its final mapping
fragment and shared tests.

Reproduce the named baseline probes for these domains before changing
the evaluator. Keep the original issue identities, native source and
test references, and unresolved scope. Follow the policy and proof
requirements in [alignment](../reference/alignment.md). Record each
assigned entry once in `docs/rdd-ybs.csv`. Use shared release values for
changed settings and show the effect with isolated cases. Add boundary,
missing-evidence and mutation cases to the named evaluator tests. Use
generated exports for pack authorities and prompts.

## Acceptance

Run the exact gate. Record the executed tests and the result of each
assigned proof. Preserve the protected rule outcomes and report any
material discrepancy with its source and remaining decision.

## Resume notes

None yet.
