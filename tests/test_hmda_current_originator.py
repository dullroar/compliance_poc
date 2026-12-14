from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from compliance_mcp.hmda.current_originator import review_originator_evidence, release_originator_settings


def case():
    return {'institution_ref':'ref-institution','reporting_year':2027,'application_ref':'ref-application','request_ref':'ref-request',
            'review_at':'2027-03-06T15:00:00Z', 'action':{'at':'2027-03-04T10:00:00Z','recorded_at':'2027-03-04T10:01:00Z',
            'source_ref':'ref-action','source_version':'ref-v1','kind':'originated'},'assignments_complete':True,
            'assignments':[{'id':'ref-assignment','person_ref':'ref-person','institution_ref':'ref-institution',
                'application_ref':'ref-application','request_ref':'ref-request','source_ref':'ref-assignment-source','source_version':'ref-v1',
                'recorded_at':'2027-03-04T09:00:00Z','primary_from':'2027-03-04T08:00:00Z','primary_until':'2027-03-05T08:00:00Z',
                'identifier_evidence_ref':'ref-private-identifier-evidence'}],
            'register':{'id':'ref-register','institution_ref':'ref-institution','reporting_year':2027,'application_ref':'ref-application',
                'request_ref':'ref-request','state':'draft','recorded_at':'2027-03-04T11:00:00Z','source_ref':'ref-register-source',
                'source_version':'ref-v1','assignment_ref':'ref-assignment','person_ref':'ref-person',
                'identifier_evidence_ref':'ref-private-identifier-evidence','locked_at':None,'locked_digest':None,'retained_digest':None},
            'correction':None}


def correction(data, locked=False):
    data['register'].update(assignment_ref='ref-old-assignment',person_ref='ref-old-person',identifier_evidence_ref='ref-old-evidence')
    if locked:data['register'].update(state='locked',recorded_at='2027-03-05T10:00:00Z',locked_at='2027-03-05T09:00:00Z',locked_digest='a'*64,retained_digest='a'*64)
    data['correction']={'supersedes_assignment_ref':'ref-old-assignment','replacement_assignment_ref':'ref-assignment',
        'source_ref':'ref-correction','source_version':'ref-v1','reason_ref':'ref-reason','requested_by':'ref-officer',
        'approved_by':'ref-specialist','approver_role':'compliance_specialist','requested_at':'2027-03-05T11:00:00Z',
        'approved_at':'2027-03-05T12:00:00Z','recorded_at':'2027-03-05T13:00:00Z','locked_digest':'a'*64 if locked else None}
    return data


class OriginatorEvidenceTests(unittest.TestCase):
    def test_action_scope_matches_without_raw_identifier(self):
        result=review_originator_evidence(case())
        self.assertEqual(result['assignment_review'],'unchanged')
        for field in ('registration_status','reportability','submission','fig_field_code_parity'):
            self.assertEqual(result[field],'not_evaluated')
        self.assertEqual(result['raw_identifier'],'not_read')
        self.assertEqual(result['register_write'],'not_performed')
        self.assertNotIn('ref-private-identifier-evidence',str(result))

    def test_open_and_locked_corrections_are_only_proposals(self):
        self.assertEqual(review_originator_evidence(correction(case()))['assignment_review'],'draft_successor_proposed')
        result=review_originator_evidence(correction(case(),locked=True))
        self.assertEqual(result['assignment_review'],'linked_amendment_proposed')
        self.assertEqual(result['register_integrity'],'matching_attested_digests')
        self.assertEqual(result['register_write'],'not_performed')

    def test_missing_changed_and_conflicting_evidence_holds(self):
        variants=[]
        d=case();d['assignments_complete']=False;variants.append(d)
        d=case();d['assignments'][0]['primary_from']='2027-03-04T10:00:01Z';variants.append(d)
        d=case();d['assignments'][0]['primary_until']='2027-03-04T10:00:00Z';variants.append(d)
        d=case();d['assignments'][0]['request_ref']='ref-other';variants.append(d)
        d=case(); extra=deepcopy(d['assignments'][0]);extra['id']='ref-second';d['assignments'].append(extra);variants.append(d)
        d=case();d['action']['recorded_at']='2027-03-06T16:00:00Z';variants.append(d)
        d=case();d['action']['at']='2027-03-02T10:00:00Z';variants.append(d)
        d=correction(case(),True);d['register']['retained_digest']='b'*64;variants.append(d)
        d=correction(case(),True);d['correction']['locked_digest']='b'*64;variants.append(d)
        d=correction(case());d['correction']['approved_by']='ref-officer';variants.append(d)
        d=correction(case());d['correction']['approved_at']='2027-03-05T10:00:00Z';variants.append(d)
        d=correction(case(),True);d['correction']['requested_at']='2027-03-05T08:00:00Z';variants.append(d)
        d=case();d['assignments'][0]['recorded_at']='2027-03-05T08:00:00Z';variants.append(d)
        for d in variants:self.assertIsNone(review_originator_evidence(d))

    def test_2026_guide_does_not_backdate_d14_policy(self):
        d=case();d['reporting_year']=2026;d['register']['reporting_year']=2026
        d['action'].update(at='2026-12-07T10:00:00Z',recorded_at='2026-12-07T10:01:00Z')
        self.assertIsNone(review_originator_evidence(d))

    def test_changed_missing_ambiguous_and_source_mismatch(self):
        lock,settings=release_originator_settings()
        for mutation in ('changed','missing','duplicate'):
            changed=deepcopy(settings);rows=changed['lender.d14.action_date_originator']['rows']
            if mutation=='changed':rows[0]['value']='current originator'
            elif mutation=='missing':rows.clear()
            else:rows.append(deepcopy(rows[0]))
            with patch('compliance_mcp.hmda.current_originator.release_originator_settings',return_value=(lock,changed)):
                self.assertIsNone(review_originator_evidence(case()))
        original=Path.read_bytes
        def altered(path):
            raw=original(path)
            if path.name=='lending.json':
                source=json.loads(raw)
                next(s for s in source['settings'] if s['key']=='lender.d14.action_date_originator')['rows'][0]['value']='current originator'
                return json.dumps(source).encode()
            return raw
        with patch('compliance_mcp.hmda.current_originator.verify_release',return_value={'bundle_id':'test'}),patch.object(Path,'read_bytes',altered):
            self.assertIsNone(review_originator_evidence(case()))
