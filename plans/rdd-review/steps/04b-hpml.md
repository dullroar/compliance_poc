---
id: 04b-hpml
status: done
depends_on: [04a-authorities]
touches:
  - compliance_mcp/hpml/**
  - specs/regimes/hpml.md
  - specs/regimes/issues/hpml.md
  - compliance_common/templates/catalog/hpml.yaml
  - prompts/hpml.md
  - tests/test_hpml_evaluator.py
  - tests/fixtures/regimes/hpml/**
  - docs/rdd-hpml.csv
lane: none
gate: python3 scripts/check_regime_spec.py --current hpml && PYTHONPATH=tests python3 scripts/trace_spec.py hpml && PYTHONPATH=tests python3 -m unittest -v test_hpml_evaluator
requirements: [R2]
claimed_by: codex cli-default
claimed_at: "2026-12-14T01:05:20Z"
evidence: gate passed 2026-12-14 (driver-verified)
---

# Prove HPML limits and appraisal timing

Read the repository instructions and [the family step](07-mortgage.md).
Apply its Work and Acceptance sections to HPML. The family
step retains the protected combined gate and owns its final mapping
fragment and shared tests.

Reproduce the named baseline probes for these domains before changing
the evaluator. Keep the original issue identities, native source and
test references, and unresolved scope. Follow the policy and proof
requirements in [alignment](../reference/alignment.md). Record each
assigned entry once in `docs/rdd-hpml.csv`. Use shared release values for
changed settings and show the effect with isolated cases. Add boundary,
missing-evidence and mutation cases to the named evaluator tests. Use
generated exports for pack authorities and prompts.

Use the existing calendar interfaces. Record new shared calendar needs for 07a-atr-trid.

## Acceptance

Run the exact gate. Record the executed tests and the result of each
assigned proof. Preserve the protected rule outcomes and report any
material discrepancy with its source and remaining decision.

## Resume notes

The standalone `evaluate_hpml` keeps the historical pack path. The
local joined-review entry point is `compliance_mcp.hpml.rules.evaluate_hpml_current`.
It verifies the installed release. It selects the national limit at
rate set and the appraisal exemption at consummation. It records the
bundle and selected rows. It holds a missing source window and the
explicitly unavailable February 2027 APOR observation.

The Foundation 1.0 wire validator rejects the new local FIPS fields.
Step 12 must use admitted evidence or hold geography-limited cases.
Amending the common contract requires a new pinned release. The local
workbook tests verify 2026 and 2027 one- and two-unit values for the
selected ordinary and high-cost county examples. They do not prove a
wire transfer or a borrower property location.

The current path also requires independent `pricing_product` evidence
and compares it with the recorded APOR product and table date. The
local object is not admitted by the Foundation 1.0 wire contract.
Step 12 must establish it from verified admitted fields or hold. It
must not derive the loan product from the APOR product itself. The
standalone path does not require the new field.

The shared calendar needs dated exceptional office openings. HPML now
accepts recorded closures in its local current path. Step 07a owns shared
calendar work. Review the retained timing and electronic-copy issues.

The 16 seed rows in `docs/rdd-hpml.csv` retain open and deferred status.
They name local tests and remaining evidence or counsel work. They do
not claim a regulatory issue was closed. Step 11 must reconcile the
current candidate deltas and check each row against the final merge.
`check_rdd_coverage.py --inventory` first reports predecessor 04a's
unclassified `compliance_common/suite_data.py` comparison digest
`059fa5a32d7cf11aab0427c85f3a1c27c5aefa63640c077a23339a7815cf1c56`.
The HPML candidate changes include the current reader, evaluator,
schema, authority export, manifest, specification and catalog. Their
individual delta receipts are not yet reconciled.

The exact step gate ran 86 tests successfully, including the synthetic
baseline probes, workbook lookup, current-source conflict, annual
clocks, escrow review, calendar closure, APOR product comparison and
projection mutation cases.
`python3 scripts/check_context.py` also passed. The independent host
gate still must check the committed revision.
