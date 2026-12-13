"""What a model is shown (formats.md, F6): compact JSON and a narration view of the decision record.

The full record stays in the result object and in the logs. The narrative guard checks the model text against the full record.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any

_FINDING = ("not_satisfied", "unable_to_determine", "review_required", "not_eligible")
_RECORD_KEYS = ("decision_id", "case_id", "final_classification", "compliance_result", "determination_status", "missing_facts", "validation_errors")


def compact(value: Any) -> str:
    """JSON for a model: no indent."""
    return json.dumps(value, default=str)


def input_digest(arguments: Any) -> str:
    """The sha256 of the canonical tool input."""
    return hashlib.sha256(json.dumps(arguments, sort_keys=True, default=str, separators=(",", ":")).encode()).hexdigest()


def is_record(value: Any) -> bool:
    return isinstance(value, dict) and "rule_results" in value and "final_classification" in value


def _rules(rules: list[dict[str, Any]], cited: set[str]) -> tuple[list[dict[str, Any]], list[str]]:
    findings, others = [], []
    for r in rules:
        if r.get("outcome") in _FINDING:
            findings.append({"rule_id": r.get("rule_id"), "outcome": r.get("outcome"), "message": r.get("message"),
                             "authority": r.get("authority", [])})
            cited.update(r.get("authority", []))
        else:
            others.append(f"{r.get('rule_id')}:{r.get('outcome')}")
    return findings, others


def narration_view(record: dict[str, Any]) -> dict[str, Any]:
    """A finding rule with its message and authorities; each other rule with its ID and outcome only; the missing facts; the verdict."""
    if not is_record(record):
        return record
    cited: set[str] = set()
    view: dict[str, Any] = {k: record[k] for k in _RECORD_KEYS if record.get(k) not in (None, [], {})}
    findings, others = _rules(record.get("rule_results", []), cited)
    view["finding_rules"] = findings
    view["other_rules"] = others
    subjects = []
    for subject in record.get("subject_results", []) or []:
        s_findings, s_others = _rules(subject.get("rule_results", []), cited)
        subjects.append({"subject_id": subject.get("subject_id") or subject.get("id"), "finding_rules": s_findings, "other_rules": s_others})
    if subjects:
        view["subject_results"] = subjects
    view["authorities"] = [{k: a[k] for k in ("id", "cite", "quote") if k in a}
                           for a in record.get("authorities", []) or [] if a.get("id") in cited]
    return view


def wire(result: Any) -> str:
    """A tool result as the model reads it: the narration view of a decision record, compact."""
    return compact(narration_view(result) if is_record(result) else result)
