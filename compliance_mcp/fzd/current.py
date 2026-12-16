"""Select the released small-loan flood exception without changing legacy replay."""
from datetime import date
from decimal import Decimal, InvalidOperation, localcontext
import json
import re
from pathlib import Path

from compliance_common.pack import EvaluatorValidationError, as_date, validate_instance
from compliance_common.suite_data import verify_release
from compliance_common.rdd_continuity import select_setting_with_continuity

ROOT = Path(__file__).resolve().parents[2]


def _release():
    lock = verify_release(ROOT)
    data = json.loads((ROOT / "suite_data/config/lending.json").read_bytes())
    settings = {item["key"]: item for item in data["settings"]}
    if len(settings) != len(data["settings"]):
        raise EvaluatorValidationError("duplicate setting")
    return lock, settings


def _row(settings, key, when):
    setting = settings[key]
    if setting.get("selector") != "origination_date" or setting.get("operator") != "le":
        raise EvaluatorValidationError(f"unsupported setting {key}")
    rows = [r for r in setting["rows"] if r["start"] <= when.isoformat() and
            (r["end"] == "ongoing" or when.isoformat() < r["end"])]
    if len(rows) > 1:
        raise EvaluatorValidationError(f"ambiguous setting {key}")
    if rows and rows[0]["status"] == "known":
        return rows[0]
    selected = select_setting_with_continuity(ROOT, key, when.isoformat())
    if selected and selected['source'] == 'continuity':
        return {**selected['row'], 'id': selected['row']['row_id'], 'provenance': selected['row']}
    return None


def evaluate_small_loan_exception(origination_date, original_principal, original_term_months):
    """Assess only 614.4932(b); absent or unsupported facts never establish an exemption.

    The date is the actual origination date, not an increase, extension or
    renewal date. Dollar values are decimal strings. This result is a local
    evidence check, not a complete flood decision or a transport endpoint.
    """
    lock, settings = _release()
    result = {"outcome": "unable_to_determine", "bundle_id": lock["bundle_id"],
              "source": "ecfr-12-cfr-614-4932-2026-12-10", "rows": [], "reason": ""}
    if origination_date is None:
        result["reason"] = "Original loan date is not recorded."
        return result
    when = as_date(origination_date, "origination_date")
    amount_row = _row(settings, "fzd.small_loan.original_principal", when)
    term_row = _row(settings, "fzd.small_loan.original_term", when)
    if amount_row is None or term_row is None:
        result["reason"] = "No verified exception values apply on the original loan date."
        return result
    result["rows"] = [amount_row["id"], term_row["id"]]
    result["provenance"] = [amount_row.get("provenance", amount_row), term_row.get("provenance", term_row)]
    if original_principal is None or original_term_months is None:
        result["reason"] = "Original principal or original term is not recorded."
        return result
    if not isinstance(original_principal, str) or type(original_term_months) is not int or original_term_months <= 0:
        raise EvaluatorValidationError("invalid original principal or term")
    try:
        amount, limit = Decimal(original_principal), Decimal(amount_row["value"])
        years = Decimal(term_row["value"])
    except InvalidOperation as exc:
        raise EvaluatorValidationError("invalid decimal amount") from exc
    if not amount.is_finite() or not limit.is_finite() or not years.is_finite() or min(amount, limit, years) < 0:
        raise EvaluatorValidationError("invalid amount or limit")
    qualified = amount <= limit and Decimal(original_term_months) <= years * 12
    result["outcome"] = "applies" if qualified else "does_not_apply"
    result["reason"] = "Both original principal and original term are within the selected limits." if qualified else "At least one original-loan limit is exceeded."
    return result


