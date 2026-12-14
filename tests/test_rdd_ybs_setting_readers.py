"""Exact D06/D07 policy readers accept the release and hold unsupported rows."""
import copy
from datetime import date
import unittest
from unittest.mock import patch
from compliance_mcp.ybs import current, wire
import test_ybs_wire

KEYS = (
    'lender.d06.unique_normal_income', 'lender.d06.exception_review',
    'lender.d06.origination_measurement', 'lender.d06.normal_year_assessment',
    'lender.d06.new_operation_projection', 'lender.d06.experience_range_review',
    'lender.d07.one_owner_method', 'lender.d07.entity_income',
    'lender.d07.complete_owners', 'lender.d07.active_producer',
    'lender.d07.complex_structure_review', 'lender.d07.no_credit_denial',
)


class YbsSettingReaders(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        test_ybs_wire.YbsWireTests.setUpClass()
        cls.fixture = test_ybs_wire.YbsWireTests()
        cls.entry = cls.fixture.request()['cases'][5]
        cls.lock, cls.settings, cls.threshold = current._release(date(2027, 3, 3))

    def test_released_settings_produce_native_result(self):
        result = wire.evaluate_wire(self.entry['case'], self.entry['supplement'])
        self.assertIsNotNone(result)
        self.assertTrue(set(KEYS).issubset(result['policy_rows']))

    def test_each_changed_missing_and_ambiguous_setting_is_rejected(self):
        for key in KEYS:
            for mode in ('changed', 'missing', 'ambiguous', 'inactive'):
                settings = copy.deepcopy(self.settings)
                if mode == 'missing':
                    del settings[key]
                elif mode == 'changed':
                    settings[key]['rows'][0]['value'] = 'unsupported-change'
                elif mode == 'ambiguous':
                    settings[key]['rows'].append(copy.deepcopy(settings[key]['rows'][0]))
                else:
                    settings[key]['rows'][0]['start'] = '2027-04-01'
                with self.subTest(key=key, mode=mode), patch.object(current, '_release', return_value=(self.lock, settings, self.threshold)):
                    with self.assertRaises((current.EvaluatorValidationError, KeyError)):
                        wire.evaluate_wire(self.entry['case'], self.entry['supplement'])
