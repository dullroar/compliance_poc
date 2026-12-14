---
id: 09b-respa-mla
status: blocked
depends_on: [04a-authorities]
touches:
  - compliance_mcp/respa/**
  - specs/regimes/respa.md
  - specs/regimes/issues/respa.md
  - compliance_common/templates/catalog/respa.yaml
  - prompts/respa.md
  - tests/test_respa_evaluator.py
  - tests/fixtures/regimes/respa/**
  - compliance_mcp/mla/**
  - specs/regimes/mla.md
  - specs/regimes/issues/mla.md
  - compliance_common/templates/catalog/mla.yaml
  - prompts/mla.md
  - tests/test_mla_evaluator.py
  - tests/fixtures/regimes/mla/**
  - docs/rdd-respa-mla.csv
lane: none
gate: python3 scripts/check_regime_spec.py --current respa mla && PYTHONPATH=tests python3 scripts/trace_spec.py respa mla && PYTHONPATH=tests python3 -m unittest -v test_respa_evaluator test_mla_evaluator
requirements: [R2]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Align referral and military credit evidence

Read the repository instructions and [the family step](09-other.md).
Apply its Work and Acceptance sections to RESPA, MLA. The family
step retains the protected combined gate and owns its final mapping
fragment and shared tests.

Reproduce the named baseline probes for these domains before changing
the evaluator. Keep the original issue identities, native source and
test references, and unresolved scope. Follow the policy and proof
requirements in [alignment](../reference/alignment.md). Record each
assigned entry once in `docs/rdd-respa-mla.csv`. Use shared release values for
changed settings and show the effect with isolated cases. Add boundary,
missing-evidence and mutation cases to the named evaluator tests. Use
generated exports for pack authorities and prompts.

## Acceptance

Run the exact gate. Record the executed tests and the result of each
assigned proof. Preserve the protected rule outcomes and report any
material discrepancy with its source and remaining decision.

## Resume notes

The worker checkpoint is `5c716bb` on `step/rdd-review/09b-respa-mla`.
It preserves all 36 original entries and bounded local referral,
counseling, MAPR comparison and covered-person evidence.

The verified MLA MAPR and safe-harbor rows are dated 2026-12-07.
The compliance-date row is dated 2026-12-10. No event can select
both under the current lock. The released RESPA controls also do
not supply the corresponding 2027 legal windows. The current
review keeps these limits separate from the synthetic policy.
The source and native case gaps prevent a full decision.
Complete MAPR calculations, confirmed fee exemptions, firm offer
and broader off-file and referral cases still need evidence or tests.

Preserve the checkpoint and exact gate. Reconcile after the
Foundation scope decision and complete the original proofs before
promoting the native result.
