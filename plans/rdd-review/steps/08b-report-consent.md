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

The clean worker checkpoint is `404d73577e38d756a8913b5bacee0c398e874641`
on `step/rdd-review/08b-report-consent`. It retains the 29 original entries,
bounded D18 report-purpose evidence and D04 consent, withdrawal,
cancellation and paper-path evidence. The exact gate checked and traced
42 requirements across FCRA and E-SIGN and passed 157 tests.

Foundation 1.1 archives and authenticates `fcra-15-1681b-2024`. The source
is the 2024 U.S. Code edition with unknown legal effective date. The
checkpoint verifies its bytes and preserves the existing FCRA pack.
The recipient and risk-pricing rows cover the 2026 snapshot. The E-SIGN
prior-consent exception has a separate 2025 snapshot. The requested 2027
legal branches and typed joined-case event evidence remain open.

Preserve the checkpoint and exact gate. Resume the legal branches and
mapping when the applicable dated sources and typed evidence are available.
