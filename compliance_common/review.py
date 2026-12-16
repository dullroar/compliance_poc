"""Internal, release-aware deterministic dispatch for a verified review request.

This module does not construct a response or select a reader role. A successful
call retains the native decision, including its own missing facts and pack IDs.
"""
from __future__ import annotations

from decimal import Decimal
import copy
import importlib
import os
import re

from . import regimes, review_wire
from .hpml_limit_receipt import extend_native_case
from .vmi_receipt import VMI_DOMAIN


class DispatchError(ValueError):
    """The internal dispatch cannot safely start."""


# These HPML numeric inputs are consumed without binary floating point.
_HPML_EXACT_FIELDS = frozenset({"/apr", "/apor", "/principal_obligation"})
_HPML_RESALE_PRICES = frozenset({
    "/second_appraisal/seller_acquisition_price",
    "/second_appraisal/consumer_agreement_price",
})


def _unproved_decimal(value, path=""):
    if isinstance(value, Decimal):
        if path in _HPML_RESALE_PRICES:
            return value.as_tuple().exponent < -2
        return path not in _HPML_EXACT_FIELDS
    if isinstance(value, dict):
        return any(_unproved_decimal(item, path + "/" + key.replace("~", "~0").replace("/", "~1"))
                   for key, item in value.items())
    if isinstance(value, list):
        return any(_unproved_decimal(item, path + "/" + str(index)) for index, item in enumerate(value))
    return False


def _hpml_wire_case(case, evidence):
    """Bridge separately evidenced fixed loan terms and table selector.

    The v1.1 wire uses the closed opaque table code ref-apor-fixed-N-year.
    It is read from APOR evidence, never inferred from the loan term.
    Adjustable products and incomplete or shared provenance stay unbridged.
    """
    paths = ("/amortization_type", "/apor_term_years", "/apor_reference/product")
    scoped = []
    for path in paths:
        found = [e for e in evidence if e.get("domain") == "hpml" and e.get("field") == path]
        if len(found) != 1:
            return case
        scoped.append(found[0])
    if scoped[2]["source_ref"] in {scoped[0]["source_ref"], scoped[1]["source_ref"]}:
        return case
    kind, years = case.get("amortization_type"), case.get("apor_term_years")
    reference = case.get("apor_reference") or {}
    if reference.get("source") != scoped[2]["source_ref"]:
        return case
    table_product = reference.get("product")
    match = re.fullmatch(r"ref-apor-fixed-([1-9]|[1-4][0-9]|50)-year", table_product or "")
    if kind != "fixed" or type(years) is not int or not 1 <= years <= 50 or not match:
        return case
    native = copy.deepcopy(case)
    native["pricing_product"] = {"amortization_type": kind, "term_years": years}
    native["apor_reference"]["product"] = "fixed " + match.group(1) + "-year"
    return native


def _uses_projected_apor(case, evidence):
    fields = {"/apor", "/apor_reference/table_date", "/apor_reference/product", "/apor_reference/source"}
    rows = [item for item in evidence if item["domain"] == "hpml" and item["field"] in fields]
    if not any(item["source_type"] == "derived" for item in rows):
        return False
    table = case["apor_reference"]
    if (
        {item["field"] for item in rows} != fields
        or any(item["source_type"] != "derived" or item["source_ref"] != table["source"] for item in rows)
        or len({item["source_version"] for item in rows}) != 1
        or not "2027-03-01" <= case["rate_set_date"] < "2027-04-01"
    ):
        raise DispatchError("synthetic APOR evidence does not match the March fixture")
    return True


# These routes are synthetic diagnostics only. Their legacy packs are not a
# representation that the law or lender settings are current in March 2027.
_MARCH_DIAGNOSTIC_ROUTES = frozenset({
    "elig", "terr", "llim", "brr", "cev", "hvcre", "trid", "atr", "ecoa",
    "hmda", "fcra", "esign", "respa", "fzd", "mla", "vmi",
})


