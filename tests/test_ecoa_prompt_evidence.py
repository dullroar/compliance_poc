from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from compliance_mcp.ecoa.prompt_evidence import evaluate_recorded_prompt_acts
from compliance_mcp.ecoa.prompt_policy import release_prompt_settings


def case():
    return {'request_ref':'ref-request','request_version':'ref-v1','applicant_ref':'ref-applicant','review_at':'2027-03-20T12:00:00Z',
        'completion':{'request_ref':'ref-request','request_version':'ref-v1','source_ref':'ref-completion','source_version':'ref-v1',
                      'at':'2027-03-03T09:00:00Z','complete':True},
        'decision':{'request_ref':'ref-request','request_version':'ref-v1','decision_ref':'ref-decision','decision_version':'ref-v1',
                    'source_ref':'ref-decision-source','source_version':'ref-v1','at':'2027-03-18T09:00:00Z','kind':'credit_decision'},
        'dispatch':{'request_ref':'ref-request','request_version':'ref-v1','decision_ref':'ref-decision','decision_version':'ref-v1',
                    'recipient_ref':'ref-applicant','notice_ref':'ref-notice','notice_version':'ref-v1','source_ref':'ref-send',
                    'source_version':'ref-v1','at':'2027-03-18T10:00:00Z','sent':True,'written':True,'content_matches_decision':True},
        'receipt':None,'escalation':None}


def receipt(kind='actual'):
    return {'recipient_ref':'ref-applicant','notice_ref':'ref-notice','notice_version':'ref-v1','source_ref':'ref-receipt',
            'source_version':'ref-v1','at':'2027-03-18T11:00:00Z','kind':kind,
            'presumption_basis_ref':'ref-method' if kind=='presumed' else None}


class PromptEvidenceTests(unittest.TestCase):
    def test_native_targets_and_missing_receipt_are_separate(self):
        result=evaluate_recorded_prompt_acts(case())
        self.assertEqual((result['decision_target'],result['outer_notice_control'],result['decision_day_dispatch']),('satisfied','satisfied','satisfied'))
        self.assertEqual(result['receipt'],'not_recorded')
        self.assertEqual(result['legal_notice_compliance'],'not_evaluated')
        self.assertEqual(result['content_sufficiency'],'not_evaluated')
        self.assertEqual(result['communication'],'not_performed')

    def test_actual_and_presumed_receipt_require_matching_version(self):
        for kind in ('actual','presumed'):
            data=case();data['receipt']=receipt(kind)
            self.assertEqual(evaluate_recorded_prompt_acts(data)['receipt'],kind+'_attested')
        data=case();data['receipt']=receipt();data['receipt']['notice_version']='ref-v2'
        self.assertIsNone(evaluate_recorded_prompt_acts(data))
        data=case();data['receipt']=receipt('presumed');data['receipt']['presumption_basis_ref']=None
        self.assertIsNone(evaluate_recorded_prompt_acts(data))

    def test_next_day_dispatch_and_escalation_are_distinct(self):
        data=case();data['dispatch']['at']='2027-03-19T10:00:00Z'
        result=evaluate_recorded_prompt_acts(data)
        self.assertEqual(result['decision_day_dispatch'],'not_satisfied')
        self.assertEqual(result['escalation_requirement'],'required')
        self.assertEqual(result['escalation_evidence'],'not_recorded')
        data['escalation']={'request_ref':'ref-request','decision_ref':'ref-decision','decision_version':'ref-v1',
                            'source_ref':'ref-escalation','source_version':'ref-v1','at':'2027-03-20T10:00:00Z'}
        self.assertEqual(evaluate_recorded_prompt_acts(data)['escalation_evidence'],'next_day_attested')

    def test_changed_scope_version_and_order_hold(self):
        variants=[]
        d=case();d['completion']['request_version']='ref-v2';variants.append(d)
        d=case();d['dispatch']['decision_version']='ref-v2';variants.append(d)
        d=case();d['dispatch']['recipient_ref']='ref-other';variants.append(d)
        d=case();d['dispatch']['at']='2027-03-18T09:00:00Z';variants.append(d)
        d=case();d['dispatch']['sent']=False;variants.append(d)
        d=case();d['completion']['complete']=False;variants.append(d)
        d=case();d['receipt']=receipt();d['receipt']['at']='2027-03-18T09:59:00Z';variants.append(d)
        for d in variants:self.assertIsNone(evaluate_recorded_prompt_acts(d))
        d=case();d['dispatch']['content_matches_decision']=False
        self.assertEqual(evaluate_recorded_prompt_acts(d)['decision_content_link'],'attested_mismatch')

    def test_changed_missing_ambiguous_and_source_mismatch(self):
        lock,settings=release_prompt_settings()
        for action in ('changed','missing','duplicate'):
            changed=deepcopy(settings);rows=changed['lender.d01.decision_target_days']['rows']
            if action=='changed':
                rows[0]['value']='14'
                with patch('compliance_mcp.ecoa.prompt_policy.release_prompt_settings',return_value=(lock,changed)):
                    self.assertEqual(evaluate_recorded_prompt_acts(case())['decision_target'],'not_satisfied')
                continue
            if action=='missing':rows.clear()
            else:rows.append(deepcopy(rows[0]))
            with patch('compliance_mcp.ecoa.prompt_policy.release_prompt_settings',return_value=(lock,changed)):
                self.assertIsNone(evaluate_recorded_prompt_acts(case()))
        original=Path.read_bytes
        def altered(path):
            raw=original(path)
            if path.name=='lending.json':
                source=json.loads(raw)
                next(s for s in source['settings'] if s['key']=='lender.d01.decision_target_days')['rows'][0]['value']='14'
                return json.dumps(source).encode()
            return raw
        with patch('compliance_mcp.ecoa.prompt_policy.verify_release',return_value={'bundle_id':'test'}),patch.object(Path,'read_bytes',altered):
            self.assertIsNone(evaluate_recorded_prompt_acts(case()))
