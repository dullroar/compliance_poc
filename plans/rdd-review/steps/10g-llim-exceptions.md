---
id: 10g-llim-exceptions
status: pending
depends_on: [10a-dated-readers]
touches:
  - compliance_mcp/llim/current.py
  - compliance_mcp/llim/current_cli.py
  - tests/test_llim_current_reader.py
lane: none
gate: python3 scripts/check_regime_spec.py --current llim && PYTHONPATH=tests python3 scripts/trace_spec.py llim && PYTHONPATH=tests python3 -m unittest -v test_llim_current_reader test_llim_evaluator
requirements: [R1, R2]
claimed_by: ""
claimed_at: ""
evidence: ""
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

Add an explicit local review mode for merger advances and violation plan
timing through the existing bounded LLIM command. Share its evidence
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
