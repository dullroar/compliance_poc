"""Conditional native first-lien HPML escrow result at the released source date."""
from datetime import date, datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from compliance_common.suite_data import verify_release

ROOT=Path(__file__).resolve().parents[2]
SOURCE='ecfr-12-cfr-1026-35-2026-10-07'
REF=re.compile(r'ref-[a-z0-9][a-z0-9-]{0,59}\Z')


def _ref(value):return isinstance(value,str) and REF.fullmatch(value) is not None


def _time(value):
    if not isinstance(value,str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z',value):raise ValueError('time')
    return datetime.fromisoformat(value[:-1]+'+00:00').astimezone(timezone.utc)


def _source():
    lock=verify_release(ROOT)
    records=json.loads((ROOT/'suite_data/authorities/index.json').read_bytes())['records']
    matches=[r for r in records if r.get('source',{}).get('id')==SOURCE]
    if len(matches)!=1:raise ValueError('HPML source unavailable')
    source=matches[0];path=ROOT/source['path']
    if (path.is_symlink() or not path.is_file() or source['source'].get('issue_date')!='2026-10-07'
            or hashlib.sha256(path.read_bytes()).hexdigest()!=source['sha256']):raise ValueError('HPML source differs')
    return lock


def evaluate_recorded_escrow_snapshot(case,evidence):
    """Return one native escrow result, conditional on independently unverified inputs.

    Supports the 2026-10-07 source snapshot only. No exemption is inferred or
    adjudicated, and no synthetic scenario or later legal window is used.
    """
    try:
        allowed={'rate_set_date','consumer_purpose','closed_end','secured_by_principal_dwelling','lien_position',
                 'principal_obligation','apr','apor','apor_reference','pricing_product','units','application_date','consummation_date'}
        if not isinstance(case,dict) or set(case)!=allowed:return None
        if (case['rate_set_date']!='2026-10-07' or case['consummation_date']!='2026-10-07'
                or case['lien_position']!='first' or any(case[k] is not True for k in ('consumer_purpose','closed_end','secured_by_principal_dwelling'))):return None
        application=date.fromisoformat(case['application_date'])
        if application.isoformat()!=case['application_date'] or application>date(2026,10,7):return None
        fields={'request_ref','request_version','rate_set_at','consummation_at','review_at','pricing_ref','pricing_version',
                'pricing_review_ref','pricing_review_version','pricing_reviewed_at','exception_claimed','exception_record_ref',
                'exception_record_version','exception_recorded_at','account'}
        if (not isinstance(evidence,dict) or set(evidence)!=fields
                or not all(_ref(evidence[k]) for k in ('request_ref','request_version','pricing_ref','pricing_version','pricing_review_ref','pricing_review_version','exception_record_ref','exception_record_version'))
                or evidence['exception_claimed'] is not False):return None
        rate,closing,reviewed=(_time(evidence[k]) for k in ('rate_set_at','consummation_at','review_at'))
        if (rate.date()!=date(2026,10,7) or closing.date()!=date(2026,10,7)
                or not rate<=_time(evidence['pricing_reviewed_at'])<=closing<=reviewed
                or _time(evidence['exception_recorded_at'])>closing):return None
        account=evidence['account']
        if not isinstance(account,dict) or set(account)!={'request_ref','request_version','status','source_ref','source_version','recorded_at','established_at','as_of_at'}:
            return None
        if account['request_ref']!=evidence['request_ref'] or account['request_version']!=evidence['request_version'] or account['status'] not in ('established','not_established','unknown'):
            return None
        native_case=dict(case)
        if account['status']=='unknown':
            if any(account[k] is not None for k in ('source_ref','source_version','recorded_at','established_at','as_of_at')):return None
        else:
            if not all(_ref(account[k]) for k in ('source_ref','source_version')):return None
            recorded=_time(account['recorded_at'])
            if recorded>reviewed:return None
            if account['status']=='established':
                established=_time(account['established_at'])
                if not established<closing or not established<=_time(account['as_of_at'])<=recorded<closing:return None
                native_case['escrow_established_before_consummation']=True
            else:
                if account['established_at'] is not None or _time(account['as_of_at'])!=closing or recorded<=closing:return None
                native_case['escrow_established_before_consummation']=False
        lock=_source()
        from .rules import evaluate_hpml_current
        native=evaluate_hpml_current(native_case)
        if native.get('final_classification')!='HPML':return None
        rules=[r for r in native['rule_results'] if r['rule_id']=='HPML-ESCROW']
        if len(rules)!=1 or rules[0]['outcome'] not in ('satisfied','not_satisfied','unable_to_determine'):return None
        return {'basis':'conditional_native_source_date_escrow','bundle_id':lock['bundle_id'],'source_reference':SOURCE,
                'source_date':'2026-10-07','rule_id':'HPML-ESCROW','outcome':rules[0]['outcome'],
                'pricing_and_account':'attested_not_independently_verified','exception_availability':'not_evaluated',
                'legal_compliance':'not_evaluated','small_creditor_qm':'not_evaluated','scope':'first_lien_recorded_no_exemption_claim'}
    except (ValueError,TypeError,KeyError):return None
