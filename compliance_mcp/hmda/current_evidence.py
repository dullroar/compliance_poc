"""Source-bound, synthetic institution-year evidence; never files HMDA data."""
from datetime import date, datetime, timezone
import hashlib
import json
from pathlib import Path
import re

from compliance_common.suite_data import verify_release

ROOT = Path(__file__).resolve().parents[2]
POLICY = {
    'lender.d13.reporter_scope': 'fictional closed-end supported year and entity; no voluntary low-volume reporting',
    'lender.d13.institution_year_job': 'first daily run after year end once per institution-year, effective year end',
    'lender.d13.no_partial_exemption': 'no partial exemption claimed',
    'lender.d13.draft_only': 'draft and synthetic identifier',
}
FIG = 'hmda.fig.overview_by_reporting_year'
REF = re.compile(r'ref-[a-z0-9][a-z0-9-]{0,59}\Z')
HASH = re.compile(r'[0-9a-f]{64}\Z')


def release_hmda_settings():
    lock = verify_release(ROOT)
    registry = json.loads((ROOT / 'suite_data/config/lending.json').read_bytes())['settings']
    projected = json.loads((ROOT / 'suite_data/projections/compliance.json').read_bytes())['settings']
    found = {}
    for key in [*POLICY, FIG]:
        source = [s for s in registry if s.get('key') == key]
        item = [s for s in projected if s.get('key') == key]
        if len(source) != 1 or len(item) != 1: raise ValueError('HMDA source unavailable')
        source, item = source[0], item[0]
        if (any(source.get(field) != item.get(field) for field in ('key','kind','scope','selector','type','unit','rows'))
                or 'compliance' not in source.get('consumers', [])
                or (key != FIG and source.get('reference') != 'D13')):
            raise ValueError('HMDA source mismatch')
        found[key] = item
    return lock, found


def _ref(value):
    return isinstance(value, str) and REF.fullmatch(value) is not None


def _time(value):
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z', value): raise ValueError('time')
    return datetime.fromisoformat(value[:-1] + '+00:00').astimezone(timezone.utc)


def _date(value):
    if not isinstance(value, str): raise ValueError('date')
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value: raise ValueError('date')
    return parsed


def _row(setting, day):
    rows = [r for r in setting.get('rows',[]) if r.get('status') == 'known' and isinstance(r.get('start'),str)
            and r['start'] <= day and (r.get('end') == 'ongoing' or isinstance(r.get('end'),str) and day < r['end'])]
    return rows[0] if len(rows) == 1 and rows[0].get('id') else None


def _guide(settings, year):
    setting = settings.get(FIG,{})
    if (setting.get('key') != FIG or setting.get('kind') != 'reference_data' or setting.get('selector') != 'event_date'
            or setting.get('scope') != 'hmda_reporting_year' or setting.get('type') != 'object'
            or setting.get('unit') != 'none'): return None
    row = _row(setting, f'{year:04d}-01-01')
    value = row.get('value',{}) if row else {}
    if not isinstance(value,dict): return None
    if (value.get('reporting_year') != str(year) or value.get('content') != 'captured_guide'
            or value.get('format') != 'html' or not isinstance(value.get('sha256'),str)
            or not HASH.fullmatch(value['sha256'])): return None
    sha = value['sha256']
    requests = json.loads((ROOT / 'suite_data/authorities/index.json').read_bytes())['requests']
    acquired = [x for x in requests if x.get('request_id') == f'hmda-fig-{year}' and x.get('status') == 'acquired'
                and x.get('format') == 'html' and x.get('sha256') == sha]
    path = ROOT / 'suite_data/authorities/objects' / sha
    if len(acquired) != 1 or path.is_symlink() or not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != sha: return None
    return row['id']


