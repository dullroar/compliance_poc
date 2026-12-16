"""Cross-family collateral proofs against the released March evidence."""
import copy
import csv
from decimal import Decimal
from pathlib import Path
import unittest

from compliance_common import review, review_wire as wire

ROOT = Path(__file__).resolve().parents[1]


class CollateralFamilyTests(unittest.TestCase):
    def test_ledger_preserves_each_source_row(self):
        def read(name):
            with (ROOT / 'docs' / name).open(newline='') as stream:
                return list(csv.DictReader(stream))
        source = read('rdd-ybs.csv') + read('rdd-valuation-flood.csv')
        merged = read('rdd-collateral.csv')
        self.assertEqual(len(source), 63)
        self.assertEqual(len({row['seed'] for row in merged}), 63)
        self.assertEqual({r['seed'] for r in source}, {r['seed'] for r in merged})
        for row in source:
            found = next(item for item in merged if item['seed'] == row['seed'])
            self.assertTrue(all(found[key] == value for key, value in row.items()))

    def test_march_wire_income_three_cent_boundaries(self):
        vector = wire.loads((wire.DATA / 'vectors/exchange-1.1.json').read_bytes())['examiner']['request']
        lock = wire.verify_release(wire.ROOT)
        for amount, expected in [('349999.99', 'eligible'), ('350000.00', 'not_eligible'), ('350000.01', 'not_eligible')]:
            request = copy.deepcopy(vector)
            request.update(bundle_digest=lock['bundle_id'], config_digest=lock['config_sha256'])
            request['cases'][5]['supplement']['income'][0]['sources'][0]['amount'] = Decimal(amount)
            request['input_digest'] = wire.input_digest(request)
            result = review.dispatch(wire.canonical(request))
            ybs = next(x for x in result['domains'] if x['domain'] == 'ybs')
            self.assertEqual(ybs['state'], 'evaluated')
            rule = next(x for x in ybs['decision']['rule_results'] if x['rule_id'] == 'YBS-CASE-SMALL-OBLIGORS')
            self.assertEqual(rule['outcome'], expected)


def load_tests(loader, standard, pattern):
    # Re-run actual protected native and wire cases inside the family gate.
    cases = [
        'test_ybs_evaluator.YBSSpecificationTests.test_age_35_and_364_days_is_young_and_the_36th_birthday_is_not',
        'test_ybs_evaluator.YBSSpecificationTests.test_combined_small_income_cent_boundaries_and_order',
        'test_ybs_evaluator.YBSCurrentEvidenceTests.test_current_aggregate_cent_boundaries',
        'test_ybs_evaluator.YBSCurrentEvidenceTests.test_deduplicates_and_holds_conflicting_source_and_missing_approval',
        'test_ybs_evaluator.YBSCurrentEvidenceTests.test_source_overlap_affects_case_not_person_facts',
        'test_ybs_evaluator.YBSCurrentEvidenceTests.test_income_policy_mutation_and_missing_proof',
        'test_ybs_wire.YbsWireTests.test_actual_income_boundary_and_missing_review',
        'test_ybs_wire.YbsWireTests.test_young_missing_from_wire_is_not_described_as_missing_in_native_record',
        'test_ybs_wire.YbsWireTests.test_native_mapping_holds_conflicting_shared_source',
        'test_cev_evaluator.CEVCurrentThresholdTests.test_dated_cents_and_distinct_thresholds',
        'test_cev_evaluator.CEVCurrentThresholdTests.test_revision_d08_material_and_independent_clerical_review',
        'test_cev_evaluator.CEVCurrentThresholdTests.test_isolated_registry_mutation',
        'test_cev_current_successor.MaterialSuccessorTests.test_missing_changed_lineage_and_independence_hold',
        'test_hvcre_evaluator.HVCRECurrentTableTests.test_dated_category_boundaries_and_absence',
        'test_hvcre_evaluator.HVCRECurrentTableTests.test_legal_and_adoption_dates_remain_distinct',
        'test_hvcre_evaluator.HVCRECurrentTableTests.test_registry_category_mutation',
        'test_fzd_evaluator.FZDCurrentExceptionTests.test_current_notice_and_property_evidence',
        'test_fzd_evaluator.FZDCurrentExceptionTests.test_notice_target_mutation_and_native_schema_gap',
        'test_fzd_current_notice.CurrentNoticeTests.test_ten_and_nine_days_remain_policy_and_review',
        'test_fzd_current_notice.CurrentNoticeTests.test_matched_receipt_and_chronology_required',
        'test_fzd_amount_reconstruction.AmountTests.test_fca_example_and_cent_shortfall',
        'test_fzd_amount_reconstruction.AmountTests.test_absent_or_unproved_facts_do_not_establish_coverage',
        'test_hpml_evaluator.HPMLCopyTests.test_probe_p7_copy_not_yet_due_has_no_missing_fact',
        'test_hpml_evaluator.HPMLSpreadFactTests.test_probe_f13_supplied_limit_below_the_baseline_above_the_baseline',
    ]
    for name in cases:
        standard.addTests(loader.loadTestsFromName(name))
    return standard
