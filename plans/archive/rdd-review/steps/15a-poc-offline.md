---
id: 15a-poc-offline
status: done
depends_on: [11b-poc-reconcile, 04h-ybs-dispatch]
touches:
  - compliance_common/review.py
  - compliance_common/review_views.py
  - compliance_common/review_wire.py
  - orchestrator/los_review.py
  - tests/test_review_dispatch.py
  - tests/test_review_process.py
lane: none
gate: python3 scripts/import_rdd.py --check && python3 scripts/project_rdd.py --check && python3 scripts/check_rdd_coverage.py --poc-report && python3 scripts/check_rdd_issues.py && PYTHONPATH=tests python3 -m unittest -v test_review_process test_review_dispatch test_review_wire test_mcp_dependency_compat
requirements: [R3, R4]
claimed_by: operator
claimed_at: "2026-12-14T14:58:36Z"
evidence: "Exact offline PoC gate passed 2026-12-14. 38 tests in the pinned local environment."
---

# Verify the bounded offline reviewer for the joined demonstration

Use a clean matching checkout and isolated interpreter with live
flags and provider credentials absent. Validate both requested
role responses against the installed Foundation contract. Commit
actual native evaluations to the decision digest, preserve explicit
limitations and redact absent, unrelated or protected evidence.

Provide the exact revision and interpreter to the LOS operator.
The release-wide full suite and strict acceptance remain in
[15-offline](15-offline.md).

The actual child evaluated synthetic current HPML and YBS cases for
both roles, with identical decision commitments and role-scoped
views. Independent Foundation assembly reproduced both commitments.
The tests covered bad schema, unavailable evidence, mismatched
product provenance and fixed-rate-only adaptation. Other current
native slots and paired auditor comparisons remain limited.

The complete offline discovery diagnostic also ran all 2,249 tests
in six module shards on reviewer revision
`83bb3b7cc4dee735931a4845aa985db19380018f`, with zero failures
and zero errors. Unittest reported 69 skips, including the optional
LangGraph path and opt-in live cases. The prior auditor schema
assertions now verify the optional typed closed-date field and keep
the existing test that one-sided observations remain uncompared.