def _has_decimal(value, *, domain="", path=""):
    if isinstance(value, Decimal):
        return not (domain == "hmda" and path in {"/apr", "/apor", "/reported_rate_spread"})
    if isinstance(value, dict):
        return any(_has_decimal(item, domain=domain, path=path + "/" + key.replace("~", "~0").replace("/", "~1"))
                   for key, item in value.items())
    if isinstance(value, list):
        return any(_has_decimal(item, domain=domain, path=path + "/" + str(index)) for index, item in enumerate(value))
    return False


def _march_diagnostic(domain, case, request, *, catalog=None):
    stages = ("decision", "booked") if domain in ("brr", "ecoa") else ("booked",)
    if request["stage"] not in stages or not "2027-03-01" <= request["as_of"][:10] < "2027-04-01":
        raise DispatchError("diagnostic outside booked March fixture")
    if _has_decimal(case, domain=domain):
        raise DispatchError("fractional path unproved")
    module = importlib.import_module("compliance_mcp." + domain)
    name = "evaluate_" + domain
    fixture_reader = getattr(module, name + "_march_fixture", None)
    decision = fixture_reader(case, request) if fixture_reader else getattr(module, name)(case)
    if (decision.get("evaluator", {}).get("name") != domain
            or decision.get("rule_pack", {}).get("id") != domain):
        raise DispatchError("native identity mismatch")
    rules = decision.get("rule_results")
    if not isinstance(rules, list) or not rules:
        raise DispatchError("native rules unavailable")
    if catalog is None:
        catalog = review_wire._catalog(review_wire.verify_release(review_wire.ROOT))
    outcomes = {"eligible", "not_eligible", "unable_to_determine", "review_required",
                "applies", "does_not_apply", "satisfied", "not_satisfied"}
    seen = set()
    for rule in rules:
        if (not isinstance(rule, dict) or not isinstance(rule.get("rule_id"), str)
                or rule["rule_id"] in seen or rule.get("outcome") not in outcomes
                or not isinstance(rule.get("basis"), str) or not rule["basis"]):
            raise DispatchError("malformed native rule")
        review_wire.catalog_rule(catalog, domain, rule["rule_id"])
        seen.add(rule["rule_id"])
    return decision


