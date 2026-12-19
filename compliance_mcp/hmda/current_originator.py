"""Bounded FIG-95 assignment evidence; raw originator identifiers stay local."""
from datetime import datetime, timezone
import json
from pathlib import Path
import re
from compliance_common.suite_data import verify_release
from .current_evidence import _guide

ROOT = Path(__file__).resolve().parents[2]
POLICY = {
    'lender.d14.action_date_originator': 'primary responsibility at action date',
    'lender.d14.independent_correction': 'compliance specialist independently approves correction',
    'lender.d14.source_reason_lineage': 'source reason and superseded assignment required',
    'lender.d14.locked_amendment': 'retain locked original and linked amendment proposal',
}
FIG = 'hmda.fig.overview_by_reporting_year'
REF = re.compile(r'ref-[a-z0-9][a-z0-9-]{0,59}\Z')
HASH = re.compile(r'[0-9a-f]{64}\Z')


def release_originator_settings():
    lock = verify_release(ROOT)
    registry = json.loads((ROOT / 'suite_data/config/lending.json').read_bytes())['settings']
    projected = json.loads((ROOT / 'suite_data/projections/compliance.json').read_bytes())['settings']
    result = {}
    for key in [*POLICY, FIG]:
        source = [s for s in registry if s.get('key') == key]
        item = [s for s in projected if s.get('key') == key]
        if len(source) != 1 or len(item) != 1: raise ValueError('D14 source unavailable')
        source, item = source[0], item[0]
        if (any(source.get(field) != item.get(field) for field in ('key','kind','scope','selector','type','unit','rows'))
                or 'compliance' not in source.get('consumers', []) or (key != FIG and source.get('reference') != 'D14')):
            raise ValueError('D14 source mismatch')
        result[key] = item
    return lock, result


def _ref(value):
    return isinstance(value,str) and REF.fullmatch(value) is not None


