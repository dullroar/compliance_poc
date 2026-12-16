---
id: 10a-dated-readers
status: done
depends_on: [10b-flood-readers, 10c-mortgage-readers, 10d-farm-readers, 10e-notice-readers]
touches:
  - tests/test_rdd_setting_readers.py
  - tests/test_rdd_notice_current_settings.py
lane: none
gate: python3 scripts/check_regime_spec.py --all --current && PYTHONPATH=tests python3 -m unittest -v test_rdd_setting_readers test_fzd_evaluator test_fcra_evaluator test_hvcre_evaluator test_atr_evaluator test_trid_evaluator test_ybs_evaluator test_hpml_evaluator test_auditor_native_reference
requirements: [R1, R2]
claimed_by: reconcile no-worker
claimed_at: "2026-12-15T19:30:53Z"
evidence: gate passed 2026-12-15 (driver-verified)
---

# Implement dated readers and value-mutation proofs for remaining Compliance settings

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec, [shared decisions](../reference/contract.md), [lender decisions](../reference/lender-decisions.md), and [regulatory-decisions.md](../reference/regulatory-decisions.md).

Do **NOT** modify `suite.lock.json`, anything under `suite_data/`, `docs/rdd-mapping.csv`, or `scripts/check_rdd_coverage.py`. Preserve all existing historical pack replay paths and passing evaluator tests verbatim.

## Work

Verify the 78 settings below after the four producer steps merge. The flood step owns group 1. The notice step owns FCRA and D03, D21, D23 and D24. The farm step owns HVCRE, YBS and D08, D15, D16, D20, D22 and D25. The mortgage step owns the remaining ATR, TRID, HPML and deadline settings, including D09, D10, D17 and D19. Each producer owns its domain mutation and hold tests. This step owns the combined AST assertion and runs any focused reader proof classes outside the evaluator modules in the gate.

Keep the VMI fixture import local to the notice test that uses it. This
preserves the earlier discovery counts for the VMI regressions and keeps
all assertions.

The producer steps resolve each listed key through `select_setting_with_continuity` in its owning module. Preserve Foundation historical replay precedence and the missing, ambiguous and out-of-window holds.

1. **Flood (`compliance_mcp/fzd/current.py` + `tests/test_fzd_evaluator.py`):**
   - `fzd.force_placement.notice_period` (add a dated current-review reader so mutating the selected 45-day notice period to 46 changes the day-46 force-placement outcome instead of silently reading the historical pack constant)
   - `fzd.flood_escrow.applicability`, `fzd.flood_escrow.small_institution_assets`, `fzd.nfip.regular_program_maxima`, `reference.fzd.native_notice_lead_days`
2. **FCRA (`compliance_mcp/fcra/current.py` + `tests/test_fcra_evaluator.py`):**
   - `fcra.credit_score.maximum_key_factors`, `fcra.information_request.timing`, `fcra.proxy.recalculation_timing`, `fcra.tiered_pricing.thresholds`
3. **HVCRE (`compliance_mcp/hvcre/current.py` + `tests/test_hvcre_evaluator.py`):**
   - `hvcre.appendix_a.credit_enhancement`, `reference.hvcre.native_implementation_date`, plus D25 (`lender.d25.date_scope_review`, `lender.d25.material_change_review`, `lender.d25.property_ltv_evidence`)
4. **ATR, TRID, HPML, YBS, and Deadline (`compliance_mcp/atr/`, `trid/`, `hpml/`, `timing/`, `ybs/`):**
   - `reference.atr.native_dti_agreement_tolerance_points`, `reference.atr.native_residual_agreement_tolerance_dollars`
   - `reference.trid.native_creditor_open_weekdays`
   - `deadline.dl_16_not_closed.row_19` (`compliance_mcp/hpml/current.py` or `compliance_mcp/timing/current.py`)
   - `ybs.fca.small_income_guidance` (`compliance_mcp/ybs/current.py`)
