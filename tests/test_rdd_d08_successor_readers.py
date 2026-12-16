"""Per-setting D08 evidence; identities and source digests remain attestations."""
from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from compliance_mcp.cev.current_successor import review_material_successor, release_successor_settings
from test_cev_current_successor import case

KEYS=('lender.d08.assigned_independent_evaluator','lender.d08.successor_lineage')


class D08SuccessorReaderTests(unittest.TestCase):
    def test_each_selected_policy_changed_missing_ambiguous_and_inactive_holds(self):
        lock,settings=release_successor_settings()
        self.assertEqual(review_material_successor(case())['material_change'],'recorded')
        for key in KEYS:
            for action in ('changed','missing','duplicate','inactive'):
                changed=deepcopy(settings);rows=changed[key]['rows']
                if action=='changed':rows[0]['value']='unsupported change'
                elif action=='missing':rows.clear()
                elif action=='duplicate':rows.append(deepcopy(rows[0]))
                else:rows[0]['start']='2027-03-06'
                with self.subTest(key=key,action=action),patch('compliance_mcp.cev.current_successor.release_successor_settings',return_value=(lock,changed)):
                    self.assertIsNone(review_material_successor(case()))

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
            with self.subTest(key=key),patch('compliance_mcp.cev.current_successor.verify_release',return_value={'bundle_id':'test'}),patch.object(Path,'read_bytes',altered):
                self.assertIsNone(review_material_successor(case()))

    def test_assigned_issuer_and_independence_are_attested_only(self):
        data=case();result=review_material_successor(data)
        self.assertEqual(result['evidence_and_independence'],'attested_not_independently_verified')
        self.assertEqual(result['appraisal_type'],'not_evaluated')
        for field in ('independent_of_origination','independent_of_approval','no_financial_interest'):
            changed=deepcopy(data);changed[field]=False
            self.assertIsNone(review_material_successor(changed))
        data['successor']['issuer_ref']='ref-other'
        self.assertIsNone(review_material_successor(data))

    def test_successor_lineage_and_retention_are_attested_not_reopening(self):
        data=case();result=review_material_successor(data)
        self.assertEqual(result['original_decision'],'matching_attested_digests')
        self.assertEqual(result['underwriting_review'],'reopen_required')
        self.assertEqual(result['delivery_review'],'reopen_required')
        self.assertEqual(result['reopening_action'],'not_performed')
        self.assertEqual(result['legal_sufficiency'],'not_evaluated')
        self.assertEqual(result['board_bank_approvals'],'not_evaluated')
        for key,value in (('reason_ref',''),('evidence_version',''),('prior_version_ref','ref-other'),
                          ('document_sha256',''),('value_at','2027-03-06T00:00:00Z')):
            changed=deepcopy(data);changed['successor'][key]=value
            self.assertIsNone(review_material_successor(changed))
        changed=deepcopy(data);changed['prior']['retained_decision_sha256']='d'*64
        self.assertIsNone(review_material_successor(changed))
