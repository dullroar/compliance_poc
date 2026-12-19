"""D22 recorded stock and shared cost reconciliation; not an EIR calculation."""
from datetime import date
from decimal import Decimal
from fractions import Fraction
import json
from pathlib import Path
import re
from compliance_common.suite_data import verify_release
from compliance_common.rdd_continuity import select_setting_with_continuity

ROOT = Path(__file__).resolve().parents[2]
POLICIES = {
    'lender.d22.old_new_stock': 'record separately',
    'lender.d22.cent_reconciliation': 'reconcile cents before issue',
    'lender.d22.missing_holdings_review': 'review missing prior holdings',
    'lender.d22.zero_purchase_not_no_holdings': 'No new stock purchase does not establish no prior holdings or risk disclosure.',
    'policy.native.eir_allocation_method': 'pro_rata_by_principal',
}
REF = re.compile(r'ref-[a-z0-9][a-z0-9-]{0,59}\Z')
MONEY = re.compile(r'(?:0|[1-9][0-9]{0,9})\.[0-9]{2}\Z')
UNITS = re.compile(r'(?:0|[1-9][0-9]{0,9})\Z')


def release_stock_settings():
    lock = verify_release(ROOT)
    source = json.loads((ROOT / 'suite_data/config/lending.json').read_bytes())['settings']
    compliance = json.loads((ROOT / 'suite_data/projections/compliance.json').read_bytes())['settings']
    los = json.loads((ROOT / 'suite_data/projections/los.json').read_bytes())['settings']
    result = {}
    for key in POLICIES:
        registry = [item for item in source if item.get('key') == key]
        projection = [item for item in (los if key.startswith('policy.native.') else compliance) if item.get('key') == key]
        if len(registry) != 1 or len(projection) != 1:
            raise ValueError('stock policy unavailable')
        item, original = projection[0], registry[0]
        if (any(item.get(field) != original.get(field) for field in ('key', 'kind', 'scope', 'selector', 'type', 'unit', 'rows'))
                or original.get('reference') != ('OI-06' if key.startswith('policy.native.') else 'D22')
                or ('los' if key.startswith('policy.native.') else 'compliance') not in original.get('consumers', [])):
            raise ValueError('stock policy source mismatch')
        result[key] = item
    return lock, result


def _date(value):
    if not isinstance(value, str): raise ValueError('date')
    result = date.fromisoformat(value)
    if result.isoformat() != value: raise ValueError('date')
    return result


def _ref(value):
    return isinstance(value, str) and REF.fullmatch(value) is not None


def _money(value):
    if not isinstance(value, str) or not MONEY.fullmatch(value): raise ValueError('money')
    return int(Decimal(value) * 100)


def _units(value):
    if not isinstance(value, str) or not UNITS.fullmatch(value): raise ValueError('units')
    return int(value)


def _shares(total, weighted):
    denominator = sum(weight for _, weight in weighted)
    if denominator <= 0: raise ValueError('principal')
    raw = [Fraction(total * weight, denominator) for _, weight in weighted]
    allocated = [int(value) for value in raw]
    order = sorted(range(len(raw)), key=lambda i: (-(raw[i] - allocated[i]), weighted[i][0]))
    for index in order[:total - sum(allocated)]: allocated[index] += 1
    return {weighted[i][0]: allocated[i] for i in range(len(weighted))}


