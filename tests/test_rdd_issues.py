"""Check the current issue reconciliation and negative paths."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from scripts.check_rdd_issues import check_document

ROOT = next(folder for folder in Path(__file__).resolve().parents if (folder / "suite_data").is_dir())


class IssueLedgerTest(unittest.TestCase):
    def test_current_frozen_snapshot(self):
        rows, seeds = check_document(ROOT)
        self.assertEqual(len(rows), 63 if (ROOT / "plans/rdd-origination").is_dir() else 323)
        self.assertEqual({row["seed_id"] for row in rows}, set(seeds))

    def test_missing_seed_and_unproved_closure_are_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan = "rdd-origination" if (ROOT / "plans/rdd-origination").is_dir() else "rdd-review"
            (root / "plans" / plan).mkdir(parents=True)
            for name in ("suite_data/contracts/issue-disposition.json", "suite_data/inventory/issues.csv",
                         "suite_data/inventory/policy.csv", "docs/rdd-issues.json", "docs/rdd-issues.csv"):
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / name, target)
            path = root / "docs/rdd-issues.json"
            original = json.loads(path.read_bytes())
            for change, reason in ((lambda rows: rows.pop(), "missing or duplicate"),
                                   (lambda rows: rows[0].update(status="resolved"), "unsupported closure")):
                document = json.loads(json.dumps(original))
                change(document["records"])
                path.write_text(json.dumps(document), encoding="utf-8")
                with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                    check_document(root)


class CurrentIssueEvidenceTests(unittest.TestCase):
    def test_auditor_decision_and_native_probes(self):
        from test_elig_evaluator import CoverageTests
        from test_atr_evaluator import AbilityTests
        from test_fzd_evaluator import FZDNoticeEscrowAndMonitoringTests
        from test_ybs_evaluator import YBSSpecificationTests, YBSCurrentEvidenceTests
        from test_hpml_evaluator import HPMLCopyTests, HPMLSpreadFactTests
        text = (ROOT / 'specs/regimes/issues/auditor.md').read_text()
        self.assertIn('Mixed missing', text)
        self.assertIn('future Foundation release', text)
        for cls, method in ((CoverageTests, 'test_a_similar_entity_participation_gives_no_other_rule'),
                            (YBSCurrentEvidenceTests, 'test_material_policy_mutation_changes_result'),
                            (YBSSpecificationTests, 'test_age_35_and_364_days_is_young_and_the_36th_birthday_is_not'),
                            (YBSSpecificationTests, 'test_combined_small_income_cent_boundaries_and_order'),
                            (HPMLCopyTests, 'test_probe_p7_copy_not_yet_due_has_no_missing_fact'),
                            (HPMLSpreadFactTests, 'test_probe_f13_supplied_limit_below_the_baseline_above_the_baseline')):
            getattr(cls(method), method)()

    def test_additional_scoped_behaviors(self):
        import io
        names = ['test_auditor_evaluator.AuditorAuthorityTests.test_a_narrative_that_cites_a_paragraph_the_record_lacks', 'test_auditor_evaluator.AuditorEsignTridTests.test_a_fact_that_is_not_recorded_gives_no_result', 'test_brr_evaluator.BRRTests.test_closed_with_no_disclosure_and_an_unrecorded_fact', 'test_brr_evaluator.BRRTests.test_crc_decision', 'test_brr_evaluator.BRRTests.test_crc_record', 'test_ecoa_evaluator.ECOAValuationCurrentTests.test_scope_notice_and_copy_timeliness_with_synthetic_window', 'test_rdd_duty_evidence.FZDTermBindingTest.test_selected_original_term_changes_exception_and_missing_row_holds', 'test_fzd_evaluator.FZDInsuranceTests.test_no_insurance_record_lists_the_missing_type', 'test_hmda_evaluator.HMDAActionAndRateSpreadTests.test_action_before_application_is_not_satisfied', 'test_hmda_evaluator.HMDAULITests.test_check_digit_matches_appendix_c_worked_example', 'test_hmda_evaluator.HMDADemographicsTests.test_valid_and_invalid_categories', 'test_hpml_evaluator.HPMLCopyTests.test_probe_f03_mailed_copy_is_delivered_three_business_days_later', 'test_hpml_evaluator.HPMLSecondAppraisalTests.test_prior_sale_source_documents', 'test_mla_evaluator.CostTests.test_mapr_charges', 'test_trid_evaluator.TRIDScopeAndToleranceTests.test_uncured_excess_is_a_potential_issue_until_the_cure_period_has_run', 'test_trid_evaluator.TRIDSpecificationTests.test_documented_revision_for_another_reason_replaces_the_baseline', 'test_trid_evaluator.TRIDScopeAndToleranceTests.test_documented_revision_resets_the_baseline_but_undocumented_does_not', 'test_vmi_evaluator.VMIItemTests.test_a_blank_item_in_person_by_telephone_by_video_or_with_no_channel_stays_open', 'test_elig_evaluator.CoverageTests.test_unable_to_determine_gives_the_other_rules', 'test_terr_evaluator.CoverageTests.test_does_not_apply', 'test_terr_evaluator.CoverageTests.test_does_not_apply']
        suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in names)
        result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
        self.assertEqual(result.testsRun, len(names))
        self.assertTrue(result.wasSuccessful(), str(result.errors + result.failures))

    def test_scoped_policy_mutations(self):
        import io
        from test_atr_current_reader import test_exact_tolerances_and_source_mutation
        test_exact_tolerances_and_source_mutation()
        names = ['test_rdd_coverage.MissingD15PolicyProof.test_threshold_mutations_change_actual_screen', 'test_rdd_duty_evidence.D05D08D22PolicyBindingProof.test_d05_selected_policies_and_matched_search', 'test_rdd_duty_evidence.D13ReporterScopeBindingTests.test_reporter_scope_value_and_synthetic_boundary', 'test_rdd_duty_evidence.D16D18PolicyBindingProof.test_d18_selected_policies_and_explicit_matched_route', 'test_rdd_farm_current_settings.AuditorDatedPolicyTests.test_ybs_labels_mutation_and_missing_window', 'test_rdd_farm_current_settings.LlimDatedPolicyTests.test_d16_policy_mutation_holds_warning_preserving_legal_result']
        suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in names)
        result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
        self.assertEqual(result.testsRun, len(names))
        self.assertTrue(result.wasSuccessful(), str(result.errors + result.failures))

    def test_additional_traced_behaviors(self):
        import io
        names = ['test_atr_evaluator.AbilityTests.test_reviewed_record_is_a_third_party_record', 'test_atr_evaluator.PrepaymentTests.test_broker', 'test_atr_evaluator.PrepaymentTests.test_originator', 'test_auditor_evaluator.AuditorAuthorityTests.test_a_narrative_that_cites_a_paragraph_the_record_lacks', 'test_cev_evaluator.AppraisalRequiredTests.test_a_date_with_no_threshold_record', 'test_cev_evaluator.AppraisalRequiredTests.test_a_lease_of_real_property_is_not_tested_against_the_loan_amount', 'test_cev_evaluator.AppraisalRequiredTests.test_a_statutorily_required_lien_is_not_an_abundance_of_caution', 'test_elig_evaluator.CoverageTests.test_a_similar_entity_participation_gives_no_other_rule', 'test_elig_evaluator.ProcessingBasisTests.test_a_farmer_that_finances_a_processing_plant_is_not_compliant', 'test_elig_evaluator.ProcessingEligibilityTests.test_facts_of_path_four_that_conflict', 'test_elig_evaluator.ProcessingFileTests.test_no_failure_before_the_loan_is_made']
        suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in names)
        result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
        self.assertEqual(result.testsRun, len(names))
        self.assertTrue(result.wasSuccessful(), str(result.errors + result.failures))

    def test_more_scoped_behaviors(self):
        import io
        names = ['test_hmda_evaluator.HMDACoverageTests.test_a_fiduciary_application_needs_review', 'test_hpml_evaluator.HPMLCopyTests.test_probe_f02_no_appraisal_with_a_written_appraisal_recorded', 'test_hpml_evaluator.HPMLDisclosureTests.test_probe_hpml_f01_statement_not_given_before_the_period_ends', 'test_hvcre_evaluator.HVCRECapitalExclusionTests.test_a_number_fact_that_is_null_is_not_recorded', 'test_hvcre_evaluator.HVCRECapitalExclusionTests.test_an_evaluation_needs_the_614_4260c_permission', 'test_hvcre_evaluator.HVCRECapitalExclusionTests.test_the_thresholds_are_reference_data', 'test_hvcre_evaluator.HVCRECurrentTableTests.test_agriculture_authorities_are_pinned_but_facts_are_supplied', 'test_hvcre_evaluator.HVCREDateTests.test_a_material_change_that_is_not_recorded_is_unable_to_determine', 'test_hvcre_evaluator.HVCREDefinitionTests.test_definition_not_recorded_small_loan', 'test_hvcre_evaluator.HVCREDefinitionTests.test_project_meeting_the_definition_with_no_exclusion_is_hvcre', 'test_hvcre_evaluator.HVCREExclusionTests.test_each_agricultural_fact_alone_defeats_the_exclusion', 'test_hvcre_evaluator.HVCREExclusionTests.test_each_agricultural_fact_not_recorded_is_unable_to_determine', 'test_hvcre_evaluator.HVCREReclassificationTests.test_a_failed_condition_means_the_facility_is_not_reclassified', 'test_mla_evaluator.CostTests.test_charges_agreed', 'test_mla_evaluator.CostTests.test_mapr_charges', 'test_mla_evaluator.CoverageTests.test_a_date_before_the_compliance_date_is_never_a_pass', 'test_mla_evaluator.DisclosureTests.test_refinance_that_is_not_a_new_transaction', 'test_mla_evaluator.DisclosureTests.test_regulation_z_disclosures', 'test_mla_evaluator.DisclosureTests.test_timing_regulation_z_later_time', 'test_mla_evaluator.MLACurrentEvidenceTests.test_purchase_cash_out_and_ancillary_are_not_conflated', 'test_mla_evaluator.ProhibitionTests.test_account_access', 'test_mla_evaluator.ProhibitionTests.test_prepayment', 'test_mla_evaluator.ProhibitionTests.test_terms', 'test_respa_evaluator.ClassificationTests.test_a_failed_exemption_with_a_thing_of_value_is_non_compliant', 'test_respa_evaluator.CushionTests.test_outcomes', 'test_respa_evaluator.MonthlyPaymentTests.test_outcomes', 'test_respa_evaluator.StatementContentTests.test_form_of_the_statement', 'test_respa_evaluator.StatementTimingTests.test_account_that_is_not_a_loan_condition_has_a_statement_test', 'test_terr_evaluator.RecordTests.test_p1c_a_planned_date_has_its_own_reason_and_is_not_a_missing_date', 'test_terr_evaluator.RecordTests.test_p4_a_second_institution_with_no_record_is_named', 'test_terr_evaluator.RecordTests.test_s1_a_recorded_failure_with_unknown_coverage_is_a_potential_issue', 'test_trid_evaluator.TRIDScopeAndToleranceTests.test_application_window_starts_on_2018_10_01', 'test_trid_evaluator.TRIDScopeAndToleranceTests.test_no_tolerance_bona_fide_charges_need_recorded_facts', 'test_trid_evaluator.TRIDScopeAndToleranceTests.test_partial_exemption_of_1026_3h_decides_scope', 'test_trid_evaluator.TRIDScopeAndToleranceTests.test_reduced_lender_credit_is_a_zero_tolerance_excess', 'test_trid_evaluator.TRIDSpecificationTests.test_lower_revised_amount_does_not_lower_the_zero_tolerance_baseline', 'test_trid_evaluator.TRIDSpecificationTests.test_record_holds_the_authorities_of_its_rules', 'test_trid_evaluator.TRIDSpecificationTests.test_ten_percent_baseline_leaves_out_services_not_performed', 'test_trid_evaluator.TRIDSpecificationTests.test_ten_percent_group_facts', 'test_trid_evaluator.TRIDTimingTests.test_a_recorded_failure_with_coverage_not_determined_follows_the_stated_mapping', 'test_trid_evaluator.TRIDTimingTests.test_loan_estimate_dated_before_the_application_is_conflicting_evidence', 'test_trid_evaluator.TRIDTimingTests.test_recorded_receipt_evidence_replaces_the_presumption', 'test_trid_evaluator.TRIDTimingTests.test_two_corrected_disclosures_each_get_their_limit', 'test_vmi_evaluator.VMIItemTests.test_a_video_application_counts_as_face_to_face_for_the_note', 'test_vmi_evaluator.VMILimitTests.test_self_test_disclosure_has_an_outcome_for_true_false_and_not_recorded', 'test_vmi_evaluator.VMILimitTests.test_unrecorded_community_property_is_unable_to_determine', 'test_vmi_evaluator.VMIRequirementTests.test_a_claimed_exception_to_the_duty_to_request_is_reviewed_not_assumed', 'test_vmi_evaluator.VMIRequirementTests.test_a_failed_rule_gives_one_of_three_classifications', 'test_vmi_evaluator.VMIRequirementTests.test_a_joint_application_with_no_co_applicant_record_is_unable_to_determine', 'test_vmi_evaluator.VMIRequirementTests.test_a_permitted_collection_with_no_other_tested_duty_is_not_applicable', 'test_ybs_evaluator.YBSCurrentEvidenceTests.test_owner_boundaries_inventory_and_specialist_review', 'test_ybs_evaluator.YBSSpecificationTests.test_a_person_who_is_not_a_producer_is_not_eligible']
        suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in names)
        result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
        self.assertEqual(result.testsRun, len(names))
        self.assertTrue(result.wasSuccessful(), str(result.errors + result.failures))

    def test_first_scoped_behaviors(self):
        import io
        names = ['test_atr_evaluator.AbilityTests.test_records_that_the_text_counts_as_third_party_records', 'test_atr_evaluator.AbilityTests.test_reviewed_record_is_a_third_party_record', 'test_atr_evaluator.ClassificationTests.test_construction_phase_loan_with_the_permanent_phase_runs_the_duties', 'test_atr_evaluator.ClassificationTests.test_general_qm_with_a_paragraph_c_finding_is_a_potential_issue', 'test_atr_evaluator.ClassificationTests.test_refinance_with_a_ten_percent_lower_payment_is_exempt_from_paragraph_c', 'test_auditor_evaluator.AuditorAuthorityTests.test_an_authority_id_that_the_pack_table_does_not_have', 'test_auditor_evaluator.AuditorCoverageFactTests.test_the_dwelling_comparisons_have_their_own_rule_ids', 'test_brr_evaluator.BRRTests.test_crc_evaluation', 'test_brr_evaluator.BRRTests.test_two_event_dates_with_one_flag_not_recorded', 'test_brr_evaluator.BRRTests.test_waiver_form', 'test_cev_evaluator.AppraisalRequiredTests.test_a_date_with_no_threshold_record', 'test_cev_evaluator.AppraisalRequiredTests.test_a_lease_of_real_property_is_not_tested_against_the_loan_amount', 'test_cev_evaluator.AppraisalRequiredTests.test_a_statutorily_required_lien_is_not_an_abundance_of_caution', 'test_cev_evaluator.AppraisalRequiredTests.test_the_business_loan_exception_ends_above_1000000', 'test_cev_evaluator.CEVCurrentThresholdTests.test_unidentified_evaluation_kind_does_not_satisfy_licensed_rule', 'test_cev_evaluator.CoverageTests.test_a_recorded_failure_with_coverage_not_determined_is_a_potential_issue', 'test_cev_evaluator.EachEvaluationTests.test_qualified', 'test_cev_evaluator.EachEvaluationTests.test_report_analysis', 'test_cev_evaluator.IndependenceTests.test_independence_is_unknown_when_it_is_not_known_that_it_applies', 'test_cev_evaluator.PropertyKindTests.test_real_approaches', 'test_ecoa_evaluator.ECOAProcessRuleTests.test_age_and_public_assistance_use', 'test_ecoa_evaluator.ECOAProcessRuleTests.test_spousal_signature_state_law_exception_and_additional_party_probe_p6b', 'test_ecoa_evaluator.ECOASpecificationTests.test_closed_incomplete_message_does_not_cite_a_definition', 'test_ecoa_evaluator.ECOASpecificationTests.test_p19_joint_application_not_recorded', 'test_ecoa_evaluator.ECOASpecificationTests.test_p4_denial_with_no_completed_application_date_has_two_last_days', 'test_ecoa_evaluator.ECOASpecificationTests.test_recipient_rule_runs_for_each_notification_of_action_taken', 'test_ecoa_evaluator.ECOASpecificationTests.test_s1_recorded_notice_failure_with_coverage_not_determined_is_a_potential_issue', 'test_ecoa_evaluator.ECOASpecificationTests.test_withdrawn_approval_message_says_that_the_applicant_did_not_inquire', 'test_elig_evaluator.CoverageTests.test_a_similar_entity_participation_gives_no_other_rule', 'test_elig_evaluator.ProcessingBasisTests.test_a_farmer_that_finances_a_processing_plant_is_not_compliant', 'test_elig_evaluator.ProcessingEligibilityTests.test_facts_of_path_four_that_conflict', 'test_elig_evaluator.ProcessingFileTests.test_no_failure_before_the_loan_is_made', 'test_elig_evaluator.ProductionPurposeTests.test_nonfarm_purpose_preferred_part_time_farmer', 'test_esign_evaluator.AccessTests.test_equal_forms_without_an_access_result_are_unable', 'test_esign_evaluator.ConsentTests.test_an_exempt_record_before_consent_does_not_fail', 'test_esign_evaluator.ConsentTests.test_each_required_record_was_also_given_on_paper', 'test_esign_evaluator.ResultTests.test_a_failure_with_unknown_coverage_is_a_potential_issue', 'test_esign_evaluator.RetainableTests.test_a_record_that_is_not_retainable_needs_review', 'test_fcra_evaluator.DisclosureTests.test_timing_open_end', 'test_fzd_evaluator.FZDApplicabilityTests.test_deficient_determination_makes_the_sfha_status_unreliable', 'test_fzd_evaluator.FZDCurrentExceptionTests.test_current_seller_assurance_requires_matching_dated_sale_or_lease', 'test_fzd_evaluator.FZDInsuranceTests.test_private_and_mutual_aid_policies_need_their_conditions', 'test_fzd_evaluator.FZDNoticeEscrowAndMonitoringTests.test_notice_of_the_servicer_to_fema', 'test_fzd_evaluator.FZDNoticeEscrowAndMonitoringTests.test_own_servicer_with_an_nfip_policy_is_the_notice_to_fema', 'test_fzd_evaluator.FZDNoticeEscrowAndMonitoringTests.test_transaction_before_the_pack_start_is_not_judged', 'test_fzd_evaluator.FZDNoticeEscrowAndMonitoringTests.test_unrecorded_escrow_exception_fact_is_not_a_failure']
        suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in names)
        result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
        self.assertEqual(result.testsRun, len(names))
        self.assertTrue(result.wasSuccessful(), str(result.errors + result.failures))

    def test_ecoa_reason_response_boundary(self):
        from test_rdd_duty_evidence import ECOAReasonRevenueEvidenceProof
        ECOAReasonRevenueEvidenceProof('test_actual_branches_and_independent_threshold_mutations').test_actual_branches_and_independent_threshold_mutations()

    def test_more_scoped_policy_mutations(self):
        import io
        names = ['test_esign_current_transition.WithdrawalTransitionTests.test_changed_missing_ambiguous_and_source_mismatch', 'test_rdd_coverage.NoticeExactKeys.test_d03_exact_mutations', 'test_rdd_coverage.NoticeExactKeys.test_d21_exact_mutations', 'test_rdd_coverage.NoticeExactKeys.test_d23_exact_mutations', 'test_rdd_coverage.NoticeExactKeys.test_d24_exact_mutations', 'test_rdd_duty_evidence.D13QuarterlyBindingTests.test_quarterly_annual_policy_and_timing_holds', 'test_rdd_duty_evidence.D16D18PolicyBindingProof.test_d16_selected_policies_and_matched_evidence', 'test_rdd_duty_evidence.FloodPolicyBindingProof.test_d12_policy_and_property_evidence_holds', 'test_rdd_duty_evidence.FloodPolicyBindingProof.test_outside_servicer_selected_policy_and_attested_order', 'test_rdd_mortgage_current_settings.D17ContinuityTests.test_each_foundation_policy_mutation_holds']
        suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in names)
        result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
        self.assertEqual(result.testsRun, len(names))
        self.assertTrue(result.wasSuccessful(), str(result.errors + result.failures))

    def test_native_wire_scope_fields(self):
        import copy
        from compliance_common import review_wire as wire
        lock = wire.verify_release(ROOT)
        validators = wire._wire_contract(lock['contract_version'])
        vectors = wire.loads((wire.DATA / 'vectors/domain-cases.json').read_bytes())['domains']
        records = json.loads((ROOT / 'docs/rdd-evidence/issue-wire-scope-11a.json').read_text())['records']
        self.assertEqual(len(records), 7)
        for seed, record in records.items():
            with self.subTest(seed=seed):
                domain = record['domain']
                case = copy.deepcopy(next(x['complete']['case'] for x in vectors if x['domain'] == domain))
                wire._validate(domain, case, validators)
                parts = record['injected_path'].strip('/').split('/')
                target = case
                for part in parts[:-1]:
                    target = target.setdefault(part, {})
                target[parts[-1]] = record['injected_value']
                with self.assertRaises(wire.ContractError):
                    wire._validate(domain, case, validators)

    def test_auditor_shared_gap_behavior(self):
        from test_rdd_duty_evidence import AuditorDutyLedgerTests
        AuditorDutyLedgerTests('test_auditor_shared_gap_duty').test_auditor_shared_gap_duty()

    def test_trailing_scoped_behaviors(self):
        import io
        names = ['test_atr_evaluator.ATRContinuityTests.test_2027_published_qm_tier_and_cent_boundary', 'test_atr_evaluator.AbilityTests.test_payment_balloon', 'test_atr_evaluator.AbilityTests.test_simultaneous', 'test_atr_evaluator.ApplicabilityTests.test_repayment', 'test_atr_evaluator.QualifiedMortgageTests.test_pace', 'test_brr_evaluator.BRRTests.test_crc_copies', 'test_elig_evaluator.ProductionPurposeTests.test_total_agricultural', 'test_esign_evaluator.ChangeTests.test_confirmation_before_the_revised_statement_fails', 'test_esign_evaluator.ConsumerTests.test_one_of_two_consumers_without_consent_fails', 'test_esign_evaluator.CoverageTests.test_a_business_purpose_is_not_covered', 'test_esign_evaluator.HardwareStatementTests.test_not_satisfied', 'test_esign_evaluator.StatementTests.test_content_flags', 'test_esign_evaluator.WithdrawalTests.test_satisfied', 'test_fcra_evaluator.ThirdPartyTests.test_notice', 'test_llim_evaluator.MergerAdvanceTests.test_an_extension_ending_after_the_anniversary_does_not_qualify', 'test_llim_evaluator.TransitionCommitmentTests.test_an_advance_within_the_legal_commitment_requires_review']
        suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in names)
        result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
        self.assertEqual(result.testsRun, len(names))
        self.assertTrue(result.wasSuccessful(), str(result.errors + result.failures))
