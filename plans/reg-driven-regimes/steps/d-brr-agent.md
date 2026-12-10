---
id: d-brr-agent
status: done
depends_on: [d-brr-evaluator]
touches:
  - compliance_common/templates/catalog/brr.yaml
  - prompts/brr.md
  - tests/fixtures/regimes/brr.json
  - tests/test_brr_evaluator.py
  - compliance_mcp/brr/*
lane: none
gate: python3 scripts/trace_spec.py brr && python3 -m builders.build verify-prompts --domain brr && python3 -m unittest tests.test_brr_evaluator
requirements: [R5, R6]
claimed_by: claude sonnet
claimed_at: "2026-12-10T06:28:15Z"
evidence: gate passed 2026-12-10 (driver-verified)
---

# Write the response templates, the prompt and the sample cases of the brr agent

Write for an agent with no chat history.

## Read first

- `specs/regimes/brr.md` and `compliance_mcp/brr/` (the evaluator of the step before).
- `compliance_common/templates/catalog.py` (the doc text at the top) and one catalog file as an example: `compliance_common/templates/catalog/hpml.yaml`.
- `builders/agent_builder.md`. For the prompt you are the builder agent that it describes. Follow it exactly.
- `plans/reg-driven-regimes/reference/regimes.yaml`, the entry `brr`: the agent name is "Borrower Rights Compliance Agent", the track is "FCA Borrower Rights (12 CFR part 617) at origination".

## Change

- `compliance_common/templates/catalog/brr.yaml`: one rule entry for each requirement, with its basis and with `cite` equal to the citations of the requirement, joined with "; ". One field entry for each fact that the evaluator can report as missing. Write the words for a loan officer and for an examiner. State no fact that the specification lacks.
- `prompts/brr.md`: write the prompt body, then run `python3 -m builders.build body --domain brr --file <your file>`. Keep your body file outside the repository.
- `tests/fixtures/regimes/brr.json`: one JSON object with two cases for the key `brr_case`. `"fails"` is a covered loan in which each requirement that can fail does fail or lacks its fact. `"not_applicable"` is a loan that the regime does not cover (an agricultural operating loan, where the regime allows it). Use made-up data only. Step `d90-register` puts the cases into the shared loan files.
- `tests/test_brr_evaluator.py`: add a test that evaluates the two cases of the fixture and checks the compliance result of each.

## Do not change

- `specs/regimes/brr.md`, `rules.py` (unless a test of the fixture shows an error: then repair it and keep the trace clean), a shared module, `agents.yaml`.

## Done when

- The gate passes: the full trace of the regime, the prompt check and the tests of the regime.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.

- 2026-12-09. `python3 scripts/trace_spec.py brr && python3 -m builders.build verify-prompts --domain brr && python3 -m unittest tests.test_brr_evaluator`: exit 0 for each part (25 requirements traced, prompt check ok, 39 tests ran).
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