def evaluate_current_evidence(event_date, completion_date, evidence, *, seller_notice_date=None):
    """Review D11/D12 evidence independently of the native legal decision."""
    lock, settings = _release()
    result = {"outcome": "review_required", "bundle_id": lock["bundle_id"], "policy_rows": {}, "issues": []}
    if event_date is None or completion_date is None:
        result["issues"].append("Event or completion date is missing.")
        return result
    event = as_date(event_date, "event_date")
    completion = as_date(completion_date, "completion_date")
    policies = {
        "lender.d11.shorter_review": "document review for shorter period",
        "lender.d11.outside_servicer_notice": "same day as borrower notice if known otherwise immediately on identification",
        "lender.d11.other_notice_comparison": "compare other similar notices",
        "lender.d11.model_content_review": "applicable model and transaction-specific content; distinguish self servicing",
        "lender.d12.fresh_determination": "fresh per supported origination",
        "lender.d12.building_contents_allocations": "separate documented building and pledged contents",
        "lender.d12.disputed_policy_review": "qualified reviewer for disputed private or mutual aid policy",
        "lender.d12.mandatory_acceptance": "preserve mandatory acceptance rights",
    }
    d12_setting = settings['lender.d12.fresh_determination']
    d12_rows = [r for r in d12_setting['rows'] if r.get('status') == 'known']
    d12_before = len(d12_rows) == 1 and event.isoformat() < d12_rows[0]['start']
    for key, expected in policies.items():
        if d12_before and key.startswith('lender.d12.'):
            continue
        setting = settings[key]
        if setting.get("selector") != "event_date":
            raise EvaluatorValidationError(f"invalid selector for {key}")
        rows = [r for r in setting["rows"] if r["start"] <= event.isoformat() and
                (r["end"] == "ongoing" or event.isoformat() < r["end"])]
        if len(rows) > 1:
            raise EvaluatorValidationError(f"ambiguous setting {key}")
        if not rows or rows[0]["status"] != "known":
            result["issues"].append(f"No effective policy row for {key}.")
        elif rows[0]["value"] != expected:
            raise EvaluatorValidationError(f"unsupported policy {key}")
        else:
            result["policy_rows"][key] = rows[0]["id"]
    lead = settings["policy.native.flood_notice_lead_days"]
    if lead.get("selector") != "consummation_date":
        raise EvaluatorValidationError("invalid notice target selector")
    rows = [r for r in lead["rows"] if r["start"] <= completion.isoformat() and
            (r["end"] == "ongoing" or completion.isoformat() < r["end"])]
    if len(rows) != 1 or rows[0]["status"] != "known":
        result["issues"].append("No effective notice target.")
    else:
        target = int(rows[0]["value"])
        if target < 0:
            raise EvaluatorValidationError("invalid notice target")
        result["policy_rows"]["policy.native.flood_notice_lead_days"] = rows[0]["id"]
    if result["issues"]:
        return result
    if not isinstance(evidence, dict):
        raise EvaluatorValidationError("flood evidence must be an object")
    borrower = as_date(evidence["borrower_notice_date"], "borrower_notice_date") if evidence.get("borrower_notice_date") else seller_notice_date
    if borrower is None:
        result["issues"].append("Borrower notice date is missing.")
    else:
        days = (completion - borrower).days
        if days < 0:
            result["issues"].append("Borrower notice is after completion.")
        elif days < target:
            result["issues"].append("Shorter notice requires documented review of reasonable time.")
    if evidence.get("transaction_content_reviewed") is not True or not evidence.get("model_form_id"):
        result["issues"].append("Applicable form and transaction-specific content review are missing.")
    similar = evidence.get("similar_notice_dates")
    if evidence.get("similar_notice_search_completed") is not True or not isinstance(similar, list):
        result["issues"].append("Comparable notice search is missing.")
    elif borrower is not None and any(as_date(d, "similar notice") < borrower for d in similar):
        result["issues"].append("An earlier similar notice requires review.")
    servicing = evidence.get("servicing")
    if servicing not in ("self", "outside"):
        result["issues"].append("Servicer identity is not established.")
    elif servicing == "outside":
        identified = as_date(evidence["servicer_identified_date"], "servicer_identified_date") if evidence.get("servicer_identified_date") else None
        sent = as_date(evidence["servicer_notice_date"], "servicer_notice_date") if evidence.get("servicer_notice_date") else None
        if identified is None or sent is None or borrower is None:
            result["issues"].append("Outside servicer notice dates are missing.")
        elif sent < identified or sent > (borrower if identified <= borrower else identified):
            result["issues"].append("Outside servicer notice missed its policy target.")
        elif identified > borrower and evidence.get("immediate_notice_reviewed") is not True:
            result["issues"].append("Immediate notice after identification needs review.")
    order = as_date(evidence["determination_order_date"], "determination_order_date") if evidence.get("determination_order_date") else None
    determination = as_date(evidence["determination_date"], "determination_date") if evidence.get("determination_date") else None
    if (not evidence.get("origination_id") or evidence.get("determination_origination_id") != evidence.get("origination_id")
            or not evidence.get("determination_order_id") or not evidence.get("determination_document_id")
            or order is None or determination is None or not order <= determination <= completion):
        result["issues"].append("Fresh determination and origination linkage are not established.")
    properties = evidence.get("properties")
    if evidence.get("property_inventory_complete") is not True or not isinstance(properties, list) or not properties:
        result["issues"].append("Complete property and pledged-contents inventory is missing.")
    else:
        ids = set()
        for item in properties:
            if (not isinstance(item, dict) or item.get("kind") not in ("building", "contents")
                    or not isinstance(item.get("property_id"), str) or not item["property_id"]
                    or item["property_id"] in ids or type(item.get("pledged")) is not bool):
                raise EvaluatorValidationError("invalid property inventory")
            ids.add(item["property_id"])
            if item["pledged"]:
                if not item.get("allocation_document_id") or not isinstance(item.get("allocation_amount"), str):
                    result["issues"].append(f"Allocation is missing for {item['property_id']}.")
                else:
                    try:
                        allocation = Decimal(item["allocation_amount"])
                    except InvalidOperation as exc:
                        raise EvaluatorValidationError("invalid property allocation") from exc
                    if not allocation.is_finite() or allocation <= 0:
                        result["issues"].append(f"Positive coverage is not established for {item['property_id']}.")
    policy_type = evidence.get("policy_type")
    if policy_type not in ("nfip", "private_compliant", "private_discretionary", "mutual_aid"):
        result["issues"].append("Policy type is not established.")
    if policy_type == "private_compliant" and evidence.get("mandatory_acceptance_preserved") is not True:
        result["issues"].append("Mandatory private-policy acceptance is not established.")
    if policy_type in ("private_discretionary", "mutual_aid"):
        if type(evidence.get("acceptance_disputed")) is not bool:
            result["issues"].append("Whether policy acceptance is disputed is not recorded.")
        elif evidence["acceptance_disputed"] and (not evidence.get("reviewer_id") or evidence.get("reviewer_qualified") is not True):
            result["issues"].append("A qualified reviewer for the disputed policy is not established.")
    if not result["issues"]:
        result["outcome"] = "supported"
    return result


