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
    if set(legal_boundaries) != {"ATR-015", "ATR-026", "CEV-003", "CEV-004", "FCRA-008", "HPML-008", "TRID-005", "FZD-016", "FCRA-003", "FCRA-004", "FCRA-006", "ATR-006", "ATR-007", "ATR-016", "CEV-002", "MLA-011", "MLA-014", "TERR-011", "TERR-015", 'BRR-001', 'BRR-012', 'HPML-016', 'MLA-019', "CEV-008", "ECOA-010", "FCRA-007", "ECOA-002", "ECOA-007", 'BRR-021', 'TRID-006', 'VMI-011', 'VMI-014', 'HMDA-012', "ESIGN-012", "FCRA-002", 'ATR-001', 'ATR-008', 'HPML-006', 'LLIM-003', 'ECOA-011', 'ECOA-012', 'ECOA-013', 'CEV-005', 'MLA-001', 'MLA-003', 'MLA-004', 'RESPA-001', 'RESPA-003', 'TRID-018', 'ELIG-003', 'ELIG-009', 'ELIG-014', 'LLIM-006', 'MLA-013', 'TERR-009', 'VMI-009', 'BRR-007', 'BRR-017', 'FZD-004'}:
        raise ValueError("legal boundary inventory differs")
    wire_scopes = json.loads((root / "docs/rdd-evidence/issue-wire-scope-11a.json").read_text())["records"]
    if set(wire_scopes) != {"ELIG-007", "ELIG-008", "FZD-010", "TERR-016", "YBS-013", "RESPA-002", "ECOA-008"}:
        raise ValueError("wire scope inventory differs")
    los_traces = json.loads((root / "docs/rdd-evidence/issue-los-traces-11a.json").read_text())
    if set(los_traces) != {"ECOA-023", "FCRA-013", "FZD-011", "HMDA-016", "HPML-009", "TRID-022"}:
        raise ValueError("LOS trace issue inventory differs")
    reconciled = json.loads((root / "docs/rdd-evidence/issue-reconciled-authorities-11a.json").read_text())
    authority_index = json.loads((data / "authorities/index.json").read_text())["records"]
    method_cache = {}
    proved = {"YBS-007": "test_age_35_and_364_days_is_young_and_the_36th_birthday_is_not",
              "YBS-008": "test_combined_small_income_cent_boundaries_and_order",
              "HPML-014": "test_probe_p7_copy_not_yet_due_has_no_missing_fact",
              "HPML-015": "test_probe_f13_supplied_limit_below_the_baseline_above_the_baseline",
              "ELIG-002": "test_a_similar_entity_participation_gives_no_other_rule"}
    extra_proved = {'AUDITOR-001': 'AuditorAuthorityTests.test_a_narrative_that_cites_a_paragraph_the_record_lacks@tests/test_auditor_evaluator.py',
     'AUDITOR-015': 'AuditorEsignTridTests.test_a_fact_that_is_not_recorded_gives_no_result@tests/test_auditor_evaluator.py',
     'BRR-015': 'BRRTests.test_closed_with_no_disclosure_and_an_unrecorded_fact@tests/test_brr_evaluator.py',
     'BRR-019': 'BRRTests.test_crc_decision@tests/test_brr_evaluator.py',
     'BRR-020': 'BRRTests.test_crc_record@tests/test_brr_evaluator.py',
     'ECOA-026': 'ECOAValuationCurrentTests.test_scope_notice_and_copy_timeliness_with_synthetic_window@tests/test_ecoa_evaluator.py',
     'ELIG-001': 'CoverageTests.test_unable_to_determine_gives_the_other_rules@tests/test_elig_evaluator.py',
     'FZD-005': 'FZDTermBindingTest.test_selected_original_term_changes_exception_and_missing_row_holds@tests/test_rdd_duty_evidence.py',
     'FZD-006': 'FZDInsuranceTests.test_no_insurance_record_lists_the_missing_type@tests/test_fzd_evaluator.py',
     'HMDA-006': 'HMDAActionAndRateSpreadTests.test_action_before_application_is_not_satisfied@tests/test_hmda_evaluator.py',
     'HMDA-011': 'HMDAULITests.test_check_digit_matches_appendix_c_worked_example@tests/test_hmda_evaluator.py',
     'HMDA-015': 'HMDADemographicsTests.test_valid_and_invalid_categories@tests/test_hmda_evaluator.py',
     'HPML-010': 'HPMLCopyTests.test_probe_f03_mailed_copy_is_delivered_three_business_days_later@tests/test_hpml_evaluator.py',
     'HPML-011': 'HPMLSecondAppraisalTests.test_prior_sale_source_documents@tests/test_hpml_evaluator.py',
     'MLA-012': 'CostTests.test_mapr_charges@tests/test_mla_evaluator.py',
     'TERR-001': 'CoverageTests.test_does_not_apply@tests/test_terr_evaluator.py',
     'TERR-002': 'CoverageTests.test_does_not_apply@tests/test_terr_evaluator.py',
     'TRID-001': 'TRIDScopeAndToleranceTests.test_uncured_excess_is_a_potential_issue_until_the_cure_period_has_run@tests/test_trid_evaluator.py',
     'TRID-002': 'TRIDSpecificationTests.test_documented_revision_for_another_reason_replaces_the_baseline@tests/test_trid_evaluator.py',
     'TRID-003': 'TRIDScopeAndToleranceTests.test_documented_revision_resets_the_baseline_but_undocumented_does_not@tests/test_trid_evaluator.py',
     'VMI-010': 'VMIItemTests.test_a_blank_item_in_person_by_telephone_by_video_or_with_no_channel_stays_open@tests/test_vmi_evaluator.py'}
    policy_proofs = {'ATR-018': 'test_exact_tolerances_and_source_mutation@tests/test_atr_current_reader.py',
     'ELIG-004': 'MissingD15PolicyProof.test_threshold_mutations_change_actual_screen@tests/test_rdd_coverage.py',
     'ELIG-006': 'MissingD15PolicyProof.test_threshold_mutations_change_actual_screen@tests/test_rdd_coverage.py',
     'FCRA-005': 'D16D18PolicyBindingProof.test_d18_selected_policies_and_explicit_matched_route@tests/test_rdd_duty_evidence.py',
     'FCRA-011': 'D16D18PolicyBindingProof.test_d18_selected_policies_and_explicit_matched_route@tests/test_rdd_duty_evidence.py',
     'HMDA-001': 'D13ReporterScopeBindingTests.test_reporter_scope_value_and_synthetic_boundary@tests/test_rdd_duty_evidence.py',
     'HMDA-005': 'D13ReporterScopeBindingTests.test_reporter_scope_value_and_synthetic_boundary@tests/test_rdd_duty_evidence.py',
     'LLIM-004': 'LlimDatedPolicyTests.test_d16_policy_mutation_holds_warning_preserving_legal_result@tests/test_rdd_farm_current_settings.py',
     'TERR-012': 'D05D08D22PolicyBindingProof.test_d05_selected_policies_and_matched_search@tests/test_rdd_duty_evidence.py',
     'YBS-011': 'AuditorDatedPolicyTests.test_ybs_labels_mutation_and_missing_window@tests/test_rdd_farm_current_settings.py',
     'YBS-012': 'AuditorDatedPolicyTests.test_ybs_labels_mutation_and_missing_window@tests/test_rdd_farm_current_settings.py'}
    traced_proofs = {'ATR-013': ['PrepaymentTests.test_broker@tests/test_atr_evaluator.py',
                 'PrepaymentTests.test_originator@tests/test_atr_evaluator.py'],
     'ATR-021': ['AbilityTests.test_reviewed_record_is_a_third_party_record@tests/test_atr_evaluator.py'],
     'AUDITOR-001': ['AuditorAuthorityTests.test_a_narrative_that_cites_a_paragraph_the_record_lacks@tests/test_auditor_evaluator.py'],
     'CEV-006': ['AppraisalRequiredTests.test_a_date_with_no_threshold_record@tests/test_cev_evaluator.py'],
     'CEV-010': ['AppraisalRequiredTests.test_a_statutorily_required_lien_is_not_an_abundance_of_caution@tests/test_cev_evaluator.py'],
     'CEV-011': ['AppraisalRequiredTests.test_a_lease_of_real_property_is_not_tested_against_the_loan_amount@tests/test_cev_evaluator.py'],
     'ELIG-010': ['CoverageTests.test_a_similar_entity_participation_gives_no_other_rule@tests/test_elig_evaluator.py'],
     'ELIG-011': ['ProcessingEligibilityTests.test_facts_of_path_four_that_conflict@tests/test_elig_evaluator.py'],
     'ELIG-013': ['ProcessingFileTests.test_no_failure_before_the_loan_is_made@tests/test_elig_evaluator.py'],
     'ELIG-015': ['ProcessingBasisTests.test_a_farmer_that_finances_a_processing_plant_is_not_compliant@tests/test_elig_evaluator.py']}
    more_proofs = {'HMDA-002': ['HMDACoverageTests.test_a_fiduciary_application_needs_review@tests/test_hmda_evaluator.py'],
     'HPML-012': ['HPMLDisclosureTests.test_probe_hpml_f01_statement_not_given_before_the_period_ends@tests/test_hpml_evaluator.py'],
     'HPML-013': ['HPMLCopyTests.test_probe_f02_no_appraisal_with_a_written_appraisal_recorded@tests/test_hpml_evaluator.py'],
     'HVCRE-001': ['HVCRECurrentTableTests.test_agriculture_authorities_are_pinned_but_facts_are_supplied@tests/test_hvcre_evaluator.py'],
     'HVCRE-002': ['HVCREExclusionTests.test_each_agricultural_fact_not_recorded_is_unable_to_determine@tests/test_hvcre_evaluator.py'],
     'HVCRE-003': ['HVCRECapitalExclusionTests.test_an_evaluation_needs_the_614_4260c_permission@tests/test_hvcre_evaluator.py'],
     'HVCRE-004': ['HVCREReclassificationTests.test_a_failed_condition_means_the_facility_is_not_reclassified@tests/test_hvcre_evaluator.py'],
     'HVCRE-005': ['HVCREDefinitionTests.test_project_meeting_the_definition_with_no_exclusion_is_hvcre@tests/test_hvcre_evaluator.py'],
     'HVCRE-006': ['HVCREDefinitionTests.test_definition_not_recorded_small_loan@tests/test_hvcre_evaluator.py'],
     'HVCRE-007': ['HVCREExclusionTests.test_each_agricultural_fact_alone_defeats_the_exclusion@tests/test_hvcre_evaluator.py'],
     'HVCRE-008': ['HVCREDateTests.test_a_material_change_that_is_not_recorded_is_unable_to_determine@tests/test_hvcre_evaluator.py'],
     'HVCRE-010': ['HVCRECapitalExclusionTests.test_the_thresholds_are_reference_data@tests/test_hvcre_evaluator.py'],
     'HVCRE-011': ['HVCRECapitalExclusionTests.test_a_number_fact_that_is_null_is_not_recorded@tests/test_hvcre_evaluator.py'],
     'MLA-002': ['MLACurrentEvidenceTests.test_purchase_cash_out_and_ancillary_are_not_conflated@tests/test_mla_evaluator.py'],
     'MLA-007': ['ProhibitionTests.test_account_access@tests/test_mla_evaluator.py'],
     'MLA-008': ['ProhibitionTests.test_terms@tests/test_mla_evaluator.py'],
     'MLA-009': ['DisclosureTests.test_regulation_z_disclosures@tests/test_mla_evaluator.py'],
     'MLA-010': ['DisclosureTests.test_refinance_that_is_not_a_new_transaction@tests/test_mla_evaluator.py'],
     'MLA-017': ['CostTests.test_charges_agreed@tests/test_mla_evaluator.py'],
     'MLA-018': ['ProhibitionTests.test_prepayment@tests/test_mla_evaluator.py'],
     'MLA-020': ['DisclosureTests.test_timing_regulation_z_later_time@tests/test_mla_evaluator.py'],
     'MLA-022': ['CostTests.test_mapr_charges@tests/test_mla_evaluator.py'],
     'MLA-023': ['CoverageTests.test_a_date_before_the_compliance_date_is_never_a_pass@tests/test_mla_evaluator.py'],
     'RESPA-008': ['StatementTimingTests.test_account_that_is_not_a_loan_condition_has_a_statement_test@tests/test_respa_evaluator.py'],
     'RESPA-009': ['CushionTests.test_outcomes@tests/test_respa_evaluator.py'],
     'RESPA-010': ['MonthlyPaymentTests.test_outcomes@tests/test_respa_evaluator.py'],
     'RESPA-011': ['StatementContentTests.test_form_of_the_statement@tests/test_respa_evaluator.py'],
     'RESPA-012': ['ClassificationTests.test_a_failed_exemption_with_a_thing_of_value_is_non_compliant@tests/test_respa_evaluator.py'],
     'TERR-005': ['RecordTests.test_p1c_a_planned_date_has_its_own_reason_and_is_not_a_missing_date@tests/test_terr_evaluator.py'],
     'TERR-006': ['RecordTests.test_s1_a_recorded_failure_with_unknown_coverage_is_a_potential_issue@tests/test_terr_evaluator.py'],
     'TERR-007': ['RecordTests.test_p4_a_second_institution_with_no_record_is_named@tests/test_terr_evaluator.py'],
     'TRID-004': ['TRIDScopeAndToleranceTests.test_no_tolerance_bona_fide_charges_need_recorded_facts@tests/test_trid_evaluator.py'],
     'TRID-007': ['TRIDTimingTests.test_recorded_receipt_evidence_replaces_the_presumption@tests/test_trid_evaluator.py'],
     'TRID-008': ['TRIDTimingTests.test_two_corrected_disclosures_each_get_their_limit@tests/test_trid_evaluator.py'],
     'TRID-009': ['TRIDTimingTests.test_a_recorded_failure_with_coverage_not_determined_follows_the_stated_mapping@tests/test_trid_evaluator.py'],
     'TRID-010': ['TRIDSpecificationTests.test_record_holds_the_authorities_of_its_rules@tests/test_trid_evaluator.py'],
     'TRID-011': ['TRIDSpecificationTests.test_ten_percent_baseline_leaves_out_services_not_performed@tests/test_trid_evaluator.py'],
     'TRID-012': ['TRIDScopeAndToleranceTests.test_reduced_lender_credit_is_a_zero_tolerance_excess@tests/test_trid_evaluator.py'],
     'TRID-013': ['TRIDSpecificationTests.test_ten_percent_group_facts@tests/test_trid_evaluator.py'],
     'TRID-015': ['TRIDTimingTests.test_loan_estimate_dated_before_the_application_is_conflicting_evidence@tests/test_trid_evaluator.py'],
     'TRID-016': ['TRIDScopeAndToleranceTests.test_application_window_starts_on_2018_10_01@tests/test_trid_evaluator.py'],
     'TRID-017': ['TRIDSpecificationTests.test_lower_revised_amount_does_not_lower_the_zero_tolerance_baseline@tests/test_trid_evaluator.py'],
     'TRID-019': ['TRIDScopeAndToleranceTests.test_partial_exemption_of_1026_3h_decides_scope@tests/test_trid_evaluator.py'],
     'VMI-001': ['VMILimitTests.test_unrecorded_community_property_is_unable_to_determine@tests/test_vmi_evaluator.py'],
     'VMI-002': ['VMIRequirementTests.test_a_permitted_collection_with_no_other_tested_duty_is_not_applicable@tests/test_vmi_evaluator.py'],
     'VMI-003': ['VMIRequirementTests.test_a_claimed_exception_to_the_duty_to_request_is_reviewed_not_assumed@tests/test_vmi_evaluator.py'],
     'VMI-004': ['VMIItemTests.test_a_video_application_counts_as_face_to_face_for_the_note@tests/test_vmi_evaluator.py'],
     'VMI-006': ['VMIRequirementTests.test_a_failed_rule_gives_one_of_three_classifications@tests/test_vmi_evaluator.py'],
     'VMI-007': ['VMILimitTests.test_self_test_disclosure_has_an_outcome_for_true_false_and_not_recorded@tests/test_vmi_evaluator.py'],
     'VMI-012': ['VMIRequirementTests.test_a_joint_application_with_no_co_applicant_record_is_unable_to_determine@tests/test_vmi_evaluator.py'],
     'YBS-001': ['YBSSpecificationTests.test_a_person_who_is_not_a_producer_is_not_eligible@tests/test_ybs_evaluator.py'],
     'YBS-002': ['YBSCurrentEvidenceTests.test_owner_boundaries_inventory_and_specialist_review@tests/test_ybs_evaluator.py']}
    first_proofs = {'ATR-003': ['ClassificationTests.test_general_qm_with_a_paragraph_c_finding_is_a_potential_issue@tests/test_atr_evaluator.py'],
     'ATR-009': ['ClassificationTests.test_refinance_with_a_ten_percent_lower_payment_is_exempt_from_paragraph_c@tests/test_atr_evaluator.py'],
     'ATR-010': ['ClassificationTests.test_construction_phase_loan_with_the_permanent_phase_runs_the_duties@tests/test_atr_evaluator.py'],
     'ATR-021': ['AbilityTests.test_reviewed_record_is_a_third_party_record@tests/test_atr_evaluator.py'],
     'ATR-022': ['AbilityTests.test_records_that_the_text_counts_as_third_party_records@tests/test_atr_evaluator.py'],
     'AUDITOR-003': ['AuditorCoverageFactTests.test_the_dwelling_comparisons_have_their_own_rule_ids@tests/test_auditor_evaluator.py'],
     'AUDITOR-004': ['AuditorAuthorityTests.test_an_authority_id_that_the_pack_table_does_not_have@tests/test_auditor_evaluator.py'],
     'BRR-005': ['BRRTests.test_waiver_form@tests/test_brr_evaluator.py'],
     'BRR-011': ['BRRTests.test_crc_evaluation@tests/test_brr_evaluator.py'],
     'BRR-014': ['BRRTests.test_two_event_dates_with_one_flag_not_recorded@tests/test_brr_evaluator.py'],
     'CEV-006': ['AppraisalRequiredTests.test_a_date_with_no_threshold_record@tests/test_cev_evaluator.py'],
     'CEV-007': ['IndependenceTests.test_independence_is_unknown_when_it_is_not_known_that_it_applies@tests/test_cev_evaluator.py'],
     'CEV-010': ['AppraisalRequiredTests.test_a_statutorily_required_lien_is_not_an_abundance_of_caution@tests/test_cev_evaluator.py'],
     'CEV-011': ['AppraisalRequiredTests.test_a_lease_of_real_property_is_not_tested_against_the_loan_amount@tests/test_cev_evaluator.py'],
     'CEV-012': ['EachEvaluationTests.test_report_analysis@tests/test_cev_evaluator.py'],
     'CEV-013': ['PropertyKindTests.test_real_approaches@tests/test_cev_evaluator.py'],
     'CEV-015': ['CoverageTests.test_a_recorded_failure_with_coverage_not_determined_is_a_potential_issue@tests/test_cev_evaluator.py'],
     'CEV-016': ['AppraisalRequiredTests.test_the_business_loan_exception_ends_above_1000000@tests/test_cev_evaluator.py'],
     'CEV-017': ['EachEvaluationTests.test_qualified@tests/test_cev_evaluator.py'],
     'CEV-018': ['CEVCurrentThresholdTests.test_unidentified_evaluation_kind_does_not_satisfy_licensed_rule@tests/test_cev_evaluator.py'],
     'ECOA-003': ['ECOASpecificationTests.test_recipient_rule_runs_for_each_notification_of_action_taken@tests/test_ecoa_evaluator.py'],
     'ECOA-004': ['ECOAProcessRuleTests.test_spousal_signature_state_law_exception_and_additional_party_probe_p6b@tests/test_ecoa_evaluator.py'],
     'ECOA-005': ['ECOAProcessRuleTests.test_spousal_signature_state_law_exception_and_additional_party_probe_p6b@tests/test_ecoa_evaluator.py'],
     'ECOA-006': ['ECOASpecificationTests.test_withdrawn_approval_message_says_that_the_applicant_did_not_inquire@tests/test_ecoa_evaluator.py'],
     'ECOA-018': ['ECOASpecificationTests.test_p4_denial_with_no_completed_application_date_has_two_last_days@tests/test_ecoa_evaluator.py'],
     'ECOA-020': ['ECOASpecificationTests.test_p19_joint_application_not_recorded@tests/test_ecoa_evaluator.py'],
     'ECOA-021': ['ECOAProcessRuleTests.test_age_and_public_assistance_use@tests/test_ecoa_evaluator.py'],
     'ECOA-024': ['ECOASpecificationTests.test_s1_recorded_notice_failure_with_coverage_not_determined_is_a_potential_issue@tests/test_ecoa_evaluator.py'],
     'ECOA-025': ['ECOASpecificationTests.test_closed_incomplete_message_does_not_cite_a_definition@tests/test_ecoa_evaluator.py'],
     'ELIG-005': ['ProductionPurposeTests.test_nonfarm_purpose_preferred_part_time_farmer@tests/test_elig_evaluator.py'],
     'ELIG-010': ['CoverageTests.test_a_similar_entity_participation_gives_no_other_rule@tests/test_elig_evaluator.py'],
     'ELIG-011': ['ProcessingEligibilityTests.test_facts_of_path_four_that_conflict@tests/test_elig_evaluator.py'],
     'ELIG-013': ['ProcessingFileTests.test_no_failure_before_the_loan_is_made@tests/test_elig_evaluator.py'],
     'ELIG-015': ['ProcessingBasisTests.test_a_farmer_that_finances_a_processing_plant_is_not_compliant@tests/test_elig_evaluator.py'],
     'ESIGN-006': ['AccessTests.test_equal_forms_without_an_access_result_are_unable@tests/test_esign_evaluator.py'],
     'ESIGN-007': ['ConsentTests.test_each_required_record_was_also_given_on_paper@tests/test_esign_evaluator.py'],
     'ESIGN-011': ['ConsentTests.test_an_exempt_record_before_consent_does_not_fail@tests/test_esign_evaluator.py'],
     'ESIGN-014': ['RetainableTests.test_a_record_that_is_not_retainable_needs_review@tests/test_esign_evaluator.py'],
     'ESIGN-016': ['ResultTests.test_a_failure_with_unknown_coverage_is_a_potential_issue@tests/test_esign_evaluator.py'],
     'FCRA-012': ['DisclosureTests.test_timing_open_end@tests/test_fcra_evaluator.py'],
     'FZD-002': ['FZDInsuranceTests.test_private_and_mutual_aid_policies_need_their_conditions@tests/test_fzd_evaluator.py'],
     'FZD-009': ['FZDApplicabilityTests.test_deficient_determination_makes_the_sfha_status_unreliable@tests/test_fzd_evaluator.py'],
     'FZD-013': ['FZDNoticeEscrowAndMonitoringTests.test_unrecorded_escrow_exception_fact_is_not_a_failure@tests/test_fzd_evaluator.py'],
     'FZD-014': ['FZDNoticeEscrowAndMonitoringTests.test_transaction_before_the_pack_start_is_not_judged@tests/test_fzd_evaluator.py'],
     'FZD-017': ['FZDCurrentExceptionTests.test_current_seller_assurance_requires_matching_dated_sale_or_lease@tests/test_fzd_evaluator.py'],
     'FZD-018': ['FZDNoticeEscrowAndMonitoringTests.test_notice_of_the_servicer_to_fema@tests/test_fzd_evaluator.py'],
     'FZD-019': ['FZDNoticeEscrowAndMonitoringTests.test_own_servicer_with_an_nfip_policy_is_the_notice_to_fema@tests/test_fzd_evaluator.py']}
    response_proof = {"ECOA-008": "ECOAReasonRevenueEvidenceProof.test_actual_branches_and_independent_threshold_mutations@tests/test_rdd_duty_evidence.py"}
    more_policy_proofs = {'ATR-012': 'D17ContinuityTests.test_each_foundation_policy_mutation_holds@tests/test_rdd_mortgage_current_settings.py',
     'ATR-017': 'NoticeExactKeys.test_d21_exact_mutations@tests/test_rdd_coverage.py',
     'ATR-019': 'D17ContinuityTests.test_each_foundation_policy_mutation_holds@tests/test_rdd_mortgage_current_settings.py',
     'ATR-020': 'D17ContinuityTests.test_each_foundation_policy_mutation_holds@tests/test_rdd_mortgage_current_settings.py',
     'ATR-023': 'D17ContinuityTests.test_each_foundation_policy_mutation_holds@tests/test_rdd_mortgage_current_settings.py',
     'AUDITOR-011': 'WithdrawalTransitionTests.test_changed_missing_ambiguous_and_source_mismatch@tests/test_esign_current_transition.py',
     'AUDITOR-012': 'NoticeExactKeys.test_d23_exact_mutations@tests/test_rdd_coverage.py',
     'ECOA-001': 'NoticeExactKeys.test_d03_exact_mutations@tests/test_rdd_coverage.py',
     'ECOA-014': 'NoticeExactKeys.test_d03_exact_mutations@tests/test_rdd_coverage.py',
     'ECOA-016': 'NoticeExactKeys.test_d03_exact_mutations@tests/test_rdd_coverage.py',
     'ECOA-017': 'NoticeExactKeys.test_d23_exact_mutations@tests/test_rdd_coverage.py',
     'ECOA-019': 'NoticeExactKeys.test_d03_exact_mutations@tests/test_rdd_coverage.py',
     'ESIGN-003': 'WithdrawalTransitionTests.test_changed_missing_ambiguous_and_source_mismatch@tests/test_esign_current_transition.py',
     'ESIGN-004': 'WithdrawalTransitionTests.test_changed_missing_ambiguous_and_source_mismatch@tests/test_esign_current_transition.py',
     'FZD-001': 'FloodPolicyBindingProof.test_d12_policy_and_property_evidence_holds@tests/test_rdd_duty_evidence.py',
     'FZD-007': 'FloodPolicyBindingProof.test_d12_policy_and_property_evidence_holds@tests/test_rdd_duty_evidence.py',
     'FZD-008': 'FloodPolicyBindingProof.test_outside_servicer_selected_policy_and_attested_order@tests/test_rdd_duty_evidence.py',
     'FZD-015': 'FloodPolicyBindingProof.test_outside_servicer_selected_policy_and_attested_order@tests/test_rdd_duty_evidence.py',
     'HMDA-009': 'D13QuarterlyBindingTests.test_quarterly_annual_policy_and_timing_holds@tests/test_rdd_duty_evidence.py',
     'HMDA-014': 'NoticeExactKeys.test_d23_exact_mutations@tests/test_rdd_coverage.py',
     'LLIM-005': 'D16D18PolicyBindingProof.test_d16_selected_policies_and_matched_evidence@tests/test_rdd_duty_evidence.py',
     'MLA-005': 'NoticeExactKeys.test_d24_exact_mutations@tests/test_rdd_coverage.py',
     'MLA-016': 'NoticeExactKeys.test_d24_exact_mutations@tests/test_rdd_coverage.py',
     'VMI-005': 'NoticeExactKeys.test_d23_exact_mutations@tests/test_rdd_coverage.py',
     'VMI-008': 'NoticeExactKeys.test_d23_exact_mutations@tests/test_rdd_coverage.py',
     'VMI-013': 'NoticeExactKeys.test_d23_exact_mutations@tests/test_rdd_coverage.py'}
    trailing_proofs = {'ATR-002': ['ATRContinuityTests.test_2027_published_qm_tier_and_cent_boundary@tests/test_atr_evaluator.py'],
     'ATR-011': ['ApplicabilityTests.test_repayment@tests/test_atr_evaluator.py'],
     'ATR-024': ['QualifiedMortgageTests.test_pace@tests/test_atr_evaluator.py'],
     'ATR-025': ['AbilityTests.test_payment_balloon@tests/test_atr_evaluator.py'],
     'ATR-027': ['AbilityTests.test_simultaneous@tests/test_atr_evaluator.py'],
     'BRR-009': ['BRRTests.test_crc_copies@tests/test_brr_evaluator.py'],
     'ELIG-016': ['ProductionPurposeTests.test_total_agricultural@tests/test_elig_evaluator.py'],
     'ESIGN-001': ['CoverageTests.test_a_business_purpose_is_not_covered@tests/test_esign_evaluator.py'],
     'ESIGN-005': ['HardwareStatementTests.test_not_satisfied@tests/test_esign_evaluator.py'],
     'ESIGN-008': ['WithdrawalTests.test_satisfied@tests/test_esign_evaluator.py'],
     'ESIGN-010': ['ChangeTests.test_confirmation_before_the_revised_statement_fails@tests/test_esign_evaluator.py'],
     'ESIGN-013': ['ConsumerTests.test_one_of_two_consumers_without_consent_fails@tests/test_esign_evaluator.py'],
     'ESIGN-015': ['StatementTests.test_content_flags@tests/test_esign_evaluator.py'],
     'FCRA-009': ['ThirdPartyTests.test_notice@tests/test_fcra_evaluator.py'],
     'LLIM-001': ['TransitionCommitmentTests.test_an_advance_within_the_legal_commitment_requires_review@tests/test_llim_evaluator.py'],
     'LLIM-002': ['MergerAdvanceTests.test_an_extension_ending_after_the_anniversary_does_not_qualify@tests/test_llim_evaluator.py']}
    rollover_proof = {"MLA-006": "MLARolloverAndPreemptionTest.test_rollover_requires_matched_covered_credit@tests/test_mla_evaluator.py"}
    territory_proofs = {'ELIG-009': ['ServiceTests.test_limit@tests/test_elig_evaluator.py',
                  'RuralHomeTests.test_price@tests/test_elig_evaluator.py'],
     'TERR-009': ['D05PolicyTests.test_written_notice_and_affirmative_concurrence@tests/test_terr_current_reader.py'],
     'TERR-013': ['OutsideConcurrenceTests.test_the_headquarters_has_no_effect@tests/test_terr_evaluator.py']}
    waiver_proof = {"BRR-018": "BRRTests.test_waiver_permitted@tests/test_brr_evaluator.py"}
    citation_proof = {"FZD-003": "FZDCitationScope.test_distinct_flood_citation_annotations@tests/test_rdd_issues.py"}
    brr_scope_proofs = {'BRR-007': 'BRRTests.test_adverse_decision@tests/test_brr_evaluator.py', 'BRR-017': 'BRRTests.test_decision_recipient@tests/test_brr_evaluator.py'}
    audited_proofs = {'AUDITOR-002': ['D20SettingReaders.test_released_policy_and_date_boundary@tests/test_rdd_d20_setting_readers.py',
                     'D20SettingReaders.test_each_changed_missing_and_ambiguous_setting_holds@tests/test_rdd_d20_setting_readers.py'],
     'AUDITOR-006': ['D20SettingReaders.test_released_policy_and_date_boundary@tests/test_rdd_d20_setting_readers.py',
                     'D20SettingReaders.test_each_changed_missing_and_ambiguous_setting_holds@tests/test_rdd_d20_setting_readers.py'],
     'AUDITOR-007': ['D20SettingReaders.test_released_policy_and_date_boundary@tests/test_rdd_d20_setting_readers.py',
                     'D20SettingReaders.test_each_changed_missing_and_ambiguous_setting_holds@tests/test_rdd_d20_setting_readers.py'],
     'AUDITOR-008': ['D20SettingReaders.test_released_policy_and_date_boundary@tests/test_rdd_d20_setting_readers.py',
                     'D20SettingReaders.test_each_changed_missing_and_ambiguous_setting_holds@tests/test_rdd_d20_setting_readers.py'],
     'AUDITOR-009': ['D20SettingReaders.test_released_policy_and_date_boundary@tests/test_rdd_d20_setting_readers.py',
                     'D20SettingReaders.test_each_changed_missing_and_ambiguous_setting_holds@tests/test_rdd_d20_setting_readers.py'],
     'AUDITOR-010': ['D20SettingReaders.test_released_policy_and_date_boundary@tests/test_rdd_d20_setting_readers.py',
                     'D20SettingReaders.test_each_changed_missing_and_ambiguous_setting_holds@tests/test_rdd_d20_setting_readers.py'],
     'AUDITOR-013': ['D20SettingReaders.test_released_policy_and_date_boundary@tests/test_rdd_d20_setting_readers.py',
                     'D20SettingReaders.test_each_changed_missing_and_ambiguous_setting_holds@tests/test_rdd_d20_setting_readers.py'],
     'BRR-002': ['OlderSettingPositiveProof.test_d02_courtesy_recorded_and_policy_holds@tests/test_rdd_coverage.py',
                 'D02NoticePolicyBindingProof.test_formal_courtesy_scope_and_policy_fail_closed@tests/test_rdd_duty_evidence.py'],
     'BRR-003': ['OlderSettingPositiveProof.test_d02_courtesy_recorded_and_policy_holds@tests/test_rdd_coverage.py',
                 'D02NoticePolicyBindingProof.test_formal_courtesy_scope_and_policy_fail_closed@tests/test_rdd_duty_evidence.py'],
     'BRR-004': ['OlderSettingPositiveProof.test_d02_courtesy_recorded_and_policy_holds@tests/test_rdd_coverage.py',
                 'D02NoticePolicyBindingProof.test_formal_courtesy_scope_and_policy_fail_closed@tests/test_rdd_duty_evidence.py'],
     'BRR-006': ['PromptPolicyTests.test_released_15_30_and_same_day_boundaries@tests/test_ecoa_prompt_policy.py',
                 'PromptPolicyTests.test_changed_outer_limit_changes_observed_dispatch_result@tests/test_ecoa_prompt_policy.py',
                 'PromptPolicyTests.test_each_changed_policy_and_missing_or_ambiguous_rows@tests/test_ecoa_prompt_policy.py'],
     'BRR-010': ['D22SettingsTests.test_each_selected_setting_changed_missing_or_ambiguous_holds@tests/test_rdd_d22_setting_readers.py',
                 'D22SettingsTests.test_prior_and_new_are_separate_even_when_purchase_is_zero@tests/test_rdd_d22_setting_readers.py',
                 'D22SettingsTests.test_exact_cents_and_allocation@tests/test_rdd_d22_setting_readers.py',
                 'D22SettingsTests.test_preissue_order_and_matching_evidence@tests/test_rdd_d22_setting_readers.py'],
     'BRR-013': ['D22SettingsTests.test_each_selected_setting_changed_missing_or_ambiguous_holds@tests/test_rdd_d22_setting_readers.py',
                 'D22SettingsTests.test_prior_and_new_are_separate_even_when_purchase_is_zero@tests/test_rdd_d22_setting_readers.py',
                 'D22SettingsTests.test_exact_cents_and_allocation@tests/test_rdd_d22_setting_readers.py',
                 'D22SettingsTests.test_preissue_order_and_matching_evidence@tests/test_rdd_d22_setting_readers.py'],
     'BRR-016': ['BRRTests.test_decision_notice@tests/test_brr_evaluator.py',
                 'BRRTests.test_crc_decision@tests/test_brr_evaluator.py',
                 'BRRTests.test_crc_evaluation@tests/test_brr_evaluator.py'],
     'CEV-001': ['D08SuccessorReaderTests.test_each_selected_policy_changed_missing_ambiguous_and_inactive_holds@tests/test_rdd_d08_successor_readers.py',
                 'D08SuccessorReaderTests.test_assigned_issuer_and_independence_are_attested_only@tests/test_rdd_d08_successor_readers.py',
                 'D08SuccessorReaderTests.test_successor_lineage_and_retention_are_attested_not_reopening@tests/test_rdd_d08_successor_readers.py'],
     'CEV-009': ['D08SuccessorReaderTests.test_each_selected_policy_changed_missing_ambiguous_and_inactive_holds@tests/test_rdd_d08_successor_readers.py',
                 'D08SuccessorReaderTests.test_assigned_issuer_and_independence_are_attested_only@tests/test_rdd_d08_successor_readers.py',
                 'D08SuccessorReaderTests.test_successor_lineage_and_retention_are_attested_not_reopening@tests/test_rdd_d08_successor_readers.py'],
     'CEV-014': ['D08SuccessorReaderTests.test_each_selected_policy_changed_missing_ambiguous_and_inactive_holds@tests/test_rdd_d08_successor_readers.py',
                 'D08SuccessorReaderTests.test_assigned_issuer_and_independence_are_attested_only@tests/test_rdd_d08_successor_readers.py',
                 'D08SuccessorReaderTests.test_successor_lineage_and_retention_are_attested_not_reopening@tests/test_rdd_d08_successor_readers.py'],
     'ECOA-015': ['PromptPolicyTests.test_released_15_30_and_same_day_boundaries@tests/test_ecoa_prompt_policy.py',
                  'PromptPolicyTests.test_changed_outer_limit_changes_observed_dispatch_result@tests/test_ecoa_prompt_policy.py',
                  'PromptPolicyTests.test_each_changed_policy_and_missing_or_ambiguous_rows@tests/test_ecoa_prompt_policy.py'],
     'ECOA-022': ['ECOASpecificationTests.test_recipient_rule_runs_for_each_notification_of_action_taken@tests/test_ecoa_evaluator.py'],
     'FZD-012': ['FZDNoticeEscrowAndMonitoringTests.test_seller_assurance_replaces_only_the_borrower_notice@tests/test_fzd_evaluator.py'],
     'HMDA-010': ['HMDAULITests.test_invalid_ulis@tests/test_hmda_evaluator.py'],
     'HPML-005': ['HPMLObligationTests.test_missing_escrow_is_non_compliant@tests/test_hpml_evaluator.py'],
     'HPML-007': ['HPMLCopyTests.test_actual_receipt_date_is_the_delivery_date@tests/test_hpml_evaluator.py'],
     'RESPA-006': ['MonthlyPaymentTests.test_outcomes@tests/test_respa_evaluator.py'],
     'YBS-011': ['D20SettingReaders.test_released_policy_and_date_boundary@tests/test_rdd_d20_setting_readers.py',
                 'D20SettingReaders.test_each_changed_missing_and_ambiguous_setting_holds@tests/test_rdd_d20_setting_readers.py'],
     'YBS-012': ['D20SettingReaders.test_released_policy_and_date_boundary@tests/test_rdd_d20_setting_readers.py',
                 'D20SettingReaders.test_each_changed_missing_and_ambiguous_setting_holds@tests/test_rdd_d20_setting_readers.py'],
     'YBS-014': ['YBSCatalogTests.test_the_regime_meets_the_second_narrative_contract@tests/test_ybs_evaluator.py']}
    respa_scope_proof = {"RESPA-004": "RESPAContinuityTest.test_federal_connection_business_and_vacant_land_scope@tests/test_respa_evaluator.py"}
    targeted_proofs = {'ATR-014': 'PrepaymentTests.test_permitted@tests/test_atr_evaluator.py',
     'LLIM-006': 'AbundanceOfCautionTests.test_a_non_guarantee_or_an_unrecorded_kind_keeps_the_liability@tests/test_llim_evaluator.py'}
    promoted_policies = {'ATR-017',
     'ATR-018',
     'AUDITOR-002',
     'AUDITOR-006',
     'AUDITOR-007',
     'AUDITOR-008',
     'AUDITOR-009',
     'AUDITOR-010',
     'AUDITOR-013',
     'BRR-002',
     'BRR-003',
     'BRR-004',
     'BRR-010',
     'BRR-013',
     'CEV-001',
     'CEV-009',
     'CEV-014',
     'ECOA-015',
     'ELIG-004',
     'ELIG-006',
     'YBS-011',
     'YBS-012'}
    servicing_proof = {"FZD-010": "FZDNoticeEscrowAndMonitoringTests.test_force_placement_after_a_lapse@tests/test_fzd_evaluator.py"}
    auditor_scope_proof = {"AUDITOR-014": "FZDCitationScope.test_auditor_excluded_comparisons@tests/test_rdd_issues.py"}
    audited_authority_proofs = {'BRR-021': ['BRRTests.test_a_date_before_the_pack_window_gives_no_pass_for_a_day_count@tests/test_brr_evaluator.py',
                 'BRRTests.test_the_edge_of_the_pack_window@tests/test_brr_evaluator.py'],
     'ESIGN-002': ['CoverageTests.test_applies@tests/test_esign_evaluator.py',
                   'CoverageTests.test_does_not_apply@tests/test_esign_evaluator.py'],
     'FCRA-001': ['CoverageTests.test_adverse_action@tests/test_fcra_evaluator.py',
                  'CoverageTests.test_risk_pricing@tests/test_fcra_evaluator.py'],
     'HMDA-003': ['HMDACoverageTests.test_agricultural_and_business_purpose_exclusions@tests/test_hmda_evaluator.py'],
     'HMDA-004': ['HMDACoverageTests.test_each_excluded_transaction@tests/test_hmda_evaluator.py',
                  'HMDAAuditGapTests.test_the_missing_temporary_financing_fact_cites_no_paragraph_without_an_authority@tests/test_hmda_evaluator.py'],
     'HMDA-012': ['CurrentHMDAEvidenceTests.test_fig_year_digest_and_changed_limit@tests/test_hmda_evaluator.py'],
     'HMDA-013': ['HMDAAllThirtyEightItemsTests.test_purchased_loan_items@tests/test_hmda_evaluator.py'],
     'VMI-009': ['VMILimitTests.test_another_permission_needs_a_reviewer@tests/test_vmi_evaluator.py'],
     'VMI-011': ['VMIItemTests.test_declined_ethnicity_race_sex_need_observation_or_surname@tests/test_vmi_evaluator.py']}
    promoted_policies |= {'ECOA-019', 'MLA-016', 'HMDA-009', 'FZD-015', 'FZD-008', 'LLIM-005', 'ECOA-017', 'ECOA-014', 'ECOA-001', 'ATR-019', 'ECOA-016', 'MLA-005', 'ESIGN-004', 'ESIGN-003', 'VMI-008', 'ATR-023', 'ATR-020', 'FZD-007', 'VMI-013', 'VMI-005', 'FZD-001', 'ATR-012'}
    last_scope_proofs = {'AUDITOR-005': 'BodyTests.test_the_standard_blocks_are_true_for_the_auditor_and_for_an_authority_with_no_quote@tests/test_builder_contract.py',
     'ECOA-009': 'ECOASpecificationTests.test_p4_denial_with_no_completed_application_date_has_two_last_days@tests/test_ecoa_evaluator.py',
     'FZD-020': 'FZDCitationScope.test_fzd_servicer_s1_recorded_and_missing@tests/test_rdd_issues.py'}
    promoted_policies |= {'HMDA-005', 'HMDA-001', 'TERR-012', 'LLIM-004'}
    private_scope_proofs = {'FZD-004': 'FZDInsuranceTests.test_private_and_mutual_aid_policies_need_their_conditions@tests/test_fzd_evaluator.py',
     'MLA-013': 'MLARolloverAndPreemptionTest.test_preemption_keeps_missing_state_law_open@tests/test_mla_evaluator.py'}
    final_proofs = {'TRID-006': 'TRIDTimingTests.test_saturday_holiday_and_its_observed_friday_for_the_specific_business_days@tests/test_trid_evaluator.py',
     'TRID-021': 'TRIDSpecificationTests.test_timeshare_drops_only_the_seven_day_rule@tests/test_trid_evaluator.py',
     'VMI-014': 'VMIItemTests.test_any_item_not_requested_is_a_deficiency@tests/test_vmi_evaluator.py'}
    eight_scope_proofs = {'BRR-008': ['BRRContinuityTests.test_crc_is_per_borrower_and_uses_pack_limit@tests/test_brr_evaluator.py'],
     'MLA-013': ['MLARolloverAndPreemptionTest.test_preemption_keeps_missing_state_law_open@tests/test_mla_evaluator.py'],
     'MLA-015': ['CoverageTests.test_exception@tests/test_mla_evaluator.py',
                 'DisclosureTests.test_timing_oral_in_person@tests/test_mla_evaluator.py',
                 'DisclosureTests.test_timing_regulation_z_later_time@tests/test_mla_evaluator.py',
                 'DisclosureTests.test_toll_free_number@tests/test_mla_evaluator.py',
                 'ProhibitionTests.test_terms@tests/test_mla_evaluator.py',
                 'ProhibitionTests.test_account_access@tests/test_mla_evaluator.py',
                 'ProhibitionTests.test_vehicle_title@tests/test_mla_evaluator.py'],
     'MLA-021': ['StatusTests.test_safe_harbor@tests/test_mla_evaluator.py',
                 'ProhibitionTests.test_allotment@tests/test_mla_evaluator.py',
                 'DisclosureTests.test_mapr_statement_and_payment_obligation@tests/test_mla_evaluator.py']}
    last_native_proofs = {'ATR-004': 'AbilityTests.test_dti@tests/test_atr_evaluator.py',
     'ATR-005': 'QualifiedMortgageTests.test_payments@tests/test_atr_evaluator.py',
     'ELIG-003': 'BorrowerTests.test_farmer@tests/test_elig_evaluator.py',
     'ELIG-014': 'CurrentD15Tests.test_processing_boundary_on_the_sealed_snapshot@tests/test_elig_evaluator.py',
     'RESPA-005': 'DisclosureTimingTests.test_telephone_referral@tests/test_respa_evaluator.py',
     'RESPA-013': 'RequiredUseTests.test_conflicting_facts_need_review@tests/test_respa_evaluator.py'}
    respa_program_proof = {"RESPA-007": "RESPACurrentEvidenceTests.test_referral_and_service_are_distinct@tests/test_respa_evaluator.py"}
    exact_setting_proofs = {'ESIGN-009': ['FreshEventSelectionTests.test_fresh_consent_event_selects_half_open_date_row@tests/test_rdd_d04_fresh_event_setting.py',
                   'FreshEventSelectionTests.test_scoped_affirmative_new_record_and_order_are_required@tests/test_rdd_d04_fresh_event_setting.py'],
     'FCRA-010': ['D18SettingsTests.test_each_selected_setting_changed_missing_or_ambiguous_holds@tests/test_rdd_d18_setting_readers.py',
                  'D18SettingsTests.test_actual_presumed_and_unrecorded_receipts_remain_distinct@tests/test_rdd_d18_setting_readers.py'],
     'HMDA-007': ['D13SettingReaderTests.test_each_policy_changed_missing_ambiguous_and_inactive_holds@tests/test_rdd_d13_setting_readers.py',
                  'D13SettingReaderTests.test_no_exemption_claim_and_draft_are_attested_not_entitlement@tests/test_rdd_d13_setting_readers.py'],
     'HMDA-008': ['D13SettingReaderTests.test_each_policy_changed_missing_ambiguous_and_inactive_holds@tests/test_rdd_d13_setting_readers.py',
                  'D13SettingReaderTests.test_no_exemption_claim_and_draft_are_attested_not_entitlement@tests/test_rdd_d13_setting_readers.py'],
     'HVCRE-009': ['AdoptionTests.test_active_origination_and_historical_hold@tests/test_rdd_d25_adoption.py',
                   'AdoptionTests.test_changed_missing_duplicate_and_native_cutoff@tests/test_rdd_d25_adoption.py'],
     'TERR-003': ['D05SettingsTests.test_each_selected_setting_changed_missing_or_ambiguous_holds@tests/test_rdd_d05_setting_readers.py',
                  'D05SettingsTests.test_dated_charter_and_search_scope@tests/test_rdd_d05_setting_readers.py',
                  'D05SettingsTests.test_each_peer_action_and_silence@tests/test_rdd_d05_setting_readers.py'],
     'TERR-004': ['D05SettingsTests.test_each_selected_setting_changed_missing_or_ambiguous_holds@tests/test_rdd_d05_setting_readers.py',
                  'D05SettingsTests.test_dated_charter_and_search_scope@tests/test_rdd_d05_setting_readers.py',
                  'D05SettingsTests.test_each_peer_action_and_silence@tests/test_rdd_d05_setting_readers.py'],
     'TERR-008': ['D05SettingsTests.test_each_selected_setting_changed_missing_or_ambiguous_holds@tests/test_rdd_d05_setting_readers.py',
                  'D05SettingsTests.test_dated_charter_and_search_scope@tests/test_rdd_d05_setting_readers.py',
                  'D05SettingsTests.test_each_peer_action_and_silence@tests/test_rdd_d05_setting_readers.py'],
     'TERR-010': ['D05SettingsTests.test_each_selected_setting_changed_missing_or_ambiguous_holds@tests/test_rdd_d05_setting_readers.py',
                  'D05SettingsTests.test_dated_charter_and_search_scope@tests/test_rdd_d05_setting_readers.py',
                  'D05SettingsTests.test_each_peer_action_and_silence@tests/test_rdd_d05_setting_readers.py'],
     'TERR-014': ['D05SettingsTests.test_each_selected_setting_changed_missing_or_ambiguous_holds@tests/test_rdd_d05_setting_readers.py',
                  'D05SettingsTests.test_dated_charter_and_search_scope@tests/test_rdd_d05_setting_readers.py',
                  'D05SettingsTests.test_each_peer_action_and_silence@tests/test_rdd_d05_setting_readers.py'],
     'TRID-014': ['CreditorDayTests.test_weekday_weekend_and_attested_closure@tests/test_timing_current_reader.py',
                  'CreditorDayTests.test_changed_missing_and_ambiguous_setting_holds@tests/test_timing_current_reader.py'],
     'YBS-003': ['YbsSettingReaders.test_released_settings_produce_native_result@tests/test_rdd_ybs_setting_readers.py',
                 'YbsSettingReaders.test_each_changed_missing_and_ambiguous_setting_is_rejected@tests/test_rdd_ybs_setting_readers.py'],
     'YBS-004': ['YbsSettingReaders.test_released_settings_produce_native_result@tests/test_rdd_ybs_setting_readers.py',
                 'YbsSettingReaders.test_each_changed_missing_and_ambiguous_setting_is_rejected@tests/test_rdd_ybs_setting_readers.py'],
     'YBS-005': ['YbsSettingReaders.test_released_settings_produce_native_result@tests/test_rdd_ybs_setting_readers.py',
                 'YbsSettingReaders.test_each_changed_missing_and_ambiguous_setting_is_rejected@tests/test_rdd_ybs_setting_readers.py'],
     'YBS-006': ['YbsSettingReaders.test_released_settings_produce_native_result@tests/test_rdd_ybs_setting_readers.py',
                 'YbsSettingReaders.test_each_changed_missing_and_ambiguous_setting_is_rejected@tests/test_rdd_ybs_setting_readers.py'],
     'YBS-009': ['YbsSettingReaders.test_released_settings_produce_native_result@tests/test_rdd_ybs_setting_readers.py',
                 'YbsSettingReaders.test_each_changed_missing_and_ambiguous_setting_is_rejected@tests/test_rdd_ybs_setting_readers.py'],
     'YBS-010': ['YbsSettingReaders.test_released_settings_produce_native_result@tests/test_rdd_ybs_setting_readers.py',
                 'YbsSettingReaders.test_each_changed_missing_and_ambiguous_setting_is_rejected@tests/test_rdd_ybs_setting_readers.py']}
    promoted_policies |= set(exact_setting_proofs)
    other_needs_proofs = ['CurrentD15Tests.test_part_time_and_other_needs_evidence@tests/test_elig_evaluator.py',
     'EligDatedPolicyTests.test_missing_and_mutated_values_hold@tests/test_rdd_farm_current_settings.py']
    promoted_policies.add("ELIG-012")
    brr_d01_proofs = ['BRRTests.test_current_policy_changes_use_release_value@tests/test_brr_evaluator.py',
     'BRRTests.test_current_outer_control_and_actual_committee_event@tests/test_brr_evaluator.py']
    promoted_policies.add("BRR-006")
    remaining_setting_proofs = {'AUDITOR-012': ['D23SelectionTests.test_each_policy_mutation_and_missing_window_holds@tests/test_rdd_notice_current_settings.py'],
     'FCRA-005': ['FCRAOtherSelectionTests.test_proxy_and_tier_mutation_and_missing_selection@tests/test_rdd_notice_current_settings.py',
                  'D16D18PolicyBindingProof.test_d18_selected_policies_and_explicit_matched_route@tests/test_rdd_duty_evidence.py'],
     'FCRA-011': ['FCRAOtherSelectionTests.test_proxy_and_tier_mutation_and_missing_selection@tests/test_rdd_notice_current_settings.py',
                  'D16D18PolicyBindingProof.test_d18_selected_policies_and_explicit_matched_route@tests/test_rdd_duty_evidence.py'],
     'HMDA-014': ['D23SelectionTests.test_each_policy_mutation_and_missing_window_holds@tests/test_rdd_notice_current_settings.py'],
     'HPML-001': ['HPMLPolicyTests.test_current_policy_facts_are_committed_and_hold_independently@tests/test_rdd_mortgage_current_settings.py',
                  'HPMLPolicyTests.test_policy_clocks_are_transaction_dates_not_review_date@tests/test_rdd_mortgage_current_settings.py',
                  'HPMLPolicyTests.test_conflicting_limit_does_not_support_policy@tests/test_rdd_mortgage_current_settings.py'],
     'HPML-002': ['HPMLPolicyTests.test_current_policy_facts_are_committed_and_hold_independently@tests/test_rdd_mortgage_current_settings.py',
                  'HPMLPolicyTests.test_policy_clocks_are_transaction_dates_not_review_date@tests/test_rdd_mortgage_current_settings.py',
                  'HPMLPolicyTests.test_conflicting_limit_does_not_support_policy@tests/test_rdd_mortgage_current_settings.py'],
     'HPML-003': ['HPMLPolicyTests.test_current_policy_facts_are_committed_and_hold_independently@tests/test_rdd_mortgage_current_settings.py',
                  'HPMLPolicyTests.test_policy_clocks_are_transaction_dates_not_review_date@tests/test_rdd_mortgage_current_settings.py',
                  'HPMLPolicyTests.test_conflicting_limit_does_not_support_policy@tests/test_rdd_mortgage_current_settings.py'],
     'HPML-004': ['HPMLPolicyTests.test_current_policy_facts_are_committed_and_hold_independently@tests/test_rdd_mortgage_current_settings.py',
                  'HPMLPolicyTests.test_policy_clocks_are_transaction_dates_not_review_date@tests/test_rdd_mortgage_current_settings.py',
                  'HPMLPolicyTests.test_conflicting_limit_does_not_support_policy@tests/test_rdd_mortgage_current_settings.py'],
     'TRID-020': ['FreshEventSelectionTests.test_fresh_consent_event_selects_half_open_date_row@tests/test_rdd_d04_fresh_event_setting.py',
                  'FreshEventSelectionTests.test_scoped_affirmative_new_record_and_order_are_required@tests/test_rdd_d04_fresh_event_setting.py']}
    promoted_policies |= {"HPML-003", "FCRA-005", "FCRA-011"}
    hpml_exception_proofs = ['HPMLBoundaryTests.test_rdd_current_appraisal_and_escrow_use_separate_evidence@tests/test_hpml_evaluator.py',
     'HPMLPolicyTests.test_current_policy_facts_are_committed_and_hold_independently@tests/test_rdd_mortgage_current_settings.py']
    cross_domain_policy_proofs = {'AUDITOR-011': ['AuditorEsignTridTests.test_a_consent_on_or_before_the_first_electronic_delivery_is_satisfied@tests/test_auditor_evaluator.py',
                     'AuditorEsignTridTests.test_a_consent_that_was_not_given_is_not_satisfied@tests/test_auditor_evaluator.py',
                     'AuditorEsignRespaTests.test_consent_facts_that_agree_are_satisfied@tests/test_auditor_evaluator.py',
                     'AuditorEsignRespaTests.test_consent_facts_that_differ_are_not_satisfied@tests/test_auditor_evaluator.py',
                     'D04SettingsTests.test_each_selected_setting_changed_missing_or_ambiguous_holds@tests/test_rdd_d04_setting_readers.py',
                     'D04SettingsTests.test_withdrawal_suppression_from_receipt_and_recorded_send@tests/test_rdd_d04_setting_readers.py'],
     'AUDITOR-012': ['AuditorMaritalTests.test_facts_that_agree_are_satisfied@tests/test_auditor_evaluator.py',
                     'AuditorMaritalTests.test_a_community_property_fact_that_differs_is_not_satisfied@tests/test_auditor_evaluator.py',
                     'AuditorMaritalTests.test_a_credit_type_that_differs_is_not_satisfied@tests/test_auditor_evaluator.py',
                     'D23SelectionTests.test_each_policy_mutation_and_missing_window_holds@tests/test_rdd_notice_current_settings.py'],
     'TRID-020': ['TRIDContinuityTests.test_2027_receipt_presumption_and_actual_evidence@tests/test_trid_evaluator.py',
                  'AuditorEsignTridTests.test_a_consent_on_or_before_the_first_electronic_delivery_is_satisfied@tests/test_auditor_evaluator.py',
                  'AuditorEsignTridTests.test_a_consent_that_was_not_given_is_not_satisfied@tests/test_auditor_evaluator.py',
                  'FreshEventSelectionTests.test_fresh_consent_event_selects_half_open_date_row@tests/test_rdd_d04_fresh_event_setting.py']}
    promoted_policies |= set(cross_domain_policy_proofs)
    hpml_recorded_proofs = {'HPML-001': 'HPMLPolicyTests.test_held_march_apor_can_prove_recorded_product_and_date@tests/test_rdd_mortgage_current_settings.py', 'HPML-002': 'HPMLPolicyTests.test_county_source_requires_exact_released_official_record@tests/test_rdd_mortgage_current_settings.py'}
    promoted_policies |= set(hpml_recorded_proofs)
    for row in rows:
        if set(row) != baseline_fields | live_fields:
            raise ValueError("invalid live issue fields")
        if row["planned_route"] == "Authority" and row["live_disposition"] not in {"reconciled_authority", "deferred_legal_boundary"}:
            raise ValueError("authority issue lacks canonical disposition")
        if row["planned_route"] == "Decision" and row["live_disposition"] not in {"policy_implemented", "wire_scope_limit", "excluded_boundary_verified"}:
            raise ValueError("decision issue lacks canonical disposition")
        expected_disposition = ("trace_partial_verified" if row["id"] in {"AUDITOR-001", "FZD-003", "TRID-021"} else
                                "excluded_boundary_verified" if row["id"] == "HPML-004" else
                                "wire_scope_limit" if row["id"] == "HMDA-014" else
                                "reconciled_authority" if row["id"] in {"BRR-008", "BRR-018", "RESPA-004", "HMDA-013", "MLA-006", 'ATR-014', 'ESIGN-002', 'FCRA-001', 'HMDA-003', 'HMDA-004', 'TERR-013'} else
                                "wire_scope_limit" if row["id"] == "ELIG-007" else
                                "trace_reconciled" if row["id"] in los_traces else
                                "policy_implemented" if row["id"] in promoted_policies else
                                "excluded_boundary_verified" if row["id"] in {"ELIG-008", "TERR-016", "YBS-013", "RESPA-002"} else
                                "deferred_legal_boundary" if row["id"] in legal_boundaries else
                                "behavior_proved_residual" if row["id"] in proved or row["id"] in extra_proved or row["id"] in traced_proofs or row["id"] in response_proof or row["id"] in rollover_proof or row["id"] in territory_proofs or row["id"] in waiver_proof or row["id"] in citation_proof or row["id"] in brr_scope_proofs or row["id"] in respa_scope_proof or row["id"] in targeted_proofs or row["id"] in servicing_proof or row["id"] in auditor_scope_proof or row["id"] in audited_authority_proofs or row["id"] in last_scope_proofs or row["id"] in private_scope_proofs or row["id"] in final_proofs or row["id"] in eight_scope_proofs or row["id"] in last_native_proofs or row["id"] in respa_program_proof or ((row["id"] in more_proofs or row["id"] in first_proofs or row["id"] in trailing_proofs or row["id"] in audited_proofs) and row["planned_route"] != "Decision") else
                                "policy_bound_residual" if row["planned_route"] == "Decision" else "evidence_review_required")
        if (row["live_disposition"] != expected_disposition or not row["live_residual"].strip()
                or not row["live_next_proof"].strip()):
            raise ValueError("unsupported live issue disposition or missing residual")
        wire_ref = ("docs/rdd-evidence/issue-selected-case-boundaries-11a.json" if row["id"] in {"HPML-004", "HMDA-014"} else
                    "docs/rdd-evidence/issue-wire-scope-11a.json" if row["id"] in wire_scopes else "")
        if row["live_wire_scope"] != wire_ref:
            raise ValueError("wire scope evidence missing or unexpected")
        if row["planned_route"] == "Authority" and row["counsel_review_required_before_production"] != "true":
            raise ValueError("authority issue lacks counsel boundary")
        references = list(filter(None, row["live_evidence"].split(" | ")))
        if row["id"] in los_traces:
            if row["planned_route"] != "Trace" or references != ["docs/rdd-evidence/issue-los-traces-11a.json"]:
                raise ValueError("invalid LOS trace evidence")
            references = []
        if row["id"] in legal_boundaries:
            boundary = legal_boundaries[row["id"]]
            source, line = boundary["native_scope"].rsplit(":", 1)
            if (row["planned_route"] not in ("Authority", "Boundary") or row["counsel_review_required_before_production"] != "true" or "docs/rdd-evidence/issue-legal-boundaries-11a.json" not in references
                    or boundary["classification"] != "deferred_legal_boundary"
                    or boundary.get("counsel_review_required_before_production") is not True
                    or not boundary.get("authority") or not urlparse(boundary["authority_url"]).hostname.endswith(".gov")
                    or not line.isdigit() or not (root / source).is_file()
                    or not boundary.get("rationale") or not boundary.get("remaining_scope")):
                raise ValueError("invalid deferred legal boundary")
            references.remove("docs/rdd-evidence/issue-legal-boundaries-11a.json")
        if row["id"] in more_policy_proofs and more_policy_proofs[row["id"]] not in references:
            raise ValueError("policy issue lacks additional bounded behavior test")
        if row["id"] == "ATR-017" and not all(
                "ATRRecordTests." + method + "@tests/test_records_current_reader.py" in references for method in
                ("test_atr_attested_longest_floor_and_no_legal_or_purge_claim",
                 "test_atr_missing_mismatched_and_active_hold_never_schedule",
                 "test_atr_changed_or_missing_policy_and_class_anchor_hold")):
            raise ValueError("ATR retention policy lacks scoped behavior tests")
        if row["id"] in hpml_recorded_proofs and hpml_recorded_proofs[row["id"]] not in references:
            raise ValueError("HPML recorded source issue lacks scoped proof")
        if row["id"] == "HPML-003" and any(ref not in references for ref in hpml_exception_proofs):
            raise ValueError("HPML exception lacks scoped baseline and mutation proofs")
        if row["id"] == "BRR-006" and any(ref not in references for ref in brr_d01_proofs):
            raise ValueError("BRR D01 issue lacks scoped proofs")
        if row["id"] == "ELIG-012" and any(ref not in references for ref in other_needs_proofs):
            raise ValueError("other-needs policy lacks scoped proofs")
        if any(ref not in references for ref in cross_domain_policy_proofs.get(row["id"], [])):
            raise ValueError("cross-domain policy issue lacks distinct scoped proofs")
        if any(ref not in references for ref in remaining_setting_proofs.get(row["id"], [])):
            raise ValueError("remaining setting issue lacks scoped proofs")
        if any(ref not in references for ref in exact_setting_proofs.get(row["id"], [])):
            raise ValueError("policy issue lacks exact selected-setting proof")
        if row["id"] in {"HPML-004", "HMDA-014"} and "FZDCitationScope.test_hpml_insured_and_hmda_collection_case_boundaries@tests/test_rdd_issues.py" not in references:
            raise ValueError("selected-case boundary lacks scoped proof")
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
        if row["id"] in rollover_proof and rollover_proof[row["id"]] not in references:
            raise ValueError("rollover issue lacks scoped behavior proof")
        if row["id"] == "ECOA-008" and not all(
                "ECOAReasonResponseEvidenceTests." + method + "@tests/test_ecoa_current_reader.py" in references for method in
                ("test_response_and_written_confirmation_are_separate_from_request_window",
                 "test_response_identity_chronology_and_scope_fail_closed",
                 "test_snapshot_response_boundary_and_unverified_future_hold",
                 "test_confirmation_clock_uses_verified_receipt_snapshot")):
            raise ValueError("ECOA response issue lacks scoped evidence tests")
        if row["id"] in response_proof and response_proof[row["id"]] not in references:
            raise ValueError("reason request issue lacks bounded response proof")
        if any(ref not in references for ref in eight_scope_proofs.get(row["id"], [])):
            raise ValueError("issue lacks additional scoped authority proof")
        if row["id"] in last_native_proofs and last_native_proofs[row["id"]] not in references:
            raise ValueError("issue lacks scoped native proof")
        if row["id"] in respa_program_proof and respa_program_proof[row["id"]] not in references:
            raise ValueError("referral issue lacks scoped behavior proof")
        if row["id"] in final_proofs and final_proofs[row["id"]] not in references:
            raise ValueError("issue lacks final bounded proof")
        if row["id"] in private_scope_proofs and private_scope_proofs[row["id"]] not in references:
            raise ValueError("private insurance or preemption issue lacks scoped proof")
        if row["id"] in last_scope_proofs and last_scope_proofs[row["id"]] not in references:
            raise ValueError("issue lacks final scoped proof")
        if any(ref not in references for ref in audited_authority_proofs.get(row["id"], [])):
            raise ValueError("authority issue lacks scoped behavior proof")
        if row["id"] in auditor_scope_proof and auditor_scope_proof[row["id"]] not in references:
            raise ValueError("auditor issue lacks bounded scope proof")
        if row["id"] in servicing_proof and servicing_proof[row["id"]] not in references:
            raise ValueError("servicing issue lacks bounded behavior test")
        if row["id"] in targeted_proofs and targeted_proofs[row["id"]] not in references:
            raise ValueError("targeted issue lacks scoped behavior proof")
        if row["id"] in {"BRR-008", "BRR-018", "RESPA-004", "HMDA-013", "MLA-006", 'ATR-014', 'ESIGN-002', 'FCRA-001', 'HMDA-003', 'HMDA-004', 'TERR-013'}:
            artifact = "docs/rdd-evidence/issue-reconciled-authorities-11a.json"
            if artifact not in references:
                raise ValueError("reconciled authority lacks continuity evidence")
            references.remove(artifact)
            entry = reconciled.get(row["id"], {})
            if (not entry.get("scope") or entry.get("counsel_review_required_before_production") is not True
                    or not urlparse(entry.get("source_url", "")).hostname
                    or not urlparse(entry["source_url"]).hostname.endswith(".gov")):
                raise ValueError("reconciled authority lacks scoped government source")
            if "authority_id" in entry and not any(
                    item["source"]["id"] == entry["authority_id"] and item["sha256"] == entry.get("authority_sha256")
                    for item in authority_index):
                raise ValueError("reconciled authority differs from pinned source")
            if "continuity_key" in entry:
                overlay = json.loads((root / "docs/rdd-continuity-decisions.json").read_text())["entries"]
                matching = [candidate for candidate in overlay if candidate.get("key") == entry["continuity_key"]
                            and candidate.get("effective_start", "9999") <= "2027-03-03"
                            and (candidate.get("effective_end") == "ongoing" or candidate.get("effective_end", "") > "2027-03-03")]
                if len(matching) != 1:
                    raise ValueError("reconciled authority lacks its continuity selection")
            native_required = ("VacantLandTests.test_outcomes@tests/test_respa_evaluator.py" if row["id"] == "RESPA-004"
                        else "FZDCitationScope.test_hmda_supplied_amount_and_mla_recorded_rollover_scope@tests/test_rdd_issues.py"
                        if row["id"] in {"HMDA-013", "MLA-006"} else None)
            if native_required and native_required not in references:
                raise ValueError("reconciled authority lacks native behavior proof")
        if row["id"] in respa_scope_proof and respa_scope_proof[row["id"]] not in references:
            raise ValueError("RESPA issue lacks scoped behavior test")
        if row["id"] in brr_scope_proofs and brr_scope_proofs[row["id"]] not in references:
            raise ValueError("borrower rights issue lacks scoped proof")
        if row["id"] in citation_proof and citation_proof[row["id"]] not in references:
            raise ValueError("flood citation issue lacks scoped proof")
        if row["id"] in waiver_proof and waiver_proof[row["id"]] not in references:
            raise ValueError("waiver issue lacks scoped behavior proof")
        if any(ref not in references for ref in territory_proofs.get(row["id"], [])):
            raise ValueError("territory or eligibility issue lacks scoped proof")
        if any(ref not in references for ref in audited_proofs.get(row["id"], [])):
            raise ValueError("issue lacks audited scoped proof")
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
            raise ValueError(f"proved issue lacks its required behavior test: {row['id']}")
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
