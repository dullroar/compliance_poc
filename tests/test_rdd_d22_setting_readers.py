from copy import deepcopy
import unittest
import json
from pathlib import Path
from unittest.mock import patch

from compliance_mcp.stock.current import release_stock_settings
from compliance_mcp.stock.preissue import review_preissue_shared_cost
from test_stock_current_reader import case

KEYS = ('policy.native.eir_allocation_method', 'lender.d22.old_new_stock',
        'lender.d22.cent_reconciliation', 'lender.d22.zero_purchase_not_no_holdings')


def evidence():
    return {'cost_evidence': case(),
            'reconciliation': {'holder_ref': 'ref-holder', 'cost_source_ref': 'ref-cost',
                               'cost_source_version': 'ref-v1', 'source_ref': 'ref-rec',
                               'source_version': 'ref-v1', 'at': '2027-03-03T10:00:00Z',
                               'shares': {'ref-a': '0.33', 'ref-b': '0.67'}},
            'issue': {'holder_ref': 'ref-holder', 'loan_refs': ['ref-a', 'ref-b'],
                      'source_ref': 'ref-issue', 'source_version': 'ref-v1',
                      'at': '2027-03-03T11:00:00Z', 'issued': True},
            'review_at': '2027-03-03T12:00:00Z'}


class D22SettingsTests(unittest.TestCase):
    def test_each_selected_setting_changed_missing_or_ambiguous_holds(self):
        lock, settings = release_stock_settings()
        for key in KEYS:
            for action in ('changed', 'missing', 'duplicate'):
                with self.subTest(key=key, action=action):
                    changed = deepcopy(settings)
                    rows = changed[key]['rows']
                    if action == 'changed': rows[0]['value'] = 'changed'
                    elif action == 'missing': rows.clear()
                    else: rows.append(deepcopy(rows[0]))
                    with patch('compliance_mcp.stock.current.release_stock_settings', return_value=(lock, changed)):
                        self.assertIsNone(review_preissue_shared_cost(evidence()))

    def test_each_registry_projection_mismatch_holds(self):
        original = Path.read_bytes
        for key in KEYS:
            def altered(path):
                raw = original(path)
                if path.name == 'lending.json':
                    registry = json.loads(raw)
                    next(item for item in registry['settings'] if item['key'] == key)['rows'][0]['value'] = 'changed'
                    return json.dumps(registry).encode()
                return raw
            with self.subTest(key=key), patch('compliance_mcp.stock.current.verify_release', return_value={'bundle_id': 'test'}), patch.object(Path, 'read_bytes', altered):
                self.assertIsNone(review_preissue_shared_cost(evidence()))

    def test_preissue_order_and_matching_evidence(self):
        result = review_preissue_shared_cost(evidence())
        self.assertEqual(result['reconciliation'], 'attested_before_issue')
        self.assertEqual(result['source_and_issue'], 'attested_not_independently_verified')
        self.assertEqual(result['ownership'], 'not_evaluated')
        self.assertEqual(result['cost_settlement'], 'not_evaluated')
        self.assertEqual(result['eir'], 'not_calculated')
        for field, value in [('at', '2027-03-03T10:00:00Z'), ('issued', False),
                             ('loan_refs', ['ref-a']), ('holder_ref', 'ref-other'), ('source_ref', '')]:
            d = evidence(); d['issue'][field] = value
            with self.subTest(field=field): self.assertIsNone(review_preissue_shared_cost(d))
        d = evidence(); d['reconciliation']['cost_source_version'] = 'ref-other'
        self.assertIsNone(review_preissue_shared_cost(d))
        d = evidence(); del d['issue']
        self.assertIsNone(review_preissue_shared_cost(d))
        d = evidence(); d['review_at'] = '2027-03-03T10:30:00Z'
        self.assertIsNone(review_preissue_shared_cost(d))

    def test_prior_and_new_are_separate_even_when_purchase_is_zero(self):
        d = evidence(); d['cost_evidence']['holdings'].update(new_units='0', new_cost='0.00')
        d['cost_evidence']['shared_cost'].update(amount='0.00', shares={'ref-a': '0.00', 'ref-b': '0.00'})
        d['reconciliation']['shares'] = {'ref-a': '0.00', 'ref-b': '0.00'}
        self.assertEqual(review_preissue_shared_cost(d)['reconciliation'], 'attested_before_issue')
        del d['cost_evidence']['holdings']['prior_units']
        self.assertIsNone(review_preissue_shared_cost(d))

    def test_exact_cents_and_allocation(self):
        d = evidence(); d['cost_evidence']['shared_cost']['shares'] = {'ref-a': '0.34', 'ref-b': '0.66'}
        self.assertIsNone(review_preissue_shared_cost(d))
        d = evidence(); d['cost_evidence']['shared_cost']['amount'] = '1.01'
        self.assertIsNone(review_preissue_shared_cost(d))