def review_seller_assurance(case, evidence, completion_date, as_of_date):
    """Check a linked seller/lessor assurance without inferring a sale or lease."""
    from .rules import _pack
    lock, _ = _release()
    pack = _pack()  # Verify the native source alias and digest, including 614.4955.
    validate_instance(case, pack.input_schema, "canonical FZD input")
    result = {"outcome": "review_required", "bundle_id": lock["bundle_id"],
              "source": "ecfr-12-cfr-614-4955-2026-10-07",
              "legal_scope": "current effective window not established", "issues": []}
    assurance = (case.get("notice") or {}).get("seller_assurance") or {}
    if not assurance:
        result["outcome"] = "not_relied_on"
        return result
    if evidence is None:
        result["issues"].append("Sale or lease and assurance linkage evidence are missing.")
        return result
    if not isinstance(evidence, dict):
        raise EvaluatorValidationError("seller assurance evidence must be an object")
    kind = evidence.get("transaction_kind")
    if kind == "other":
        result["outcome"] = "does_not_replace"
        result["issues"].append("The recorded transaction is not a sale or lease.")
        return result
    if kind not in ("sale", "lease"):
        result["issues"].append("Sale or lease is not established.")
        return result
    if (not isinstance(evidence.get("transaction_id"), str) or not evidence.get("transaction_id")
            or evidence.get("transaction_id") != evidence.get("assurance_transaction_id")
            or not isinstance(evidence.get("assurance_document_id"), str) or not evidence.get("assurance_document_id")
            or evidence.get("written") is not True
            or assurance.get("retained") is not True
            or evidence.get("provider_role") != ("seller" if kind == "sale" else "lessor")):
        result["issues"].append("A matching retained written assurance from the seller or lessor is not established.")
    fields = ("transaction_open_date", "assurance_date", "notice_date")
    if completion_date is None or as_of_date is None or any(not evidence.get(field) for field in fields) or not assurance.get("provided_date"):
        result["issues"].append("Dated notice and transaction evidence are incomplete.")
        return result
    opened = as_date(evidence["transaction_open_date"], "transaction_open_date")
    provided = as_date(evidence["notice_date"], "notice_date")
    signed = as_date(evidence["assurance_date"], "assurance_date")
    completion = as_date(completion_date, "completion_date")
    observed = as_date(as_of_date, "as_of_date")
    native_notice = as_date(assurance["provided_date"], "seller assurance provided_date")
    if (opened > completion or provided != native_notice or not opened <= provided <= completion
            or not opened <= signed <= observed or provided > observed):
        result["issues"].append("The assurance or notice is stale, future-dated or inconsistent with this transaction.")
    if not result["issues"]:
        result["outcome"] = "documented_for_review"
        result["notice_date"] = provided.isoformat()
        result["transaction_id"] = evidence["transaction_id"]
        result["assurance_document_id"] = evidence["assurance_document_id"]
    return result


