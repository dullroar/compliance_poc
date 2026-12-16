"""D13 synthetic job and draft evidence, not a regulator filing decision."""
from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from compliance_mcp.hmda.current_evidence import review_institution_year, release_hmda_settings
from test_hmda_current_evidence import case, locked, submitted

KEYS=('lender.d13.institution_year_job','lender.d13.no_partial_exemption','lender.d13.draft_only')


class D13SettingReaderTests(unittest.TestCase):
    def test_each_policy_changed_missing_ambiguous_and_inactive_holds(self):
        lock,settings=release_hmda_settings()
        self.assertEqual(review_institution_year(case())['job_evidence'],'first_run_attested')
        for key in KEYS:
            for action in ('changed','missing','duplicate','inactive'):
                changed=deepcopy(settings);rows=changed[key]['rows']
                if action=='changed':rows[0]['value']='unsupported change'
                elif action=='missing':rows.clear()
                elif action=='duplicate':rows.append(deepcopy(rows[0]))
                else:rows[0]['start']='2028-01-06'
                with self.subTest(key=key,action=action),patch('compliance_mcp.hmda.current_evidence.release_hmda_settings',return_value=(lock,changed)):
                    self.assertIsNone(review_institution_year(case()))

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
            with self.subTest(key=key),patch('compliance_mcp.hmda.current_evidence.verify_release',return_value={'bundle_id':'test'}),patch.object(Path,'read_bytes',altered):
                self.assertIsNone(review_institution_year(case()))

    def test_job_first_run_duplicates_and_scope(self):
        data=case();self.assertEqual(review_institution_year(data)['job_evidence'],'first_run_attested')
        data['jobs'][0]['run_id']='ref-other'
        self.assertEqual(review_institution_year(data)['job_evidence'],'review')
        data=case();second=deepcopy(data['jobs'][0]);second['id']='ref-second';data['jobs'].append(second)
        self.assertEqual(review_institution_year(data)['job_evidence'],'duplicate_recorded')
        data=case();data['runs'][0]['institution_ref']='ref-other'
        self.assertIsNone(review_institution_year(data))
        data=case();data['job_history_complete']=False
        self.assertIsNone(review_institution_year(data))

    def test_no_exemption_claim_and_draft_are_attested_not_entitlement(self):
        data=case();result=review_institution_year(data)
        self.assertEqual(result['draft_policy'],'draft_attested')
        self.assertEqual(result['submission_evidence'],'not_recorded')
        self.assertEqual(result['reportability'],'not_evaluated')
        self.assertEqual(result['filing_readiness'],'not_evaluated')
        self.assertEqual(result['filing_action'],'not_performed')
        data['partial_exemption']=True
        self.assertIsNone(review_institution_year(data))
        data=case();data['register']['synthetic_identifier']=False
        self.assertIsNone(review_institution_year(data))
        data=submitted(locked(case()));result=review_institution_year(data)
        self.assertEqual(result['draft_policy'],'review_required')
        self.assertEqual(result['submission_evidence'],'externally_attested_not_verified')
        self.assertEqual(result['evidence'],'attested_not_independently_verified')
        data['submission']['locked_digest']='b'*64
        self.assertIsNone(review_institution_year(data))
