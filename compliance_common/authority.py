"""The regulation text that the rules of a decision record come from.

`compliance_mcp/<domain>/pack/authorities.yaml` is the export of a regime specification
(`scripts/check_regime_spec.py --export`). A record gets the authorities of the rules that it holds, and no other.
"""
from __future__ import annotations

from fnmatch import fnmatchcase
from typing import Any

from .pack import REPO_ROOT, load_yaml


def table(domain: str) -> dict[str, Any]:
    """The `rules` mapping of the authority file of a pack. Empty when the pack has no such file."""
    path = REPO_ROOT / "compliance_mcp" / domain / "pack" / "authorities.yaml"
    return load_yaml(path)["rules"] if path.is_file() else {}


def _requirement(rule_id: str, rules: dict[str, Any]) -> str | None:
    """The same choice as `select` of scripts/check_regime_spec.py: the fewest '*' parts, then the longest."""
    found = [i for i in rules if i == rule_id or fnmatchcase(rule_id, i)]
    return min(found, key=lambda i: (i != rule_id, i.count("*"), -len(i))) if found else None


def attach(record: dict[str, Any], rules: dict[str, Any]) -> dict[str, Any]:
    """Give each rule result its `authority` IDs, and the record the `authorities` that they name."""
    results = list(record.get("rule_results", []))
    for subject in record.get("subject_results", []):
        results += subject.get("rule_results", [])
    used: dict[str, dict[str, Any]] = {}
    for result in results:
        requirement = _requirement(result["rule_id"], rules)
        entries = rules[requirement]["authority"] if requirement else []
        result["authority"] = [entry["id"] for entry in entries]
        for entry in entries:
            used.setdefault(entry["id"], dict(entry))
    record["authorities"] = list(used.values())
    return record
