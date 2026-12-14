from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from compliance_mcp.stock.current import reconcile_recorded_costs, release_stock_settings


def case():
    return {'event_date': '2027-03-03', 'holder_ref': 'ref-holder',
            'holdings': {'holder_ref': 'ref-holder', 'as_of': '2027-03-03', 'source_ref': 'ref-holdings',
                         'source_version': 'ref-v1', 'complete': True, 'stock_class_ref': 'ref-stock-class', 'prior_units': '20', 'prior_par_value': '20.00',
                         'unit_price': '1.00', 'new_units': '1', 'new_cost': '1.00'},
            'loans': [{'id': 'ref-a', 'holder_ref': 'ref-holder', 'principal': '100.00', 'stock_required': True,
                       'source_ref': 'ref-a-source', 'source_version': 'ref-v1', 'as_of': '2027-03-03'},
                      {'id': 'ref-b', 'holder_ref': 'ref-holder', 'principal': '200.00', 'stock_required': True,
                       'source_ref': 'ref-b-source', 'source_version': 'ref-v1', 'as_of': '2027-03-03'}],
            'shared_cost': {'kind': 'stock', 'amount': '1.00', 'holder_ref': 'ref-holder', 'source_ref': 'ref-cost',
                            'source_version': 'ref-v1', 'as_of': '2027-03-03', 'shares': {'ref-a': '0.33', 'ref-b': '0.67'},
                            'paid_by': None, 'paid_to': None, 'one_time_loan_charge': None}}


class StockReconciliationTests(unittest.TestCase):
    def test_recorded_stock_and_largest_remainder(self):
        result = reconcile_recorded_costs(case())
        self.assertEqual(result['reconciliation'], 'met')
        self.assertEqual(result['eir'], 'not_calculated')
        self.assertEqual(result['stock_risk_disclosure'], 'not_evaluated')
        data = case(); data['shared_cost']['shares'] = {'ref-a': '0.34', 'ref-b': '0.66'}
        self.assertIsNone(reconcile_recorded_costs(data))
        data = case(); data['loans'][1]['principal'] = '100.00'
        data['holdings'].update(new_units='1', new_cost='0.01', unit_price='0.01', prior_par_value='0.20')
        data['shared_cost'].update(amount='0.01', shares={'ref-a': '0.01', 'ref-b': '0.00'})
        self.assertEqual(reconcile_recorded_costs(data)['reconciliation'], 'met')
        data['shared_cost']['shares'] = {'ref-a': '0.00', 'ref-b': '0.01'}
        self.assertIsNone(reconcile_recorded_costs(data))

    def test_zero_purchase_keeps_existing_holdings_and_risk_unknown(self):
        data = case(); data['holdings'].update(new_units='0', new_cost='0.00')
        data['shared_cost'].update(amount='0.00', shares={'ref-a': '0.00', 'ref-b': '0.00'})
        result = reconcile_recorded_costs(data)
        self.assertEqual(result['prior_holdings'], 'recorded')
        self.assertEqual(result['stock_risk_disclosure'], 'not_evaluated')
        del data['holdings']['prior_units']
        self.assertIsNone(reconcile_recorded_costs(data))

    def test_missing_wrong_holder_stale_evidence_and_eligibility_hold(self):
        variants = []
        d=case(); d['holdings']['complete']=False; variants.append(d)
        d=case(); d['holdings']['as_of']='2027-03-02'; variants.append(d)
        d=case(); d['holdings']['prior_par_value']='21.00'; variants.append(d)
        d=case(); d['loans'][1]['holder_ref']='ref-other'; variants.append(d)
        d=case(); d['loans'][1]['id']='ref-a'; variants.append(d)
        d=case(); d['loans'][0]['stock_required']=False; variants.append(d)
        d=case(); d['shared_cost']['amount']='1.01'; variants.append(d)
        d=case(); d['shared_cost']['source_ref']=''; variants.append(d)
        d=case(); d['event_date']='2027-03-02'; variants.append(d)
        for d in variants: self.assertIsNone(reconcile_recorded_costs(d))

    def test_origination_charge_requires_explicit_eligibility(self):
        data=case(); data['shared_cost'].update(kind='origination', paid_by='holder', paid_to='lender', one_time_loan_charge=True)
        self.assertEqual(reconcile_recorded_costs(data)['reconciliation'], 'met')
        data['shared_cost']['one_time_loan_charge']=False
        self.assertIsNone(reconcile_recorded_costs(data))

    def test_changed_missing_ambiguous_and_source_mismatch(self):
        lock, settings=release_stock_settings()
        for action in ('changed','missing','duplicate'):
            changed=deepcopy(settings); rows=changed['policy.native.eir_allocation_method']['rows']
            if action=='changed': rows[0]['value']='equal_shares'
            elif action=='missing': rows.clear()
            else: rows.append(deepcopy(rows[0]))
            with patch('compliance_mcp.stock.current.release_stock_settings', return_value=(lock,changed)):
                self.assertIsNone(reconcile_recorded_costs(case()))
        original=Path.read_bytes
        def altered(path):
            raw=original(path)
            if path.name=='lending.json':
                source=json.loads(raw)
                next(s for s in source['settings'] if s['key']=='policy.native.eir_allocation_method')['rows'][0]['value']='equal_shares'
                return json.dumps(source).encode()
            return raw
        with patch('compliance_mcp.stock.current.verify_release',return_value={'bundle_id':'test'}), patch.object(Path,'read_bytes',altered):
            self.assertIsNone(reconcile_recorded_costs(case()))
