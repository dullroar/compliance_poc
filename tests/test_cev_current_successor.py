from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from compliance_mcp.cev.current_successor import review_material_successor, release_successor_settings


def case():
    return {'request_ref':'ref-request','property_ref':'ref-property','review_at':'2027-03-07T15:00:00Z',
            'assigned_evaluator':'ref-evaluator','independent_of_origination':True,'independent_of_approval':True,'no_financial_interest':True,
            'prior':{'version_ref':'ref-prior','request_ref':'ref-request','property_ref':'ref-property','value':'100000.00',
                     'value_at':'2027-03-03T08:00:00Z','issued_at':'2027-03-03T09:00:00Z','document_ref':'ref-prior-document',
                     'document_version':'ref-v1','document_sha256':'a'*64,'decision_ref':'ref-decision','decision_version':'ref-v1',
                     'decision_valuation_version_ref':'ref-prior','decision_at':'2027-03-04T10:00:00Z','decision_sha256':'b'*64,'retained_decision_sha256':'b'*64},
            'successor':{'version_ref':'ref-successor','prior_version_ref':'ref-prior','request_ref':'ref-request','property_ref':'ref-property',
                         'value':'100000.01','value_at':'2027-03-05T08:00:00Z','issued_at':'2027-03-05T10:00:00Z',
                         'issuer_ref':'ref-evaluator','reason_ref':'ref-reason','evidence_ref':'ref-evidence','evidence_version':'ref-v1',
                         'evidence_at':'2027-03-05T09:00:00Z','document_ref':'ref-successor-document','document_version':'ref-v2',
                         'document_sha256':'c'*64,'calculation_changed':False,'method_changed':False},
            'review':{'reviewer_ref':'ref-reviewer','independent':True,'source_ref':'ref-review','source_version':'ref-v1',
                      'at':'2027-03-05T11:00:00Z','successor_version_ref':'ref-successor','document_sha256':'c'*64}}


class MaterialSuccessorTests(unittest.TestCase):
    def test_one_cent_reopens_without_overwrite_or_legal_approval(self):
        result=review_material_successor(case())
        self.assertEqual((result['material_change'],result['underwriting_review'],result['delivery_review']),
                         ('recorded','reopen_required','reopen_required'))
        self.assertEqual(result['original_decision'],'matching_attested_digests')
        self.assertEqual(result['reopening_action'],'not_performed')
        self.assertEqual(result['appraisal_type'],'not_evaluated')
        self.assertEqual(result['board_bank_approvals'],'not_evaluated')
        self.assertNotIn('100000.01',str(result))

    def test_calculation_or_method_changes_are_material(self):
        for field in ('calculation_changed','method_changed'):
            data=case();data['successor']['value']='100000.00';data['successor'][field]=True
            self.assertEqual(review_material_successor(data)['material_change'],'recorded')
        data=case();data['successor']['value']='100000.00'
        self.assertIsNone(review_material_successor(data))

    def test_missing_changed_lineage_and_independence_hold(self):
        variants=[]
        d=case();d['successor']['prior_version_ref']='ref-other';variants.append(d)
        d=case();d['successor']['issuer_ref']='ref-other';variants.append(d)
        d=case();d['successor']['document_sha256']='';variants.append(d)
        d=case();d['successor']['value_at']='2027-03-06T00:00:00Z';variants.append(d)
        d=case();d['successor']['issued_at']='2027-03-04T10:00:00Z';variants.append(d)
        d=case();d['prior']['retained_decision_sha256']='d'*64;variants.append(d)
        d=case();d['prior']['decision_valuation_version_ref']='ref-other';variants.append(d)
        d=case();d['successor']['document_sha256']='a'*64;d['review']['document_sha256']='a'*64;variants.append(d)
        d=case();d['review']['reviewer_ref']='ref-evaluator';variants.append(d)
        d=case();d['review']['document_sha256']='d'*64;variants.append(d)
        d=case();d['review']['at']='2027-03-05T10:00:00Z';variants.append(d)
        d=case();d['independent_of_origination']=False;variants.append(d)
        d=case();d['successor']['issued_at']='2027-03-02T10:00:00Z';variants.append(d)
        for d in variants:self.assertIsNone(review_material_successor(d))

    def test_changed_missing_ambiguous_and_source_mismatch(self):
        lock,settings=release_successor_settings()
        for action in ('changed','missing','duplicate'):
            changed=deepcopy(settings);rows=changed['lender.d08.material_review']['rows']
            if action=='changed': rows[0]['value']='no reopening'
            elif action=='missing': rows.clear()
            else: rows.append(deepcopy(rows[0]))
            with patch('compliance_mcp.cev.current_successor.release_successor_settings',return_value=(lock,changed)):
                self.assertIsNone(review_material_successor(case()))
        original=Path.read_bytes
        def altered(path):
            raw=original(path)
            if path.name=='lending.json':
                source=json.loads(raw)
                next(s for s in source['settings'] if s['key']=='lender.d08.material_review')['rows'][0]['value']='no reopening'
                return json.dumps(source).encode()
            return raw
        with patch('compliance_mcp.cev.current_successor.verify_release',return_value={'bundle_id':'test'}),patch.object(Path,'read_bytes',altered):
            self.assertIsNone(review_material_successor(case()))
