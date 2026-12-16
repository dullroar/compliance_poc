from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from compliance_mcp.fcra.current_person_notice import review_person_notice_evidence, release_person_notice_settings


def person(name, score, route='ordinary_risk'):
    identity='ref-'+name
    return {'id':identity,'use_source_ref':'ref-use-'+name,'use_source_version':'ref-v1','use_recorded_at':'2027-03-03T09:00:00Z',
            'report_used':True,'report_ref':'ref-report-'+name,'report_version':'ref-v1','report_owner_ref':identity,
            'score_used':score,'score_source_ref':'ref-score-'+name if score else None,
            'score_source_version':'ref-v1' if score else None,'score_owner_ref':identity if score else None,
            'score_report_ref':'ref-report-'+name if score else None,'score_report_version':'ref-v1' if score else None,
            'route':route,'qualification_ref':None,'qualification_version':None,'qualification_at':None,'qualification_confirmed':None,'notice':None}


def notice(name, route, kind='actual'):
    identity='ref-'+name
    return {'recipient_ref':identity,'request_ref':'ref-request','decision_ref':'ref-decision','route':route,
            'notice_ref':'ref-notice-'+name,'notice_version':'ref-v1','sent_at':'2027-03-03T11:00:00Z',
            'delivery_kind':kind,'receipt_ref':'ref-receipt-'+name,'receipt_version':'ref-v1','receipt_at':'2027-03-03T12:00:00Z',
            'receipt_recipient_ref':identity,'receipt_notice_ref':'ref-notice-'+name,'receipt_notice_version':'ref-v1',
            'presumption_basis_ref':'ref-method' if kind=='presumed' else None}


def case():
    a=person('a',False,'adverse_action');a['notice']=notice('a','adverse_action')
    b=person('b',True,'residential_score');b.update(qualification_ref='ref-qualification',qualification_version='ref-v1',
                                                    qualification_at='2027-03-03T08:00:00Z',qualification_confirmed=True)
    return {'request_ref':'ref-request','decision_ref':'ref-decision','decision_at':'2027-03-03T10:00:00Z',
            'review_at':'2027-03-04T10:00:00Z','consumers_complete':True,'consumers':[a,b]}


class PersonNoticeTests(unittest.TestCase):
    def test_report_only_score_use_and_missing_sibling_notice(self):
        data=case();result=review_person_notice_evidence(data)
        self.assertEqual((result['report_only_count'],result['score_used_count']),(1,1))
        self.assertEqual(result['receipt_counts'],{'actual':1,'presumed':0,'not_recorded':1})
        self.assertEqual(result['notice_content'],'not_evaluated')
        self.assertEqual(result['legal_applicability'],'not_evaluated')
        self.assertEqual(result['notice_action'],'not_performed')
        self.assertNotIn('ref-score-b',str(result))

    def test_presumed_and_actual_remain_separate(self):
        data=case();data['consumers'][1]['notice']=notice('b','residential_score','presumed')
        result=review_person_notice_evidence(data)
        self.assertEqual(result['receipt_counts'],{'actual':1,'presumed':1,'not_recorded':0})
        self.assertEqual(result['presumption_sufficiency'],'not_evaluated')
        data['consumers'][1]['notice']['presumption_basis_ref']=None
        self.assertIsNone(review_person_notice_evidence(data))

    def test_scope_version_time_and_use_conflicts_hold(self):
        variants=[]
        d=case();d['consumers_complete']=False;variants.append(d)
        d=case();d['consumers'][0]['report_owner_ref']='ref-b';variants.append(d)
        d=case();d['consumers'][1]['score_owner_ref']='ref-a';variants.append(d)
        d=case();d['consumers'][1]['score_report_version']='ref-v2';variants.append(d)
        d=case();d['consumers'][1]['qualification_confirmed']=False;variants.append(d)
        d=case();d['consumers'][1]['use_recorded_at']='2027-03-03T10:00:01Z';variants.append(d)
        d=case();d['consumers'][1]['qualification_at']='2027-03-03T10:00:01Z';variants.append(d)
        d=case();d['consumers'][0]['notice']['receipt_notice_version']='ref-v2';variants.append(d)
        d=case();d['consumers'][0]['notice']['receipt_recipient_ref']='ref-b';variants.append(d)
        d=case();d['consumers'][0]['notice']['decision_ref']='ref-other';variants.append(d)
        d=case();d['consumers'].append(deepcopy(d['consumers'][0]));variants.append(d)
        d=case();d['decision_at']='2027-03-02T10:00:00Z';variants.append(d)
        for d in variants:self.assertIsNone(review_person_notice_evidence(d))

    def test_changed_missing_ambiguous_and_mismatched_source_holds(self):
        lock,settings=release_person_notice_settings()
        for action in ('changed','missing','duplicate'):
            changed=deepcopy(settings);rows=changed['lender.d18.report_score_use_separate']['rows']
            if action=='changed':rows[0]['value']='score implies report'
            elif action=='missing':rows.clear()
            else:rows.append(deepcopy(rows[0]))
            with patch('compliance_mcp.fcra.current_person_notice.release_person_notice_settings',return_value=(lock,changed)):
                self.assertIsNone(review_person_notice_evidence(case()))
        original=Path.read_bytes
        def altered(path):
            raw=original(path)
            if path.name=='lending.json':
                source=json.loads(raw)
                next(s for s in source['settings'] if s['key']=='lender.d18.report_score_use_separate')['rows'][0]['value']='score implies report'
                return json.dumps(source).encode()
            return raw
        with patch('compliance_mcp.fcra.current_person_notice.verify_release',return_value={'bundle_id':'test'}),patch.object(Path,'read_bytes',altered):
            self.assertIsNone(review_person_notice_evidence(case()))
