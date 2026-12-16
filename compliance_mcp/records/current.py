"""Committee-record scheduling only; never authorizes destruction."""
from datetime import date
import json
from pathlib import Path
import re

from compliance_common.suite_data import verify_release
from compliance_common.rdd_continuity import select_setting_with_continuity

ROOT = Path(__file__).resolve().parents[2]
REF = re.compile(r'ref-[a-z0-9][a-z0-9-]{0,59}\Z')


def release_committee_settings():
    lock = verify_release(ROOT)
    projection = json.loads((ROOT / 'suite_data/projections/compliance.json').read_bytes())['settings']
    registry = json.loads((ROOT / 'suite_data/config/lending.json').read_bytes())['settings']
    selected = [s for s in projection if s.get('key') == 'lender.d21.committee_disposition_years']
    sources = [s for s in registry if s.get('key') == 'lender.d21.committee_disposition_years']
    if len(selected) != 1 or len(sources) != 1:
        raise ValueError('committee retention source unavailable')
    item, source = selected[0], sources[0]
    if (any(item.get(field) != source.get(field) for field in
            ('key', 'kind', 'scope', 'selector', 'type', 'unit', 'rows'))
            or source.get('reference') != 'D21' or 'compliance' not in source.get('consumers', [])):
        raise ValueError('committee retention source mismatch')
    return lock, item


def _date(value):
    if not isinstance(value, str):
        raise ValueError('date unavailable')
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value:
        raise ValueError('noncanonical date')
    return parsed


def _ref(value):
    return isinstance(value, str) and REF.fullmatch(value) is not None


def evaluate_committee_record(evidence):
    """Schedule a committee-record review, with no legal or purge decision.

    Floor completeness, legal holds and the final disposition are attested by the
    caller. A later floor delays review, not permission to destroy the record.
    """
    try:
        required = {'record_class', 'event_date', 'disposition_date', 'disposition_final',
                    'disposition_ref', 'disposition_version', 'later_floors',
                    'floor_inventory_complete', 'legal_hold'}
        if (not isinstance(evidence, dict) or set(evidence) != required
                or evidence['record_class'] != 'committee_disposition'
                or evidence['disposition_final'] is not True
                or not _ref(evidence['disposition_ref']) or not _ref(evidence['disposition_version'])
                or evidence['floor_inventory_complete'] is not True
                or not isinstance(evidence['legal_hold'], bool)):
            return None
        event, trigger = _date(evidence['event_date']), _date(evidence['disposition_date'])
        if trigger != event:
            return None
        floors = evidence['later_floors']
        if not isinstance(floors, list) or len(floors) > 100:
            return None
        floor_dates = []
        floor_refs = set()
        for floor in floors:
            if (not isinstance(floor, dict) or set(floor) != {'date', 'source_ref', 'source_version'}
                    or not _ref(floor['source_ref']) or not _ref(floor['source_version'])
                    or floor['source_ref'] in floor_refs):
                return None
            floor_refs.add(floor['source_ref'])
            floor_dates.append(_date(floor['date']))
        policies = {
            'lender.d21.class_retention': 'select schedule by record class and actual trigger',
            'lender.d21.longest_legal_floor': 'preserve longest applicable minimum',
            'lender.d21.holds_and_loan_life': 'preserve legal holds and loan-life triggers',
            'lender.d21.no_automatic_purge': 'true',
            'lender.d21.missing_trigger_review': 'Escalate a missing trigger or unsupported period and retain the record.',
        }
        selected = {key: select_setting_with_continuity(ROOT, key, event.isoformat()) for key in policies}
        if any(selected[key] is None or selected[key]['value'] != value for key, value in policies.items()):
            return None
        lock, setting = release_committee_settings()
        if (setting.get('key') != 'lender.d21.committee_disposition_years'
                or setting.get('kind') != 'policy' or setting.get('scope') != 'lender_decision.d21.committee_disposition_years'
                or setting.get('selector') != 'event_date' or setting.get('type') != 'integer'
                or setting.get('unit') != 'year'):
            return None
        rows = [r for r in setting.get('rows', []) if r.get('status') == 'known' and isinstance(r.get('start'), str)
                and r['start'] <= event.isoformat() and (r.get('end') == 'ongoing' or
                isinstance(r.get('end'), str) and event.isoformat() < r['end'])]
        if len(rows) != 1 or not rows[0].get('id'):
            return None
        years = rows[0].get('value')
        if not isinstance(years, str) or not re.fullmatch(r'[1-9][0-9]?', years):
            return None
        # A leap-day anniversary has no adopted convention; keep it held.
        anniversary = trigger.replace(year=trigger.year + int(years))
        review_date = max([anniversary, *floor_dates])
        return {'basis': 'institution_policy_schedule', 'bundle_id': lock['bundle_id'],
                'policy_row': rows[0]['id'], 'review_date': review_date.isoformat(),
                'legal_hold': 'attested_active' if evidence['legal_hold'] else 'attested_inactive',
                'floor_inventory': 'attested_not_independently_verified',
                'legal_sufficiency': 'not_evaluated', 'destruction_authorization': 'not_authorized',
                'scope': 'committee_disposition_records_only'}
    except (ValueError, TypeError, KeyError, OverflowError):
        return None


