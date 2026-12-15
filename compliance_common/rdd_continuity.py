"""Select pinned settings and explicitly documented consumer-side continuity."""
from datetime import date
from pathlib import Path

from compliance_common.suite_data import _file, _json, verify_release


def load_continuity_overlay(root):
    """Load canonical decisions, rejecting duplicate IDs and overlapping windows."""
    obj = _json(_file(Path(root) / 'docs/rdd-continuity-decisions.json'))
    if not isinstance(obj, dict) or set(obj) != {'version', 'entries'} or obj['version'] != '1' or not isinstance(obj['entries'], list):
        raise ValueError('invalid continuity overlay')
    ids = set()
    for entry in obj['entries']:
        fields = {'key', 'row_id', 'effective_start', 'effective_end', 'value', 'authority_class', 'citation', 'source_url', 'verified_snapshot_date', 'extrapolation_method', 'counsel_review_required_before_production', 'rationale'}
        if not isinstance(entry, dict) or set(entry) != fields or entry['row_id'] in ids or entry['counsel_review_required_before_production'] is not True:
            raise ValueError('invalid continuity entry')
        ids.add(entry['row_id'])
        date.fromisoformat(entry['effective_start'])
        if entry['effective_end'] != 'ongoing' and date.fromisoformat(entry['effective_end']) <= date.fromisoformat(entry['effective_start']):
            raise ValueError('invalid continuity window')
    return obj


def select_setting_with_continuity(root, key, as_of_date, *, application_date=None):
    """Return the selected row and source, or None when no window applies."""
    root = Path(root)
    day = date.fromisoformat(str(as_of_date)).isoformat()
    if application_date is not None:
        application_date = date.fromisoformat(str(application_date)).isoformat()
    verify_release(root)
    registry = _json(_file(root / 'suite_data/config/lending.json'))
    matches = [s for s in registry['settings'] if s['key'] == key]
    if len(matches) > 1:
        raise ValueError('duplicate setting')
    if matches:
        rows = [r for r in matches[0]['rows'] if r['start'] <= day < r['end'] and r['status'] == 'known']
        if len(rows) > 1:
            raise ValueError('ambiguous foundation rows')
        if rows:
            return {'value': rows[0]['value'], 'source': 'foundation', 'setting': matches[0], 'row': rows[0]}
    candidates = [e for e in load_continuity_overlay(root)['entries'] if e['key'] == key and e['effective_start'] <= day and (e['effective_end'] == 'ongoing' or day < e['effective_end'])]
    if len(candidates) > 1:
        raise ValueError('ambiguous continuity rows')
    return {'value': candidates[0]['value'], 'source': 'continuity', 'row': candidates[0]} if candidates else None
