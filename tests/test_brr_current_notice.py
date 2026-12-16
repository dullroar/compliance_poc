from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from compliance_mcp.brr.current_notice import evaluate_formal_snapshot, evaluate_courtesy_policy, release_d02_settings
from test_brr_evaluator import case as native_case


def formal():
    return native_case(application_date='2026-12-07', review_date='2026-12-07',
                       decision_date='2026-12-07', closing_date='2026-12-07',
                       rate_review_notice={'date':'2026-12-07'})


def courtesy():
    def borrower(name, principal):
        return {'id':'ref-'+name, 'principal_liability':principal, 'notice_ref':'ref-notice-'+name,
                'notice_version':'ref-v1','sent_at':'2027-03-03T10:00:00Z', 'receipt_ref':'ref-receipt-'+name,
                'receipt_version':'ref-v1','receipt_at':'2027-03-03T11:00:00Z','receipt_recipient':'ref-'+name,
                'receipt_notice_ref':'ref-notice-'+name,'receipt_notice_version':'ref-v1',
                'in_writing':True,'states_rate_review_right':True}
    return {'application_at':'2027-03-03T09:00:00Z','closing_at':'2027-03-03T15:00:00Z','tila_scope':True,'borrowers_complete':True,
            'request_ref':'ref-request','request_version':'ref-v1','borrowers':[borrower('a',True),borrower('b',False)]}


class CurrentBrrNoticeTests(unittest.TestCase):
    def test_native_snapshot_uses_actual_scope_form_and_legal_recipient(self):
        data=formal(); result=evaluate_formal_snapshot(data)
        self.assertEqual((result['coverage'],result['outcome']),('applies','satisfied'))
        self.assertEqual(result['courtesy'],'not_evaluated')
        self.assertEqual(result['requested_rate_review'],'not_evaluated')
        data['rate_review_notice']['recipients']=['b']
        self.assertEqual(evaluate_formal_snapshot(data)['outcome'],'not_satisfied')
        data['recipient_designation']={'in_writing_by_all_borrowers':True,'person':'b'}
        self.assertEqual(evaluate_formal_snapshot(data)['outcome'],'satisfied')
        data['recipient_designation']={}
        self.assertEqual(evaluate_formal_snapshot(data)['outcome'],'unable_to_determine')
        data=formal(); data['subject_to_tila']=True
        self.assertEqual(evaluate_formal_snapshot(data)['outcome'],'does_not_apply')
        data=formal(); data['rate_review_notice']['date']='2026-12-08'
        self.assertIsNone(evaluate_formal_snapshot(data))
        data=formal(); data['borrower_farmer_rancher_or_aquatic']=False
        self.assertIsNone(evaluate_formal_snapshot(data))

    def test_native_dates_coverage_and_source_mutation_hold(self):
        for key,value in [('closing_date','2026-12-08'),('review_date','2026-12-06'),('decision_date','2026-12-08'),
                          ('subject_to_tila',None),('more_than_one_rate_offered',None)]:
            data=formal(); data[key]=value
            self.assertIsNone(evaluate_formal_snapshot(data),key)
        original=Path.read_bytes
        def altered(path):
            raw=original(path)
            return raw+b'changed' if path.name=='12-cfr-617-7200.xml' else raw
        with patch.object(Path,'read_bytes',altered): self.assertIsNone(evaluate_formal_snapshot(formal()))

    def test_courtesy_tila_and_nontila_are_independent_of_formal(self):
        data=courtesy()
        self.assertEqual(evaluate_courtesy_policy(data)['borrower_count'],2)
        self.assertEqual(evaluate_courtesy_policy(data)['formal_notice'],'not_evaluated')
        data['tila_scope']=False
        self.assertEqual(evaluate_courtesy_policy(data)['courtesy'],'recorded_for_attested_borrowers')
        data['tila_scope']=None
        self.assertIsNone(evaluate_courtesy_policy(data))

    def test_courtesy_missing_borrower_recipient_and_clock_hold(self):
        variants=[]
        d=courtesy(); d['borrowers_complete']=False; variants.append(d)
        d=courtesy(); d['borrowers'][1]['receipt_recipient']='ref-a'; variants.append(d)
        d=courtesy(); d['borrowers'][1]['receipt_at']='2027-03-03T15:00:01Z'; variants.append(d)
        d=courtesy(); d['application_at']='2027-03-03T12:00:00Z'; variants.append(d)
        d=courtesy(); d['borrowers'][1]['principal_liability']=None; variants.append(d)
        d=courtesy(); d['borrowers'][1]['states_rate_review_right']=False; variants.append(d)
        d=courtesy(); d['borrowers'].append(deepcopy(d['borrowers'][0])); variants.append(d)
        d=courtesy(); d['closing_at']='2027-03-02T15:00:00Z'; variants.append(d)
        for d in variants: self.assertIsNone(evaluate_courtesy_policy(d))

    def test_policy_changed_missing_ambiguous_and_source_mismatch(self):
        lock,settings=release_d02_settings()
        for action in ('changed','missing','duplicate'):
            changed=deepcopy(settings); rows=changed['lender.d02.each_borrower_courtesy']['rows']
            if action=='changed': rows[0]['value']='principal borrower only'
            elif action=='missing': rows.clear()
            else: rows.append(deepcopy(rows[0]))
            with patch('compliance_mcp.brr.current_notice.release_d02_settings',return_value=(lock,changed)):
                self.assertIsNone(evaluate_courtesy_policy(courtesy()))
        original=Path.read_bytes
        def altered(path):
            raw=original(path)
            if path.name=='lending.json':
                source=json.loads(raw)
                next(s for s in source['settings'] if s['key']=='lender.d02.each_borrower_courtesy')['rows'][0]['value']='principal borrower only'
                return json.dumps(source).encode()
            return raw
        with patch('compliance_mcp.brr.current_notice.verify_release',return_value={'bundle_id':'test'}),patch.object(Path,'read_bytes',altered):
            self.assertIsNone(evaluate_courtesy_policy(courtesy()))
