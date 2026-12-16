from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from compliance_mcp.fzd.current_notice import evaluate_notice_policy, release_notice_settings


def case():
    return {'completion_at': '2027-03-20T15:00:00Z',
            'borrower': {'id':'ref-borrower', 'notice_ref':'ref-notice', 'notice_version':'ref-v1',
                         'sent_at':'2027-03-10T10:00:00Z', 'receipt_at':'2027-03-10T11:00:00Z',
                         'receipt_ref':'ref-receipt', 'receipt_version':'ref-v1', 'receipt_retained':True,
                         'receipt_recipient_id':'ref-borrower', 'receipt_notice_ref':'ref-notice', 'receipt_notice_version':'ref-v1'},
            'servicer': {'kind':'outside', 'id':'ref-servicer', 'identified_at':'2027-03-10T09:00:00Z',
                         'notice_ref':'ref-notice', 'notice_version':'ref-v1', 'sent_at':'2027-03-10T12:00:00Z',
                         'receipt_ref':'ref-servicer-receipt', 'receipt_version':'ref-v1', 'receipt_at':'2027-03-10T13:00:00Z',
                         'receipt_retained':True, 'receipt_recipient_id':'ref-servicer', 'receipt_notice_ref':'ref-notice',
                         'receipt_notice_version':'ref-v1', 'other_notices_complete':True, 'other_notices':[],
                         'other_inventory_ref':'ref-inventory', 'other_inventory_version':'ref-v1',
                         'other_inventory_at':'2027-03-10T13:30:00Z'},
            'shorter_review':None}


class CurrentNoticeTests(unittest.TestCase):
    def test_ten_and_nine_days_remain_policy_and_review(self):
        data=case(); result=evaluate_notice_policy(data)
        self.assertEqual((result['borrower_lead_calendar_days'],result['borrower_policy']), (10,'target_met'))
        self.assertEqual(result['legal_reasonableness'], 'not_evaluated')
        self.assertEqual(result['notice_content'], 'not_evaluated')
        self.assertEqual(result['overall_notice_compliance'], 'not_evaluated')
        data['completion_at']='2027-03-19T15:00:00Z'
        result=evaluate_notice_policy(data)
        self.assertEqual((result['borrower_lead_calendar_days'],result['borrower_policy'],result['shorter_review']), (9,'shorter_period_review','not_recorded'))
        data['shorter_review']={'source_ref':'ref-review','source_version':'ref-v1','reviewer_ref':'ref-reviewer',
                                'notice_ref':'ref-notice','notice_version':'ref-v1','reviewed_at':'2027-03-11T10:00:00Z'}
        self.assertEqual(evaluate_notice_policy(data)['shorter_review'],'attested_recorded')
        self.assertEqual(evaluate_notice_policy(data)['legal_reasonableness'],'not_evaluated')

    def test_matched_receipt_and_chronology_required(self):
        for key,value in [('receipt_recipient_id','ref-other'),('receipt_notice_version','ref-v2'),
                          ('receipt_retained',False),('receipt_at','2027-03-20T15:00:00Z'),('receipt_ref','')]:
            data=case(); data['borrower'][key]=value
            self.assertIsNone(evaluate_notice_policy(data),key)
        data=case(); data['servicer']['receipt_recipient_id']='ref-other'
        self.assertIsNone(evaluate_notice_policy(data))
        data=case(); data['servicer']['other_inventory_at']='2027-03-10T11:00:00Z'
        self.assertIsNone(evaluate_notice_policy(data))

    def test_other_notice_and_delayed_identification_review(self):
        data=case(); data['servicer']['other_notices']=[{'servicer_id':'ref-servicer','source_ref':'ref-hazard',
                                                        'source_version':'ref-v1','sent_at':'2027-03-10T11:30:00Z','kind':'hazard_insurance'}]
        self.assertEqual(evaluate_notice_policy(data)['other_servicer_notices'],'earlier_other_notice')
        wrong=deepcopy(data); wrong['servicer']['other_notices'][0]['kind']='unrelated'
        self.assertIsNone(evaluate_notice_policy(wrong))
        future=deepcopy(data); future['servicer']['other_notices'][0]['sent_at']='2027-03-10T14:00:00Z'
        self.assertIsNone(evaluate_notice_policy(future))
        for sent_at in ('2027-03-10T12:30:00Z', data['servicer']['other_inventory_at']):
            with self.subTest(sent_at=sent_at):
                later_recorded = deepcopy(data)
                later_recorded['servicer']['other_notices'][0]['sent_at'] = sent_at
                result = evaluate_notice_policy(later_recorded)
                self.assertEqual(result['other_servicer_notices'], 'no_earlier_recorded_notice')
        data['servicer']['other_notices_complete']=False
        self.assertEqual(evaluate_notice_policy(data)['other_servicer_notices'],'unknown')
        data=case(); data['servicer']['identified_at']='2027-03-10T11:00:00Z'
        self.assertEqual(evaluate_notice_policy(data)['servicer_policy'],'review_required')

    def test_self_servicing_requires_file_without_fictitious_send(self):
        data=case(); data['servicer']={'kind':'self','id':'ref-lender','file_ref':'ref-file','file_version':'ref-v1',
                                      'notice_ref':'ref-notice','notice_version':'ref-v1'}
        self.assertEqual(evaluate_notice_policy(data)['servicer_policy'],'self_servicing_recorded')
        data['servicer']['notice_version']='ref-other'
        self.assertIsNone(evaluate_notice_policy(data))

    def test_changed_missing_ambiguous_and_mismatched_sources(self):
        lock,settings=release_notice_settings()
        for action in ('changed','missing','duplicate'):
            changed=deepcopy(settings); rows=changed['policy.native.flood_notice_lead_days']['rows']
            if action=='changed':
                rows[0]['value']='11'
                with patch('compliance_mcp.fzd.current_notice.release_notice_settings',return_value=(lock,changed)):
                    self.assertEqual(evaluate_notice_policy(case())['borrower_policy'],'shorter_period_review')
                continue
            if action=='missing': rows.clear()
            else: rows.append(deepcopy(rows[0]))
            with patch('compliance_mcp.fzd.current_notice.release_notice_settings',return_value=(lock,changed)):
                self.assertIsNone(evaluate_notice_policy(case()))
        original=Path.read_bytes
        def altered(path):
            raw=original(path)
            if path.name=='lending.json':
                source=json.loads(raw)
                next(s for s in source['settings'] if s['key']=='policy.native.flood_notice_lead_days')['rows'][0]['value']='11'
                return json.dumps(source).encode()
            return raw
        with patch('compliance_mcp.fzd.current_notice.verify_release',return_value={'bundle_id':'test'}),patch.object(Path,'read_bytes',altered):
            self.assertIsNone(evaluate_notice_policy(case()))
