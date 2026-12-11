---
id: d-terr-agent
status: done
depends_on: [d-terr-evaluator]
touches:
  - compliance_common/templates/catalog/terr.yaml
  - prompts/terr.md
  - tests/fixtures/regimes/terr.json
  - tests/test_terr_evaluator.py
  - compliance_mcp/terr/*
lane: none
gate: python3 scripts/trace_spec.py terr && python3 -m builders.build verify-prompts --domain terr && python3 -m unittest tests.test_terr_evaluator
requirements: [R5, R6]
claimed_by: claude sonnet
claimed_at: "2026-12-10T07:32:32Z"
evidence: gate passed 2026-12-10 (driver-verified)
---

# Write the response templates, the prompt and the sample cases of the terr agent

Write for an agent with no chat history.

## Read first

- `specs/regimes/terr.md` and `compliance_mcp/terr/` (the evaluator of the step before).
- `compliance_common/templates/catalog.py` (the doc text at the top) and one catalog file as an example: `compliance_common/templates/catalog/hpml.yaml`.
- `builders/agent_builder.md`. For the prompt you are the builder agent that it describes. Follow it exactly.
- `plans/reg-driven-regimes/reference/regimes.yaml`, the entry `terr`: the agent name is "Territory Compliance Agent", the track is "FCA Chartered Territory (12 CFR 614.4070)".

## Change

- `compliance_common/templates/catalog/terr.yaml`: one rule entry for each requirement, with its basis and with `cite` equal to the citations of the requirement, joined with "; ". One field entry for each fact that the evaluator can report as missing. Write the words for a loan officer and for an examiner. State no fact that the specification lacks.
- `prompts/terr.md`: write the prompt body, then run `python3 -m builders.build body --domain terr --file <your file>`. Keep your body file outside the repository.
- `tests/fixtures/regimes/terr.json`: one JSON object with two cases for the key `terr_case`. `"fails"` is a covered loan in which each requirement that can fail does fail or lacks its fact. `"not_applicable"` is a loan that the regime does not cover (an agricultural operating loan, where the regime allows it). Use made-up data only. Step `d90-register` puts the cases into the shared loan files.
- `tests/test_terr_evaluator.py`: add a test that evaluates the two cases of the fixture and checks the compliance result of each.

## Do not change

- `specs/regimes/terr.md`, `rules.py` (unless a test of the fixture shows an error: then repair it and keep the trace clean), a shared module, `agents.yaml`.

## Done when

- The gate passes: the full trace of the regime, the prompt check and the tests of the regime.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- 2026-12-10: `python3 scripts/trace_spec.py terr && python3 -m builders.build verify-prompts --domain terr && python3 -m unittest tests.test_terr_evaluator`: exit 0 (9 requirements traced, prompt ok, 57 tests).
- The `fails` case is a loan for operations wholly outside the territory. The five `TERR-OUTSIDE-*` rules fail. `TERR-PARTIAL-NOTICE` and `TERR-PARTIAL-CONCURRENCE` do not apply to it, because one loan cannot be both partly and wholly outside the territory.
- The `not_applicable` case is a loan of a lender that is not a Farm Credit bank or association. The regime covers agricultural loans, so an agricultural operating loan of such a bank or association is not a not-applicable case.
- Not part of this gate: `tests.test_response_catalog` has 52 failures in the entries of other regimes. None names `terr`. Step `d90-register` repairs the shared tests.

## Resume notes

(none)
