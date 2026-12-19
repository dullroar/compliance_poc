"""Dated, bounded LLIM calculation using a released legal percentage.

This is not a portfolio completeness verification or a D16 policy warning.
Only a simple documented-obligation screen is supported by this entry point.
"""
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation, localcontext
import json
import re
from pathlib import Path
from compliance_common.suite_data import verify_release
from compliance_common.rdd_continuity import select_setting_with_continuity

ROOT = Path(__file__).resolve().parents[2]


def release_limit_settings():
    """Verify the release and compare the projection with its source."""
    lock = verify_release(ROOT)
    projected = json.loads((ROOT / 'suite_data/projections/compliance.json').read_bytes())['settings']
    registry = json.loads((ROOT / 'suite_data/config/lending.json').read_bytes())['settings']
    result = {}
    for item in projected:
        if item.get('key') != 'llim.borrower.maximum_fraction':
            continue
        key = item['key']
        sources = [source for source in registry if source.get('key') == key]
        if key in result or len(sources) != 1:
            raise ValueError('LLIM setting source unavailable')
        source = sources[0]
        if (any(source.get(field) != item.get(field) for field in
                ('key', 'kind', 'scope', 'selector', 'type', 'unit', 'rows'))
                or source.get('operator') != 'le'
                or source.get('reference') != 'ecfr-12-cfr-614-4353-2026-12-07'
                or 'compliance' not in source.get('consumers', [])):
            raise ValueError('LLIM projection differs from source')
        result[key] = dict(item, reference=source['reference'], operator=source['operator'])
    return lock, result


def _amount(value):
    if isinstance(value, bool) or not isinstance(value, (str, int, float, Decimal)):
        return None
    try:
        number = Decimal(str(value))
        with localcontext() as context:
            context.prec = 80
            if not number.is_finite() or number < 0 or number != number.quantize(Decimal('0.01')):
                return None
    except InvalidOperation:
        return None
    return number


