"""Dispatch must hold incomplete native rule records."""
import copy
import unittest
from unittest.mock import patch

from compliance_common import review, review_wire as wire
from compliance_mcp.brr import evaluate_brr
import test_review_engine


class MarchRuleValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        test_review_engine.EngineTests.setUpClass()

    def test_complete_and_malformed_native_results(self):
        request = test_review_engine.EngineTests().request()
        encoded = wire.canonical(request)
        case = next(row['case'] for row in request['cases'] if row['domain'] == 'brr')
        valid = evaluate_brr(case)
        with patch('compliance_mcp.brr.evaluate_brr', return_value=valid):
            rows = review.dispatch(encoded, march_fixture=True)['domains']
        self.assertEqual(next(row for row in rows if row['domain'] == 'brr')['state'], 'evaluated')
        for variant in ('missing', 'empty', 'non_list', 'non_object', 'missing_id', 'unknown_id',
                        'missing_outcome', 'invalid_outcome', 'missing_basis', 'duplicate'):
            bad = copy.deepcopy(valid)
            rules = bad['rule_results']
            if variant == 'missing':
                del bad['rule_results']
            elif variant == 'empty':
                bad['rule_results'] = []
            elif variant == 'non_list':
                bad['rule_results'] = {'rule_id': 'BRR-COVERAGE'}
            elif variant == 'non_object':
                rules[0] = 'private data'
            elif variant == 'missing_id':
                del rules[0]['rule_id']
            elif variant == 'unknown_id':
                rules[0]['rule_id'] = 'BRR-UNKNOWN'
            elif variant == 'missing_outcome':
                del rules[0]['outcome']
            elif variant == 'invalid_outcome':
                rules[0]['outcome'] = 'private data'
            elif variant == 'missing_basis':
                del rules[0]['basis']
            else:
                rules.append(copy.deepcopy(rules[0]))
            with self.subTest(variant=variant), patch('compliance_mcp.brr.evaluate_brr', return_value=bad):
                result = review.dispatch(encoded, march_fixture=True)
                item = next(row for row in result['domains'] if row['domain'] == 'brr')
                self.assertEqual(item, {'domain': 'brr', 'state': 'unavailable', 'reason': 'native_evaluation_failed'})
                self.assertNotIn('private data', repr(result))
                self.assertEqual(next(row for row in result['domains'] if row['domain'] == 'ecoa')['state'], 'evaluated')
