"""D18 per-person report, score and notice evidence; not a legal decision."""
from datetime import datetime, timezone
import json
from pathlib import Path
import re
from compliance_common.suite_data import verify_release

ROOT=Path(__file__).resolve().parents[2]
POLICY={
    'lender.d18.residential_score_route':'document qualification per consumer',
    'lender.d18.other_notice_route':'ordinary risk-based pricing notice for other supported transactions',
    'lender.d18.report_score_use_separate':'record report and score use separately',
    'lender.d18.no_assumed_proxy':'no assumed cutoff proxy or prescreen',
    'lender.d18.each_consumer_delivery':'evidence of delivery to each consumer',
}
REF=re.compile(r'ref-[a-z0-9][a-z0-9-]{0,59}\Z')


def release_person_notice_settings():
    lock=verify_release(ROOT)
    registry=json.loads((ROOT/'suite_data/config/lending.json').read_bytes())['settings']
    projection=json.loads((ROOT/'suite_data/projections/compliance.json').read_bytes())['settings']
    found={}
    for key in POLICY:
        source=[s for s in registry if s.get('key')==key]
        item=[s for s in projection if s.get('key')==key]
        if len(source)!=1 or len(item)!=1:raise ValueError('D18 source unavailable')
        source,item=source[0],item[0]
        if (any(source.get(field)!=item.get(field) for field in ('key','kind','scope','selector','type','unit','rows'))
                or source.get('reference')!='D18' or 'compliance' not in source.get('consumers',[])):
            raise ValueError('D18 projection differs from source')
        found[key]=item
    return lock,found


def _ref(value):return isinstance(value,str) and REF.fullmatch(value) is not None


def _time(value):
    if not isinstance(value,str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z',value):raise ValueError('time')
    return datetime.fromisoformat(value[:-1]+'+00:00').astimezone(timezone.utc)


def review_person_notice_evidence(evidence):
    """Review attested per-consumer provenance, never infer legal applicability.

    Values, scores, names, addresses and notice contents are not accepted or
    returned. An absent notice is unrecorded, not proof that delivery failed.
    """
    try:
        fields={'request_ref','decision_ref','decision_at','review_at','consumers_complete','consumers'}
        if (not isinstance(evidence,dict) or set(evidence)!=fields
                or not all(_ref(evidence[k]) for k in ('request_ref','decision_ref'))
                or evidence['consumers_complete'] is not True):return None
        decision,reviewed=_time(evidence['decision_at']),_time(evidence['review_at'])
        if decision>reviewed:return None
        lock,settings=release_person_notice_settings();rows={}
        for key,expected in POLICY.items():
            setting=settings.get(key,{})
            if (setting.get('key')!=key or setting.get('kind')!='policy' or setting.get('selector')!='event_date'
                    or setting.get('scope')!='lender_decision.d18.'+key.rsplit('.',1)[1]
                    or setting.get('type')!='text' or setting.get('unit')!='none'):return None
            day=decision.date().isoformat()
            active=[r for r in setting.get('rows',[]) if r.get('status')=='known' and isinstance(r.get('start'),str)
                    and r['start']<=day and (r.get('end')=='ongoing' or isinstance(r.get('end'),str) and day<r['end'])]
            if len(active)!=1 or not active[0].get('id') or active[0].get('value')!=expected:return None
            rows[key]=active[0]['id']
        people=evidence['consumers']
        if not isinstance(people,list) or not 1<=len(people)<=100:return None
        ids=set();counts={'actual':0,'presumed':0,'not_recorded':0};report_only=score_used=0
        fields={'id','use_source_ref','use_source_version','use_recorded_at','report_used','report_ref','report_version','report_owner_ref',
                'score_used','score_source_ref','score_source_version','score_owner_ref','score_report_ref','score_report_version',
                'route','qualification_ref','qualification_version','qualification_at','qualification_confirmed','notice'}
        for person in people:
            if (not isinstance(person,dict) or set(person)!=fields
                    or not all(_ref(person[k]) for k in ('id','use_source_ref','use_source_version')) or person['id'] in ids
                    or not isinstance(person['report_used'],bool) or not isinstance(person['score_used'],bool)
                    or person['route'] not in ('adverse_action','ordinary_risk','residential_score')
                    or _time(person['use_recorded_at'])>decision):return None
            ids.add(person['id'])
            if person['report_used']:
                if not _ref(person['report_ref']) or not _ref(person['report_version']) or person['report_owner_ref']!=person['id']:return None
            elif any(person[k] is not None for k in ('report_ref','report_version','report_owner_ref')):return None
            if person['score_used']:
                if (not person['report_used'] or not _ref(person['score_source_ref']) or not _ref(person['score_source_version'])
                        or person['score_owner_ref']!=person['id'] or person['score_report_ref']!=person['report_ref']
                        or person['score_report_version']!=person['report_version']):return None
                score_used+=1
            else:
                if any(person[k] is not None for k in ('score_source_ref','score_source_version','score_owner_ref','score_report_ref','score_report_version')):return None
                if person['report_used']:report_only+=1
            if person['route']=='residential_score':
                if (person['qualification_confirmed'] is not True or not _ref(person['qualification_ref']) or not _ref(person['qualification_version'])
                        or _time(person['qualification_at'])>decision):return None
            elif any(person[k] is not None for k in ('qualification_ref','qualification_version','qualification_at','qualification_confirmed')):return None
            notice=person['notice']
            if notice is None:
                counts['not_recorded']+=1
                continue
            nfields={'recipient_ref','request_ref','decision_ref','route','notice_ref','notice_version','sent_at',
                     'delivery_kind','receipt_ref','receipt_version','receipt_at','receipt_recipient_ref',
                     'receipt_notice_ref','receipt_notice_version','presumption_basis_ref'}
            if (not isinstance(notice,dict) or set(notice)!=nfields or notice['recipient_ref']!=person['id']
                    or notice['request_ref']!=evidence['request_ref'] or notice['decision_ref']!=evidence['decision_ref']
                    or notice['route']!=person['route']
                    or not all(_ref(notice[k]) for k in ('notice_ref','notice_version','receipt_ref','receipt_version'))
                    or notice['receipt_recipient_ref']!=person['id'] or notice['receipt_notice_ref']!=notice['notice_ref']
                    or notice['receipt_notice_version']!=notice['notice_version']
                    or notice['delivery_kind'] not in ('actual','presumed')):return None
            if notice['delivery_kind']=='presumed':
                if not _ref(notice['presumption_basis_ref']):return None
            elif notice['presumption_basis_ref'] is not None:return None
            if not decision<=_time(notice['sent_at'])<=_time(notice['receipt_at'])<=reviewed:return None
            counts[notice['delivery_kind']]+=1
        return {'basis':'institution_policy_per_consumer_evidence','bundle_id':lock['bundle_id'],'policy_rows':rows,
                'consumer_count':len(ids),'report_only_count':report_only,'score_used_count':score_used,
                'receipt_counts':counts,'legal_applicability':'not_evaluated','notice_content':'not_evaluated',
                'notice_timing':'not_evaluated','presumption_sufficiency':'not_evaluated',
                'notice_action':'not_performed','evidence':'attested_not_independently_verified'}
    except (ValueError,TypeError,KeyError):return None
