"""The dated resale setting controls the current second-appraisal screen."""
import copy
import unittest
from unittest.mock import patch
from compliance_mcp.hpml.current import release_settings
from compliance_mcp.hpml.rules import evaluate_hpml_current
import test_hpml_evaluator as fixture

KEY = 'hpml.resale_appraisal_conditions'


class HpmlResaleReader(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lock, cls.settings = release_settings()
        cls.case = fixture.case(rate_set_date='2026-10-07', units=1,
            pricing_product={'amortization_type': 'fixed', 'term_years': 30},
            apor_reference={**fixture.REF, 'table_date': '2026-10-01', 'source': 'synthetic'},
            second_appraisal=fixture.flip(seller_acquisition_date='2026-09-01',
                consumer_agreement_date='2026-10-07', seller_acquisition_price=100000,
                consumer_agreement_price=111000, prior_sale_source_documents=True, appraisals=None))

    def outcome(self, settings, case=None):
        with patch('compliance_mcp.hpml.current.release_settings', return_value=(self.lock, settings)):
            result = evaluate_hpml_current(self.case if case is None else case)
        return fixture.outcomes(result)['HPML-APPRAISAL-SECOND']

    def test_changed_threshold_affects_native_result(self):
        self.assertEqual(self.outcome(copy.deepcopy(self.settings)), 'unable_to_determine')
        changed = copy.deepcopy(self.settings)
        changed[KEY]['rows'][0]['value'][0]['increase_percent'] = '15'
        self.assertEqual(self.outcome(changed), 'does_not_apply')

    def test_missing_ambiguous_and_outside_window_are_held(self):
        for mode in ('missing', 'ambiguous', 'outside'):
            changed = copy.deepcopy(self.settings)
            if mode == 'missing': changed[KEY]['rows'].clear()
            elif mode == 'ambiguous': changed[KEY]['rows'].append(copy.deepcopy(changed[KEY]['rows'][0]))
            else: changed[KEY]['rows'][0]['start'] = '2026-10-08'
            with self.subTest(mode=mode):
                self.assertEqual(self.outcome(changed), 'unable_to_determine')
        missing_date = copy.deepcopy(self.case)
        missing_date['second_appraisal'].pop('consumer_agreement_date')
        self.assertEqual(self.outcome(copy.deepcopy(self.settings), missing_date), 'unable_to_determine')
