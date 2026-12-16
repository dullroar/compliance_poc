---
id: 03-projections
status: done
depends_on: [02-pin]
touches:
  - compliance_common/pack.py
  - compliance_common/regulations.py
  - compliance_common/suite_data.py
  - compliance_common/versioning.py
  - builders/sources.yaml
  - builders/sources.lock.yaml
  - builders/sourcing.py
  - builders/build.py
  - scripts/project_rdd.py
  - scripts/AGENTS.md
  - scripts/check_regime_spec.py
  - compliance_mcp/*/pack/**
  - tests/test_rdd_pack.py
  - tests/test_build*.py
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_rdd_pack && PYTHONPATH=tests python3 -m unittest test_pack_load_speed && python3 scripts/project_rdd.py --check && python3 scripts/check_regime_spec.py --all --current
requirements: [R1]
claimed_by: codex cli-default
claimed_at: "2026-12-14T00:27:00Z"
evidence: gate passed 2026-12-14 (driver-verified)
---

# Generate native pack inputs and verify provenance

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Generate the native value files and manifest source paths from the release. Make builders, quote checker and runtime resolve verified aliases, including historical snapshots, raw source formats, authority exports, guidance and issuer dates. Resolve immutable original bytes by exact hash. Resolve the YBS FAQ citation-date discrepancy. Preserve builder drift reporting but prevent a direct builder refresh from becoming a second authority. Keep canonical evidence scoped to the applicable pack, cache by content, avoid needless ID churn and record intentional changes. Build and check projections with python3 scripts/project_rdd.py --write and --check. Rebuild indexes.

## Acceptance

All 19 active packs verify. Double generation is identical. Corrupt bytes, stale output, mismatched alias and conflicting build input fail. Old decisions retain their original references. Do not weaken speed or provenance tests.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

The historical source verifier binds the native pack, source ID, path
and original hash. This also applies to native policy files listed as
pack sources. Keep these references available for replay. Later domain
steps must read current settings from the checked registry and record
their current policy provenance. If a new generated pack source is
needed, verify its exact projected bytes before using its hash.

The first projection preserves the sealed native value files. It
checks the three dated YBS threshold values against the ongoing
institution adoption. It does not extend the dated FCA guidance or
prove that the other mapped registry values change native behavior.
The inventory and domain steps own that reader proof.
