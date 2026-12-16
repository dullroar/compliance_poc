"""Fields and provenance for a joined VMI application receipt."""

VMI_DOMAIN = "vmi"
VMI_APPLICATION_DATE = "/supplement/application_date"


def matches_receipt(evidence, day, request_ref, as_of, zone, effective, recorded):
    """Check the source, scope and local date of an independently recorded receipt."""
    return (
        evidence["subject_ref"] == request_ref
        and evidence["source_type"] == "record"
        and evidence["event"] == "receipt"
        and evidence["purpose"] == "other"
        and evidence["meaning"] == "other"
        and evidence["unit"] == "date"
        and effective <= recorded <= as_of
        and effective.astimezone(zone).date().isoformat() == day
    )
