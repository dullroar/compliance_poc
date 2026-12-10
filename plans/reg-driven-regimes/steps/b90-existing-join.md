---
id: b90-existing-join
status: pending
depends_on: [b-ybs-code, b-hvcre-code, b-hpml-code, b-trid-code, b-vmi-code, b-ecoa-code, b-fzd-code, b-hmda-code, b-auditor-code]
touches:
  - tests/test_apor_intake.py
  - tests/test_builders.py
  - sample_ybs_case.json
  - sample_loan.json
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
  - compliance_mcp/ybs/*
  - compliance_mcp/hvcre/*
  - compliance_mcp/hpml/*
  - compliance_mcp/trid/*
  - compliance_mcp/vmi/*
  - compliance_mcp/ecoa/*
  - compliance_mcp/fzd/*
  - compliance_mcp/hmda/*
  - compliance_mcp/auditor/*
  - tests/test_ybs_evaluator.py
  - tests/test_hvcre_evaluator.py
  - tests/test_hpml_evaluator.py
  - tests/test_trid_evaluator.py
  - tests/test_vmi_evaluator.py
  - tests/test_ecoa_evaluator.py
  - tests/test_fzd_evaluator.py
  - tests/test_hmda_evaluator.py
  - compliance_common/templates/catalog/ybs.yaml
  - compliance_common/templates/catalog/hvcre.yaml
  - compliance_common/templates/catalog/hpml.yaml
  - compliance_common/templates/catalog/trid.yaml
  - compliance_common/templates/catalog/vmi.yaml
  - compliance_common/templates/catalog/ecoa.yaml
  - compliance_common/templates/catalog/fzd.yaml
  - compliance_common/templates/catalog/hmda.yaml
  - compliance_common/templates/catalog/auditor.yaml
  - specs/regimes/issues/ybs.md
  - specs/regimes/issues/hvcre.md
  - specs/regimes/issues/hpml.md
  - specs/regimes/issues/trid.md
  - specs/regimes/issues/vmi.md
  - specs/regimes/issues/ecoa.md
  - specs/regimes/issues/fzd.md
  - specs/regimes/issues/hmda.md
  - specs/regimes/issues/auditor.md
lane: none
gate: python3 plans/reg-driven-regimes/tools/plan_tool.py check-group existing && python3 plans/reg-driven-regimes/tools/plan_tool.py suite --except test_fallbacks_are_reported_and_leave_no_successful_narrative_denominator_for_those_roles test_fallbacks_are_reported_and_not_counted_as_narratives
requirements: [R2, R3]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Join the nine existing regimes: repair the shared tests and run the combined checks

Write for an agent with no chat history.

## Read first

- `plans/reg-driven-regimes/spec.md`, "Acceptance and evidence".
- The output of `python3 plans/reg-driven-regimes/tools/plan_tool.py suite`.

## Why

Each regime step ran the tests of its own regime. The shared tests (the response catalog, the examiner findings, the fixture with all regimes, the agent parity) see all regimes together, and some of them hold hashes, citations or record content that changed.

## Change

- Run `python3 plans/reg-driven-regimes/tools/plan_tool.py check-group existing` and `python3 plans/reg-driven-regimes/tools/plan_tool.py suite`. Repair each failure.
- A shared test that holds a citation, a basis, a hash or a decision ID gets the value that the regime specifications now give. Do not change an expected classification or an expected rule outcome without an entry in the issue file of that regime.
- If a failure shows an error in an evaluator, repair the evaluator and keep the trace of that regime clean.

## Do not change

- A regime specification. The protected checks.

## Done when

- The gate passes: each existing regime has a full trace, and the full offline suite passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Orchestrator decisions (2026-12-09, after attempt 1)

The worker of attempt 1 found six failures outside `touches`. The orchestrator decided:

1. `tests/test_apor_intake.py`, `tests/test_builders.py`, `sample_ybs_case.json` and `sample_loan.json` are now in `touches`. Make the changes that the resume notes give. For `sample_loan.json`, record the TRID facts: the sample loan is a compliant demonstration loan, so the data follows the specification. Set the TRID row of `tests/test_agent_runner.py` back to "TRID Covered" and "Compliant", and remove the issue "TRID sample loan" from `specs/regimes/issues/trid.md`.
2. The input bound of 100000 bytes is a spending control. Do not change it. The two fallback-count tests move to step `c01-runner-authorities`, which removes the other regulation text from the narrator request. This gate runs the full suite without those two tests (`suite --except`). Step `c01` runs the full suite with them.

## Resume notes

Blocked on 2026-12-09. Six tests of the full suite fail, and the fix for each one is outside `touches`. All other failures are repaired.

- Failing command: `python3 plans/reg-driven-regimes/tools/plan_tool.py suite` (exit 1, first error: `test_apor_intake` `'Unable To Determine' != 'Not HPML'`)
- Working revision: the commit that holds this note
- Observed phase: gate
- Saved work: the repairs of the shared tests, the TRID issue entry "TRID sample loan", and the YBS examiner limit (70 to 90 words)
- Missing permission or path: see the table
- Next verification: add the paths to `touches`, make the changes, then run the gate

`check-group existing` passed on this day. The full suite ran one time before the repairs (883 tests, 11 failures). After the repairs, the affected modules ran again (241 tests, no failure). The full suite did not run again, because the six failures below remain.

| Test module | Cause | Change that is necessary | Checked |
| --- | --- | --- | --- |
| `test_apor_intake` | The pack has no 2024 baseline limit. The HPML specification then needs the source of the supplied limit. | Add `conforming_limit_source` to `hpml_case()` in `tests/test_apor_intake.py`. | Cause only |
| `test_builders` | `b-trid-code` set the TRID evaluator version to 0.2.0. The builder then gives 0.3.0, and the test expects 0.2.0. | In `tests/test_builders.py`, compare with the next minor version of the version before the build. | Cause only |
| `test_openai_smoke_accounting` | The entity in `sample_ybs_case.json` does not record `attribution_documented`. See the YBS issue file. | Add `"attribution_documented": true` to that entity in `sample_ybs_case.json`. | Yes, the module passes |
| `test_live_every_regime` | `sample_loan.json` does not record the new TRID facts, so TRID now has findings. | See "TRID facts" below. | Yes, the module passes |
| `test_anthropic_live_accounting` (1 test), `test_openai_live_parity_accounting` (1 test) | The HMDA retry request is more than the 100000-byte input bound of the guard. The count of fallbacks is then 16, not 18. The TRID facts do not change this. | Owner decision. See "Input bound" below. | Cause seen in the Anthropic and OpenAI test run |

TRID facts: add `sample_loan.json` to `touches`. In `trid_case`, add `"consumer_purpose": true` and `"cd_changes_requiring_new_waiting_period": []`. In the ten percent charge, add `"paid_to_creditor_or_affiliate": false` and `"consumer_permitted_to_shop": true`. Then set the TRID row of `tests/test_agent_runner.py` back to "TRID Covered" and "Compliant", and remove the entry "TRID sample loan" from the TRID issue file. If the owner keeps the sample loan as it is, then `tests/test_live_every_regime.py` must expect TRID paragraphs for the sample loan.

Input bound: the guard is in `tests/test_anthropic_live_parity.py` and `tests/test_openai_live_parity.py`. It is a spending control. Do not raise it to get a pass. The narrator prompt still holds the full regulation text and now also the authorities. Step `c01-runner-authorities` removes the other regulation text, which can make the request small enough. This was not measured. The options are: move these two tests out of the gate of this step until `c01` is done, or let the owner set a new bound with a new cost estimate.
