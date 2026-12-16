from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from compliance_mcp.terr.current import evaluate_d05_policy, release_d05_settings


def case():
    return {'loan_at': '2027-03-05T12:00:00Z', 'review_at': '2027-03-05T13:00:00Z',
            'location': 'partly_outside', 'headquarters': 'inside', 'charter_ref': 'ref-charter',
            'charter_version': 'ref-v1', 'charter_effective_at': '2027-03-03T00:00:00Z', 'charter_expires_at': '2028-01-01T00:00:00Z',
            'lender_policy_ref': 'ref-policy', 'lender_policy_version': 'ref-v1',
            'lender_policy_effective_at': '2027-03-03T00:00:00Z', 'lender_policy_expires_at': '2028-01-01T00:00:00Z', 'lender_policy_authorized': True,
            'search_ref': 'ref-search', 'search_version': 'ref-v1', 'search_at': '2027-03-05T09:00:00Z',
            'search_complete': True, 'borrower_class_ref': 'ref-class', 'credit_purpose_ref': 'ref-purpose',
            'search_borrower_class_ref': 'ref-class', 'search_credit_purpose_ref': 'ref-purpose',
            'different_terms_included': True, 'different_collateral_included': True,
            'reviewer_ref': 'ref-compliance', 'reviewer_role': 'compliance', 'reviewed_at': '2027-03-05T11:00:00Z',
            'no_peer_signoff': None,
            'peers': [{'id': 'ref-peer', 'policy_ref': 'ref-peer-policy', 'policy_version': 'ref-v1',
                       'policy_effective_at': '2027-03-03T00:00:00Z', 'policy_expires_at': '2028-01-01T00:00:00Z', 'policy_authorized': True,
                       'response_ref': 'ref-notice', 'response_version': 'ref-v1',
                       'response_kind': 'written_notice', 'response_at': '2027-03-05T10:00:00Z'}]}


class D05PolicyTests(unittest.TestCase):
    def test_written_notice_and_affirmative_concurrence(self):
        data = case()
        result = evaluate_d05_policy(data)
        self.assertEqual(result['required_peer_action'], 'written_notice')
        self.assertEqual(result['legal_territory'], 'not_evaluated')
        self.assertEqual(result['charter_and_peer_search'], 'attested_not_independently_verified')
        data['headquarters'] = 'outside'
        self.assertIsNone(evaluate_d05_policy(data))
        data['peers'][0]['response_kind'] = 'affirmative_concurrence'
        self.assertEqual(evaluate_d05_policy(data)['required_peer_action'], 'affirmative_concurrence')
        data['location'] = 'wholly_outside'
        self.assertEqual(evaluate_d05_policy(data)['required_peer_action'], 'affirmative_concurrence')

    def test_order_and_uncertain_evidence_hold(self):
        variants = []
        for key, value in [('search_complete', False), ('reviewer_role', 'officer'),
                           ('lender_policy_authorized', False), ('charter_ref', ''),
                           ('loan_at', '2027-03-02T12:00:00Z'), ('different_terms_included', False),
                           ('search_borrower_class_ref', 'ref-other'), ('reviewed_at', '2027-03-05T12:00:00Z')]:
            d = case(); d[key] = value; variants.append(d)
        for key, value in [('response_kind', 'silence'), ('response_at', '2027-03-05T12:00:00Z'),
                           ('response_at', '2027-03-05T08:00:00Z'), ('policy_authorized', False),
                           ('policy_effective_at', '2027-03-06T00:00:00Z'), ('response_ref', '')]:
            d = case(); d['peers'][0][key] = value; variants.append(d)
        d = case(); d['peers'].append(deepcopy(d['peers'][0])); variants.append(d)
        for data in variants:
            self.assertIsNone(evaluate_d05_policy(data))

    def test_no_peer_requires_independent_signoff(self):
        data = case(); data['peers'] = []
        self.assertIsNone(evaluate_d05_policy(data))
        data['no_peer_signoff'] = {'signer_ref': 'ref-compliance', 'source_ref': 'ref-signoff',
                                   'source_version': 'ref-v1', 'signed_at': '2027-03-05T10:30:00Z', 'signed': True}
        self.assertIsNone(evaluate_d05_policy(data))
        data['no_peer_signoff']['signer_ref'] = 'ref-independent'
        self.assertEqual(evaluate_d05_policy(data)['peer_count'], 0)

    def test_changed_missing_ambiguous_and_mismatched_policy_holds(self):
        lock, settings = release_d05_settings()
        for action in ('changed', 'missing', 'duplicate'):
            changed = deepcopy(settings)
            rows = changed['lender.d05.peer_search_scope']['rows']
            if action == 'changed': rows[0]['value'] = 'same collateral only'
            elif action == 'missing': rows.clear()
            else: rows.append(deepcopy(rows[0]))
            with patch('compliance_mcp.terr.current.release_d05_settings', return_value=(lock, changed)):
                self.assertIsNone(evaluate_d05_policy(case()))
        original = Path.read_bytes
        def altered(path):
            raw = original(path)
            if path.name == 'lending.json':
                source = json.loads(raw)
                next(s for s in source['settings'] if s['key'] == 'lender.d05.peer_search_scope')['rows'][0]['value'] = 'same collateral only'
                return json.dumps(source).encode()
            return raw
        with patch('compliance_mcp.terr.current.verify_release', return_value={'bundle_id': 'test'}), patch.object(Path, 'read_bytes', altered):
            self.assertIsNone(evaluate_d05_policy(case()))