5. **Remaining `lender.d*` policy settings (59 additional keys across owning domains):**
   - **D03 (`compliance_mcp/ecoa/current.py`):** `lender.d03.combined_notice`, `lender.d03.independent_counteroffer_clock`, `lender.d03.separate_amounts`, `lender.d03.written_all_business_sizes`
   - **D08 (`compliance_mcp/cev/current.py`):** `lender.d08.board_bank_approvals`, `lender.d08.escalate_appraisal`, `lender.d08.independent_clerical_review`, `lender.d08.minimum_information_program`, `lender.d08.secured_real_estate_evaluation`, `lender.d08.stricter_legal_trigger`
   - **D09 & D10 (`compliance_mcp/hpml/current.py`):** `lender.d09.default_exemption`, `lender.d09.historic_replay`, `lender.d09.independent_exception_support`, `lender.d09.qm_separate`, `lender.d10.apor_product_date`, `lender.d10.consummation_principal`, `lender.d10.property_area_units`, `lender.d10.rate_set_limit`, `lender.d10.verified_sources`
   - **D15 (`compliance_mcp/elig/current.py`):** `lender.d15.aggregate_credit_screen`, `lender.d15.borderline_review`, `lender.d15.coverage_separation`, `lender.d15.measure_evidence`, `lender.d15.other_needs_cap`, `lender.d15.part_time_approval`, `lender.d15.repayment_source_verification`, `lender.d15.request_proceeds_screen`
   - **D16 (`compliance_mcp/llim/d16.py`):** `lender.d16.exclusion_review`, `lender.d16.separate_legal_limit`
   - **D17 (`compliance_mcp/atr/continuity.py` or `compliance_mcp/atr/current.py`):** `lender.d17.documented_portfolio_qm`, `lender.d17.general_atr`, `lender.d17.no_universal_cutoffs`, `lender.d17.nonpositive_residual_review`, `lender.d17.positive_residual_insufficient`, `lender.d17.prepayment_penalty`, `lender.d17.signed_ability_finding`, `lender.d17.subject_dwelling_excluded`, `lender.d17.tradeline_reconciliation`
   - **D19 (`compliance_mcp/trid/current.py` or `compliance_mcp/timing/current.py`):** `lender.d19.event_time_revision`, `lender.d19.no_automatic_reset`
   - **D20 (`compliance_mcp/auditor/review_policy.py` or `compliance_mcp/ybs/current.py`):** `lender.d20.ybs_labels`
   - **D21 (`compliance_mcp/records/current.py`):** `lender.d21.class_retention`, `lender.d21.holds_and_loan_life`, `lender.d21.longest_legal_floor`, `lender.d21.missing_trigger_review`, `lender.d21.no_automatic_purge`
   - **D22 (`compliance_mcp/stock/current.py`):** `lender.d22.direct_cost_allocation`
   - **D23 (`compliance_mcp/vmi/current.py` or `compliance_mcp/ecoa/current.py`):** `lender.d23.inquiry_context`, `lender.d23.lawful_marital_basis`, `lender.d23.marital_terms`, `lender.d23.no_narrative_answers`, `lender.d23.restricted_monitoring`, `lender.d23.uncertain_inquiry_review`, `lender.d23.voluntary_response`
   - **D24 (`compliance_mcp/mla/current.py`):** `lender.d24.covered_person_scope`, `lender.d24.own_method_not_relied_on`, `lender.d24.permitted_source`, `lender.d24.simulator_not_safe_harbor`, `lender.d24.stale_or_unclear_review`
6. **Add `tests/test_rdd_setting_readers.py`:**
   - Assert via `scripts.check_rdd_coverage.readers_for_settings` that **every** Compliance-consumed setting in `suite_data/config/lending.json` (all 235 keys where `"compliance" in consumers`) has at least one direct AST reader in `compliance_mcp/` or `compliance_common/`.
   - Exercise value-mutation and missing/out-of-window hold tests across the newly wired readers, explicitly verifying `fzd.force_placement.notice_period` (45 vs 46 on day 46), `fcra.*`, `hvcre.*`, `ybs.fca.small_income_guidance`, `deadline.dl_16_not_closed.row_19`, `reference.*`, and `lender.d03`–`lender.d25`.

## Acceptance

Every Compliance-consumed setting in `suite_data/config/lending.json` has a verified dated reader and executed regression assertions proving that the selected value drives the current review path while historical replay remains unchanged.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. Require actual executed assertions. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

The census at `13aa6a4d` found 78 keys without direct AST references out of
235 Compliance-consumed settings. Four producer steps own the separate domain
changes. This step retains the original combined gate and acceptance.
