"""Check attested pre-issue ordering for one shared-cost reconciliation."""
from datetime import datetime
import re

from .current import reconcile_recorded_costs

REF = re.compile(r'ref-[a-z0-9][a-z0-9-]{0,59}\Z')
TIME = re.compile(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z\Z')


def _ref(value):
    return isinstance(value, str) and REF.fullmatch(value) is not None


def _time(value):
    if not isinstance(value, str) or not TIME.fullmatch(value):
        raise ValueError('invalid time')
    return datetime.fromisoformat(value[:-1] + '+00:00')


def review_preissue_shared_cost(evidence):
    """Review recorded order; do not infer settlement, ownership or EIR."""
    try:
        if not isinstance(evidence, dict) or set(evidence) != {'cost_evidence', 'reconciliation', 'issue', 'review_at'}:
            return None
        cost = evidence['cost_evidence']
        if not isinstance(cost, dict) or not isinstance(cost.get('shared_cost'), dict):
            return None
        rec = evidence['reconciliation']
        rec_fields = {'holder_ref', 'cost_source_ref', 'cost_source_version', 'source_ref', 'source_version', 'at', 'shares'}
        if (not isinstance(rec, dict) or set(rec) != rec_fields
                or rec['holder_ref'] != cost.get('holder_ref')
                or rec['cost_source_ref'] != cost['shared_cost'].get('source_ref')
                or rec['cost_source_version'] != cost['shared_cost'].get('source_version')
                or rec['shares'] != cost['shared_cost'].get('shares')
                or not all(_ref(rec[k]) for k in ('source_ref', 'source_version'))):
            return None
        issue = evidence['issue']
        issue_fields = {'holder_ref', 'loan_refs', 'source_ref', 'source_version', 'at', 'issued'}
        if (not isinstance(issue, dict) or set(issue) != issue_fields
                or issue['holder_ref'] != cost.get('holder_ref') or issue['issued'] is not True
                or not all(_ref(issue[k]) for k in ('source_ref', 'source_version'))
                or not isinstance(issue['loan_refs'], list)
                or not all(_ref(item) for item in issue['loan_refs'])
                or len(issue['loan_refs']) != len(set(issue['loan_refs']))):
            return None
        loans = cost.get('loans')
        if (not isinstance(loans, list) or any(not isinstance(loan, dict) or not _ref(loan.get('id')) for loan in loans)
                or set(issue['loan_refs']) != {loan['id'] for loan in loans}):
            return None
        reconciled, issued, reviewed = _time(rec['at']), _time(issue['at']), _time(evidence['review_at'])
        if reconciled.date().isoformat() != cost.get('event_date') or not reconciled < issued <= reviewed:
            return None
        result = reconcile_recorded_costs(cost)
        if result is None:
            return None
        return {'basis': 'institution_policy_preissue_reconciliation', 'bundle_id': result['bundle_id'],
                'policy_rows': result['policy_rows'], 'reconciliation': 'attested_before_issue',
                'scope': 'one_shared_cost_record', 'source_and_issue': 'attested_not_independently_verified',
                'cost_settlement': 'not_evaluated', 'ownership': 'not_evaluated', 'redemption': 'not_evaluated',
                'eir': 'not_calculated', 'legal_apr': 'not_calculated', 'issue_action': 'not_performed'}
    except (ValueError, TypeError, KeyError):
        return None
