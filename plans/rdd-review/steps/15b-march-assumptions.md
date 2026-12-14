---
id: 15b-march-assumptions
status: done
depends_on: [15a-poc-offline]
touches:
  - docs/rdd-demo-assumptions.md
  - compliance_mcp/march_diagnostic.py
  - compliance_mcp/auditor/march_wire.py
  - tests/test_march_auditor_wire.py
  - tests/test_march_diagnostic.py
  - tests/test_review_dispatch.py
lane: none
gate: test -n "${RDD_MARCH_BUNDLE:-}" && test -n "${RDD_MARCH_REVISION:-}" && test -n "${RDD_MARCH_LOCK_SHA256:-}" && python3 scripts/import_rdd.py --check && python3 scripts/project_rdd.py --check && PYTHONPATH=tests python3 -m unittest -v test_march_diagnostic test_march_auditor_wire test_review_dispatch test_review_process
requirements: [R3, R5]
agent: operator
claimed_by: operator
claimed_at: "2026-12-14T16:53:00Z"
evidence: "Exact pinned March gate passed 24 tests, including native role response, D20 presence, changed inputs and missing evidence."
---

# Verify March assumptions with exact source provenance

Run the diagnostic only against the independently pinned March
projection. Check the ordinary and opted-in HPML paths. Verify
normal, changed and missing loan facts for the three diagnostic
readers. Keep source dates and case assumptions visible. Verify
the actual reviewer process with providers disabled.

Set `RDD_MARCH_BUNDLE` to the independently verified bundle directory.
Set `RDD_MARCH_REVISION` to
`af2ac41293de11b5ca9efdbb37f753f1e1826935` and
`RDD_MARCH_LOCK_SHA256` to
`9cb23b7a47e86d4ea260634ff69b21ecdff5207c5ab7271e383309c3b189f020`.

The local joined HTTP witness used clean reviewer revision
`e39d194dec13d3c3709f9cfea752b2922b0a28a9`. The native HPML
spread result and auditor missing-agent rule are both committed
in the two role responses. The auditor ran without a verified
same-fact pair of domain inputs.

The [strict reconciliation](11-reconcile.md) and
[complete offline review](15-offline.md) still own release-wide acceptance.
