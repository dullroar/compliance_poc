from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from compliance_mcp.esign.current_transition import review_withdrawal_transition, release_transition_settings


def case():
    scope={'request_ref':'ref-request','person_ref':'ref-consumer','document_class_ref':'ref-class'}
    return {**scope,'review_at':'2027-03-04T15:00:00Z',
        'initial_consent':{**scope,'id':'ref-consent','source_ref':'ref-consent-source','source_version':'ref-v1','at':'2027-03-03T08:00:00Z','affirmative':True},
        'withdrawal':{**scope,'id':'ref-withdrawal','source_ref':'ref-withdrawal-source','source_version':'ref-v1',
                      'received_at':'2027-03-03T10:00:00Z','effective_at':'2027-03-03T10:01:00Z'},
        'fresh_consent':None,'queue_complete':True,'send_history_complete':True,
        'queue':[{**scope,'id':'ref-queue','document_ref':'ref-new-doc','document_version':'ref-v1','source_ref':'ref-queue-source',
                  'source_version':'ref-v1','queued_at':'2027-03-03T09:59:00Z','status':'cancelled','resolved_at':'2027-03-03T10:00:00Z','send_ref':None}],
        'sends':[{**scope,'id':'ref-prior-send','document_ref':'ref-old-doc','document_version':'ref-v1','source_ref':'ref-send-source',
                  'source_version':'ref-v1','at':'2027-03-03T09:00:00Z'}],
        'blocked_attempts':[{**scope,'id':'ref-blocked','document_ref':'ref-new-doc','document_version':'ref-v1',
                            'source_ref':'ref-block-source','source_version':'ref-v1','at':'2027-03-03T10:02:00Z'}],
        'paper_delivery':{**scope,'document_ref':'ref-new-doc','document_version':'ref-v1','source_ref':'ref-paper',
                          'source_version':'ref-v1','sent_at':'2027-03-03T11:00:00Z','receipt_at':'2027-03-04T10:00:00Z','receipt_ref':'ref-paper-receipt',
                          'receipt_person_ref':'ref-consumer','receipt_document_ref':'ref-new-doc','receipt_document_version':'ref-v1'}}


class WithdrawalTransitionTests(unittest.TestCase):
    def test_blocked_is_not_a_send_and_prior_is_not_invalidated(self):
        result=review_withdrawal_transition(case())
        self.assertEqual((result['prior_electronic_sends'],result['suppression_period_sends'],result['blocked_attempts']),(1,0,1))
        self.assertEqual(result['queue'],'no_pending_recorded')
        self.assertEqual(result['paper_delivery'],'attested_received')
        self.assertEqual(result['prior_legal_validity'],'not_evaluated')
        self.assertEqual(result['delivery_action'],'not_performed')

    def test_actual_send_and_fresh_consent_are_separate(self):
        data=case(); extra=deepcopy(data['sends'][0]);extra.update(id='ref-after-send',at='2027-03-03T10:02:00Z')
        data['sends'].append(extra)
        self.assertEqual(review_withdrawal_transition(data)['suppression'],'exception_recorded')
        data=case();fresh=deepcopy(data['initial_consent']);fresh.update(id='ref-fresh',at='2027-03-03T12:00:00Z')
        data['fresh_consent']=fresh;extra=deepcopy(data['sends'][0]);extra.update(id='ref-after-send',at='2027-03-03T12:01:00Z');data['sends'].append(extra)
        result=review_withdrawal_transition(data)
        self.assertEqual(result['suppression'],'review_fresh_consent')
        self.assertEqual(result['consent_validity'],'not_evaluated')

    def test_scope_order_and_completeness_hold(self):
        variants=[]
        d=case();d['sends'][0]['person_ref']='ref-other';variants.append(d)
        d=case();d['paper_delivery']['document_class_ref']='ref-other';variants.append(d)
        d=case();d['paper_delivery']['receipt_person_ref']='ref-other';variants.append(d)
        d=case();d['queue_complete']=False;variants.append(d)
        d=case();d['send_history_complete']=False;variants.append(d)
        d=case();d['withdrawal']['effective_at']='2027-03-03T09:59:00Z';variants.append(d)
        d=case();d['sends'][0]['at']='2027-03-03T10:00:00Z';variants.append(d)
        d=case();d['blocked_attempts'][0]['id']='ref-prior-send';variants.append(d)
        d=case();d['initial_consent']['affirmative']=False;variants.append(d)
        d=case();d['withdrawal']['received_at']='2027-03-02T10:00:00Z';variants.append(d)
        for d in variants:self.assertIsNone(review_withdrawal_transition(d))

    def test_sent_queue_requires_exact_send_and_document_version(self):
        d=case();q=d['queue'][0];q.update(status='sent',resolved_at='2027-03-03T10:02:00Z',send_ref='ref-new-send')
        self.assertIsNone(review_withdrawal_transition(d))
        event=deepcopy(d['sends'][0]);event.update(id='ref-new-send',document_ref='ref-new-doc',at='2027-03-03T10:02:00Z')
        d['sends'].append(event)
        self.assertEqual(review_withdrawal_transition(d)['suppression'],'exception_recorded')
        event['document_version']='ref-v2'
        self.assertIsNone(review_withdrawal_transition(d))

    def test_changed_missing_ambiguous_and_source_mismatch(self):
        lock,settings=release_transition_settings()
        for action in ('changed','missing','duplicate'):
            changed=deepcopy(settings);rows=changed['lender.d04.withdrawal_suppression']['rows']
            if action=='changed':rows[0]['value']='next day'
            elif action=='missing':rows.clear()
            else:rows.append(deepcopy(rows[0]))
            with patch('compliance_mcp.esign.current_transition.release_transition_settings',return_value=(lock,changed)):
                self.assertIsNone(review_withdrawal_transition(case()))
        original=Path.read_bytes
        def altered(path):
            raw=original(path)
            if path.name=='lending.json':
                source=json.loads(raw)
                next(s for s in source['settings'] if s['key']=='lender.d04.withdrawal_suppression')['rows'][0]['value']='next day'
                return json.dumps(source).encode()
            return raw
        with patch('compliance_mcp.esign.current_transition.verify_release',return_value={'bundle_id':'test'}),patch.object(Path,'read_bytes',altered):
            self.assertIsNone(review_withdrawal_transition(case()))
