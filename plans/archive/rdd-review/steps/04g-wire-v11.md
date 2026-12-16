---
id: 04g-wire-v11
status: done
depends_on: [03a-repin-foundation, 04f-native-dispatch]
touches:
  - compliance_common/suite_data.py
  - compliance_common/review_wire.py
  - tests/test_suite_import.py
  - tests/test_review_wire.py
  - tests/test_review_dispatch.py
lane: none
gate: test -n "$RDD_REVIEW_V11_BUNDLE" && PYTHONPATH=tests python3 -m unittest -v test_suite_import test_review_wire test_review_dispatch test_hpml_evaluator
requirements: [R3]
claimed_by: codex cli-default
claimed_at: "2026-12-14T13:20:52Z"
evidence: gate passed 2026-12-14 (driver-verified)
---

# Verify both review contract versions against the installed release

Admit the explicitly reviewed Foundation 1.1 version through the
native importer. Preserve legacy 1.0 verification. Choose request and
response schemas by the verified release and supported wire version.
Check exact approved schema hashes. Retain HPML behavior, all role
and comparison restrictions and single-domain failure isolation.

Validate a YBS-only typed supplement through the normal wire validator.
Verify shapes, exact amounts and bounds, subject, source and dates,
unique namespaced field provenance, chronology, the committed request
digest and both role projections. Exclude age, birth dates, protected
values and raw source records. Keep YBS evaluation under review until
the native evidence adapter and treatment are verified.

Use the lead's trusted local 1.1 artifact and its revision and lock
digest. Exercise the actual importer, the released golden exchanges,
historical 1.0 replay, altered schemas, mismatched versions and missing
or invalid proof. Keep the original 12-engine integration gate.