def review_force_placement_current(case, native):
    """Apply the dated notice period without changing the historical replay."""
    from .rules import _monitoring
    monitoring = case.get("monitoring") or {}
    day = monitoring.get("borrower_notified_date")
    insurance = next((r["outcome"] for r in native["rule_results"]
                      if r["rule_id"] == "FZD-INSURANCE"), None)
    if insurance in (None, "unable_to_determine", "review_required"):
        return {"outcome": "review_required", "reason": "insurance applicability unresolved"}
    if insurance == "does_not_apply" or not monitoring.get("lapse_or_shortfall_detected"):
        rules = []
        _monitoring(case, {}, insurance, rules, [])
        return rules[0]
    if not day:
        return {"outcome": "unable_to_determine", "reason": "notification date missing"}
    selection = select_setting_with_continuity(ROOT, "fzd.force_placement.notice_period", day)
    if selection is None:
        return {"outcome": "unable_to_determine", "reason": "no effective notice period"}
    value = selection["value"]
    if not isinstance(value, str) or not value.isdigit():
        raise EvaluatorValidationError("invalid force-placement period")
    rules = []
    _monitoring(case, {"force_placement_days": int(value)}, insurance, rules, [])
    return {**rules[0], "provenance": selection["row"]}


def review_native_notice_current(case, native, recorded_date):
    """Review the native notice reference separately from the lender policy."""
    from .rules import _notice
    native_notice = next((r for r in native["rule_results"] if r["rule_id"] == "FZD-NOTICE"), None)
    if native_notice is None:
        return {"outcome": "review_required", "reason": "notice applicability unresolved"}
    if not recorded_date or not case.get("transaction_date"):
        return {"outcome": "review_required", "reason": "recorded or transaction date missing"}
    selected = select_setting_with_continuity(ROOT, "reference.fzd.native_notice_lead_days", recorded_date)
    if selected is None:
        return {"outcome": "review_required", "reason": "no effective native notice reference"}
    value = selected["value"]
    if not isinstance(value, str) or not value.isdigit():
        raise EvaluatorValidationError("invalid native notice lead days")
    rules = []
    _notice(case, as_date(case["transaction_date"], "transaction_date"),
            {"notice_days_before_transaction": int(value)}, rules, [])
    return {**rules[0], "provenance": selected["row"]}


