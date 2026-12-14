"""Exact D17 reconciliation-tolerance readers; no ability finding is inferred."""
from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from compliance_mcp.atr.current import evaluate_d17_evidence, release_d17_settings
from test_atr_current_reader import case, record

KEYS=('lender.d17.dti_tolerance','lender.d17.residual_tolerance')


class D17ToleranceReaders(unittest.TestCase):
    def test_each_selected_tolerance_changes_its_boundary(self):
        data=case();data.update(reported_dti='30.05',reported_residual='3500.50')
        result=evaluate_d17_evidence(data)
        self.assertEqual(result['reconciliation'],'met')
        self.assertEqual(result['ability_decision'],'not_evaluated')
        lock,settings=release_d17_settings()
        for key,value in ((KEYS[0],'0.04'),(KEYS[1],'0.49')):
            changed=deepcopy(settings);changed[key]['rows'][0]['value']=value
            with self.subTest(key=key),patch('compliance_mcp.atr.current.release_d17_settings',return_value=(lock,changed)):
                result=evaluate_d17_evidence(data)
                self.assertEqual(result['reconciliation'],'review')
                self.assertEqual(result['second_review'],'required')
                self.assertEqual(result['ability_decision'],'not_evaluated')

    def test_each_tolerance_missing_ambiguous_or_wrong_operator_holds(self):
        lock,settings=release_d17_settings()
        for key in KEYS:
            for change in ('missing','duplicate','operator','date'):
                changed=deepcopy(settings);item=changed[key]
                if change=='missing':item['rows']=[]
                elif change=='duplicate':item['rows'].append(deepcopy(item['rows'][0]))
                elif change=='operator':item['operator']='lt'
                else:item['rows'][0]['start']='2027-03-04'
                with self.subTest(key=key,change=change),patch('compliance_mcp.atr.current.release_d17_settings',return_value=(lock,changed)):
                    self.assertIsNone(evaluate_d17_evidence(case()))

    def test_each_tolerance_source_projection_mismatch_holds(self):
        original=Path.read_bytes
        for key in KEYS:
            def altered(path):
                raw=original(path)
                if path.name=='lending.json':
                    source=json.loads(raw)
                    next(s for s in source['settings'] if s['key']==key)['rows'][0]['value']='0.01'
                    return json.dumps(source).encode()
                return raw
            with self.subTest(key=key),patch('compliance_mcp.atr.current.verify_release',return_value={'bundle_id':'test'}),patch.object(Path,'read_bytes',altered):
                self.assertIsNone(evaluate_d17_evidence(case()))

    def test_signed_and_second_review_are_attestations_only(self):
        data=case();data['signed_ability']=dict(record('finding'),signed=True)
        result=evaluate_d17_evidence(data)
        self.assertEqual(result['signed_ability'],'attested')
        self.assertEqual(result['evidence_verification'],'attested_not_independently_verified')
        self.assertEqual(result['legal_atr'],'not_evaluated')
        self.assertEqual(result['legal_qm'],'not_evaluated')
        data['income_items'][0]['amount']='1500.00';data.update(reported_dti='100',reported_residual='0')
        self.assertEqual(evaluate_d17_evidence(data)['second_review'],'required')
        data['second_review']=dict(record('review'),performed=True)
        self.assertEqual(evaluate_d17_evidence(data)['second_review'],'recorded')
        self.assertEqual(evaluate_d17_evidence(data)['ability_decision'],'not_evaluated')
