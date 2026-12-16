---
id: 10g-llim-exceptions
status: done
depends_on: [10a-dated-readers]
touches:
  - compliance_mcp/llim/current.py
  - compliance_mcp/llim/current_cli.py
  - compliance_mcp/llim/current_exceptions_cli.py
  - tests/test_llim_current_reader.py
lane: none
gate: python3 scripts/check_regime_spec.py --current llim && PYTHONPATH=tests python3 scripts/trace_spec.py llim && PYTHONPATH=tests python3 -m unittest -v test_llim_current_reader test_llim_evaluator test_rdd_llim_cli_guard test_rdd_reviewed_docstrings test_ecoa_evaluator.ECOACurrentLegalClockTest test_elig_evaluator.CurrentEligibilityThresholdTest
requirements: [R1, R2]
claimed_by: reconcile no-worker
claimed_at: "2026-12-15T23:29:12Z"
evidence: gate passed 2026-12-15 at tree c3cd91a8fa21 (driver-verified)
---

# Review dated LLIM merger and violation evidence

## Inputs and boundaries

Read [05b-farm-eligibility](05b-farm-eligibility.md), [the owner decisions](../reference/regulatory-decisions.md)
and the LLIM rules and tests. Use the installed release, its continuity
overlay and the existing native evaluator. The simple portfolio
screen, Decision D16, historical replay and release wire stay protected.
Use synthetic case facts and local evidence. Report a hold when evidence
or the applicable source row is missing.

## Work

Add a guarded local command for merger advances and violation plan timing.
Share the existing bounded command's transport and evidence
checks and reuse the existing native rule outcomes. Select
`llim.merger_and_violation.conditions` on its recorded event date. Return the
two named findings and identify the selected source. Use the case schema
and recorded dates for the rule facts. Leave related borrowers, purchased
interests, transition commitments and exclusions in their existing scopes.

## Acceptance

Test merger term, advance percentage and violation plan deadline changes
independently on fixed inputs. Show the outcome change for each selected
value. Test a missing or unusable selection and exercise the new mode in a
real child process with synthetic data. Run the exact gate. Keep the
existing simple command and legacy evaluator tests.

## Resume notes

The host Docker verification at `5b799572` ran 2,911 tests and found
nine failures and one error. The existing opt-in check and the reviewed
simple-reader documentation are protected. The separate command uses
the same request bounds, trace check and sanitized errors. Both
protected LLIM checks now run in the focused gate.

The clean plan base `c98d9a54` reproduces the D20 fixture, the ECOA
response catalog and the YBS golden replay failures. The D20 fixture
originally supplied a temporary registry only to its first reader. It
now gives both readers the same registry for the original 15 mutation
cases. The real release still supplies the positive date check. The
catalog fixture also verifies the acquired Foundation citation and
counts IDs from the current ECOA implementation. Their existing
assertions remain the acceptance criteria.

The YBS replay uses a verified Foundation-only directory. A missing
consumer guidance overlay now holds the guidance result. The native
decision uses the requested release and retains its provenance. The
protected golden replay exercises this boundary.

The full run at `74afd77f` ran 2,911 tests and reported two failures
with 16 skips. ECOA and ELIG historical comparisons crossed a UTC
second when the citation suite replayed them. The entire records had
equal decision IDs and different generation timestamps. These two
fixtures now use a fixed clock and still compare the entire records.
Production keeps recording the actual generation time.
