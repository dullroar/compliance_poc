"""Release-backed ATR evidence arithmetic, separate from legal determinations."""
from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
import json
import re
from pathlib import Path

from compliance_common.pack import as_date, validate_instance
from compliance_common.suite_data import verify_release
from compliance_common.rdd_continuity import select_setting_with_continuity

ROOT = Path(__file__).resolve().parents[2]
NUMBER = {"type": "string", "pattern": r"^(0|[1-9][0-9]*)(\.[0-9]{1,4})?$"}
DAY = {'type': 'string', 'format': 'date'}


def release_settings():
    lock = verify_release(ROOT)
    data = json.loads((ROOT / "suite_data/projections/compliance.json").read_bytes())
    return lock, {item["key"]: item for item in data["settings"]}


def _row(settings, key, event):
    rows = [r for r in settings.get(key, {}).get("rows", []) if r.get("status") == "known"
            and r["start"] <= event and (r["end"] == "ongoing" or event < r["end"])]
    if len(rows) == 1:
        return rows[0]
    if not rows and key in {'atr.repayment.income_assets_evidence', 'atr.qm.portfolio.maximum_term_months',
                            'atr.qm.small_creditor.transfer_count', 'atr.qm.small_creditor.higher_priced_spread'}:
        selected = select_setting_with_continuity(ROOT, key, event)
        if selected and selected['source'] == 'continuity':
            return {**selected['row'], 'id': selected['row']['row_id'], 'provenance': selected['row']}
    return None


def evaluate_fee_arithmetic(evidence):
    """Apply the released annual tiers only; other QM conditions remain separate."""
    schema = {"type": "object", "additionalProperties": False, "required": ["consummation_date", "loan_amount", "points_fees"],
              "properties": {"consummation_date": DAY, "loan_amount": NUMBER, "points_fees": NUMBER}}
    validate_instance(evidence, schema, "QM fee evidence")
    event = as_date(evidence["consummation_date"], "consummation_date").isoformat()
    lock, settings = release_settings()
    amounts = _row(settings, "atr.qm.annual_amounts", event)
    tiers = _row(settings, "atr.qm.points_fees_tiers", event)
    outcome, limit = "unable_to_determine", None
    loan, fees = Decimal(evidence["loan_amount"]), Decimal(evidence["points_fees"])
    if amounts and tiers and loan > 0:
        values = amounts["value"]
        matches = []
        for tier in tiers["value"]:
            lower = Decimal("0") if tier["minimum"] == "zero" else Decimal(values[tier["minimum"]])
            upper = None if tier["maximum"] == "none" else Decimal(values[tier["maximum"]])
            if loan >= lower and (upper is None or loan < upper):
                matches.append(tier)
        if len(matches) == 1:
            tier = matches[0]
            if tier["limit_kind"] == "percent":
                limit = loan * Decimal(tier["limit"]) / 100
            elif tier["limit_kind"] == "USD":
                limit = Decimal(values[tier["limit"]])
            if limit is not None:
                outcome = "within_limit" if fees <= limit else "over_limit"
    return {"bundle_id": lock["bundle_id"], "amounts_row": amounts["id"] if amounts else None,
            "tiers_row": tiers["id"] if tiers else None, "limit": str(limit) if limit is not None else None,
            "fee_arithmetic": outcome, "legal_qm": "not_evaluated"}


