---
id: d-cev-agent
status: done
depends_on: [d-cev-evaluator]
touches:
  - compliance_common/templates/catalog/cev.yaml
  - prompts/cev.md
  - tests/fixtures/regimes/cev.json
  - tests/test_cev_evaluator.py
  - compliance_mcp/cev/*
lane: none
gate: python3 scripts/trace_spec.py cev && python3 -m builders.build verify-prompts --domain cev && python3 -m unittest tests.test_cev_evaluator
requirements: [R5, R6]
claimed_by: claude sonnet
claimed_at: "2026-12-10T06:39:38Z"
evidence: gate passed 2026-12-10 (driver-verified)
---

# Write the response templates, the prompt and the sample cases of the cev agent

Write for an agent with no chat history.

## Read first

- `specs/regimes/cev.md` and `compliance_mcp/cev/` (the evaluator of the step before).
- `compliance_common/templates/catalog.py` (the doc text at the top) and one catalog file as an example: `compliance_common/templates/catalog/hpml.yaml`.
- `builders/agent_builder.md`. For the prompt you are the builder agent that it describes. Follow it exactly.
- `plans/reg-driven-regimes/reference/regimes.yaml`, the entry `cev`: the agent name is "Collateral Evaluation Compliance Agent", the track is "FCA Collateral Evaluation Requirements (12 CFR part 614 subpart F)".

## Change

- `compliance_common/templates/catalog/cev.yaml`: one rule entry for each requirement, with its basis and with `cite` equal to the citations of the requirement, joined with "; ". One field entry for each fact that the evaluator can report as missing. Write the words for a loan officer and for an examiner. State no fact that the specification lacks.
- `prompts/cev.md`: write the prompt body, then run `python3 -m builders.build body --domain cev --file <your file>`. Keep your body file outside the repository.
- `tests/fixtures/regimes/cev.json`: one JSON object with two cases for the key `cev_case`. `"fails"` is a covered loan in which each requirement that can fail does fail or lacks its fact. `"not_applicable"` is a loan that the regime does not cover (an agricultural operating loan, where the regime allows it). Use made-up data only. Step `d90-register` puts the cases into the shared loan files.
- `tests/test_cev_evaluator.py`: add a test that evaluates the two cases of the fixture and checks the compliance result of each.

## Do not change

- `specs/regimes/cev.md`, `rules.py` (unless a test of the fixture shows an error: then repair it and keep the trace clean), a shared module, `agents.yaml`.

## Done when

- The gate passes: the full trace of the regime, the prompt check and the tests of the regime.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- 2026-12-09: `python3 scripts/trace_spec.py cev && python3 -m builders.build verify-prompts --domain cev && python3 -m unittest tests.test_cev_evaluator` exited 0 (24 requirements traced, prompt ok, 48 tests).
- Note for step `d90-register`: `tests.test_response_catalog` and `tests.test_loan_officer_sheet` fail on this branch because other new regimes have no catalog file or sample case. These checks do not reach `cev` yet.

## Resume notes

(none)
