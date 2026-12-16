---
id: 11b-poc-reconcile
status: done
depends_on: [04i-repin-regression]
touches:
  - docs/rdd-candidate-deltas.json
  - docs/rdd-demo-assumptions.md
  - docs/rdd-issues.csv
  - docs/rdd-issues.json
  - docs/rdd-issues.md
  - scripts/check_rdd_coverage.py
  - scripts/check_rdd_demo_domains.py
  - scripts/check_rdd_issues.py
  - tests/test_rdd_coverage.py
  - tests/test_rdd_demo_domains.py
  - tests/test_rdd_issues.py
  - tests/test_auditor_evaluator.py
  - compliance_mcp/auditor/rules.py
lane: none
gate: python3 scripts/check_rdd_coverage.py --poc-report && python3 scripts/check_rdd_issues.py && python3 scripts/check_rdd_demo_domains.py && PYTHONPATH=tests python3 -m unittest -v test_rdd_coverage test_rdd_issues test_rdd_demo_domains test_rdd_auditor
requirements: [R2, R5]
claimed_by: operator
claimed_at: "2026-12-14T14:58:36Z"
evidence: "Exact gate passed 2026-12-14. 24 tests and all 323 issue IDs."
---

# Reconcile the evidence-backed demonstration inventory

Account for each of the 323 issue seeds against the actual native
file and exact heading. Preserve the original disposition while
recording the observed native status and unresolved suite work.
Validate the released comparison fixtures with real native readers
and report missing cases separately. Account for all unreviewed
candidate identities and retain setting and duty holds in the
checked PoC receipt. Publish assumptions with each source and scope.

The complete family reconciliation and its strict gate remain in
[11-reconcile](11-reconcile.md). A measured held candidate does
not attest to a reader, legal interpretation or implemented control.

The merged census accounts for 1,803 unreviewed candidate identities
and 2,898 occurrences. The 235 Compliance setting holds and 845
suite duty holds remain visible. The standalone native replay matched
36 complete and changed targets and validated 18 missing slots.
Four separate synthetic D20 amount probes exercised match, conflict,
different source version and missing evidence. Strict coverage
continues to require reconciliation.
