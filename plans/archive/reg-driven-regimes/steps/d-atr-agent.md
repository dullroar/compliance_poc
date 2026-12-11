---
id: d-atr-agent
status: done
depends_on: [d-atr-evaluator]
touches:
  - compliance_common/templates/catalog/atr.yaml
  - prompts/atr.md
  - tests/fixtures/regimes/atr.json
  - tests/test_atr_evaluator.py
  - compliance_mcp/atr/*
lane: none
gate: python3 scripts/trace_spec.py atr && python3 -m builders.build verify-prompts --domain atr && python3 -m unittest tests.test_atr_evaluator
requirements: [R5, R6]
claimed_by: claude sonnet
claimed_at: "2026-12-10T06:32:31Z"
evidence: gate passed 2026-12-10 (driver-verified)
---

# Write the response templates, the prompt and the sample cases of the atr agent

Write for an agent with no chat history.

## Read first

- `specs/regimes/atr.md` and `compliance_mcp/atr/` (the evaluator of the step before).
- `compliance_common/templates/catalog.py` (the doc text at the top) and one catalog file as an example: `compliance_common/templates/catalog/hpml.yaml`.
- `builders/agent_builder.md`. For the prompt you are the builder agent that it describes. Follow it exactly.
- `plans/reg-driven-regimes/reference/regimes.yaml`, the entry `atr`: the agent name is "ATR Compliance Agent", the track is "Regulation Z Ability to Repay (ATR) and Qualified Mortgage (QM)".

## Change

- `compliance_common/templates/catalog/atr.yaml`: one rule entry for each requirement, with its basis and with `cite` equal to the citations of the requirement, joined with "; ". One field entry for each fact that the evaluator can report as missing. Write the words for a loan officer and for an examiner. State no fact that the specification lacks.
- `prompts/atr.md`: write the prompt body, then run `python3 -m builders.build body --domain atr --file <your file>`. Keep your body file outside the repository.
- `tests/fixtures/regimes/atr.json`: one JSON object with two cases for the key `atr_case`. `"fails"` is a covered loan in which each requirement that can fail does fail or lacks its fact. `"not_applicable"` is a loan that the regime does not cover (an agricultural operating loan, where the regime allows it). Use made-up data only. Step `d90-register` puts the cases into the shared loan files.
- `tests/test_atr_evaluator.py`: add a test that evaluates the two cases of the fixture and checks the compliance result of each.

## Do not change

- `specs/regimes/atr.md`, `rules.py` (unless a test of the fixture shows an error: then repair it and keep the trace clean), a shared module, `agents.yaml`.

## Done when

- The gate passes: the full trace of the regime, the prompt check and the tests of the regime.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- 2026-12-09: `python3 scripts/trace_spec.py atr && python3 -m builders.build verify-prompts --domain atr && python3 -m unittest tests.test_atr_evaluator`: exit 0. 25 requirements traced, the prompt check is ok, 39 tests ran.

## Resume notes

(none)
