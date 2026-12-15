---
id: 07a-atr-trid
status: done
depends_on: [04a-authorities, 04j-continuity-overlay, 06a-valuation-flood]
touches:
  - compliance_mcp/atr/**
  - specs/regimes/atr.md
  - specs/regimes/issues/atr.md
  - compliance_common/templates/catalog/atr.yaml
  - prompts/atr.md
  - tests/test_atr_evaluator.py
  - tests/fixtures/regimes/atr/**
  - compliance_mcp/trid/**
  - specs/regimes/trid.md
  - specs/regimes/issues/trid.md
  - compliance_common/templates/catalog/trid.yaml
  - prompts/trid.md
  - tests/test_trid_evaluator.py
  - tests/fixtures/regimes/trid/**
  - compliance_common/calendar.py
  - docs/rdd-atr-trid.csv
  - docs/rdd-continuity-decisions.json
lane: none
gate: python3 scripts/check_regime_spec.py --current atr trid && PYTHONPATH=tests python3 scripts/trace_spec.py atr trid && PYTHONPATH=tests python3 -m unittest -v test_atr_evaluator test_trid_evaluator
requirements: [R2]
claimed_by: codex cli-default
claimed_at: "2026-12-15T17:34:06Z"
evidence: gate passed 2026-12-15 (driver-verified)
---

# Align repayment and disclosure evidence

Read the repository instructions and [the family step](07-mortgage.md).
Apply its Work and Acceptance sections to ATR, TRID. The family
step retains the protected combined gate and owns its final mapping
fragment and shared tests.

Reproduce the named baseline probes for these domains before changing
the evaluator. Keep the original issue identities, native source and
test references, and unresolved scope. Follow the policy and proof
requirements in [alignment](../reference/alignment.md). Record each
assigned entry once in `docs/rdd-atr-trid.csv`. Use shared release values for
changed settings and show the effect with isolated cases. Add boundary,
missing-evidence and mutation cases to the named evaluator tests. Use
generated exports for pack authorities and prompts.

Own the shared calendar integration. Keep its existing callers working.

## Acceptance

Run the exact gate. Record the executed tests and the result of each
assigned proof. Preserve the protected rule outcomes and report any
material discrepancy with its source and remaining decision.

## Resume notes

The worker checkpoint is `5d69ce3` on `step/rdd-review/07a-atr-trid`.
The exact host gate traced 31 ATR and 10 TRID requirements and ran
154 tests. The limited legal snapshot checks, calendar evidence and
separate D17 and D19 policy evidence remain available for review.

The selected release has no applicable 2027 legal rows for the
requested portfolio term, spread and several TRID timing rules.
It includes the APOR methodology but no acquired observation.
An independently attested comparable observation is case evidence.
It does not establish release provenance for a missing observation.
The native shapes lack the separate current evidence. Full revised
disclosure, cure and joined paths still need review.

The booked synthetic diagnostic reads the General QM annual amounts,
fee tiers, and spread tiers from the authenticated release at actual
consummation. It reuses the existing points-and-fees and pricing rules
when the released tier semantics match. An unsupported tier change or
missing annual record leaves those rules unable to determine. The case
still supplies the recorded pricing inputs, including APOR. The proof
leaves final General QM and ability-to-repay findings open. The 2027
dollar values are published adjustments, and the demonstration inputs
are fictional. [2027 annual rule, 91 FR 80837](https://www.govinfo.gov/content/pkg/FR-2026-12-10/html/2026-25165.htm).

## Resolution directives (2026-12-15)

Unblocked by [04j-continuity-overlay](04j-continuity-overlay.md) and [regulatory-decisions.md](../reference/regulatory-decisions.md) Sections 1, 2, 3, and 4.4:

- Read `atr.repayment.income_assets_evidence`, `atr.qm.portfolio.maximum_term_months` (`360`), `atr.qm.small_creditor.transfer_count` (`2000`), `atr.qm.small_creditor.higher_priced_spread` (`3.5%`), `trid.loan_estimate_timing`, `trid.presumed_receipt.after_mailing` (`3`), `trid.estimated_charges.aggregate_tolerance`, and `trid.revision.*` through `select_setting_with_continuity` (`ongoing`).
- Extend the verified `trid-presumed-receipt-snapshot` through the continuity overlay. Its Foundation kind is `interpretation`, so it was outside the initial standing-law batch. Preserve the release's non-personal delivery conditions and contrary receipt evidence. Verify the 2027 path and preserve the exact historical selection.
- Use the published 2027 General QM tiers (`91 FR 80837`, already in Foundation 1.1), the small-creditor asset threshold (`$2,785,000,000` for pre-`2027-04-01` apps per Comment 35(b)(2)(iii)-1.iii.E / `$2,885,000,000` BLS CPI-W +3.6% extrapolation for general 2027), D17 ongoing reconciliation tolerances (`0.05` pp DTI, `$0.50` residual), and the explicitly labeled Section 2 synthetic APOR schedule for March 2027 demo fixtures (preserving strict holds when a case omits APOR product/date or provides stale/unmatched data).
- Where a v1.1 case lacks optional revised-disclosure or cure fields, emit a structured `evidence_gap` / `review` disposition rather than blocking for a Foundation release.
- Reconcile from checkpoint `5d69ce3` or current branch, run the exact gate, and mark this step done when green.

Reconciled the checkpoint without replacing landed D17, QM pricing or precise-calendar readers. The exact gate checked and traced 41 requirements and passed 156 evaluator tests. Separate D17, released QM and calendar suites passed 21 tests; four YBS/HPML probes passed. The 49-seed ledger matches the issue inventory. The receipt snapshot now has a dated continuity entry; actual contrary receipt remains distinct and takes precedence. Small-creditor asset comparisons require a verified reporting-year amount and application date, and the synthetic APOR path is opt-in and fixed-30 only. D17's tolerance reference continues before March 3, but the landed lender policy starts March 3; its reader holds earlier events. Missing revision, cure and financial evidence remains review, and no result alone grants ATR or QM.
