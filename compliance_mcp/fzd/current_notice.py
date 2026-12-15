"""D11 recorded notice timing screen; no legal or notice-content decision."""
from datetime import datetime, timezone
import json
from pathlib import Path
import re

from compliance_common.suite_data import verify_release

ROOT = Path(__file__).resolve().parents[2]
POLICY = {
    'lender.d11.shorter_review': 'document review for shorter period',
    'lender.d11.outside_servicer_notice': 'same day as borrower notice if known otherwise immediately on identification',
    'lender.d11.other_notice_comparison': 'compare other similar notices',
}
TARGET = 'policy.native.flood_notice_lead_days'
REF = re.compile(r'ref-[a-z0-9][a-z0-9-]{0,59}\Z')


def release_notice_settings():
    lock = verify_release(ROOT)
    registry = json.loads((ROOT / 'suite_data/config/lending.json').read_bytes())['settings']
    compliance = json.loads((ROOT / 'suite_data/projections/compliance.json').read_bytes())['settings']
    los = json.loads((ROOT / 'suite_data/projections/los.json').read_bytes())['settings']
    result = {}
    for key in [*POLICY, TARGET]:
        source = [s for s in registry if s.get('key') == key]
        selected = [s for s in (los if key == TARGET else compliance) if s.get('key') == key]
        if len(source) != 1 or len(selected) != 1:
            raise ValueError('D11 source unavailable')
        item, original = selected[0], source[0]
        if (any(item.get(field) != original.get(field) for field in ('key', 'kind', 'scope', 'selector', 'type', 'unit', 'rows'))
                or original.get('reference') != ('OI-03b' if key == TARGET else 'D11')
                or ('los' if key == TARGET else 'compliance') not in original.get('consumers', [])):
            raise ValueError('D11 source mismatch')
        result[key] = item
    return lock, result


def _ref(value):
    return isinstance(value, str) and REF.fullmatch(value) is not None


def _time(value):
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z', value):
        raise ValueError('time unavailable')
    return datetime.fromisoformat(value[:-1] + '+00:00').astimezone(timezone.utc)


