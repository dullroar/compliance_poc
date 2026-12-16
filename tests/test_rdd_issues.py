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
        names = ['test_auditor_evaluator.AuditorAuthorityTests.test_a_narrative_that_cites_a_paragraph_the_record_lacks',
         'test_auditor_evaluator.AuditorEsignTridTests.test_a_fact_that_is_not_recorded_gives_no_result',
         'test_brr_evaluator.BRRTests.test_closed_with_no_disclosure_and_an_unrecorded_fact',
         'test_brr_evaluator.BRRTests.test_crc_decision',
         'test_brr_evaluator.BRRTests.test_crc_record',
         'test_ecoa_evaluator.ECOAValuationCurrentTests.test_scope_notice_and_copy_timeliness_with_synthetic_window',
         'test_rdd_duty_evidence.FZDTermBindingTest.test_selected_original_term_changes_exception_and_missing_row_holds',
         'test_fzd_evaluator.FZDInsuranceTests.test_no_insurance_record_lists_the_missing_type',
         'test_hmda_evaluator.HMDAActionAndRateSpreadTests.test_action_before_application_is_not_satisfied',
         'test_hmda_evaluator.HMDAULITests.test_check_digit_matches_appendix_c_worked_example',
         'test_hmda_evaluator.HMDADemographicsTests.test_valid_and_invalid_categories',
         'test_hpml_evaluator.HPMLCopyTests.test_probe_f03_mailed_copy_is_delivered_three_business_days_later',
         'test_hpml_evaluator.HPMLSecondAppraisalTests.test_prior_sale_source_documents',
         'test_mla_evaluator.CostTests.test_mapr_charges',
         'test_trid_evaluator.TRIDScopeAndToleranceTests.test_uncured_excess_is_a_potential_issue_until_the_cure_period_has_run',
         'test_trid_evaluator.TRIDSpecificationTests.test_documented_revision_for_another_reason_replaces_the_baseline',
         'test_trid_evaluator.TRIDScopeAndToleranceTests.test_documented_revision_resets_the_baseline_but_undocumented_does_not',
         'test_vmi_evaluator.VMIItemTests.test_a_blank_item_in_person_by_telephone_by_video_or_with_no_channel_stays_open',
         'test_elig_evaluator.CoverageTests.test_unable_to_determine_gives_the_other_rules',
         'test_terr_evaluator.CoverageTests.test_does_not_apply',
         'test_terr_evaluator.CoverageTests.test_does_not_apply']
        suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in names)
        result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
        self.assertEqual(result.testsRun, len(names))
        self.assertTrue(result.wasSuccessful(), str(result.errors + result.failures))

    def test_scoped_policy_mutations(self):
        import io
        from test_atr_current_reader import test_exact_tolerances_and_source_mutation
        test_exact_tolerances_and_source_mutation()
        names = ['test_rdd_coverage.MissingD15PolicyProof.test_threshold_mutations_change_actual_screen',
         'test_rdd_duty_evidence.D05D08D22PolicyBindingProof.test_d05_selected_policies_and_matched_search',
         'test_rdd_duty_evidence.D13ReporterScopeBindingTests.test_reporter_scope_value_and_synthetic_boundary',
         'test_rdd_duty_evidence.D16D18PolicyBindingProof.test_d18_selected_policies_and_explicit_matched_route',
         'test_rdd_farm_current_settings.AuditorDatedPolicyTests.test_ybs_labels_mutation_and_missing_window',
         'test_rdd_farm_current_settings.LlimDatedPolicyTests.test_d16_policy_mutation_holds_warning_preserving_legal_result']
        suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in names)
        result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
        self.assertEqual(result.testsRun, len(names))
        self.assertTrue(result.wasSuccessful(), str(result.errors + result.failures))

    def test_additional_traced_behaviors(self):
        import io
        names = ['test_atr_evaluator.AbilityTests.test_reviewed_record_is_a_third_party_record',
         'test_atr_evaluator.PrepaymentTests.test_broker',
         'test_atr_evaluator.PrepaymentTests.test_originator',
         'test_auditor_evaluator.AuditorAuthorityTests.test_a_narrative_that_cites_a_paragraph_the_record_lacks',
         'test_cev_evaluator.AppraisalRequiredTests.test_a_date_with_no_threshold_record',
         'test_cev_evaluator.AppraisalRequiredTests.test_a_lease_of_real_property_is_not_tested_against_the_loan_amount',
         'test_cev_evaluator.AppraisalRequiredTests.test_a_statutorily_required_lien_is_not_an_abundance_of_caution',
         'test_elig_evaluator.CoverageTests.test_a_similar_entity_participation_gives_no_other_rule',
         'test_elig_evaluator.ProcessingBasisTests.test_a_farmer_that_finances_a_processing_plant_is_not_compliant',
         'test_elig_evaluator.ProcessingEligibilityTests.test_facts_of_path_four_that_conflict',
         'test_elig_evaluator.ProcessingFileTests.test_no_failure_before_the_loan_is_made']
        suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in names)
        result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
        self.assertEqual(result.testsRun, len(names))
        self.assertTrue(result.wasSuccessful(), str(result.errors + result.failures))

    def test_more_scoped_behaviors(self):
        import io
        names = ['test_hmda_evaluator.HMDACoverageTests.test_a_fiduciary_application_needs_review',
         'test_hpml_evaluator.HPMLCopyTests.test_probe_f02_no_appraisal_with_a_written_appraisal_recorded',
         'test_hpml_evaluator.HPMLDisclosureTests.test_probe_hpml_f01_statement_not_given_before_the_period_ends',
         'test_hvcre_evaluator.HVCRECapitalExclusionTests.test_a_number_fact_that_is_null_is_not_recorded',
         'test_hvcre_evaluator.HVCRECapitalExclusionTests.test_an_evaluation_needs_the_614_4260c_permission',
         'test_hvcre_evaluator.HVCRECapitalExclusionTests.test_the_thresholds_are_reference_data',
         'test_hvcre_evaluator.HVCRECurrentTableTests.test_agriculture_authorities_are_pinned_but_facts_are_supplied',
         'test_hvcre_evaluator.HVCREDateTests.test_a_material_change_that_is_not_recorded_is_unable_to_determine',
         'test_hvcre_evaluator.HVCREDefinitionTests.test_definition_not_recorded_small_loan',
         'test_hvcre_evaluator.HVCREDefinitionTests.test_project_meeting_the_definition_with_no_exclusion_is_hvcre',
         'test_hvcre_evaluator.HVCREExclusionTests.test_each_agricultural_fact_alone_defeats_the_exclusion',
         'test_hvcre_evaluator.HVCREExclusionTests.test_each_agricultural_fact_not_recorded_is_unable_to_determine',
         'test_hvcre_evaluator.HVCREReclassificationTests.test_a_failed_condition_means_the_facility_is_not_reclassified',
         'test_mla_evaluator.CostTests.test_charges_agreed',
         'test_mla_evaluator.CostTests.test_mapr_charges',
         'test_mla_evaluator.CoverageTests.test_a_date_before_the_compliance_date_is_never_a_pass',
         'test_mla_evaluator.DisclosureTests.test_refinance_that_is_not_a_new_transaction',
         'test_mla_evaluator.DisclosureTests.test_regulation_z_disclosures',
         'test_mla_evaluator.DisclosureTests.test_timing_regulation_z_later_time',
         'test_mla_evaluator.MLACurrentEvidenceTests.test_purchase_cash_out_and_ancillary_are_not_conflated',
         'test_mla_evaluator.ProhibitionTests.test_account_access',
         'test_mla_evaluator.ProhibitionTests.test_prepayment',
         'test_mla_evaluator.ProhibitionTests.test_terms',
         'test_respa_evaluator.ClassificationTests.test_a_failed_exemption_with_a_thing_of_value_is_non_compliant',
         'test_respa_evaluator.CushionTests.test_outcomes',
         'test_respa_evaluator.MonthlyPaymentTests.test_outcomes',
         'test_respa_evaluator.StatementContentTests.test_form_of_the_statement',
         'test_respa_evaluator.StatementTimingTests.test_account_that_is_not_a_loan_condition_has_a_statement_test',
         'test_terr_evaluator.RecordTests.test_p1c_a_planned_date_has_its_own_reason_and_is_not_a_missing_date',
         'test_terr_evaluator.RecordTests.test_p4_a_second_institution_with_no_record_is_named',
         'test_terr_evaluator.RecordTests.test_s1_a_recorded_failure_with_unknown_coverage_is_a_potential_issue',
         'test_trid_evaluator.TRIDScopeAndToleranceTests.test_application_window_starts_on_2018_10_01',
         'test_trid_evaluator.TRIDScopeAndToleranceTests.test_no_tolerance_bona_fide_charges_need_recorded_facts',
         'test_trid_evaluator.TRIDScopeAndToleranceTests.test_partial_exemption_of_1026_3h_decides_scope',
         'test_trid_evaluator.TRIDScopeAndToleranceTests.test_reduced_lender_credit_is_a_zero_tolerance_excess',
         'test_trid_evaluator.TRIDSpecificationTests.test_lower_revised_amount_does_not_lower_the_zero_tolerance_baseline',
         'test_trid_evaluator.TRIDSpecificationTests.test_record_holds_the_authorities_of_its_rules',
         'test_trid_evaluator.TRIDSpecificationTests.test_ten_percent_baseline_leaves_out_services_not_performed',
         'test_trid_evaluator.TRIDSpecificationTests.test_ten_percent_group_facts',
         'test_trid_evaluator.TRIDTimingTests.test_a_recorded_failure_with_coverage_not_determined_follows_the_stated_mapping',
         'test_trid_evaluator.TRIDTimingTests.test_loan_estimate_dated_before_the_application_is_conflicting_evidence',
         'test_trid_evaluator.TRIDTimingTests.test_recorded_receipt_evidence_replaces_the_presumption',
         'test_trid_evaluator.TRIDTimingTests.test_two_corrected_disclosures_each_get_their_limit',
         'test_vmi_evaluator.VMIItemTests.test_a_video_application_counts_as_face_to_face_for_the_note',
         'test_vmi_evaluator.VMILimitTests.test_self_test_disclosure_has_an_outcome_for_true_false_and_not_recorded',
         'test_vmi_evaluator.VMILimitTests.test_unrecorded_community_property_is_unable_to_determine',
         'test_vmi_evaluator.VMIRequirementTests.test_a_claimed_exception_to_the_duty_to_request_is_reviewed_not_assumed',
         'test_vmi_evaluator.VMIRequirementTests.test_a_failed_rule_gives_one_of_three_classifications',
         'test_vmi_evaluator.VMIRequirementTests.test_a_joint_application_with_no_co_applicant_record_is_unable_to_determine',
         'test_vmi_evaluator.VMIRequirementTests.test_a_permitted_collection_with_no_other_tested_duty_is_not_applicable',
         'test_ybs_evaluator.YBSCurrentEvidenceTests.test_owner_boundaries_inventory_and_specialist_review',
         'test_ybs_evaluator.YBSSpecificationTests.test_a_person_who_is_not_a_producer_is_not_eligible']
        suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in names)
        result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
        self.assertEqual(result.testsRun, len(names))
        self.assertTrue(result.wasSuccessful(), str(result.errors + result.failures))

    def test_first_scoped_behaviors(self):
        import io
        names = ['test_atr_evaluator.AbilityTests.test_records_that_the_text_counts_as_third_party_records',
         'test_atr_evaluator.AbilityTests.test_reviewed_record_is_a_third_party_record',
         'test_atr_evaluator.ClassificationTests.test_construction_phase_loan_with_the_permanent_phase_runs_the_duties',
         'test_atr_evaluator.ClassificationTests.test_general_qm_with_a_paragraph_c_finding_is_a_potential_issue',
         'test_atr_evaluator.ClassificationTests.test_refinance_with_a_ten_percent_lower_payment_is_exempt_from_paragraph_c',
         'test_auditor_evaluator.AuditorAuthorityTests.test_an_authority_id_that_the_pack_table_does_not_have',
         'test_auditor_evaluator.AuditorCoverageFactTests.test_the_dwelling_comparisons_have_their_own_rule_ids',
         'test_brr_evaluator.BRRTests.test_crc_evaluation',
         'test_brr_evaluator.BRRTests.test_two_event_dates_with_one_flag_not_recorded',
         'test_brr_evaluator.BRRTests.test_waiver_form',
         'test_cev_evaluator.AppraisalRequiredTests.test_a_date_with_no_threshold_record',
         'test_cev_evaluator.AppraisalRequiredTests.test_a_lease_of_real_property_is_not_tested_against_the_loan_amount',
         'test_cev_evaluator.AppraisalRequiredTests.test_a_statutorily_required_lien_is_not_an_abundance_of_caution',
         'test_cev_evaluator.AppraisalRequiredTests.test_the_business_loan_exception_ends_above_1000000',
         'test_cev_evaluator.CEVCurrentThresholdTests.test_unidentified_evaluation_kind_does_not_satisfy_licensed_rule',
         'test_cev_evaluator.CoverageTests.test_a_recorded_failure_with_coverage_not_determined_is_a_potential_issue',
         'test_cev_evaluator.EachEvaluationTests.test_qualified',
         'test_cev_evaluator.EachEvaluationTests.test_report_analysis',
         'test_cev_evaluator.IndependenceTests.test_independence_is_unknown_when_it_is_not_known_that_it_applies',
         'test_cev_evaluator.PropertyKindTests.test_real_approaches',
         'test_ecoa_evaluator.ECOAProcessRuleTests.test_age_and_public_assistance_use',
         'test_ecoa_evaluator.ECOAProcessRuleTests.test_spousal_signature_state_law_exception_and_additional_party_probe_p6b',
         'test_ecoa_evaluator.ECOASpecificationTests.test_closed_incomplete_message_does_not_cite_a_definition',
         'test_ecoa_evaluator.ECOASpecificationTests.test_p19_joint_application_not_recorded',
         'test_ecoa_evaluator.ECOASpecificationTests.test_p4_denial_with_no_completed_application_date_has_two_last_days',
         'test_ecoa_evaluator.ECOASpecificationTests.test_recipient_rule_runs_for_each_notification_of_action_taken',
         'test_ecoa_evaluator.ECOASpecificationTests.test_s1_recorded_notice_failure_with_coverage_not_determined_is_a_potential_issue',
         'test_ecoa_evaluator.ECOASpecificationTests.test_withdrawn_approval_message_says_that_the_applicant_did_not_inquire',
         'test_elig_evaluator.CoverageTests.test_a_similar_entity_participation_gives_no_other_rule',
         'test_elig_evaluator.ProcessingBasisTests.test_a_farmer_that_finances_a_processing_plant_is_not_compliant',
         'test_elig_evaluator.ProcessingEligibilityTests.test_facts_of_path_four_that_conflict',
         'test_elig_evaluator.ProcessingFileTests.test_no_failure_before_the_loan_is_made',
         'test_elig_evaluator.ProductionPurposeTests.test_nonfarm_purpose_preferred_part_time_farmer',
         'test_esign_evaluator.AccessTests.test_equal_forms_without_an_access_result_are_unable',
         'test_esign_evaluator.ConsentTests.test_an_exempt_record_before_consent_does_not_fail',
         'test_esign_evaluator.ConsentTests.test_each_required_record_was_also_given_on_paper',
         'test_esign_evaluator.ResultTests.test_a_failure_with_unknown_coverage_is_a_potential_issue',
         'test_esign_evaluator.RetainableTests.test_a_record_that_is_not_retainable_needs_review',
         'test_fcra_evaluator.DisclosureTests.test_timing_open_end',
         'test_fzd_evaluator.FZDApplicabilityTests.test_deficient_determination_makes_the_sfha_status_unreliable',
         'test_fzd_evaluator.FZDCurrentExceptionTests.test_current_seller_assurance_requires_matching_dated_sale_or_lease',
         'test_fzd_evaluator.FZDInsuranceTests.test_private_and_mutual_aid_policies_need_their_conditions',
         'test_fzd_evaluator.FZDNoticeEscrowAndMonitoringTests.test_notice_of_the_servicer_to_fema',
         'test_fzd_evaluator.FZDNoticeEscrowAndMonitoringTests.test_own_servicer_with_an_nfip_policy_is_the_notice_to_fema',
         'test_fzd_evaluator.FZDNoticeEscrowAndMonitoringTests.test_transaction_before_the_pack_start_is_not_judged',
         'test_fzd_evaluator.FZDNoticeEscrowAndMonitoringTests.test_unrecorded_escrow_exception_fact_is_not_a_failure']
        suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in names)
        result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
        self.assertEqual(result.testsRun, len(names))
        self.assertTrue(result.wasSuccessful(), str(result.errors + result.failures))

    def test_ecoa_reason_response_boundary(self):
        from test_rdd_duty_evidence import ECOAReasonRevenueEvidenceProof
        ECOAReasonRevenueEvidenceProof('test_actual_branches_and_independent_threshold_mutations').test_actual_branches_and_independent_threshold_mutations()

    def test_more_scoped_policy_mutations(self):
        import io
        names = ['test_esign_current_transition.WithdrawalTransitionTests.test_changed_missing_ambiguous_and_source_mismatch',
         'test_rdd_coverage.NoticeExactKeys.test_d03_exact_mutations',
         'test_rdd_coverage.NoticeExactKeys.test_d21_exact_mutations',
         'test_rdd_coverage.NoticeExactKeys.test_d23_exact_mutations',
         'test_rdd_coverage.NoticeExactKeys.test_d24_exact_mutations',
         'test_rdd_duty_evidence.D13QuarterlyBindingTests.test_quarterly_annual_policy_and_timing_holds',
         'test_rdd_duty_evidence.D16D18PolicyBindingProof.test_d16_selected_policies_and_matched_evidence',
         'test_rdd_duty_evidence.FloodPolicyBindingProof.test_d12_policy_and_property_evidence_holds',
         'test_rdd_duty_evidence.FloodPolicyBindingProof.test_outside_servicer_selected_policy_and_attested_order',
         'test_rdd_mortgage_current_settings.D17ContinuityTests.test_each_foundation_policy_mutation_holds']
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
        names = ['test_atr_evaluator.ATRContinuityTests.test_2027_published_qm_tier_and_cent_boundary',
         'test_atr_evaluator.AbilityTests.test_payment_balloon',
         'test_atr_evaluator.AbilityTests.test_simultaneous',
         'test_atr_evaluator.ApplicabilityTests.test_repayment',
         'test_atr_evaluator.QualifiedMortgageTests.test_pace',
         'test_brr_evaluator.BRRTests.test_crc_copies',
         'test_elig_evaluator.ProductionPurposeTests.test_total_agricultural',
         'test_esign_evaluator.ChangeTests.test_confirmation_before_the_revised_statement_fails',
         'test_esign_evaluator.ConsumerTests.test_one_of_two_consumers_without_consent_fails',
         'test_esign_evaluator.CoverageTests.test_a_business_purpose_is_not_covered',
         'test_esign_evaluator.HardwareStatementTests.test_not_satisfied',
         'test_esign_evaluator.StatementTests.test_content_flags',
         'test_esign_evaluator.WithdrawalTests.test_satisfied',
         'test_fcra_evaluator.ThirdPartyTests.test_notice',
         'test_llim_evaluator.MergerAdvanceTests.test_an_extension_ending_after_the_anniversary_does_not_qualify',
         'test_llim_evaluator.TransitionCommitmentTests.test_an_advance_within_the_legal_commitment_requires_review']
        suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in names)
        result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
        self.assertEqual(result.testsRun, len(names))
        self.assertTrue(result.wasSuccessful(), str(result.errors + result.failures))

    def test_flood_sample_form_remains_a_deferred_boundary(self):
        from compliance_common.suite_data import verify_release
        verify_release(ROOT)
        entry = json.loads((ROOT / 'docs/rdd-evidence/issue-legal-boundaries-11a.json').read_text())['FZD-016']
        self.assertEqual(entry['authority'], '12 CFR 614.4955(f)')
        self.assertTrue(entry['counsel_review_required_before_production'])
        issue = (ROOT / 'specs/regimes/issues/fzd.md').read_text()
        self.assertIn('## FZD-NOTICE use of the sample form of appendix A', issue)
        source = (ROOT / 'compliance_mcp/fzd/pack/sources/12-cfr-614-4955.xml').read_bytes()
        import hashlib
        self.assertEqual(hashlib.sha256(source).hexdigest(), '8b6ff14a0600ca39a5d8662976fe0e0ebf4dd4f27952e7c98135ae13ca151944')

    def test_approved_institution_and_servicing_boundaries(self):
        boundaries = {
            'elig': ('## Reports and policies of the institution', 'These are duties of the institution.'),
            'terr': ('## Monitoring of the portfolio', 'It does not test the reports or their frequency'),
            'ybs': ('## YBS program duties', 'These duties are not facts of one loan file.'),
            'respa': ('## Escrow duties after the loan closes', 'They are loan servicing or happen after the loan closes.'),
        }
        for domain, (heading, text) in boundaries.items():
            with self.subTest(domain=domain):
                native = (ROOT / f'specs/regimes/issues/{domain}.md').read_text()
                section = native.split(heading, 1)[1].split('\n## ', 1)[0]
                self.assertIn(text, section)

    def test_atr_retention_attested_scope(self):
        from test_records_current_reader import ATRRecordTests
        self.assertTrue((ROOT / 'compliance_mcp/records/current.py').is_file())
        for method in ('test_atr_attested_longest_floor_and_no_legal_or_purge_claim',
                       'test_atr_missing_mismatched_and_active_hold_never_schedule',
                       'test_atr_changed_or_missing_policy_and_class_anchor_hold'):
            getattr(ATRRecordTests(method), method)()

    def test_mla_rollover_scope(self):
        from test_mla_evaluator import MLARolloverAndPreemptionTest
        MLARolloverAndPreemptionTest('test_rollover_requires_matched_covered_credit').test_rollover_requires_matched_covered_credit()
        source = (ROOT / 'specs/regimes/issues/mla.md').read_text()
        self.assertIn('10 U.S.C. 987(e)(1)', source)
        self.assertIn('32 CFR 232.8(a)', source)

    def test_ecoa_response_attested_scope(self):
        from test_ecoa_current_reader import ECOAReasonResponseEvidenceTests
        self.assertTrue((ROOT / 'compliance_mcp/ecoa/current.py').is_file())
        for method in ('test_response_and_written_confirmation_are_separate_from_request_window',
                       'test_response_identity_chronology_and_scope_fail_closed',
                       'test_snapshot_response_boundary_and_unverified_future_hold',
                       'test_confirmation_clock_uses_verified_receipt_snapshot'):
            getattr(ECOAReasonResponseEvidenceTests(method), method)()

    def test_fcra_deferred_product_and_program_boundaries(self):
        issue = (ROOT / 'specs/regimes/issues/fcra.md').read_text()
        for heading, expected in (
                ('Account review', 'The evaluator reviews origination only.'),
                ('Credit card, automobile and contemporaneous purchase rules', 'the timing rule uses the general time'),
                ('Written solicitations', 'One loan file at origination does not hold the solicitation program.')):
            with self.subTest(heading=heading):
                section = issue.split('## ' + heading, 1)[1].split('\n## ', 1)[0]
                self.assertIn(expected, section)
        entries = json.loads((ROOT / 'docs/rdd-evidence/issue-legal-boundaries-11a.json').read_text())
        for identity in ('FCRA-003', 'FCRA-004', 'FCRA-006'):
            self.assertTrue(entries[identity]['counsel_review_required_before_production'])
            self.assertEqual(entries[identity]['classification'], 'deferred_legal_boundary')

    def test_historical_product_and_servicing_boundaries(self):
        headings = {
            'atr': ('Points and fees cure', 'Nonprofit creditor exemption', 'PACE escrow and PACE company duties'),
            'cev': ('Periodic collateral inspections',),
            'mla': ('Open-end fee in a billing cycle with no balance', 'Penalties and remedies'),
        }
        for domain, names in headings.items():
            source = (ROOT / f'specs/regimes/issues/{domain}.md').read_text()
            for heading in names:
                with self.subTest(domain=domain, heading=heading):
                    section = source.split('## ' + heading, 1)[1].split('\n## ', 1)[0]
                    self.assertIn('Status: deferred', section)
                    self.assertIn('Specification:', section)

    def test_territory_and_eligibility_boundaries(self):
        from test_terr_evaluator import OutsideConcurrenceTests
        from test_terr_current_reader import D05PolicyTests
        from test_elig_evaluator import ServiceTests, RuralHomeTests
        for cls, method in ((OutsideConcurrenceTests, 'test_the_headquarters_has_no_effect'),
                            (D05PolicyTests, 'test_written_notice_and_affirmative_concurrence'),
                            (ServiceTests, 'test_limit'), (RuralHomeTests, 'test_price')):
            getattr(cls(method), method)()
        source = (ROOT / 'specs/regimes/issues/terr.md').read_text()
        self.assertIn('TERR-COVERAGE does not need the definitions', source)
        self.assertIn('The regime `elig` decides eligibility.', source)

    def test_brr_waiver_path_precedence(self):
        from test_brr_evaluator import BRRTests
        BRRTests('test_waiver_permitted').test_waiver_permitted()
        issue = (ROOT / 'specs/regimes/issues/brr.md').read_text()
        self.assertIn('617.7010(b)-(c)', issue)
        self.assertIn('Counsel confirms', issue)

    def test_pinned_los_trace_issue_reconciliation(self):
        import csv
        from compliance_common.suite_data import verify_release
        verify_release(ROOT)
        catalog = json.loads((ROOT / 'suite_data/catalog/mapping.json').read_bytes())['rows']
        indexed = {(r['repository'], r['id']): r for r in catalog}
        with (ROOT / 'docs/rdd-mapping.csv').open(newline='') as stream:
            mapping = {(r['repository'], r['id']): r for r in csv.DictReader(stream) if r['type'] == 'duty'}
        groups = json.loads((ROOT / 'docs/rdd-evidence/issue-los-traces-11a.json').read_bytes())
        self.assertEqual(sum(map(len, groups.values())), 26)
        for seed, pointers in groups.items():
            for pointer in pointers:
                with self.subTest(seed=seed, pointer=pointer['id']):
                    native = indexed['los', pointer['id']]
                    mapped = mapping['los', pointer['id']]
                    self.assertEqual((native['kind'], native['spec'], native['fact_and_timing_text'], native['test_paths']),
                                     (pointer['kind'], pointer['locator'], pointer['facts_and_timing'], pointer['native_tests']))
                    self.assertEqual((mapped['status'], mapped['evidence'], mapped['reference']),
                                     (pointer['disposition'], pointer['scope_evidence'], ''))
                    self.assertEqual(pointer['disposition'], 'different_scope')


