#!/usr/bin/env python3
"""Pin the regulation text that the audit found missing: fetch it, record it, and add it to a rule-pack manifest.

Run me when: you are the operator of step a11-pin-sources of plan regaudit (fetch, waive), or a step of a regime plan tells you to (manifest).

  fetch_sources.py list                     the sources that the input files plans/archive/regaudit/reference/regimes/<key>.yaml name
  fetch_sources.py fetch [KEY ...]          OPERATOR, needs the network: fetch each source that is not fetched yet, write it to the
                                            pack of its regime and record it. One source that fails does not stop the others.
  fetch_sources.py waive ID REASON          OPERATOR: record that a source stays out (it cannot be fetched, or the owner said no)
  fetch_sources.py check                    no network: each source is fetched (file present, recorded sha256) or waived
  fetch_sources.py manifest KEY             no network: add the fetched sources of one regime to compliance_mcp/KEY/pack/manifest.yaml

The fetch does not change a manifest. A source file that no manifest names changes no decision record, so the fetch breaks no test.
The specification step of the regime plan runs `manifest KEY`, and the next steps of that plan repair the hashes of that regime.
"""
from __future__ import annotations

import hashlib
import re
import sys
from datetime import date
from pathlib import Path

import yaml

PLAN = Path(__file__).resolve().parent.parent
ROOT = next(p for p in PLAN.parents if (p / "compliance_mcp").is_dir())  # plans/<plan> or plans/archive/<plan>
INPUTS = PLAN / "reference" / "regimes"
RECORD = PLAN / "records" / "fetched-sources.yaml"
KINDS = {"ecfr_section": ("title", "part", "section"), "ecfr_appendix": ("title", "part", "appendix"), "url": ("url", "file", "must_contain")}
# `must_contain` is necessary for a `url` source: a site can answer HTTP 200 with a "page not found" page (govinfo.gov does).


def fail(message: str) -> int:
    print(f"FAIL {message}", file=sys.stderr)
    return 1


def file_name(source: dict) -> str:
    if source["kind"] == "ecfr_section":
        return f"{source['title']}-cfr-{str(source['section']).replace('.', '-')}.xml"
    if source["kind"] == "ecfr_appendix":
        return f"{source['title']}-cfr-{source['part']}-" + re.sub(r"[^a-z0-9]+", "-", re.sub(r"(?i)\s+to\s+part.*", "", source["appendix"]).lower()).strip("-") + ".xml"
    name = str(source["file"])
    if not re.fullmatch(r"[a-z0-9][a-z0-9.-]*", name):
        raise ValueError(f"source {source['id']}: the file name {name!r} must be lower-case letters, digits, hyphens and periods")
    return name


