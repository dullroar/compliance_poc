---
id: c05-rebuild-prompts
status: done
depends_on: [c04-builder-contract]
touches:
  - prompts/*
  - tests/test_builders.py
  - tests/test_agent_runner.py
  - tests/test_agent_parity.py
lane: none
gate: python3 -m builders.build verify-prompts && python3 -m unittest tests.test_builders tests.test_agent_runner tests.test_agent_parity
requirements: [R5]
claimed_by: claude sonnet
claimed_at: "2026-12-10T05:23:24Z"
evidence: gate passed 2026-12-10 (driver-verified)
---

# Build the prompts of the existing agents again under the new builder contract

Write for an agent with no chat history.

## Read first

- `builders/agent_builder.md`. In this step you are the builder agent that it describes. Follow it exactly.
- For each agent: `specs/regimes/<key>.md` and `prompts/<key>.md`.

## Change

- For each of the eight domain agents and the auditor: write the prompt body (the sections that the builder contract asks for), then run `python3 -m builders.build body --domain <key> --file <your file>`. Keep your body files outside the repository.
- The body names the regime in the words of its specification. It holds no number of a regulation and no citation that the specification lacks. It tells the model that the authorities in the record are the only regulation text.
- `prompts/narrative.md` (the report across regimes): the same rule for citations.

## Do not change

- The standard blocks and the Output Contract: the build adds them.
- `builders/`, a regime specification, an evaluator.

## Done when

- The gate passes: each prompt passes `verify-prompts`.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- 2026-12-09: `python3 -m builders.build verify-prompts && python3 -m unittest tests.test_builders tests.test_agent_runner tests.test_agent_parity` exit 0 (each prompt ok; 66 tests ran). The loop agent wrote the bodies. No model API call.

## Resume notes

(none)
