---
id: a07-regime-registry
status: done
depends_on: [a06-authority-record]
touches:
  - compliance_common/regimes.py
  - compliance_mcp/ybs/regime.yaml
  - compliance_mcp/hvcre/regime.yaml
  - compliance_mcp/hpml/regime.yaml
  - compliance_mcp/trid/regime.yaml
  - compliance_mcp/vmi/regime.yaml
  - compliance_mcp/ecoa/regime.yaml
  - compliance_mcp/fzd/regime.yaml
  - compliance_mcp/hmda/regime.yaml
  - compliance_mcp/auditor/regime.yaml
  - compliance_common/templates/catalog.py
  - compliance_common/templates/examiner.py
  - compliance_common/narrative.py
  - tests/test_regime_registry.py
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
gate: python3 -m unittest tests.test_regime_registry && python3 plans/reg-driven-regimes/tools/plan_tool.py suite
requirements: [R9]
claimed_by: claude sonnet
claimed_at: "2026-12-09T22:11:47Z"
evidence: gate passed 2026-12-09 (driver-verified)
---

# Register each regime in one place

Write for an agent with no chat history.

## Read first

- `plans/reg-driven-regimes/spec.md`, requirement R9.
- `compliance_common/templates/catalog.py` (`DOMAINS`, `_PREFIX`), `compliance_common/templates/examiner.py` (`LIMITS`), `compliance_common/narrative.py` (`SCOPE_NOTES`).
- The tests that hold a list of regimes: `tests/test_agent_parity.py`, `tests/test_every_regime_fixture.py`, `tests/test_auditor_evaluator.py`, `tests/response_fixtures.py`, `tests/test_response_catalog.py`.

## Why

Ten regimes come later in this plan. Today the list of regimes is written in many files. After this step a new regime needs its own folder, one entry in `agents.yaml` and nothing else in shared product code.

## Change

- `compliance_mcp/<key>/regime.yaml` for each of the nine existing regimes (the eight domains and the auditor): `key`, `prefix` (of the rule IDs), `title`, `order` (the place in the lists of today), the scope note and the examiner limits that the shared modules hold today.
- `compliance_common/regimes.py` (new): reads those files. A folder of `compliance_mcp/` with no `regime.yaml` is not a regime (step `a03-sources` made such folders for the new regimes).
- `DOMAINS`, `_PREFIX`, `LIMITS` and `SCOPE_NOTES` take their content from `compliance_common.regimes`. Their values today do not change.
- The tests take their lists of regimes from `compliance_common.regimes` or from `agents.yaml`, where they hold a list today. A test that states a count of regimes on purpose can keep it, with the nine keys named.
- `tests/test_regime_registry.py` (new): the registry gives the nine regimes in the order of today; each prefix is unique; a folder with no `regime.yaml` is ignored; a temporary tenth regime appears in each derived list.

## Do not change

- A result of an evaluator, a template text or a prompt.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

2026-12-09:

- `python3 -m unittest tests.test_regime_registry`: OK, 5 tests.
- `python3 plans/reg-driven-regimes/tools/plan_tool.py suite`: OK, 786 tests, 8 skipped.

For the later steps:

- A `regime.yaml` has the fields `key`, `prefix`, `title`, `order`, `scope_note` and `examiner_limit`, and no other field. The nine regimes use the `order` values 1 to 9.
- A regime with no template catalog file gets the generic entries. So an evaluator step can add `regime.yaml` before its agent step adds the catalog file.
- `_base_cases()` in `tests/response_fixtures.py` holds the sample cases of each regime. Step `d90-register` must add the new regimes there.

For the owner (this does not block this step; found by reading the code):

- The protected test `tests/test_batch_concurrency.py` (line 94) requires 8 domain regimes, and it reads them from `agents.yaml`. Step `d90-register` adds ten entries to `agents.yaml` and runs the full suite. That step cannot pass with the test as written, and its `touches` do not have the file. The owner must decide on this before step `d90-register`.

## Resume notes

(none)
