"""Select the released VMI dwelling limit for a validated joined application."""
from __future__ import annotations

from datetime import date
import os
from pathlib import Path

from compliance_common.pack import as_date
from compliance_common.suite_data import _file, _json, _sha, verify_release

from .rules import COVERAGE_FACTS, _evaluate_vmi

ROOT = Path(__file__).resolve().parents[2]
KEY = "vmi.dwelling.maximum_units"
REFERENCE = "ecfr-12-cfr-1002-13-2026-10-07"
SCOPE = "regulation_b_monitoring_dwelling"
SELECTOR = "application_date"


def _document(payload, manifest, name):
    entries = [row for row in manifest["core"]["files"] if row["path"] == name]
    raw = _file(payload / name)
    if len(entries) != 1 or len(raw) != entries[0]["bytes"] or _sha(raw) != entries[0]["sha256"]:
        raise ValueError("VMI release evidence changed")
    return _json(raw)


def _setting(settings):
    matches = [setting for setting in settings if setting["key"] == KEY]
    if len(matches) != 1:
        raise ValueError("VMI dwelling setting is unavailable or ambiguous")
    return matches[0]


def _select(setting, day):
    rows = [row for row in setting["rows"] if row["start"] <= day.isoformat() < row["end"]]
    if len(rows) > 1:
        raise ValueError("VMI dwelling threshold is ambiguous")
    return rows[0] if rows and rows[0]["status"] == "known" else None


def release_threshold(day, *, march_fixture=False):
    lock = verify_release(ROOT)
    payload = ROOT / "suite_data"
    manifest_raw = _file(payload / "manifest.json")
    if _sha(manifest_raw) != lock["manifest_sha256"]:
        raise ValueError("VMI release manifest changed")
    manifest = _json(manifest_raw)
    registry = _document(payload, manifest, "config/lending.json")
    projection = _document(payload, manifest, "projections/compliance.json")
    setting = _setting(registry["settings"])
    projected = _setting(projection["settings"])
    shared = {"selector": SELECTOR, "scope": SCOPE, "unit": "count", "type": "integer", "kind": "law"}
    if (
        projection["consumer"] != "compliance"
        or "compliance" not in setting["consumers"]
        or setting["reference"] != REFERENCE
        or setting["operator"] != "le"
        or any(setting[field] != value or projected[field] != value for field, value in shared.items())
        or setting["rows"] != projected["rows"]
    ):
        raise ValueError("VMI release selector or scope differs")
    row = _select(setting, day)
    synthetic = row is None and march_fixture and date(2027, 3, 1) <= day < date(2027, 4, 1)
    if synthetic:
        scenario = _document(payload, manifest, "projections/march-2027-synthetic.json")
        row = _select(setting, date(2026, 10, 7))
        if row is None or (
            scenario["scenario_id"], scenario["status"], scenario["start"], scenario["end"]
        ) != ("march-2027-synthetic", "synthetic_assumption", "2027-03-01", "2027-04-01"):
            raise ValueError("VMI March assumption is unavailable")
        records = [item for item in scenario["rows"] if item["key"] == KEY]
        expected = {
            "consumers": setting["consumers"],
            "key": KEY,
            "scope": SCOPE,
            "selector": SELECTOR,
            "source_end": row["end"],
            "source_reference": REFERENCE,
            "source_row_id": row["id"],
            "source_start": row["start"],
            "unit": setting["unit"],
            "value": row["value"],
            "value_pointer": "",
        }
        if records != [expected]:
            raise ValueError("VMI March assumption does not match the historical source")
    if row is None:
        return None
    limit = int(row["value"])
    if limit < 1 or str(limit) != row["value"]:
        raise ValueError("VMI dwelling threshold is invalid")
    return lock["bundle_id"], row["id"], limit, synthetic


def evaluate_wire(case, supplement, *, march_fixture=False):
    """Evaluate application coverage without reading monitoring records."""
    day = as_date(supplement["application_date"], SELECTOR)
    if day > as_date(case["evaluation_date"], "evaluation_date"):
        raise ValueError("VMI evaluation predates application receipt")
    release = release_threshold(day, march_fixture=march_fixture)
    if release is None:
        return None
    fields = {"case_id", "evaluation_date", *COVERAGE_FACTS}
    minimized = {field: value for field, value in case.items() if field in fields}
    return _evaluate_vmi(minimized, application_day=day, release=release)


def dispatch_wire(entry, request, march_fixture):
    """Run the application-date route only with its typed receipt."""
    if "supplement" not in entry:
        return {"domain": "vmi", "state": "missing_proof", "reason": "not_recorded"}
    if os.environ.get("COMPLIANCE_RULE_TRACE"):
        return {"domain": "vmi", "state": "unavailable", "reason": "native_trace_active"}
    try:
        synthetic = march_fixture and request["stage"] == "booked" and (
            "2027-03-01" <= request["as_of"][:10] < "2027-04-01"
        )
        decision = evaluate_wire(entry["case"], entry["supplement"], march_fixture=synthetic)
        if decision is None:
            return {"domain": "vmi", "state": "missing_proof", "reason": "stale"}
        selected = [fact["value"] for fact in decision["facts_used"] if fact["field"] == "foundation_bundle_id"]
        if selected != [request["bundle_digest"]]:
            return {"domain": "vmi", "state": "unavailable", "reason": "native_release_mismatch"}
        return {"domain": "vmi", "state": "evaluated", "decision": decision,
                "limitations": ["monitoring_records_restricted"]}
    except Exception:
        return {"domain": "vmi", "state": "unavailable", "reason": "native_evaluation_failed"}
