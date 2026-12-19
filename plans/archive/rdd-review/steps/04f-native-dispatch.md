---
id: 04f-native-dispatch
status: done
depends_on: [04b-hpml, 04c-ybs, 04e-wire-response]
touches:
  - compliance_common/review.py
  - tests/test_review_dispatch.py
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_review_dispatch test_review_wire test_regime_registry test_hpml_evaluator
requirements: [R3]
claimed_by: codex cli-default
claimed_at: "2026-12-14T03:35:34Z"
evidence: gate passed 2026-12-14 (driver-verified)
---

# Run supported native evaluators on verified requests

Extract the internal native dispatch portion of [12-engine](12-engine.md).
Keep its original public command, role, audit and complete accounting gates.
This step provides internal records only. It owns no provider, CLI, role
selection, response serialization or native pack changes.

Validate the installed release and bounded request through 04d before
dispatch. Compare the actual registered domains with the released
directory and retain its fixed order. Use explicit native routes that
read the verified release. Run HPML through its current evaluator with
admitted exact values. Carry the native decision and evaluator IDs,
pack identity, release and real outcomes forward for the existing
deterministic assembly. Keep missing, not-run, unsupported and runtime
failure reasons scoped to the corresponding domain. Redact exceptions.
The current wire does not carry the separate typed YBS proof. Hold that
route and other unproved routes as unavailable or missing proof with a
specific reason. Use the existing decision for each successful call.

Prove a real HPML scoped result and its missing-source result through
checked released requests. Verify exact fractional values, release
identity, separate handling for missing or unsupported inputs, unknown
or duplicate domain rejection and failure without a traceback or case
leakage. Confirm unchanged wire, registry and HPML behavior. Run without
provider, external network or launcher services. Avoid coercion that loses
numeric precision. Where a native route cannot preserve a field, keep a
scoped hold and record its follow-up in the step notes.

## Resume notes

- The current route is HPML. YBS needs separate typed current evidence that
  the released request does not carry. Other routes need a verified current
  release path before dispatch. The 12-engine step owns those follow-ups.
- HPML fractional APR, APOR and principal pass as canonical Decimal values.
  Other fractional HPML paths remain held until their native paths are proved.
  The current HPML source and pricing-product holds remain in its decision.
- An active native trace hook prevents evaluation. The one-shot command must
  use a minimal inherited environment. This internal guard does not isolate an
  unrelated concurrent caller changing process globals.
