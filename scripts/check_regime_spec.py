#!/usr/bin/env python3
"""Check the regime specifications in specs/regimes/ and export their authorities to the rule packs.

Run me when: you wrote or changed a file in specs/regimes/, a pinned source of a rule pack, or a pack file `authorities.yaml`.

A regime specification is one Markdown file, `specs/regimes/<key>.md`. It has YAML front matter and the sections
"## Scope", "## Out of scope" and "## Requirements". Each requirement is a heading `### <ID>` with one fenced `yaml` block.
The ID is the rule ID that the evaluator emits. An ID can have `*` parts, as in the template catalog.

A requirement with `basis: regulatory` has the mark V. Each of its authorities has a quote, and the quote is text of a pinned
source of the rule pack: this script reads the source, checks its hash against the pack manifest and finds the quote in it.
A requirement with `basis: institution_policy` has the mark P (a policy value of the institution) or S (a value that was
made up for the demonstration). Its authorities are policy sources of the pack.

Commands:
  check_regime_spec.py KEY ...        check these regimes (exit 1 if a rule is broken)
  check_regime_spec.py --all          check each file in specs/regimes/
  check_regime_spec.py --export KEY   write compliance_mcp/KEY/pack/authorities.yaml from the specification
  check_regime_spec.py --current KEY  fail if that file is not equal to a new export
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
from fnmatch import fnmatchcase
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

OUTCOMES = {"eligible", "not_eligible", "unable_to_determine", "review_required",
            "applies", "does_not_apply", "satisfied", "not_satisfied"}
BASES = {"regulatory": {"V"}, "institution_policy": {"P", "S"}}
SOURCE_TYPE = {"regulatory": "regulatory", "institution_policy": "institution_policy"}
KEYS = {"basis", "mark", "authority", "outcomes", "los"}
AUTHORITY_KEYS = {"source", "cite", "quote"}
SECTIONS = ("## Scope", "## Out of scope", "## Requirements")
ID_RE = re.compile(r"^[A-Z][A-Z0-9]*(-(?:[A-Z0-9]+|\*))+$")
LOS_RE = re.compile(r"^(?:[A-Z]{1,3}(?:-R)?-\d{1,2}[a-z]?|\d{3})$")
QUOTE_MIN, QUOTE_MAX = 30, 1500
HEADER = "# Generated from specs/regimes/{key}.md by scripts/check_regime_spec.py --export {key}. Do not edit.\n"


class SpecError(ValueError):
    pass


def squeeze(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def source_text(path: Path) -> str:
    """The text of a pinned source, as the agents and the evaluator tests read it."""
    from compliance_common.text import normalize
    return normalize(path.read_bytes())


def spec_path(key: str, root: Path = ROOT) -> Path:
    return root / "specs" / "regimes" / f"{key}.md"


def regime_keys(root: Path = ROOT) -> list[str]:
    return sorted(p.stem for p in (root / "specs" / "regimes").glob("*.md") if p.stem != "README")


def parse(key: str, root: Path = ROOT) -> dict[str, Any]:
    """Return {"meta": front matter, "requirements": {id: block}, "errors": [..]} for one specification."""
    path = spec_path(key, root)
    if not path.is_file():
        raise SpecError(f"{path.relative_to(root)}: the file does not exist")
    text = path.read_text(encoding="utf-8")
    errors: list[str] = []
    meta: dict[str, Any] = {}
    match = re.match(r"---\n(.*?)\n---\n", text, flags=re.S)
    if not match:
        errors.append("the file does not start with YAML front matter")
    else:
        meta = yaml.safe_load(match.group(1)) or {}
    for name in SECTIONS:
        if not re.search(rf"^{re.escape(name)}\s*$", text, flags=re.M):
            errors.append(f"section '{name}' is missing")
    body = re.split(r"^## Requirements\s*$", text, maxsplit=1, flags=re.M)
    section = re.split(r"^## ", body[1], maxsplit=1, flags=re.M)[0] if len(body) == 2 else ""
    requirements: dict[str, Any] = {}
    parts = re.split(r"^### +(.+?)\s*$", section, flags=re.M)
    for rid, block in zip(parts[1::2], parts[2::2]):
        if rid in requirements:
            errors.append(f"{rid}: the ID is in the file two times")
            continue
        fence = re.search(r"^```yaml\n(.*?)^```", block, flags=re.S | re.M)
        if not fence:
            errors.append(f"{rid}: the requirement has no fenced yaml block")
            requirements[rid] = {}
            continue
        try:
            data = yaml.safe_load(fence.group(1))
        except yaml.YAMLError as exc:
            errors.append(f"{rid}: the yaml block cannot be read ({str(exc).splitlines()[0]})")
            data = {}
        requirements[rid] = data if isinstance(data, dict) else {}
        if not isinstance(data, dict):
            errors.append(f"{rid}: the yaml block is not a mapping")
    return {"key": key, "meta": meta, "requirements": requirements, "errors": errors}


def manifest_sources(key: str, root: Path = ROOT) -> tuple[dict[str, dict[str, Any]], list[str]]:
    path = root / "compliance_mcp" / key / "pack" / "manifest.yaml"
    if not path.is_file():
        return {}, [f"{path.relative_to(root)}: the pack manifest does not exist"]
    manifest = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return {s["id"]: s for s in manifest.get("sources", [])}, []


def check(key: str, root: Path = ROOT) -> list[str]:
    """Return the broken rules of one specification. An empty list means that the specification is good."""
    try:
        spec = parse(key, root)
    except SpecError as exc:
        return [str(exc)]
    errors = list(spec["errors"])
    meta = spec["meta"]
    if meta.get("regime") != key:
        errors.append(f"front matter 'regime' must be '{key}'")
    if not str(meta.get("gist", "")).startswith("Read me when:"):
        errors.append("front matter 'gist' must start with 'Read me when:'")
    if not isinstance(meta.get("revision"), int) or meta.get("revision", 0) < 1:
        errors.append("front matter 'revision' must be a whole number from 1")
    if not meta.get("title"):
        errors.append("front matter 'title' is missing")
    prefix = str(meta.get("prefix", ""))
    if not re.fullmatch(r"[A-Z][A-Z0-9]*", prefix):
        errors.append("front matter 'prefix' must be the capital-letter prefix of the rule IDs")
    sources, manifest_errors = manifest_sources(key, root)
    errors += manifest_errors
    texts: dict[str, str] = {}
    if not spec["requirements"]:
        errors.append("the section '## Requirements' has no requirement")
    for rid, data in spec["requirements"].items():
        def bad(message: str) -> None:
            errors.append(f"{rid}: {message}")
        if not ID_RE.fullmatch(rid) or not rid.startswith(prefix + "-"):
            bad(f"the ID must be capital letters, digits and '*' parts, and start with '{prefix}-'")
        for unknown in sorted(set(data) - KEYS):
            bad(f"unknown field '{unknown}'")
        basis, mark = data.get("basis"), data.get("mark")
        if basis not in BASES:
            bad("'basis' must be regulatory or institution_policy")
            continue
        if mark not in BASES[basis]:
            bad(f"'mark' must be one of {sorted(BASES[basis])} for basis {basis}")
        outcomes = data.get("outcomes")
        if not isinstance(outcomes, list) or not outcomes or set(outcomes) - OUTCOMES or len(set(outcomes)) != len(outcomes):
            bad("'outcomes' must be a list of different outcome words of the decision record")
        for item in data.get("los", []) or []:
            if not LOS_RE.fullmatch(str(item)):
                bad(f"'los' entry {item!r} does not have the form of an ID of the loan origination specification")
        authorities = data.get("authority")
        if not isinstance(authorities, list) or not authorities:
            bad("'authority' must be a list with one entry or more")
            continue
        for number, authority in enumerate(authorities, 1):
            where = f"authority {number}"
            if not isinstance(authority, dict) or set(authority) - AUTHORITY_KEYS:
                bad(f"{where}: the fields are source, cite and quote")
                continue
            source = sources.get(str(authority.get("source")))
            cite, quote = str(authority.get("cite", "")), authority.get("quote")
            if source is None:
                bad(f"{where}: source {authority.get('source')!r} is not in the pack manifest")
                continue
            if basis == "regulatory" and str(source.get("local_path", "")).endswith(".md"):
                bad(f"{where}: source '{source['id']}' is a Markdown file. A regulatory source is the fetched text, not a summary")
            if source.get("type") != SOURCE_TYPE[basis]:
                bad(f"{where}: source '{source['id']}' has type {source.get('type')}, but the basis is {basis}")
            if not cite:
                bad(f"{where}: 'cite' is missing")
            if basis == "regulatory" and not cite.startswith(str(source.get("citation", ""))):
                bad(f"{where}: 'cite' must start with the citation of the source, '{source.get('citation')}'")
            if basis == "regulatory" and not quote:
                bad(f"{where}: a regulatory authority must have a quote")
            if not quote:
                continue
            quote = squeeze(str(quote))
            if not QUOTE_MIN <= len(quote) <= QUOTE_MAX:
                bad(f"{where}: the quote must have {QUOTE_MIN} to {QUOTE_MAX} characters")
            local = root / str(source.get("local_path", ""))
            if not local.is_file():
                bad(f"{where}: the file of source '{source['id']}' does not exist")
                continue
            if source["id"] not in texts:
                if hashlib.sha256(local.read_bytes()).hexdigest() != source.get("sha256"):
                    errors.append(f"source '{source['id']}': the file does not have the sha256 of the pack manifest")
                if (root / "suite.lock.json").exists() or (root / "suite_data").exists():
                    from compliance_common.suite_data import historical_source
                    try:
                        local = historical_source(root, f"compliance_mcp/{key}/pack/manifest.yaml", source)
                    except (OSError, ValueError, KeyError) as exc:
                        errors.append(f"source '{source['id']}': unverified alias: {exc}")
                        continue
                texts[source["id"]] = squeeze(source_text(local))
            if quote not in texts[source["id"]]:
                bad(f"{where}: the quote is not in the pinned text of source '{source['id']}'")
    ids = list(spec["requirements"])
    for a in ids:
        for b in ids:
            if a < b and "*" in a + b and (fnmatchcase(a.replace("*", "X"), b) and fnmatchcase(b.replace("*", "X"), a)):
                errors.append(f"{a} and {b} match the same rule IDs")
    return errors


def select(rule_id: str, ids: list[str]) -> str | None:
    """The requirement that a rule ID belongs to: the match with the fewest '*' parts, then the longest."""
    found = [i for i in ids if i == rule_id or fnmatchcase(rule_id, i)]
    return min(found, key=lambda i: (i != rule_id, i.count("*"), -len(i))) if found else None


def export_text(key: str, root: Path = ROOT) -> str:
    """The content of pack/authorities.yaml: for each requirement its basis, mark and authorities."""
    spec = parse(key, root)
    sources, _ = manifest_sources(key, root)
    rules: dict[str, Any] = {}
    for rid, data in spec["requirements"].items():
        entries = []
        for authority in data.get("authority", []):
            source = sources[authority["source"]]
            quote = squeeze(str(authority.get("quote", "")))
            digest = hashlib.sha256(f"{authority['cite']}\n{quote}".encode()).hexdigest()[:8]
            entry = {"id": f"{source['id']}:{digest}", "source": source["id"], "cite": authority["cite"],
                     "source_sha256": source["sha256"]}
            if source.get("issue_date"):
                entry["issue_date"] = str(source["issue_date"])
            if quote:
                entry["quote"] = quote
            entries.append(entry)
        rules[rid] = {"basis": data["basis"], "mark": data["mark"], "authority": entries}
    body = {"regime": key, "spec_revision": spec["meta"]["revision"], "rules": rules}
    return HEADER.format(key=key) + yaml.safe_dump(body, sort_keys=False, width=100, allow_unicode=True)


def export_path(key: str, root: Path = ROOT) -> Path:
    return root / "compliance_mcp" / key / "pack" / "authorities.yaml"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("keys", nargs="*", help="regime keys, for example ybs ecoa")
    parser.add_argument("--all", action="store_true", help="check each file in specs/regimes/")
    parser.add_argument("--export", action="store_true", help="write pack/authorities.yaml for the given regimes")
    parser.add_argument("--current", action="store_true", help="fail if pack/authorities.yaml is not equal to a new export")
    args = parser.parse_args(argv)
    keys = regime_keys() if args.all else args.keys
    if not keys:
        parser.error("give one regime key or more, or --all")
    failed = False
    for key in keys:
        errors = check(key)
        if not errors and args.export:
            export_path(key).write_text(export_text(key), encoding="utf-8")
        if not errors and args.current:
            path = export_path(key)
            if not path.is_file() or path.read_text(encoding="utf-8") != export_text(key):
                errors.append(f"{path.relative_to(ROOT)} is not equal to the export of the specification "
                              f"(run: python3 scripts/check_regime_spec.py --export {key})")
        for error in errors:
            print(f"FAIL {key}: {error}")
        if not errors:
            count = len(parse(key)["requirements"])
            print(f"ok   {key}: {count} requirements" + (", authorities written" if args.export else ""))
        failed = failed or bool(errors)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
