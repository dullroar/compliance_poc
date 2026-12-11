---
id: a06-authority-record
status: done
depends_on: [a05-ybs-source]
touches:
  - compliance_common/authority.py
  - compliance_common/decision.py
  - compliance_common/schema.py
  - compliance_common/pack.py
  - compliance_mcp/ybs/pack/decision-record.schema.json
  - compliance_mcp/hvcre/pack/decision-record.schema.json
  - compliance_mcp/hpml/pack/decision-record.schema.json
  - compliance_mcp/trid/pack/decision-record.schema.json
  - compliance_mcp/vmi/pack/decision-record.schema.json
  - compliance_mcp/ecoa/pack/decision-record.schema.json
  - compliance_mcp/fzd/pack/decision-record.schema.json
  - compliance_mcp/hmda/pack/decision-record.schema.json
  - compliance_mcp/auditor/pack/decision-record.schema.json
  - tests/test_authority_record.py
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
  - tests/test_auditor_evaluator.py
  - tests/test_a2a.py
  - tests/fixtures/*
lane: none
gate: python3 -m unittest tests.test_regime_method tests.test_authority_record && python3 plans/reg-driven-regimes/tools/plan_tool.py suite
requirements: [R3]
claimed_by: claude sonnet
claimed_at: "2026-12-09T21:54:39Z"
evidence: gate passed 2026-12-09 (driver-verified)
---

# Make each decision record carry the authorities of the rules that it holds

Write for an agent with no chat history.

## Read first

- `plans/reg-driven-regimes/spec.md`, requirement R3, and `reference/method.md`, part 4.
- `compliance_common/decision.py` (`base_record`, `finalize`, `seal`) and `compliance_common/pack.py`.
- `tests/test_regime_method.py`, the class `AuthorityRecordTests`. It decides the behavior of `attach` and `table`.

## Change

- `compliance_common/authority.py` (new): `table(domain)` returns the `rules` mapping of `compliance_mcp/<domain>/pack/authorities.yaml`, or `{}` when the file does not exist. `attach(record, table)` gives each rule result the field `authority` and gives the record the field `authorities`, as the protected tests say. A rule ID belongs to the requirement that `scripts/check_regime_spec.py` (`select`) chooses: the match with the fewest `*` parts.
- `compliance_common/decision.py`: each evaluator record gets its authorities before the decision ID is made. Do it in one place, so that no evaluator needs a change. A record of a pack with no `authorities.yaml` gets `authorities: []` and `authority: []` on each rule result.
- The decision-record schemas (`compliance_common/schema.py` and each `decision-record.schema.json`): allow the two new fields. An authority has `id`, `source`, `cite` and `source_sha256`, and can have `issue_date` and `quote`.
- `tests/test_authority_record.py` (new): for one existing evaluator, a record has `authorities: []` today; with a temporary `authorities.yaml` for that pack, the record has the authorities of the rules that fired and no other; the decision ID changes when a quote changes.
- Repair each test and fixture that compares a full record or a decision ID. Do not change an expected classification or an expected rule outcome.

## Do not change

- A rule of an evaluator. `scripts/`, `tests/test_regime_method.py`.

## Done when

- The gate passes: the protected tests, the new tests and the full offline suite.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- 2026-12-09: `python3 -m unittest tests.test_regime_method tests.test_authority_record && python3 plans/reg-driven-regimes/tools/plan_tool.py suite`: exit 0 (22 tests, then 781 tests with 8 skipped). No existing test or fixture needed a change.

## Resume notes

(none)
