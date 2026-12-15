"""Read HPML reference data from the authenticated local Foundation release."""
from __future__ import annotations

from datetime import date
import hashlib
import json
from pathlib import Path
import re
from xml.etree import ElementTree
from zipfile import ZipFile

from compliance_common.suite_data import _file, verify_release

ROOT = Path(__file__).resolve().parents[2]
NS = {"x": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
SPREAD_KEY = "hpml.rate_spread_thresholds"
SPREAD_THRESHOLDS = ("first_lien_at_or_below_limit", "first_lien_above_limit", "subordinate_lien")


def release_settings():
    """Verify the whole installed bundle before consuming its projection."""
    lock = verify_release(ROOT)
    projection = json.loads((ROOT / "suite_data/projections/compliance.json").read_bytes())
    return lock, {item["key"]: item for item in projection["settings"]}


def select(settings, key, when):
    matches = [row for row in settings[key]["rows"]
               if row["status"] == "known" and row["start"] <= when.isoformat() < row["end"]]
    return matches[0] if len(matches) == 1 else None


def march_spread_assumption(lock, settings, when):
    """Admit the three matched numeric assumptions for the named fixture."""
    manifest_raw = _file(ROOT / "suite_data/manifest.json")
    if hashlib.sha256(manifest_raw).hexdigest() != lock["manifest_sha256"]:
        raise ValueError("scenario manifest changed")
    relative = "projections/march-2027-synthetic.json"
    entries = [entry for entry in json.loads(manifest_raw)["core"]["files"] if entry["path"] == relative]
    raw = _file(ROOT / "suite_data" / relative)
    if len(entries) != 1 or entries[0]["bytes"] != len(raw) or entries[0]["sha256"] != hashlib.sha256(raw).hexdigest():
        raise ValueError("scenario projection changed")
    scenario = json.loads(raw)
    if (
        scenario["scenario_id"] != "march-2027-synthetic"
        or scenario["status"] != "synthetic_assumption"
        or (scenario["start"], scenario["end"]) != ("2027-03-01", "2027-04-01")
        or not scenario["start"] <= when.isoformat() < scenario["end"]
    ):
        raise ValueError("scenario date or identity mismatch")
    if select(settings, SPREAD_KEY, when) is not None:
        return settings
    rows = [row for row in scenario["rows"] if row["key"] == SPREAD_KEY]
    if len(rows) != len(SPREAD_THRESHOLDS):
        raise ValueError("incomplete synthetic spread thresholds")
    projected = {row["value_pointer"]: row for row in rows}
    setting = settings[SPREAD_KEY]
    original = next(row for row in setting["rows"] if row["id"] == rows[0]["source_row_id"])
    registry_raw = _file(ROOT / "suite_data/config/lending.json")
    registry_entries = [entry for entry in json.loads(manifest_raw)["core"]["files"] if entry["path"] == "config/lending.json"]
    if len(registry_entries) != 1 or registry_entries[0]["sha256"] != hashlib.sha256(registry_raw).hexdigest():
        raise ValueError("scenario source registry changed")
    registry = next(item for item in json.loads(registry_raw)["settings"] if item["key"] == SPREAD_KEY)
    source = next(row for row in registry["rows"] if row["id"] == original["id"])
    if original != source:
        raise ValueError("consumer spread differs from the source registry")
    for key in SPREAD_THRESHOLDS:
        row = projected["/" + key]
        if (
            row["value"] != original["value"][key]
            or row["source_row_id"] != original["id"]
            or row["source_reference"] != source.get("reference", registry["reference"])
            or (row["source_start"], row["source_end"]) != (original["start"], original["end"])
            or row["selector"] != "rate_set_date"
            or row["scope"] != "hpml"
            or "compliance" not in row["consumers"]
        ):
            raise ValueError("synthetic spread differs from its verified source row")
    assumed = dict(original, id="march-synthetic-" + original["id"], start=scenario["start"], end=scenario["end"])
    return {**settings, SPREAD_KEY: {**setting, "rows": [*setting["rows"], assumed]}}


def apor_observation_unavailable(table_date):
    """Honor the release's explicit hold on the February 2027 observation."""
    index = json.loads((ROOT / "suite_data/authorities/index.json").read_bytes())
    matches = [item for item in index.get("requests", []) if item.get("request_id") == "apor-2027-02"]
    if len(matches) != 1:
        raise ValueError("ambiguous APOR acquisition record")
    return table_date[:7] == "2027-02" and matches[0].get("status") != "acquired"


def county_limit(settings, when: date, state: str, county: str, units: int):
    """Return one released FHFA county/unit value, or None for unavailable evidence."""
    if not isinstance(state, str) or not re.fullmatch(r"[0-9]{2}", state):
        return None
    if not isinstance(county, str) or not re.fullmatch(r"[0-9]{3}", county) or type(units) is not int or units not in range(1, 5):
        return None
    row = select(settings, "hpml.fhfa.county_limits", when)
    if row is None:
        return None
    digest = row["value"]["sha256"]
    if not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise ValueError("invalid county table digest")
    path = ROOT / "suite_data/authorities/objects" / digest
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("county table digest mismatch")
    with ZipFile(path) as workbook:
        shared = ElementTree.fromstring(workbook.read("xl/sharedStrings.xml"))
        strings = ["".join(node.itertext()) for node in shared]
        sheet = ElementTree.fromstring(workbook.read("xl/worksheets/sheet1.xml"))
    rows = sheet.findall("x:sheetData/x:row", NS)

    def cells(element):
        result = {}
        for cell in element.findall("x:c", NS):
            value = cell.find("x:v", NS)
            if value is not None:
                col = re.match(r"[A-Z]+", cell.attrib["r"]).group()
                result[col] = strings[int(value.text)] if cell.get("t") == "s" else value.text
        return result

    headers = cells(rows[1])
    expected = {"A": "FIPS State Code", "B": "FIPS County Code", "F": "One-Unit\nLimit",
                "G": "Two-Unit\nLimit", "H": "Three-Unit\nLimit", "I": "Four-Unit\nLimit"}
    if any(headers.get(key) != value for key, value in expected.items()):
        raise ValueError("unexpected FHFA county table headers")
    matches = [c for c in map(cells, rows[2:]) if c.get("A") == state and c.get("B") == county]
    if len(matches) != 1:
        return None
    value = matches[0].get("FGHI"[units - 1], "")
    if not value.isdigit() or int(value) <= 0:
        raise ValueError("invalid FHFA county limit")
    return {"value": int(value), "row": row["id"], "sha256": digest}


def review_lender_policies(case):
    """Select each lender policy at its own recorded event; retain sibling holds."""
    from compliance_common.rdd_continuity import select_setting_with_continuity

    policies = (
        ('lender.d09.default_exemption', 'review_date', 'no default claim'),
        ('lender.d09.independent_exception_support', 'review_date', 'dated independently reviewed evidence for selected exception'),
        ('lender.d09.qm_separate', 'review_date', 'separate QM determination'),
        ('lender.d09.historic_replay', 'review_date', 'retain valid dated historical scenarios'),
        ('lender.d10.apor_product_date', 'review_date', 'document comparable product and table date'),
        ('lender.d10.property_area_units', 'review_date', 'verified applicable area and unit count'),
        ('lender.d10.rate_set_limit', 'rate_set_date', 'limit at rate set'),
        ('lender.d10.consummation_principal', 'consummation_date', 'principal at consummation'),
        ('lender.d10.verified_sources', 'review_date', 'verified annual source and no arbitrary override'),
    )
    results = {}
    for key, clock, expected in policies:
        result = {'status': 'review', 'reason': 'evidence_gap', 'event_field': clock}
        try:
            selected = select_setting_with_continuity(ROOT, key, case[clock])
            if selected and selected['value'] == expected:
                result = {'status': 'available', 'event_field': clock, 'row': selected['row'],
                          'policy_application': 'not_evaluated'}
            elif selected:
                result['reason'] = 'unsupported_policy'
        except (KeyError, TypeError, ValueError):
            pass
        results[key] = result
    return results
