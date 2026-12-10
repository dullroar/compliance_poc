---
id: d90-register
status: pending
depends_on: [d-atr-agent, d-respa-agent, d-mla-agent, d-fcra-agent, d-esign-agent, d-brr-agent, d-elig-agent, d-terr-agent, d-cev-agent, d-llim-agent]
touches:
  - tests/test_live_parity_common.py
  - tests/test_floor_bar.py
  - tests/test_anthropic_live_parity.py
  - tests/test_openai_live_parity.py
  - compliance_common/narrative.py
  - agents.yaml
  - orchestrator/launcher.py
  - orchestrator/config.py
  - Dockerfile
  - README.md
  - sample_loan.json
  - compliance_mcp/auditor/*
  - compliance_common/templates/catalog/auditor.yaml
  - builders/sources.yaml
  - builders/sources.lock.yaml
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
  - tests/test_builders.py
  - tests/live_parity_common.py
  - tests/test_live_every_regime.py
  - compliance_mcp/atr/*
  - compliance_mcp/respa/*
  - compliance_mcp/mla/*
  - compliance_mcp/fcra/*
  - compliance_mcp/esign/*
  - compliance_mcp/brr/*
  - compliance_mcp/elig/*
  - compliance_mcp/terr/*
  - compliance_mcp/cev/*
  - compliance_mcp/llim/*
  - tests/test_atr_evaluator.py
  - tests/test_respa_evaluator.py
  - tests/test_mla_evaluator.py
  - tests/test_fcra_evaluator.py
  - tests/test_esign_evaluator.py
  - tests/test_brr_evaluator.py
  - tests/test_elig_evaluator.py
  - tests/test_terr_evaluator.py
  - tests/test_cev_evaluator.py
  - tests/test_llim_evaluator.py
  - compliance_common/templates/catalog/atr.yaml
  - compliance_common/templates/catalog/respa.yaml
  - compliance_common/templates/catalog/mla.yaml
  - compliance_common/templates/catalog/fcra.yaml
  - compliance_common/templates/catalog/esign.yaml
  - compliance_common/templates/catalog/brr.yaml
  - compliance_common/templates/catalog/elig.yaml
  - compliance_common/templates/catalog/terr.yaml
  - compliance_common/templates/catalog/cev.yaml
  - compliance_common/templates/catalog/llim.yaml
  - prompts/atr.md
  - prompts/respa.md
  - prompts/mla.md
  - prompts/fcra.md
  - prompts/esign.md
  - prompts/brr.md
  - prompts/elig.md
  - prompts/terr.md
  - prompts/cev.md
  - prompts/llim.md
lane: none
gate: python3 plans/reg-driven-regimes/tools/plan_tool.py check-group new && python3 plans/reg-driven-regimes/tools/plan_tool.py check-registry && python3 plans/reg-driven-regimes/tools/plan_tool.py suite --except test_the_default_selection_is_every_registered_domain_then_the_auditor_and_never_the_narrator
requirements: [R6, R9]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Register the new regimes: the agent registry, the shared loan files, the auditor and the shared tests

Write for an agent with no chat history.

## Read first

- `plans/reg-driven-regimes/spec.md`, requirements R6 and R9.
- `agents.yaml`, `orchestrator/launcher.py`, `sample_loan.json`, `tests/fixtures/loan_every_regime_fails.json`, `compliance_mcp/auditor/pack/thresholds.yaml` (`expected_agents`).
- `tests/fixtures/regimes/*.json`: the cases that the agent steps wrote.

## Change

- `agents.yaml`: one entry for each new regime, with the next free ports. Each other place that starts or lists the agents (the launcher, the Dockerfile, the README table) follows.
- `sample_loan.json`: the `not_applicable` case of each new regime, unless the sample loan is a loan that the regime covers. The sample loan stays one coherent loan: use the facts that it has.
- `tests/fixtures/loan_every_regime_fails.json`: the `fails` case of each new regime.
- The auditor: the new agents are expected agents. Add a consistency check to an existing auditor rule only if its requirement in `specs/regimes/auditor.md` covers it. Update the hashes that the change affects.
- The shared tests: the lists come from the registry (step `a07-regime-registry`). Repair what still holds a count or a list. Add the new regimes to the response fixtures of the fake backends.
- Run `python3 plans/reg-driven-regimes/tools/plan_tool.py check-group new` and `python3 plans/reg-driven-regimes/tools/plan_tool.py suite`. Repair each failure. If a failure shows an error in an evaluator, repair it and keep the trace of that regime clean.

## Do not change

- A regime specification. The protected checks. `orchestrator/batch.py` and `orchestrator/graph_engine.py` (step `e01-graph`).

## Done when

- The gate passes: each new regime has a full trace, the registry is complete, and the full offline suite passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Orchestrator decisions (2026-12-10, after attempt 1)

1. `tests/test_batch_concurrency.py` stays as it is. It is a protected check, and the change of its count (8 to 18) is a decision of the owner. The gate of this step runs the suite without the one test that holds the count (`suite --except`). Step `e01-graph` runs it and waits for the decision of the owner.
2. The live parity runs keep their spending limit: `RUN_REQUEST_LIMIT = 80` does not change, and no bound, request limit, reservation or price changes. The live parity runs cover the nine domain regimes that were there before this plan, then the auditor and the narrative role. Put that list in `tests/live_parity_common.py` (one named constant, with a comment: the owner can add the ten new regimes with a higher limit, about 135 requests for Anthropic and 116 for OpenAI). The counts of `tests/test_live_parity_common.py` (10 roles, 65 and 56 requests) then stay. Make `tests/test_floor_bar.py` (line 597) and the two live parity test files agree with that list. The orchestrator gives the open choice to the owner.
3. `compliance_common/narrative.py`: repair `deterministic_narrative` so that code-written text has no number that is not a fact of the record (for example "N other rule(s)"). Code-written text must pass the grounding check of its own code. Then remove the work-around from the fakes in `touches`.

## Resume notes

Blocked on 2026-12-10. The change of this step is done. The suite part of the gate cannot pass with the files in `touches`.

- Failing command: `python3 plans/reg-driven-regimes/tools/plan_tool.py suite` (exit 1; 1331 tests, 19 failures, 6 errors)
- Working revision: `49d8231`
- Observed phase: gate and scope
- Saved work: `49d8231` and the commit that holds these notes
- Missing permission or path: the paths and decisions in the list below
- Next verification: after the decisions, `python3 plans/reg-driven-regimes/tools/plan_tool.py suite`

`check-group new`, `check-registry` and `python3 scripts/check_context.py` pass.

### The causes of the 25 failures

1. A protected check cannot pass as written. `tests/test_batch_concurrency.py` line 94 is `self.assertEqual(len(DOMAINS), 8)`, and `DOMAINS` comes from `agents.yaml`. The registry now has 18 domain agents (`18 != 8`). Requirement R9 and this step need those entries. Step `e01-graph` also requires this file to pass with no change. The owner must decide how the file changes.
2. A spending limit of the live parity runs is too low for the registry. `RUN_REQUEST_LIMIT = 80` in `tests/live_parity_common.py`. The worst case of one run is now 135 requests (Anthropic) and 116 (OpenAI). `tests/test_anthropic_live_parity.py` and `tests/test_openai_live_parity.py` assert the limit at import. So six test modules do not load, and these tests fail: eight `DiagnosticTests` and `LiveBackendTests` of `tests/test_floor_bar.py`, the OpenAI guard test of `tests/test_live_every_regime.py`, and `test_totals_fit_the_plan_ceiling`. This step did not raise the limit. The owner must give a higher limit, or must keep the live runs to the nine earlier regimes. The tests in the six modules did not run, so they can show more failures after the decision.
3. Tests outside `touches` hold counts or lists. `tests/test_live_parity_common.py`: 10 roles, and totals of 65 and 56 requests. `tests/test_floor_bar.py` line 597: nine regime names (this test reads the `regime.yaml` files, not `agents.yaml`).
4. A defect in shared code. `deterministic_narrative` in `compliance_common/narrative.py` writes the text `N other rule(s)`. The grounding check refuses that number when no fact of the record holds it. This occurs for `llim` (18) and for the `esign` case of the parity tests. The fake backend of `tests/test_live_parity_common.py` repeats the code text, so two roles fail there. The fakes in `touches` now remove the number. The repair belongs in `compliance_common/narrative.py`.

To finish, add these paths to `touches`: `tests/test_batch_concurrency.py` (needs the decision of item 1), `tests/test_live_parity_common.py`, `tests/test_floor_bar.py`, `tests/test_anthropic_live_parity.py`, `tests/test_openai_live_parity.py` and `compliance_common/narrative.py`.

### Choices of this step that a reviewer should check

- The sample loan is covered by 8 of the 10 new regimes (all but `mla` and `esign`). Its new cases have facts that are made up and agree with the loan.
- The `respa_case`, `mla_case` and `fcra_case` of `sample_loan.json` have the review date 2026-12-09. The made-up pack values of those regimes start on 2026-01-01. With the review date of the loan file (2024-06-01) the audit shows a shared gap that comes only from the demonstration packs.
- The sample cases of `atr` and `brr` keep one open outcome each: the ATR pack amounts cover 2026 only, and the decision notice is dated after the decision.
- The auditor expects the ten new agents. No auditor consistency check changed.
- The size limits of the report tests stay for the nine earlier roles. Each later role has its own allowance.
- The catalog files of `brr`, `elig`, `llim` and `mla` have shorter and plainer sheet texts.
- The response fixtures change each field of the compliant case of a new regime only. The sample and failing cases are used as they are, to limit the test time.