class FZDCitationScope(unittest.TestCase):
    def test_distinct_flood_citation_annotations(self):
        from compliance_common.suite_data import verify_release
        verify_release(ROOT)
        catalog = json.loads((ROOT / 'suite_data/catalog/mapping.json').read_bytes())['rows']
        rows = [r for r in catalog if r['repository'] == 'compliance' and r['domain'] == 'fzd']
        self.assertTrue(rows)
        for row in rows:
            cites = [s.strip() for s in row['citations'].split(';') if s.strip()]
            self.assertEqual(len(cites), len(set(cites)), row['id'])
        row = next(r for r in rows if r['id'] == 'FZD-FORCE-PLACEMENT')
        self.assertEqual(row['citations'], '12 CFR 614.4945(a), notification; 12 CFR 614.4945(a), purchase')
        spec = (ROOT / 'specs/regimes/fzd.md').read_text()
        self.assertIn('cite: "12 CFR 614.4945(a), notification"', spec)
        self.assertIn('cite: "12 CFR 614.4945(a), purchase"', spec)

    def test_borrower_rights_recorded_decision_and_recipient(self):
        from test_brr_evaluator import BRRTests
        for method in ('test_adverse_decision', 'test_decision_recipient'):
            getattr(BRRTests(method), method)()

    def test_audited_policy_and_build_scopes(self):
        import io
        names = ['test_brr_evaluator.BRRTests.test_crc_decision',
         'test_brr_evaluator.BRRTests.test_crc_evaluation',
         'test_brr_evaluator.BRRTests.test_decision_notice',
         'test_ecoa_evaluator.ECOASpecificationTests.test_recipient_rule_runs_for_each_notification_of_action_taken',
         'test_ecoa_prompt_policy.PromptPolicyTests.test_changed_outer_limit_changes_observed_dispatch_result',
         'test_ecoa_prompt_policy.PromptPolicyTests.test_each_changed_policy_and_missing_or_ambiguous_rows',
         'test_ecoa_prompt_policy.PromptPolicyTests.test_released_15_30_and_same_day_boundaries',
         'test_fzd_evaluator.FZDNoticeEscrowAndMonitoringTests.test_seller_assurance_replaces_only_the_borrower_notice',
         'test_hmda_evaluator.HMDAULITests.test_invalid_ulis',
         'test_hpml_evaluator.HPMLCopyTests.test_actual_receipt_date_is_the_delivery_date',
         'test_hpml_evaluator.HPMLObligationTests.test_missing_escrow_is_non_compliant',
         'test_rdd_coverage.OlderSettingPositiveProof.test_d02_courtesy_recorded_and_policy_holds',
         'test_rdd_d08_successor_readers.D08SuccessorReaderTests.test_assigned_issuer_and_independence_are_attested_only',
         'test_rdd_d08_successor_readers.D08SuccessorReaderTests.test_each_selected_policy_changed_missing_ambiguous_and_inactive_holds',
         'test_rdd_d08_successor_readers.D08SuccessorReaderTests.test_successor_lineage_and_retention_are_attested_not_reopening',
         'test_rdd_d20_setting_readers.D20SettingReaders.test_each_changed_missing_and_ambiguous_setting_holds',
         'test_rdd_d20_setting_readers.D20SettingReaders.test_released_policy_and_date_boundary',
         'test_rdd_d22_setting_readers.D22SettingsTests.test_each_selected_setting_changed_missing_or_ambiguous_holds',
         'test_rdd_d22_setting_readers.D22SettingsTests.test_exact_cents_and_allocation',
         'test_rdd_d22_setting_readers.D22SettingsTests.test_preissue_order_and_matching_evidence',
         'test_rdd_d22_setting_readers.D22SettingsTests.test_prior_and_new_are_separate_even_when_purchase_is_zero',
         'test_rdd_duty_evidence.D02NoticePolicyBindingProof.test_formal_courtesy_scope_and_policy_fail_closed',
         'test_respa_evaluator.MonthlyPaymentTests.test_outcomes',
         'test_ybs_evaluator.YBSCatalogTests.test_the_regime_meets_the_second_narrative_contract']
        suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in names)
        result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
        self.assertEqual(result.testsRun, len(names))
        self.assertTrue(result.wasSuccessful(), str(result.errors + result.failures))

    def test_scoped_regulatory_authorities(self):
        import io
        from compliance_common.suite_data import verify_release
        verify_release(ROOT)
        names = ('test_ecoa_evaluator.ECOASpecificationTests.test_prohibited_basis_use_outcomes',
                 'test_respa_evaluator.RESPAContinuityTest.test_federal_connection_business_and_vacant_land_scope',
                 'test_respa_evaluator.StatementTimingTests.test_account_that_is_not_a_loan_condition_has_a_statement_test',
                 'test_respa_evaluator.StatementContentTests.test_form_of_the_statement',
                 'test_trid_evaluator.TRIDScopeAndToleranceTests.test_natural_person_decides_scope')
        suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in names)
        result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
        self.assertEqual(result.testsRun, len(names))
        self.assertTrue(result.wasSuccessful(), str(result.errors + result.failures))
        entries = json.loads((ROOT / 'docs/rdd-evidence/issue-legal-boundaries-11a.json').read_text())
        index = json.loads((ROOT / 'suite_data/authorities/index.json').read_text())
        for entry in entries.values():
            if 'authority_id' in entry:
                self.assertTrue(any(r['source']['id'] == entry['authority_id'] and r['sha256'] == entry['authority_sha256'] for r in index['records']))

    def test_targeted_atr_and_lending_limit_scope(self):
        from test_atr_evaluator import PrepaymentTests
        from test_llim_evaluator import AbundanceOfCautionTests
        PrepaymentTests('test_permitted').test_permitted()
        method = 'test_a_non_guarantee_or_an_unrecorded_kind_keeps_the_liability'
        getattr(AbundanceOfCautionTests(method), method)()

    def test_cev_unpinned_guidance_boundary(self):
        issue = (ROOT / 'specs/regimes/issues/cev.md').read_text().split('## Guidance that the pack does not pin', 1)[1].split('\n## ', 1)[0]
        self.assertIn('It is a proposed rule.', issue)
        self.assertIn('https://www.fca.gov/bank-oversight/guidance-faqs/collateral-evaluations', issue)
        self.assertIn('https://www.fca.gov/template-fca/download/BusinessLoanAppraisalExemption.pdf', issue)
        self.assertIn('Counsel confirms', issue)

    def test_flood_force_placement_and_servicing_scope(self):
        from test_fzd_evaluator import FZDNoticeEscrowAndMonitoringTests
        method = 'test_force_placement_after_a_lapse'
        getattr(FZDNoticeEscrowAndMonitoringTests(method), method)()
        issue = (ROOT / 'specs/regimes/issues/fzd.md').read_text()
        self.assertIn('614.4945', issue)

    def test_auditor_excluded_comparisons(self):
        from test_auditor_evaluator import audit, cross_ids
        cases = {
            'HPML appraisal copy and E-SIGN consent': (('hpml_case', 'appraisal_copy', 'electronic_delivery'), True),
            'BRR notice and E-SIGN consent': (('brr_case', 'electronic_delivery_agreed'), False),
            'YBS program territory': (('ybs_case', 'program_territory'), 'separate-territory'),
            'RESPA open-day calendar': (('respa_case', 'creditor_open_days'), ['su']),
            'RESPA and HMDA reverse mortgage scope': (('respa_case', 'reverse_mortgage_subject_to_1026_33'), True),
            'ECOA and VMI terms in separate events': (('vmi_case', 'monitoring', 'items', 'marital_status', 'terms_valid'), False),
        }
        expected = cross_ids(audit())
        self.assertTrue(expected)
        for label, (path, value) in cases.items():
            def view(loan):
                record = loan
                for key in path[:-1]:
                    record = record.setdefault(key, {})
                record[path[-1]] = value
            with self.subTest(scope=label):
                self.assertEqual(cross_ids(audit(view=view)), expected)

    def test_audited_authority_scopes(self):
        import io
        names = ['test_brr_evaluator.BRRTests.test_a_date_before_the_pack_window_gives_no_pass_for_a_day_count',
         'test_brr_evaluator.BRRTests.test_the_edge_of_the_pack_window',
         'test_esign_evaluator.CoverageTests.test_applies',
         'test_esign_evaluator.CoverageTests.test_does_not_apply',
         'test_fcra_evaluator.CoverageTests.test_adverse_action',
         'test_fcra_evaluator.CoverageTests.test_risk_pricing',
         'test_hmda_evaluator.CurrentHMDAEvidenceTests.test_fig_year_digest_and_changed_limit',
         'test_hmda_evaluator.HMDAAllThirtyEightItemsTests.test_purchased_loan_items',
         'test_hmda_evaluator.HMDAAuditGapTests.test_the_missing_temporary_financing_fact_cites_no_paragraph_without_an_authority',
         'test_hmda_evaluator.HMDACoverageTests.test_agricultural_and_business_purpose_exclusions',
         'test_hmda_evaluator.HMDACoverageTests.test_each_excluded_transaction',
         'test_vmi_evaluator.VMIItemTests.test_declined_ethnicity_race_sex_need_observation_or_surname',
         'test_vmi_evaluator.VMILimitTests.test_another_permission_needs_a_reviewer']
        suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in names)
        result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
        self.assertEqual(result.testsRun, len(names))
        self.assertTrue(result.wasSuccessful(), str(result.errors + result.failures))

    def test_fzd_servicer_s1_recorded_and_missing(self):
        from compliance_mcp.fzd import evaluate_fzd
        from test_fzd_evaluator import case, outcomes
        self.assertTrue((ROOT / 'specs/regimes/fzd.md').is_file())
        known = evaluate_fzd(case(sfha={'in_sfha': True}, fema_servicer_notice={'given': False}))
        self.assertEqual(outcomes(known)['FZD-APPLICABILITY'], 'unable_to_determine')
        self.assertEqual(outcomes(known)['FZD-SERVICER-IDENTITY'], 'not_satisfied')
        self.assertEqual(known['compliance_result'], 'Non-Compliant')
        missing = evaluate_fzd(case(sfha={'in_sfha': True}, fema_servicer_notice={}))
        self.assertEqual(outcomes(missing)['FZD-SERVICER-IDENTITY'], 'unable_to_determine')
        self.assertNotEqual(missing['compliance_result'], 'Non-Compliant')

    def test_auditor_prompt_and_ecoa_clock_scopes(self):
        from test_builder_contract import BodyTests
        from test_ecoa_evaluator import ECOASpecificationTests
        a = 'test_the_standard_blocks_are_true_for_the_auditor_and_for_an_authority_with_no_quote'
        b = 'test_p4_denial_with_no_completed_application_date_has_two_last_days'
        getattr(BodyTests(a), a)()
        getattr(ECOASpecificationTests(b), b)()

    def test_private_insurance_and_preemption_scopes(self):
        from test_fzd_evaluator import FZDInsuranceTests
        from test_mla_evaluator import MLARolloverAndPreemptionTest
        first = 'test_private_and_mutual_aid_policies_need_their_conditions'
        second = 'test_preemption_keeps_missing_state_law_open'
        getattr(FZDInsuranceTests(first), first)()
        getattr(MLARolloverAndPreemptionTest(second), second)()

    def test_trid_vmi_partial_scopes(self):
        import io
        names = ['test_trid_evaluator.TRIDTimingTests.test_saturday_holiday_and_its_observed_friday_for_the_specific_business_days',
         'test_trid_evaluator.TRIDSpecificationTests.test_timeshare_drops_only_the_seven_day_rule',
         'test_vmi_evaluator.VMIItemTests.test_any_item_not_requested_is_a_deficiency']
        suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in names)
        result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
        self.assertEqual(result.testsRun, len(names))
        self.assertTrue(result.wasSuccessful(), str(result.errors + result.failures))

    def test_borrower_rights_and_mla_authority_scopes(self):
        import io
        names = ['test_brr_evaluator.BRRContinuityTests.test_crc_is_per_borrower_and_uses_pack_limit',
         'test_mla_evaluator.CoverageTests.test_exception',
         'test_mla_evaluator.DisclosureTests.test_mapr_statement_and_payment_obligation',
         'test_mla_evaluator.DisclosureTests.test_timing_oral_in_person',
         'test_mla_evaluator.DisclosureTests.test_timing_regulation_z_later_time',
         'test_mla_evaluator.DisclosureTests.test_toll_free_number',
         'test_mla_evaluator.MLARolloverAndPreemptionTest.test_preemption_keeps_missing_state_law_open',
         'test_mla_evaluator.ProhibitionTests.test_account_access',
         'test_mla_evaluator.ProhibitionTests.test_allotment',
         'test_mla_evaluator.ProhibitionTests.test_terms',
         'test_mla_evaluator.ProhibitionTests.test_vehicle_title',
         'test_mla_evaluator.StatusTests.test_safe_harbor']
        suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in names)
        result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
        self.assertEqual(result.testsRun, len(names))
        self.assertTrue(result.wasSuccessful(), str(result.errors + result.failures))

    def test_atr_respa_and_elig_partial_scopes(self):
        import io
        names = ( 'test_atr_evaluator.AbilityTests.test_dti', 'test_atr_evaluator.QualifiedMortgageTests.test_payments',
                  'test_respa_evaluator.DisclosureTimingTests.test_telephone_referral',
                  'test_respa_evaluator.RequiredUseTests.test_conflicting_facts_need_review',
                  'test_elig_evaluator.BorrowerTests.test_farmer',
                  'test_elig_evaluator.CurrentD15Tests.test_processing_boundary_on_the_sealed_snapshot')
        suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in names)
        result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
        self.assertEqual(result.testsRun, len(names))
        self.assertTrue(result.wasSuccessful(), str(result.errors + result.failures))

    def test_referral_off_file_boundary(self):
        from test_respa_evaluator import RESPACurrentEvidenceTests
        method = 'test_referral_and_service_are_distinct'
        getattr(RESPACurrentEvidenceTests(method), method)()

    def test_remaining_exact_policy_settings(self):
        import io
        names = ['test_rdd_d04_fresh_event_setting.FreshEventSelectionTests.test_fresh_consent_event_selects_half_open_date_row',
         'test_rdd_d04_fresh_event_setting.FreshEventSelectionTests.test_scoped_affirmative_new_record_and_order_are_required',
         'test_rdd_d05_setting_readers.D05SettingsTests.test_dated_charter_and_search_scope',
         'test_rdd_d05_setting_readers.D05SettingsTests.test_each_peer_action_and_silence',
         'test_rdd_d05_setting_readers.D05SettingsTests.test_each_selected_setting_changed_missing_or_ambiguous_holds',
         'test_rdd_d13_setting_readers.D13SettingReaderTests.test_each_policy_changed_missing_ambiguous_and_inactive_holds',
         'test_rdd_d13_setting_readers.D13SettingReaderTests.test_no_exemption_claim_and_draft_are_attested_not_entitlement',
         'test_rdd_d18_setting_readers.D18SettingsTests.test_actual_presumed_and_unrecorded_receipts_remain_distinct',
         'test_rdd_d18_setting_readers.D18SettingsTests.test_each_selected_setting_changed_missing_or_ambiguous_holds',
         'test_rdd_d25_adoption.AdoptionTests.test_active_origination_and_historical_hold',
         'test_rdd_d25_adoption.AdoptionTests.test_changed_missing_duplicate_and_native_cutoff',
         'test_rdd_ybs_setting_readers.YbsSettingReaders.test_each_changed_missing_and_ambiguous_setting_is_rejected',
         'test_rdd_ybs_setting_readers.YbsSettingReaders.test_released_settings_produce_native_result',
         'test_timing_current_reader.CreditorDayTests.test_changed_missing_and_ambiguous_setting_holds',
         'test_timing_current_reader.CreditorDayTests.test_weekday_weekend_and_attested_closure']
        suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in names)
        result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
        self.assertEqual(result.testsRun, len(names))
        self.assertTrue(result.wasSuccessful(), str(result.errors + result.failures))

    def test_other_needs_policy_scoped_baseline_and_mutation(self):
        from test_elig_evaluator import CurrentD15Tests
        from test_rdd_farm_current_settings import EligDatedPolicyTests
        CurrentD15Tests('test_part_time_and_other_needs_evidence').test_part_time_and_other_needs_evidence()
        EligDatedPolicyTests('test_missing_and_mutated_values_hold').test_missing_and_mutated_values_hold()

    def test_brr_d01_policy_changed_value_and_committee_dispatch(self):
        from test_brr_evaluator import BRRTests
        for method in ('test_current_policy_changes_use_release_value', 'test_current_outer_control_and_actual_committee_event'):
            getattr(BRRTests(method), method)()

    def test_remaining_policy_binding_scopes(self):
        import io
        names = ['test_rdd_d04_fresh_event_setting.FreshEventSelectionTests.test_fresh_consent_event_selects_half_open_date_row',
         'test_rdd_d04_fresh_event_setting.FreshEventSelectionTests.test_scoped_affirmative_new_record_and_order_are_required',
         'test_rdd_duty_evidence.D16D18PolicyBindingProof.test_d18_selected_policies_and_explicit_matched_route',
         'test_rdd_mortgage_current_settings.HPMLPolicyTests.test_conflicting_limit_does_not_support_policy',
         'test_rdd_mortgage_current_settings.HPMLPolicyTests.test_current_policy_facts_are_committed_and_hold_independently',
         'test_rdd_mortgage_current_settings.HPMLPolicyTests.test_policy_clocks_are_transaction_dates_not_review_date',
         'test_rdd_notice_current_settings.D23SelectionTests.test_each_policy_mutation_and_missing_window_holds',
         'test_rdd_notice_current_settings.FCRAOtherSelectionTests.test_proxy_and_tier_mutation_and_missing_selection']
        suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in names)
        result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
        self.assertEqual(result.testsRun, len(names))
        self.assertTrue(result.wasSuccessful(), str(result.errors + result.failures))

    def test_hpml_exception_independent_evidence(self):
        from test_hpml_evaluator import HPMLBoundaryTests
        method = 'test_rdd_current_appraisal_and_escrow_use_separate_evidence'
        getattr(HPMLBoundaryTests(method), method)()

    def test_cross_domain_recorded_fact_and_policy_scopes(self):
        import io
        names = ['test_auditor_evaluator.AuditorEsignRespaTests.test_consent_facts_that_agree_are_satisfied',
         'test_auditor_evaluator.AuditorEsignRespaTests.test_consent_facts_that_differ_are_not_satisfied',
         'test_auditor_evaluator.AuditorEsignTridTests.test_a_consent_on_or_before_the_first_electronic_delivery_is_satisfied',
         'test_auditor_evaluator.AuditorEsignTridTests.test_a_consent_that_was_not_given_is_not_satisfied',
         'test_auditor_evaluator.AuditorMaritalTests.test_a_community_property_fact_that_differs_is_not_satisfied',
         'test_auditor_evaluator.AuditorMaritalTests.test_a_credit_type_that_differs_is_not_satisfied',
         'test_auditor_evaluator.AuditorMaritalTests.test_facts_that_agree_are_satisfied',
         'test_rdd_d04_fresh_event_setting.FreshEventSelectionTests.test_fresh_consent_event_selects_half_open_date_row',
         'test_rdd_d04_setting_readers.D04SettingsTests.test_each_selected_setting_changed_missing_or_ambiguous_holds',
         'test_rdd_d04_setting_readers.D04SettingsTests.test_withdrawal_suppression_from_receipt_and_recorded_send',
         'test_rdd_notice_current_settings.D23SelectionTests.test_each_policy_mutation_and_missing_window_holds',
         'test_trid_evaluator.TRIDContinuityTests.test_2027_receipt_presumption_and_actual_evidence']
        suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in names)
        result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
        self.assertEqual(result.testsRun, len(names))
        self.assertTrue(result.wasSuccessful(), str(result.errors + result.failures))

    def test_live_disposition_and_proof_cannot_be_forged(self):
        import csv
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / 'plans/rdd-review').mkdir(parents=True)
            (root / 'docs').mkdir()
            for name in ('suite_data', 'tests', 'specs', 'compliance_mcp'):
                (root / name).symlink_to(ROOT / name, target_is_directory=True)
            (root / 'docs/rdd-evidence').symlink_to(ROOT / 'docs/rdd-evidence', target_is_directory=True)
            for name in ('rdd-issues.json', 'rdd-issues.csv', 'rdd-mapping.csv'):
                shutil.copyfile(ROOT / 'docs' / name, root / 'docs' / name)
            path = root / 'docs/rdd-issues.csv'
            with path.open(newline='') as stream:
                reader = csv.DictReader(stream)
                fields, original = reader.fieldnames, list(reader)
            for seed, field, value in (('ATR-004', 'live_disposition', 'policy_implemented'),
                                       ('BRR-006', 'live_evidence', '')):
                rows = [dict(row) for row in original]
                next(row for row in rows if row['id'] == seed)[field] = value
                with path.open('w', newline='') as stream:
                    writer = csv.DictWriter(stream, fields, lineterminator='\n')
                    writer.writeheader()
                    writer.writerows(rows)
                with self.subTest(seed=seed), self.assertRaises(ValueError):
                    check_document(root)

    def test_hpml_insured_and_hmda_collection_case_boundaries(self):
        import copy
        from compliance_common import review_wire as wire
        lock = wire.verify_release(ROOT)
        validators = wire._wire_contract(lock['contract_version'])
        vectors = wire.loads((wire.DATA / 'vectors/domain-cases.json').read_bytes())['domains']
        entries = json.loads((ROOT / 'docs/rdd-evidence/issue-selected-case-boundaries-11a.json').read_text())
        self.assertEqual(set(entries), {'HPML-004', 'HMDA-014'})
        for seed, entry in entries.items():
            base = next(x['complete']['case'] for x in vectors if x['domain'] == entry['domain'])
            wire._validate(entry['domain'], base, validators)
            for injection in entry['injections']:
                with self.subTest(seed=seed, path=injection['path']):
                    value = copy.deepcopy(base)
                    target = value
                    for part in injection['path'][:-1]:
                        target = target.setdefault(part, {})
                    target[injection['path'][-1]] = injection['value']
                    with self.assertRaises(wire.ContractError):
                        wire._validate(entry['domain'], value, validators)
        from test_rdd_mortgage_current_settings import HPMLPolicyTests
        HPMLPolicyTests('test_current_policy_facts_are_committed_and_hold_independently').test_current_policy_facts_are_committed_and_hold_independently()

    def test_hpml_recorded_product_and_county_source(self):
        from test_rdd_mortgage_current_settings import HPMLPolicyTests
        self.assertTrue((ROOT / 'compliance_mcp/hpml/current.py').is_file())
        for method in ('test_held_march_apor_can_prove_recorded_product_and_date',
                       'test_county_source_requires_exact_released_official_record'):
            getattr(HPMLPolicyTests(method), method)()

    def test_respa_vacant_land_continuity_and_native_scope(self):
        from compliance_common.rdd_continuity import select_setting_with_continuity
        from test_respa_evaluator import VacantLandTests
        entry = json.loads((ROOT / 'docs/rdd-evidence/issue-reconciled-authorities-11a.json').read_text())['RESPA-004']
        selected = select_setting_with_continuity(ROOT, entry['continuity_key'], '2027-03-03')
        self.assertEqual(selected['value']['vacant_land_years'], '2')
        self.assertTrue(entry['counsel_review_required_before_production'])
        VacantLandTests('test_outcomes').test_outcomes()

    def test_brr_flood_off_file_scope_and_recorded_behavior(self):
        import copy
        from compliance_common import review_wire as wire
        from test_brr_evaluator import BRRTests
        from test_fzd_evaluator import FZDInsuranceTests
        lock = wire.verify_release(ROOT)
        validators = wire._wire_contract(lock['contract_version'])
        vectors = wire.loads((wire.DATA / 'vectors/domain-cases.json').read_bytes())['domains']
        for domain, path, value in (('brr', ('decision_notice', 'designated_applicant'), 'ref-applicant'),
                                    ('brr', ('decision_notice', 'original_or_copy'), 'original'),
                                    ('fzd', ('insurance', 'private_policy_offer_refused'), True)):
            with self.subTest(domain=domain, path=path):
                case = copy.deepcopy(next(x['complete']['case'] for x in vectors if x['domain'] == domain))
                wire._validate(domain, case, validators)
                target = case
                for part in path[:-1]:
                    target = target.setdefault(part, {})
                target[path[-1]] = value
                with self.assertRaises(wire.ContractError):
                    wire._validate(domain, case, validators)
        from compliance_mcp.brr import evaluate_brr
        from compliance_mcp.brr.current import evaluate_brr_current
        from test_brr_evaluator import case as brr_case, outcomes as brr_outcomes
        for changes, expected in (({'decision': 'denied'}, 'applies'),
                                  ({'approved_amount': 90000}, 'applies'), ({}, 'does_not_apply')):
            native = brr_case(**changes)
            self.assertFalse(any('complet' in key for key in native))
            self.assertEqual(brr_outcomes(evaluate_brr(native))['BRR-ADVERSE-DECISION'], expected)
            native.update(application_date='2027-03-05', decision_date='2027-03-20', review_date='2027-04-05')
            policy = evaluate_brr_current(native, {})['policy']
            self.assertEqual((policy['decision_target'], policy['outer_control']),
                             ('unable_to_determine', 'unable_to_determine'))
        for method in ('test_adverse_decision', 'test_current_policy_changes_use_release_value'):
            getattr(BRRTests(method), method)()
        name = 'test_private_and_mutual_aid_policies_need_their_conditions'
        getattr(FZDInsuranceTests(name), name)()
        from compliance_mcp.fzd import evaluate_fzd
        from test_fzd_evaluator import case as fzd_case, outcomes as fzd_outcomes
        coverage = fzd_case()
        coverage['insurance']['type'] = 'private_compliant'
        self.assertEqual(fzd_outcomes(evaluate_fzd(coverage))['FZD-INSURANCE'], 'satisfied')
        coverage['insurance']['coverage_amount'] = 249999.99
        self.assertEqual(fzd_outcomes(evaluate_fzd(coverage))['FZD-INSURANCE'], 'not_satisfied')

    def test_hmda_supplied_amount_and_mla_recorded_rollover_scope(self):
        from compliance_mcp.hmda import evaluate_hmda
        from compliance_common.rdd_continuity import select_setting_with_continuity
        from test_hmda_evaluator import case, items
        from test_mla_evaluator import ProhibitionTests, MLARolloverAndPreemptionTest
        for action in ('originated', 'purchased'):
            for reported, expected in ((425000, 'satisfied'), (425001, 'not_satisfied')):
                with self.subTest(action=action, reported=reported):
                    native = case(action_taken=action)
                    native['lar']['loan_amount'] = reported
                    self.assertEqual(items(evaluate_hmda(native))['7'], expected)
            missing = case(action_taken=action)
            del missing['lar']['loan_amount']
            self.assertEqual(items(evaluate_hmda(missing))['7'], 'unable')
        self.assertIsNotNone(select_setting_with_continuity(ROOT, 'hmda.lar.native_item_table', '2027-03-03'))
        self.assertIsNotNone(select_setting_with_continuity(ROOT, 'mla.compliance_dates', '2027-03-03'))
        ProhibitionTests('test_rollover').test_rollover()
        method = 'test_rollover_requires_matched_covered_credit'
        getattr(MLARolloverAndPreemptionTest(method), method)()

    def test_reconciled_authority_source_pins_and_scope(self):
        from compliance_common.suite_data import verify_release
        from compliance_common.rdd_continuity import select_setting_with_continuity
        verify_release(ROOT)
        entries = json.loads((ROOT / 'docs/rdd-evidence/issue-reconciled-authorities-11a.json').read_text())
        records = json.loads((ROOT / 'suite_data/authorities/index.json').read_text())['records']
        for seed, entry in entries.items():
            with self.subTest(seed=seed):
                self.assertTrue(entry['counsel_review_required_before_production'])
                self.assertIn('.gov/', entry['source_url'])
                if 'authority_id' in entry:
                    self.assertTrue(any(r['source']['id'] == entry['authority_id'] and r['sha256'] == entry['authority_sha256'] for r in records))
                if 'continuity_key' in entry:
                    self.assertIsNotNone(select_setting_with_continuity(ROOT, entry['continuity_key'], '2027-03-03'))
