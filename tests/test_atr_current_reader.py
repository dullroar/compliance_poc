from copy import deepcopy
from unittest.mock import patch

from compliance_mcp.atr.current import evaluate_d17_evidence, release_d17_settings


def record(name):
    return {'id': 'ref-' + name, 'subject_ref': 'ref-applicant', 'as_of': '2027-03-03',
            'verified': True, 'source_ref': 'ref-document', 'source_version': 'ref-v1'}


def case():
    income = dict(record('income'), amount='5000.00', subject_dwelling=False)
    mortgage = dict(record('mortgage'), kind='mortgage', amount='1000.00')
    card = dict(record('card'), kind='tradeline', amount='500.00')
    line = dict(record('line'), disposition='included', obligation_id='ref-card', disposition_documented=True)
    return {'event_date': '2027-03-03', 'subject_ref': 'ref-applicant', 'income_items': [income],
            'obligations': [mortgage, card], 'tradelines': [line], 'incomes_complete': True,
            'obligations_complete': True, 'tradelines_complete': True, 'reported_debt': '1500.00',
            'reported_dti': '30.00', 'reported_residual': '3500.00'}


def test_reconciliation_is_not_ability_decision():
    data = case()
    result = evaluate_d17_evidence(data)
    assert result['reconciliation'] == 'met'
    assert result['signed_ability'] == 'missing_or_unproved'
    assert result['ability_decision'] == result['legal_atr'] == result['legal_qm'] == 'not_evaluated'
    data['signed_ability'] = dict(record('finding'), signed=True)
    assert evaluate_d17_evidence(data)['signed_ability'] == 'attested'
    assert evaluate_d17_evidence(data)['ability_decision'] == 'not_evaluated'


def test_exact_tolerances_and_source_mutation():
    data = case()
    data.update(reported_dti='30.05', reported_residual='3500.50')
    assert evaluate_d17_evidence(data)['reconciliation'] == 'met'
    lock, settings = release_d17_settings()
    changed = deepcopy(settings)
    changed['lender.d17.dti_tolerance']['rows'][0]['value'] = '0.04'
    with patch('compliance_mcp.atr.current.release_d17_settings', return_value=(lock, changed)):
        assert evaluate_d17_evidence(data)['second_review'] == 'required'
    changed = deepcopy(settings)
    changed['lender.d17.residual_tolerance']['rows'][0]['value'] = '0.49'
    with patch('compliance_mcp.atr.current.release_d17_settings', return_value=(lock, changed)):
        assert evaluate_d17_evidence(data)['reconciliation'] == 'review'
    for key, value in [('reported_dti', '30.0501'), ('reported_residual', '3500.5001'), ('reported_debt', '1500.01')]:
        modified = deepcopy(data)
        modified[key] = value
        assert evaluate_d17_evidence(modified)['second_review'] == 'required'


def test_missing_conflicting_and_subject_dwelling_evidence_hold():
    variants = []
    d = case(); d['income_items'][0]['subject_dwelling'] = True; variants.append(d)
    d = case(); d['income_items'][0]['verified'] = False; variants.append(d)
    d = case(); d['obligations_complete'] = False; variants.append(d)
    d = case(); d['tradelines'][0]['obligation_id'] = 'ref-unknown'; variants.append(d)
    d = case(); d['tradelines'].append(deepcopy(d['tradelines'][0])); variants.append(d)
    d = case(); d['tradelines'][0]['as_of'] = '2027-03-04'; variants.append(d)
    d = case(); d['tradelines'][0]['subject_ref'] = 'ref-other'; variants.append(d)
    d = case(); d['event_date'] = '2027-03-02'; variants.append(d)
    d = case(); d['tradelines'][0]['disposition'] = 'review'; variants.append(d)
    assert all(evaluate_d17_evidence(d) is None for d in variants)


def test_nonpositive_residual_requires_independent_review():
    data = case()
    data['income_items'][0]['amount'] = '1500.00'
    data.update(reported_dti='100', reported_residual='0')
    assert evaluate_d17_evidence(data)['second_review'] == 'required'
    data['second_review'] = dict(record('review'), performed=True)
    assert evaluate_d17_evidence(data)['second_review'] == 'recorded'
    assert evaluate_d17_evidence(data)['ability_decision'] == 'not_evaluated'


def test_missing_or_ambiguous_release_holds():
    lock, settings = release_d17_settings()
    for action in ('missing', 'duplicate', 'operator'):
        changed = deepcopy(settings)
        item = changed['lender.d17.dti_tolerance']
        if action == 'missing': item['rows'] = []
        elif action == 'duplicate': item['rows'].append(deepcopy(item['rows'][0]))
        else: item['operator'] = 'lt'
        with patch('compliance_mcp.atr.current.release_d17_settings', return_value=(lock, changed)):
            assert evaluate_d17_evidence(case()) is None


# The repository's protected test runner uses unittest discovery.
import unittest


class D17CurrentReaderTests(unittest.TestCase):
    test_reconciliation_is_not_ability_decision = staticmethod(test_reconciliation_is_not_ability_decision)
    test_exact_tolerances_and_source_mutation = staticmethod(test_exact_tolerances_and_source_mutation)
    test_missing_conflicting_and_subject_dwelling_evidence_hold = staticmethod(test_missing_conflicting_and_subject_dwelling_evidence_hold)
    test_nonpositive_residual_requires_independent_review = staticmethod(test_nonpositive_residual_requires_independent_review)
    test_missing_or_ambiguous_release_holds = staticmethod(test_missing_or_ambiguous_release_holds)


def test_source_projection_mismatch_holds():
    from pathlib import Path
    original = Path.read_bytes
    def altered(path):
        raw = original(path)
        if path.name == 'lending.json':
            import json
            source = json.loads(raw)
            next(s for s in source['settings'] if s['key'] == 'lender.d17.dti_tolerance')['rows'][0]['value'] = '0.04'
            return json.dumps(source).encode()
        return raw
    with patch('compliance_mcp.atr.current.verify_release', return_value={'bundle_id': 'test'}), patch.object(Path, 'read_bytes', altered):
        assert evaluate_d17_evidence(case()) is None


def test_documented_excluded_tradeline():
    data = case()
    data['tradelines'].append(dict(record('paid'), disposition='paid_off', disposition_documented=True))
    assert evaluate_d17_evidence(data)['reconciliation'] == 'met'
    data['tradelines'][1]['disposition_documented'] = False
    assert evaluate_d17_evidence(data) is None

D17CurrentReaderTests.test_source_projection_mismatch_holds = staticmethod(test_source_projection_mismatch_holds)
D17CurrentReaderTests.test_documented_excluded_tradeline = staticmethod(test_documented_excluded_tradeline)
