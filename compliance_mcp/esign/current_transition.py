"""D04 event-order evidence; no delivery or legal-validity decision."""
from datetime import datetime, timezone
import json
from pathlib import Path
import re
from compliance_common.suite_data import verify_release

ROOT=Path(__file__).resolve().parents[2]
POLICY={
    'lender.d04.withdrawal_suppression':('receipt_date','immediate on receipt'),
    'lender.d04.cancel_queued_sends':('receipt_date','cancel each scoped queued electronic send'),
    'lender.d04.paper_route':('event_date','paper until fresh consent'),
    'lender.d04.fresh_person_class_consent':('event_date','affirmative consent per person and document class'),
    'lender.d04.uncertain_order_review':('event_date','review uncertain event order'),
    'lender.d04.affirmative_before_first_act':('receipt_date','Require recorded affirmative consent before the first covered electronic act.'),
    'lender.d04.separate_receipt_effect':('receipt_date','Record withdrawal receipt and effect separately for each person and document class.'),
}
REF=re.compile(r'ref-[a-z0-9][a-z0-9-]{0,59}\Z')


def release_transition_settings():
    lock=verify_release(ROOT)
    registry=json.loads((ROOT/'suite_data/config/lending.json').read_bytes())['settings']
    projection=json.loads((ROOT/'suite_data/projections/compliance.json').read_bytes())['settings']
    found={}
    for key in POLICY:
        source=[s for s in registry if s.get('key')==key]
        item=[s for s in projection if s.get('key')==key]
        if len(source)!=1 or len(item)!=1:raise ValueError('D04 source unavailable')
        source,item=source[0],item[0]
        if (any(source.get(field)!=item.get(field) for field in ('key','kind','scope','selector','type','unit','rows'))
                or source.get('reference')!='D04' or 'compliance' not in source.get('consumers',[])):
            raise ValueError('D04 projection differs from source')
        found[key]=item
    return lock,found


def _ref(value):return isinstance(value,str) and REF.fullmatch(value) is not None