def evaluate_notice_policy(evidence):
    """Evaluate recorded timing only; UTC calendar days are a stated assumption.

    Actual notice scope, content, receipt authenticity and legal reasonableness
    need separate review. Outside-servicer prompts are not legal conclusions.
    """
    try:
        if not isinstance(evidence, dict) or set(evidence) != {'completion_at', 'borrower', 'servicer', 'shorter_review'}:
            return None
        completion = _time(evidence['completion_at'])
        borrower = evidence['borrower']
        fields = {'id', 'notice_ref', 'notice_version', 'sent_at', 'receipt_ref', 'receipt_version', 'receipt_at', 'receipt_retained', 'receipt_recipient_id', 'receipt_notice_ref', 'receipt_notice_version'}
        if (not isinstance(borrower, dict) or set(borrower) != fields
                or not all(_ref(borrower[k]) for k in ('id', 'notice_ref', 'notice_version', 'receipt_ref', 'receipt_version'))
                or borrower['receipt_retained'] is not True or borrower['receipt_recipient_id'] != borrower['id']
                or borrower['receipt_notice_ref'] != borrower['notice_ref'] or borrower['receipt_notice_version'] != borrower['notice_version']):
            return None
        sent, receipt = _time(borrower['sent_at']), _time(borrower['receipt_at'])
        if not sent <= receipt < completion: return None
        lock, settings = release_notice_settings()
        rows = {}
        event_date = completion.date().isoformat()
        for key in [*POLICY, TARGET]:
            s = settings.get(key, {})
            target = key == TARGET
            if (s.get('key') != key or s.get('kind') != 'policy'
                    or s.get('scope') != ('native_parameter.flood_notice_lead_days' if target else 'lender_decision.d11.' + key.rsplit('.', 1)[1])
                    or s.get('selector') != ('consummation_date' if target else 'event_date')
                    or s.get('type') != ('integer' if target else 'text') or s.get('unit') != ('day' if target else 'none')):
                return None
            active = [r for r in s.get('rows', []) if r.get('status') == 'known' and isinstance(r.get('start'), str)
                      and r['start'] <= event_date and (r.get('end') == 'ongoing' or isinstance(r.get('end'), str) and event_date < r['end'])]
            if len(active) != 1 or not active[0].get('id'): return None
            value = active[0].get('value')
            if target:
                if not isinstance(value, str) or not re.fullmatch(r'[1-9][0-9]?', value): return None
                target_days = int(value)
            elif value != POLICY[key]: return None
            rows[key] = active[0]['id']
        days = (completion.date() - receipt.date()).days
        short = evidence['shorter_review']
        if short is None:
            short_status = 'not_recorded'
        elif (isinstance(short, dict) and set(short) == {'source_ref', 'source_version', 'reviewer_ref', 'notice_ref', 'notice_version', 'reviewed_at'}
              and _ref(short['source_ref']) and _ref(short['source_version']) and _ref(short['reviewer_ref'])
              and short['notice_ref'] == borrower['notice_ref'] and short['notice_version'] == borrower['notice_version'] and receipt <= _time(short['reviewed_at']) < completion):
            short_status = 'attested_recorded'
        else:
            return None
        servicer = evidence['servicer']
        if not isinstance(servicer, dict) or servicer.get('kind') not in ('self', 'outside'): return None
        if servicer['kind'] == 'self':
            if (set(servicer) != {'kind', 'id', 'file_ref', 'file_version', 'notice_ref', 'notice_version'}
                    or not all(_ref(servicer[k]) for k in ('id', 'file_ref', 'file_version'))
                    or servicer['notice_ref'] != borrower['notice_ref'] or servicer['notice_version'] != borrower['notice_version']): return None
            recipient_status, comparison = 'self_servicing_recorded', 'not_applicable_to_outside_servicer'
            later_identification = 'not_applicable'
        else:
            fields = {'kind', 'id', 'identified_at', 'notice_ref', 'notice_version', 'sent_at',
                      'receipt_ref', 'receipt_version', 'receipt_at', 'receipt_retained', 'receipt_recipient_id',
                      'receipt_notice_ref', 'receipt_notice_version', 'other_notices_complete', 'other_notices',
                      'other_inventory_ref', 'other_inventory_version', 'other_inventory_at'}
            if (set(servicer) not in (fields, fields | {'later_identification_evidence'}) or not all(_ref(servicer[k]) for k in ('id', 'notice_ref', 'notice_version', 'receipt_ref', 'receipt_version'))
                    or servicer['notice_ref'] != borrower['notice_ref'] or servicer['notice_version'] != borrower['notice_version']
                    or servicer['receipt_retained'] is not True or servicer['receipt_recipient_id'] != servicer['id']
                    or servicer['receipt_notice_ref'] != servicer['notice_ref'] or servicer['receipt_notice_version'] != servicer['notice_version']
                    or not isinstance(servicer['other_notices_complete'], bool)
                    or not _ref(servicer['other_inventory_ref']) or not _ref(servicer['other_inventory_version'])):
                return None
            identified, outgoing, received = (_time(servicer[k]) for k in ('identified_at', 'sent_at', 'receipt_at'))
            inventory_at = _time(servicer['other_inventory_at'])
            if not identified <= outgoing <= received or outgoing < sent or inventory_at < outgoing:
                return None
            other = servicer['other_notices']
            if not isinstance(other, list) or len(other) > 100: return None
            other_dates, source_ids = [], set()
            for item in other:
                if (not isinstance(item, dict) or set(item) != {'servicer_id', 'source_ref', 'source_version', 'sent_at', 'kind'}
                        or item['servicer_id'] != servicer['id'] or item['kind'] not in ('hazard_insurance', 'property_tax')
                        or not _ref(item['source_ref'])
                        or not _ref(item['source_version']) or item['source_ref'] in source_ids): return None
                item_sent = _time(item['sent_at'])
                if item_sent > inventory_at:
                    return None
                source_ids.add(item['source_ref'])
                other_dates.append(item_sent)
            comparison = ('unknown' if not servicer['other_notices_complete'] else
                          'earlier_other_notice' if any(value < outgoing for value in other_dates) else 'no_earlier_recorded_notice')
            recipient_status = ('same_utc_day_as_borrower' if identified <= sent and outgoing.date() == sent.date()
                                else 'review_required')
            proof = servicer.get('later_identification_evidence')
            later_identification = 'not_applicable' if identified <= sent else 'not_recorded'
            if proof is not None:
                proof_fields = {'journal_ref', 'journal_version', 'servicer_id', 'notice_ref', 'notice_version',
                                'identification_source_ref', 'identification_source_version', 'send_source_ref',
                                'send_source_version', 'identified_at', 'sent_at', 'identification_sequence', 'send_sequence',
                                'receipt_kind', 'receipt_ref', 'receipt_version', 'receipt_at'}
                if (not isinstance(proof, dict) or set(proof) != proof_fields
                        or not all(_ref(proof[k]) for k in ('journal_ref', 'journal_version', 'identification_source_ref',
                                                           'identification_source_version', 'send_source_ref', 'send_source_version'))
                        or type(proof['identification_sequence']) is not int or type(proof['send_sequence']) is not int
                        or not 0 <= proof['identification_sequence'] < 1000000000
                        or not 0 <= proof['send_sequence'] < 1000000000): return None
                matched = (proof['servicer_id'] == servicer['id'] and proof['notice_ref'] == servicer['notice_ref']
                           and proof['notice_version'] == servicer['notice_version']
                           and proof['receipt_kind'] == 'actual' and proof['receipt_ref'] == servicer['receipt_ref']
                           and proof['receipt_version'] == servicer['receipt_version'] and _time(proof['receipt_at']) == received
                           and _time(proof['identified_at']) == identified and _time(proof['sent_at']) == outgoing
                           and proof['send_sequence'] == proof['identification_sequence'] + 1)
                if not matched or identified <= sent:
                    later_identification = 'disputed'
                elif outgoing == identified:
                    later_identification = 'same_recorded_second_order_attested'
                else:
                    later_identification = 'later_timestamp_recorded'
            elif identified > sent and outgoing > identified:
                later_identification = 'later_timestamp_recorded'
        return {'basis': 'institution_policy_notice_timing', 'bundle_id': lock['bundle_id'], 'policy_rows': rows,
                'borrower_lead_calendar_days': days, 'borrower_policy': 'target_met' if days >= target_days else 'shorter_period_review',
                'shorter_review': short_status, 'servicer_policy': recipient_status, 'other_servicer_notices': comparison,
                'later_identification_evidence': later_identification,
                'legal_reasonableness': 'not_evaluated', 'notice_content': 'not_evaluated', 'overall_notice_compliance': 'not_evaluated',
                'recipient_and_receipt': 'attested_not_independently_verified', 'calendar_basis': 'UTC',
                'scope': 'one_borrower_one_servicer_timing_only'}
    except (ValueError, TypeError, KeyError):
        return None
