---
id: a08-prompt-bodies
status: done
depends_on: [a07-builder-contract]
touches:
  - prompts/*
  - tests/test_builder_contract.py
  - tests/test_builders.py
  - tests/test_agent_runner.py
  - tests/test_response_runtime.py
  - agent_prompts.py
lane: none
gate: python3 -m builders.build verify-prompts && python3 plans/archive/regaudit/tools/plan_tool.py suite
requirements: [R5]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T15:20:37Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# No prompt body asks for the old output

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit/goal.md`, `plan.md` and `spec.md`.
- `builders/build.py`: the commands `body` and `verify-prompts`.
- `builders/agent_builder.md`: what a body holds.
- `docs/design/versions-live-in-artifacts.md`.

## Change

- Read the body of each of the twenty prompts in `prompts/`. The Output Contract block asks for `examiner_narrative` only.
- A prompt body that names the old output (a paragraph for each finding, "Basis", "Effect", a word limit) is wrong now. Correct such a body through `python3 -m builders.build body --domain <key> --file <file>`, with the body in a temporary file outside the repository. Change only the sentences about the output. The regime plans change the regime content of each body later.
- Repair the tests that hold a prompt version or a prompt hash.

## Do not change

- `builders/`.
- The regime content of a prompt body.
- A file outside `touches`. The gate command. A file in `plans/archive/regaudit/acceptance/`, `reference/` or `tools/`.

## Done when

- No prompt body has the words "Basis:", "Effect:" or a word limit of a paragraph.
- `python3 -m builders.build verify-prompts` passes for each agent.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 -m builders.build verify-prompts && python3 plans/archive/regaudit/tools/plan_tool.py suite`.
Result: verify-prompts ok for all 20 agents. Suite: 1456 tests in 68 modules, none failed. Date: 2026-12-12.
Finding: step a07 already rebuilt the 20 prompts. No body names "Basis:", "Effect:" or a paragraph word limit. No prompt or test change was needed. The one use of "paragraph" in `prompts/narrative.md` is the report summary (150 words), not a finding output.
One first run of the suite failed `test_openai_live_parity_accounting` once under parallel load. The test passes alone and in the second run.

## Resume notes

(none)