def review_nfip_maximum_current(event_date, evidence):
    """Select a table maximum only when its classification is recorded."""
    result = {"outcome": "review_required", "reason": "property class and coverage kind required"}
    if not event_date or not isinstance(evidence, dict):
        return result
    selected = select_setting_with_continuity(ROOT, "fzd.nfip.regular_program_maxima", event_date)
    if selected is None:
        return {"outcome": "review_required", "reason": "no effective NFIP table"}
    property_class = evidence.get("property_class")
    coverage_kind = evidence.get("coverage_kind")
    table = selected["value"]
    if not isinstance(table, list) or not table:
        return {"outcome": "review_required", "reason": "malformed NFIP table"}
    try:
        identities = set()
        for entry in table:
            if not isinstance(entry, dict) or not isinstance(entry.get("property"), str) or not isinstance(entry.get("coverage"), str):
                raise ValueError("invalid classification")
            identity = (entry["property"], entry["coverage"])
            fields = set(entry) - {"property", "coverage"}
            if identity in identities or fields not in ({"maximum_usd"}, {"maximum_usd_per_unit"}):
                raise ValueError("invalid table row")
            identities.add(identity)
            raw = entry[next(iter(fields))]
            if not isinstance(raw, str):
                raise ValueError("invalid maximum")
            number = Decimal(raw)
            if not number.is_finite() or number <= 0:
                raise ValueError("invalid maximum")
    except (InvalidOperation, ValueError, TypeError):
        return {"outcome": "review_required", "reason": "malformed NFIP table"}
    rows = [r for r in table if r.get("property") == property_class and r.get("coverage") == coverage_kind]
    if len(rows) != 1:
        return result
    row = rows[0]
    try:
        fields = {name for name in ("maximum_usd", "maximum_usd_per_unit") if name in row}
        if len(fields) != 1:
            raise ValueError("invalid maximum")
        field = fields.pop()
        raw = row[field]
        if not isinstance(raw, str):
            raise ValueError("invalid maximum")
        maximum = Decimal(raw)
        if not maximum.is_finite() or maximum <= 0:
            raise ValueError("invalid maximum")
        if field == "maximum_usd_per_unit":
            units = evidence.get("unit_count")
            if type(units) is not int or units <= 0:
                return {"outcome": "review_required", "reason": "positive unit count required"}
            maximum *= units
    except (InvalidOperation, ValueError, TypeError):
        return {"outcome": "review_required", "reason": "malformed NFIP maximum"}
    return {"outcome": "selected", "maximum_usd": str(maximum), "provenance": selected["row"]}


