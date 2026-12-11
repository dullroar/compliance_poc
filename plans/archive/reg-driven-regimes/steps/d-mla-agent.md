---
id: d-mla-agent
status: done
depends_on: [d-mla-evaluator]
touches:
  - compliance_common/templates/catalog/mla.yaml
  - prompts/mla.md
  - tests/fixtures/regimes/mla.json
  - tests/test_mla_evaluator.py
  - compliance_mcp/mla/*
lane: none
gate: python3 scripts/trace_spec.py mla && python3 -m builders.build verify-prompts --domain mla && python3 -m unittest tests.test_mla_evaluator
requirements: [R5, R6]
claimed_by: claude sonnet
claimed_at: "2026-12-10T07:21:01Z"
evidence: gate passed 2026-12-10 (driver-verified)
---

# Write the response templates, the prompt and the sample cases of the mla agent

Write for an agent with no chat history.

## Read first

- `specs/regimes/mla.md` and `compliance_mcp/mla/` (the evaluator of the step before).
- `compliance_common/templates/catalog.py` (the doc text at the top) and one catalog file as an example: `compliance_common/templates/catalog/hpml.yaml`.
- `builders/agent_builder.md`. For the prompt you are the builder agent that it describes. Follow it exactly.
- `plans/reg-driven-regimes/reference/regimes.yaml`, the entry `mla`: the agent name is "MLA Compliance Agent", the track is "Military Lending Act (MLA)".

## Change

- `compliance_common/templates/catalog/mla.yaml`: one rule entry for each requirement, with its basis and with `cite` equal to the citations of the requirement, joined with "; ". One field entry for each fact that the evaluator can report as missing. Write the words for a loan officer and for an examiner. State no fact that the specification lacks.
- `prompts/mla.md`: write the prompt body, then run `python3 -m builders.build body --domain mla --file <your file>`. Keep your body file outside the repository.
- `tests/fixtures/regimes/mla.json`: one JSON object with two cases for the key `mla_case`. `"fails"` is a covered loan in which each requirement that can fail does fail or lacks its fact. `"not_applicable"` is a loan that the regime does not cover (an agricultural operating loan, where the regime allows it). Use made-up data only. Step `d90-register` puts the cases into the shared loan files.
- `tests/test_mla_evaluator.py`: add a test that evaluates the two cases of the fixture and checks the compliance result of each.

## Do not change

- `specs/regimes/mla.md`, `rules.py` (unless a test of the fixture shows an error: then repair it and keep the trace clean), a shared module, `agents.yaml`.

## Done when

- The gate passes: the full trace of the regime, the prompt check and the tests of the regime.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- 2026-12-10: `python3 scripts/trace_spec.py mla && python3 -m builders.build verify-prompts --domain mla && python3 -m unittest tests.test_mla_evaluator`. Result: exit 0 for each command (run one at a time). The trace has 22 requirements. 33 tests ran.
- In the case `fails`, MLA-STATUS-SAFE-HARBOR gives `review_required`, because it has no outcome that fails. MLA-DISCLOSURE-ORAL and MLA-DISCLOSURE-TOLL-FREE-NUMBER lack their fact, because one case cannot make both of them fail.

## Resume notes

(none)
