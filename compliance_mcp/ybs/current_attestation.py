"""D06 single-person age and normal-income attestations, not credit eligibility."""
from datetime import date
from decimal import Decimal
import json
from pathlib import Path
import re
from compliance_common.suite_data import verify_release

ROOT=Path(__file__).resolve().parents[2]
YOUNG='policy.native.ybs_young_max_age'
SMALL='policy.native.ybs_small_max_income'
TEXT={
    'lender.d06.origination_measurement':'Use the actual origination date and retain booked classification.',
    'lender.d06.normal_year_assessment':'Require signed normal-year assessment using completed-year records available at origination.',
    'lender.d06.unique_normal_income':'deduplicate normal annual gross cash farm income',
    'lender.d06.exception_review':'review exceptional year and missing evidence',
}
REF=re.compile(r'ref-[a-z0-9][a-z0-9-]{0,59}\Z')
MONEY=re.compile(r'(?:0|[1-9][0-9]{0,11})\.[0-9]{2}\Z')


def release_attestation_settings():
    lock=verify_release(ROOT)
    registry=json.loads((ROOT/'suite_data/config/lending.json').read_bytes())['settings']
    projection=json.loads((ROOT/'suite_data/projections/compliance.json').read_bytes())['settings']
    found={}
    for key in [*TEXT,YOUNG,SMALL]:
        source=[s for s in registry if s.get('key')==key]
        item=[s for s in projection if s.get('key')==key]
        if len(source)!=1 or len(item)!=1:raise ValueError('D06 source unavailable')
        source,item=source[0],item[0]
        threshold=key in (YOUNG,SMALL)
        if (any(source.get(field)!=item.get(field) for field in ('key','kind','scope','selector','type','unit','rows'))
                or source.get('reference')!=('P-5' if threshold else 'D06') or 'compliance' not in source.get('consumers',[])
                or (threshold and source.get('operator')!=('le' if key==YOUNG else 'lt'))):
            raise ValueError('D06 projection differs from source')
        found[key]=dict(item,operator=source.get('operator'))
    return lock,found


def _ref(value):return isinstance(value,str) and REF.fullmatch(value) is not None


def _date(value):
    if not isinstance(value,str):raise ValueError('date')
    result=date.fromisoformat(value)
    if result.isoformat()!=value:raise ValueError('date')
    return result


def _common(evidence, detail):
    fields={'origination_date','origination_ref','origination_version','person_ref','producer_ref','producer_version',
            'producer_recorded_at','sole_primary_obligor','active_producer',detail}
    if (not isinstance(evidence,dict) or set(evidence)!=fields
            or not all(_ref(evidence[k]) for k in ('origination_ref','origination_version','person_ref','producer_ref','producer_version'))
            or evidence['sole_primary_obligor'] is not True or evidence['active_producer'] is not True):return None
    origin=_date(evidence['origination_date'])
    if _date(evidence['producer_recorded_at'])>origin:return None
    lock,settings=release_attestation_settings();rows={};values={}
    wanted=[YOUNG,'lender.d06.origination_measurement'] if detail=='age' else [SMALL,*TEXT]
    for key in wanted:
        s=settings.get(key,{})
        if key in (YOUNG,SMALL):
            scope='native_parameter.'+key.rsplit('.',1)[1]; kind='adoption';typ='integer' if key==YOUNG else 'decimal'
            unit='year' if key==YOUNG else 'USD';operator='le' if key==YOUNG else 'lt'
        else:
            scope='lender_decision.d06.'+key.rsplit('.',1)[1];kind='policy';typ='text';unit='none';operator=None
        if (s.get('key')!=key or s.get('kind')!=kind or s.get('scope')!=scope or s.get('selector')!='origination_date'
                or s.get('type')!=typ or s.get('unit')!=unit or (operator and s.get('operator')!=operator)):return None
        day=origin.isoformat()
        active=[r for r in s.get('rows',[]) if r.get('status')=='known' and isinstance(r.get('start'),str)
                and r['start']<=day and (r.get('end')=='ongoing' or isinstance(r.get('end'),str) and day<r['end'])]
        if len(active)!=1 or not active[0].get('id'):return None
        value=active[0].get('value')
        if key in TEXT:
            if value!=TEXT[key]:return None
        elif key==YOUNG:
            if not isinstance(value,str) or not re.fullmatch(r'[1-9][0-9]{0,2}',value):return None
            value=int(value)
        else:
            if not isinstance(value,str) or not MONEY.fullmatch(value):return None
            value=Decimal(value)
        values[key]=value;rows[key]=active[0]['id']
    return lock,origin,rows,values


def review_age_attestation(evidence):
    """Compare age attested at origination with P-5; no birth date is accepted."""
    try:
        common=_common(evidence,'age')
        if common is None:return None
        lock,origin,rows,values=common
        age=evidence['age']
        fields={'person_ref','as_of','years','source_ref','source_version','recorded_at'}
        if (not isinstance(age,dict) or set(age)!=fields or age['person_ref']!=evidence['person_ref']
                or not all(_ref(age[k]) for k in ('source_ref','source_version'))
                or _date(age['as_of'])!=origin or _date(age['recorded_at'])>origin
                or not isinstance(age['years'],int) or isinstance(age['years'],bool) or not 0<=age['years']<=130):return None
        return {'basis':'institution_policy_age_attestation','bundle_id':lock['bundle_id'],'policy_rows':rows,
                'young_threshold':'within' if age['years']<=values[YOUNG] else 'outside',
                'credit_eligibility':'not_evaluated','booked_classification':'not_modified',
                'age_source':'attested_not_independently_verified','birth_date':'not_read'}
    except (ValueError,TypeError,KeyError):return None


def review_normal_income_attestation(evidence):
    """Compare one signed normal-year gross cash farm income; no tax proxy."""
    try:
        common=_common(evidence,'income')
        if common is None:return None
        lock,origin,rows,values=common
        income=evidence['income']
        fields={'person_ref','measure','operation','amount','completed_year','records_through','records_ref','records_version',
                'records_available_at','assessment_ref','assessment_version','assessment_at','signed','signer_ref'}
        if (not isinstance(income,dict) or set(income)!=fields or income['person_ref']!=evidence['person_ref']
                or income['measure']!='normal_annual_gross_cash_farm_income' or income['operation']!='normal'
                or income['signed'] is not True or not all(_ref(income[k]) for k in ('records_ref','records_version','assessment_ref','assessment_version','signer_ref'))):return None
        year=income['completed_year']
        if not isinstance(year,int) or isinstance(year,bool) or not 1900<=year<origin.year:return None
        through,available,assessed=(_date(income[k]) for k in ('records_through','records_available_at','assessment_at'))
        if through!=date(year,12,31) or not through<=available<=assessed<=origin:return None
        if not isinstance(income['amount'],str) or not MONEY.fullmatch(income['amount']):return None
        amount=Decimal(income['amount'])
        return {'basis':'institution_policy_normal_income_attestation','bundle_id':lock['bundle_id'],'policy_rows':rows,
                'small_threshold':'within' if amount<values[SMALL] else 'outside',
                'credit_eligibility':'not_evaluated','booked_classification':'not_modified',
                'income_source':'attested_not_independently_verified','tax_receipt_proxy':'not_used'}
    except (ValueError,TypeError,KeyError):return None
