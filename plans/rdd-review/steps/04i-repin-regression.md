---
id: 04i-repin-regression
status: done
depends_on: [04h-ybs-dispatch]
touches:
  - docs/rdd-mapping.csv
  - tests/test_review_wire.py
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_rdd_coverage test_review_wire && python3 scripts/import_rdd.py --check
requirements: [R3]
claimed_by: codex cli-default
claimed_at: "2026-12-14T14:02:14Z"
evidence: gate passed 2026-12-14 (driver-verified)
---

# Restore test discovery with the installed Foundation release

Record the acquired borrower-rights designation and flood-escrow asset
settings in the coverage mapping. Preserve the frozen candidate receipt,
and retain holds for incomplete current reader and authority proofs.

Run the 1.1 installation tests from a checkout that already contains a
verified 1.1 bundle, including when the operator export is absent from the
environment. Use the exact independently checked pair from the checkout to
form an isolated valid export root for the installer. Preserve the
explicit operator-supplied export path and its revision and digest
requirements. Keep the release verifier and test assertions active.

Pass existing coverage and wire tests using the installed pair. Replay
the wire tests with the explicit checked 1.1 witness as a separate case.
