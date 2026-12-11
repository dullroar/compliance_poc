---
id: e06-live-check
status: done
depends_on: [e05-verify]
touches:
  - plans/reg-driven-regimes/results.md
  - usage/*
lane: none
gate: test -s plans/reg-driven-regimes/results.md && python3 scripts/check_context.py
requirements: [R4]
agent: operator
claimed_by: operator
claimed_at: "2026-12-11T08:50:04Z"
evidence: gate passed 2026-12-11 (operator step, driver-verified)
---

# The operator runs one batch with a real model and records how the narrators did

This is an operator step. No agent does it. The loop makes no model call. See `reference/owner-decisions.md`, decision 10. To skip the check, the owner deletes this step.

## Why

Each test of this plan uses a fake model. A fake cannot show whether a real model keeps to the new rule (cite only the authorities of the record). A model that does not keep to it is not a wrong result: code writes the text instead. But the owner must know how often that happens.

## Operator action

1. Choose the provider. The default is a local Ollama model: it costs nothing and needs no reservation. For a provider API, do first what `AGENTS.md` requires ("OpenAI API spending" or "Anthropic API spending"): the estimate for 18 domain agents, the auditor and the narrative role with one retry each, the reservation in the ledger, and after the run the settlement.
2. Start the agents and run one batch with the narrative role on `tests/fixtures/loan_every_regime_fails.json`, and one on `sample_loan.json`, as `README.md` says.
3. Write `plans/reg-driven-regimes/results.md` (with `gist` front matter): the date, the provider and the model; for each batch the number of roles, the number of roles that code answered because the regime does not apply, the number of narratives that the model wrote and that were accepted, the number that code wrote after a rejected model text, and the citations that were rejected. No loan data and no raw model text.
4. Commit the file on the branch of this step.

## Do not change

- Code or a prompt. If the result is poor, that is a finding for the owner and for a later plan.

## Done when

- The gate passes.

## Record

The driver records the evidence when the gate passes.

## Resume notes

(none)
