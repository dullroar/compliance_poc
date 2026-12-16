"""Opt-in synthetic March proof; never used by the live evaluator."""
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

from compliance_common.suite_data import _file, _json, verify_release
from compliance_mcp.ecoa.rules import _deadline_rule
from compliance_mcp.llim.rules import Totals, _limit, PASS, NA

_KEYS = (
    ('brr.secondary_market.designation_period', ''),
    ('ecoa.action_notice_timing', '/completed_application_days'),
    ('llim.borrower.maximum_fraction', ''),
)


def load_scenario(bundle, *, expected_revision, expected_lock_sha256):
    """Verify independently pinned release and bind numeric assumptions to source rows."""
    if not expected_revision or not expected_lock_sha256:
        raise ValueError('independent release pins are required')
    bundle = Path(bundle)
    lock = verify_release(bundle, expected_revision=expected_revision, expected_lock_sha256=expected_lock_sha256)
    payload = bundle / 'suite_data'
    scenario = _json(_file(payload / 'projections/march-2027-synthetic.json'))
    registry = _json(_file(payload / 'config/lending.json'))['settings']
    if (scenario.get('scenario_id'), scenario.get('status'), scenario.get('start'), scenario.get('end')) != (
            'march-2027-synthetic', 'synthetic_assumption', '2027-03-01', '2027-04-01'):
        raise ValueError('unexpected scenario identity')
    result = {}
    for key, pointer in _KEYS:
        matches = [r for r in scenario['rows'] if r['key'] == key and r['value_pointer'] == pointer]
        settings = [s for s in registry if s['key'] == key]
        if len(matches) != 1 or len(settings) != 1:
            raise ValueError('missing or duplicate scenario value')
        row, setting = matches[0], settings[0]
        originals = [r for r in setting['rows'] if r['id'] == row['source_row_id']]
        if len(originals) != 1:
            raise ValueError('source row unavailable')
        original = originals[0]
        value = original['value']
        for part in pointer.split('/')[1:]:
            part = part.replace('~1', '/').replace('~0', '~')
            value = value[int(part)] if isinstance(value, list) else value[part]
        if (original['status'] != 'known' or value != row['value']
                or original['start'] != row['source_start'] or original['end'] != row['source_end']
                or original.get('reference', setting['reference']) != row['source_reference']
                or any(row[f] != setting[f] for f in ('selector', 'scope', 'unit', 'consumers'))
                or 'compliance' not in row['consumers']):
            raise ValueError('scenario source mismatch')
        try:
            number = Decimal(value)
        except (InvalidOperation, TypeError):
            raise ValueError('invalid scenario value') from None
        if not number.is_finite() or number <= 0:
            raise ValueError('invalid scenario value')
        result[key] = row
    return {'status': 'synthetic_assumption', 'foundation_revision': lock['foundation_revision'], 'values': result}


def evaluate(scenario, *, review_date, designation_date=None, closing_date=None, sold=None, sale_date=None,
             coverage=None, loan_closed=None, designated_when_made=None,
             application_date=None, notice_date=None, base=None, exposure=None):
    """Evaluate only three synthetic facts. Inputs are not real loan records."""
    review = date.fromisoformat(review_date)
    if not date(2027, 3, 1) <= review < date(2027, 4, 1):
        raise ValueError('review date outside synthetic scenario')
    values = scenario['values']
    duration = int(values[_KEYS[0][0]]['value'])
    # Synthetic day-one convention: 12 CFR 617.7015(b)(2) says the period
    # begins on the designation date. This does not settle real applicability.
    # https://www.law.cornell.edu/cfr/text/12/617.7015
    designation = date.fromisoformat(designation_date) if designation_date else None
    closing = date.fromisoformat(closing_date) if closing_date else None
    sale = date.fromisoformat(sale_date) if sale_date else None
    effect = 'unable_to_determine'
    if (coverage is True and loan_closed is True and designated_when_made is True and designation and closing
            and designation == closing and date(1996, 2, 10) <= closing <= review):
        if sold is True and sale is not None and designation <= sale <= review:
            effect = 'excluded'
        elif sold is False and sale is None:
            effect = 'excluded' if (review - designation).days < duration else 'not_excluded'
    start = date.fromisoformat(application_date) if application_date else None
    notice = date.fromisoformat(notice_date) if notice_date else None
    if (start and start > review) or (notice and (notice > review or (start and notice < start))):
        raise ValueError('inconsistent synthetic notice dates')
    missing = []
    timing = _deadline_rule('ECOA-NOTICE-TIMING', 'Synthetic completed application', notice, start,
                            int(values[_KEYS[1][0]]['value']), missing, 'application_date')
    limit = 'unable_to_determine'
    ceiling = None
    if base is not None and exposure is not None:
        base, exposure = Decimal(str(base)), Decimal(str(exposure))
        if not base.is_finite() or not exposure.is_finite() or base <= 0 or exposure < 0:
            raise ValueError('invalid synthetic amount')
        ceiling = base * Decimal(values[_KEYS[2][0]]['value']) / 100
        totals = Totals(gross=exposure, recorded=exposure, if_separate=exposure, low=exposure, high=exposure)
        limit = _limit(PASS, NA, NA, totals, ceiling, [], False)[0]
    return {'status': 'synthetic_assumption', 'review_date': review_date,
            'scope': 'Conditional numeric demonstration; coverage, base and exposure are synthetic inputs, not verified legal or case facts.',
            'brr_day_count': 'Synthetic assumption: designation date is day 1.',
            'brr_designation_effect': effect, 'ecoa_timing': timing['outcome'],
            'ecoa_missing': missing, 'llim_limit': limit,
            'llim_ceiling': str(ceiling) if ceiling is not None else None,
            'source_values': values}