def dispatch(data, *, march_fixture=False):
    """Validate bounded wire bytes, then return ordered native results and holds.

    The one-shot caller must control the process environment. An active native
    trace hook blocks evaluation; this guard does not isolate concurrent changes
    to process globals by an unrelated caller.
    """
    request = review_wire.validate_request(review_wire.loads(data))
    # Native seal stringifies Decimal. Re-decode the validated canonical value so
    # equivalent numeric spellings cannot yield different native decision IDs.
    request = review_wire.loads(review_wire.canonical(request))
    try:
        registered = regimes.keys()
        if len(registered) != len(set(registered)) or set(registered) != set(review_wire.DOMAIN_KEYS) | {"auditor"}:
            raise DispatchError("native registry mismatch")
    except DispatchError:
        raise
    except Exception:
        raise DispatchError("native registry unavailable") from None

    # These are per-call values, never shared between requests or threads.
    diagnostic_lock = None
    diagnostic_catalog = None
    diagnostic_attempted = False

    def catalog_for_request():
        nonlocal diagnostic_lock, diagnostic_catalog, diagnostic_attempted
        if diagnostic_catalog is None:
            if diagnostic_attempted:
                raise DispatchError("diagnostic catalog unavailable")
            diagnostic_attempted = True
            lock = review_wire.verify_release(review_wire.ROOT)
            if lock["bundle_id"] != request["bundle_digest"] or lock["config_sha256"] != request["config_digest"]:
                raise DispatchError("release changed during dispatch")
            catalog = review_wire._catalog(lock)
            diagnostic_lock, diagnostic_catalog = lock, catalog
        return diagnostic_catalog

    results = []
    for entry in request["cases"]:
        domain = entry["domain"]
        if entry["state"] != "ready":
            results.append({"domain": domain, "state": entry["state"], "reason": entry["reason"]})
        elif domain == "ybs":
            if (request["version"] != "1.1" and request["version"] != "1.2"
                    and request["version"] != "1.3") or "supplement" not in entry:
                results.append({"domain": domain, "state": "missing_proof", "reason": "typed_ybs_evidence_unavailable"})
            elif _unproved_decimal(entry["case"]):
                results.append({"domain": domain, "state": "unavailable", "reason": "fractional_path_unproved"})
            elif os.environ.get("COMPLIANCE_RULE_TRACE"):
                results.append({"domain": domain, "state": "unavailable", "reason": "native_trace_active"})
            else:
                try:
                    from compliance_mcp.ybs.wire import evaluate_wire
                    result = evaluate_wire(entry["case"], entry["supplement"])
                    if result is None:
                        results.append({"domain": domain, "state": "missing_proof", "reason": "typed_ybs_policy_not_active"})
                    elif (result["bundle_id"] != request["bundle_digest"]
                          or result["decision"].get("current_policy", {}).get("bundle_id") != request["bundle_digest"]):
                        results.append({"domain": domain, "state": "unavailable", "reason": "native_release_mismatch"})
                    else:
                        results.append({"domain": domain, "state": "evaluated", "decision": result["decision"],
                                        "limitations": result["limitations"]})
                except Exception:
                    results.append({"domain": domain, "state": "unavailable", "reason": "native_evaluation_failed"})
        elif domain == VMI_DOMAIN and (request["version"] == "1.2" or request["version"] == "1.3"):
            try:
                from compliance_mcp.vmi.wire import dispatch_wire

                results.append(dispatch_wire(entry, request, march_fixture))
            except Exception:
                # A VMI transport or evaluator failure must not discard siblings.
                # Keep details out of the returned record and any audit input.
                results.append({"domain": domain, "state": "unavailable", "reason": "native_evaluation_failed"})
        elif domain in _MARCH_DIAGNOSTIC_ROUTES and march_fixture:
            if os.environ.get("COMPLIANCE_RULE_TRACE"):
                results.append({"domain": domain, "state": "unavailable", "reason": "native_trace_active"})
            elif _has_decimal(entry["case"], domain=domain):
                results.append({"domain": domain, "state": "unavailable", "reason": "fractional_path_unproved"})
            else:
                try:
                    decision = _march_diagnostic(domain, entry["case"], request, catalog=catalog_for_request())
                    results.append({"domain": domain, "state": "evaluated", "decision": decision,
                                    "limitations": ["synthetic_march_legacy_pack_diagnostic"]})
                except Exception:
                    results.append({"domain": domain, "state": "unavailable", "reason": "native_evaluation_failed"})
        elif domain != "hpml":
            results.append({"domain": domain, "state": "unavailable", "reason": "current_route_unproved"})
        elif _unproved_decimal(entry["case"]):
            results.append({"domain": domain, "state": "unavailable", "reason": "fractional_path_unproved"})
        elif os.environ.get("COMPLIANCE_RULE_TRACE"):
            results.append({"domain": domain, "state": "unavailable", "reason": "native_trace_active"})
        else:
            try:
                from compliance_mcp.hpml.rules import evaluate_hpml_current, evaluate_hpml_march_fixture
                case = extend_native_case(_hpml_wire_case(entry["case"], request["evidence"]), entry)
                synthetic = _uses_projected_apor(case, request["evidence"])
                if synthetic and (not march_fixture or request["stage"] != "booked"):
                    raise DispatchError("synthetic APOR requires the booked March fixture")
                decision = evaluate_hpml_march_fixture(case) if synthetic else evaluate_hpml_current(case)
                markers = [fact.get("value") for fact in decision["facts_used"]
                           if fact.get("field") == "foundation_bundle_id"]
                if markers != [request["bundle_digest"]]:
                    results.append({"domain": domain, "state": "unavailable", "reason": "native_release_mismatch"})
                else:
                    results.append({"domain": domain, "state": "evaluated", "decision": decision})
            except Exception:
                results.append({"domain": domain, "state": "unavailable", "reason": "native_evaluation_failed"})
    try:
        final_lock = review_wire.verify_release(review_wire.ROOT)
        if (final_lock["bundle_id"] != request["bundle_digest"]
                or final_lock["config_sha256"] != request["config_digest"]
                or (diagnostic_lock is not None and final_lock != diagnostic_lock)):
            raise DispatchError("release changed during dispatch")
    except DispatchError:
        raise
    except Exception:
        raise DispatchError("release changed during dispatch") from None
    return {"bundle_digest": request["bundle_digest"], "config_digest": request["config_digest"],
            "input_digest": request["input_digest"], "domains": results}


