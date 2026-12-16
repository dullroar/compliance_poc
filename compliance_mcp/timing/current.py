"""D19 creditor-open-day classification using attested dated closures."""
from datetime import date, timedelta
import json
from pathlib import Path
import re
from compliance_common.suite_data import verify_release
from compliance_common.rdd_continuity import select_setting_with_continuity

ROOT = Path(__file__).resolve().parents[2]
KEYS = {
    'lender.d19.creditor_open_days': 'Monday through Friday',
    'lender.d19.holidays_closures': 'exclude observed holidays and dated office closures',
    'lender.d19.precise_calendar_separate': 'precise business days and calendar days separate',
}
REF = re.compile(r'ref-[a-z0-9][a-z0-9-]{0,59}\Z')


def release_calendar_settings():
    lock = verify_release(ROOT)
    projection = json.loads((ROOT / 'suite_data/projections/compliance.json').read_bytes())['settings']
    registry = json.loads((ROOT / 'suite_data/config/lending.json').read_bytes())['settings']
    result = {}
    for key in KEYS:
        selected = [item for item in projection if item.get('key') == key]
        sources = [item for item in registry if item.get('key') == key]
        if len(selected) != 1 or len(sources) != 1:
            raise ValueError('D19 source unavailable')
        item, source = selected[0], sources[0]
        if (any(item.get(field) != source.get(field) for field in
                ('key', 'kind', 'scope', 'selector', 'type', 'unit', 'rows'))
                or source.get('reference') != 'D19' or 'compliance' not in source.get('consumers', [])):
            raise ValueError('D19 source mismatch')
        result[key] = item
    return lock, result


def _date(value):
    if not isinstance(value, str):
        raise ValueError('date')
    result = date.fromisoformat(value)
    if result.isoformat() != value:
        raise ValueError('date')
    return result


def evaluate_creditor_day(evidence):
    """Classify one date using a complete, caller-attested closure snapshot.

    This does not establish a legal precise-business-day rule or reset a clock.
    """
    try:
        if (not isinstance(evidence, dict) or set(evidence) !=
                {'event_date', 'closure_dates', 'closures_complete', 'calendar_ref', 'calendar_version'}
                or evidence['closures_complete'] is not True
                or not all(isinstance(evidence[k], str) and REF.fullmatch(evidence[k]) for k in ('calendar_ref', 'calendar_version'))):
            return None
        event = _date(evidence['event_date'])
        closures = evidence['closure_dates']
        if not isinstance(closures, list) or len(closures) > 1000:
            return None
        parsed = [_date(value) for value in closures]
        if len(parsed) != len(set(parsed)):
            return None
        lock, settings = release_calendar_settings()
        rows = {}
        for key, expected in KEYS.items():
            item = settings.get(key, {})
            if (item.get('key') != key or item.get('kind') != 'policy' or item.get('type') != 'text'
                    or item.get('unit') != 'none' or item.get('selector') != 'event_date'
                    or item.get('scope') != 'lender_decision.d19.' + key.rsplit('.', 1)[1]):
                return None
            active = [row for row in item.get('rows', []) if row.get('status') == 'known'
                      and isinstance(row.get('start'), str) and row['start'] <= event.isoformat()
                      and (row.get('end') == 'ongoing' or isinstance(row.get('end'), str) and event.isoformat() < row['end'])]
            if len(active) != 1 or not active[0].get('id') or active[0].get('value') != expected:
                return None
            rows[key] = active[0]['id']
        return {'basis': 'institution_policy_calendar', 'bundle_id': lock['bundle_id'], 'policy_rows': rows,
                'creditor_open_day': event.weekday() < 5 and event not in parsed,
                'closure_calendar': 'attested_not_independently_verified',
                'precise_business_day': 'not_evaluated', 'clock_reset': 'not_evaluated',
                'scope': 'single_recorded_date_only'}
    except (ValueError, TypeError, KeyError):
        return None


def evaluate_not_closed_deadline(evidence):
    """Review the deadline from the verified determination of no consummation."""
    hold = {'status': 'review', 'reason': 'evidence_gap'}
    try:
        if not isinstance(evidence, dict) or evidence.get('determination_verified') is not True:
            return hold
        event = _date(evidence['determination_date'])
        review = _date(evidence['review_date'])
        if review < event:
            return hold
        selected = select_setting_with_continuity(ROOT, 'deadline.dl_16_not_closed.row_19', event.isoformat())
        value = selected['value'] if selected else None
        if not isinstance(value, dict) or value.get('legal_event') != 'creditor determination no consummation':
            return hold
        clock = value.get('clock')
        match = re.fullmatch(r'([1-9][0-9]{0,3}) days', clock) if isinstance(clock, str) else None
        if not match:
            return hold
        due = event + timedelta(days=int(match.group(1)))
        sent = evidence.get('notice_date')
        if sent is not None:
            sent = _date(sent)
            if evidence.get('notice_verified') is not True or not event <= sent <= review:
                return hold
            status = 'satisfied' if sent <= due else 'not_satisfied'
        else:
            status = 'pending' if review <= due else 'review'
        return {'status': status, 'due_date': due.isoformat(), 'provenance': selected['row'],
                'scope': 'deadline_only'}
    except (KeyError, TypeError, ValueError, OverflowError):
        return hold
