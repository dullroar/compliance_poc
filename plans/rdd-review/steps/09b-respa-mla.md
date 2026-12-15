---
id: 09b-respa-mla
status: done
depends_on: [04a-authorities, 04j-continuity-overlay]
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
claimed_by: codex cli-default
claimed_at: "2026-12-15T17:45:13Z"
evidence: gate passed 2026-12-15 (driver-verified)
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

## Resolution directives (2026-12-15)

Unblocked by [04j-continuity-overlay](04j-continuity-overlay.md) and [regulatory-decisions.md](../reference/regulatory-decisions.md) Sections 1 and 4.6:

- **MLA disjoint-date deadlock resolved:** Read `mla.active_duty.order_period`, `mla.consumer_credit.installments`, `mla.compliance_dates`, `mla.mapr.maximum` (`36%`), and `mla.safe_harbor.*` through `select_setting_with_continuity` — all continuously effective from `2016-10-03` (`32 CFR §§ 232.3, 232.4, 232.5, 232.13`, `ongoing`). Simultaneous selection now works cleanly on `2027-03-01` and `2027-03-03`.
- **RESPA 2027 continuity resolved:** Read `respa.*` (`12 CFR §§ 1024.2, 1024.5, 1024.14–1024.20`: `$1M` annual lender volume / FCS direct-lender federal connection, agricultural/business exemption `§ 1024.5(b)(2)`, vacant-land 2-year construction rule `§ 1024.5(b)(4)`, 30-day HUD counseling list, 45-day initial escrow statement, 2-month escrow cushion, 5-year referral retention) through `select_setting_with_continuity` (`ongoing`).
- Enforce MLA rollover prohibition (`32 CFR § 232.8(a)`) for covered non-exempt consumer credit. Preserve federal preemption and more protective state law under the pinned `32 CFR § 232.7` and `10 U.S.C. § 987(d)`. Use a structured `evidence_gap` / `review` disposition when the case lacks complete MAPR fee schedules, applicable state law or off-file referral evidence.
- Reconcile from checkpoint `5c716bb` or current branch, run the exact gate, and mark this step done when green.

### Worker verification (2026-12-15)

The baseline gate passed 114 tests. The exact final gate traced 26 RESPA and
23 MLA requirements and passed 135 tests. Eleven additional current-reader,
YBS and HPML regression tests passed. The current checks select the standing
RESPA and MLA values on March 1 and March 3, while preserving historical
entry points. The 36 original RESPA and MLA seeds appear once in the family
fragment. The current tests cover the legal thresholds, matched covered status,
MAPR fee inventory, lender and vacant-land boundaries, purchase exceptions,
off-file evidence gaps and separately documented rollover evidence.

The preemption citation in the resolution directive is incorrect. The pinned
sources are 32 CFR 232.7 and 10 U.S.C. 987(d), not 32 CFR 232.11. State-law
comparison remains a review item without applicable state-law evidence.
The statute and the regulation differ in their stated rollover creditor scope;
the local review retains the broader issue and does not mark an unsupported
same-creditor rollover compliant. The wire does not establish withheld status,
fee, provider or referral records. Missing records remain evidence gaps.