def evaluate_atr_record(evidence):
    """Review an ATR origination snapshot using attested dates, never a legal minimum.

    The caller attests that its floor inventory is complete. The released class
    anchor identifies the event, but supplies no ATR-specific retention period.
    """
    hold = {'status': 'hold', 'legal_minimum': 'not_verified',
            'destruction_authorization': 'not_authorized'}
    try:
        required = {'record_class', 'record_purpose', 'event_date', 'trigger_kind',
                    'trigger_date', 'trigger_ref', 'trigger_version', 'later_floors',
                    'floor_inventory_complete', 'legal_hold'}
        if (not isinstance(evidence, dict) or set(evidence) != required
                or evidence['record_class'] != 'origination_snapshot'
                or evidence['record_purpose'] != 'atr_determination'
                or evidence['trigger_kind'] != 'loan_ownership_ended'
                or not _ref(evidence['trigger_ref']) or not _ref(evidence['trigger_version'])
                or evidence['floor_inventory_complete'] is not True
                or type(evidence['legal_hold']) is not bool):
            return dict(hold, reason='missing_or_unsupported_evidence')
        event, trigger = _date(evidence['event_date']), _date(evidence['trigger_date'])
        if trigger != event:
            return dict(hold, reason='trigger_mismatch')
        if evidence['legal_hold']:
            return dict(hold, reason='active_legal_hold')
        floors = evidence['later_floors']
        if not isinstance(floors, list) or not 1 <= len(floors) <= 100:
            return dict(hold, reason='missing_or_unsupported_floor')
        dates, references = [], set()
        for floor in floors:
            if (not isinstance(floor, dict) or set(floor) != {'date', 'source_ref', 'source_version'}
                    or not _ref(floor['source_ref']) or not _ref(floor['source_version'])
                    or floor['source_ref'] in references):
                return dict(hold, reason='missing_or_unsupported_floor')
            references.add(floor['source_ref'])
            floor_date = _date(floor['date'])
            if floor_date < trigger:
                return dict(hold, reason='floor_before_trigger')
            dates.append(floor_date)
        policies = {
            'lender.d21.class_retention': 'select schedule by record class and actual trigger',
            'lender.d21.longest_legal_floor': 'preserve longest applicable minimum',
            'lender.d21.holds_and_loan_life': 'preserve legal holds and loan-life triggers',
            'lender.d21.no_automatic_purge': 'true',
            'lender.d21.missing_trigger_review': 'Escalate a missing trigger or unsupported period and retain the record.',
        }
        selected = {key: select_setting_with_continuity(ROOT, key, event.isoformat()) for key in policies}
        if any(selected[key] is None or selected[key].get('value') != value for key, value in policies.items()):
            return dict(hold, reason='policy_unavailable')
        anchors = select_setting_with_continuity(ROOT, 'policy.native.retention_class_anchors', event.isoformat())
        expected = {'record_type': 'origination_snapshot', 'runtime_anchor': 'loan_ownership_ended',
                    'native_runs_from': 'payoff', 'period_parameter': 'retention_policy_years_after_payoff'}
        if not anchors or not isinstance(anchors.get('value'), list) or anchors['value'].count(expected) != 1:
            return dict(hold, reason='class_anchor_unavailable')
        lock = verify_release(ROOT)
        return {'status': 'review_scheduled', 'review_date': max(dates).isoformat(),
                'basis': 'caller_attested_floor_dates', 'bundle_id': lock['bundle_id'],
                'floor_inventory': 'attested_not_independently_verified',
                'legal_minimum': 'not_verified', 'legal_hold': 'attested_inactive',
                'destruction_authorization': 'not_authorized',
                'scope': 'atr_determination_origination_snapshot'}
    except (ValueError, TypeError, KeyError, OverflowError):
        return dict(hold, reason='invalid_or_unavailable_evidence')
