"""D05 institution-policy evidence screen; no legal or charter verification."""
from datetime import datetime, timezone
import json
from pathlib import Path
import re

from compliance_common.suite_data import verify_release
from compliance_common.rdd_continuity import select_setting_with_continuity

ROOT = Path(__file__).resolve().parents[2]
POLICY = {
    'dated_charter': 'require dated charter evidence',
    'peer_search_scope': 'Same borrower class and credit purpose, including different terms or collateral.',
    'each_peer_notice_concurrence': 'written notice or affirmative concurrence from each applicable institution before loan',
    'no_peer_signoff': 'independent signoff for no-peer search',
    'silence_is_not_concurrence': 'true',
    'policy_authorization': 'Require applicable board policy and each legally required authorization.',
    'compliance_search_review': 'Compliance verifies the list search basis institution identity and event order; uncertain scope is reviewed.',
}
POLICY_KEYS = {
    'dated_charter': 'lender.d05.dated_charter',
    'peer_search_scope': 'lender.d05.peer_search_scope',
    'each_peer_notice_concurrence': 'lender.d05.each_peer_notice_concurrence',
    'no_peer_signoff': 'lender.d05.no_peer_signoff',
    'silence_is_not_concurrence': 'lender.d05.silence_is_not_concurrence',
    'policy_authorization': 'lender.d05.policy_authorization',
    'compliance_search_review': 'lender.d05.compliance_search_review',
}
REF = re.compile(r'ref-[a-z0-9][a-z0-9-]{0,59}\Z')


def release_d05_settings():
    lock = verify_release(ROOT)
    projection = json.loads((ROOT / 'suite_data/projections/compliance.json').read_bytes())['settings']
    registry = json.loads((ROOT / 'suite_data/config/lending.json').read_bytes())['settings']
    found = {}
    for name in POLICY:
        key = POLICY_KEYS[name]
        items = [item for item in projection if item.get('key') == key]
        sources = [item for item in registry if item.get('key') == key]
        if len(items) != 1 or len(sources) != 1:
            raise ValueError('D05 policy source unavailable')
        item, source = items[0], sources[0]
        if (any(item.get(field) != source.get(field) for field in
                ('key', 'kind', 'scope', 'selector', 'type', 'unit', 'rows'))
                or source.get('reference') != 'D05' or 'compliance' not in source.get('consumers', [])):
            raise ValueError('D05 projection differs from source')
        found[key] = item
    return lock, found


def _ref(value):
    return isinstance(value, str) and REF.fullmatch(value) is not None


def _instant(value):
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z', value):
        raise ValueError('instant unavailable')
    return datetime.fromisoformat(value[:-1] + '+00:00').astimezone(timezone.utc)


