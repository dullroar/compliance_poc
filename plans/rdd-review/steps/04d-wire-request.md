---
id: 04d-wire-request
status: done
depends_on: [04a-authorities]
touches:
  - compliance_common/review_wire.py
  - tests/test_review_wire.py
gate: PYTHONPATH=tests python3 -m unittest -v test_review_wire test_suite_import
lane: none
requirements: [R3]
claimed_by: codex cli-default
claimed_at: "2026-12-14T02:31:51Z"
evidence: gate passed 2026-12-14 (driver-verified)
---

# Validate the bounded request against the installed release

Extract the request-validation portion of 12-engine so it can run
while verified native evidence is being prepared. Keep the original
12-engine gate and its role, dispatch and result requirements.

Use the existing offline importer to check the installed release.
Validate the request and native cases against the released schemas
and directory. Match the released Foundation canonical vectors and
validation contract, including input digest, exact decimal, bounds,
domain order, times, privacy, complete field evidence, comparable
meaning and scoped source references. Check digests before a
request could reach an evaluator. Do not resolve an external schema,
import Foundation runtime code, or use a moving sibling checkout.
Avoid returning input values in validation errors.

Prove real released request examples and mutation failures for a
mismatched release, duplicate fields, privacy, scope, evidence date,
unsupported type and noncanonical values. Keep request selection
independent of lender evaluation or new authority. This step owns
no native evaluator, response assembler or executable command.
When the installed release changes, require checked compatibility
against the new release and its vectors before accepting it.

## Resume notes

None yet.
