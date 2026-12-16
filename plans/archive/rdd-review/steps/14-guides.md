---
id: 14-guides
status: done
depends_on: [13-views]
touches:
  - README.md
  - GETTING_STARTED.md
  - docs/README.md
  - docs/suite.md
  - docs/regimes.md
  - docs/kickoff.md
  - docs/design/**
  - docs/traceability.md
  - YBS_CHANGE_CONTROL.md
  - AGENTS.md
  - CLAUDE.md
  - memory/**
  - scripts/check_rdd_docs.py
  - scripts/AGENTS.md
  - tests/test_rdd_docs.py
  - sample_loan_narrative.md
  - sample_loan_results.json
lane: none
gate: python3 scripts/check_rdd_docs.py && PYTHONPATH=tests python3 -m unittest -v test_rdd_docs && python3 scripts/build_indexes.py --check && python3 scripts/check_context.py
requirements: [R4]
claimed_by: codex
claimed_at: "2026-12-16T02:42:47Z"
evidence: Exact offline guide gate, seven documentation tests and local two-role startup smoke passed.
---

# Give business readers the full directory and a path to the executive story

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Lead with the business question and a short paired case. Include the complete directory from regimes.md and direct links to the LOS docs/executive-overview.md and docs/executive-briefing.pptx. Link the suite source and setup guide. Move installation, native review, A2A, optional engines, offline commands, limits, provider opt-in and troubleshooting into GETTING_STARTED or maintained references. Keep the role-view diagram only if useful. Update the suite crosswalk, dated open counts, misleading sample claims and source procedure. Preserve historical audits as dated. Refresh AGENTS, memory and manual and generated indexes. Preserve every provider guard. Use the canonical 18-entry list, plus the separate auditor policy. Align AGENTS, memory, indexes, current docs and any counts with the checked release. Distinguish legacy group counts, known limitations, policy decisions and actual tests. Link the current issue and policy evidence. Preserve dated historical records.

## Acceptance

Validate the directory against actual heading, text and hyperlink targets, both executive links, local links and dates. Include an offline startup smoke test. Label future cross-repo targets pending until verified in the LOS join. Remove any stale claim of complete coverage.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

The [business README](../../../../README.md) and [offline guide](../../../../GETTING_STARTED.md)
now expose the sealed 18-domain directory, the separate audit policy, and the
direct LOS overview and deck targets. Those two publication links remain pending.
A fresh archive and isolated Python environment installed from the offline
cache, authenticated the release and ran the worked HPML check. The named docs
gate passed seven tests. The original protected directory check still reads the
active plan path, so archiving still needs compatible path handling.

### Verified guide and local startup

The exact guide gate passed on `64aa640c`, including seven documentation
tests, the regenerated scripts index and the context check. The
documented offline child process ran both roles against the installed
Foundation 1.1 release and verified their shared commitments. Both
executive artifacts exist in local LOS integration history. Their
publication links remain pending.
