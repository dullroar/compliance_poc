#!/usr/bin/env python3
"""Check or restore the release's historical native pack value files offline.

Run me when: you install or check the Foundation release's native pack values.

This first projection preserves native bytes. Domain steps must reconcile the
remaining mapped registry settings before treating them as enforced values.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path, PurePosixPath

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from compliance_common.suite_data import verify_release
from compliance_common.text import normalize


def projection(root):
    verify_release(root)
    normalization = json.loads((root / "suite_data/projections/source-normalization.json").read_bytes())
    lock = yaml.safe_load((root / "builders/sources.lock.yaml").read_bytes())["sources"]
    for source in normalization:
        raw = (root / "suite_data/authorities/objects" / source["raw_sha256"]).read_bytes()
        normalized = normalize(raw, source["selection_regex"] or None).encode()
        if (hashlib.sha256(raw).hexdigest() != source["raw_sha256"]
                or hashlib.sha256(normalized).hexdigest() != source["normalized_sha256"]
                or lock.get(source["id"], {}).get("normalized_sha256") != source["normalized_sha256"]):
            raise ValueError(f"builder source differs from release: {source['id']}")
    inventory = json.loads((root / "suite_data/projections/native-files.json").read_bytes())
    outputs = {}
    for item in inventory:
        name = item["native_path"]
        path = PurePosixPath(name)
        if (item["repository"] != "compliance" or len(path.parts) != 4
                or path.parts[0] != "compliance_mcp" or path.parts[2] != "pack"
                or path.suffix not in (".yaml", ".yml")
                or path.name in ("manifest.yaml", "authorities.yaml")):
            continue
        source = root / "suite_data" / item["projection_path"]
        data = source.read_bytes()
        if hashlib.sha256(data).hexdigest() != item["sha256"]:
            raise ValueError(f"native projection mismatch: {name}")
        if name in outputs:
            raise ValueError(f"duplicate native projection: {name}")
        outputs[name] = data
    if not outputs:
        raise ValueError("no native pack values")
    settings = {s["key"]: s for s in json.loads((root / "suite_data/config/lending.json").read_bytes())["settings"]}
    native = yaml.safe_load(outputs["compliance_mcp/ybs/pack/thresholds.yaml"])["records"]
    record = next(r for r in native if r["id"] == "ybs-fca-2024")
    for key, field, operator, native_operator in (
        ("policy.native.ybs_young_max_age", "young_age_limit", "le", "young_operator"),
        ("policy.native.ybs_beginning_max_years", "beginning_years_limit", "le", "beginning_operator"),
        ("policy.native.ybs_small_max_income", "small_farmer_income_limit", "lt", "small_operator"),
    ):
        from decimal import Decimal
        setting = settings[key]
        rows = setting["rows"]
        if (setting["kind"] != "adoption" or setting["selector"] != "origination_date"
                or setting["operator"] != operator or len(rows) != 1
                or rows[0]["start"] != "2024-01-01" or rows[0]["end"] != "ongoing"
                or rows[0]["status"] != "known"
                or Decimal(str(rows[0]["value"])) != Decimal(str(record[field]))
                or record[native_operator] != {"le": "lte", "lt": "lt"}[operator]
                or record["effective_start"] != "2024-01-01" or record["effective_end"] is not None):
            raise ValueError(f"native YBS policy differs from registry: {key}")
    return outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    try:
        outputs = projection(ROOT)
        stale = []
        for name, data in sorted(outputs.items()):
            target = ROOT / name
            parents = [ROOT.joinpath(*PurePosixPath(name).parts[:i])
                       for i in range(1, len(PurePosixPath(name).parts))]
            if (target.is_symlink() or any(p.is_symlink() for p in parents)
                    or not target.parent.is_dir()):
                raise ValueError(f"unsafe destination: {name}")
            if not target.is_file() or target.read_bytes() != data:
                if args.write:
                    target.write_bytes(data)
                else:
                    stale.append(name)
        if stale:
            print("stale native projections: " + ", ".join(stale), file=sys.stderr)
            return 1
        print(f"ok: {len(outputs)} historical native pack value files")
        return 0
    except (OSError, ValueError, KeyError) as exc:
        print(f"projection failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