def review_escrow_current(event_date, evidence):
    """Review the dated scope and asset screen; other exceptions remain open."""
    hold = {"outcome": "review_required", "reason": "escrow evidence incomplete"}
    if not event_date or not isinstance(evidence, dict):
        return hold
    applicability = select_setting_with_continuity(ROOT, "fzd.flood_escrow.applicability", event_date)
    assets = select_setting_with_continuity(ROOT, "fzd.flood_escrow.small_institution_assets", event_date)
    if applicability is None or assets is None:
        return {"outcome": "review_required", "reason": "no effective escrow setting"}
    scope = applicability["value"]
    if not isinstance(scope, dict) or scope.get("activities") != "made, increased, extended or renewed" or scope.get("collateral") != "residential improved real estate or mobile home" or scope.get("exceptions") != "paragraphs (a)(2) and (c)":
        return {"outcome": "review_required", "reason": "unsupported escrow scope"}
    cutoff = as_date(scope["activity_on_or_after"], "activity_on_or_after")
    activity = evidence.get("activity")
    residential = evidence.get("residential_or_mobile")
    if activity not in ("made", "increased", "extended", "renewed") or type(residential) is not bool:
        return hold
    if as_date(event_date, "event_date") < cutoff or not residential:
        return {"outcome": "outside_scope", "provenance": applicability["row"]}
    values = evidence.get("prior_year_end_assets")
    year = as_date(event_date, "event_date").year
    years = {str(year - 1), str(year - 2)}
    if not isinstance(values, dict) or set(values) != years or any(not isinstance(v, str) for v in values.values()):
        return hold
    try:
        amounts = [Decimal(v) for v in values.values()]
        limit = Decimal(assets["value"])
        if any(not v.is_finite() or v < 0 for v in amounts + [limit]):
            return hold
    except (InvalidOperation, TypeError):
        return hold
    return {"outcome": "review_required", "asset_test_met": any(v < limit for v in amounts),
            "reason": "other escrow exception and coverage conditions require review",
            "provenance": [applicability["row"], assets["row"]]}


def review_fzd_current(case, evidence, origination_date=None, original_term_months=None, completion_date=None,
                       seller_assurance_evidence=None, as_of_date=None, *, recorded_date=None,
                       coverage_amount_evidence=None):
    """Keep the native findings and the current legal and policy holds together."""
    from .rules import evaluate_fzd
    if recorded_date is not None and as_of_date is not None and as_date(recorded_date, "recorded_date") > as_date(as_of_date, "as_of_date"):
        raise EvaluatorValidationError("recorded date follows review cutoff")
    native = evaluate_fzd(case)
    principal = case.get("original_principal_balance")
    exception = evaluate_small_loan_exception(origination_date, str(principal) if principal is not None else None, original_term_months)
    seller = review_seller_assurance(case, seller_assurance_evidence, completion_date, as_of_date)
    seller_date = as_date(seller["notice_date"], "seller notice") if seller["outcome"] == "documented_for_review" else None
    event_date = case.get("transaction_date")
    policy = evaluate_current_evidence(event_date, completion_date, evidence, seller_notice_date=seller_date)
    coverage = select_setting_with_continuity(ROOT, 'fzd.coverage_minimum', event_date) if event_date else None
    applicability = next((r for r in native['rule_results'] if r['rule_id'] == 'FZD-APPLICABILITY'), None)
    legal_coverage = {'outcome': applicability['outcome'] if coverage and applicability else 'review',
                      'provenance': coverage['row'] if coverage else None}
    allocation = review_flood_allocation(evidence.get('allocated_loan_principal'), evidence.get('coverage_buildings'), allocation_mode=evidence.get('allocation_mode')) if isinstance(evidence, dict) else {'outcome': 'review', 'reason': 'evidence_gap'}
    profile_selection = select_setting_with_continuity(ROOT, 'policy.native.flood_escrow_lender_profile', event_date) if event_date else None
    profile_review = {'outcome': 'review', 'reason': 'evidence_gap'}
    if profile_selection:
        try:
            profile = json.loads(profile_selection['value'])
            if isinstance(profile, dict) and profile.get('claim') is False and profile.get('small_lender_escrow_exempt') is False:
                profile_review = {'outcome': 'not_small_lender_exempt', 'provenance': profile_selection['row']}
        except (TypeError, ValueError):
            pass
    d12 = 'review'
    if event_date:
        _, settings = _release()
        rows = [r for r in settings['lender.d12.fresh_determination']['rows'] if r.get('status') == 'known']
        if len(rows) == 1 and rows[0].get('value') == 'fresh per supported origination':
            d12 = 'not_yet_effective' if event_date < rows[0]['start'] else 'applies' if rows[0]['end'] == 'ongoing' or event_date < rows[0]['end'] else 'review'
    result = {"outcome": "review_required", "historical_native_decision": native,
            "exception_review": exception, "policy_review": policy, "seller_assurance_review": seller,
            "force_placement_review": review_force_placement_current(case, native),
            "native_notice_review": review_native_notice_current(case, native, recorded_date),
            "nfip_maximum_review": review_nfip_maximum_current(event_date, evidence.get("nfip_classification") if isinstance(evidence, dict) else None),
            "escrow_current_review": review_escrow_current(event_date, evidence.get("escrow_classification") if isinstance(evidence, dict) else None),
            "legal_coverage": legal_coverage, "d12": d12, "allocation_review": allocation, "escrow_profile_review": profile_review,
            "limitations": ["Current coverage authority and local evidence must be resolved before a complete flood decision."]}
    # The optional record is independent; a matching date is not an identity join.
    if coverage_amount_evidence is not None:
        recorded_day = coverage_amount_evidence.get('event_date') if isinstance(coverage_amount_evidence, dict) else None
        try:
            conflict = (event_date is not None and recorded_day is not None
                        and as_date(event_date, 'transaction_date') != as_date(recorded_day, 'event_date'))
        except (TypeError, ValueError):
            conflict = True
        if conflict:
            result['coverage_amount_review'] = {'comparison': 'review', 'reason': 'case_date_conflict',
                                                'legal_coverage': 'not_evaluated', 'premium': 'not_evaluated'}
        else:
            result['coverage_amount_review'] = review_single_building_coverage(coverage_amount_evidence)
    return result


