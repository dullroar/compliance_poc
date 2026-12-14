"""D07 numeric settings change native entity calculations at their reader."""
import copy
from datetime import date
import unittest
from unittest.mock import patch
from compliance_mcp.ybs import current, wire
import test_ybs_wire

KEYS = ('lender.d07.natural_person_limit', 'lender.d07.control_votes', 'lender.d07.material_owner')


class YbsNumericReaders(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        test_ybs_wire.YbsWireTests.setUpClass()
        fixture = test_ybs_wire.YbsWireTests()
        cls.entry = copy.deepcopy(fixture.request()['cases'][5])
        cls.entry['case']['subjects'] += [{'id': 'ref-person2', 'type': 'person'},
                                         {'id': 'ref-person3', 'type': 'person'}]
        cls.entry['supplement']['entities'][0]['owners'] = [
            {'subject_ref': name, 'votes': votes, 'beneficial_ownership': ownership, 'active_producer': True}
            for name, votes, ownership in (('ref-person', 40, 15), ('ref-person2', 30, 15), ('ref-person3', 30, 70))]
        cls.lock, cls.settings, cls.threshold = current._release(date(2027, 3, 3))

    def projected_entity(self, settings):
        with patch.object(current, '_release', return_value=(self.lock, settings, self.threshold)), \
                patch.object(current, '_evaluate_ybs', wraps=current._evaluate_ybs) as evaluator:
            self.assertIsNotNone(wire.evaluate_wire(self.entry['case'], self.entry['supplement']))
        return next(s for s in evaluator.call_args_list[0].args[0]['subjects'] if s['id'] == 'ref-entity')

    def test_changed_numeric_values_affect_distinct_native_calculations(self):
        baseline = self.projected_entity(copy.deepcopy(self.settings))
        self.assertTrue(baseline['closely_held'])
        self.assertTrue(all(a['material_ownership_interest'] for a in baseline['attribution']))
        for key, value in ((KEYS[0], '1'), (KEYS[1], '100')):
            changed = copy.deepcopy(self.settings)
            changed[key]['rows'][0]['value'] = value
            with self.subTest(key=key): self.assertFalse(self.projected_entity(changed)['closely_held'])
        changed = copy.deepcopy(self.settings)
        changed[KEYS[2]]['rows'][0]['value'] = '20'
        self.assertEqual([a['material_ownership_interest'] for a in self.projected_entity(changed)['attribution']],
                         [False, False, True])

    def test_missing_ambiguous_inactive_and_wrong_operator_are_held(self):
        for key in KEYS:
            for mode in ('missing', 'ambiguous', 'inactive', 'operator'):
                changed = copy.deepcopy(self.settings)
                if mode == 'missing': del changed[key]
                elif mode == 'ambiguous': changed[key]['rows'].append(copy.deepcopy(changed[key]['rows'][0]))
                elif mode == 'inactive': changed[key]['rows'][0]['start'] = '2027-04-01'
                else: changed[key]['operator'] = 'unsupported'
                with self.subTest(key=key, mode=mode), patch.object(current, '_release', return_value=(self.lock, changed, self.threshold)):
                    with self.assertRaises((current.EvaluatorValidationError, KeyError)):
                        wire.evaluate_wire(self.entry['case'], self.entry['supplement'])
