#!/usr/bin/env python3
# Run me when: checking the frozen issue accounting for the joined proof.
"""Check local issue ledger artifacts against the verified Foundation release."""

import ast
import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
from urllib.parse import urlparse

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
BASELINE_SHA256 = "c13abd732a93f07ac7f8a59ee09e3374f4fecb4a463aef8ffb725aa4c8b8c55d"


def check_document(root):
    data = root / "suite_data"
    document = json.loads((root / "docs/rdd-issues.json").read_bytes())
    schema = json.loads((data / "contracts/issue-disposition.json").read_bytes())
    if next(Draft202012Validator(schema).iter_errors(document), None):
        raise ValueError("invalid issue document schema")
    seed_bytes = (data / "inventory/issues.csv").read_bytes()
    if hashlib.sha256(seed_bytes).hexdigest() != BASELINE_SHA256 or document["baseline_sha256"] != BASELINE_SHA256:
        raise ValueError("issue ledger uses a different baseline")
    repo = "reg-driven-los-poc" if (root / "plans/rdd-origination").is_dir() else "compliance_poc"
    if document["repository"] != repo:
        raise ValueError("issue ledger belongs to another repository")
    seeds = {row["seed_id"]: row for row in csv.DictReader(io.StringIO(seed_bytes.decode()))
             if row["repository"] == repo}
    with (data / "inventory/policy.csv").open(encoding="utf-8", newline="") as stream:
        assigned = {row["id"]: row["key"] for row in csv.DictReader(stream) if row["kind"] == "lender_seed"}
    records = document["records"]
    ids = [record["id"] for record in records]
    if len(ids) != len(set(ids)) or set(ids) != set(seeds):
        raise ValueError("missing or duplicate issue results")
    for record in records:
        seed = seeds[record["id"]]
        actual = (record["kind"], record["repository"], record["seed_id"], record["native_identity"],
                  record["locator"], record["planned_route"], record["status"])
        expected = ("seed", repo, seed["seed_id"], seed["heading_or_file_id"], seed["pinned_issue"],
                    seed["first_action"], seed["baseline_status"])
        if actual != expected:
            raise ValueError(f"stale issue or unsupported closure: {seed['seed_id']}")
        decision = [seed["lender_decision"]] if seed["lender_decision"] else []
        keys = [assigned[seed["seed_id"]]] if decision else []
        if (record["decision_ids"] != decision or record["configuration_keys"] != keys or
                record["lender_choice_implemented"] or not record["residual_gap"].strip()):
            raise ValueError(f"unsupported lender implementation or missing disposition: {seed['seed_id']}")
    with (root / "docs/rdd-issues.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    expected_rows = [{key: " | ".join(value) if isinstance(value, list) else str(value)
                      for key, value in record.items()} for record in records]
    baseline_fields = set(expected_rows[0])
    live_fields = {"live_disposition", "live_evidence", "live_residual", "live_next_proof",
                   "counsel_review_required_before_production", "live_setting_key", "live_setting_evidence", "live_setting_test", "live_wire_scope"}
    if len(rows) != len(expected_rows) or any(
            {key: row.get(key) for key in baseline_fields} != expected
            for row, expected in zip(rows, expected_rows)):
        raise ValueError("CSV and Foundation issue ledger differ")
    with (root / "docs/rdd-mapping.csv").open(newline="", encoding="utf-8") as stream:
        settings = {r["id"]: r for r in csv.DictReader(stream) if r["type"] == "setting"}
    legal_boundaries = json.loads((root / "docs/rdd-evidence/issue-legal-boundaries-11a.json").read_text())
    if set(legal_boundaries) != {"ATR-015", "ATR-026", "CEV-003", "CEV-004", "FCRA-008", "HPML-008", "TRID-005"}:
        raise ValueError("legal boundary inventory differs")
    wire_scopes = json.loads((root / "docs/rdd-evidence/issue-wire-scope-11a.json").read_text())["records"]
    if set(wire_scopes) != {"ELIG-007", "ELIG-008", "FZD-010", "TERR-016", "YBS-013", "RESPA-002", "ECOA-008"}:
        raise ValueError("wire scope inventory differs")
    method_cache = {}
    proved = {"YBS-007": "test_age_35_and_364_days_is_young_and_the_36th_birthday_is_not",
              "YBS-008": "test_combined_small_income_cent_boundaries_and_order",
              "HPML-014": "test_probe_p7_copy_not_yet_due_has_no_missing_fact",
              "HPML-015": "test_probe_f13_supplied_limit_below_the_baseline_above_the_baseline",
              "ELIG-002": "test_a_similar_entity_participation_gives_no_other_rule"}
    extra_proved = {'AUDITOR-001': 'AuditorAuthorityTests.test_a_narrative_that_cites_a_paragraph_the_record_lacks@tests/test_auditor_evaluator.py', 'AUDITOR-015': 'AuditorEsignTridTests.test_a_fact_that_is_not_recorded_gives_no_result@tests/test_auditor_evaluator.py', 'BRR-015': 'BRRTests.test_closed_with_no_disclosure_and_an_unrecorded_fact@tests/test_brr_evaluator.py', 'BRR-019': 'BRRTests.test_crc_decision@tests/test_brr_evaluator.py', 'BRR-020': 'BRRTests.test_crc_record@tests/test_brr_evaluator.py', 'ECOA-026': 'ECOAValuationCurrentTests.test_scope_notice_and_copy_timeliness_with_synthetic_window@tests/test_ecoa_evaluator.py', 'FZD-005': 'FZDTermBindingTest.test_selected_original_term_changes_exception_and_missing_row_holds@tests/test_rdd_duty_evidence.py', 'FZD-006': 'FZDInsuranceTests.test_no_insurance_record_lists_the_missing_type@tests/test_fzd_evaluator.py', 'HMDA-006': 'HMDAActionAndRateSpreadTests.test_action_before_application_is_not_satisfied@tests/test_hmda_evaluator.py', 'HMDA-011': 'HMDAULITests.test_check_digit_matches_appendix_c_worked_example@tests/test_hmda_evaluator.py', 'HMDA-015': 'HMDADemographicsTests.test_valid_and_invalid_categories@tests/test_hmda_evaluator.py', 'HPML-010': 'HPMLCopyTests.test_probe_f03_mailed_copy_is_delivered_three_business_days_later@tests/test_hpml_evaluator.py', 'HPML-011': 'HPMLSecondAppraisalTests.test_prior_sale_source_documents@tests/test_hpml_evaluator.py', 'MLA-012': 'CostTests.test_mapr_charges@tests/test_mla_evaluator.py', 'TRID-001': 'TRIDScopeAndToleranceTests.test_uncured_excess_is_a_potential_issue_until_the_cure_period_has_run@tests/test_trid_evaluator.py', 'TRID-002': 'TRIDSpecificationTests.test_documented_revision_for_another_reason_replaces_the_baseline@tests/test_trid_evaluator.py', 'TRID-003': 'TRIDScopeAndToleranceTests.test_documented_revision_resets_the_baseline_but_undocumented_does_not@tests/test_trid_evaluator.py', 'VMI-010': 'VMIItemTests.test_a_blank_item_in_person_by_telephone_by_video_or_with_no_channel_stays_open@tests/test_vmi_evaluator.py', 'ELIG-001': 'CoverageTests.test_unable_to_determine_gives_the_other_rules@tests/test_elig_evaluator.py', 'TERR-001': 'CoverageTests.test_does_not_apply@tests/test_terr_evaluator.py', 'TERR-002': 'CoverageTests.test_does_not_apply@tests/test_terr_evaluator.py'}
    policy_proofs = {'ATR-018': 'test_exact_tolerances_and_source_mutation@tests/test_atr_current_reader.py', 'ELIG-004': 'MissingD15PolicyProof.test_threshold_mutations_change_actual_screen@tests/test_rdd_coverage.py', 'ELIG-006': 'MissingD15PolicyProof.test_threshold_mutations_change_actual_screen@tests/test_rdd_coverage.py', 'FCRA-005': 'D16D18PolicyBindingProof.test_d18_selected_policies_and_explicit_matched_route@tests/test_rdd_duty_evidence.py', 'FCRA-011': 'D16D18PolicyBindingProof.test_d18_selected_policies_and_explicit_matched_route@tests/test_rdd_duty_evidence.py', 'HMDA-001': 'D13ReporterScopeBindingTests.test_reporter_scope_value_and_synthetic_boundary@tests/test_rdd_duty_evidence.py', 'HMDA-005': 'D13ReporterScopeBindingTests.test_reporter_scope_value_and_synthetic_boundary@tests/test_rdd_duty_evidence.py', 'LLIM-004': 'LlimDatedPolicyTests.test_d16_policy_mutation_holds_warning_preserving_legal_result@tests/test_rdd_farm_current_settings.py', 'TERR-012': 'D05D08D22PolicyBindingProof.test_d05_selected_policies_and_matched_search@tests/test_rdd_duty_evidence.py', 'YBS-011': 'AuditorDatedPolicyTests.test_ybs_labels_mutation_and_missing_window@tests/test_rdd_farm_current_settings.py', 'YBS-012': 'AuditorDatedPolicyTests.test_ybs_labels_mutation_and_missing_window@tests/test_rdd_farm_current_settings.py'}
    traced_proofs = {'ATR-021': ['AbilityTests.test_reviewed_record_is_a_third_party_record@tests/test_atr_evaluator.py'], 'ATR-013': ['PrepaymentTests.test_broker@tests/test_atr_evaluator.py', 'PrepaymentTests.test_originator@tests/test_atr_evaluator.py'], 'ELIG-010': ['CoverageTests.test_a_similar_entity_participation_gives_no_other_rule@tests/test_elig_evaluator.py'], 'ELIG-011': ['ProcessingEligibilityTests.test_facts_of_path_four_that_conflict@tests/test_elig_evaluator.py'], 'ELIG-013': ['ProcessingFileTests.test_no_failure_before_the_loan_is_made@tests/test_elig_evaluator.py'], 'ELIG-015': ['ProcessingBasisTests.test_a_farmer_that_finances_a_processing_plant_is_not_compliant@tests/test_elig_evaluator.py'], 'CEV-006': ['AppraisalRequiredTests.test_a_date_with_no_threshold_record@tests/test_cev_evaluator.py'], 'CEV-010': ['AppraisalRequiredTests.test_a_statutorily_required_lien_is_not_an_abundance_of_caution@tests/test_cev_evaluator.py'], 'CEV-011': ['AppraisalRequiredTests.test_a_lease_of_real_property_is_not_tested_against_the_loan_amount@tests/test_cev_evaluator.py'], 'AUDITOR-001': ['AuditorAuthorityTests.test_a_narrative_that_cites_a_paragraph_the_record_lacks@tests/test_auditor_evaluator.py']}
    more_proofs = {'HMDA-002': ['HMDACoverageTests.test_a_fiduciary_application_needs_review@tests/test_hmda_evaluator.py'], 'HPML-012': ['HPMLDisclosureTests.test_probe_hpml_f01_statement_not_given_before_the_period_ends@tests/test_hpml_evaluator.py'], 'HPML-013': ['HPMLCopyTests.test_probe_f02_no_appraisal_with_a_written_appraisal_recorded@tests/test_hpml_evaluator.py'], 'HVCRE-001': ['HVCRECurrentTableTests.test_agriculture_authorities_are_pinned_but_facts_are_supplied@tests/test_hvcre_evaluator.py'], 'HVCRE-002': ['HVCREExclusionTests.test_each_agricultural_fact_not_recorded_is_unable_to_determine@tests/test_hvcre_evaluator.py'], 'HVCRE-003': ['HVCRECapitalExclusionTests.test_an_evaluation_needs_the_614_4260c_permission@tests/test_hvcre_evaluator.py'], 'HVCRE-004': ['HVCREReclassificationTests.test_a_failed_condition_means_the_facility_is_not_reclassified@tests/test_hvcre_evaluator.py'], 'HVCRE-005': ['HVCREDefinitionTests.test_project_meeting_the_definition_with_no_exclusion_is_hvcre@tests/test_hvcre_evaluator.py'], 'HVCRE-006': ['HVCREDefinitionTests.test_definition_not_recorded_small_loan@tests/test_hvcre_evaluator.py'], 'HVCRE-007': ['HVCREExclusionTests.test_each_agricultural_fact_alone_defeats_the_exclusion@tests/test_hvcre_evaluator.py'], 'HVCRE-008': ['HVCREDateTests.test_a_material_change_that_is_not_recorded_is_unable_to_determine@tests/test_hvcre_evaluator.py'], 'HVCRE-010': ['HVCRECapitalExclusionTests.test_the_thresholds_are_reference_data@tests/test_hvcre_evaluator.py'], 'HVCRE-011': ['HVCRECapitalExclusionTests.test_a_number_fact_that_is_null_is_not_recorded@tests/test_hvcre_evaluator.py'], 'MLA-002': ['MLACurrentEvidenceTests.test_purchase_cash_out_and_ancillary_are_not_conflated@tests/test_mla_evaluator.py'], 'MLA-007': ['ProhibitionTests.test_account_access@tests/test_mla_evaluator.py'], 'MLA-008': ['ProhibitionTests.test_terms@tests/test_mla_evaluator.py'], 'MLA-009': ['DisclosureTests.test_regulation_z_disclosures@tests/test_mla_evaluator.py'], 'MLA-010': ['DisclosureTests.test_refinance_that_is_not_a_new_transaction@tests/test_mla_evaluator.py'], 'MLA-017': ['CostTests.test_charges_agreed@tests/test_mla_evaluator.py'], 'MLA-018': ['ProhibitionTests.test_prepayment@tests/test_mla_evaluator.py'], 'MLA-020': ['DisclosureTests.test_timing_regulation_z_later_time@tests/test_mla_evaluator.py'], 'MLA-022': ['CostTests.test_mapr_charges@tests/test_mla_evaluator.py'], 'MLA-023': ['CoverageTests.test_a_date_before_the_compliance_date_is_never_a_pass@tests/test_mla_evaluator.py'], 'RESPA-008': ['StatementTimingTests.test_account_that_is_not_a_loan_condition_has_a_statement_test@tests/test_respa_evaluator.py'], 'RESPA-009': ['CushionTests.test_outcomes@tests/test_respa_evaluator.py'], 'RESPA-010': ['MonthlyPaymentTests.test_outcomes@tests/test_respa_evaluator.py'], 'RESPA-011': ['StatementContentTests.test_form_of_the_statement@tests/test_respa_evaluator.py'], 'RESPA-012': ['ClassificationTests.test_a_failed_exemption_with_a_thing_of_value_is_non_compliant@tests/test_respa_evaluator.py'], 'TERR-005': ['RecordTests.test_p1c_a_planned_date_has_its_own_reason_and_is_not_a_missing_date@tests/test_terr_evaluator.py'], 'TERR-006': ['RecordTests.test_s1_a_recorded_failure_with_unknown_coverage_is_a_potential_issue@tests/test_terr_evaluator.py'], 'TERR-007': ['RecordTests.test_p4_a_second_institution_with_no_record_is_named@tests/test_terr_evaluator.py'], 'TRID-004': ['TRIDScopeAndToleranceTests.test_no_tolerance_bona_fide_charges_need_recorded_facts@tests/test_trid_evaluator.py'], 'TRID-007': ['TRIDTimingTests.test_recorded_receipt_evidence_replaces_the_presumption@tests/test_trid_evaluator.py'], 'TRID-008': ['TRIDTimingTests.test_two_corrected_disclosures_each_get_their_limit@tests/test_trid_evaluator.py'], 'TRID-009': ['TRIDTimingTests.test_a_recorded_failure_with_coverage_not_determined_follows_the_stated_mapping@tests/test_trid_evaluator.py'], 'TRID-010': ['TRIDSpecificationTests.test_record_holds_the_authorities_of_its_rules@tests/test_trid_evaluator.py'], 'TRID-011': ['TRIDSpecificationTests.test_ten_percent_baseline_leaves_out_services_not_performed@tests/test_trid_evaluator.py'], 'TRID-012': ['TRIDScopeAndToleranceTests.test_reduced_lender_credit_is_a_zero_tolerance_excess@tests/test_trid_evaluator.py'], 'TRID-013': ['TRIDSpecificationTests.test_ten_percent_group_facts@tests/test_trid_evaluator.py'], 'TRID-015': ['TRIDTimingTests.test_loan_estimate_dated_before_the_application_is_conflicting_evidence@tests/test_trid_evaluator.py'], 'TRID-016': ['TRIDScopeAndToleranceTests.test_application_window_starts_on_2018_10_01@tests/test_trid_evaluator.py'], 'TRID-017': ['TRIDSpecificationTests.test_lower_revised_amount_does_not_lower_the_zero_tolerance_baseline@tests/test_trid_evaluator.py'], 'TRID-019': ['TRIDScopeAndToleranceTests.test_partial_exemption_of_1026_3h_decides_scope@tests/test_trid_evaluator.py'], 'VMI-001': ['VMILimitTests.test_unrecorded_community_property_is_unable_to_determine@tests/test_vmi_evaluator.py'], 'VMI-002': ['VMIRequirementTests.test_a_permitted_collection_with_no_other_tested_duty_is_not_applicable@tests/test_vmi_evaluator.py'], 'VMI-003': ['VMIRequirementTests.test_a_claimed_exception_to_the_duty_to_request_is_reviewed_not_assumed@tests/test_vmi_evaluator.py'], 'VMI-004': ['VMIItemTests.test_a_video_application_counts_as_face_to_face_for_the_note@tests/test_vmi_evaluator.py'], 'VMI-006': ['VMIRequirementTests.test_a_failed_rule_gives_one_of_three_classifications@tests/test_vmi_evaluator.py'], 'VMI-007': ['VMILimitTests.test_self_test_disclosure_has_an_outcome_for_true_false_and_not_recorded@tests/test_vmi_evaluator.py'], 'VMI-012': ['VMIRequirementTests.test_a_joint_application_with_no_co_applicant_record_is_unable_to_determine@tests/test_vmi_evaluator.py'], 'YBS-001': ['YBSSpecificationTests.test_a_person_who_is_not_a_producer_is_not_eligible@tests/test_ybs_evaluator.py'], 'YBS-002': ['YBSCurrentEvidenceTests.test_owner_boundaries_inventory_and_specialist_review@tests/test_ybs_evaluator.py']}
    first_proofs = {'ATR-003': ['ClassificationTests.test_general_qm_with_a_paragraph_c_finding_is_a_potential_issue@tests/test_atr_evaluator.py'], 'ATR-009': ['ClassificationTests.test_refinance_with_a_ten_percent_lower_payment_is_exempt_from_paragraph_c@tests/test_atr_evaluator.py'], 'ATR-010': ['ClassificationTests.test_construction_phase_loan_with_the_permanent_phase_runs_the_duties@tests/test_atr_evaluator.py'], 'ATR-021': ['AbilityTests.test_reviewed_record_is_a_third_party_record@tests/test_atr_evaluator.py'], 'ATR-022': ['AbilityTests.test_records_that_the_text_counts_as_third_party_records@tests/test_atr_evaluator.py'], 'AUDITOR-003': ['AuditorCoverageFactTests.test_the_dwelling_comparisons_have_their_own_rule_ids@tests/test_auditor_evaluator.py'], 'AUDITOR-004': ['AuditorAuthorityTests.test_an_authority_id_that_the_pack_table_does_not_have@tests/test_auditor_evaluator.py'], 'BRR-005': ['BRRTests.test_waiver_form@tests/test_brr_evaluator.py'], 'BRR-011': ['BRRTests.test_crc_evaluation@tests/test_brr_evaluator.py'], 'BRR-014': ['BRRTests.test_two_event_dates_with_one_flag_not_recorded@tests/test_brr_evaluator.py'], 'CEV-006': ['AppraisalRequiredTests.test_a_date_with_no_threshold_record@tests/test_cev_evaluator.py'], 'CEV-007': ['IndependenceTests.test_independence_is_unknown_when_it_is_not_known_that_it_applies@tests/test_cev_evaluator.py'], 'CEV-010': ['AppraisalRequiredTests.test_a_statutorily_required_lien_is_not_an_abundance_of_caution@tests/test_cev_evaluator.py'], 'CEV-011': ['AppraisalRequiredTests.test_a_lease_of_real_property_is_not_tested_against_the_loan_amount@tests/test_cev_evaluator.py'], 'CEV-012': ['EachEvaluationTests.test_report_analysis@tests/test_cev_evaluator.py'], 'CEV-013': ['PropertyKindTests.test_real_approaches@tests/test_cev_evaluator.py'], 'CEV-015': ['CoverageTests.test_a_recorded_failure_with_coverage_not_determined_is_a_potential_issue@tests/test_cev_evaluator.py'], 'CEV-016': ['AppraisalRequiredTests.test_the_business_loan_exception_ends_above_1000000@tests/test_cev_evaluator.py'], 'CEV-017': ['EachEvaluationTests.test_qualified@tests/test_cev_evaluator.py'], 'CEV-018': ['CEVCurrentThresholdTests.test_unidentified_evaluation_kind_does_not_satisfy_licensed_rule@tests/test_cev_evaluator.py'], 'ECOA-003': ['ECOASpecificationTests.test_recipient_rule_runs_for_each_notification_of_action_taken@tests/test_ecoa_evaluator.py'], 'ECOA-004': ['ECOAProcessRuleTests.test_spousal_signature_state_law_exception_and_additional_party_probe_p6b@tests/test_ecoa_evaluator.py'], 'ECOA-005': ['ECOAProcessRuleTests.test_spousal_signature_state_law_exception_and_additional_party_probe_p6b@tests/test_ecoa_evaluator.py'], 'ECOA-006': ['ECOASpecificationTests.test_withdrawn_approval_message_says_that_the_applicant_did_not_inquire@tests/test_ecoa_evaluator.py'], 'ECOA-018': ['ECOASpecificationTests.test_p4_denial_with_no_completed_application_date_has_two_last_days@tests/test_ecoa_evaluator.py'], 'ECOA-020': ['ECOASpecificationTests.test_p19_joint_application_not_recorded@tests/test_ecoa_evaluator.py'], 'ECOA-021': ['ECOAProcessRuleTests.test_age_and_public_assistance_use@tests/test_ecoa_evaluator.py'], 'ECOA-024': ['ECOASpecificationTests.test_s1_recorded_notice_failure_with_coverage_not_determined_is_a_potential_issue@tests/test_ecoa_evaluator.py'], 'ECOA-025': ['ECOASpecificationTests.test_closed_incomplete_message_does_not_cite_a_definition@tests/test_ecoa_evaluator.py'], 'ELIG-005': ['ProductionPurposeTests.test_nonfarm_purpose_preferred_part_time_farmer@tests/test_elig_evaluator.py'], 'ELIG-010': ['CoverageTests.test_a_similar_entity_participation_gives_no_other_rule@tests/test_elig_evaluator.py'], 'ELIG-011': ['ProcessingEligibilityTests.test_facts_of_path_four_that_conflict@tests/test_elig_evaluator.py'], 'ELIG-013': ['ProcessingFileTests.test_no_failure_before_the_loan_is_made@tests/test_elig_evaluator.py'], 'ELIG-015': ['ProcessingBasisTests.test_a_farmer_that_finances_a_processing_plant_is_not_compliant@tests/test_elig_evaluator.py'], 'ESIGN-006': ['AccessTests.test_equal_forms_without_an_access_result_are_unable@tests/test_esign_evaluator.py'], 'ESIGN-007': ['ConsentTests.test_each_required_record_was_also_given_on_paper@tests/test_esign_evaluator.py'], 'ESIGN-011': ['ConsentTests.test_an_exempt_record_before_consent_does_not_fail@tests/test_esign_evaluator.py'], 'ESIGN-014': ['RetainableTests.test_a_record_that_is_not_retainable_needs_review@tests/test_esign_evaluator.py'], 'ESIGN-016': ['ResultTests.test_a_failure_with_unknown_coverage_is_a_potential_issue@tests/test_esign_evaluator.py'], 'FCRA-012': ['DisclosureTests.test_timing_open_end@tests/test_fcra_evaluator.py'], 'FZD-002': ['FZDInsuranceTests.test_private_and_mutual_aid_policies_need_their_conditions@tests/test_fzd_evaluator.py'], 'FZD-009': ['FZDApplicabilityTests.test_deficient_determination_makes_the_sfha_status_unreliable@tests/test_fzd_evaluator.py'], 'FZD-013': ['FZDNoticeEscrowAndMonitoringTests.test_unrecorded_escrow_exception_fact_is_not_a_failure@tests/test_fzd_evaluator.py'], 'FZD-014': ['FZDNoticeEscrowAndMonitoringTests.test_transaction_before_the_pack_start_is_not_judged@tests/test_fzd_evaluator.py'], 'FZD-017': ['FZDCurrentExceptionTests.test_current_seller_assurance_requires_matching_dated_sale_or_lease@tests/test_fzd_evaluator.py'], 'FZD-018': ['FZDNoticeEscrowAndMonitoringTests.test_notice_of_the_servicer_to_fema@tests/test_fzd_evaluator.py'], 'FZD-019': ['FZDNoticeEscrowAndMonitoringTests.test_own_servicer_with_an_nfip_policy_is_the_notice_to_fema@tests/test_fzd_evaluator.py']}
    response_proof = {"ECOA-008": "ECOAReasonRevenueEvidenceProof.test_actual_branches_and_independent_threshold_mutations@tests/test_rdd_duty_evidence.py"}
    more_policy_proofs = {'ECOA-001': 'NoticeExactKeys.test_d03_exact_mutations@tests/test_rdd_coverage.py', 'ECOA-014': 'NoticeExactKeys.test_d03_exact_mutations@tests/test_rdd_coverage.py', 'ECOA-016': 'NoticeExactKeys.test_d03_exact_mutations@tests/test_rdd_coverage.py', 'ECOA-019': 'NoticeExactKeys.test_d03_exact_mutations@tests/test_rdd_coverage.py', 'ATR-017': 'NoticeExactKeys.test_d21_exact_mutations@tests/test_rdd_coverage.py', 'AUDITOR-012': 'NoticeExactKeys.test_d23_exact_mutations@tests/test_rdd_coverage.py', 'ECOA-017': 'NoticeExactKeys.test_d23_exact_mutations@tests/test_rdd_coverage.py', 'HMDA-014': 'NoticeExactKeys.test_d23_exact_mutations@tests/test_rdd_coverage.py', 'VMI-005': 'NoticeExactKeys.test_d23_exact_mutations@tests/test_rdd_coverage.py', 'VMI-008': 'NoticeExactKeys.test_d23_exact_mutations@tests/test_rdd_coverage.py', 'VMI-013': 'NoticeExactKeys.test_d23_exact_mutations@tests/test_rdd_coverage.py', 'MLA-005': 'NoticeExactKeys.test_d24_exact_mutations@tests/test_rdd_coverage.py', 'MLA-016': 'NoticeExactKeys.test_d24_exact_mutations@tests/test_rdd_coverage.py', 'ATR-012': 'D17ContinuityTests.test_each_foundation_policy_mutation_holds@tests/test_rdd_mortgage_current_settings.py', 'ATR-019': 'D17ContinuityTests.test_each_foundation_policy_mutation_holds@tests/test_rdd_mortgage_current_settings.py', 'ATR-020': 'D17ContinuityTests.test_each_foundation_policy_mutation_holds@tests/test_rdd_mortgage_current_settings.py', 'ATR-023': 'D17ContinuityTests.test_each_foundation_policy_mutation_holds@tests/test_rdd_mortgage_current_settings.py', 'AUDITOR-011': 'WithdrawalTransitionTests.test_changed_missing_ambiguous_and_source_mismatch@tests/test_esign_current_transition.py', 'ESIGN-003': 'WithdrawalTransitionTests.test_changed_missing_ambiguous_and_source_mismatch@tests/test_esign_current_transition.py', 'ESIGN-004': 'WithdrawalTransitionTests.test_changed_missing_ambiguous_and_source_mismatch@tests/test_esign_current_transition.py', 'HMDA-009': 'D13QuarterlyBindingTests.test_quarterly_annual_policy_and_timing_holds@tests/test_rdd_duty_evidence.py', 'LLIM-005': 'D16D18PolicyBindingProof.test_d16_selected_policies_and_matched_evidence@tests/test_rdd_duty_evidence.py', 'FZD-008': 'FloodPolicyBindingProof.test_outside_servicer_selected_policy_and_attested_order@tests/test_rdd_duty_evidence.py', 'FZD-015': 'FloodPolicyBindingProof.test_outside_servicer_selected_policy_and_attested_order@tests/test_rdd_duty_evidence.py', 'FZD-001': 'FloodPolicyBindingProof.test_d12_policy_and_property_evidence_holds@tests/test_rdd_duty_evidence.py', 'FZD-007': 'FloodPolicyBindingProof.test_d12_policy_and_property_evidence_holds@tests/test_rdd_duty_evidence.py'}
    trailing_proofs = {'ATR-002': ['ATRContinuityTests.test_2027_published_qm_tier_and_cent_boundary@tests/test_atr_evaluator.py'], 'ATR-011': ['ApplicabilityTests.test_repayment@tests/test_atr_evaluator.py'], 'ATR-024': ['QualifiedMortgageTests.test_pace@tests/test_atr_evaluator.py'], 'ATR-025': ['AbilityTests.test_payment_balloon@tests/test_atr_evaluator.py'], 'ATR-027': ['AbilityTests.test_simultaneous@tests/test_atr_evaluator.py'], 'BRR-009': ['BRRTests.test_crc_copies@tests/test_brr_evaluator.py'], 'ELIG-016': ['ProductionPurposeTests.test_total_agricultural@tests/test_elig_evaluator.py'], 'ESIGN-001': ['CoverageTests.test_a_business_purpose_is_not_covered@tests/test_esign_evaluator.py'], 'ESIGN-005': ['HardwareStatementTests.test_not_satisfied@tests/test_esign_evaluator.py'], 'ESIGN-008': ['WithdrawalTests.test_satisfied@tests/test_esign_evaluator.py'], 'ESIGN-010': ['ChangeTests.test_confirmation_before_the_revised_statement_fails@tests/test_esign_evaluator.py'], 'ESIGN-013': ['ConsumerTests.test_one_of_two_consumers_without_consent_fails@tests/test_esign_evaluator.py'], 'ESIGN-015': ['StatementTests.test_content_flags@tests/test_esign_evaluator.py'], 'FCRA-009': ['ThirdPartyTests.test_notice@tests/test_fcra_evaluator.py'], 'LLIM-001': ['TransitionCommitmentTests.test_an_advance_within_the_legal_commitment_requires_review@tests/test_llim_evaluator.py'], 'LLIM-002': ['MergerAdvanceTests.test_an_extension_ending_after_the_anniversary_does_not_qualify@tests/test_llim_evaluator.py']}
    for row in rows:
        if set(row) != baseline_fields | live_fields:
            raise ValueError("invalid live issue fields")
        expected_disposition = ("deferred_legal_boundary" if row["id"] in legal_boundaries else
                                "behavior_proved_residual" if row["id"] in proved or row["id"] in extra_proved or row["id"] in traced_proofs or row["id"] in response_proof or ((row["id"] in more_proofs or row["id"] in first_proofs or row["id"] in trailing_proofs) and row["planned_route"] != "Decision") else
                                "policy_bound_residual" if row["planned_route"] == "Decision" else "evidence_review_required")
        if (row["live_disposition"] != expected_disposition or not row["live_residual"].strip()
                or not row["live_next_proof"].strip()):
            raise ValueError("unsupported live issue disposition or missing residual")
        wire_ref = "docs/rdd-evidence/issue-wire-scope-11a.json" if row["id"] in wire_scopes else ""
        if row["live_wire_scope"] != wire_ref:
            raise ValueError("wire scope evidence missing or unexpected")
        if row["planned_route"] == "Authority" and row["counsel_review_required_before_production"] != "true":
            raise ValueError("authority issue lacks counsel boundary")
        references = list(filter(None, row["live_evidence"].split(" | ")))
        if row["id"] in legal_boundaries:
            boundary = legal_boundaries[row["id"]]
            source, line = boundary["native_scope"].rsplit(":", 1)
            if (row["planned_route"] != "Authority" or row["live_evidence"] != "docs/rdd-evidence/issue-legal-boundaries-11a.json"
                    or boundary["classification"] != "deferred_legal_boundary"
                    or boundary.get("counsel_review_required_before_production") is not True
                    or not boundary.get("authority") or not urlparse(boundary["authority_url"]).hostname.endswith(".gov")
                    or not line.isdigit() or not (root / source).is_file()
                    or not boundary.get("rationale") or not boundary.get("remaining_scope")):
                raise ValueError("invalid deferred legal boundary")
            references = []
        if row["id"] in more_policy_proofs and more_policy_proofs[row["id"]] not in references:
            raise ValueError("policy issue lacks additional bounded behavior test")
        if row["id"] in policy_proofs and policy_proofs[row["id"]] not in references:
            raise ValueError("policy issue lacks its bounded behavior test")
        if row["planned_route"] == "Decision":
            key = assigned.get(row["id"])
            setting = settings.get(key, {})
            if (not key or setting.get("status") != "bound" or row["live_setting_key"] != key
                    or row["live_setting_evidence"] != setting.get("evidence")
                    or row["live_setting_test"] != setting.get("test")
                    or not (root / row["live_setting_evidence"]).is_file()
                    or not (root / row["live_setting_test"]).is_file()):
                raise ValueError("decision lacks its bound setting evidence")
        elif any(row[k] for k in ("live_setting_key", "live_setting_evidence", "live_setting_test")):
            raise ValueError("unexpected decision setting evidence")
        required = proved.get(row["id"])
        if row["id"] in response_proof and response_proof[row["id"]] not in references:
            raise ValueError("reason request issue lacks bounded response proof")
        if any(ref not in references for ref in trailing_proofs.get(row["id"], [])):
            raise ValueError("issue lacks its trailing scoped behavior test")
        if any(ref not in references for ref in first_proofs.get(row["id"], [])):
            raise ValueError("issue lacks its first scoped behavior test")
        if any(ref not in references for ref in more_proofs.get(row["id"], [])):
            raise ValueError("issue lacks its additional scoped behavior test")
        if any(ref not in references for ref in traced_proofs.get(row["id"], [])):
            raise ValueError("trace issue lacks its bounded behavior test")
        if row["id"] in extra_proved and extra_proved[row["id"]] not in references:
            raise ValueError("proved issue lacks its qualified behavior test")
        if required and not any(ref.startswith(required + "@") for ref in references):
            raise ValueError("proved issue lacks its required behavior test")
        for ref in references:
            method, name = ref.split("@", 1)
            path = root / name
            if not name.startswith("tests/") or ".." in Path(name).parts or not method.split(".")[-1].startswith("test_") or not path.is_file():
                raise ValueError("invalid live issue evidence reference")
            if name not in method_cache:
                tree = ast.parse(path.read_text(encoding="utf-8"))
                method_cache[name] = [node.name for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))]
                method_cache[name] += [cls.name + "." + node.name for cls in ast.walk(tree) if isinstance(cls, ast.ClassDef)
                                       for node in cls.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))]
            if method_cache[name].count(method) != 1:
                raise ValueError("live issue test method does not match reference")
    return records, seeds


