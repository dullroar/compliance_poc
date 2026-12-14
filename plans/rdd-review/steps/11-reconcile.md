---
id: 11-reconcile
status: pending
depends_on: [11b-poc-reconcile, 05-farm, 06-collateral, 07-mortgage, 08-notices, 09-other, 10-auditor]
touches:
  - docs/rdd-mapping.csv
  - docs/rdd-*.csv
  - docs/traceability.md
  - docs/suite.md
  - specs/regimes/README.md
  - specs/regimes/*.md
  - compliance_mcp/*/pack/authorities.yaml
  - sample_loan.json
  - sample_ybs_case.json
  - tests/fixtures/loan_every_regime_fails.json
  - tests/test_rdd_join.py
  - prompts/*.md
  - agents.yaml
  - builders/sources.yaml
  - builders/sources.lock.yaml
  - compliance_common/decision.py
  - compliance_common/templates/catalog.py
  - compliance_common/pack.py
  - scripts/project_rdd.py
lane: none
gate: python3 scripts/check_rdd_coverage.py --strict && python3 scripts/project_rdd.py --check && python3 scripts/check_regime_spec.py --all --current && PYTHONPATH=tests python3 scripts/trace_spec.py --matrix --check && python3 -m builders.build verify-prompts && PYTHONPATH=tests python3 -m unittest -v test_rdd_join
requirements: [R2]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Join the packs, update trace and validate shared samples

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Merge the five family mapping fragments and the auditor fragment. The domain fragments are their inputs. Count each seed and reader once. Confirm LOS metadata only where supported and regenerate authorities, source index, prompts through existing builders and matrix via PYTHONPATH=tests python3 scripts/trace_spec.py --matrix. Resolve common reader changes. Preserve genuine sample conflicts, incomplete and every-regime failure examples. Update incidental fixture hashes only with a before/after explanation. Keep old output artifacts explicitly historical until the docs step.

## Acceptance

All regime checks and the release inventory reconcile, including policy and new IDs. Both shared samples validate every input schema. An unseen duplicated policy mutation is detected. No false mappings added merely to increase counts.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

The Foundation 1.1 March release import and projection checks pass.
`check_rdd_coverage.py --strict` stops at the unclassified YBS
inactive-policy comparison
`84748384959d26810e1fc129a674d46843b80e527c496708af02642abc804cc4`
in `compliance_common/review.py`. The inventory has behavioral
evidence for 25 current candidate dispositions and two more YBS
setting bindings. The checked
[PoC receipt](../../../docs/rdd-candidate-deltas.json) accounts for
2,094 unreviewed identities and 3,394 occurrences, including
comparisons from the newly added scenario code. It retains 233
Compliance setting holds and 845 suite duty holds. Reconcile
the remaining candidate changes alongside the family branches.

### Acceptance-reference accounting

The root operator approved a separate `acceptance_reference` disposition for
LOS catalog rows typed `acceptance_test`. An acceptance case specifies a test
scenario; it is not an independent legal duty and must not be paired or called
one-sided solely to clear a hold. The disposition requires the exact locked
catalog kind, no duty facets, a unique native specification row, unchanged
catalog test paths, and passing case-marked tests in a clean LOS checkout at
the native revision named by the Foundation manifest. The checked receipt
retains file outcomes and individual pytest marker outcomes. Missing, skipped,
failed, changed or ambiguous evidence remains held. The Compliance coverage
check requires `RDD_LOS_REPO` to point to that pinned clean LOS checkout when
any such disposition is present. To reproduce the receipt, set
`RDD_LOS_REPO` and `RDD_LOS_PYTHON`, then run
`python3 scripts/collect_rdd_acceptance.py --project-collection` to a temporary
file and compare it before replacing the checked receipt. Two independent
project-collection runs produced the same receipt, with all 247 selected nodes
passing. The pinned AT-35 and AT-36 files still fail when run individually;
[the separate diagnostics](../../../docs/rdd-acceptance-isolated-diagnostics.json)
record both outcomes and the initialization risk. API tests can stall in the sandbox;
run the pinned offline collection on the host when required, with providers
disabled. This accounting does not establish legal completeness or a match
between LOS and Compliance duties.

### Integrated offline checkpoint · 2026-12-14

The scoped coverage report passed at
`c0bf577919831179f46bb9df7efb929e44d7d2c8`. It retained 2,061
unreviewed source identities across 3,497 occurrences, 233 held
Compliance settings, and 753 held duty records across the two consumers.
There are 723 supported Compliance reader cohorts still held and 24
policy cohorts across the two consumers. These counts describe different
parts of the inventory and cannot be added into a total requirements count.

Strict mode first stopped at candidate
`12ae32cb1ec02d01eda3581b127c1fee3b0dc53572ed6baf239721a03d82e126`.
The exact gate output and receipt identify the remaining source matches.
The later checkpoint at `6a8f1ea57129cf72e10735dce1058d731a518583`
holds 2,048 identities across 3,484 occurrences, 233 Compliance settings
and 751 duties across both consumers. All 94 acceptance references have
evidence from the normal pinned collection. The separately recorded
AT-35 and AT-36 failures came from isolated file invocations.

### D20 auditor reference snapshot

The [native reference check](../../../compliance_mcp/auditor/native_reference.py)
compares the frozen auditor's expected-agent order, five lender-kind
field mappings, and Regulation Z categories with the current local native
pack and the archived source bytes. The Foundation reference rows apply
to the recording date of December 13, 2026. The check holds on an unknown
recording date, a changed or ambiguous row, or source drift. These are
engineering reference data. The running March audit continues to use its
separately authenticated decision and domain directory.

Use the isolated interpreter from the repository root to reproduce it.

```sh
python -m unittest discover -s tests -p test_auditor_native_reference.py
```

### Current scoped reconciliation checkpoint

The primary 1.1 inventory at `b2c378c5eb871d044c231050de9ccf97c3ec9f60`
retains 196 held Compliance settings, 749 held duties across both
consumers, and 3,635 unreviewed current candidate identities. The
expected-agent and authority-source duties have one-sided auditor
evidence. The two narrow HPML pricing probes do not establish the
broader LOS AR-05 duty pairing. See the [pairing review](../../../docs/rdd-hpml-pairing-review.md).

Strict mode reaches the current county receipt source and stops at
candidate `0cdc3e487cefdb7855fe14400f239a0e7a7bc6107597d311808de9b423990e27`
in `compliance_common/hpml_limit_receipt.py`. The scoped receipt
documents the remaining identities. The existing strict gate remains
the operator handoff requirement.

At `04264e5ca18b30bc47001510b68633350d859bb0`, the primary 1.1
inventory reports 180 Compliance setting holds, 749 duty holds across
both products, and 5,254 unreviewed current candidate identities. The
source-dated and separately installed witnesses now support the scoped
HPML receipt and diagnostic guards. The current ledger includes narrower
proof for precise disclosure holidays, ordinary creditor-open days,
flood notice evidence, appraisal successor provenance, the two ATR
reconciliation tolerances and distinct HMDA draft job evidence.
Claims about missing native facts, legal sufficiency and comparable
obligations remain held. The original strict handoff is still open.

The setting-reader check now indexes the requested keys in one scan of
current source bytes. On the same checkout and 59 bound settings, the old
per-key scans took 13.987 seconds and the indexed scan took 0.219 seconds.
The reader sets matched for every key. A focused test verifies that a
same-length source rewrite with preserved modification time is visible on
the next check. This timing measures the reader scan within the inventory.

The next combined batch at `67f9445379e149df482c535f30322a984f100695`
reports 165 held Compliance settings and 749 held duties. The reported
5,318 candidate identities remain unreviewed. The unchanged strict
command stops at candidate
`55af5b1d18b0d9ddda33273d987fd0579ef9b07af3a077c79d0accb6c8f17127`
in `compliance_common/review.py` on that revision.

The following scoped checkpoint, `1295260`, reports 164 Compliance
setting holds and 749 duty holds. A planning scan at the synthetic
March 3 date finds an active known row for 91 of the held settings.
The other 73 lack an active known row at that date. All 62 held law
settings in this scan have that date-coverage gap. This is a source
inventory at one date. Each reader still needs its own event date,
applicability evidence and proof that the setting drives its outcome.

### Pause checkpoint · 2026-12-14

The scoped inventory at `e224be3aec4f07991a9f085cefa26f94a2baeaa5`
reports 160 held Compliance settings and 749 held duties across the
two products. The candidate receipt accounts for 5,482 unreviewed
identities and 9,334 occurrences. The 12-test integrated FIG, HVCRE,
and dispatch slice passed. The source-date boundaries and the exact
dispatch data path are recorded in the setting and current-candidate
evidence. Strict coverage still stops at the integer `1` identity
`6b86b273ff34fce19d6b804eff5a3f5747ada4eaa22f1d49c01e52ddb7875b4b`
in `compliance_common/review.py`. Its separate cardinality, indexing,
and term uses require distinct proof.

The two predecessor provenance holds identify the same FCA YBS FAQ
citation string in the builder and the YBS pack manifest. The exact
source ID in both files is `fca-ybs-faq`. A resume check should verify
the two roles against the pinned source bytes and the builder contract
before changing either disposition. The original strict and offline
acceptance gates remain pending.
