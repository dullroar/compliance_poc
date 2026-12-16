---
id: 15-offline
status: done
depends_on: [14-guides]
touches:
  - docs/suite.md
  - tests/test_rdd_coverage.py
  - compliance_common/review.py
  - compliance_common/review_views.py
  - compliance_mcp/auditor/march_wire.py
  - tests/test_review_engine.py
  - docs/rdd-mapping.csv
  - docs/rdd-evidence/**
lane: none
gate: python3 scripts/import_rdd.py --check && python3 scripts/project_rdd.py --check && python3 scripts/check_rdd_coverage.py --strict && python3 scripts/check_regime_spec.py --all --current && PYTHONPATH=tests python3 scripts/trace_spec.py --matrix --check && python3 -m builders.build verify-prompts && python3 scripts/check_rdd_docs.py && python3 scripts/build_indexes.py --check && python3 scripts/check_context.py && python3 scripts/check_rdd_issues.py
requirements: [R4]
agent: script
run: PYTHONPATH=tests python3 -m unittest discover -s tests
claimed_by: codex
claimed_at: "2026-12-16T03:32:09Z"
evidence: Exact final offline gate and serial suite passed on 0e7c00e8. 3221 tests ran with 77 reported skips and zero failures or errors.
---

# Run the complete offline review gate

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Use the existing offline environment. Disable every live flag and remote tracer. Preserve separate provider accounting and optional LangGraph requirements. The driver executes the complete offline suite. Provide the clean revision to the LOS operator.

## Acceptance

All required offline checks run. Report optional dependency skips separately. Never reuse a provider result as proof of the integrated command.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

Preflight regression on `ac8dd5fc83363a37d968d438881514a7adf83caf`
covered all 2,233 discovered tests in six module shards. The results
were three failures and zero errors. The 69 reported skips comprise
61 optional LangGraph cases or subtests, seven live-flag cases and one
disabled local-model case. The interpreter used the pinned MCP 2.2.0
and AnyIO 4.14.2 with the project environment's Anthropic 0.109.1,
OpenAI 3.46.0, A2A SDK 1.2.2 and HTTPX 0.28.1 versions. Provider flags
and credentials were disabled during the run.

The pre-repin `ed22dd85a9dc2636ab21932ea20a9dde08e6991b` fails the same
two auditor assertions about HPML `creditor_closed_dates` and the
citation test that reruns them. The exact 04i gate verifies the two new
held settings and the installed and explicitly supplied 1.1 wire paths.

The [scoped offline reviewer](15a-poc-offline.md) exercised both views
at `83bb3b7cc4dee735931a4845aa985db19380018f`. Complete offline
discovery on that revision ran 2,249 tests with zero failures, zero
errors and 69 reported skips. Strict coverage stops on the
unreconciled candidate described in [11-reconcile](11-reconcile.md).
Run the original integrated serial gate when its predecessors pass.

On the current plan branch, the independent import, projection,
regime, prompt, issue and context checks passed. The traceability
matrix was regenerated from the native evaluator tests and the
exact matrix check passed. The suite documentation checker remains
a deliverable of [14-guides](14-guides.md).

The March plan revision `7670b0e40f6585684f81ceaf55b65bcbcc75847a`
ran all 2,266 discovered offline tests in six module shards.
They reported zero failures, zero errors and 69 skips. The
subsequent reconciliation checkpoint added four focused March
candidate tests. Its 13-test coverage and setting rerun passed.
The [March gate](15b-march-assumptions.md) passed 24 tests with
the separately pinned scenario, and the exact trace matrix
check also passed. Release-wide strict reconciliation remains open.

The later frozen integrated reviewer at
`66ac517ce2004cf64311ab4c32c8107ad8d284cf`
discovered 2,315 tests. Six disjoint module shards ran 2,311 tests
with zero failures, zero errors and 70 reported skips. The March
diagnostic's four tests were skipped as a class in this pass because
it requires separately supplied independent bundle pins. The
explicit March gate checks that scenario. Strict coverage still
holds source candidates, settings, cohorts and duty evidence.

The newer frozen revision `376609772cd22f8a32839021b47863774aa480c5`
ran all 2,352 discovered offline tests when the independently verified
March bundle and its exact pins were supplied. Six disjoint module shards
reported zero failures, zero errors and 69 skips. The application provider
flags and credentials were absent. The full acceptance gate still stops
at strict reconciliation.

The frozen primary Foundation 1.1 reviewer
`3748bd0e41805a9000fcef83d12f451d3855e751` discovered 2,422 test IDs.
Four offline module shards selected the same IDs with exact duplicate
counts. They ran 2,419 tests with zero failures and zero errors and
reported 70 skips. The class skip covers the three independently
installed Foundation 1.2 exchange tests. The seven focused D17 tests
passed after this checkpoint. The unscoped joined replay with that D17
revision stopped at the strict gate. The primary release remains 1.1.

The frozen primary reviewer
`2ef4e9fb141e3de42e675bd0561fcc7d4e85adb1` discovered 2,518 test IDs.
The four isolated module shards matched all IDs and their multiplicities.
They ran 2,510 tests with zero failures and zero errors and reported 72
skips. Class skips covered the eight tests that need separate Foundation
1.2 or 1.3 installations. Provider flags and credentials were removed,
and the test harness blocked nonlocal DNS and sockets. The external
traceback timer coincided with an interpreter crash in one shard. That
shard passed on the same inputs after the timer was removed.

The preceding reconciliation regression traced to a scratch test
fixture that omitted the proofs for two newly classified duties.
The fixture copies those proofs at `2fc9b18`; its original assertions
and the production gate are preserved. The full offline gate still
requires strict reconciliation at the revision offered to LOS.

The next clean primary checkout
`d3dd764e7d50d773224deb1e59c8584f44c9b8c3` discovered 2,542 test IDs.
Four disjoint shards matched those IDs and ran 2,534 tests with zero
failures and zero errors. They reported 74 skips, including setup
skips for the eight optional-release tests. This run retained the
nonlocal-egress guard and omitted the external traceback timer.

The following evidence batches used the focused reader and adversarial
cases for each changed path, with one reconciliation inventory for each
coherent batch. Shared reviewer changes also reproduced the matched
LOS proof. The canonical full suite and the exact strict command
remain required for the operator handoff.

### Offline regression after the test-level spike · 2026-12-14

The sandbox discovery run stalled at the local MCP transport.
The serial offline retry reached the flood notice failure before
its ten-minute timeout. The six-shard baseline at `b36d537`
confirmed that single failure and reported zero errors.

The clean fixed revision
`7bcb180dba1cb31e81d4d0475c1b9bb351e6ad56` selected exactly the
2,649 test IDs, with multiplicities, from standard unittest discovery.
The six module shards ran 2,641 tests with zero failures and zero
errors. They reported 74 skips, including 61 optional LangGraph
skips, five optional-release skips, seven live skips and one local
model skip. The two optional-release class skips account for the
eight discovered tests absent from the executed count. This run
used the pinned MCP environment and the independently verified
March bundle. The harness disabled nonlocal Python network
access. Application provider credentials and live flags were absent.

The exact traceability matrix check passed. The protected gate
still exits 1 at strict coverage. The final scoped report has
5,481 unreviewed candidate identities, 9,330 occurrences, 160
unbound Compliance settings and 749 held duties. The protected
offline acceptance remains pending.

### Reproduced offline verification repairs

The integrated baseline exposed a clock-boundary failure in the MLA
historical decision proof. Freeze the decision-record clock for the wrapper
and the direct evaluation at the same UTC instant. Keep the full-record
assertion and verify its timestamp explicitly.

Install the exact MCP lock from available local package artifacts in an
isolated test environment. Verify every lock version before running the
header gate and serial suite with the network namespace isolated.

### Preserve the protected dispatch proof

The first integrated serial run found exact candidate-count regressions.
Both booked and decision auditors use the same input preparation. Place
that shared behavior with the existing March auditor routes and retain
the dispatch checks, evaluator outcomes and protected test assertions.
Refresh the applicable 12-engine and 13-views receipts, then rerun the
exact acceptance commands against the repaired revision.

### Final verified offline revision

The unchanged header gate and unchanged serial discovery command
passed on clean revision `0e7c00e8`. The serial suite ran 3,221 tests
in 1,406.776 seconds with zero failures, zero errors and 77 reported
skips. Standard discovery found 3,233 entries, including 12 tests
covered by the three separate-release class skips.

The skip report includes 61 optional LangGraph cases or subtests,
five Foundation release skip records, one independently pinned
March class, two clean pinned-LOS checks, seven live-flag checks
and one disabled local-model check. The count includes class and
subtest skips under unittest reporting.

The test environment matched `requirements-mcp.lock` using cached
local artifacts. It ran in an isolated network namespace with live
flags and provider credentials absent. Strict coverage resolved
every in-scope setting, duty and supported-reader cohort. The frozen
release assets and all 46 step gate and run commands are unchanged.

The serial diagnostic runs established the need to preserve the
dispatch candidate counts, native auditor identity rejection and
the original unavailable-auditor ValueError. The final repair
retains those checks and the scoped failure records. No protected
test assertion was weakened.
