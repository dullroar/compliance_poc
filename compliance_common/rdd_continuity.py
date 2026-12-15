"""Select pinned settings and explicitly documented consumer-side continuity."""
from datetime import date
import json
import re
from pathlib import Path
from urllib.parse import urlparse

from compliance_common.suite_data import _file, _json, verified_lending_registry


def _date(value):
    if not isinstance(value, str):
        raise ValueError('date must be ISO text')
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value:
        raise ValueError('date must be canonical ISO text')
    return value


def _overlay_canonical(obj):
    """Use one compact, sorted entry per line for stable reviews."""
    entries = ',\n'.join('    ' + json.dumps(entry, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False) for entry in obj['entries'])
    return ('{\n  "entries": [\n' + entries + '\n  ],\n  "version": ' + json.dumps(obj['version']) + '\n}\n').encode('utf-8')


def _overlay_json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError('duplicate JSON key')
            result[key] = value
        return result
    def invalid(_value):
        raise ValueError('invalid JSON number')
    try:
        obj = json.loads(raw, object_pairs_hook=pairs, parse_constant=invalid)
        if not isinstance(obj, dict) or set(obj) != {'entries', 'version'} or not isinstance(obj['entries'], list):
            raise ValueError('invalid continuity overlay')
        if _overlay_canonical(obj) != raw:
            raise ValueError('noncanonical continuity overlay')
        return obj
    except (UnicodeError, json.JSONDecodeError, TypeError) as exc:
        raise ValueError('invalid continuity JSON') from exc


def load_continuity_overlay(root):
    """Load canonical decisions, rejecting duplicate IDs and overlapping windows."""
    obj = _overlay_json(_file(Path(root) / 'docs/rdd-continuity-decisions.json'))
    if not isinstance(obj, dict) or set(obj) != {'version', 'entries'} or obj['version'] != '1' or not isinstance(obj['entries'], list):
        raise ValueError('invalid continuity overlay')
    ids = set()
    for entry in obj['entries']:
        fields = {'key', 'row_id', 'effective_start', 'effective_end', 'value', 'authority_class', 'citation', 'source_url', 'verified_snapshot_date', 'extrapolation_method', 'counsel_review_required_before_production', 'rationale'}
        if (not isinstance(entry, dict) or not fields <= set(entry) or set(entry) - fields - {'demo_identity'}
                or entry['row_id'] in ids or entry['counsel_review_required_before_production'] is not True
                or (entry['authority_class'] == 'synthetic_demo_profile') != (entry.get('demo_identity') is True)):
            raise ValueError('invalid continuity entry')
        for field in fields - {'value', 'counsel_review_required_before_production'}:
            if not isinstance(entry[field], str) or (not entry[field] and field != 'extrapolation_method'):
                raise ValueError('invalid continuity field')
        parsed = urlparse(entry['source_url'])
        if (parsed.scheme != 'https' or not parsed.hostname
                or not (parsed.hostname.endswith('.gov') or parsed.hostname in ('govinfo.gov', 'aicpa.org', 'www.aicpa.org', 'pcaobus.org', 'www.pcaobus.org'))):
            raise ValueError('invalid continuity source')
        _date(entry['verified_snapshot_date'])
        if entry['authority_class'] not in {'regulatory_continuity', 'federal_published_2027', 'federal_published_2026_grace', 'cpi_extrapolation', 'extrapolated_benchmark', 'institutional_policy', 'regulatory_alignment_policy', 'audit_standard', 'synthetic_demo_profile'}:
            raise ValueError('invalid authority class')
        ids.add(entry['row_id'])
        _date(entry['effective_start'])
        if entry['effective_end'] != 'ongoing' and _date(entry['effective_end']) <= entry['effective_start']:
            raise ValueError('invalid continuity window')
    for index, left in enumerate(obj['entries']):
        for right in obj['entries'][index + 1:]:
            if left['key'] != right['key']:
                continue
            overlap = (left['effective_end'] == 'ongoing' or right['effective_start'] < left['effective_end']) and (right['effective_end'] == 'ongoing' or left['effective_start'] < right['effective_end'])
            grace = {left['authority_class'], right['authority_class']} == {'federal_published_2026_grace', 'cpi_extrapolation'} and left['key'] == 'atr.qm.small_creditor.asset_threshold'
            if overlap and not grace:
                raise ValueError('overlapping continuity entries')
    return obj


