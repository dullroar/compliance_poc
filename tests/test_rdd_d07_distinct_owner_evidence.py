"""D07 uses distinct recorded owners without asserting actual ownership."""
from copy import deepcopy
import unittest
from unittest.mock import patch

from compliance_mcp.ybs import current, wire
import test_ybs_wire


class DistinctOwnerEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        test_ybs_wire.YbsWireTests.setUpClass()
        cls.base = deepcopy(test_ybs_wire.YbsWireTests().request()['cases'][5])
        cls.base['case']['subjects'].append({'id': 'ref-person2', 'type': 'person'})
        cls.base['supplement']['entities'][0]['owners'] = [
            {'subject_ref': 'ref-person', 'votes': 50, 'beneficial_ownership': 50, 'active_producer': True},
            {'subject_ref': 'ref-person2', 'votes': 50, 'beneficial_ownership': 50, 'active_producer': True},
        ]

    def evaluate(self, entry):
        return wire.evaluate_wire(entry['case'], entry['supplement'])

    def test_two_distinct_recorded_owners_are_not_collapsed(self):
        with patch.object(current, '_evaluate_ybs', wraps=current._evaluate_ybs) as evaluator:
            result = self.evaluate(deepcopy(self.base))
        entity = next(s for s in evaluator.call_args.args[0]['subjects'] if s['id'] == 'ref-entity')
        self.assertEqual({owner['subject_id'] for owner in entity['attribution']}, {'ref-person', 'ref-person2'})
        self.assertTrue(entity['attribution_documented'])
        self.assertFalse(any('specialist review' in item for item in result['limitations']))
        self.assertEqual(result['decision']['final_classification'], 'Unable To Determine')

    def test_duplicate_or_unknown_owner_never_counts_as_distinct(self):
        for owner_id in ('ref-person', 'ref-unknown', 'ref-entity'):
            entry = deepcopy(self.base); entry['supplement']['entities'][0]['owners'][1]['subject_ref'] = owner_id
            with self.subTest(owner_id=owner_id), self.assertRaises(current.EvaluatorValidationError):
                self.evaluate(entry)

    def test_incomplete_or_ambiguous_ownership_requires_review(self):
        for field, value in [('complete', False), ('ambiguous_control', True), ('overlap', True), ('mixed_structure', True)]:
            entry = deepcopy(self.base); entry['supplement']['entities'][0][field] = value
            with self.subTest(field=field):
                result = self.evaluate(entry)
                self.assertTrue(any('specialist review required' in item for item in result['limitations']))
                subject = next(s for s in result['decision']['subject_results'] if s['subject_id'] == 'ref-entity')
                self.assertNotEqual(subject['classification'], 'Eligible')
