---
id: 04e-wire-response
status: done
depends_on: [04d-wire-request]
touches:
  - compliance_common/review_wire.py
  - tests/test_review_wire.py
gate: PYTHONPATH=tests python3 -m unittest -v test_review_wire test_suite_import
lane: none
requirements: [R3]
claimed_by: codex cli-default
claimed_at: "2026-12-14T02:38:04Z"
evidence: gate passed 2026-12-14 (driver-verified)
---

# Check the bounded response and request bindings

Extract the release response-verification portion of the local review
contract. Keep the original 12 and 13 gates and their native and role
requirements. This step validates a supplied response against a supplied
validated request. It does not generate a decision or select a role.

Reuse reviewed wire binding, canonical digests, the installed release
directory and released golden vectors. Validate exact response schema
bytes, identity, role, order, bounded text and disposition consistency.
Check the role-neutral decision digest and eligible evidence links
against the original request. Preserve explicit missing, partial failure
and overflow results. Do not infer a decision from an umbrella or the
auditor. Reject comparisons, mismatched scope or output fields that the
reviewed contract does not allow.

Run genuine released response cases and targeted mutations for role,
scope, domain order, evidence links, digest and unsupported values. Do
not send any data or call an evaluator or provider during verification.
Leave response production and permissions with the original steps.

## Resume notes

None yet.
