"""Read HPML reference data from the authenticated local Foundation release."""
from __future__ import annotations

from datetime import date
import hashlib
import json
from pathlib import Path
import re
from xml.etree import ElementTree
from zipfile import ZipFile

from compliance_common.suite_data import verify_release

ROOT = Path(__file__).resolve().parents[2]
NS = {"x": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def release_settings():
    """Verify the whole installed bundle before consuming its projection."""
    lock = verify_release(ROOT)
    projection = json.loads((ROOT / "suite_data/projections/compliance.json").read_bytes())
    return lock, {item["key"]: item for item in projection["settings"]}


def select(settings, key, when):
    matches = [row for row in settings[key]["rows"]
               if row["status"] == "known" and row["start"] <= when.isoformat() < row["end"]]
    return matches[0] if len(matches) == 1 else None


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
