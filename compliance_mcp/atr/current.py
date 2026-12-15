"""D17 recorded-cash-flow reconciliation; this is not an ATR decision."""
from datetime import date
from decimal import Decimal, localcontext
import json
from pathlib import Path
import re

from compliance_common.suite_data import verify_release
from compliance_common.rdd_continuity import select_setting_with_continuity

ROOT = Path(__file__).resolve().parents[2]
TEXT = {
    'documented_portfolio_qm': 'only when documented and supported',
    'prepayment_penalty': 'none in new examples',
    'general_atr': 'general ATR with verified cash flow and obligations',
    'tradeline_reconciliation': 'match each tradeline to inclusion payoff exclusion or review',
    'subject_dwelling_excluded': 'exclude subject dwelling as repayment asset',
    'signed_ability_finding': 'signed supported ability finding',
    'nonpositive_residual_review': 'second review for nonpositive residual or conflict',
    'no_universal_cutoffs': 'No universal hard DTI maximum or residual-income minimum for general ATR.',
    'positive_residual_insufficient': 'A positive residual alone is insufficient.',
}
KEYS = set(TEXT) | {'dti_tolerance', 'residual_tolerance'}
SETTING_KEYS = {
    'general_atr': 'lender.d17.general_atr',
    'tradeline_reconciliation': 'lender.d17.tradeline_reconciliation',
    'subject_dwelling_excluded': 'lender.d17.subject_dwelling_excluded',
    'signed_ability_finding': 'lender.d17.signed_ability_finding',
    'nonpositive_residual_review': 'lender.d17.nonpositive_residual_review',
    'no_universal_cutoffs': 'lender.d17.no_universal_cutoffs',
    'positive_residual_insufficient': 'lender.d17.positive_residual_insufficient',
    'documented_portfolio_qm': 'lender.d17.documented_portfolio_qm',
    'prepayment_penalty': 'lender.d17.prepayment_penalty',
}
SETTING_KEYS.update({'dti_tolerance': 'lender.d17.dti_tolerance',
                     'residual_tolerance': 'lender.d17.residual_tolerance'})
REF = re.compile(r'ref-[a-z0-9][a-z0-9-]{0,59}\Z')
NUMBER = re.compile(r'-?(?:0|[1-9][0-9]{0,11})(?:\.[0-9]{1,4})?\Z')


def release_d17_settings():
    lock = verify_release(ROOT)
    projection = json.loads((ROOT / 'suite_data/projections/compliance.json').read_bytes())['settings']
    registry = json.loads((ROOT / 'suite_data/config/lending.json').read_bytes())['settings']
    found = {}
    for item in projection:
        key = item.get('key', '')
        if not key.startswith('lender.d17.') or key.removeprefix('lender.d17.') not in KEYS:
            continue
        sources = [s for s in registry if s.get('key') == key]
        if key in found or len(sources) != 1:
            raise ValueError('D17 source unavailable')
        source = sources[0]
        if (any(source.get(k) != item.get(k) for k in ('key', 'kind', 'scope', 'selector', 'type', 'unit', 'rows'))
                or source.get('reference') != 'D17' or 'compliance' not in source.get('consumers', [])):
            raise ValueError('D17 source mismatch')
        found[key] = dict(item, operator=source.get('operator'), reference=source['reference'])
    return lock, found


def _date(value):
    if not isinstance(value, str):
        raise ValueError('date')
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value:
        raise ValueError('date')
    return parsed


def _ref(value):
    return isinstance(value, str) and REF.fullmatch(value) is not None


def _number(value, signed=False):
    if not isinstance(value, str) or not NUMBER.fullmatch(value):
        raise ValueError('number')
    result = Decimal(value)
    if not signed and result < 0:
        raise ValueError('negative number')
    return result


def _record(record, subject, event):
    return (isinstance(record, dict) and record.get('subject_ref') == subject
            and _ref(record.get('source_ref')) and _ref(record.get('source_version'))
            and record.get('verified') is True and _date(record.get('as_of')) <= event)


