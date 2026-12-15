"""Combined HMDA, RESPA and MLA release evidence."""
import csv
import json
from pathlib import Path
import unittest

from compliance_common.rdd_continuity import select_setting_with_continuity
ROOT = Path(__file__).resolve().parents[1]


class OtherFamilyTests(unittest.TestCase):
    def test_exact_child_ledgers(self):
        def read(path):
            with (ROOT / 'docs' / path).open(newline='') as f:
                return list(csv.DictReader(f))
        children = read('rdd-hmda.csv') + read('rdd-respa-mla.csv')
        combined = read('rdd-other.csv')
        self.assertEqual(len(children), 52)
        self.assertEqual(len({row['seed'] for row in combined}), 52)
        for row in children:
            found = next(x for x in combined if x['seed'] == row['seed'])
            self.assertTrue(all(found[k] == v for k, v in row.items()))

    def test_hmda_bounded_native_reference_selection(self):
        settings = json.loads((ROOT / 'suite_data/config/lending.json').read_bytes())['settings']
        keys = ('hmda.appendix_b.native_categories', 'hmda.lar.native_item_table', 'hmda.lar.native_validation_limits')
        for key in keys:
            original = next(x for x in settings if x['key'] == key)['rows'][0]
            historic = select_setting_with_continuity(ROOT, key, original['start'])
            selected = select_setting_with_continuity(ROOT, key, '2027-03-03')
            self.assertEqual(historic['source'], 'foundation')
            self.assertEqual(selected['source'], 'continuity')
            self.assertEqual(selected['value'], original['value'])
            self.assertEqual(selected['row']['authority_class'], 'regulatory_alignment_policy')
            self.assertIsNone(select_setting_with_continuity(ROOT, key, '2028-03-03'))

    def test_mla_simultaneous_settings(self):
        for key in ('mla.mapr.maximum', 'mla.covered_borrower.safe_harbor_timing', 'mla.compliance_dates'):
            self.assertIsNotNone(select_setting_with_continuity(ROOT, key, '2027-03-03'), key)


def load_tests(loader, standard, pattern):
    cases = [
      'test_hmda_evaluator.HmdaContinuityDemoTests.test_demo_profile_does_not_fill_filing_evidence',
      'test_hmda_evaluator.HmdaContinuityDemoTests.test_continuity_evaluation_and_missing_wire_evidence',
      'test_hmda_evaluator.HmdaContinuityDemoTests.test_changed_continuity_threshold_changes_coverage',
      'test_hmda_evaluator.HmdaContinuityDemoTests.test_fig_parity_pinned_artifacts_and_drift',
      'test_hmda_evaluator.CurrentHMDAEvidenceTests.test_institution_year_actual_job_and_specialist_reviews',
      'test_mla_evaluator.MLAContinuityTest.test_march_selection_threshold_and_missing',
      'test_mla_evaluator.MLAContinuityTest.test_march_status_and_complete_mapr_evidence',
      'test_mla_evaluator.MLARolloverAndPreemptionTest.test_preemption_keeps_missing_state_law_open',
      'test_mla_evaluator.MLAMinimalEvidenceTest.test_missing_off_file_evidence_is_structured_hold',
      'test_mla_evaluator.MLACurrentEvidenceTests.test_2027_and_source_or_cap_drift_hold',
      'test_respa_evaluator.RESPACurrentEvidenceTests.test_counseling_is_independent_of_referral_and_obeys_age',
      'test_respa_evaluator.RESPAContinuityTest.test_lender_volume_boundary_changed_and_missing',
      'test_respa_evaluator.RESPAContinuityTest.test_federal_connection_business_and_vacant_land_scope',
      'test_respa_evaluator.RESPAContinuityTest.test_current_counseling_and_off_file_referral',
      'test_respa_evaluator.RESPAMinimalEvidenceTest.test_missing_off_file_evidence_is_structured_hold',
      'test_ybs_evaluator.YBSSpecificationTests.test_age_35_and_364_days_is_young_and_the_36th_birthday_is_not',
      'test_ybs_evaluator.YBSSpecificationTests.test_combined_small_income_cent_boundaries_and_order',
      'test_hpml_evaluator.HPMLCopyTests.test_probe_p7_copy_not_yet_due_has_no_missing_fact',
      'test_hpml_evaluator.HPMLSpreadFactTests.test_probe_f13_supplied_limit_below_the_baseline_above_the_baseline',
    ]
    for name in cases:
        standard.addTests(loader.loadTestsFromName(name))
    return standard
