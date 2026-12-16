---
id: 08a-regulation-b
status: done
depends_on: [04a-authorities, 04j-continuity-overlay]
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
claimed_by: codex cli-default
claimed_at: "2026-12-15T17:34:47Z"
evidence: gate passed 2026-12-15 (driver-verified)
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

The worker checkpoint is `e847bb4` on `step/rdd-review/08a-regulation-b`.
It pins the acquired section 1002.14 and interpretation objects using
the verified release, keeps 40 original issue entries, and implements
bounded copy, action policy and privacy-limited inquiry evidence.

The valuation-copy requirements row covers only 2026-12-10. The
action-notice timing row covers only 2026-10-07. Neither source window
covers the 2027 legal examples. The copy row gives a day count but
does not establish a legal business-day calendar for these events.
The checkpoint proves mechanics with explicit synthetic calendar and
wider-window test evidence. It preserves the actual source hold,
separates institutional policy and omits protected answers.

## Resolution directives (2026-12-15)

Unblocked by [04j-continuity-overlay](04j-continuity-overlay.md) and [regulatory-decisions.md](../reference/regulatory-decisions.md) Sections 1, 3, and 4.5:

- Read `ecoa.valuation_copy_requirements` (`12 CFR § 1002.14`), `ecoa.action_notice_timing` (`12 CFR § 1002.9`), `ecoa.reason_notice.request_window`, `ecoa.notice.conditional_options`, `ecoa.business_notice.*`, and `vmi.dwelling.maximum_units` (`12 CFR § 1002.13`) through `select_setting_with_continuity` (`ongoing`).
- Apply the harmonized Regulation B business-day calendar per Section 4.5 (`authority_class: regulatory_alignment_policy`, aligned with `12 CFR § 1026.2(a)(6)` / `§ 1024.2`): creditor-open business days (D19 / OI-04) for the 3-business-day valuation notice after application (`§ 1002.14(a)(2)`), and specific business days (all days except Sundays and `5 U.S.C. § 6103(a)` federal holidays) for the 3-business-day pre-consummation valuation delivery/waiver clock (`§ 1002.14(a)(1)`).
- Keep protected VMI answers strictly excluded from narratives (D23). Do NOT block waiting for wire v1.2/v1.3 or a Foundation release. Reconcile from checkpoint `e847bb4` or current branch, run the exact gate, and mark this step done when green.

### Worker verification (2026-12-15)

The baseline gate passed 124 tests. The final gate traced 13 ECOA and 16 VMI
requirements and passed 147 tests. The family fragment contains the 40 assigned
seed IDs once each. Additional current-reader, VMI wire, E-SIGN, YBS and HPML
regressions passed 33 tests with one existing skip.

The current valuation review keeps creditor-open notice days separate from
specific delivery days. It checks the selected holiday calendar and records
missing calendar or withdrawal evidence as unresolved. The ECOA legal and
institutional policy clocks remain separate. The VMI current screen uses only
non-sensitive application facts. Existing bounded wire and CLI semantics remain
unchanged; the family and engine steps own joined transport integration.

The YBS-007 alignment probe and landed 04c test agree on the 36th-birthday
exit. The alignment row also records an older less-than-35 statement for
reconciliation. The later D06 decision governs; no YBS behavior changed here.
