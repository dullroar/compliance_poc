"""Dated FHFA baseline is used only where it proves the relevant limit."""
import copy
import unittest
from unittest.mock import patch
from compliance_mcp.hpml.current import release_settings
from compliance_mcp.hpml.rules import evaluate_hpml_current
import test_hpml_evaluator as fixture

KEY = 'hpml.fhfa.national_one_unit'


class HpmlBaselineReader(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lock, cls.settings = release_settings()
        cls.case = fixture.case(rate_set_date='2026-10-07', units=1, principal_obligation=830000, apr=7.25,
            pricing_product={'amortization_type': 'fixed', 'term_years': 30},
            apor_reference={**fixture.REF, 'table_date': '2026-10-01', 'source': 'synthetic'})

    def evaluate(self, settings):
        with patch('compliance_mcp.hpml.current.release_settings', return_value=(self.lock, settings)):
            return evaluate_hpml_current(self.case)

    def test_changed_missing_and_ambiguous_baseline(self):
        baseline = self.evaluate(copy.deepcopy(self.settings))
        self.assertEqual(baseline['final_classification'], 'HPML')
        self.assertEqual(baseline['hpml_evaluation']['conforming_limit_source'], 'released_baseline')
        for mode in ('changed', 'missing', 'ambiguous', 'inactive'):
            settings = copy.deepcopy(self.settings)
            rows = settings[KEY]['rows']
            row = next(r for r in rows if r['start'] <= '2026-10-07' < r['end'])
            if mode == 'changed': row['value'] = '829999'
            elif mode == 'missing': rows.remove(row)
            elif mode == 'ambiguous': rows.append(copy.deepcopy(row))
            else: row['start'] = '2026-10-08'
            with self.subTest(mode=mode):
                self.assertEqual(self.evaluate(settings)['final_classification'], 'Unable To Determine')