def review_flood_allocation(principal, properties, *, allocation_mode=None):
    """Check recorded allocations and each SFHA building's coverage in cents."""
    result = {'outcome': 'review', 'reason': 'evidence_gap'}
    def money(value):
        if not isinstance(value, str):
            return None
        try:
            amount = Decimal(value)
            if not amount.is_finite() or amount < 0 or amount != amount.quantize(Decimal('.01')):
                return None
            return amount
        except InvalidOperation:
            return None
    principal = money(principal)
    if principal is None or allocation_mode not in ('allocated', 'unallocated') or not isinstance(properties, list) or not properties:
        return result
    seen, allocated, findings = set(), Decimal('0'), []
    for item in properties:
        if not isinstance(item, dict) or not isinstance(item.get('id'), str) or not item['id'] or item['id'] in seen or type(item.get('sfha')) is not bool:
            return result
        seen.add(item['id'])
        if allocation_mode == 'unallocated':
            if 'allocated_principal' in item:
                return result
            allocation = principal
        else:
            allocation = money(item.get('allocated_principal'))
            if allocation is None:
                return result
            allocated += allocation
        if item['sfha']:
            amounts = [money(item.get(field)) for field in ('insured_value', 'nfip_maximum', 'coverage')]
            if any(value is None for value in amounts):
                return result
            insured, maximum, coverage = amounts
            required = min(allocation, insured, maximum)
            findings.append({'id': item['id'], 'required': str(required), 'outcome': 'met' if coverage >= required else 'shortfall'})
    if allocation_mode == 'allocated' and allocated != principal:
        return {'outcome': 'review', 'reason': 'allocation_not_reconciled'}
    return {'outcome': 'shortfall' if any(f['outcome'] == 'shortfall' for f in findings) else 'met', 'buildings': findings}

