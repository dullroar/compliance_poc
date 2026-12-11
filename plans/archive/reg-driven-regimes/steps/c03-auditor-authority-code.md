---
id: c03-auditor-authority-code
status: done
depends_on: [c02-auditor-authority-spec]
touches:
  - compliance_mcp/auditor/*
  - tests/test_auditor_evaluator.py
  - compliance_common/templates/catalog/auditor.yaml
  - specs/regimes/issues/auditor.md
  - tests/response_fixtures.py
  - tests/test_response_catalog.py
  - tests/test_response_runtime.py
  - tests/test_examiner_finding.py
  - tests/test_loan_officer_sheet.py
  - tests/test_report_assembly.py
  - tests/test_every_regime_fixture.py
  - tests/test_agent_parity.py
  - tests/test_agent_runner.py
  - tests/test_mcp_contract.py
  - tests/test_a2a.py
  - tests/fixtures/*
lane: none
gate: python3 scripts/trace_spec.py auditor && python3 plans/reg-driven-regimes/tools/plan_tool.py suite
requirements: [R4]
claimed_by: claude sonnet
claimed_at: "2026-12-10T05:05:31Z"
evidence: gate passed 2026-12-10 (driver-verified)
---

# Make the auditor check the authorities of each domain record

Write for an agent with no chat history.

## Read first

- `specs/regimes/auditor.md`, the requirement `AUD-AUTHORITY`. It decides. Do not change it.
- `compliance_mcp/auditor/rules.py`, `tests/test_auditor_evaluator.py` and `compliance_common/templates/catalog/auditor.yaml`.

## Change

- The auditor evaluator: the rule `AUD-AUTHORITY`, as the specification says. It reads only what the auditor gets today: the results of the domain agents, with their decision records and narratives.
- The tests: one test for each outcome, and one for each of the three causes of `not_satisfied`.
- The template catalog entry of the rule. The export of the authorities (`python3 scripts/check_regime_spec.py --export auditor`). The issue entry gets `Status: applied`.
- Repair the shared tests that hold the list of auditor rules.

## Do not change

- The other rules of the auditor. The protected checks.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

2026-12-09: `python3 scripts/trace_spec.py auditor && python3 plans/reg-driven-regimes/tools/plan_tool.py suite`. The trace
check traced 11 requirements. The suite ran 902 tests with no failure (8 skipped).

## Resume notes

(none)
