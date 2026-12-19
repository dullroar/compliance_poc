"""D01 prompt-policy acts with explicit request, decision and receipt lineage."""
from datetime import datetime, timedelta, timezone
import re
from .prompt_policy import evaluate_prompt_policy

REF=re.compile(r'ref-[a-z0-9][a-z0-9-]{0,59}\Z')


def _ref(value):return isinstance(value,str) and REF.fullmatch(value) is not None


def _time(value):
    if not isinstance(value,str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z',value):raise ValueError('time')
    return datetime.fromisoformat(value[:-1]+'+00:00').astimezone(timezone.utc)


def evaluate_recorded_prompt_acts(evidence):
    """Bind attested acts; a delivery receipt is never inferred from dispatch.

    The native institution targets are separate from applicable legal clocks,
    notice content and recipient eligibility. No communication is performed.
    """
    try:
        fields={'request_ref','request_version','applicant_ref','review_at','completion','decision','dispatch','receipt','escalation'}
        if (not isinstance(evidence,dict) or set(evidence)!=fields
                or not all(_ref(evidence[k]) for k in ('request_ref','request_version','applicant_ref'))):return None
        reviewed=_time(evidence['review_at'])
        completion=evidence['completion']
        cfields={'request_ref','request_version','source_ref','source_version','at','complete'}
        if (not isinstance(completion,dict) or set(completion)!=cfields
                or completion['request_ref']!=evidence['request_ref'] or completion['request_version']!=evidence['request_version']
                or not all(_ref(completion[k]) for k in ('source_ref','source_version')) or completion['complete'] is not True):return None
        complete_at=_time(completion['at'])
        decision=evidence['decision']
        dfields={'request_ref','request_version','decision_ref','decision_version','source_ref','source_version','at','kind'}
        if (not isinstance(decision,dict) or set(decision)!=dfields
                or decision['request_ref']!=evidence['request_ref'] or decision['request_version']!=evidence['request_version']
                or not all(_ref(decision[k]) for k in ('decision_ref','decision_version','source_ref','source_version'))
                or decision['kind']!='credit_decision'):return None
        decision_at=_time(decision['at'])
        dispatch=evidence['dispatch']
        nfields={'request_ref','request_version','decision_ref','decision_version','recipient_ref','notice_ref','notice_version',
                 'source_ref','source_version','at','sent','written','content_matches_decision'}
        if (not isinstance(dispatch,dict) or set(dispatch)!=nfields
                or dispatch['request_ref']!=evidence['request_ref'] or dispatch['request_version']!=evidence['request_version']
                or dispatch['decision_ref']!=decision['decision_ref'] or dispatch['decision_version']!=decision['decision_version']
                or dispatch['recipient_ref']!=evidence['applicant_ref']
                or not all(_ref(dispatch[k]) for k in ('notice_ref','notice_version','source_ref','source_version'))
                or dispatch['sent'] is not True or not isinstance(dispatch['written'],bool)
                or not isinstance(dispatch['content_matches_decision'],bool)):return None
        dispatched=_time(dispatch['at'])
        if not complete_at<decision_at<dispatched<=reviewed:return None
        policy=evaluate_prompt_policy({'application_complete_date':complete_at.date().isoformat(),
            'decision_date':decision_at.date().isoformat(),'dispatch_date':dispatched.date().isoformat(),
            'review_date':reviewed.date().isoformat(),'notice_sent':True,'notice_written':dispatch['written']})
        if policy is None:return None
        receipt=evidence['receipt']
        if receipt is None:receipt_status='not_recorded'
        else:
            rfields={'recipient_ref','notice_ref','notice_version','source_ref','source_version','at','kind','presumption_basis_ref'}
            if (not isinstance(receipt,dict) or set(receipt)!=rfields or receipt['recipient_ref']!=evidence['applicant_ref']
                    or receipt['notice_ref']!=dispatch['notice_ref'] or receipt['notice_version']!=dispatch['notice_version']
                    or not all(_ref(receipt[k]) for k in ('source_ref','source_version')) or receipt['kind'] not in ('actual','presumed')
                    or not dispatched<=_time(receipt['at'])<=reviewed):return None
            if receipt['kind']=='presumed':
                if not _ref(receipt['presumption_basis_ref']):return None
            elif receipt['presumption_basis_ref'] is not None:return None
            receipt_status=receipt['kind']+'_attested'
        escalation=evidence['escalation']
        if escalation is None:escalation_status='not_recorded'
        else:
            efields={'request_ref','decision_ref','decision_version','source_ref','source_version','at'}
            if (not isinstance(escalation,dict) or set(escalation)!=efields
                    or escalation['request_ref']!=evidence['request_ref'] or escalation['decision_ref']!=decision['decision_ref']
                    or escalation['decision_version']!=decision['decision_version']
                    or not all(_ref(escalation[k]) for k in ('source_ref','source_version'))
                    or not dispatched<=_time(escalation['at'])<=reviewed):return None
            escalation_status=('next_day_attested' if _time(escalation['at']).date()==dispatched.date()+timedelta(days=1)
                               else 'other_time_attested')
        return {'basis':'institution_policy_recorded_acts','bundle_id':policy['bundle_id'],'policy_rows':policy['policy_rows'],
                'decision_target':policy['decision_target'],'outer_notice_control':policy['outer_notice_control'],
                'decision_day_dispatch':policy['decision_day_dispatch'],'escalation_requirement':policy['escalation'],
                'escalation_evidence':escalation_status,'receipt':receipt_status,
                'decision_content_link':'attested_match' if dispatch['content_matches_decision'] else 'attested_mismatch',
                'legal_notice_compliance':'not_evaluated','content_sufficiency':'not_evaluated','recipient_eligibility':'not_evaluated',
                'evidence':'attested_not_independently_verified','communication':'not_performed','calendar_basis':'UTC'}
    except (ValueError,TypeError,KeyError):return None