def _time(value):
    if not isinstance(value,str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z',value): raise ValueError('time')
    return datetime.fromisoformat(value[:-1] + '+00:00').astimezone(timezone.utc)


def _row(setting, day):
    rows = [r for r in setting.get('rows',[]) if r.get('status')=='known' and isinstance(r.get('start'),str)
            and r['start']<=day and (r.get('end')=='ongoing' or isinstance(r.get('end'),str) and day<r['end'])]
    return rows[0] if len(rows)==1 and rows[0].get('id') else None


def review_originator_evidence(evidence):
    """Review opaque assignment and correction references, not registry status.

    Locked digests and source claims are attested; no LAR or identifier is read.
    This returns a review or proposal only and never edits or submits a register.
    """
    try:
        fields={'institution_ref','reporting_year','application_ref','request_ref','review_at','action',
                'assignments_complete','assignments','register','correction'}
        if (not isinstance(evidence,dict) or set(evidence)!=fields
                or not all(_ref(evidence[k]) for k in ('institution_ref','application_ref','request_ref'))
                or evidence['assignments_complete'] is not True): return None
        year=evidence['reporting_year']
        if not isinstance(year,int) or isinstance(year,bool) or year not in (2026,2027): return None
        reviewed=_time(evidence['review_at'])
        action=evidence['action']
        action_fields={'at','recorded_at','source_ref','source_version','kind'}
        if (not isinstance(action,dict) or set(action)!=action_fields
                or not all(_ref(action[k]) for k in ('source_ref','source_version'))
                or action['kind'] not in ('originated','denied','withdrawn','purchased')): return None
        at,observed=_time(action['at']),_time(action['recorded_at'])
        if at.year!=year or not at<=observed<=reviewed: return None
        lock,settings=release_originator_settings()
        guide=_guide(settings,year)
        if not guide:return None
        rows={}
        for key,expected in POLICY.items():
            setting=settings.get(key,{})
            selector='decision_date' if key=='lender.d14.action_date_originator' else 'event_date'
            if (setting.get('key')!=key or setting.get('kind')!='policy' or setting.get('selector')!=selector
                    or setting.get('scope')!='lender_decision.d14.'+key.rsplit('.',1)[1]
                    or setting.get('type')!='text' or setting.get('unit')!='none'): return None
            day=at.date().isoformat() if selector=='decision_date' else reviewed.date().isoformat()
            row=_row(setting,day)
            if not row or row.get('value')!=expected:return None
            rows[key]=row['id']
        register=evidence['register']
        rfields={'id','institution_ref','reporting_year','application_ref','request_ref','state','recorded_at',
                 'source_ref','source_version','assignment_ref','person_ref','identifier_evidence_ref',
                 'locked_at','locked_digest','retained_digest'}
        if (not isinstance(register,dict) or set(register)!=rfields or register['state'] not in ('draft','locked')
                or any(register[k]!=evidence[k] for k in ('institution_ref','reporting_year','application_ref','request_ref'))
                or not all(_ref(register[k]) for k in ('id','source_ref','source_version','assignment_ref','person_ref','identifier_evidence_ref'))
                or not at<=_time(register['recorded_at'])<=reviewed): return None
        if register['state']=='draft':
            if any(register[k] is not None for k in ('locked_at','locked_digest','retained_digest')):return None
            integrity='draft_attested'
        else:
            if (not isinstance(register['locked_digest'],str) or not HASH.fullmatch(register['locked_digest'])
                    or register['retained_digest']!=register['locked_digest']
                    or not at<=_time(register['locked_at'])<=_time(register['recorded_at'])):return None
            integrity='matching_attested_digests'
        assignments=evidence['assignments']
        if not isinstance(assignments,list) or not 1<=len(assignments)<=100:return None
        ids=set(); matches=[]
        afields={'id','person_ref','institution_ref','application_ref','request_ref','source_ref','source_version',
                 'recorded_at','primary_from','primary_until','identifier_evidence_ref'}
        for assignment in assignments:
            if (not isinstance(assignment,dict) or set(assignment)!=afields
                    or any(assignment[k]!=evidence[k] for k in ('institution_ref','application_ref','request_ref'))
                    or not all(_ref(assignment[k]) for k in ('id','person_ref','source_ref','source_version','identifier_evidence_ref'))
                    or assignment['id'] in ids):return None
            ids.add(assignment['id'])
            start,end,recorded=(_time(assignment[k]) for k in ('primary_from','primary_until','recorded_at'))
            if not start<end or recorded>reviewed:return None
            if start<=at<end: matches.append(assignment)
        if len(matches)!=1:return None
        chosen=matches[0]
        original_matches=(register['assignment_ref']==chosen['id'] and register['person_ref']==chosen['person_ref']
                          and register['identifier_evidence_ref']==chosen['identifier_evidence_ref'])
        correction=evidence['correction']
        if original_matches:
            if correction is not None or _time(chosen['recorded_at']) > _time(register['recorded_at']):return None
            result='unchanged'
        else:
            cfields={'supersedes_assignment_ref','replacement_assignment_ref','source_ref','source_version','reason_ref',
                     'requested_by','approved_by','approver_role','requested_at','approved_at','recorded_at','locked_digest'}
            if (not isinstance(correction,dict) or set(correction)!=cfields
                    or correction['supersedes_assignment_ref']!=register['assignment_ref']
                    or correction['replacement_assignment_ref']!=chosen['id']
                    or not all(_ref(correction[k]) for k in ('source_ref','source_version','reason_ref','requested_by','approved_by'))
                    or correction['requested_by']==correction['approved_by'] or correction['approver_role']!='compliance_specialist'
                    or _time(register['recorded_at'])>_time(correction['requested_at'])
                    or _time(chosen['recorded_at'])>_time(correction['requested_at'])
                    or not at<=_time(correction['requested_at'])<=_time(correction['approved_at'])<=_time(correction['recorded_at'])<=reviewed
                    or (register['state']=='locked' and correction['locked_digest']!=register['locked_digest'])
                    or (register['state']=='draft' and correction['locked_digest'] is not None)):return None
            for key in ('lender.d14.independent_correction','lender.d14.source_reason_lineage','lender.d14.locked_amendment'):
                selected=_row(settings[key],_time(correction['approved_at']).date().isoformat())
                if not selected or selected.get('value')!=POLICY[key]:return None
            result='linked_amendment_proposed' if register['state']=='locked' else 'draft_successor_proposed'
        return {'basis':'institution_policy_assignment_evidence','bundle_id':lock['bundle_id'],'fig_row':guide,'policy_rows':rows,
                'assignment_review':result,'register_integrity':integrity,'evidence':'attested_not_independently_verified',
                'registration_status':'not_evaluated','reportability':'not_evaluated','submission':'not_evaluated',
                'fig_field_code_parity':'not_evaluated','raw_identifier':'not_read','register_write':'not_performed'}
    except (ValueError,TypeError,KeyError,OverflowError):
        return None
