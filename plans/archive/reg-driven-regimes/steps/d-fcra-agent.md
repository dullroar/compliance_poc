---
id: d-fcra-agent
status: done
depends_on: [d-fcra-evaluator]
touches:
  - compliance_common/templates/catalog/fcra.yaml
  - prompts/fcra.md
  - tests/fixtures/regimes/fcra.json
  - tests/test_fcra_evaluator.py
  - compliance_mcp/fcra/*
lane: none
gate: python3 scripts/trace_spec.py fcra && python3 -m builders.build verify-prompts --domain fcra && python3 -m unittest tests.test_fcra_evaluator
requirements: [R5, R6]
claimed_by: claude sonnet
claimed_at: "2026-12-10T07:09:18Z"
evidence: gate passed 2026-12-10 (driver-verified)
---

# Write the response templates, the prompt and the sample cases of the fcra agent

Write for an agent with no chat history.

## Read first

- `specs/regimes/fcra.md` and `compliance_mcp/fcra/` (the evaluator of the step before).
- `compliance_common/templates/catalog.py` (the doc text at the top) and one catalog file as an example: `compliance_common/templates/catalog/hpml.yaml`.
- `builders/agent_builder.md`. For the prompt you are the builder agent that it describes. Follow it exactly.
- `plans/reg-driven-regimes/reference/regimes.yaml`, the entry `fcra`: the agent name is "FCRA Compliance Agent", the track is "Fair Credit Reporting Act (FCRA), Regulation V, notices to the applicant".

## Change

- `compliance_common/templates/catalog/fcra.yaml`: one rule entry for each requirement, with its basis and with `cite` equal to the citations of the requirement, joined with "; ". One field entry for each fact that the evaluator can report as missing. Write the words for a loan officer and for an examiner. State no fact that the specification lacks.
- `prompts/fcra.md`: write the prompt body, then run `python3 -m builders.build body --domain fcra --file <your file>`. Keep your body file outside the repository.
- `tests/fixtures/regimes/fcra.json`: one JSON object with two cases for the key `fcra_case`. `"fails"` is a covered loan in which each requirement that can fail does fail or lacks its fact. `"not_applicable"` is a loan that the regime does not cover (an agricultural operating loan, where the regime allows it). Use made-up data only. Step `d90-register` puts the cases into the shared loan files.
- `tests/test_fcra_evaluator.py`: add a test that evaluates the two cases of the fixture and checks the compliance result of each.

## Do not change

- `specs/regimes/fcra.md`, `rules.py` (unless a test of the fixture shows an error: then repair it and keep the trace clean), a shared module, `agents.yaml`.

## Done when

- The gate passes: the full trace of the regime, the prompt check and the tests of the regime.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- 2026-12-10: `python3 scripts/trace_spec.py fcra && python3 -m builders.build verify-prompts --domain fcra && python3 -m unittest tests.test_fcra_evaluator` (each part run alone): exit 0, 22 requirements traced, prompt check ok, 45 tests OK.
- Note for step `d90-register`: `tests/test_response_catalog.py` (not part of this gate) wants a CFR section in each `cite` of a `regulation` entry. Nine FCRA entries cite only 15 U.S.C. 1681m, as `trace_spec.py` requires, so `test_regulation_entries_cite_a_section_pinned_in_a_rule_pack_snapshot` fails for them. That test must accept a pinned statute.

## Resume notes

(none)
