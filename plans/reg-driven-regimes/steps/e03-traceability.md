---
id: e03-traceability
status: done
depends_on: [r04-code-citations]
touches:
  - docs/traceability.md
lane: none
gate: python3 scripts/trace_spec.py --matrix --check
requirements: [R10]
agent: script
run: python3 scripts/trace_spec.py --matrix
claimed_by: script cli-default
claimed_at: "2026-12-10T23:27:47Z"
evidence: gate passed 2026-12-10 (driver-verified)
---

# Write the traceability file of all regimes

A script does this step. It runs the trace of each regime and writes `docs/traceability.md`: one row for each requirement, with its basis, mark, citations, tested outcomes and the IDs of the loan origination specification.

## Do not change

- The file by hand. It is generated.

## Done when

- The gate prints `ok   docs/traceability.md is current`.

## Record

The driver records the evidence when the gate passes.

## Resume notes

(none)