def wanted(keys: list[str] | None = None) -> list[tuple[str, dict, Path]]:
    """Each source that an input file names: (regime key, source, file)."""
    rows = []
    for path in sorted(INPUTS.glob("*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if keys and data["key"] not in keys:
            continue
        for source in data.get("sources") or []:
            missing = [n for n in ("id", "citation", "kind") if n not in source] or [n for n in KINDS.get(source["kind"], ("?",)) if n not in source]
            if missing:
                raise ValueError(f"{path.name}: source {source.get('id')!r} lacks {missing} (kinds: {', '.join(KINDS)})")
            rows.append((data["key"], source, ROOT / "compliance_mcp" / data["key"] / "pack" / "sources" / file_name(source)))
    ids = [f"{key}/{source['id']}" for key, source, _ in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("a regime names one source ID two times")
    return rows


def load() -> dict:
    record = yaml.safe_load(RECORD.read_text(encoding="utf-8")) if RECORD.is_file() else {}
    return {"regimes": record.get("regimes") or {}, "waived": record.get("waived") or {}, "failed": record.get("failed") or {}}


def save(record: dict) -> None:
    RECORD.parent.mkdir(parents=True, exist_ok=True)
    text = ("# Written by plans/archive/regaudit/tools/fetch_sources.py. The regulation text that plan regaudit pinned, for each regime. Do not edit.\n"
            + yaml.safe_dump(record, sort_keys=False, width=200))
    RECORD.write_text(text, encoding="utf-8")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def entry_of(record: dict, key: str, source: dict) -> dict | None:
    return next((e for e in record["regimes"].get(key, []) if e["source"] == source["id"]), None)


def good(entry: dict | None) -> bool:
    return bool(entry) and (ROOT / entry["local_path"]).is_file() and sha(ROOT / entry["local_path"]) == entry["sha256"]


def fetch(keys: list[str]) -> int:
    sys.path.insert(0, str(ROOT))
    from urllib.parse import quote
    from builders.sourcing import ECFR, LiveFetcher
    fetcher, today, record, done = LiveFetcher(), date.today().isoformat(), load(), 0
    record["failed"] = {}
    for key, source, path in wanted(keys):
        name = f"{key}/{source['id']}"
        if good(entry_of(record, key, source)) or name in record["waived"]:
            continue
        try:
            if source["kind"] == "url":
                issue, url = str(source.get("issue_date", "")), source["url"]
            else:
                issue = fetcher.ecfr_date(int(source["title"]))
                part = f"section={source['section']}" if source["kind"] == "ecfr_section" else f"appendix={quote(source['appendix'])}"
                url = f"{ECFR}/full/{issue}/title-{source['title']}.xml?part={source['part']}&{part}"
            raw = fetcher._get(url)
            token = str(source.get("must_contain") or (source["section"] if source["kind"] == "ecfr_section" else ""))
            if len(raw) < 200 or (token and token.encode() not in raw):
                raise ValueError(f"the fetched text has {len(raw)} bytes and does not name {token!r}")
        except Exception as exc:  # one source that fails does not stop the others; the check reports it
            record["failed"][name] = f"{type(exc).__name__}: {exc}"[:300]
            print(f"FAIL {name}: {record['failed'][name]}", file=sys.stderr)
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        entry = {"source": source["id"], "id": f"{source['id']}-{issue}" if source["kind"] != "url" else source["id"], "type": source.get("type", "regulatory"),
                 "citation": source["citation"], "url": url, "retrieved_date": today, "issue_date": issue,
                 "local_path": path.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(raw).hexdigest()}
        record["regimes"][key] = [e for e in record["regimes"].get(key, []) if e["source"] != source["id"]] + [entry]
        done += 1
        print(f"fetched {entry['local_path']} ({len(raw)} bytes)")
    save(record)
    print(f"{'ok  ' if not record['failed'] else 'FAIL'} {done} sources fetched now, {len(record['failed'])} failed. Run `check` for the full state.")
    return 1 if record["failed"] else 0


def waive(source_id: str, reason: str) -> int:
    names = [f"{key}/{source['id']}" for key, source, _ in wanted() if source["id"] == source_id or f"{key}/{source['id']}" == source_id]
    if not names or not reason.strip():
        return fail(f"no source has the ID {source_id!r}, or the reason is empty. Use `list`.")
    record = load()
    for name in names:
        record["waived"][name] = {"reason": reason.strip(), "date": date.today().isoformat()}
        print(f"waived {name}")
    save(record)
    return 0


def state(record: dict, key: str, source: dict) -> str:
    if f"{key}/{source['id']}" in record["waived"]:
        return "waived"
    return "fetched" if good(entry_of(record, key, source)) else "not fetched"


def check() -> int:
    record, rows = load(), wanted()
    states = [(f"{key}/{source['id']}", state(record, key, source)) for key, source, _ in rows]
    for name, value in states:
        if value == "not fetched":
            fail(f"{name}: not fetched (no file with the recorded sha256) and not waived. The operator runs `fetch`, or `waive {name} REASON`.")
    bad = sum(value == "not fetched" for _, value in states)
    if not bad:
        print(f"ok   {len(states)} sources: {sum(v == 'fetched' for _, v in states)} fetched, {sum(v == 'waived' for _, v in states)} waived")
    return 1 if bad else 0


def manifest(key: str) -> int:
    """Add the fetched sources of one regime to its manifest, in the style of the file. Report each source that is not there to use."""
    record, path = load(), ROOT / "compliance_mcp" / key / "pack" / "manifest.yaml"
    text = path.read_text(encoding="utf-8")
    have = {s["id"] for s in yaml.safe_load(text)["sources"]}
    lines = text.splitlines()
    start = lines.index("sources:")
    end = next((n for n in range(start + 1, len(lines)) if lines[n] and not lines[n].startswith((" ", "-"))), len(lines))
    indent = "  " if lines[start + 1].startswith("  -") else ""
    added = 0
    for _, source, _ in wanted([key]):
        value = state(record, key, source)
        if value != "fetched":
            reason = record["waived"].get(f"{key}/{source['id']}", {}).get("reason", "the operator did not fetch it")
            print(f"NOT PINNED {source['citation']} ({source['id']}): {value}. {reason}. Do not use this text. Keep the more restrictive reading and record the open question.")
            continue
        entry = {k: v for k, v in entry_of(record, key, source).items() if k != "source"}
        if entry["id"] in have:
            continue
        block = yaml.safe_dump([entry], sort_keys=False, width=200).rstrip("\n").splitlines()
        lines[end:end] = [indent + line for line in block]
        end += len(block)
        added += 1
        print(f"added {entry['id']} ({entry['local_path']})")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    yaml.safe_load(path.read_text(encoding="utf-8"))
    print(f"ok   {key}: {added} sources added to the manifest")
    return 0


def main(argv: list[str]) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    command, rest = argv[0], argv[1:]
    try:
        if command == "list":
            record = load()
            for key, source, path in wanted():
                print(f"{key}\t{source['id']}\t{source['citation']}\t{state(record, key, source)}\t{path.relative_to(ROOT)}")
            return 0
        if command == "fetch":
            return fetch(rest)
        if command == "waive" and len(rest) >= 2:
            return waive(rest[0], " ".join(rest[1:]))
        if command == "check":
            return check()
        if command == "manifest" and len(rest) == 1:
            return manifest(rest[0])
    except (ValueError, OSError, KeyError) as exc:
        return fail(str(exc))
    return fail("usage: fetch_sources.py list | fetch [KEY ...] | waive ID REASON | check | manifest KEY")


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
