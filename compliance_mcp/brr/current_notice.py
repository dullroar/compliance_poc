"""Separate dated BRR native notice and D02 courtesy evidence screens."""
from datetime import date, datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from compliance_common.suite_data import verify_release

ROOT = Path(__file__).resolve().parents[2]
POLICY = {
    'lender.d02.each_borrower_courtesy': 'each borrower by closing including TILA courtesy',
    'lender.d02.formal_notice_separate': 'separate legal recipient and formal disclosure',
    'lender.d02.unknown_scope_hold': 'review when TILA scope unknown',
}
SOURCE_IDS = ('ecfr-12-cfr-617-7000-2026-12-07', 'ecfr-12-cfr-617-7100-2026-12-07',
              'ecfr-12-cfr-617-7120-2026-12-07', 'ecfr-12-cfr-617-7200-2026-12-07')
REF = re.compile(r'ref-[a-z0-9][a-z0-9-]{0,59}\Z')


def _ref(value):
    return isinstance(value, str) and REF.fullmatch(value) is not None


def _date(value):
    if not isinstance(value, str): raise ValueError('date unavailable')
    result = date.fromisoformat(value)
    if result.isoformat() != value: raise ValueError('date unavailable')
    return result


def _time(value):
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z', value): raise ValueError('time unavailable')
    return datetime.fromisoformat(value[:-1] + '+00:00').astimezone(timezone.utc)


def release_d02_settings():
    lock = verify_release(ROOT)
    projection = json.loads((ROOT / 'suite_data/projections/compliance.json').read_bytes())['settings']
    registry = json.loads((ROOT / 'suite_data/config/lending.json').read_bytes())['settings']
    result = {}
    for key in POLICY:
        selected = [x for x in projection if x.get('key') == key]
        sources = [x for x in registry if x.get('key') == key]
        if len(selected) != 1 or len(sources) != 1: raise ValueError('D02 source unavailable')
        item, source = selected[0], sources[0]
        if (any(item.get(field) != source.get(field) for field in ('key','kind','scope','selector','type','unit','rows'))
                or source.get('reference') != 'D02' or 'compliance' not in source.get('consumers', [])):
            raise ValueError('D02 projection differs from source')
        result[key] = item
    return lock, result


def _verify_native_sources():
    lock = verify_release(ROOT)
    records = json.loads((ROOT / 'suite_data/authorities/index.json').read_bytes())['records']
    for source_id in SOURCE_IDS:
        matches = [r for r in records if r.get('source', {}).get('id') == source_id]
        if len(matches) != 1: raise ValueError('BRR source unavailable')
        record = matches[0]
        path = ROOT / record['path']
        if (path.is_symlink() or not path.is_file() or record.get('source', {}).get('issue_date') != '2026-12-07'
                or hashlib.sha256(path.read_bytes()).hexdigest() != record['sha256']):
            raise ValueError('BRR source differs from release')
    return lock


def evaluate_formal_snapshot(case):
    """Return the native BRR notice result only at the exact 2026-12-07 snapshot.

    This validates a completed approved loan and does not establish D02 courtesy,
    any later legal applicability, or the result of a borrower's review request.
    """
    try:
        if not isinstance(case, dict) or case.get('loan_closed') is not True or case.get('decision') != 'approved': return None
        if not isinstance(case.get('subject_to_tila'), bool) or not isinstance(case.get('more_than_one_rate_offered'), bool): return None
        if any(_date(case.get(k)).isoformat() != '2026-12-07' for k in ('closing_date','review_date')): return None
        if not _date(case.get('application_date')) <= _date(case.get('decision_date')) <= _date(case['closing_date']): return None
        notice_date = (case.get('rate_review_notice') or {}).get('date')
        if notice_date is not None and not _date(case['application_date']) <= _date(notice_date) <= _date(case['review_date']): return None
        lock = _verify_native_sources()
        from .rules import evaluate_brr
        decision = evaluate_brr(case)
        rules = {r['rule_id']: r for r in decision['rule_results']}
        coverage = rules.get('BRR-COVERAGE', {}).get('outcome')
        notice = rules.get('BRR-RATE-REVIEW-NOTICE', {}).get('outcome')
        if coverage != 'applies' or notice not in ('satisfied','not_satisfied','unable_to_determine','does_not_apply'): return None
        return {'basis': 'native_source_date_notice', 'bundle_id': lock['bundle_id'], 'source_date': '2026-12-07',
                'coverage': coverage, 'rule_id': 'BRR-RATE-REVIEW-NOTICE', 'outcome': notice,
                'courtesy': 'not_evaluated', 'requested_rate_review': 'not_evaluated',
                'evidence': 'attested_not_independently_verified'}
    except (ValueError, TypeError, KeyError):
        return None


