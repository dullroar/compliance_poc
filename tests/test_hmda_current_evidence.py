from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from compliance_mcp.hmda.current_evidence import review_institution_year, release_hmda_settings


def case():
    return {'institution_ref':'ref-institution','reporting_year':2027,'review_at':'2028-01-05T12:00:00Z',
            'scope_ref':'ref-scope','scope_version':'ref-v1','scope_recorded_at':'2028-01-01T00:00:00Z','synthetic_scope':True,'credit_structure':'closed_end',
            'partial_exemption':False,'voluntary_reporting':False,'run_history_complete':True,'job_history_complete':True,
            'register':{'id':'ref-register','institution_ref':'ref-institution','reporting_year':2027,'state':'draft',
                        'recorded_at':'2028-01-05T11:00:00Z','source_ref':'ref-register-source','source_version':'ref-v1',
                        'synthetic_identifier':True,'locked_at':None,'locked_digest':None,'retained_digest':None},
            'runs':[{'id':'ref-run','institution_ref':'ref-institution','reporting_year':2027,'at':'2028-01-02T09:00:00Z',
                     'recorded_at':'2028-01-02T09:00:00Z','source_ref':'ref-run-source','source_version':'ref-v1'}],
            'jobs':[{'id':'ref-job','institution_ref':'ref-institution','reporting_year':2027,'run_id':'ref-run',
                     'created_at':'2028-01-02T09:00:00Z','recorded_at':'2028-01-02T09:00:00Z','effective_date':'2027-12-31',
                     'source_ref':'ref-job-source','source_version':'ref-v1'}], 'submission':None}


def locked(data):
    data['register'].update(state='locked',locked_at='2028-01-04T09:00:00Z',locked_digest='a'*64,retained_digest='a'*64)
    return data


def submitted(data):
    data['submission']={'institution_ref':'ref-institution','reporting_year':2027,'register_id':'ref-register',
                        'locked_digest':'a'*64,'submitted_at':'2028-01-04T10:00:00Z','recorded_at':'2028-01-04T11:00:00Z',
                        'agency_ref':'ref-agency','acknowledgment_ref':'ref-ack','certifier_ref':'ref-certifier',
                        'source_ref':'ref-submission','source_version':'ref-v1'}
    return data


class CurrentHmdaEvidenceTests(unittest.TestCase):
    def test_draft_job_and_absent_submission_stay_distinct(self):
        result=review_institution_year(case())
        self.assertEqual((result['job_evidence'],result['register_evidence'],result['submission_evidence']),
                         ('first_run_attested','draft_attested','not_recorded'))
        self.assertEqual(result['filing_action'],'not_performed')
        self.assertEqual(result['draft_policy'],'draft_attested')
        self.assertEqual(result['quarterly_and_annual_reviews'],'not_evaluated')
        self.assertEqual(result['reportability'],'not_evaluated')
        self.assertEqual(result['fig_field_and_code_parity'],'not_evaluated')
        self.assertEqual(result['raw_register'],'not_read')

    def test_lock_and_external_attestation_do_not_claim_filing(self):
        data=submitted(locked(case()))
        result=review_institution_year(data)
        self.assertEqual(result['register_evidence'],'matching_attested_digests')
        self.assertEqual(result['submission_evidence'],'externally_attested_not_verified')
        self.assertEqual(result['draft_policy'],'review_required')
        self.assertEqual(result['filing_action'],'not_performed')
        data['submission']['locked_digest']='b'*64
        self.assertIsNone(review_institution_year(data))
        data=submitted(locked(case())); data['register']['retained_digest']='b'*64
        self.assertIsNone(review_institution_year(data))
        data=submitted(locked(case())); data['submission']['acknowledgment_ref']=''
        self.assertIsNone(review_institution_year(data))

    def test_missing_changed_scope_and_history_hold(self):
        variants=[]
        for key,value in [('synthetic_scope',False),('partial_exemption',True),('voluntary_reporting',True),
                          ('credit_structure','open_end'),('run_history_complete',False),('reporting_year',2028),
                          ('scope_recorded_at','2028-01-06T00:00:00Z')]:
            data=case(); data[key]=value; variants.append(data)
        data=case(); data['runs'][0]['institution_ref']='ref-other'; variants.append(data)
        data=case(); data['runs'].append(deepcopy(data['runs'][0])); variants.append(data)
        data=case(); data['jobs'][0]['effective_date']='2028-01-01'; variants.append(data)
        data=case(); data['submission']={}; variants.append(data)
        for data in variants:self.assertIsNone(review_institution_year(data))

    def test_first_job_duplicate_and_out_of_window_hold(self):
        data=case(); data['jobs'][0]['run_id']='ref-other'
        self.assertEqual(review_institution_year(data)['job_evidence'],'review')
        data=case(); other=deepcopy(data['jobs'][0]);other['id']='ref-job-2';data['jobs'].append(other)
        self.assertEqual(review_institution_year(data)['job_evidence'],'duplicate_recorded')
        data=case(); data['reporting_year']=2026; data['register']['reporting_year']=2026
        data['runs'][0].update(reporting_year=2026,at='2027-01-02T09:00:00Z',recorded_at='2027-01-02T09:00:00Z')
        data['jobs'][0].update(reporting_year=2026,created_at='2027-01-02T09:00:00Z',recorded_at='2027-01-02T09:00:00Z',effective_date='2026-12-31')
        self.assertEqual(review_institution_year(data)['job_evidence'],'review')

    def test_changed_missing_and_mismatched_fig_holds(self):
        lock,settings=release_hmda_settings()
        for action in ('changed','missing','duplicate','unit'):
            changed=deepcopy(settings);rows=changed['hmda.fig.overview_by_reporting_year']['rows']
            if action=='changed':rows[1]['value']['sha256']='0'*64
            elif action=='missing':rows.clear()
            elif action=='duplicate':rows.append(deepcopy(rows[1]))
            else:changed['hmda.fig.overview_by_reporting_year']['unit']='year'
            with patch('compliance_mcp.hmda.current_evidence.release_hmda_settings',return_value=(lock,changed)):
                self.assertIsNone(review_institution_year(case()))
        original=Path.read_bytes
        def altered(path):
            raw=original(path)
            if path.name=='lending.json':
                source=json.loads(raw)
                next(s for s in source['settings'] if s['key']=='hmda.fig.overview_by_reporting_year')['rows'][1]['value']['sha256']='0'*64
                return json.dumps(source).encode()
            return raw
        with patch('compliance_mcp.hmda.current_evidence.verify_release',return_value={'bundle_id':'test'}),patch.object(Path,'read_bytes',altered):
            self.assertIsNone(review_institution_year(case()))
