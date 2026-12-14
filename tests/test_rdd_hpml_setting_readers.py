"""Current HPML settings use dated values and hold unavailable records."""
import copy
import unittest
from unittest.mock import patch
from compliance_mcp.hpml.current import release_settings
from compliance_mcp.hpml.rules import evaluate_hpml_current
import test_hpml_evaluator as fixture

KEYS = ('hpml.rate_spread_thresholds', 'hpml.appraisal.small_loan_exemption')


class HpmlSettingReaders(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lock, cls.settings = release_settings()
        cls.case = fixture.case(rate_set_date='2026-10-07', consummation_date='2027-01-04',
            principal_obligation=35000, units=1, pricing_product={'amortization_type': 'fixed', 'term_years': 30},
            apr=7.75, apor_reference={**fixture.REF, 'table_date': '2026-10-01', 'source': 'synthetic'},
            appraisal_exemption='small_credit_amount', appraisal_exemption_documented=True)

    def evaluate(self, settings, case=None):
        with patch('compliance_mcp.hpml.current.release_settings', return_value=(self.lock, settings)):
            return evaluate_hpml_current(self.case if case is None else case)

    def test_released_and_changed_numeric_values_affect_native_results(self):
        baseline = self.evaluate(copy.deepcopy(self.settings))
        self.assertEqual(baseline['final_classification'], 'HPML')
        self.assertEqual(fixture.outcomes(baseline)['HPML-APPRAISAL'], 'does_not_apply')
        changed = copy.deepcopy(self.settings)
        changed[KEYS[0]]['rows'][0]['value']['first_lien_at_or_below_limit'] = '2.5'
        self.assertEqual(self.evaluate(changed)['final_classification'], 'Not HPML')
        changed = copy.deepcopy(self.settings)
        changed[KEYS[1]]['rows'][-1]['value'] = '34000'
        self.assertEqual(fixture.outcomes(self.evaluate(changed))['HPML-APPRAISAL'], 'satisfied')

    def test_missing_or_ambiguous_dated_rows_are_held(self):
        for key in KEYS:
            for mode in ('missing', 'ambiguous'):
                changed = copy.deepcopy(self.settings)
                rows = changed[key]['rows']
                event = '2026-10-07' if key == KEYS[0] else '2027-01-04'
                row = next(r for r in rows if r['status'] == 'known' and r['start'] <= event < r['end'])
                if mode == 'missing': rows.remove(row)
                else: rows.append(copy.deepcopy(row))
                with self.subTest(key=key, mode=mode):
                    without_appraisal_proof = dict(self.case)
                    without_appraisal_proof.pop("appraisal_requirements_met", None)
                    result = self.evaluate(changed, without_appraisal_proof)
                    if key == KEYS[0]:
                        self.assertEqual(result['final_classification'], 'Unable To Determine')
                    else:
                        self.assertEqual(fixture.outcomes(result)['HPML-APPRAISAL'], 'unable_to_determine')
