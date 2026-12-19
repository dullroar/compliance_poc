"""Year-specific FIG denial-reason count screen; never reads or files reasons."""
import json
from pathlib import Path

from compliance_common.suite_data import verify_release
from .current_evidence import _guide, _row

ROOT = Path(__file__).resolve().parents[2]
FIG = 'hmda.fig.overview_by_reporting_year'
MAXIMUM = 'hmda.fig.maximum_denial_reasons'


def release_fig_count_settings():
    lock = verify_release(ROOT)
    source = json.loads((ROOT / 'suite_data/config/lending.json').read_bytes())['settings']
    projection = json.loads((ROOT / 'suite_data/projections/compliance.json').read_bytes())['settings']
    result = {}
    for key in (FIG, MAXIMUM):
        originals = [row for row in source if row.get('key') == key]
        projected = [row for row in projection if row.get('key') == key]
        if len(originals) != 1 or len(projected) != 1:
            raise ValueError('FIG source unavailable')
        original, item = originals[0], projected[0]
        if (any(original.get(field) != item.get(field) for field in ('key', 'kind', 'scope', 'selector', 'type', 'unit', 'rows'))
                or original.get('reference') != 'hmda-fig-2026' or 'compliance' not in original.get('consumers', [])
                or (key == MAXIMUM and (original.get('operator') != 'le' or original.get('minimum') != '0'))):
            raise ValueError('FIG source mismatch')
        result[key] = item
    return lock, result


def review_denial_reason_count(reporting_year, recorded_count):
    """Compare an attested count, not the accuracy of reasons or a filing."""
    try:
        if type(reporting_year) is not int or reporting_year not in (2026, 2027):
            return None
        if type(recorded_count) is not int or recorded_count < 0:
            return None
        lock, settings = release_fig_count_settings()
        guide = _guide(settings, reporting_year)
        setting = settings.get(MAXIMUM, {})
        if (not guide or setting.get('key') != MAXIMUM or setting.get('kind') != 'reference_data'
                or setting.get('scope') != 'hmda_reporting_year' or setting.get('selector') != 'event_date'
                or setting.get('type') != 'integer' or setting.get('unit') != 'count'):
            return None
        row = _row(setting, f'{reporting_year:04d}-01-01')
        if not row or row.get('start') != f'{reporting_year:04d}-01-01' or row.get('end') != f'{reporting_year + 1:04d}-01-01':
            return None
        value = row.get('value')
        if not isinstance(value, str) or not value.isascii() or not value.isdigit():
            return None
        return {'bundle_id': lock['bundle_id'], 'reporting_year': reporting_year, 'fig_row': guide,
                'maximum_row': row['id'], 'count_result': 'within_maximum' if recorded_count <= int(value) else 'over_maximum',
                'reasons': 'not_read', 'reportability': 'not_evaluated', 'filing': 'not_performed',
                'regulator_acceptance': 'not_evaluated', 'count_evidence': 'attested_not_independently_verified'}
    except (ValueError, TypeError, KeyError, OverflowError):
        return None
