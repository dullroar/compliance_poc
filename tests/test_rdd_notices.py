"""Combined notice-family evidence and independent privacy boundaries."""
import copy
import csv
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class NoticeFamilyTests(unittest.TestCase):
    def test_ledger_preserves_all_child_evidence(self):
        def rows(name):
            with (ROOT / 'docs' / name).open(newline='') as f:
                return list(csv.DictReader(f))
        children = rows('rdd-regulation-b.csv') + rows('rdd-report-consent.csv')
        merged = rows('rdd-notices.csv')
        self.assertEqual(len(children), 69)
        self.assertEqual(len({r['seed'] for r in merged}), 69)
        for row in children:
            found = next(r for r in merged if r['seed'] == row['seed'])
            self.assertTrue(all(found[k] == v for k, v in row.items()))

    def test_per_person_notice_and_withdrawal_are_independent(self):
        from compliance_mcp.fcra.current import evaluate_d18_case
        from compliance_mcp.esign.current import evaluate_d04_scope
        from test_fcra_evaluator import CurrentD18Tests
        from test_esign_evaluator import CurrentD04Tests
        fcra = CurrentD18Tests().evidence()
        esign = CurrentD04Tests().evidence()
        baseline = evaluate_d18_case(fcra)
        self.assertEqual(evaluate_d04_scope(esign)['policy']['suppression'], 'met')
        changed = copy.deepcopy(esign)
        changed['withdrawals'][0]['effect_verified'] = False
        self.assertEqual(evaluate_d04_scope(changed)['policy']['suppression'], 'review')
        self.assertEqual(evaluate_d18_case(fcra), baseline)
        changed_fcra = copy.deepcopy(fcra)
        changed_fcra['consumers'][0]['notice']['recipient_id'] = 'other'
        self.assertEqual(evaluate_d18_case(changed_fcra)['consumers'][0]['risk_pricing_route'], 'review')
        self.assertEqual(evaluate_d04_scope(esign)['policy']['suppression'], 'met')

    def test_vmi_missing_population_is_separate_evidence_gap(self):
        from compliance_mcp.vmi.current import review_inquiry_context
        from test_vmi_evaluator import VMICurrentContextTests
        evidence = VMICurrentContextTests().evidence()
        self.assertEqual(review_inquiry_context(evidence)['outcome'], 'supported')
        evidence['expected_applicants'] = 2
        result = review_inquiry_context(evidence)
        self.assertEqual(result['outcome'], 'review_required')
        self.assertNotIn('private-answer', str(result))


def load_tests(loader, standard, pattern):
    cases = [
      'test_ecoa_evaluator.ECOAValuationCurrentTests.test_scope_notice_and_copy_timeliness_with_synthetic_window',
      'test_ecoa_evaluator.ECOAValuationCurrentTests.test_copy_versions_late_prompt_and_electronic_consent',
      'test_ecoa_evaluator.ECOAValuationCurrentTests.test_copy_not_due_and_nonclosing_prompt_uncertainty',
      'test_ecoa_evaluator.ECOAValuationCurrentTests.test_acquired_source_drift_fails_closed',
      'test_ecoa_evaluator.ECOAValuationCurrentTests.test_counteroffer_written_policy_and_independent_legal_clock',
      'test_ecoa_evaluator.ECOAContinuityCalendarTest.test_creditor_open_and_specific_clocks_diverge_on_saturday',
      'test_ecoa_evaluator.ECOACurrentLegalClockTest.test_selected_action_clock_and_historical_entry_point',
      'test_fcra_evaluator.CurrentD18Tests.test_score_notice_per_consumer_and_report_purpose',
      'test_fcra_evaluator.CurrentContinuityFCRATests.test_per_person_purpose_and_notice',
      'test_fcra_evaluator.CurrentContinuityFCRATests.test_authenticated_person_purpose_and_notice_lineage',
      'test_fcra_evaluator.CurrentContinuityFCRATests.test_authenticated_use_holds_malformed_and_missing_settings',
      'test_esign_evaluator.CurrentD04Tests.test_withdrawal_queue_and_fresh_consent',
      'test_esign_evaluator.CurrentD04Tests.test_same_time_and_consumer_scope_are_not_guessed',
      'test_esign_evaluator.CurrentContinuityESignTests.test_consent_withdrawal_and_paper_trigger',
      'test_esign_evaluator.CurrentContinuityESignTests.test_authenticated_agreement_and_transition_lineage',
      'test_vmi_evaluator.VMICurrentContextTests.test_each_applicant_and_lawful_marital_basis',
      'test_vmi_evaluator.VMICurrentContextTests.test_protected_answer_rejected_and_policy_drift_fails_closed',
      'test_vmi_evaluator.VMICurrentContinuityTest.test_selected_limit_and_protected_answer_exclusion',
      'test_ybs_evaluator.YBSSpecificationTests.test_age_35_and_364_days_is_young_and_the_36th_birthday_is_not',
      'test_ybs_evaluator.YBSSpecificationTests.test_combined_small_income_cent_boundaries_and_order',
      'test_hpml_evaluator.HPMLCopyTests.test_probe_p7_copy_not_yet_due_has_no_missing_fact',
      'test_hpml_evaluator.HPMLSpreadFactTests.test_probe_f13_supplied_limit_below_the_baseline_above_the_baseline',
    ]
    for case in cases:
        standard.addTests(loader.loadTestsFromName(case))
    return standard
