"""Snapshot-only portfolio-QM term condition; not a QM determination."""
from datetime import date
import json
from pathlib import Path

from compliance_common.suite_data import verify_release

ROOT = Path(__file__).resolve().parents[2]
KEY = 'atr.qm.portfolio.maximum_term_months'
REFERENCE = 'ecfr-12-cfr-1026-43-2026-12-07'


def release_term_snapshot():
    lock = verify_release(ROOT)
    registry = json.loads((ROOT / 'suite_data/config/lending.json').read_bytes())['settings']
    projection = json.loads((ROOT / 'suite_data/projections/compliance.json').read_bytes())['settings']
    source = [item for item in registry if item.get('key') == KEY]
    projected = [item for item in projection if item.get('key') == KEY]
    if len(source) != 1 or len(projected) != 1:
        raise ValueError('term source unavailable')
    source, projected = source[0], projected[0]
    if (any(source.get(k) != projected.get(k) for k in ('key', 'kind', 'scope', 'selector', 'type', 'unit', 'rows'))
            or source.get('reference') != REFERENCE or source.get('operator') != 'le'
            or 'compliance' not in source.get('consumers', [])):
        raise ValueError('term source mismatch')
    return lock, projected


def evaluate_portfolio_term_snapshot(event_date, loan_term_months):
    """Compare a recorded whole-month term on the sole released snapshot date."""
    try:
        if not isinstance(event_date, str) or date.fromisoformat(event_date).isoformat() != event_date:
            return None
        if event_date != '2026-12-07' or type(loan_term_months) is not int or loan_term_months < 1:
            return None
        lock, setting = release_term_snapshot()
        if (setting.get('key') != KEY or setting.get('kind') != 'law'
                or setting.get('scope') != 'atr_small_creditor_portfolio_qm'
                or setting.get('selector') != 'event_date' or setting.get('type') != 'integer'
                or setting.get('unit') != 'month'):
            return None
        rows = [row for row in setting.get('rows', []) if row.get('status') == 'known'
                and isinstance(row.get('start'), str) and row['start'] <= event_date
                and isinstance(row.get('end'), str) and event_date < row['end']]
        if len(rows) != 1:
            return None
        row = rows[0]
        value = row.get('value')
        if (row.get('id') != 'atr-qm-term-reader-snapshot' or row.get('start') != '2026-12-07'
                or row.get('end') != '2026-12-08' or not isinstance(value, str)
                or not value.isascii() or not value.isdigit() or int(value) < 1):
            return None
        return {'bundle_id': lock['bundle_id'], 'policy_row': row['id'], 'event_date': event_date,
                'term_condition': 'met' if loan_term_months <= int(value) else 'not_met',
                'portfolio_qm': 'not_evaluated', 'creditor_eligibility': 'not_evaluated',
                'other_conditions': 'not_evaluated'}
    except (ValueError, TypeError, KeyError):
        return None
