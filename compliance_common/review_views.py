"""Project verified native decisions into the bounded, role-specific wire response.

The wire has no general native-classification field. Domain states describe the
native compliance result, while coverage remains unknown until its meaning is
proved for that domain. No comparison or citation is invented from a rule.
"""
from hashlib import sha256
import json

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry

from . import review_wire as wire


_STATES = {
    "Compliant": "satisfied", "Non-Compliant": "not_satisfied",
    "Potential Issue": "review_required", "Not Applicable": "not_applicable",
    "Unable To Determine": "unable_to_determine",
}
_OUTCOMES = {"eligible", "not_eligible", "unable_to_determine", "review_required",
             "applies", "does_not_apply", "satisfied", "not_satisfied"}
_REASONS = {"not_recorded", "restricted", "stale", "ambiguous", "unsupported", "not_built", "pending_event", "different_scope"}


def _ref(value):
    return "ref-" + sha256(value.encode("utf-8")).hexdigest()[:56]


def _native_projection(domain, decision, catalog):
    state = _STATES.get(decision.get("compliance_result"))
    if state is None or decision.get("evaluator", {}).get("name") != domain:
        raise wire.ContractError("unsupported native decision")
    identifier = decision.get("decision_id")
    if not isinstance(identifier, str) or len(identifier) != 64 or any(c not in "0123456789abcdef" for c in identifier):
        raise wire.ContractError("invalid native decision identity")
    evaluator = decision["evaluator"]
    pack = decision.get("rule_pack", {})
    if not all(isinstance(x, str) and x for x in (evaluator.get("version"), pack.get("id"), pack.get("version"))):
        raise wire.ContractError("missing native version")
    rows, seen = [], set()
    for rule in decision.get("rule_results", []):
        name, outcome = rule.get("rule_id"), rule.get("outcome")
        if not isinstance(name, str) or name in seen or outcome not in _OUTCOMES:
            raise wire.ContractError("invalid native rule outcome")
        wire.catalog_rule(catalog, domain, name)
        seen.add(name)
        rows.append({"rule_id": name, "outcome": outcome})
    if not rows or len(rows) > 256:
        raise wire.ContractError("missing or oversized native rules")
    return {"decision_ref": _ref(identifier), "evaluator_ref": _ref(domain + ":" + evaluator["version"]),
            "pack_ref": _ref(pack["id"] + ":" + pack["version"]), "coverage": "unknown", "state": state,
            "rules": rows}


def project(request, dispatched):
    """Return a role-only response and internal decisions for assembly verification."""
    lock = wire.verify_release(wire.ROOT)
    for field in ("bundle_digest", "config_digest", "input_digest"):
        if dispatched.get(field) != request[field]:
            raise wire.ContractError("native dispatch identity mismatch")
    catalog = wire._catalog(lock)
    items = dispatched["domains"]
    if [r["domain"] for r in items] != list(wire.DOMAIN_KEYS):
        raise wire.ContractError("native directory mismatch")
    decisions, domains = {}, []
    for item in items:
        key = item["domain"]
        if item["state"] == "evaluated":
            try:
                decision = _native_projection(key, item["decision"], catalog)
            except (KeyError, TypeError, wire.ContractError):
                row = {"domain": key, "coverage": "unknown", "state": "unavailable", "comparison": "not_run", "reason": "unsupported"}
            else:
                decisions[key] = decision
                row = {"domain": key, "coverage": decision["coverage"], "state": decision["state"], "comparison": "not_run", "reason": "not_built"}
        else:
            state = "not_run" if item["state"] == "not_run" else "unavailable"
            reason = item.get("reason")
            row = {"domain": key, "coverage": "unknown", "state": state, "comparison": "not_run", "reason": reason if reason in _REASONS else "unsupported"}
        domains.append(row)
    proofs = []
    manifest_raw = (wire.DATA / "manifest.json").read_bytes()
    if sha256(manifest_raw).hexdigest() != lock["manifest_sha256"]:
        raise wire.ContractError("release manifest changed")
    manifest = json.loads(manifest_raw, object_pairs_hook=wire._pairs)
    entries = [e for e in manifest["core"]["files"] if e["path"] == "contracts/decisions.schema.json"]
    raw = (wire.DATA / "contracts/decisions.schema.json").read_bytes()
    if len(entries) != 1 or len(raw) != entries[0]["bytes"] or sha256(raw).hexdigest() != entries[0]["sha256"]:
        raise wire.ContractError("native decision schema changed")
    schema = wire.loads(raw)
    wire._schema_safe(schema)
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, registry=Registry(), format_checker=FormatChecker())
    if list(validator.iter_errors(decisions)):
        raise wire.ContractError("invalid native decision projection")
    response = {key: request[key] for key in ("version", "role", "application_ref", "request_ref", "as_of", "bundle_digest", "config_digest", "input_digest")}
    response.update(decisions_digest=sha256(wire.canonical(decisions)).hexdigest(),
                    comparison_digest=wire.comparison_digest(proofs), domains=domains,
                    auditor={"state": "not_run"}, operational_state="unknown", overflow=False)
    if request["role"] == "examiner":
        response["view"] = {"kind": "examiner", "summary": "Review is limited.", "findings": [], "comparisons": proofs}
    else:
        response["view"] = {"kind": "loan_officer", "summary": "Review is limited.", "actions": []}
    response["decision_digest"] = wire.decision_digest(response)
    wire.validate_response(response, request, proofs)
    return response, decisions, proofs


def assemble(data):
    """Produce the response and internal commitments without exposing native records."""
    from . import review
    request = wire.validate_request(wire.loads(data))
    return project(request, review.dispatch(wire.canonical(request)))
