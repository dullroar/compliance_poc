"""Check a single recorded location and amount for the optional HPML exchange."""

COUNTY_FIELDS = ("/supplement/property_state_fips", "/supplement/property_county_fips")


def matches_limit_receipts(case, evidence, zone, as_of, parse_instant):
    """Bind the native unit count and limit to the dated location receipt."""
    fields = dict.fromkeys(COUNTY_FIELDS, "none")
    fields.update({"/units": "count", "/applicable_conforming_limit": "USD"})
    rows = {item["field"]: item for item in evidence if item["domain"] == "hpml" and item["field"] in fields}
    if set(rows) != set(fields) or case["lien_position"] != "first":
        return False
    amount = case.get("applicable_conforming_limit")
    if case.get("units") not in (1, 2, 3, 4) or amount is None or amount != int(amount):
        return False
    versions = set()
    for path, item in rows.items():
        effective = parse_instant(item["effective_at"])
        recorded = parse_instant(item["recorded_at"])
        if (item["source_type"], item["event"], item["meaning"], item["unit"], item["purpose"]) != (
            "record", "rate_set", "other", fields[path], "consumer"
        ) or not effective <= recorded <= as_of or effective.astimezone(zone).date().isoformat() != case["rate_set_date"]:
            return False
        versions.add((item["subject_ref"], item["source_ref"], item["source_version"], effective, recorded))
    return len(versions) == 1


def extend_native_case(case, entry):
    """Attach location from an entry already validated by the wire reader."""
    location = entry.get("supplement")
    return case if location is None else {**case, **location}
