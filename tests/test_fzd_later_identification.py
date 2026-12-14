from copy import deepcopy
import unittest
from compliance_mcp.fzd.current_notice import evaluate_notice_policy
from test_fzd_current_notice import case


def later():
    data=case();data['servicer']['identified_at']='2027-03-10T11:30:00Z'
    data['servicer']['sent_at']='2027-03-10T11:30:00Z'
    return data


def proof():
    return {'journal_ref':'ref-journal','journal_version':'ref-v1','servicer_id':'ref-servicer',
            'notice_ref':'ref-notice','notice_version':'ref-v1','identification_source_ref':'ref-id-event',
            'identification_source_version':'ref-v1','send_source_ref':'ref-send-event','send_source_version':'ref-v1',
            'identified_at':'2027-03-10T11:30:00Z','sent_at':'2027-03-10T11:30:00Z',
            'identification_sequence':10,'send_sequence':11,'receipt_kind':'actual','receipt_ref':'ref-servicer-receipt',
            'receipt_version':'ref-v1','receipt_at':'2027-03-10T13:00:00Z'}


class LaterIdentificationTests(unittest.TestCase):
    def test_absent_same_second_and_later_are_distinct(self):
        data=later()
        self.assertEqual(evaluate_notice_policy(data)['later_identification_evidence'],'not_recorded')
        data['servicer']['later_identification_evidence']=proof()
        result=evaluate_notice_policy(data)
        self.assertEqual(result['later_identification_evidence'],'same_recorded_second_order_attested')
        self.assertEqual(result['servicer_policy'],'review_required')
        self.assertEqual(result['legal_reasonableness'],'not_evaluated')
        self.assertEqual(result['notice_content'],'not_evaluated')
        self.assertEqual(result['overall_notice_compliance'],'not_evaluated')
        data=later();data['servicer']['sent_at']='2027-03-10T11:30:01Z'
        self.assertEqual(evaluate_notice_policy(data)['later_identification_evidence'],'later_timestamp_recorded')
        p=proof();p['sent_at']='2027-03-10T11:30:01Z';data['servicer']['later_identification_evidence']=p
        self.assertEqual(evaluate_notice_policy(data)['later_identification_evidence'],'later_timestamp_recorded')

    def test_disputed_version_scope_sequence_and_order_are_not_positive(self):
        for key,value in [('notice_version','ref-v2'),('servicer_id','ref-other'),('send_sequence',12),
                          ('identified_at','2027-03-10T11:30:01Z'),('receipt_kind','presumed'),('receipt_version','ref-v2')]:
            data=later();p=proof();p[key]=value;data['servicer']['later_identification_evidence']=p
            self.assertEqual(evaluate_notice_policy(data)['later_identification_evidence'],'disputed',key)
        data=later();p=proof();p['journal_version']='';data['servicer']['later_identification_evidence']=p
        self.assertIsNone(evaluate_notice_policy(data))

    def test_actual_matched_receipt_is_still_required(self):
        data=later();data['servicer']['later_identification_evidence']=proof()
        data['servicer']['receipt_recipient_id']='ref-other'
        self.assertIsNone(evaluate_notice_policy(data))
        data=later();data['servicer']['later_identification_evidence']=proof()
        data['servicer']['receipt_notice_version']='ref-v2'
        self.assertIsNone(evaluate_notice_policy(data))

    def test_existing_inputs_and_self_servicer_remain_supported(self):
        data=case();self.assertEqual(evaluate_notice_policy(data)['later_identification_evidence'],'not_applicable')
        data['servicer']={'kind':'self','id':'ref-lender','file_ref':'ref-file','file_version':'ref-v1',
                          'notice_ref':'ref-notice','notice_version':'ref-v1'}
        self.assertEqual(evaluate_notice_policy(data)['later_identification_evidence'],'not_applicable')