def evaluate_small_creditor_snapshot(evidence):
    """Compare a separately verified APR and compatible APOR on the rate-set date."""
    schema = {"type": "object", "additionalProperties": False,
              "required": ["rate_set_date"], "properties": {
                  "rate_set_date": DAY, "lien": {"enum": ["first", "subordinate"]},
                  "small_creditor_documented": {"type": "boolean"}, "apr": NUMBER,
                  "apr_verified": {"type": "boolean"}, "apr_record_id": {"type": "string", "minLength": 1},
                  "apr_can_change_first_five_years": {"type": "boolean"},
                  "maximum_apr_first_five_years": NUMBER, "maximum_apr_verified": {"type": "boolean"},
                  "apor": NUMBER, "apor_date": DAY, "apor_source": {"type": "string", "minLength": 1},
                  "apor_observation_id": {"type": "string", "minLength": 1},
                  "apor_comparison_record_id": {"type": "string", "minLength": 1},
                  "apor_verification_id": {"type": "string", "minLength": 1},
                  "apor_independently_verified": {"type": "boolean"},
                  "apor_product_comparable": {"type": "boolean"}, "apor_verified": {"type": "boolean"}}}
    validate_instance(evidence, schema, "small creditor spread evidence")
    day = as_date(evidence["rate_set_date"], "rate_set_date").isoformat()
    lock, settings = release_settings()
    row = _row(settings, "atr.qm.small_creditor.higher_priced_spread", day)
    result, spread = "unable_to_determine", None
    variable = evidence.get("apr_can_change_first_five_years")
    apr = evidence.get("maximum_apr_first_five_years") if variable is True else evidence.get("apr")
    apr_verified = evidence.get("maximum_apr_verified") if variable is True else evidence.get("apr_verified")
    if (row and evidence.get("lien") == "first" and evidence.get("small_creditor_documented") is True
            and variable is not None and evidence.get("apr") is not None and evidence.get("apr_verified") is True
            and evidence.get("apr_record_id") and evidence.get("apor_observation_id")
            and evidence["apr_record_id"] != evidence["apor_observation_id"]
            and apr is not None and apr_verified is True and Decimal(apr) >= Decimal(evidence["apr"])
            and evidence.get("apor") is not None and evidence.get("apor_date") == day
            and evidence.get("apor_source") and evidence.get("apor_product_comparable") is True
            and evidence.get("apor_comparison_record_id") and evidence.get("apor_verification_id")
            and evidence.get("apor_independently_verified") is True
            and evidence.get("apor_verified") is True):
        spread = Decimal(apr) - Decimal(evidence["apor"])
        result = "at_or_above" if spread >= Decimal(row["value"]) else "below"
    return {"bundle_id": lock["bundle_id"], "spread_row": row["id"] if row else None,
            "spread": str(spread) if spread is not None else None, "comparison": result,
            "apor_observation": "case_attested_not_release_verified" if spread is not None else "unavailable",
            "apor_observation_id": evidence.get("apor_observation_id") if spread is not None else None,
            "apor_source": evidence.get("apor_source") if spread is not None else None,
            "apor_verification_id": evidence.get("apor_verification_id") if spread is not None else None,
            "apor_comparison_record_id": evidence.get("apor_comparison_record_id") if spread is not None else None,
            "legal_qm": "not_evaluated", "small_creditor_eligibility": "not_evaluated"}


def evaluate_portfolio_term_snapshot(evidence):
    """Check the dated term bound without granting a QM designation."""
    schema = {"type": "object", "additionalProperties": False, "required": ["event_date"], "properties": {
        "event_date": DAY, "term_months": {"type": "integer", "minimum": 1},
        "term_verified": {"type": "boolean"}, "portfolio_qm_documented": {"type": "boolean"}}}
    validate_instance(evidence, schema, "portfolio QM term evidence")
    day = as_date(evidence["event_date"], "event_date").isoformat()
    lock, settings = release_settings()
    row = _row(settings, "atr.qm.portfolio.maximum_term_months", day)
    outcome = "unable_to_determine"
    if (row and str(row["value"]).isdigit() and evidence.get("term_months") is not None
            and evidence.get("term_verified") is True and evidence.get("portfolio_qm_documented") is True):
        outcome = "within_limit" if evidence["term_months"] <= int(row["value"]) else "over_limit"
    return {"bundle_id": lock["bundle_id"], "term_row": row["id"] if row else None,
            "term_comparison": outcome, "legal_qm": "not_evaluated"}


def select_small_creditor_asset(consummation_date, application_date=None):
    """Return the selected threshold and provenance or hold without evidence."""
    if not consummation_date:
        return None
    selected = select_setting_with_continuity(ROOT, 'atr.qm.small_creditor.asset_threshold', consummation_date, application_date=application_date)
    return selected if selected else None


def select_demo_apor(rate_set_date, product, *, demo_evidence=False):
    """Return only the supported synthetic product with explicit demo evidence."""
    if demo_evidence is not True or not product or not rate_set_date:
        return None
    selected = select_setting_with_continuity(ROOT, 'hpml.apor.synthetic_schedule', rate_set_date)
    if not selected or product not in selected['value']:
        return None
    value = selected['value'][product]
    if value.get('synthetic_extrapolated') is not True:
        return None
    return {'rate': value['rate'], 'product': product, 'rate_set_date': rate_set_date,
            'synthetic_extrapolated': True, 'provenance': selected['row']}


def evaluate_demo_small_creditor_spread(rate_set_date, product, apr, *, demo_evidence=False, apr_verified=False):
    """Compare a recorded APR to the explicitly synthetic fixed-30 benchmark."""
    benchmark = select_demo_apor(rate_set_date, product, demo_evidence=demo_evidence)
    if not benchmark or apr_verified is not True or not isinstance(apr, str):
        return {'comparison': 'unable_to_determine', 'reason': 'evidence_gap'}
    try:
        rate = Decimal(apr)
        if not rate.is_finite() or rate < 0:
            raise ValueError('invalid APR')
        selected = select_setting_with_continuity(ROOT, 'atr.qm.small_creditor.higher_priced_spread', rate_set_date)
        if not selected:
            return {'comparison': 'unable_to_determine', 'reason': 'setting_unavailable'}
        spread = rate - Decimal(benchmark['rate'])
        return {'comparison': 'at_or_above' if spread >= Decimal(selected['value']) else 'below',
                'spread': str(spread), 'benchmark': benchmark, 'threshold_provenance': selected['row'],
                'legal_qm': 'not_evaluated'}
    except (ValueError, ArithmeticError):
        return {'comparison': 'unable_to_determine', 'reason': 'evidence_gap'}


