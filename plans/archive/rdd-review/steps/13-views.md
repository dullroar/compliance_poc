---
id: 13-views
status: done
depends_on: [12-engine]
touches:
  - orchestrator/los_review.py
  - compliance_common/review_views.py
  - compliance_common/templates/report.py
  - compliance_common/templates/loan_officer.py
  - compliance_common/templates/examiner.py
  - docs/rdd-mapping.csv
  - docs/rdd-evidence/**
  - tests/test_review_views.py
  - tests/test_review_process.py
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_review_views && PYTHONPATH=tests python3 -m unittest -v test_review_process && PYTHONPATH=tests python3 scripts/check_wording.py --all
requirements: [R3]
claimed_by: codex
claimed_at: "2026-12-16T02:41:36Z"
evidence: Exact offline view gate passed 4 view tests, 11 real process tests and all 19 wording checks on 3e4a5714. Strict coverage passed.
---

# Return only the requested narrative

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Complete python -m orchestrator.los_review. Use the existing sheet, finding lines, grounding guards and report.regime_view. Produce a short role-specific overview plus expandable items. Deduplicate requests with the same subject and evidence. Expose only the appropriate projection. Keep F1–F6, explicit overflow and all rule identifiers. Do not send raw decision records. Validate final JSON before writing stdout. Define nonzero exit behavior and sanitized errors. Use the same directory in standalone full-file reports and joined narratives. Preserve requested subsets in standalone mode. Keep an expandable roster with reason and primary citation, plus the policy auditor apart. No unauthorized details in abbreviated results.

## Acceptance

Invoke a real child process in tests for both roles. Compare against positive and adversarial release examples. Reject field injection, malformed output and unsupported roles. Check provenance and dollars exactly. Verify no protected monitoring data, staff-only details in the FSO view, combined report, provider request or raw logs. Assert exact order, expansion, URLs, independence of split results and equal evidence digest for both roles.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

The accepted counteroffer example exposes distinct TRID and ECOA receipt
observations in the examiner view. It sends their common commitment to the
loan officer. The synthetic booked auditor receives all evaluated siblings
and accounts for held inputs. Active evaluator failures and held inputs
retain separate native dispositions. The original gate still owns the
full role and domain matrix.

### Coverage continuity · 2026-12-15

Because `orchestrator/los_review.py`, `compliance_common/review_views.py`, and `compliance_common/templates/*.py` are scanned by `scripts/check_rdd_coverage.py`, after editing those files refresh `docs/rdd-evidence/rdd-structural-plumbing.json` (if changed) and any affected file-level `current_delta_cohort` receipt(s) in `docs/rdd-mapping.csv` / `docs/rdd-evidence/` citing `source_step: "13-views"` and `test: "tests/test_review_views.py"`, and confirm `python3 scripts/check_rdd_coverage.py --strict` still exits 0 so `15-offline` stays green.

### Verified role views

The sealed v1.1 wire carries the full ordered domain disposition list,
a separate auditor, bounded role summaries, grounded examiner findings
and generic officer actions. The local child tests verify the role
projections, source-backed HPML finding, exact input and output
commitments, held domains and sanitized invalid requests.

Use `build_report(results, include_directory=True)` for the expandable
standalone roster. It verifies the sealed directory, honors requested
subsets and gives a primary authority link, recorded result and
explicit finding overflow for each included regime. The policy auditor
appears separately. The existing default report layout and findings
assembly are preserved.

The exact view, child process and wording gate and strict coverage
passed on `3e4a5714`. The protected standalone report assembly
tests also passed during focused verification.