def evaluate_d17_evidence(evidence):
    """Compare recorded monthly figures; attestations are not independently verified.

    None means unsupported or incomplete input. A reconciliation result is never
    an eligibility, ability-to-repay, qualified-mortgage, or signature decision.
    """
    try:
        if not isinstance(evidence, dict):
            return None
        event = _date(evidence.get('event_date'))
        subject = evidence.get('subject_ref')
        if not _ref(subject):
            return None
        lock, settings = release_d17_settings()
        rows = {}
        values = {}
        for name in KEYS:
            s = settings.get(SETTING_KEYS[name], {})
            numeric = name in ('dti_tolerance', 'residual_tolerance')
            if (s.get('kind') != 'policy' or s.get('scope') != 'lender_decision.d17.' + name
                    or s.get('selector') != 'event_date' or s.get('type') != ('decimal' if numeric else 'text')
                    or s.get('unit') != (('percentage_point' if name == 'dti_tolerance' else 'USD') if numeric else 'none')
                    or s.get('reference') != 'D17' or (numeric and s.get('operator') != 'le')):
                return None
            selected = select_setting_with_continuity(ROOT, SETTING_KEYS[name], event.isoformat())
            if selected is None:
                return None
            active = [r for r in s.get('rows', []) if r.get('status') == 'known' and isinstance(r.get('start'), str)
                      and r['start'] <= event.isoformat() and (r.get('end') == 'ongoing' or
                      isinstance(r.get('end'), str) and event.isoformat() < r['end'])]
            if selected['source'] == 'continuity':
                active = [dict(selected['row'], id=selected['row']['row_id'], value=selected['value'])]
            if len(active) != 1 or not active[0].get('id'):
                return None
            rows[name] = active[0]['id']
            values[name] = _number(active[0]['value']) if numeric else active[0]['value']
            if not numeric and values[name] != TEXT[name]:
                return None
        incomes, obligations, lines = (evidence.get(k) for k in ('income_items', 'obligations', 'tradelines'))
        if (not all(isinstance(x, list) and len(x) <= 1000 for x in (incomes, obligations, lines))
                or not incomes or not obligations or not all(evidence.get(k) is True for k in
                    ('incomes_complete', 'obligations_complete', 'tradelines_complete'))):
            return None
        income = debt = Decimal(0)
        ids = set()
        tradeline_obligations = set()
        for entry in incomes:
            if not _record(entry, subject, event) or entry.get('subject_dwelling') is not False or not _ref(entry.get('id')) or entry['id'] in ids:
                return None
            ids.add(entry['id'])
            income += _number(entry.get('amount'))
        ids.clear()
        for entry in obligations:
            if not _record(entry, subject, event) or not _ref(entry.get('id')) or entry['id'] in ids or entry.get('kind') not in ('mortgage', 'tradeline', 'other'):
                return None
            ids.add(entry['id'])
            if entry['kind'] == 'tradeline':
                tradeline_obligations.add(entry['id'])
            debt += _number(entry.get('amount'))
        if income <= 0:
            return None
        line_ids, matched = set(), set()
        for line in lines:
            if (not _record(line, subject, event) or not _ref(line.get('id')) or line['id'] in line_ids
                    or line.get('disposition_documented') is not True):
                return None
            line_ids.add(line['id'])
            disposition = line.get('disposition')
            if disposition == 'included':
                obligation = line.get('obligation_id')
                if obligation not in tradeline_obligations or obligation in matched:
                    return None
                matched.add(obligation)
            elif disposition in ('paid_off', 'excluded'):
                if 'obligation_id' in line:
                    return None
            else:
                return None
        if matched != tradeline_obligations:
            return None
        reported_debt = _number(evidence.get('reported_debt'))
        reported_dti = _number(evidence.get('reported_dti'))
        reported_residual = _number(evidence.get('reported_residual'), signed=True)
        with localcontext() as context:
            context.prec = 100
            residual = income - debt
            conflict = (reported_debt != debt or abs(reported_dti * income - debt * 100) > values['dti_tolerance'] * income
                        or abs(reported_residual - residual) > values['residual_tolerance'])
        signed = evidence.get('signed_ability')
        signed_status = 'attested' if (_record(signed, subject, event) and signed.get('signed') is True) else 'missing_or_unproved'
        review = evidence.get('second_review')
        reviewed = _record(review, subject, event) and review.get('performed') is True
        return {'basis': 'institution_policy_reconciliation', 'bundle_id': lock['bundle_id'], 'policy_rows': rows,
                'reconciliation': 'review' if conflict else 'met',
                'second_review': ('recorded' if reviewed else 'required') if conflict or residual <= 0 else 'not_indicated',
                'signed_ability': signed_status, 'evidence_verification': 'attested_not_independently_verified',
                'ability_decision': 'not_evaluated', 'legal_atr': 'not_evaluated', 'legal_qm': 'not_evaluated',
                'scope': 'recorded_monthly_evidence_only'}
    except (ValueError, TypeError, KeyError, ArithmeticError):
        return None