def select_atr_rule_settings(event_date):
    """Select recorded repayment, portfolio and small-creditor rule sources."""
    if not event_date:
        return None
    keys = ('atr.repayment.income_assets_evidence', 'atr.qm.portfolio.maximum_term_months',
            'atr.qm.small_creditor.transfer_count', 'atr.qm.small_creditor.higher_priced_spread')
    selected = {key: select_setting_with_continuity(ROOT, key, event_date) for key in keys}
    return selected if all(selected.values()) else None


def evaluate_small_creditor_assets(evidence):
    """Compare verified year-end assets without deciding creditor eligibility or QM."""
    result = {'comparison': 'review', 'reason': 'evidence_gap', 'legal_qm': 'not_evaluated'}
    if not isinstance(evidence, dict) or evidence.get('verified') is not True:
        return result
    if not all(evidence.get(key) for key in ('consummation_date', 'application_date', 'assets_as_of', 'assets', 'source_ref')):
        return result
    if not isinstance(evidence['source_ref'], str) or not re.fullmatch(r'ref-[a-z0-9][a-z0-9-]{0,59}', evidence['source_ref']):
        return result
    try:
        consummation = as_date(evidence['consummation_date'], 'consummation_date')
        as_date(evidence['application_date'], 'application_date')
        if not isinstance(evidence['assets'], str):
            return result
        assets = Decimal(evidence['assets'])
        if not assets.is_finite() or assets < 0:
            return result
        selected = select_small_creditor_asset(evidence['consummation_date'], evidence['application_date'])
        if not selected:
            return result
        grace = selected['row'].get('authority_class') == 'federal_published_2026_grace'
        expected = f'{consummation.year - (2 if grace else 1)}-12-31'
        if evidence['assets_as_of'] != expected:
            return result
        return {'comparison': 'within_limit' if assets < Decimal(selected['value']) else 'at_or_above_limit',
                'threshold': selected['value'], 'assets_as_of': expected, 'provenance': selected['row'],
                'legal_qm': 'not_evaluated', 'evidence': 'attested_not_independently_verified'}
    except (ValueError, ArithmeticError):
        return result


def evaluate_native_agreement_current(case):
    """Compare recorded figures under the policy available on the review date."""
    result = {'status': 'review', 'reason': 'evidence_gap'}
    try:
        measure = case.get('dti', {}).get('measure')
        if measure == 'debt_to_income':
            selected = select_setting_with_continuity(ROOT, 'reference.atr.native_dti_agreement_tolerance_points', case['review_date'])
        elif measure == 'residual_income':
            selected = select_setting_with_continuity(ROOT, 'reference.atr.native_residual_agreement_tolerance_dollars', case['review_date'])
        else:
            return result
        if not selected:
            return result
        tolerance = Decimal(str(selected['value']))
        value = Decimal(str(case['dti']['value']))
        income = Decimal(str(case['total_monthly_income']))
        debt = Decimal(str(case['total_monthly_debt_obligations']))
        if not all(x.is_finite() for x in (tolerance, value, income, debt)) or tolerance < 0 or income <= 0 or debt < 0:
            return result
        computed = (debt / income * 100).quantize(Decimal('0.0001'), rounding=ROUND_HALF_UP) if measure == 'debt_to_income' else income - debt
        return {'status': 'satisfied' if abs(value - computed) <= tolerance else 'review_required',
                'tolerance': str(tolerance), 'provenance': selected['row']}
    except (KeyError, TypeError, ValueError, ArithmeticError):
        return result


def review_atr_current(case, *, d17_evidence=None, asset_evidence=None, demo_apor_evidence=None):
    """Keep native ATR and separately supported current evidence visible."""
    from .current import evaluate_d17_evidence
    from .rules import evaluate_atr
    native = evaluate_atr(case, released_qm=True)
    day = case.get('consummation_date') or case.get('review_date')
    settings = select_atr_rule_settings(day)
    d17 = evaluate_d17_evidence(d17_evidence) if d17_evidence is not None else None
    asset = evaluate_small_creditor_assets(asset_evidence) if asset_evidence is not None else None
    if demo_apor_evidence is None:
        benchmark = None
    elif isinstance(demo_apor_evidence, dict):
        benchmark = select_demo_apor(demo_apor_evidence.get('rate_set_date'), demo_apor_evidence.get('product'),
                                     demo_evidence=demo_apor_evidence.get('demo_evidence') is True)
    else:
        benchmark = None
    return {'historical_native_decision': native, 'rule_settings': settings,
            'current_agreement': evaluate_native_agreement_current(case),
            'd17_evidence': d17 if d17 is not None else {'status': 'review', 'reason': 'evidence_gap'},
            'asset_evidence': asset if asset is not None else {'comparison': 'review', 'reason': 'evidence_gap'},
            'demo_apor': benchmark if benchmark is not None else {'status': 'review', 'reason': 'evidence_gap'},
            'legal_qm': 'see_native_rule_results'}
