---
id: d-esign-agent
status: done
depends_on: [d-esign-evaluator]
touches:
  - compliance_common/templates/catalog/esign.yaml
  - prompts/esign.md
  - tests/fixtures/regimes/esign.json
  - tests/test_esign_evaluator.py
  - compliance_mcp/esign/*
lane: none
gate: python3 scripts/trace_spec.py esign && python3 -m builders.build verify-prompts --domain esign && python3 -m unittest tests.test_esign_evaluator
requirements: [R5, R6]
claimed_by: claude sonnet
claimed_at: "2026-12-10T06:59:11Z"
evidence: gate passed 2026-12-10 (driver-verified)
---

# Write the response templates, the prompt and the sample cases of the esign agent

Write for an agent with no chat history.

## Read first

- `specs/regimes/esign.md` and `compliance_mcp/esign/` (the evaluator of the step before).
- `compliance_common/templates/catalog.py` (the doc text at the top) and one catalog file as an example: `compliance_common/templates/catalog/hpml.yaml`.
- `builders/agent_builder.md`. For the prompt you are the builder agent that it describes. Follow it exactly.
- `plans/reg-driven-regimes/reference/regimes.yaml`, the entry `esign`: the agent name is "E-SIGN Compliance Agent", the track is "Electronic Signatures in Global and National Commerce Act (E-SIGN), consumer consent".

## Change

- `compliance_common/templates/catalog/esign.yaml`: one rule entry for each requirement, with its basis and with `cite` equal to the citations of the requirement, joined with "; ". One field entry for each fact that the evaluator can report as missing. Write the words for a loan officer and for an examiner. State no fact that the specification lacks.
- `prompts/esign.md`: write the prompt body, then run `python3 -m builders.build body --domain esign --file <your file>`. Keep your body file outside the repository.
- `tests/fixtures/regimes/esign.json`: one JSON object with two cases for the key `esign_case`. `"fails"` is a covered loan in which each requirement that can fail does fail or lacks its fact. `"not_applicable"` is a loan that the regime does not cover (an agricultural operating loan, where the regime allows it). Use made-up data only. Step `d90-register` puts the cases into the shared loan files.
- `tests/test_esign_evaluator.py`: add a test that evaluates the two cases of the fixture and checks the compliance result of each.

## Do not change

- `specs/regimes/esign.md`, `rules.py` (unless a test of the fixture shows an error: then repair it and keep the trace clean), a shared module, `agents.yaml`.

## Done when

- The gate passes: the full trace of the regime, the prompt check and the tests of the regime.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- 2026-12-09: `python3 scripts/trace_spec.py esign && python3 -m builders.build verify-prompts --domain esign && python3 -m unittest tests.test_esign_evaluator` ran as three commands. Each exited with 0 (20 requirements traced, prompt `ok`, 53 tests).
- The `not_applicable` case is an agricultural operating loan to a company. The specification does not remove a loan because of its purpose, so the case records that no recipient is a consumer.

## Resume notes

(none)
