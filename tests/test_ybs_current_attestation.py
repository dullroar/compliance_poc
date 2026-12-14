from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from compliance_mcp.ybs.current_attestation import review_age_attestation, review_normal_income_attestation, release_attestation_settings


def common():
    return {'origination_date':'2027-03-03','origination_ref':'ref-loan','origination_version':'ref-v1','person_ref':'ref-person',
            'producer_ref':'ref-producer','producer_version':'ref-v1','producer_recorded_at':'2027-03-01',
            'sole_primary_obligor':True,'active_producer':True}


def age():
    return {**common(),'age':{'person_ref':'ref-person','as_of':'2027-03-03','years':35,
                              'source_ref':'ref-age','source_version':'ref-v1','recorded_at':'2027-03-02'}}


def income():
    return {**common(),'income':{'person_ref':'ref-person','measure':'normal_annual_gross_cash_farm_income','operation':'normal',
        'amount':'349999.99','completed_year':2026,'records_through':'2026-12-31','records_ref':'ref-records','records_version':'ref-v1',
        'records_available_at':'2027-02-01','assessment_ref':'ref-assessment','assessment_version':'ref-v1',
        'assessment_at':'2027-03-01','signed':True,'signer_ref':'ref-signer'}}


class YbsAttestationTests(unittest.TestCase):
    def test_age_35_36_and_no_birth_date(self):
        data=age();result=review_age_attestation(data)
        self.assertEqual(result['young_threshold'],'within')
        self.assertEqual(result['birth_date'],'not_read')
        self.assertEqual(result['credit_eligibility'],'not_evaluated')
        data['age']['years']=36
        self.assertEqual(review_age_attestation(data)['young_threshold'],'outside')
        data['age']['birth_date']='1991-03-03'
        self.assertIsNone(review_age_attestation(data))

    def test_normal_income_cent_boundary(self):
        data=income();result=review_normal_income_attestation(data)
        self.assertEqual(result['small_threshold'],'within')
        self.assertEqual(result['booked_classification'],'not_modified')
        self.assertNotIn('349999.99',str(result))
        data['income']['amount']='350000.00'
        self.assertEqual(review_normal_income_attestation(data)['small_threshold'],'outside')

    def test_missing_stale_and_tax_proxy_hold(self):
        variants=[]
        d=income();d['income']['measure']='tax_receipts';variants.append(d)
        d=income();d['income']['operation']='abnormal';variants.append(d)
        d=income();d['income']['signed']=False;variants.append(d)
        d=income();d['income']['records_through']='2026-11-30';variants.append(d)
        d=income();d['income']['records_available_at']='2027-03-04';variants.append(d)
        d=income();d['income']['assessment_at']='2027-03-04';variants.append(d)
        d=income();d['income']['records_version']='';variants.append(d)
        d=income();d['sole_primary_obligor']=False;variants.append(d)
        for d in variants:self.assertIsNone(review_normal_income_attestation(d))
        d=age();d['age']['as_of']='2027-03-02';self.assertIsNone(review_age_attestation(d))
        d=age();d['age']['person_ref']='ref-other';self.assertIsNone(review_age_attestation(d))
        d=age();d['origination_date']='2027-03-02';self.assertIsNone(review_age_attestation(d))

    def test_changed_missing_ambiguous_threshold_and_source_mismatch(self):
        lock,settings=release_attestation_settings()
        for action in ('changed','missing','duplicate'):
            changed=deepcopy(settings);rows=changed['policy.native.ybs_small_max_income']['rows']
            if action=='changed':
                rows[0]['value']='340000.00'
                with patch('compliance_mcp.ybs.current_attestation.release_attestation_settings',return_value=(lock,changed)):
                    self.assertEqual(review_normal_income_attestation(income())['small_threshold'],'outside')
                continue
            if action=='missing':rows.clear()
            else:rows.append(deepcopy(rows[0]))
            with patch('compliance_mcp.ybs.current_attestation.release_attestation_settings',return_value=(lock,changed)):
                self.assertIsNone(review_normal_income_attestation(income()))
        changed=deepcopy(settings);changed['policy.native.ybs_young_max_age']['rows'][0]['value']='34'
        with patch('compliance_mcp.ybs.current_attestation.release_attestation_settings',return_value=(lock,changed)):
            self.assertEqual(review_age_attestation(age())['young_threshold'],'outside')
        original=Path.read_bytes
        def altered(path):
            raw=original(path)
            if path.name=='lending.json':
                source=json.loads(raw)
                next(s for s in source['settings'] if s['key']=='policy.native.ybs_young_max_age')['rows'][0]['value']='34'
                return json.dumps(source).encode()
            return raw
        with patch('compliance_mcp.ybs.current_attestation.verify_release',return_value={'bundle_id':'test'}),patch.object(Path,'read_bytes',altered):
            self.assertIsNone(review_age_attestation(age()))
