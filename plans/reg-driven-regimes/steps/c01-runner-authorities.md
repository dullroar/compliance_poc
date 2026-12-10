---
id: c01-runner-authorities
status: done
depends_on: [b90-existing-join]
touches:
  - tests/test_openai_live_parity.py
  - tests/test_openai_live_smoke.py
  - agents/runner.py
  - compliance_common/narrative.py
  - compliance_common/regulations.py
  - compliance_common/narrative_schema.py
  - compliance_common/assemble.py
  - compliance_common/templates/examiner.py
  - compliance_common/templates/loan_officer.py
  - compliance_common/templates/report.py
  - builders/prompts.py
  - builders/narrative_contract.md
  - prompts/*
  - agents.yaml
  - tests/test_record_authorities_runtime.py
  - tests/test_builders.py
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
gate: python3 -m unittest tests.test_record_authorities_runtime && python3 plans/reg-driven-regimes/tools/plan_tool.py suite
requirements: [R4]
claimed_by: claude sonnet
claimed_at: "2026-12-10T03:32:49Z"
evidence: gate passed 2026-12-10 (driver-verified)
---

# Make the narrators use the authorities of the record and no other regulation text

Write for an agent with no chat history.

## Read first

- `plans/reg-driven-regimes/spec.md`, requirement R4.
- `agents/runner.py` (the options, `_verified_narrative`, `run_agent`, `run_narrative_agent`), `compliance_common/narrative.py` (`grounding_violations`, `check_narrative`, `check_paragraphs`), `compliance_common/regulations.py`.
- `builders/prompts.py` and `builders/narrative_contract.md`: the standard blocks of each prompt.

## Change

- The runner: by default the full pinned text is not in the prompt. The option `include_regulations` stays for a comparison run and its default becomes `false`. The model reads the field `authorities` of the decision record. When the runner shows the record to the model, the authorities are in it with their quotes.
- The grounding check: a citation of a regulation or a statute in a narrative or in an examiner paragraph must be the `cite` of an authority of the record, or a shorter form of it that names the same paragraph. Any other citation is a violation. The retry and the fall-back to code-written text do not change. The retry message names the citations that the record has.
- The narrative role (the report across regimes): the same rule, with the authorities of all records of the batch.
- The code-written texts (the deterministic narrative, the examiner paragraphs, the loan officer sheet) take a citation from the authorities of the record or from the template catalog, which `scripts/trace_spec.py` keeps equal.
- The standard blocks of the prompts and `builders/narrative_contract.md`: the second source of the narrator is "the authorities in the decision record", not "Regulations As Given". Run `python3 -m builders.build prompts`, so that each prompt has the new blocks.
- `agents.yaml`: the comment of the option.
- `tests/test_record_authorities_runtime.py` (new), with a fake backend: no pinned text is in the system prompt by default; the record that the model sees has the authorities; a narrative with a citation that the record lacks is rejected, retried once, then written by code; a narrative with a citation of the record is accepted; the narrative role rejects a citation that no record of the batch has; the result reports which authorities were given.

## Do not change

- Who decides: the classification, the outcomes and the citations come from code.
- The protected checks. A regime specification.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- Date: 2026-12-10 (UTC)
- Command: `python3 -m unittest tests.test_record_authorities_runtime && python3 plans/reg-driven-regimes/tools/plan_tool.py suite`
- Result: exit 0 for both parts, run one after the other. First part: 12 tests, OK. Suite: 895 tests, OK, 8 skipped.
- The suite took 622 seconds. A caller with a 10 minute limit must run it in the background.

## Handoff from step b90 (orchestrator, 2026-12-09)

Before this step, the narrator request of HMDA on a retry is larger than the input bound of 100000 bytes (`BYTE_BOUND` in `tests/test_anthropic_live_parity.py` and `tests/test_openai_live_parity.py`). The guard then refuses the request, and these two tests fail (16 fallbacks, not 18):

- `test_anthropic_live_accounting.LiveRunAccountingTests.test_fallbacks_are_reported_and_leave_no_successful_narrative_denominator_for_those_roles`
- `test_openai_live_parity_accounting.LiveRunAccountingTests.test_fallbacks_are_reported_and_not_counted_as_narratives`

Step b90 ran the suite without them. The gate of this step runs the full suite with them. When the narrator gets only the authorities of the record, the request must be under the bound. Do not raise the bound and do not change the two tests: the bound is a spending control (owner). If the request is still too large, record the size of each request under "Resume notes" and stop.

## Orchestrator decisions (2026-12-10, after attempt 1)

1. `tests/test_openai_live_parity.py` and `tests/test_openai_live_smoke.py` are now in `touches`, for the two test-side changes of the resume notes only: `expected_outbound` adds the regulation header and text only when `include_regulations` is true, and the smoke test expects `AGENTS['ybs']['system_prompt']`. Do not change `BYTE_BOUND`, a request limit, a reservation or a price in these files: they are spending controls of the owner.
2. The rule of `_without_code_wording` stays as the default of this plan: a verbatim copy of code-written wording (rule messages, missing-fact and validation reasons, scope notes) is not judged for citations; any other citation follows the strict rule. The owner can change it at the end of the run. Step `c02` takes the same rule into `AUD-AUTHORITY`. Code-written wording that cites a paragraph that no authority of the record has is a defect of the regime: step `e02` records each case in the issue file of the regime.

## Resume notes

No work remains. The two test-side changes of orchestrator decision 1 are made. No bound, limit, reservation or price changed.

The size handoff from step b90 is satisfied: the two fallback tests are in the suite run of "Record".

Decision for the owner to confirm (in `compliance_common/narrative.py`, `_without_code_wording`):

- A verbatim copy of code-written wording is not judged for citations: rule messages, missing-fact and validation reasons, and the regime scope notes.
- Reason: that wording cites paragraphs that no authority has (for example "12 CFR 1002.13" in the ECOA scope note and "1003.4(a)(12)" in an HMDA message). The narrative contract tells the model to repeat the record's words. Without this rule, the code-written fallback text breaks the citation rule too.
- A citation outside such a copy follows the strict rule. A whole section or a parent paragraph is rejected.
- Step c02/c03 (`AUD-AUTHORITY`) needs the same rule, or the evaluator messages and scope notes must change first.

Other effects:

- Each assembled result now has the field `authorities`. The report and the auditor can read it.
- Each runner result now has the field `authorities_given`.
- Tests that need the full text now set `include_regulations: true`. One YBS fact-check test now cites a policy authority, because that record has no authority for "12 CFR 614.4165".
- `README.md` (near line 427) and `builders/agent_builder.md` (line 28) still say "Regulations As Given". Steps e04 and c04 own those files.