def review_institution_year(evidence):
    """Review attested synthetic evidence without raw register data or filing."""
    try:
        fields = {'institution_ref','reporting_year','review_at','scope_ref','scope_version','scope_recorded_at','synthetic_scope',
                  'credit_structure','partial_exemption','voluntary_reporting','register','runs','jobs',
                  'run_history_complete','job_history_complete','submission'}
        if (not isinstance(evidence,dict) or set(evidence) != fields or not _ref(evidence['institution_ref'])
                or not all(_ref(evidence[k]) for k in ('scope_ref','scope_version'))
                or evidence['synthetic_scope'] is not True or evidence['credit_structure'] != 'closed_end'
                or evidence['partial_exemption'] is not False or evidence['voluntary_reporting'] is not False): return None
        year = evidence['reporting_year']
        if not isinstance(year,int) or isinstance(year,bool) or year not in (2026,2027): return None
        reviewed = _time(evidence['review_at'])
        if reviewed.date() <= date(year,12,31) or _time(evidence['scope_recorded_at']) > reviewed: return None
        lock, settings = release_hmda_settings()
        guide = _guide(settings,year)
        if not guide: return None
        for key, expected in POLICY.items():
            s = settings.get(key,{})
            if (s.get('key') != key or s.get('kind') != 'policy' or s.get('selector') != 'event_date'
                    or s.get('scope') != 'lender_decision.d13.' + key.rsplit('.',1)[1]
                    or s.get('type') != 'text' or s.get('unit') != 'none'): return None
        active = {}
        for key in POLICY:
            r = _row(settings[key], reviewed.date().isoformat())
            if not r or r.get('value') != POLICY[key]: return None
            active[key] = r['id']
        register=evidence['register']
        rfields={'id','institution_ref','reporting_year','state','recorded_at','source_ref','source_version',
                 'synthetic_identifier','locked_at','locked_digest','retained_digest'}
        if (not isinstance(register,dict) or set(register)!=rfields or register['institution_ref']!=evidence['institution_ref']
                or register['reporting_year']!=year or register['state'] not in ('draft','locked')
                or not all(_ref(register[k]) for k in ('id','source_ref','source_version'))
                or register['synthetic_identifier'] is not True or _time(register['recorded_at']).date() <= date(year,12,31)
                or _time(register['recorded_at']) > reviewed): return None
        if register['state']=='draft':
            if any(register[k] is not None for k in ('locked_at','locked_digest','retained_digest')): return None
            integrity='draft_attested'
        else:
            if (not isinstance(register['locked_digest'],str) or not HASH.fullmatch(register['locked_digest'])
                    or register['locked_digest']!=register['retained_digest']
                    or _time(register['locked_at']).date() <= date(year,12,31)
                    or _time(register['locked_at']) > _time(register['recorded_at'])): return None
            integrity='matching_attested_digests'
        runs,jobs=evidence['runs'],evidence['jobs']
        if (not isinstance(runs,list) or not isinstance(jobs,list) or len(runs)>1000 or len(jobs)>1000
                or evidence['run_history_complete'] is not True or evidence['job_history_complete'] is not True): return None
        run_ids=set(); valid_runs=[]
        for run in runs:
            if (not isinstance(run,dict) or set(run)!={'id','institution_ref','reporting_year','at','recorded_at','source_ref','source_version'}
                    or run['institution_ref']!=evidence['institution_ref'] or run['reporting_year']!=year
                    or not all(_ref(run[k]) for k in ('id','source_ref','source_version')) or run['id'] in run_ids): return None
            at,recorded=_time(run['at']),_time(run['recorded_at'])
            if not date(year,12,31)<at.date() or not at<=recorded<=reviewed: return None
            run_ids.add(run['id']);valid_runs.append((at,run['id']))
        if len({at for at,_ in valid_runs}) != len(valid_runs): return None
        for job in jobs:
            if (not isinstance(job,dict) or set(job)!={'id','institution_ref','reporting_year','run_id','created_at','recorded_at','effective_date','source_ref','source_version'}
                    or job['institution_ref']!=evidence['institution_ref'] or job['reporting_year']!=year
                    or not all(_ref(job[k]) for k in ('id','run_id','source_ref','source_version'))): return None
            created,recorded=_time(job['created_at']),_time(job['recorded_at'])
            if not created<=recorded<=reviewed or _date(job['effective_date'])!=date(year,12,31): return None
        if len({j['id'] for j in jobs}) != len(jobs): return None
        job_result='review'
        if valid_runs:
            first,first_id=min(valid_runs)
            job_policy=_row(settings['lender.d13.institution_year_job'],first.date().isoformat())
            if job_policy and job_policy.get('value')==POLICY['lender.d13.institution_year_job']:
                if len(jobs)>1: job_result='duplicate_recorded'
                elif (len(jobs)==1 and jobs[0]['run_id']==first_id and _time(jobs[0]['created_at'])==first
                      and first <= _time(register['recorded_at'])):
                    job_result='first_run_attested'
        submission=evidence['submission']
        if submission is None:
            submitted='not_recorded'
        else:
            sfields={'institution_ref','reporting_year','register_id','locked_digest','submitted_at','recorded_at',
                     'agency_ref','acknowledgment_ref','certifier_ref','source_ref','source_version'}
            if (not isinstance(submission,dict) or set(submission)!=sfields or register['state']!='locked'
                    or submission['institution_ref']!=evidence['institution_ref'] or submission['reporting_year']!=year
                    or submission['register_id']!=register['id'] or submission['locked_digest']!=register['locked_digest']
                    or not all(_ref(submission[k]) for k in ('agency_ref','acknowledgment_ref','certifier_ref','source_ref','source_version'))
                    or not _time(register['locked_at'])<=_time(submission['submitted_at'])<=_time(submission['recorded_at'])<=reviewed): return None
            submitted='externally_attested_not_verified'
        return {'basis':'synthetic_institution_year_evidence','bundle_id':lock['bundle_id'],'fig_row':guide,'policy_rows':active,
                'job_evidence':job_result,'register_evidence':integrity,'submission_evidence':submitted,
                'draft_policy': 'draft_attested' if register['state']=='draft' else 'review_required',
                'quarterly_and_annual_reviews':'not_evaluated',
                'reportability':'not_evaluated','filing_readiness':'not_evaluated','filing_action':'not_performed',
                'fig_field_and_code_parity':'not_evaluated','raw_register':'not_read', 'evidence':'attested_not_independently_verified'}
    except (ValueError,TypeError,KeyError,OverflowError):
        return None