def _evaluate_current(case, evidence, *, exceptions=False):
    """Review a bounded portfolio limit or exception, or hold when unsupported.

    Evidence is a caller attestation, not independent verification. Related
    borrowers, purchased interests, exclusions and transition cases stay outside
    both modes. Merger cases are supported only by the exception mode.
    Empty loan lists do not prove capacity.
    """
    if not isinstance(case, dict) or not isinstance(evidence, dict) or set(evidence) != {
            'portfolio_as_of', 'portfolio_complete_attested', 'reported_existing_total',
            'portfolio_ref', 'portfolio_version', 'base_ref', 'base_version'}:
        return None
    if evidence['portfolio_complete_attested'] is not True:
        return None
    for field in ('portfolio_ref', 'portfolio_version', 'base_ref', 'base_version'):
        if not isinstance(evidence[field], str) or not re.fullmatch(r'ref-[a-z0-9][a-z0-9-]{0,59}', evidence[field]):
            return None
    try:
        event_text, review_text = case['loan_date'], case['review_date']
        event, review = date.fromisoformat(event_text), date.fromisoformat(review_text)
        if event.isoformat() != event_text or review.isoformat() != review_text or review < event:
            return None
        if evidence['portfolio_as_of'] != event_text:
            return None
        prior_month_end = date(event.year, event.month, 1) - timedelta(days=1)
        if case.get('limit_base_as_of_date') != prior_month_end.isoformat():
            return None
    except (ValueError, TypeError, KeyError):
        return None
    loans = case.get('borrower_loans')
    if (not isinstance(loans, list) or not loans or case.get('related_borrowers') != []
            or case.get('purchased_interests') != [] or case.get('exclusion_claims') not in (None, [])
            or case.get('commitment_date') is not None
            or (not exceptions and case.get('excess_from_merger_or_acquisition') is not False)):
        return None
    total = Decimal(0)
    ids = set()
    for loan in loans:
        if not isinstance(loan, dict) or not isinstance(loan.get('id'), str) or not loan['id'] \
                or loan['id'] in ids or loan.get('in_total') is not True:
            return None
        ids.add(loan['id'])
        amounts = [_amount(loan.get(field)) for field in
                   ('unpaid_balance', 'undisbursed_commitment', 'charged_off_uncollected')]
        if any(value is None for value in amounts) or _amount(loan.get('charged_off_not_legally_collectible', 0)) != 0:
            return None
        with localcontext() as context:
            context.prec = 80
            total += sum(amounts, Decimal(0))
    if (_amount(case.get('new_amount')) is None or _amount(case.get('limit_base_amount')) is None
            or _amount(case.get('limit_base_amount')) == 0 or _amount(case.get('total_in_file')) != total
            or _amount(evidence['reported_existing_total']) != total):
        return None
    lock, settings = release_limit_settings()
    setting = settings.get('llim.borrower.maximum_fraction')
    if (not isinstance(setting, dict) or setting.get('kind') != 'law' or setting.get('scope') != 'fca_lending_limit'
            or setting.get('selector') != 'event_date' or setting.get('type') != 'decimal'
            or setting.get('unit') != 'percent' or setting.get('operator') != 'le'
            or setting.get('reference') != 'ecfr-12-cfr-614-4353-2026-12-07'):
        return None
    rows = [row for row in setting.get('rows', []) if row.get('status') == 'known'
            and isinstance(row.get('start'), str) and isinstance(row.get('end'), str)
            and row['start'] <= event_text < row['end']]
    selected = select_setting_with_continuity(ROOT, 'llim.borrower.maximum_fraction', event_text)
    if not rows and selected and selected['source'] == 'continuity':
        row = selected['row']
        rows = [{'id': row['row_id'], 'value': selected['value'], 'reference': row['citation']}]
    if len(rows) != 1 or not rows[0].get('id') or selected is None:
        return None
    try:
        limit = Decimal(rows[0]['value'])
        if Decimal(str(selected['value'])) != limit:
            return None
        if not limit.is_finite() or limit <= 0 or limit > 100:
            return None
        native_limit = int(limit) if limit == limit.to_integral_value() else float(limit)
        if Decimal(str(native_limit)) != limit:
            return None
    except (InvalidOperation, TypeError, ValueError):
        return None
    keys = ('llim.exposure_and_base', 'llim.related_borrower.attribution',
            'llim.merger_and_violation.conditions', 'llim.transition.pre_effective_commitment')
    selected_law = {key: select_setting_with_continuity(ROOT, key, event_text) for key in keys}
    if any(value is None for value in selected_law.values()):
        return None
    selected_merger = selected_law['llim.merger_and_violation.conditions']
    # Loan date selects the source; the native rule measures the plan deadline
    # from the separately recorded violation identification date.
    try:
        exposure, attribution, merger, transition = (selected_law[key]['value'] for key in keys)
        if exceptions:
            for field in ('merger_extension_max_years', 'merger_advance_percent', 'violation_plan_days'):
                value = merger[field]
                if not isinstance(value, str) or not re.fullmatch(r'[0-9]+', value) or int(value) <= 0:
                    return None
        if (exposure['operator'] != 'gt'
                or exposure['base'] != 'monthly lending and leasing limit base at preceding month end'
                or exposure['exposure'] != 'consolidated outstanding loans and undisbursed commitments'
                or not isinstance(exposure['percent'], str)
                or Decimal(exposure['percent']) != limit
                or attribution['operator'] != 'ge'):
            return None
        overrides = {'control_stock_percent': int(attribution['stock_percent']),
                     'control_voting_percent': int(attribution['voting_percent']),
                     'interdependence_receipts_percent': int(attribution['receipts_percent']),
                     'merger_period_years': int(merger['merger_extension_max_years']),
                     'merger_advance_percent': int(merger['merger_advance_percent']),
                     'transition_effective_date': transition,
                     'violation_plan_days': int(merger['violation_plan_days'])}
        if (exceptions and (selected_merger.get('source') not in ('foundation', 'continuity')
                or not isinstance(selected_merger.get('row'), dict))):
            return None
    except (KeyError, TypeError, ValueError, InvalidOperation, OverflowError):
        return None
    from .rules import _evaluate_llim, _pack
    from compliance_common.pack import threshold_record
    if exceptions and threshold_record(_pack().files['thresholds'], event) is None:
        return None
    with localcontext() as context:
        context.prec = 80
        decision = _evaluate_llim(case, released_limit=native_limit, current_overrides=overrides)
    if exceptions:
        names = ('LLIM-MERGER-ADVANCE', 'LLIM-VIOLATION-PLAN')
        rules = [rule for rule in decision['rule_results'] if rule['rule_id'] in names]
        if len(rules) != 2 or {rule['rule_id'] for rule in rules} != set(names):
            return None
        return {'basis': 'bounded_dated_exception_review', 'bundle_id': lock['bundle_id'],
                'source': selected_merger['source'],
                'source_row': selected_merger['row'],
                'rules': rules, 'portfolio_completeness': 'attested_not_independently_verified',
                'scope': 'merger_advance_and_violation_plan_only'}
    rules = [rule for rule in decision['rule_results'] if rule['rule_id'] == 'LLIM-LIMIT']
    if len(rules) != 1:
        return None
    return {
        'basis': 'bounded_legal_limit_calculation', 'bundle_id': lock['bundle_id'],
        'legal_row': rows[0]['id'], 'source_reference': rows[0].get('reference', setting['reference']),
        'rule': rules[0], 'portfolio_completeness': 'attested_not_independently_verified',
        'policy_warning': 'not_evaluated', 'scope': 'simple_recorded_obligations_only',
    }


def evaluate_llim_current(case, evidence):
    """Return a narrow native limit calculation, or None when unsupported.

    The evidence is a caller attestation, not independent verification. Related
    borrowers, purchased interests, exclusions, transition and merger cases stay
    outside this simple reader. Empty loan lists do not prove capacity.
    """
    return _evaluate_current(case, evidence)


def evaluate_llim_exceptions(case, evidence):
    """Review dated merger advances and violation plan timing."""
    return _evaluate_current(case, evidence, exceptions=True)
