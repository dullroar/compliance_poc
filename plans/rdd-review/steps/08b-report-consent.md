---
id: 08b-report-consent
status: done
depends_on: [04a-authorities, 04j-continuity-overlay]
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
claimed_by: codex cli-default
claimed_at: "2026-12-15T17:35:10Z"
evidence: gate passed 2026-12-15 (driver-verified)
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

## Resolution directives (2026-12-15)

Unblocked by [04j-continuity-overlay](04j-continuity-overlay.md) and [regulatory-decisions.md](../reference/regulatory-decisions.md) Sections 1 and 4.5:

- Read `fcra.*` (`15 U.S.C. §§ 1681b, 1681m`, 2024 USCode edition, and `12 CFR §§ 1022.70–1022.75`) and `esign.prior_consent.exception` (`15 U.S.C. §§ 7001, 7003`) through `select_setting_with_continuity` (`ongoing` — resolving the 2024/2025/2026 snapshot date holes).
- Apply FTC FCRA Staff Report scope: FCRA covers consumer reports obtained on natural-person applicants, sole proprietors, and individual guarantors even on business/agricultural loans, and excludes purely commercial entity reports. Residential 1–4 unit mortgages use the credit score exception notice (`12 CFR § 1022.74(d)`) per consumer prior to consummation.
- Apply `15 U.S.C. § 7003(b)(2)` exclusion (primary-residence default/foreclosure/eviction notices require paper) and note `12 CFR Part 609`'s reorganization as FCA Cyber Risk Management (`88 FR 85825`) while continuing to require E-SIGN compliance for electronic disclosures.
- Emit structured `evidence_gap` / `review` dispositions where v1.1 wire omits optional event histories rather than blocking. Reconcile from checkpoint `404d73577e38d756a8913b5bacee0c398e874641` or current branch, run the exact gate, and mark this step done when green.

## Worker verification (2026-12-15)

The scoped evidence screens retain the original 29 issue entries and preserve the existing native replay. The dated review reads continuity settings and reports per-person report purpose and score notice evidence, and separate E-SIGN delivery and withdrawal evidence. Missing histories hold for review. These screens do not decide legal compliance or replace the existing per-person and transition readers. A 2027 synthetic case, wrong recipient, withdrawal, paper route and missing-setting mutation are exercised. Source evidence for the 2024 FCRA statute is authenticated by the checkpoint. Full v1.1 dispatcher integration belongs to step 12-engine.

The exact gate checked and traced 22 FCRA and 20 E-SIGN requirements and passed 162 tests.