def _time(value):
    if not isinstance(value,str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z',value):raise ValueError('time')
    return datetime.fromisoformat(value[:-1]+'+00:00').astimezone(timezone.utc)


def review_withdrawal_transition(evidence):
    """Review scoped attested event order; never send or determine legal validity."""
    try:
        fields={'request_ref','person_ref','document_class_ref','review_at','initial_consent','withdrawal',
                'fresh_consent','queue_complete','queue','send_history_complete','sends','blocked_attempts','paper_delivery'}
        if (not isinstance(evidence,dict) or set(evidence)!=fields
                or not all(_ref(evidence[k]) for k in ('request_ref','person_ref','document_class_ref'))
                or evidence['queue_complete'] is not True or evidence['send_history_complete'] is not True):return None
        reviewed=_time(evidence['review_at'])
        scope=('request_ref','person_ref','document_class_ref')
        def scoped(item):return all(item[k]==evidence[k] for k in scope)
        consent=evidence['initial_consent']
        cfields={*scope,'id','source_ref','source_version','at','affirmative'}
        if (not isinstance(consent,dict) or set(consent)!=cfields or not scoped(consent)
                or not all(_ref(consent[k]) for k in ('id','source_ref','source_version')) or consent['affirmative'] is not True):return None
        initial=_time(consent['at'])
        withdrawal=evidence['withdrawal']
        wfields={*scope,'id','source_ref','source_version','received_at','effective_at'}
        if (not isinstance(withdrawal,dict) or set(withdrawal)!=wfields or not scoped(withdrawal)
                or not all(_ref(withdrawal[k]) for k in ('id','source_ref','source_version'))):return None
        received,effective=_time(withdrawal['received_at']),_time(withdrawal['effective_at'])
        if not initial<received<=effective<=reviewed:return None
        fresh=evidence['fresh_consent'];fresh_at=None
        if fresh is not None:
            if (not isinstance(fresh,dict) or set(fresh)!=cfields or not scoped(fresh)
                    or not all(_ref(fresh[k]) for k in ('id','source_ref','source_version'))
                    or fresh['id']==consent['id'] or fresh['affirmative'] is not True):return None
            fresh_at=_time(fresh['at'])
            if not effective<fresh_at<=reviewed:return None
        paper=evidence['paper_delivery']
        paper_sent_at=None
        if paper is None:paper_status='not_recorded'
        else:
            pfields={*scope,'document_ref','document_version','source_ref','source_version','sent_at','receipt_at','receipt_ref',
                     'receipt_person_ref','receipt_document_ref','receipt_document_version'}
            if (not isinstance(paper,dict) or set(paper)!=pfields or not scoped(paper)
                    or not all(_ref(paper[k]) for k in ('document_ref','document_version','source_ref','source_version','receipt_ref'))
                    or paper['receipt_person_ref']!=evidence['person_ref'] or paper['receipt_document_ref']!=paper['document_ref']
                    or paper['receipt_document_version']!=paper['document_version']
                    or not received<=_time(paper['sent_at'])<=_time(paper['receipt_at'])<=reviewed):return None
            paper_sent_at=_time(paper['sent_at'])
            paper_status='attested_received'
        lock,settings=release_transition_settings();rows={}
        for key,(selector,expected) in POLICY.items():
            setting=settings.get(key,{})
            if (setting.get('key')!=key or setting.get('kind')!='policy' or setting.get('selector')!=selector
                    or setting.get('scope')!='lender_decision.d04.'+key.rsplit('.',1)[1]
                    or setting.get('type')!='text' or setting.get('unit')!='none'):return None
            # The fresh-consent control applies at the recorded consent event.
            # In its absence retain the receipt-date fallback for compatibility;
            # the result continues to say consent is not recorded.
            event_at=fresh_at if key=='lender.d04.fresh_person_class_consent' and fresh_at is not None else received
            if key=='lender.d04.paper_route' and paper_sent_at is not None:event_at=paper_sent_at
            day=event_at.date().isoformat()
            active=[r for r in setting.get('rows',[]) if r.get('status')=='known' and isinstance(r.get('start'),str)
                    and r['start']<=day and (r.get('end')=='ongoing' or isinstance(r.get('end'),str) and day<r['end'])]
            if len(active)!=1 or not active[0].get('id') or active[0].get('value')!=expected:return None
            rows[key]=active[0]['id']
        sends=evidence['sends'];queue=evidence['queue']
        if not isinstance(sends,list) or not isinstance(queue,list) or len(sends)>1000 or len(queue)>1000:return None
        send_ids=set();suppressed_sends=0;prior_sends=0;fresh_sends=0
        sfields={*scope,'id','document_ref','document_version','source_ref','source_version','at'}
        send_map={}
        for item in sends:
            if (not isinstance(item,dict) or set(item)!=sfields or not scoped(item)
                    or not all(_ref(item[k]) for k in ('id','document_ref','document_version','source_ref','source_version'))
                    or item['id'] in send_ids):return None
            when=_time(item['at'])
            if not initial<when<=reviewed or when==received or (fresh_at and when==fresh_at):return None
            if when<received:prior_sends+=1
            elif fresh_at is None or when<fresh_at:suppressed_sends+=1
            else:fresh_sends+=1
            send_ids.add(item['id']);send_map[item['id']]=(when,item['document_ref'],item['document_version'])
        qfields={*scope,'id','document_ref','document_version','source_ref','source_version','queued_at','status','resolved_at','send_ref'}
        qids=set();linked_sends=set();pending=0
        for item in queue:
            if (not isinstance(item,dict) or set(item)!=qfields or not scoped(item)
                    or not all(_ref(item[k]) for k in ('id','document_ref','document_version','source_ref','source_version'))
                    or item['id'] in qids or item['status'] not in ('cancelled','pending','sent')):return None
            queued=_time(item['queued_at'])
            if queued>received:return None
            qids.add(item['id'])
            if item['status']=='pending':
                if item['resolved_at'] is not None or item['send_ref'] is not None:return None
                pending+=1
            else:
                resolved=_time(item['resolved_at'])
                if not received<=resolved<=reviewed:return None
                if item['status']=='cancelled':
                    if item['send_ref'] is not None:return None
                elif (not _ref(item['send_ref']) or item['send_ref'] not in send_map or item['send_ref'] in linked_sends
                      or send_map[item['send_ref']]!=(resolved,item['document_ref'],item['document_version'])):return None
                else:linked_sends.add(item['send_ref'])
        attempts=evidence['blocked_attempts']
        if not isinstance(attempts,list) or len(attempts)>1000:return None
        attempt_ids=set()
        for item in attempts:
            if (not isinstance(item,dict) or set(item)!=sfields or not scoped(item)
                    or not all(_ref(item[k]) for k in ('id','document_ref','document_version','source_ref','source_version'))
                    or item['id'] in attempt_ids or item['id'] in send_ids
                    or not received<=_time(item['at'])<=reviewed):return None
            attempt_ids.add(item['id'])
        return {'basis':'institution_policy_withdrawal_transition','bundle_id':lock['bundle_id'],'policy_rows':rows,
                'prior_electronic_sends':prior_sends,'suppression_period_sends':suppressed_sends,'fresh_period_sends':fresh_sends,
                'blocked_attempts':len(attempt_ids),
                'queue':'review_required' if pending else 'no_pending_recorded',
                'suppression':'exception_recorded' if suppressed_sends else 'review_fresh_consent' if fresh_sends else 'no_conflicting_send_recorded',
                'paper_delivery':paper_status,'fresh_consent':'attested_recorded' if fresh_at else 'not_recorded',
                'prior_legal_validity':'not_evaluated','withdrawal_legal_reasonableness':'not_evaluated',
                'consent_validity':'not_evaluated','delivery_action':'not_performed','evidence':'attested_not_independently_verified'}
    except (ValueError,TypeError,KeyError):return None
