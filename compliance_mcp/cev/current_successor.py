"""D08 material valuation successor evidence; no appraisal or legal approval."""
from datetime import datetime, timezone
from decimal import Decimal
import json
from pathlib import Path
import re
from compliance_common.suite_data import verify_release

ROOT = Path(__file__).resolve().parents[2]
POLICY = {
    'lender.d08.assigned_independent_evaluator': 'assigned independent evaluator only',
    'lender.d08.successor_lineage': 'retain original reason evidence document effective date and prior version',
    'lender.d08.material_review': 'Value calculation or method change reopens affected underwriting and delivery reviews.',
    'lender.d08.valuation_date_independence': 'Every evaluation has an effective value date and independence from origination approval and financial interest.',
}
REF = re.compile(r'ref-[a-z0-9][a-z0-9-]{0,59}\Z')
HASH = re.compile(r'[0-9a-f]{64}\Z')
AMOUNT = re.compile(r'(?:0|[1-9][0-9]{0,11})\.[0-9]{2}\Z')


def release_successor_settings():
    lock = verify_release(ROOT)
    registry = json.loads((ROOT / 'suite_data/config/lending.json').read_bytes())['settings']
    projection = json.loads((ROOT / 'suite_data/projections/compliance.json').read_bytes())['settings']
    found = {}
    for key in POLICY:
        source = [s for s in registry if s.get('key') == key]
        selected = [s for s in projection if s.get('key') == key]
        if len(source) != 1 or len(selected) != 1: raise ValueError('D08 source unavailable')
        source, item = source[0], selected[0]
        if (any(source.get(field) != item.get(field) for field in ('key','kind','scope','selector','type','unit','rows'))
                or source.get('reference') != 'D08' or 'compliance' not in source.get('consumers', [])):
            raise ValueError('D08 projection differs from source')
        found[key] = item
    return lock, found


def _ref(value):
    return isinstance(value,str) and REF.fullmatch(value) is not None


def _hash(value):
    return isinstance(value,str) and HASH.fullmatch(value) is not None


def _time(value):
    if not isinstance(value,str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z',value): raise ValueError('time unavailable')
    return datetime.fromisoformat(value[:-1] + '+00:00').astimezone(timezone.utc)


def _amount(value):
    if not isinstance(value,str) or not AMOUNT.fullmatch(value): raise ValueError('value unavailable')
    return Decimal(value)


def review_material_successor(evidence):
    """Identify a material successor requiring review, without altering records.

    Source hashes, preserved decision and independence are caller attestations.
    No appraisal type, legal sufficiency or institutional approval is inferred.
    """
    try:
        fields={'request_ref','property_ref','review_at','assigned_evaluator','independent_of_origination',
                'independent_of_approval','no_financial_interest','prior','successor','review'}
        if (not isinstance(evidence,dict) or set(evidence)!=fields
                or not all(_ref(evidence[k]) for k in ('request_ref','property_ref','assigned_evaluator'))
                or any(evidence[k] is not True for k in ('independent_of_origination','independent_of_approval','no_financial_interest'))): return None
        reviewed=_time(evidence['review_at'])
        prior=evidence['prior']
        pfields={'version_ref','request_ref','property_ref','value','value_at','issued_at','document_ref','document_version',
                 'document_sha256','decision_ref','decision_version','decision_valuation_version_ref','decision_at','decision_sha256','retained_decision_sha256'}
        if (not isinstance(prior,dict) or set(prior)!=pfields
                or any(prior[k]!=evidence[k] for k in ('request_ref','property_ref'))
                or not all(_ref(prior[k]) for k in ('version_ref','document_ref','document_version','decision_ref','decision_version'))
                or prior['decision_valuation_version_ref']!=prior['version_ref']
                or not _hash(prior['document_sha256']) or not _hash(prior['decision_sha256'])
                or prior['retained_decision_sha256']!=prior['decision_sha256']):return None
        old=_amount(prior['value'])
        if not _time(prior['value_at'])<=_time(prior['issued_at'])<=_time(prior['decision_at'])<=reviewed:return None
        successor=evidence['successor']
        sfields={'version_ref','prior_version_ref','request_ref','property_ref','value','value_at','issued_at','issuer_ref',
                 'reason_ref','evidence_ref','evidence_version','evidence_at','document_ref','document_version','document_sha256',
                 'calculation_changed','method_changed'}
        if (not isinstance(successor,dict) or set(successor)!=sfields
                or any(successor[k]!=evidence[k] for k in ('request_ref','property_ref'))
                or not all(_ref(successor[k]) for k in ('version_ref','prior_version_ref','issuer_ref','reason_ref','evidence_ref',
                                                        'evidence_version','document_ref','document_version'))
                or successor['prior_version_ref']!=prior['version_ref'] or successor['version_ref']==prior['version_ref']
                or successor['issuer_ref']!=evidence['assigned_evaluator'] or not _hash(successor['document_sha256'])
                or successor['document_sha256']==prior['document_sha256']
                or (successor['document_ref'],successor['document_version'])==(prior['document_ref'],prior['document_version'])
                or not isinstance(successor['calculation_changed'],bool) or not isinstance(successor['method_changed'],bool)): return None
        new=_amount(successor['value'])
        issued=_time(successor['issued_at'])
        if (not _time(prior['decision_at'])<issued<=reviewed or _time(successor['value_at'])>issued
                or _time(successor['evidence_at'])>issued):return None
        if old==new and not successor['calculation_changed'] and not successor['method_changed']:return None
        review=evidence['review']
        rfields={'reviewer_ref','independent','source_ref','source_version','at','successor_version_ref','document_sha256'}
        if (not isinstance(review,dict) or set(review)!=rfields or review['independent'] is not True
                or not all(_ref(review[k]) for k in ('reviewer_ref','source_ref','source_version','successor_version_ref'))
                or review['reviewer_ref']==successor['issuer_ref'] or review['successor_version_ref']!=successor['version_ref']
                or review['document_sha256']!=successor['document_sha256'] or not issued<_time(review['at'])<=reviewed):return None
        lock,settings=release_successor_settings()
        rows={}
        for key,expected in POLICY.items():
            setting=settings.get(key,{})
            if (setting.get('key')!=key or setting.get('kind')!='policy' or setting.get('selector')!='event_date'
                    or setting.get('scope')!='lender_decision.d08.'+key.rsplit('.',1)[1]
                    or setting.get('type')!='text' or setting.get('unit')!='none'):return None
            day=issued.date().isoformat()
            active=[row for row in setting.get('rows',[]) if row.get('status')=='known' and isinstance(row.get('start'),str)
                    and row['start']<=day and (row.get('end')=='ongoing' or isinstance(row.get('end'),str) and day<row['end'])]
            if len(active)!=1 or not active[0].get('id') or active[0].get('value')!=expected:return None
            rows[key]=active[0]['id']
        return {'basis':'institution_policy_material_successor','bundle_id':lock['bundle_id'],'policy_rows':rows,
                'material_change':'recorded','underwriting_review':'reopen_required','delivery_review':'reopen_required',
                'original_decision':'matching_attested_digests','reopening_action':'not_performed',
                'evidence_and_independence':'attested_not_independently_verified',
                'appraisal_type':'not_evaluated','legal_sufficiency':'not_evaluated','board_bank_approvals':'not_evaluated'}
    except (ValueError,TypeError,KeyError):
        return None