def review_single_building_coverage(evidence):
    """Compare attested single-building amounts, without deciding legal coverage."""
    from .current_notice import _ref
    hold = {'comparison': 'review', 'legal_coverage': 'not_evaluated', 'premium': 'not_evaluated'}
    try:
        if not isinstance(evidence, dict):
            return hold
        event = as_date(evidence['event_date'], 'event_date').isoformat()
        prop, portfolio, insurance = (evidence[key] for key in ('property', 'portfolio', 'insurance'))
        if not all(isinstance(item, dict) for item in (prop, portfolio, insurance)):
            return hold
        property_ref = prop.get('property_ref')
        if (not _ref(property_ref) or not _ref(prop.get('classification_source_ref'))
                or prop.get('classification_verified') is not True or prop.get('classification_date') != event
                or prop.get('structure') not in ('building', 'mobile_home') or prop.get('sfha') is not True
                or prop.get('flood_insurance_available') is not True or prop.get('condition_verified') is not True
                or prop.get('coverage_kind') != 'building'):
            return hold
        if (portfolio.get('property_ref') != property_ref or not _ref(portfolio.get('source_ref'))
                or portfolio.get('verified') is not True or portfolio.get('as_of') != event
                or portfolio.get('inventory_complete') is not True or portfolio.get('property_count') != 1
                or type(portfolio.get('property_count')) is not int or portfolio.get('other_property_excluded') is not True
                or portfolio.get('contents_excluded') is not True):
            return hold
        if (insurance.get('property_ref') != property_ref or not _ref(insurance.get('source_ref'))
                or insurance.get('verified') is not True or insurance.get('as_of') != event
                or insurance.get('effective_verified') is not True
                or not as_date(insurance['effective_start'], 'effective_start') <= as_date(event, 'event_date')
                < as_date(insurance['effective_end_exclusive'], 'effective_end_exclusive')
                or insurance.get('maximum_available_verified') is not True):
            return hold
        def amount(value):
            if not isinstance(value, str) or not re.fullmatch(r'(?:0|[1-9][0-9]*)(?:\.[0-9]{1,2})?', value):
                raise ValueError('invalid canonical amount')
            number = Decimal(value)
            return number
        principal = amount(portfolio.get('outstanding_principal'))
        available = amount(insurance.get('maximum_available'))
        coverage = amount(insurance.get('coverage'))
        if available <= 0:
            return hold
        selected = select_setting_with_continuity(ROOT, 'fzd.coverage_minimum', event)
        expected = {'amount': 'lesser of outstanding principal and maximum available NFIP coverage for the particular property',
                    'condition': 'covered building or mobile home in a special flood hazard area where flood insurance is available'}
        if (not isinstance(selected, dict) or selected.get('value') != expected
                or not isinstance(selected.get('row'), dict) or selected['row'].get('value') != expected):
            return hold
        if selected.get('source') == 'foundation':
            setting = selected.get('setting')
            if (not isinstance(setting, dict) or setting.get('key') != 'fzd.coverage_minimum'
                    or setting.get('kind') != 'law' or setting.get('scope') != 'fca_flood_coverage'
                    or setting.get('selector') != 'event_date' or setting.get('type') != 'object'
                    or setting.get('unit') != 'none' or 'compliance' not in setting.get('consumers', [])
                    or setting.get('reference') != 'ecfr-12-cfr-614-4930-2026-10-07'):
                return hold
        elif (selected.get('source') != 'continuity' or selected['row'].get('key') != 'fzd.coverage_minimum'
              or selected['row'].get('authority_class') != 'regulatory_continuity'
              or selected['row'].get('citation') != '12 CFR 614.4930'):
            return hold
        # The existing NFIP reader may multiply a per-unit value; avoid ambient precision.
        with localcontext() as context:
            context.prec = max(28, len(str(prop.get('unit_count', ''))) + 32)
            nfip = review_nfip_maximum_current(event, {'property_class': prop.get('property_class'),
                                                        'coverage_kind': prop['coverage_kind'],
                                                        'unit_count': prop.get('unit_count')})
        if nfip.get('outcome') != 'selected' or available > Decimal(nfip['maximum_usd']):
            return hold
        required = min(principal, available)
        return {'comparison': 'met' if coverage >= required else 'shortfall', 'required_amount': format(required, '.2f'),
                'definition': selected, 'nfip': nfip, 'evidence': 'attested_not_independently_verified',
                'scope': 'single_building_only', 'legal_coverage': 'not_evaluated', 'premium': 'not_evaluated'}
    except (KeyError, TypeError, ValueError, ArithmeticError):
        return hold