def evaluate_courtesy_policy(evidence):
    """Screen D02 notices to each attested borrower; not a formal legal result."""
    try:
        fields = {'application_at','closing_at','tila_scope','borrowers_complete','borrowers','request_ref','request_version'}
        if (not isinstance(evidence, dict) or set(evidence) != fields or not isinstance(evidence['tila_scope'], bool)
                or evidence['borrowers_complete'] is not True or not _ref(evidence['request_ref']) or not _ref(evidence['request_version'])): return None
        application, closing = _time(evidence['application_at']), _time(evidence['closing_at'])
        if application > closing: return None
        borrowers = evidence['borrowers']
        if not isinstance(borrowers, list) or not 1 <= len(borrowers) <= 100: return None
        ids = set()
        for borrower in borrowers:
            keys = {'id','principal_liability','notice_ref','notice_version','sent_at','receipt_ref','receipt_version',
                    'receipt_at','receipt_recipient','receipt_notice_ref','receipt_notice_version',
                    'in_writing','states_rate_review_right'}
            if (not isinstance(borrower, dict) or set(borrower) != keys
                    or not all(_ref(borrower[k]) for k in ('id','notice_ref','notice_version','receipt_ref','receipt_version'))
                    or not isinstance(borrower['principal_liability'], bool) or borrower['in_writing'] is not True
                    or borrower['states_rate_review_right'] is not True or borrower['id'] in ids
                    or borrower['receipt_recipient'] != borrower['id'] or borrower['receipt_notice_ref'] != borrower['notice_ref']
                    or borrower['receipt_notice_version'] != borrower['notice_version']
                    or not application <= _time(borrower['sent_at']) <= _time(borrower['receipt_at']) <= closing): return None
            ids.add(borrower['id'])
        lock, settings = release_d02_settings()
        rows = {}
        event = closing.date().isoformat()
        for key, expected in POLICY.items():
            s = settings.get(key, {})
            if (s.get('key') != key or s.get('kind') != 'policy' or s.get('scope') != 'lender_decision.d02.' + key.rsplit('.',1)[1]
                    or s.get('selector') != 'event_date' or s.get('type') != 'text' or s.get('unit') != 'none'): return None
            active = [r for r in s.get('rows',[]) if r.get('status') == 'known' and isinstance(r.get('start'),str)
                      and r['start'] <= event and (r.get('end') == 'ongoing' or isinstance(r.get('end'),str) and event < r['end'])]
            if len(active) != 1 or not active[0].get('id') or active[0].get('value') != expected: return None
            rows[key] = active[0]['id']
        return {'basis':'institution_policy_courtesy_evidence', 'bundle_id':lock['bundle_id'], 'policy_rows':rows,
                'courtesy':'recorded_for_attested_borrowers', 'borrower_count':len(ids),
                'formal_notice':'not_evaluated', 'legal_coverage':'not_evaluated', 'requested_rate_review':'not_evaluated',
                'evidence':'attested_not_independently_verified', 'scope':'completed_loan_only'}
    except (ValueError, TypeError, KeyError):
        return None