def reconcile_recorded_costs(evidence):
    """Check one shared cost and separately recorded holdings; no legal conclusion.

    Cost allocation is exact cents. Equal fractional remainders use ascending
    opaque loan reference, the stated deterministic convention for this screen.
    """
    try:
        keys = {'event_date', 'holder_ref', 'holdings', 'loans', 'shared_cost'}
        if not isinstance(evidence, dict) or set(evidence) != keys or not _ref(evidence['holder_ref']): return None
        event = _date(evidence['event_date'])
        lock, settings = release_stock_settings()
        selected = {}
        for key, value in POLICIES.items():
            s = settings.get(key, {})
            native = key.startswith('policy.native.')
            scope = 'native_parameter.eir_allocation_method' if native else 'lender_decision.d22.' + key.rsplit('.', 1)[1]
            if (s.get('key') != key or s.get('kind') != 'policy' or s.get('scope') != scope
                    or s.get('selector') != ('effective_date' if native else 'event_date')
                    or s.get('type') != 'text' or s.get('unit') != 'none'): return None
            active = [r for r in s.get('rows', []) if r.get('status') == 'known' and isinstance(r.get('start'), str)
                      and r['start'] <= event.isoformat() and (r.get('end') == 'ongoing' or isinstance(r.get('end'), str) and event.isoformat() < r['end'])]
            if len(active) != 1 or not active[0].get('id') or active[0].get('value') != value: return None
            selected[key] = active[0]['id']
        holdings = evidence['holdings']
        fields = {'holder_ref', 'as_of', 'source_ref', 'source_version', 'complete', 'stock_class_ref', 'prior_units', 'prior_par_value', 'unit_price', 'new_units', 'new_cost'}
        if (not isinstance(holdings, dict) or set(holdings) != fields or holdings['holder_ref'] != evidence['holder_ref']
                or _date(holdings['as_of']) != event or holdings['complete'] is not True
                or not _ref(holdings['source_ref']) or not _ref(holdings['source_version']) or not _ref(holdings['stock_class_ref'])): return None
        prior_units, prior_value, price = _units(holdings['prior_units']), _money(holdings['prior_par_value']), _money(holdings['unit_price'])
        new_units, new_cost = _units(holdings['new_units']), _money(holdings['new_cost'])
        if price <= 0 or prior_units * price != prior_value or new_units * price != new_cost: return None
        loans = evidence['loans']
        if not isinstance(loans, list) or not 2 <= len(loans) <= 100: return None
        weighted = []
        requirements = {}
        for loan in loans:
            if (not isinstance(loan, dict) or set(loan) != {'id', 'holder_ref', 'principal', 'stock_required', 'source_ref', 'source_version', 'as_of'}
                    or not all(_ref(loan[k]) for k in ('id', 'source_ref', 'source_version'))
                    or loan['holder_ref'] != evidence['holder_ref'] or _date(loan['as_of']) != event
                    or not isinstance(loan['stock_required'], bool) or loan['id'] in requirements): return None
            principal = _money(loan['principal'])
            if principal <= 0: return None
            requirements[loan['id']] = loan['stock_required']
            weighted.append((loan['id'], principal))
        cost = evidence['shared_cost']
        fields = {'kind', 'amount', 'holder_ref', 'source_ref', 'source_version', 'as_of', 'shares', 'paid_by', 'paid_to', 'one_time_loan_charge'}
        if (not isinstance(cost, dict) or set(cost) != fields or cost['kind'] not in ('stock', 'origination')
                or cost['holder_ref'] != evidence['holder_ref'] or _date(cost['as_of']) != event
                or not _ref(cost['source_ref']) or not _ref(cost['source_version'])): return None
        amount = _money(cost['amount'])
        if cost['kind'] == 'stock':
            if amount != new_cost or any(cost[k] is not None for k in ('paid_by', 'paid_to', 'one_time_loan_charge')): return None
            weighted = [(key, weight) for key, weight in weighted if requirements[key]]
        elif (cost['paid_by'] != 'holder' or cost['paid_to'] != 'lender'
                or cost['one_time_loan_charge'] is not True):
            return None
        if not weighted: return None
        expected = _shares(amount, sorted(weighted))
        shares = cost['shares']
        if not isinstance(shares, dict) or set(shares) != set(expected) or any(_money(shares[k]) != expected[k] for k in expected): return None
        return {'basis': 'institution_policy_cost_reconciliation', 'bundle_id': lock['bundle_id'], 'policy_rows': selected,
                'reconciliation': 'met', 'cost_kind': cost['kind'], 'prior_holdings': 'recorded',
                'holdings_and_sources': 'attested_not_independently_verified', 'allocation_convention': 'largest_remainder_then_loan_ref',
                'eir': 'not_calculated', 'legal_apr': 'not_calculated', 'stock_risk_disclosure': 'not_evaluated'}
    except (ValueError, TypeError, KeyError, ArithmeticError):
        return None


def reconcile_direct_cost(evidence):
    """Review one evidenced loan-specific cost in exact cents."""
    try:
        fields = {"event_date", "holder_ref", "loan_ref", "loan_holder_ref", "loan_as_of",
                  "loan_source_ref", "loan_source_version", "cost_holder_ref", "cost_loan_ref",
                  "cost_as_of", "cost_source_ref", "cost_source_version", "amount", "allocated_amount"}
        if not isinstance(evidence, dict) or set(evidence) != fields:
            return None
        event = _date(evidence["event_date"])
        refs = ("holder_ref", "loan_ref", "loan_holder_ref", "loan_source_ref", "loan_source_version",
                "cost_holder_ref", "cost_loan_ref", "cost_source_ref", "cost_source_version")
        if not all(_ref(evidence[k]) for k in refs):
            return None
        if (evidence["holder_ref"] != evidence["loan_holder_ref"] or evidence["holder_ref"] != evidence["cost_holder_ref"]
                or evidence["loan_ref"] != evidence["cost_loan_ref"]
                or _date(evidence["loan_as_of"]) != event or _date(evidence["cost_as_of"]) != event):
            return None
        amount, allocated = _money(evidence["amount"]), _money(evidence["allocated_amount"])
        selected = select_setting_with_continuity(ROOT, "lender.d22.direct_cost_allocation", event.isoformat())
        if not selected or selected["value"] != "direct per loan" or amount != allocated:
            return None
        return {"reconciliation": "met", "amount": evidence["amount"], "loan_ref": evidence["loan_ref"],
                "policy_row": selected["row"], "evidence": "attested_not_independently_verified"}
    except (ValueError, TypeError, KeyError, ArithmeticError):
        return None
