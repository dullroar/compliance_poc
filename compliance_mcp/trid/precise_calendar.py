"""Select authenticated annual Regulation Z precise business-day dates."""

from datetime import date
import json

from compliance_common.pack import EvaluatorValidationError, REPO_ROOT
from compliance_common.suite_data import verify_release

SETTING = "trid.precise.legal_holidays"
SOURCE = "ecfr-12-cfr-1026-supplement-i-2026-12-10"


def released_calendar(expected_bundle):
    """Return a predicate and the annual row IDs it actually consults."""
    lock = verify_release(REPO_ROOT)
    if lock["bundle_id"] != expected_bundle:
        raise EvaluatorValidationError("native TRID calendar release mismatch")
    registry = json.loads((REPO_ROOT / "suite_data/config/lending.json").read_bytes())["settings"]
    projection = json.loads((REPO_ROOT / "suite_data/projections/compliance.json").read_bytes())["settings"]
    configured = [item for item in registry if item["key"] == SETTING]
    projected = [item for item in projection if item["key"] == SETTING]
    fields = ("kind", "scope", "selector", "type", "unit")
    expected = ("interpretation", "trid_precise_business_day", "event_date", "calendar", "none")
    if len(configured) != 1 or len(projected) != 1:
        raise EvaluatorValidationError("native TRID calendar setting unavailable")
    item = configured[0]
    if (tuple(item[name] for name in fields) != expected
            or any(item[name] != projected[0][name] for name in (*fields, "rows"))
            or item["reference"] != SOURCE or "compliance" not in item["consumers"]):
        raise EvaluatorValidationError("native TRID calendar setting mismatch")

    holidays_by_year = {}
    used_rows = {}

    def is_business_day(day):
        if day.year not in holidays_by_year:
            start = date(day.year, 1, 1).isoformat()
            end = date(day.year + 1, 1, 1).isoformat()
            selected = [row for row in item["rows"] if row["start"] <= day.isoformat()
                        and (row["end"] == "ongoing" or day.isoformat() < row["end"])]
            if (len(selected) != 1 or selected[0]["start"] != start or selected[0]["end"] != end
                    or selected[0]["status"] != "known" or not selected[0]["id"]
                    or selected[0].get("reference", SOURCE) != SOURCE):
                raise EvaluatorValidationError("native TRID calendar year unavailable")
            row = selected[0]
            dates = row["value"]
            if not isinstance(dates, list) or not dates:
                raise EvaluatorValidationError("native TRID holiday dates unavailable")
            parsed = [date.fromisoformat(value) for value in dates]
            if (len(set(parsed)) != len(dates)
                    or any(value.year != day.year or value.isoformat() != raw
                           for value, raw in zip(parsed, dates))):
                raise EvaluatorValidationError("native TRID calendar dates invalid")
            holidays_by_year[day.year] = set(parsed)
            used_rows[day.year] = row["id"]
        return day.weekday() != 6 and day not in holidays_by_year[day.year]

    return is_business_day, used_rows
