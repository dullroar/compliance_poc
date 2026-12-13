---
id: a06-request-content
status: done
depends_on: [a05-officer-sheet]
touches:
  - compliance_common/*
  - agents/*
  - orchestrator/*
  - tests/*
  - benchmarks/*
  - compliance_mcp/auditor/adapter.py
  - compliance_mcp/auditor/pack/*
  - tests/fixtures/*
  - scripts/anthropic_cost_estimator.py
  - scripts/openai_cost_estimator.py
  - README.md
lane: none
gate: python3 plans/archive/regaudit/tools/measure.py check --stage opening && python3 plans/archive/regaudit/tools/plan_tool.py suite
requirements: [R4]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T15:15:31Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# A model request holds what the narrator needs, and no role needs a bound of its own

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit/goal.md`, `plan.md` and `spec.md`.
- `plans/archive/regaudit/reference/formats.md`, part F6.
- `plans/archive/regaudit/reference/why-so-long.md`, the part on the auditor request: the bytes by part, for both shared loans.
- `agents/runner.py` (`_narration_input`), `compliance_common/tools.py` (`seed_anthropic`, `seed_openai`, `seed_ollama`), `compliance_mcp/auditor/adapter.py`, `orchestrator/batch.py` (`auditor_input`), `agents/backends.py`.
- `tests/test_anthropic_live_parity.py`, `tests/test_openai_live_smoke.py`, `tests/test_openai_live_parity.py`, `tests/live_parity_common.py`: the byte bounds and the cost bounds.

## Change

- JSON for a model has no indent.
- The model gets a narration view of the decision record, as F6 says: a finding rule with its message and its authorities; each other rule with its ID and outcome only; the missing facts; the classification, the result and the status. The full record stays in the result object and in the logs. The narrative guard checks the model text against the full record, as today.
- The seeded tool call of a role with `NARRATE_CASE = False` carries the case ID and the sha256 of the canonical input, not the input. The evaluator still gets the full input from code.
- The audit input holds only what a rule of the auditor reads. Find those facts in `compliance_mcp/auditor/rules.py`. The regime plan of the auditor adds rules later and widens the input then.
- Bounds: the largest request of each role is at most 60 000 bytes on both shared loans. Set the byte bound of the live parity tests to 100 000 for each role, remove the separate bound of the auditor (250 000), and calculate the cost bound of one run again from the estimator. Do not make a model call.
- Do not change `usage/anthropic-api-ledger.jsonl` or the ledger of the OpenAI tests. Do not raise a budget.
- `README.md`: correct the sentences on the auditor bound and on what a request holds.

## Do not change

- What the evaluator of a regime gets. Only the model request gets smaller.
- The record that the result object and the logs hold.
- A file outside `touches`. The gate command. A file in `plans/archive/regaudit/acceptance/`, `reference/` or `tools/`.

## Done when

- `python3 plans/archive/regaudit/tools/measure.py check --stage opening` passes with each part.
- No test holds a bound of 250 000 bytes.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 plans/archive/regaudit/tools/measure.py check --stage opening && python3 plans/archive/regaudit/tools/plan_tool.py suite`
Result: opening check 0 problems (largest request 50145 bytes); suite 1453 tests, none failed. Date: 2026-12-12.

## Resume notes

(none)