def check_native_snapshot(root, records, seeds):
    revisions = {record["native_revision"] for record in records}
    if len(revisions) != 1:
        raise ValueError("issue records must identify one native source revision")
    revision = next(iter(revisions))
    paths = sorted({urlparse(seed["pinned_issue"]).path.split("/blob/", 1)[1].split("/", 1)[1]
                    for seed in seeds.values()})
    auditor = "specs/regimes/issues/auditor.md"
    unchanged = [path for path in paths if path != auditor]
    if subprocess.run(["git", "-C", str(root), "diff", "--quiet", revision, "--", *unchanged]).returncode:
        raise ValueError("native issue files have changed since reconciliation")
    baseline = subprocess.check_output(["git", "-C", str(root), "show", f"{revision}:{auditor}"], text=True)
    current = (root / auditor).read_text()
    marker = "## 2026-12-15 APOR shared-gap decision\n"
    start = current.find(marker)
    end = current.find("## APOR gap that AUD-SHARED-GAP misses (AUD-F06)", start)
    if start < 0 or end < 0 or current[:start] + current[end:] != baseline:
        raise ValueError("native auditor history changed outside the APOR decision")


def main():
    try:
        records, seeds = check_document(ROOT)
        check_native_snapshot(ROOT, records, seeds)
    except (OSError, ValueError, KeyError) as error:
        print(error, file=sys.stderr)
        return 1
    print(f"{len(records)} frozen issue IDs accounted for")
    return 0


if __name__ == "__main__":
    sys.exit(main())
