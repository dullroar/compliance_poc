---
id: 05a-borrower-rights
status: blocked
depends_on: [04a-authorities, 03b-repin-review-wire]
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

The clean worker checkpoint is `1dd03564233852273d27b6e1018f0c3f14720dbe`
on `step/rdd-review/05a-borrower-rights`, reconciled against the shared
Foundation 1.1 pin. The exact gate checked and traced 28 requirements and
passed 66 tests. The current reader verifies the registry and projection
bytes and uses `brr.secondary_market.designation_period` for the December
10, 2026 review-date snapshot. It distinguishes designation and actual sale,
holds the 179- and 180-day counting cases, and preserves historical replay.

Full acceptance still requires a typed D02 alternate and separate verified
per-borrower formal notice, courtesy notice and completeness evidence on
the review wire. Reconcile the checkpoint with those inputs and rerun the
exact gate before promotion.
