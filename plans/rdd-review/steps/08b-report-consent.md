---
id: 08b-report-consent
status: blocked
depends_on: [04a-authorities]
touches:
  - compliance_mcp/fcra/**
  - specs/regimes/fcra.md
  - specs/regimes/issues/fcra.md
  - compliance_common/templates/catalog/fcra.yaml
  - prompts/fcra.md
  - tests/test_fcra_evaluator.py
  - tests/fixtures/regimes/fcra/**
  - compliance_mcp/esign/**
  - specs/regimes/esign.md
  - specs/regimes/issues/esign.md
  - compliance_common/templates/catalog/esign.yaml
  - prompts/esign.md
  - tests/test_esign_evaluator.py
  - tests/fixtures/regimes/esign/**
  - docs/rdd-report-consent.csv
lane: none
gate: python3 scripts/check_regime_spec.py --current fcra esign && PYTHONPATH=tests python3 scripts/trace_spec.py fcra esign && PYTHONPATH=tests python3 -m unittest -v test_fcra_evaluator test_esign_evaluator
requirements: [R2]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Align credit-report notices and electronic consent

Read the repository instructions and [the family step](08-notices.md).
Apply its Work and Acceptance sections to FCRA, ESIGN. The family
step retains the protected combined gate and owns its final mapping
fragment and shared tests.

Reproduce the named baseline probes for these domains before changing
the evaluator. Keep the original issue identities, native source and
test references, and unresolved scope. Follow the policy and proof
requirements in [alignment](../reference/alignment.md). Record each
assigned entry once in `docs/rdd-report-consent.csv`. Use shared release values for
changed settings and show the effect with isolated cases. Add boundary,
missing-evidence and mutation cases to the named evaluator tests. Use
generated exports for pack authorities and prompts.

## Acceptance

Run the exact gate. Record the executed tests and the result of each
assigned proof. Preserve the protected rule outcomes and report any
material discrepancy with its source and remaining decision.

## Resume notes

The worker checkpoint is `aebf8e5` on `step/rdd-review/08b-report-consent`.
It records the 29 original entries and bounded D18 report-purpose and
D04 consent, withdrawal, cancellation and paper-path evidence.

The Foundation authority index and archived FCRA pack lack a pinned
permissible-purpose source for section 1681b. The dated recipient and
risk-pricing rows cover the 2026 snapshot. The E-SIGN prior-consent
exception has a separate 2025 snapshot. These sources do not prove the
requested 2027 legal branches. The approved later lender choices and
their local tests remain separate. The joined case contract also lacks
the current typed event evidence.

Preserve the checkpoint and exact gate. Resume the required legal
branches and mapping after the Foundation scope decision and verified
applicable sources.
