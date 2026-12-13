"""The regime registry: one file for each regime, `compliance_mcp/<key>/regime.yaml`.

A folder of `compliance_mcp/` is a regime only when it has that file. Fields: `key` (the folder name), `prefix` (of the rule IDs),
`title`, `order` (the place in the derived lists; the key breaks a tie), `scope_note` (what the evaluator does not decide) and
`examiner_limit` (the word limit of one examiner paragraph) and
`narrative_contract` (1 or 2: the form of the texts of the regime, see `plans/archive/regaudit/reference/formats.md`). To add a regime, add its folder and one entry in `agents.yaml`.
"""
from __future__ import annotations

from dataclasses import dataclass, fields
from functools import lru_cache
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent / "compliance_mcp"
CONTRACTS = (1, 2)


class RegimeError(ValueError):
    pass


@dataclass(frozen=True)
class Regime:
    key: str
    prefix: str
    title: str
    order: int
    scope_note: str
    examiner_limit: int
    narrative_contract: int


def _read(path: Path) -> Regime:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    names = {f.name for f in fields(Regime)}
    if not isinstance(data, dict) or set(data) != names:
        raise RegimeError(f"{path.parent.name}/{path.name}: the fields must be {', '.join(sorted(names))}")
    if data["key"] != path.parent.name:
        raise RegimeError(f"{path.parent.name}/{path.name}: key must be the folder name")
    marker = data["narrative_contract"]
    if isinstance(marker, bool) or marker not in CONTRACTS:
        raise RegimeError(f"{path.parent.name}/{path.name}: narrative_contract must be 1 or 2")
    return Regime(**data)


@lru_cache(maxsize=1)
def load() -> tuple[Regime, ...]:
    """The registered regimes in their order."""
    found = sorted((_read(path) for path in ROOT.glob("*/regime.yaml")), key=lambda r: (r.order, r.key))
    prefixes_found = [r.prefix for r in found]
    repeated = sorted({p for p in prefixes_found if prefixes_found.count(p) > 1})
    if repeated:
        raise RegimeError(f"more than one regime has the prefix {', '.join(repeated)}")
    return tuple(found)


def keys() -> tuple[str, ...]:
    return tuple(r.key for r in load())


def prefixes() -> dict[str, str]:
    """{rule ID prefix: key}."""
    return {r.prefix: r.key for r in load()}


def examiner_limits() -> dict[str, int]:
    return {r.key: r.examiner_limit for r in load()}


def scope_notes() -> dict[str, str]:
    return {r.key: r.scope_note for r in load()}