def select_setting_with_continuity(root, key, as_of_date, *, application_date=None):
    """Return the selected row and source, or None when no window applies."""
    root = Path(root)
    day = _date(str(as_of_date))
    if application_date is not None:
        application_date = _date(str(application_date))
        if application_date > day:
            raise ValueError('application date follows selection date')
    if key == 'demo.hmda.synthetic_profile':
        return None
    registry = verified_lending_registry(root)
    matches = [s for s in registry['settings'] if s['key'] == key]
    if len(matches) > 1:
        raise ValueError('duplicate setting')
    if matches:
        rows = [r for r in matches[0]['rows'] if r['start'] <= day and (r['end'] == 'ongoing' or day < r['end']) and r['status'] == 'known']
        if len(rows) > 1:
            raise ValueError('ambiguous foundation rows')
        if rows:
            return {'value': rows[0]['value'], 'source': 'foundation', 'setting': matches[0], 'row': rows[0]}
    candidates = [e for e in load_continuity_overlay(root)['entries'] if e['key'] == key and e['effective_start'] <= day and (e['effective_end'] == 'ongoing' or day < e['effective_end'])]
    if key == 'atr.qm.small_creditor.asset_threshold':
        if application_date is None and len(candidates) > 1:
            return None
        grace = application_date is not None and application_date < '2027-04-01'
        candidates = [e for e in candidates if (e['authority_class'] == 'federal_published_2026_grace') == grace]
    if len(candidates) > 1:
        raise ValueError('ambiguous continuity rows')
    return {'value': candidates[0]['value'], 'source': 'continuity', 'row': candidates[0]} if candidates else None


def load_hmda_demo_profile(root, as_of_date):
    """Load the explicit fictional HMDA profile for demonstration display only."""
    day = _date(str(as_of_date))
    entries = [e for e in load_continuity_overlay(root)['entries']
               if e['key'] == 'demo.hmda.synthetic_profile'
               and e['effective_start'] <= day
               and (e['effective_end'] == 'ongoing' or day < e['effective_end'])]
    if not entries:
        return None
    entry = entries[0]
    profile = entry['value']
    fields = {
        'hmda_contact_name', 'hmda_contact_phone', 'hmda_contact_email',
        'hmda_contact_street', 'hmda_contact_city', 'hmda_contact_postal_abbreviation',
        'hmda_contact_zip', 'hmda_federal_agency', 'hmda_tax_id',
    }
    if (entry['authority_class'] != 'synthetic_demo_profile'
            or entry.get('demo_identity') is not True
            or not isinstance(profile, dict)
            or set(profile) != {'fields', 'label', 'demo_only', 'filed', 'filing_ready', 'registered', 'official', 'historical'}
            or not isinstance(profile['label'], str) or not profile['label'].strip()
            or 'demo' not in profile['label'].lower() or 'synthetic' not in profile['label'].lower()
            or profile['demo_only'] is not True
            or any(profile[name] is not False for name in ('filed', 'filing_ready', 'registered', 'official', 'historical'))
            or not isinstance(profile['fields'], dict) or set(profile['fields']) != fields
            or any(not isinstance(value, str) or not value.strip() for value in profile['fields'].values())):
        raise ValueError('invalid HMDA demo profile')
    values = profile['fields']
    if (not re.fullmatch(r'[0-9]{3}-555-01[0-9]{2}', values['hmda_contact_phone'])
            or not re.fullmatch(r'[A-Za-z0-9._%+-]+@example[.]invalid', values['hmda_contact_email'])
            or not values['hmda_tax_id'].startswith('DEMO-')):
        raise ValueError('invalid HMDA demo profile')
    return {'value': profile, 'source': 'continuity_demo_only', 'row': entry}
