"""Conditional MLA MAPR comparison against an authenticated dated source.

This reader does not decide covered-person status, credit coverage, exemptions,
charges, safe harbor or whether the supplied MAPR was calculated correctly.
"""
from datetime import date
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import re
from compliance_common.suite_data import verify_release

ROOT = Path(__file__).resolve().parents[2]


def release_mapr_settings():
    """Verify the released projection against its registry source."""
    lock = verify_release(ROOT)
    projected = json.loads((ROOT / 'suite_data/projections/compliance.json').read_bytes())['settings']
    registry = json.loads((ROOT / 'suite_data/config/lending.json').read_bytes())['settings']
    result = {}
    for item in projected:
        if item.get('key') != 'mla.mapr.maximum':
            continue
        key = item['key']
        sources = [source for source in registry if source.get('key') == key]
        if key in result or len(sources) != 1:
            raise ValueError('MAPR setting source unavailable')
        source = sources[0]
        if (any(source.get(field) != item.get(field) for field in
                ('key', 'kind', 'scope', 'selector', 'type', 'unit', 'rows'))
                or source.get('operator') != 'le' or source.get('reference') != 'ecfr-32-cfr-232-4-2026-12-07'
                or 'compliance' not in source.get('consumers', [])):
            raise ValueError('MAPR projection differs from source')
        result[key] = dict(item, reference=source['reference'], operator=source['operator'])
    return lock, result


def evaluate_mapr_current(evidence):
    """Return only a closed-end MAPR comparison, or None when unsupported."""
    required = {'obligation_date', 'review_date', 'credit_type', 'mapr', 'mapr_basis', 'mapr_ref', 'mapr_version'}
    if not isinstance(evidence, dict) or set(evidence) != required or evidence['credit_type'] != 'closed_end' \
            or evidence['mapr_basis'] != 'documented_computed_mapr':
        return None
    try:
        event_text, review_text = evidence['obligation_date'], evidence['review_date']
        if not isinstance(event_text, str) or not isinstance(review_text, str):
            return None
        event, review = date.fromisoformat(event_text), date.fromisoformat(review_text)
        if event.isoformat() != event_text or review.isoformat() != review_text or review < event:
            return None
    except ValueError:
        return None
    for field in ('mapr_ref', 'mapr_version'):
        if not isinstance(evidence[field], str) or not re.fullmatch(r'ref-[a-z0-9][a-z0-9-]{0,59}', evidence[field]):
            return None
    value = evidence['mapr']
    if not isinstance(value, str) or not re.fullmatch(r'(0|[1-9][0-9]{0,5})(\.[0-9]{1,9})?', value):
        return None
    try:
        mapr = Decimal(value)
    except InvalidOperation:
        return None
    lock, settings = release_mapr_settings()
    setting = settings.get('mla.mapr.maximum')
    if (not isinstance(setting, dict) or setting.get('kind') != 'law' or setting.get('scope') != 'mla_covered_credit'
            or setting.get('selector') != 'event_date' or setting.get('type') != 'decimal'
            or setting.get('unit') != 'percent' or setting.get('operator') != 'le'
            or setting.get('reference') != 'ecfr-32-cfr-232-4-2026-12-07'):
        return None
    rows = [row for row in setting.get('rows', []) if row.get('status') == 'known'
            and isinstance(row.get('start'), str) and isinstance(row.get('end'), str)
            and row['start'] <= event_text < row['end']]
    if len(rows) != 1 or not rows[0].get('id'):
        return None
    try:
        ceiling = Decimal(rows[0]['value'])
        if not ceiling.is_finite() or ceiling <= 0 or ceiling > 100:
            return None
    except (InvalidOperation, TypeError, ValueError):
        return None
    from .rules import _Case, _rate_cap
    rule = _rate_cap(_Case({'credit_type': 'closed_end', 'mapr': mapr}, [], [], {'mapr_cap_percent': ceiling}))
    return {
        'basis': 'conditional_source_date_mapr_comparison', 'bundle_id': lock['bundle_id'],
        'source_row': rows[0]['id'], 'source_reference': rows[0].get('reference', setting['reference']),
        'rule': rule, 'coverage': 'not_evaluated', 'safe_harbor': 'not_evaluated',
        'mapr_calculation': 'attested_not_independently_verified', 'scope': 'closed_end_mapr_only',
    }
