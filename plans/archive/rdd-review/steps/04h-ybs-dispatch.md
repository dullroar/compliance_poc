---
id: 04h-ybs-dispatch
status: done
depends_on: [03b-repin-review-wire]
touches:
  - compliance_common/review.py
  - compliance_mcp/ybs/current.py
  - compliance_mcp/ybs/wire.py
  - tests/test_ybs_wire.py
  - tests/test_review_dispatch.py
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_ybs_wire test_review_dispatch test_ybs_evaluator
requirements: [R3]
claimed_by: codex cli-default
claimed_at: "2026-12-14T13:37:02Z"
evidence: gate passed 2026-12-14 (driver-verified)
---

# Evaluate verified typed YBS evidence with the native policy

Use the checked 1.1 request and exact provenance already validated by
04g. Convert the typed input to the current native YBS evidence shape.
Preserve subject and source identity, exact numeric semantics and the
shared input digest. Run the existing deterministic evaluator and
verify its bundle marker and registry bytes. Keep recorded legal and
policy holds, missing proof, pre-adoption scope and the intentionally
untransferred Young evidence explicit. Preserve old standalone paths.

Prove exact amount and ownership behavior, equivalent decimal input,
boundaries, missing, conflicting, wrong-version and changed-release
cases, the actual native decision ID and isolation from HPML and the
other domain slots. Use minimized synthetic fixtures and the offline
native evaluator. Actual LOS source authorship remains a separate proof.
