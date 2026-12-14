from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from compliance_mcp.hpml.escrow_snapshot import evaluate_recorded_escrow_snapshot


def case():
    return {'rate_set_date':'2026-10-07','consumer_purpose':True,'closed_end':True,'secured_by_principal_dwelling':True,
            'lien_position':'first','principal_obligation':400000,'apr':7.25,'apor':5.75,
            'apor_reference':{'table_date':'2026-10-01','product':'30-year fixed','source':'FFIEC APOR table'},
            'pricing_product':{'amortization_type':'fixed','term_years':30},'units':1,
            'application_date':'2026-09-01','consummation_date':'2026-10-07'}


def evidence():
    return {'request_ref':'ref-request','request_version':'ref-v1','rate_set_at':'2026-10-07T08:00:00Z',
            'consummation_at':'2026-10-07T15:00:00Z','review_at':'2026-10-07T16:00:00Z',
            'pricing_ref':'ref-pricing','pricing_version':'ref-v1','pricing_review_ref':'ref-pricing-review',
            'pricing_review_version':'ref-v1','pricing_reviewed_at':'2026-10-07T09:00:00Z','exception_claimed':False,
            'exception_record_ref':'ref-exception-record','exception_record_version':'ref-v1','exception_recorded_at':'2026-10-07T10:00:00Z',
            'account':{'request_ref':'ref-request','request_version':'ref-v1','status':'established','source_ref':'ref-account',
                       'source_version':'ref-v1','recorded_at':'2026-10-07T11:00:00Z','established_at':'2026-10-07T10:00:00Z',
                       'as_of_at':'2026-10-07T10:30:00Z'}}


class EscrowSnapshotTests(unittest.TestCase):
    def test_recorded_establishment_and_unknown_are_separate(self):
        result=evaluate_recorded_escrow_snapshot(case(),evidence())
        self.assertEqual((result['rule_id'],result['outcome']),('HPML-ESCROW','satisfied'))
        self.assertEqual(result['exception_availability'],'not_evaluated')
        self.assertEqual(result['legal_compliance'],'not_evaluated')
        data=evidence();data['account'].update(status='unknown',source_ref=None,source_version=None,recorded_at=None,established_at=None,as_of_at=None)
        self.assertEqual(evaluate_recorded_escrow_snapshot(case(),data)['outcome'],'unable_to_determine')
        data=evidence();data['account'].update(status='not_established',recorded_at='2026-10-07T15:00:01Z',established_at=None,as_of_at='2026-10-07T15:00:00Z')
        self.assertEqual(evaluate_recorded_escrow_snapshot(case(),data)['outcome'],'not_satisfied')
        self.assertEqual(evaluate_recorded_escrow_snapshot(case(),data)['exception_availability'],'not_evaluated')

    def test_changed_date_scope_exemption_and_account_hold(self):
        variants=[]
        c=case();c['consummation_date']='2026-10-08';variants.append((c,evidence()))
        c=case();c['rate_set_date']='2027-03-03';variants.append((c,evidence()))
        c=case();c['lien_position']='subordinate';variants.append((c,evidence()))
        c=case();c['apr']=6.00;variants.append((c,evidence()))
        c=case();c['escrow_exemption']='bridge_loan_12_months_or_less';variants.append((c,evidence()))
        e=evidence();e['exception_claimed']=True;variants.append((case(),e))
        e=evidence();e['exception_record_ref']='';variants.append((case(),e))
        e=evidence();e['account']['request_version']='ref-v2';variants.append((case(),e))
        e=evidence();e['account'].update(status='not_established',recorded_at='2026-10-07T15:00:01Z',established_at=None,as_of_at='2026-10-07T14:00:00Z');variants.append((case(),e))
        e=evidence();e['account']['established_at']='2026-10-07T15:00:00Z';variants.append((case(),e))
        e=evidence();e['account']['recorded_at']='2026-10-07T16:00:00Z';variants.append((case(),e))
        e=evidence();e['pricing_reviewed_at']='2026-10-07T16:00:00Z';variants.append((case(),e))
        for c,e in variants:self.assertIsNone(evaluate_recorded_escrow_snapshot(c,e))

    def test_changed_source_and_release_threshold(self):
        from compliance_mcp.hpml.current import release_settings
        lock,settings=release_settings()
        changed=deepcopy(settings);changed['hpml.rate_spread_thresholds']['rows'][0]['value']['first_lien_at_or_below_limit']='1.6'
        with patch('compliance_mcp.hpml.current.release_settings',return_value=(lock,changed)):
            self.assertIsNone(evaluate_recorded_escrow_snapshot(case(),evidence()))
        original=Path.read_bytes
        def altered(path):
            raw=original(path)
            return raw+b'changed' if path.name=='12-cfr-1026-35.xml' else raw
        with patch.object(Path,'read_bytes',altered):self.assertIsNone(evaluate_recorded_escrow_snapshot(case(),evidence()))
