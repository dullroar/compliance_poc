"""Released D25 adoption-date screen, not an HVCRE classification."""
from datetime import date
import json
from pathlib import Path

from compliance_common.suite_data import verify_release
from .rules import _date_rule

ROOT = Path(__file__).resolve().parents[2]
KEY = 'lender.d25.guidance_adoption_date'


def release_adoption_setting():
    lock = verify_release(ROOT)
    source = json.loads((ROOT / 'suite_data/config/lending.json').read_bytes())['settings']
    projection = json.loads((ROOT / 'suite_data/projections/compliance.json').read_bytes())['settings']
    originals = [item for item in source if item.get('key') == KEY]
    projected = [item for item in projection if item.get('key') == KEY]
    if len(originals) != 1 or len(projected) != 1:
        raise ValueError('adoption source unavailable')
    original, item = originals[0], projected[0]
    if (any(original.get(field) != item.get(field) for field in ('key', 'kind', 'scope', 'selector', 'type', 'unit', 'rows'))
            or original.get('reference') != 'D25' or 'compliance' not in original.get('consumers', [])):
        raise ValueError('adoption source mismatch')
    return lock, item


def _date(value):
    if not isinstance(value, str):
        raise ValueError('date')
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value:
        raise ValueError('date')
    return parsed


def review_adoption_date(origination_date, material_change_after_closing=None, material_change_date=None):
    """Select by recorded origination; no source or materiality is verified."""
    try:
        originated = _date(origination_date)
        if material_change_after_closing not in (None, True, False) or (material_change_after_closing is not None and type(material_change_after_closing) is not bool):
            return None
        changed = _date(material_change_date) if material_change_date is not None else None
        if (changed is not None and (material_change_after_closing is not True or changed <= originated)):
            return None
        lock, setting = release_adoption_setting()
        if (setting.get('key') != KEY or setting.get('kind') != 'adoption'
                or setting.get('scope') != 'lender_decision.d25.guidance_adoption_date'
                or setting.get('selector') != 'origination_date' or setting.get('type') != 'text'
                or setting.get('unit') != 'none'):
            return None
        rows = [row for row in setting.get('rows', []) if row.get('status') == 'known'
                and isinstance(row.get('start'), str) and row['start'] <= origination_date
                and (row.get('end') == 'ongoing' or isinstance(row.get('end'), str) and origination_date < row['end'])]
        if len(rows) != 1 or not rows[0].get('id'):
            return None
        cutoff = _date(rows[0]['value'])
        missing = []
        result = _date_rule('HVCRE-IMPLEMENTATION', 'institution_policy', cutoff, 'the adopted guidance date',
                            originated, material_change_after_closing, changed, missing)
        return {'bundle_id': lock['bundle_id'], 'policy_row': rows[0]['id'], 'adoption_result': result['outcome'],
                'materiality': 'not_evaluated', 'hvcre_classification': 'not_evaluated',
                'capital_and_collateral': 'not_evaluated', 'date_evidence': 'attested_not_independently_verified'}
    except (ValueError, TypeError, KeyError, OverflowError):
        return None