def prepare_auditor_inputs(request, dispatched):
    """Prepare assembled siblings and sanitized per-domain failure records.

    The caller owns request validation and dispatch in one operation. The audit
    adapter treats dictionaries without domain_determination as failed agents;
    these records also preserve the bounded reason for the joining caller.
    """
    from agent_prompts import AGENTS
    from compliance_common.assemble import assemble
    from compliance_common.narrative import deterministic_narrative
    from compliance_mcp.auditor.adapter import tool_arguments

    if any(request.get(key) != dispatched.get(key) for key in ('bundle_digest', 'config_digest', 'input_digest')):
        raise DispatchError('auditor dispatch identity mismatch')
    entries, items = request.get('cases'), dispatched.get('domains')
    if (not isinstance(entries, list) or not isinstance(items, list)
            or [entry.get('domain') for entry in entries] != list(review_wire.DOMAIN_KEYS)
            or [item.get('domain') for item in items] != list(review_wire.DOMAIN_KEYS)):
        raise DispatchError('auditor dispatch directory mismatch')
    safe_reasons = {'native_evaluation_failed', 'native_trace_active', 'native_release_mismatch',
                    'fractional_path_unproved', 'current_route_unproved', 'typed_ybs_evidence_unavailable',
                    'typed_ybs_policy_not_active', 'not_recorded', 'restricted', 'stale', 'ambiguous',
                    'unsupported', 'not_built', 'pending_event', 'different_scope'}
    results, loan, dispositions = {}, {'case_information': {'review_date': request['as_of'][:10]}}, []
    for entry, item in zip(entries, items):
        domain = entry['domain']
        if item.get('state') != 'evaluated' or entry.get('state') != 'ready':
            reason = item.get('reason')
            reason = reason if reason in safe_reasons else 'unsupported'
            if reason == 'native_evaluation_failed' and entry.get('state') == 'ready':
                results[domain] = {'state': 'unavailable', 'reason': reason}
            dispositions.append({'domain': domain, 'state': 'unavailable', 'reason': reason})
            continue
        try:
            decision = item['decision']
            if decision.get('evaluator', {}).get('name') != domain:
                raise ValueError('native identity mismatch')
            adapter = importlib.import_module('compliance_mcp.' + domain + '.adapter')
            narrative = deterministic_narrative(decision, domain)
            results[domain] = assemble(AGENTS[domain], decision, {'narrative': narrative},
                                       adapter.extras(decision), case=entry['case'],
                                       narrative_source='deterministic')
            loan[domain + '_case'] = entry['case']
            dispositions.append({'domain': domain, 'state': 'evaluated'})
        except Exception:
            results[domain] = {'state': 'unavailable', 'reason': 'assembly_failed'}
            dispositions.append({'domain': domain, 'state': 'unavailable', 'reason': 'assembly_failed'})
    successful = {item['domain'] for item in dispositions if item['state'] == 'evaluated'}
    loan['evidence'] = [item for item in request['evidence'] if item['domain'] in successful]
    arguments, _ = tool_arguments({'loan_data': loan, 'agent_results': results})
    if arguments is None:
        raise DispatchError('auditor inputs unavailable')
    arguments['case']['expected_agents'] = [item['domain'] for item in dispositions if item['state'] != 'evaluated']
    return {'arguments': arguments, 'dispositions': dispositions}
