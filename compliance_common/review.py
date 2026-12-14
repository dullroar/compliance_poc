"""Internal, release-aware deterministic dispatch for a verified review request.

This module does not construct a response or select a reader role. A successful
call retains the native decision, including its own missing facts and pack IDs.
"""
from __future__ import annotations

from decimal import Decimal
import os

from . import regimes, review_wire


class DispatchError(ValueError):
    """The internal dispatch cannot safely start."""


# These top-level HPML numeric inputs are consumed through Decimal(str(value)).
# Other fractional paths remain held until their whole native path is proved.
_HPML_EXACT_FIELDS = frozenset({"/apr", "/apor", "/principal_obligation"})


def _unproved_decimal(value, path=""):
    if isinstance(value, Decimal):
        return path not in _HPML_EXACT_FIELDS
    if isinstance(value, dict):
        return any(_unproved_decimal(item, path + "/" + key.replace("~", "~0").replace("/", "~1"))
                   for key, item in value.items())
    if isinstance(value, list):
        return any(_unproved_decimal(item, path + "/" + str(index)) for index, item in enumerate(value))
    return False


def dispatch(data):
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

    results = []
    for entry in request["cases"]:
        domain = entry["domain"]
        if entry["state"] != "ready":
            results.append({"domain": domain, "state": entry["state"], "reason": entry["reason"]})
        elif domain == "ybs":
            if request["version"] != "1.1" or "supplement" not in entry:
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
        elif domain != "hpml":
            results.append({"domain": domain, "state": "unavailable", "reason": "current_route_unproved"})
        elif _unproved_decimal(entry["case"]):
            results.append({"domain": domain, "state": "unavailable", "reason": "fractional_path_unproved"})
        elif os.environ.get("COMPLIANCE_RULE_TRACE"):
            results.append({"domain": domain, "state": "unavailable", "reason": "native_trace_active"})
        else:
            try:
                from compliance_mcp.hpml.rules import evaluate_hpml_current
                decision = evaluate_hpml_current(entry["case"])
                markers = [fact.get("value") for fact in decision["facts_used"]
                           if fact.get("field") == "foundation_bundle_id"]
                if markers != [request["bundle_digest"]]:
                    results.append({"domain": domain, "state": "unavailable", "reason": "native_release_mismatch"})
                else:
                    results.append({"domain": domain, "state": "evaluated", "decision": decision})
            except Exception:
                results.append({"domain": domain, "state": "unavailable", "reason": "native_evaluation_failed"})
    return {"bundle_digest": request["bundle_digest"], "config_digest": request["config_digest"],
            "input_digest": request["input_digest"], "domains": results}
