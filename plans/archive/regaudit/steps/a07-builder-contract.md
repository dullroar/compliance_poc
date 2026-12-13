---
id: a07-builder-contract
status: done
depends_on: [a06-request-content]
touches:
  - builders/agent_builder.md
  - builders/mcp_builder.md
  - builders/narrative_contract.md
  - builders/prompts.py
  - builders/contract.py
  - builders/build.py
  - tests/test_builder_contract.py
  - tests/test_builders.py
  - prompts/*
lane: none
gate: PYTHONPATH=tests python3 -m unittest tests.test_builder_contract tests.test_builders && python3 -m builders.build verify-prompts
requirements: [R5]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T15:16:47Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The builder agents know the tight forms

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit/goal.md`, `plan.md` and `spec.md`.
- `plans/archive/regaudit/reference/formats.md`, all parts.
- `builders/agent_builder.md`, `builders/mcp_builder.md`, `builders/narrative_contract.md`, `builders/prompts.py`, `builders/contract.py`.
- `plans/archive/regaudit/reference/audits/auditor.md`, finding AUD-F20: two wrong sentences in the standard prompt block.

## Change

- `builders/mcp_builder.md`: an evaluator that the builder writes gives rule messages in the form of F1 and a catalog in the form of F2. State the rule "point to the regulation, do not explain it" and the limits. Say that `scripts/check_wording.py` checks them.
- `builders/agent_builder.md`: a prompt body does not hold the output format, a word limit, or a sentence of a requirement. The body says what the agent knows about its regime and what it must not do. The narrator writes `examiner_narrative` only.
- `builders/prompts.py` and `builders/narrative_contract.md`: correct the two sentences of AUD-F20 (a role with `NARRATE_CASE = False`, and an authority with no quote).
- The hard rules of `builders/contract.py` refuse a body that holds a word limit of the output or the words of the old paragraph form ("Requirement:", "Condition:", "Basis:", "Effect:"). Add the tests.
- If a standard block changed, run `python3 -m builders.build prompts` so that each prompt has it.
- Raise the minor part of the agent version in the header line of both builder prompts. The closing step `z05-release-versions` sets the release version.

## Do not change

- The body of a prompt in `prompts/`. The next step corrects the bodies.
- A file outside `touches`. The gate command. A file in `plans/archive/regaudit/acceptance/`, `reference/` or `tools/`.

## Done when

- The two builder prompts name `plans/archive/regaudit/reference/formats.md` or state its rules, so that the builders work after the plan is archived: state the rules, and name the path `docs/regimes.md` for the reader (step `z06-documents` puts the forms there).
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `PYTHONPATH=tests python3 -m unittest tests.test_builder_contract tests.test_builders && python3 -m builders.build verify-prompts`
Result: 37 tests pass, and each prompt verifies. Date: 2026-12-12.
Also run: `python3 scripts/check_context.py` passes.

## Resume notes

(none)
