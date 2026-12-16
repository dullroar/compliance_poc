"""Reconcile the auditor's dated engineering reference against the native pack."""

import json
from datetime import date

from compliance_common.pack import REPO_ROOT, load_yaml
from compliance_common.suite_data import historical_source, verify_release


def _leaves(value, path):
    if isinstance(value, dict):
        for key, child in value.items():
            yield from _leaves(child, (*path, key))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from _leaves(child, (*path, str(index)))
    else:
        yield {"field": ".".join(path), "value": value}


def check_native_reference(recorded_date):
    """Return matched row IDs for the local engineering snapshot, or hold.

    Uses the recording date of the reference. This check neither selects a
    loan-event rule nor projects these source data into a future review period.
    """
    paths = {
        "reference.audit.native_expected_agents": (
            "native_expected_agents", "pack-auditor-thresholds", ("expected_agents",),
        ),
        "reference.audit.native_lender_kind": (
            "native_auditor_lender_kind", "pack-auditor-audit-policy", ("related_facts", "lender_kind"),
        ),
        "reference.audit.native_regz_categories": (
            "native_auditor_regz_categories", "pack-auditor-audit-policy",
            ("related_facts", "regulation_z_coverage", "covered_classifications"),
        ),
    }
    manifest_path = "compliance_mcp/auditor/pack/manifest.yaml"
    try:
        day = date.fromisoformat(recorded_date)
        if day.isoformat() != recorded_date:
            return None
        release = verify_release(REPO_ROOT)
        registry = json.loads((REPO_ROOT / "suite_data/config/lending.json").read_bytes())["settings"]
        manifest = load_yaml(REPO_ROOT / manifest_path)
        native, row_ids = {}, {}
        for key, (scope, alias, field_path) in paths.items():
            matches = [setting for setting in registry if setting["key"] == key]
            if len(matches) != 1:
                return None
            setting = matches[0]
            if (setting["scope"], setting["reference"], setting["selector"], setting["type"], setting["kind"],
                    "compliance" in setting["consumers"]) != (
                    scope, alias, "recorded_date", "table", "reference_data", True):
                return None
            rows = [row for row in setting["rows"] if date.fromisoformat(row["start"]) <= day
                    and (row["end"] == "ongoing" or day < date.fromisoformat(row["end"]))]
            if len(rows) != 1 or rows[0]["status"] != "known" or not rows[0]["id"]:
                return None
            if alias not in native:
                sources = [source for source in manifest["sources"] if source["id"] == alias]
                if len(sources) != 1:
                    return None
                source = sources[0]
                archived = historical_source(REPO_ROOT, manifest_path, source)
                current = REPO_ROOT / source["local_path"]
                if current.is_symlink() or archived.read_bytes() != current.read_bytes():
                    return None
                native[alias] = load_yaml(archived)
            value = native[alias]
            for component in field_path:
                value = value[component]
            if field_path == ("related_facts", "lender_kind"):
                value = {field: value[field] for field in ("brr_case.lender_kind", "elig_case.lender_kind",
                         "llim_case.lender_kind", "terr_case.lender_kind", "cev_case.lender_is_system_institution")}
            expected = sorted(_leaves(value, field_path), key=lambda leaf: leaf["field"])
            observed = sorted(rows[0]["value"], key=lambda leaf: leaf["field"])
            if not expected or observed != expected:
                return None
            row_ids[key] = rows[0]["id"]
        return {"bundle_id": release["bundle_id"], "recorded_date": recorded_date, "rows": row_ids}
    except (KeyError, TypeError, ValueError, OSError):
        return None
