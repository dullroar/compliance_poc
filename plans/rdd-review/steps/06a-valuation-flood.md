---
id: 06a-valuation-flood
status: done
depends_on: [04a-authorities, 04j-continuity-overlay]
touches:
  - compliance_mcp/cev/**
  - specs/regimes/cev.md
  - specs/regimes/issues/cev.md
  - compliance_common/templates/catalog/cev.yaml
  - prompts/cev.md
  - tests/test_cev_evaluator.py
  - tests/fixtures/regimes/cev/**
  - compliance_mcp/hvcre/**
  - specs/regimes/hvcre.md
  - specs/regimes/issues/hvcre.md
  - compliance_common/templates/catalog/hvcre.yaml
  - prompts/hvcre.md
  - tests/test_hvcre_evaluator.py
  - tests/fixtures/regimes/hvcre/**
  - compliance_mcp/fzd/**
  - specs/regimes/fzd.md
  - specs/regimes/issues/fzd.md
  - compliance_common/templates/catalog/fzd.yaml
  - prompts/fzd.md
  - tests/test_fzd_evaluator.py
  - tests/test_fzd_current_notice.py
  - tests/test_rdd_continuity.py
  - tests/fixtures/regimes/fzd/**
  - docs/rdd-valuation-flood.csv
  - docs/rdd-continuity-decisions.json
  - docs/rdd-candidate-deltas.json
lane: none
gate: python3 scripts/check_regime_spec.py --current cev hvcre fzd && PYTHONPATH=tests python3 scripts/trace_spec.py cev hvcre fzd && PYTHONPATH=tests python3 -m unittest -v test_cev_evaluator test_hvcre_evaluator test_fzd_evaluator
requirements: [R2]
claimed_by: codex cli-default
claimed_at: "2026-12-15T17:24:05Z"
evidence: gate passed 2026-12-15 (driver-verified)
---

# Align valuation, capital and flood evidence

Read the repository instructions and [the family step](06-collateral.md).
Apply its Work and Acceptance sections to CEV, HVCRE, FZD. The family
step retains the protected combined gate and owns its final mapping
fragment and shared tests.

Reproduce the named baseline probes for these domains before changing
the evaluator. Keep the original issue identities, native source and
test references, and unresolved scope. Follow the policy and proof
requirements in [alignment](../reference/alignment.md). Record each
assigned entry once in `docs/rdd-valuation-flood.csv`. Use shared release values for
changed settings and show the effect with isolated cases. Add boundary,
missing-evidence and mutation cases to the named evaluator tests. Use
generated exports for pack authorities and prompts.

## Acceptance

Run the exact gate. Record the executed tests and the result of each
assigned proof. Preserve the protected rule outcomes and report any
material discrepancy with its source and remaining decision.

## Resume notes

The worker checkpoint is `9a05cbe` on `step/rdd-review/06a-valuation-flood`.
It includes the 49-seed evidence ledger, bounded valuation and flood
checks, revision receipt checks and explicit sale or lease assurance
proof. Historical native findings stay separate from current holds.

The sealed CEV appraisal and income-capacity thresholds, HVCRE LTV
limits and FCA guidance, and FZD small-loan principal and original-term
rows do not supply the corresponding values on the 2027 demonstration
date. The frozen native case shapes also omit separate revision and
property evidence. The current bounded paths preserve both limitations.
LOS owns authoring the revision and its immutable act evidence. Actual
allocation and coverage rules for individual cross-collateral
properties still need verified authority and dated case evidence.

Preserve the checkpoint and original acceptance. Reconcile after the
Foundation owner decision and the missing authority or case evidence,
then run the exact gate against the complete native path.

### Inventory chronology regression · 2026-12-14

Offline discovery exposed a failure in
`test_fzd_current_notice.CurrentNoticeTests.test_other_notice_and_delayed_identification_review`.
The bounded D11 reader accepted a notice sent at 14:00 in an
inventory recorded at 13:30. The reader now holds that inconsistent
record. It accepts a notice timestamp at the inventory time and a
later-than-outgoing notice already recorded in the inventory.
The existing rejection assertion stays in the test. All five
standalone notice tests and the 189 tests in the exact step command
passed after the fix.

## Resolution directives (2026-12-15)

Unblocked by [04j-continuity-overlay](04j-continuity-overlay.md) and [regulatory-decisions.md](../reference/regulatory-decisions.md) Sections 1, 3, and 4.3:

- Read `cev.fca.*` (`12 CFR § 614.4260`: `$250k`/`$1M`), `hvcre.*` (`12 CFR §§ 628.2, 628.32(j)`: `2025-01-01` rule date, `2026-01-01` FCA enforcement extension per Oct 16, 2024 Info Memo, `150%` risk weight, Appendix A LTV table), and `fzd.*` (`12 CFR §§ 614.4930, 614.4935, 614.4945, 614.4955`: `$5k`/1-yr exemption, NFIP maxima, `$1B` small-lender cutoff, 45-day force placement, 10-day Interagency Flood Q&A notice benchmark) through `select_setting_with_continuity` (`ongoing`).
- Apply `policy.native.flood_escrow_lender_profile` (`$2.45B >= $1B`, escrow required), D08 synthetic demo board adoption `BRD-2026-CEV-01` (`2026-01-01..ongoing`), and Interagency Flood Q&A Multiple Buildings allocation (`min(allocated_or_full_principal, insurable_value, nfip_max)` per SFHA building with exact cent reconciliation).
- In the synthetic flood profile's JSON text, use the LOS reader's `claim: false` field for the approved no-exemption policy. Keep the existing Compliance fields and their provenance. Prove both consumers read the same policy and preserve holds for missing case evidence.
- Keep the inventory chronology guard (`test_fzd_current_notice`) intact. Where a legacy v1.1 case omits optional per-property or revision fields, emit a structured `evidence_gap` / `review` disposition rather than blocking for a Foundation release.
- Reconcile from checkpoint `9a05cbe` or current branch, run the exact gate (plus `test_fzd_current_notice`), and mark this step done when green.

Reconciled checkpoint `9a05cbe` with current continuity and retained the independent successor, adoption and notice readers. The exact gate checked and traced 43 requirements and passed 214 tests. The separate FZD notice and continuity profile tests and four YBS/HPML regression probes passed (10 tests). The 49-seed ledger matches the inventory without duplicates. The flood profile retains the approved assets and exemption fields and adds `claim: false`; a direct read-only check against the pinned LOS `_lender_exception` returned `False`. March 1 legal applicability is separate from the dated D12 policy; missing revision, property, coverage, bank approval, and other per-case evidence remains review. The synthetic board adoption does not prove separate bank approval. The FZD allocation reader accepts only explicit allocated or unallocated modes and holds missing or mixed records. No shared dispatch or LOS product code was changed.
