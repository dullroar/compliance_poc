"""The loan-officer sheet: what the customer's file still needs, and what to refer to compliance. Written by code from the record.

`render(decision)` reads only the decision record and the catalog. It never asks the customer for something the institution did
or decided: a field is a customer request only when its catalog entry says `customer` and the rule it belongs to is an
information gap or a value rule (kind G or V). Findings of kind P (a fact about what the institution did) and R (reviewer judgment)
go to the referral list, whatever the field is called, so `ECOA-MARITAL-INQUIRY` can never become "obtain marital status".
"""
from __future__ import annotations

from typing import Any

from .catalog import FieldEntry, RuleEntry, _regex, resolve_field, resolve_rule

FINDING_OUTCOMES = ("not_satisfied", "unable_to_determine", "review_required")
CUSTOMER_KINDS = ("G", "V")
# A roll-up repeats findings that are listed one by one, so it adds nothing to the sheet.
ROLLUPS = ("HMDA-LAR-ITEMS",)
REFER_TITLE = "Refer to compliance, not a customer request"
CUSTOMER_TITLE = "Needed from the customer"


def _domain(decision: dict[str, Any]) -> str:
    return str((decision.get("evaluator") or {}).get("name", ""))


def _findings(decision: dict[str, Any]) -> list[dict[str, Any]]:
    """The failing rule results of the record. A rule of one subject can be only in `subject_results`; it is listed after the top-level ones."""
    found = [r for r in decision.get("rule_results", []) if r.get("outcome") in FINDING_OUTCOMES and r.get("rule_id") not in ROLLUPS]
    listed = {r["rule_id"] for r in found}
    for subject in decision.get("subject_results") or []:
        for r in subject.get("rule_results", []):
            if r.get("outcome") in FINDING_OUTCOMES and r.get("rule_id") not in ROLLUPS and r["rule_id"] not in listed:
                listed.add(r["rule_id"])
                found.append({**r, "subject_id": subject.get("subject_id")})
    return found


def _rule_ids_for(entry: FieldEntry, findings: list[dict[str, Any]]) -> list[str]:
    """The failing rule ids this missing fact belongs to (a glob in `entry.rule` names a family)."""
    matcher = _regex(entry.rule) if entry.rule else None
    return [f["rule_id"] for f in findings if matcher and matcher.match(f["rule_id"])]


def _route(entry: FieldEntry, rule_ids: list[str]) -> str:
    """Route by the rule and its kind, not by the field name."""
    if entry.route != "customer":
        return "refer"
    kinds = {resolve_rule(rule_id).kind for rule_id in rule_ids} or {resolve_rule(entry.rule.split("|")[0].replace("*", "X")).kind if entry.rule else "R"}
    return "customer" if kinds <= set(CUSTOMER_KINDS) else "refer"


def _who(rule_ids: list[str], entry: FieldEntry) -> str:
    if rule_ids:
        return resolve_rule(rule_ids[0]).who
    return resolve_rule(entry.rule.split("|")[0].replace("*", "X")).who if entry.rule else "compliance reviewer"


def render(decision: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    """{needed_from_customer: [...], refer_to_compliance: [...]}; every missing fact appears once, in exactly one list."""
    domain = _domain(decision)
    findings = _findings(decision)
    customer: list[dict[str, Any]] = []
    refer: list[dict[str, Any]] = []
    seen: set[tuple[Any, str]] = set()
    explained: set[str] = set()
    for fact in decision.get("missing_facts", []):
        key = (fact.get("subject_id"), fact["field"])
        if key in seen:
            continue
        seen.add(key)
        entry = resolve_field(domain, fact["field"])
        rule_ids = _rule_ids_for(entry, findings)
        explained.update(rule_ids)
        item = {"subject_id": fact.get("subject_id"), "field": fact["field"], "label": entry.text(entry.label), "text": entry.text(entry.why),
                "decline": entry.decline, "rule_ids": rule_ids, "source": entry.source, "who": _who(rule_ids, entry)}
        if _route(entry, rule_ids) == "customer":
            customer.append(item)
        else:
            refer.append({**item, "decline": False})
    for finding in findings:                                   # failures that no missing fact explains (a value or timing violation, a judgment, a record fact)
        if finding["rule_id"] in explained:
            continue
        entry: RuleEntry = resolve_rule(finding["rule_id"])
        refer.append({"subject_id": finding.get("subject_id"), "field": None, "label": entry.cite,
                      "text": entry.text(entry.refer), "action": entry.text(entry.action), "decline": False, "rule_ids": [finding["rule_id"]],
                      "who": entry.who, "source": ""})
    return {"needed_from_customer": _by_subject(customer), "refer_to_compliance": _by_subject(refer)}


LOAN_OFFICER = "loan officer"


def _ids(ids: list[str]) -> str:
    return ", ".join(dict.fromkeys(ids))


def _join(items: list[dict[str, Any]], key: Any) -> list[tuple[Any, list[str]]]:
    """Group items by `key(item)`, keep first-seen order, and collect the rule IDs of each group without repeats."""
    groups: dict[Any, list[str]] = {}
    for item in items:
        groups.setdefault(key(item), []).extend(item["rule_ids"])
    return [(k, list(dict.fromkeys(ids))) for k, ids in groups.items()]


def sheet_lines(title: str, sheet: dict[str, list[dict[str, Any]]]) -> list[str]:
    """The printed lines of the sheet of one regime (formats.md, F4): the title, then the parts Get, Do and With others.

    A part with no line is not printed. A regime with no line prints no sheet. The routing is `render`'s: a customer request comes
    only from the customer list, so a finding about what the institution did is never a request. `refer` text is not printed."""
    customer, refer = sheet.get("needed_from_customer") or [], sheet.get("refer_to_compliance") or []
    get: list[str] = []
    for item in customer + [i for i in refer if i.get("field") and i.get("who") == LOAN_OFFICER]:
        label = item["label"] + (f" for {item['subject_id']}" if item.get("subject_id") else "")
        source = f" (from {item['source']})" if item.get("source") else ""
        ids = f" [{_ids(item['rule_ids'])}]" if item["rule_ids"] else ""
        get.append(f"- {label}{source}: {item['text']}{ids}")
    others = [i for i in refer if not (i.get("field") and i.get("who") == LOAN_OFFICER)]
    do = [f"- {action} [{_ids(ids)}]" for action, ids in _join([i for i in others if not i.get("field") and i.get("who") == LOAN_OFFICER],
                                                                lambda i: i.get("action") or i["text"])]
    rest = [i for i in others if i.get("field") or i.get("who") != LOAN_OFFICER]
    with_others = [f"- {who}: {_ids(ids)}" for who, ids in _join(rest, lambda i: i.get("who") or "compliance reviewer") if ids]
    lines: list[str] = []
    for heading, part in (("Get:", get), ("Do:", do), ("With others:", with_others)):
        if part:
            lines += [*([""] if lines else []), heading, *part]
    return [f"**{title}**", "", *lines] if lines else []


def _by_subject(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    order: dict[Any, int] = {}
    for item in items:
        order.setdefault(item["subject_id"], len(order))
    return sorted(items, key=lambda item: order[item["subject_id"]])         # stable: subjects grouped, catalog order kept within one