def evaluate_d05_policy(evidence):
    """Screen documented peer notice/concurrence, without verifying attestations.

    The loan, search, charter, policies and peer responses must already be
    recorded. The result is not a legal territory decision or peer discovery.
    """
    try:
        keys = {'loan_at', 'review_at', 'location', 'headquarters', 'charter_ref', 'charter_version',
                'charter_effective_at', 'charter_expires_at', 'lender_policy_ref', 'lender_policy_version', 'lender_policy_effective_at', 'lender_policy_expires_at', 'lender_policy_authorized', 'search_ref',
                'search_version', 'search_at', 'search_complete', 'borrower_class_ref', 'credit_purpose_ref',
                'search_borrower_class_ref', 'search_credit_purpose_ref', 'different_terms_included',
                'different_collateral_included', 'reviewer_ref', 'reviewer_role', 'reviewed_at', 'peers', 'no_peer_signoff'}
        if (not isinstance(evidence, dict) or set(evidence) not in
                (keys, keys | {'no_peer_search_signed_by'})):
            return None
        loan, review = _instant(evidence['loan_at']), _instant(evidence['review_at'])
        search, charter = _instant(evidence['search_at']), _instant(evidence['charter_effective_at'])
        if (review < loan or search >= loan or not charter <= loan < _instant(evidence['charter_expires_at'])
                or not _instant(evidence['lender_policy_effective_at']) <= loan < _instant(evidence['lender_policy_expires_at'])
                or evidence['lender_policy_authorized'] is not True or evidence['reviewer_role'] != 'compliance'
                or evidence['search_complete'] is not True or evidence['different_terms_included'] is not True
                or evidence['different_collateral_included'] is not True
                or not _ref(evidence['borrower_class_ref']) or not _ref(evidence['credit_purpose_ref'])
                or evidence['search_borrower_class_ref'] != evidence['borrower_class_ref']
                or evidence['search_credit_purpose_ref'] != evidence['credit_purpose_ref']
                or not search <= _instant(evidence['reviewed_at']) < loan
                or not all(_ref(evidence[k]) for k in ('charter_ref', 'charter_version', 'lender_policy_ref',
                    'lender_policy_version', 'search_ref', 'search_version', 'reviewer_ref'))):
            return None
        location, hq = evidence['location'], evidence['headquarters']
        if location == 'partly_outside' and hq == 'inside':
            required = 'written_notice'
        elif (location == 'partly_outside' and hq == 'outside') or (location == 'wholly_outside' and hq in ('inside', 'outside')):
            required = 'affirmative_concurrence'
        else:
            return None
        peers = evidence['peers']
        if not isinstance(peers, list) or len(peers) > 100:
            return None
        signoff = evidence['no_peer_signoff']
        if not peers:
            fields = {'signer_ref', 'source_ref', 'source_version', 'signed_at', 'signed'}
            if (not isinstance(signoff, dict) or set(signoff) != fields or signoff['signed'] is not True
                    or not all(_ref(signoff[k]) for k in ('signer_ref', 'source_ref', 'source_version'))
                    or (evidence.get('no_peer_search_signed_by') is not None
                        and evidence['no_peer_search_signed_by'] != signoff['signer_ref'])
                    or signoff['signer_ref'] == evidence['reviewer_ref']
                    or not search <= _instant(signoff['signed_at']) <= _instant(evidence['reviewed_at'])):
                return None
        elif signoff is not None or evidence.get('no_peer_search_signed_by') is not None:
            return None
        identities = set()
        for peer in peers:
            fields = {'id', 'policy_ref', 'policy_version', 'response_ref', 'response_version', 'response_kind', 'response_at', 'policy_effective_at', 'policy_expires_at', 'policy_authorized'}
            if (not isinstance(peer, dict) or set(peer) != fields
                    or not all(_ref(peer[k]) for k in ('id', 'policy_ref', 'policy_version', 'response_ref', 'response_version'))
                    or peer['id'] in identities or peer['response_kind'] != required
                    or peer['policy_authorized'] is not True
                    or not _instant(peer['policy_effective_at']) <= loan < _instant(peer['policy_expires_at'])):
                return None
            identities.add(peer['id'])
            response = _instant(peer['response_at'])
            if response < search or response > _instant(evidence['reviewed_at']):
                return None
        lock, settings = release_d05_settings()
        rows = {}
        event_date = loan.date().isoformat()
        legal = select_setting_with_continuity(ROOT, 'terr.chartered_territory.conditions', event_date)
        if not legal or not isinstance(legal['value'], dict):
            return None
        legal_case = ('headquarters_and_operations_inside_partial_outside'
                      if location == 'partly_outside' and hq == 'inside'
                      else 'headquarters_outside_partial_inside' if location == 'partly_outside'
                      else 'wholly_outside')
        legal_expected = {'headquarters_and_operations_inside_partial_outside':
                          'notice_to_all_similar_credit_institutions',
                          'headquarters_outside_partial_inside':
                          'concurrence_of_similar_credit_institutions',
                          'wholly_outside':
                          'policy authorization, no significant shift, concurrence, designation and monitoring'}
        if legal['value'].get(legal_case) != legal_expected[legal_case]:
            return None
        for name, expected in POLICY.items():
            key = POLICY_KEYS[name]
            setting = settings.get(key, {})
            if (setting.get('key') != key or setting.get('kind') != 'policy'
                    or setting.get('scope') != 'lender_decision.d05.' + name or setting.get('selector') != 'event_date'
                    or setting.get('type') != 'text' or setting.get('unit') != 'none'):
                return None
            active = [row for row in setting.get('rows', []) if row.get('status') == 'known'
                      and isinstance(row.get('start'), str) and row['start'] <= event_date
                      and (row.get('end') == 'ongoing' or isinstance(row.get('end'), str) and event_date < row['end'])]
            if len(active) != 1 or not active[0].get('id') or active[0].get('value') != expected:
                return None
            rows[name] = active[0]['id']
        return {'basis': 'institution_policy_evidence_screen', 'bundle_id': lock['bundle_id'], 'policy_rows': rows,
                'no_peer_search_signed_by': signoff['signer_ref'] if not peers else None,
                'territory_setting': legal, 'recorded_screen': 'met', 'required_peer_action': required, 'peer_count': len(peers),
                'charter_and_peer_search': 'attested_not_independently_verified', 'legal_territory': 'not_evaluated',
                'scope': 'recorded_completed_loan_only'}
    except (ValueError, TypeError, KeyError):
        return None
