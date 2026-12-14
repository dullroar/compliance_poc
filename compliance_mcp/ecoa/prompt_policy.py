"""Bounded D01 operating-policy review of recorded completion and dispatch acts.

This is an institution-policy screen, not a Regulation B or Part 617 legal
clock. The caller supplies actual recorded event dates; missing or conflicting
acts and unsupported policy values remain unavailable.
"""
from datetime import date
import json
from pathlib import Path
from compliance_common.suite_data import verify_release

ROOT = Path(__file__).resolve().parents[2]


def release_prompt_settings():
    """Verify the release and bind the Compliance projection to source rows."""
    lock = verify_release(ROOT)
    projected = json.loads((ROOT / 'suite_data/projections/compliance.json').read_bytes())['settings']
    source = json.loads((ROOT / 'suite_data/config/lending.json').read_bytes())['settings']
    result = {}
    for candidate in projected:
        key = candidate['key']
        if not key.startswith('lender.d01.'):
            continue
        matches = [item for item in source if item.get('key') == key]
        if key in result or len(matches) != 1:
            raise ValueError('D01 setting source unavailable')
        original = matches[0]
        if (any(original.get(field) != candidate.get(field) for field in
                ('key', 'kind', 'scope', 'selector', 'type', 'unit', 'rows'))
                or original.get('reference') != 'D01' or 'compliance' not in original.get('consumers', [])):
            raise ValueError('D01 projection differs from source')
        result[key] = dict(candidate, reference=original['reference'])
    return lock, result


def evaluate_prompt_policy(case):
    """Return a bounded result for explicit recorded acts, otherwise None."""
    required = {'application_complete_date', 'decision_date', 'dispatch_date', 'review_date',
                'notice_sent', 'notice_written'}
    if not isinstance(case, dict) or set(case) != required or case['notice_sent'] is not True \
            or type(case['notice_written']) is not bool:
        return None
    try:
        events = {}
        for field in ('application_complete_date', 'decision_date', 'dispatch_date', 'review_date'):
            value = case[field]
            if not isinstance(value, str):
                return None
            parsed = date.fromisoformat(value)
            if parsed.isoformat() != value:
                return None
            events[field] = parsed
    except ValueError:
        return None
    complete, decision, dispatch, review = (events[field] for field in
        ('application_complete_date', 'decision_date', 'dispatch_date', 'review_date'))
    if not complete <= decision <= dispatch <= review:
        return None
    lock, settings = release_prompt_settings()
    specs = {
        'lender.d01.decision_target_days': ('integer', 'day', complete),
        'lender.d01.outer_control_days': ('integer', 'day', complete),
        'lender.d01.decision_day_dispatch': ('text', 'none', decision),
        'lender.d01.next_day_escalation': ('text', 'none', dispatch),
    }
    values, row_ids = {}, {}
    for key, (kind, unit, event) in specs.items():
        setting = settings.get(key)
        if (not isinstance(setting, dict) or setting.get('kind') != 'policy'
                or setting.get('selector') != 'event_date' or setting.get('type') != kind
                or setting.get('unit') != unit or setting.get('scope') != 'lender_decision.d01.' + key.rsplit('.', 1)[1]
                or setting.get('reference') != 'D01'):
            return None
        rows = [row for row in setting.get('rows', []) if row.get('status') == 'known'
                and isinstance(row.get('start'), str) and row['start'] <= event.isoformat()
                and (row.get('end') == 'ongoing' or isinstance(row.get('end'), str) and event.isoformat() < row['end'])]
        if len(rows) != 1 or not rows[0].get('id'):
            return None
        value = rows[0].get('value')
        if kind == 'integer':
            if not isinstance(value, str) or not value.isascii() or not value.isdecimal() or int(value) > 365:
                return None
            value = int(value)
        values[key] = value
        row_ids[key] = rows[0]['id']
    target = values['lender.d01.decision_target_days']
    outer = values['lender.d01.outer_control_days']
    if (target > outer or values['lender.d01.decision_day_dispatch'] != 'same decision day'
            or values['lender.d01.next_day_escalation'] != 'next day'):
        return None
    delay = (dispatch - decision).days
    return {
        'basis': 'institution_policy', 'bundle_id': lock['bundle_id'], 'policy_rows': row_ids,
        'decision_target': 'satisfied' if (decision - complete).days <= target else 'not_satisfied',
        'outer_notice_control': 'satisfied' if (dispatch - complete).days <= outer else 'not_satisfied',
        'decision_day_dispatch': 'satisfied' if delay == 0 and case['notice_written'] else 'not_satisfied',
        'escalation': 'not_required' if delay == 0 else 'required' if delay == 1 else 'review_required',
        'scope': 'recorded_completion_and_decision_dispatch_only',
    }
