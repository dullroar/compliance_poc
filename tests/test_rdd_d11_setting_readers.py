"""Per-setting D11 evidence; policy checks do not decide legal notice compliance."""
from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from compliance_mcp.fzd.current_notice import evaluate_notice_policy, release_notice_settings, POLICY
from test_fzd_current_notice import case


KEYS=('lender.d11.shorter_review','lender.d11.other_notice_comparison','lender.d11.outside_servicer_notice')


class D11SettingReaderTests(unittest.TestCase):
    def test_each_policy_rejects_changed_missing_and_ambiguous_rows(self):
        lock,settings=release_notice_settings()
        for key in KEYS:
            for action in ('changed','missing','duplicate'):
                changed=deepcopy(settings);rows=changed[key]['rows']
                if action=='changed':rows[0]['value']='unsupported change'
                elif action=='missing':rows.clear()
                else:rows.append(deepcopy(rows[0]))
                with self.subTest(key=key,action=action), patch('compliance_mcp.fzd.current_notice.release_notice_settings',return_value=(lock,changed)):
                    self.assertIsNone(evaluate_notice_policy(case()))

    def test_each_policy_rejects_source_projection_mismatch(self):
        original=Path.read_bytes
        for key in KEYS:
            def altered(path):
                raw=original(path)
                if path.name=='lending.json':
                    source=json.loads(raw)
                    next(s for s in source['settings'] if s['key']==key)['rows'][0]['value']='unsupported change'
                    return json.dumps(source).encode()
                return raw
            with self.subTest(key=key),patch('compliance_mcp.fzd.current_notice.verify_release',return_value={'bundle_id':'test'}),patch.object(Path,'read_bytes',altered):
                self.assertIsNone(evaluate_notice_policy(case()))

    def test_shorter_review_is_separate_and_bound_to_notice(self):
        data=case();data['completion_at']='2027-03-19T15:00:00Z'
        result=evaluate_notice_policy(data)
        self.assertEqual((result['borrower_policy'],result['shorter_review']),('shorter_period_review','not_recorded'))
        data['shorter_review']={'source_ref':'ref-review','source_version':'ref-v1','reviewer_ref':'ref-reviewer',
                               'notice_ref':'ref-notice','notice_version':'ref-v1','reviewed_at':'2027-03-11T10:00:00Z'}
        result=evaluate_notice_policy(data)
        self.assertEqual(result['shorter_review'],'attested_recorded')
        self.assertEqual(result['legal_reasonableness'],'not_evaluated')
        data['shorter_review']['notice_version']='ref-v2'
        self.assertIsNone(evaluate_notice_policy(data))

    def test_similar_notice_comparison_distinguishes_earlier_and_unknown(self):
        data=case();item={'servicer_id':'ref-servicer','source_ref':'ref-hazard','source_version':'ref-v1',
                         'sent_at':'2027-03-10T11:30:00Z','kind':'hazard_insurance'}
        data['servicer']['other_notices']=[item]
        self.assertEqual(evaluate_notice_policy(data)['other_servicer_notices'],'earlier_other_notice')
        item['sent_at']='2027-03-10T12:30:00Z';item['kind']='property_tax'
        self.assertEqual(evaluate_notice_policy(data)['other_servicer_notices'],'no_earlier_recorded_notice')
        data['servicer']['other_notices_complete']=False
        self.assertEqual(evaluate_notice_policy(data)['other_servicer_notices'],'unknown')
        item['kind']='unrelated'
        self.assertIsNone(evaluate_notice_policy(data))

    def test_unproved_branches_remain_explicit(self):
        data=case();data['servicer']['identified_at']='2027-03-10T11:00:00Z'
        result=evaluate_notice_policy(data)
        self.assertEqual(result['servicer_policy'],'review_required')
        self.assertEqual(result['notice_content'],'not_evaluated')
        self.assertEqual(result['overall_notice_compliance'],'not_evaluated')
        self.assertNotIn('lender.d11.model_content_review',POLICY)
