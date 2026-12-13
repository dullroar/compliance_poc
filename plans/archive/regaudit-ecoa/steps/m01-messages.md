---
id: m01-messages
status: done
depends_on: [e09-record-and-tests]
touches:
  - compliance_mcp/ecoa/*
  - tests/test_ecoa_evaluator.py
  - tests/fixtures/regimes/ecoa.json
  - compliance_common/templates/catalog/ecoa.yaml
lane: none
gate: python3 scripts/check_wording.py ecoa --messages && PYTHONPATH=tests python3 scripts/trace_spec.py ecoa --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_ecoa_evaluator
requirements: [R3]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T21:14:29Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The rule messages state the fact of the case

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-ecoa/goal.md` and `plans/archive/regaudit-ecoa/plan.md`.
- `plans/archive/regaudit/reference/audits/ecoa.md`: the findings ECOA-F10, ECOA-F13, ECOA-F16, ECOA-F18. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/formats.md`, part F1: what a rule message says.
- `compliance_mcp/ecoa/rules.py` and `tests/test_ecoa_evaluator.py`.

## Change

- Remove each citation from the messages and the missing-fact reasons of `rules.py` (ECOA-F13 names lines 96, 134, 137, 162 and 253; the citation 1002.13 goes).
- The message of ECOA-ADVERSE-ACTION for `closed_incomplete` says that the application is treated as a refusal, not that 1002.2(c) defines it (ECOA-F16).
- While a counteroffer is open, the messages name the last day of the notice, and ECOA-NOTICE-CONTENT does not say "No adverse action". The number of days comes from the pack, not fixed text.
- Each message that the part "Narrative facts" of the report lists states the record, and each "not recorded" message names the facts or the date that are absent.
- On an incomplete application the timing message names the last day that decided the outcome (receipt or decision date). For 1002.9(e) the message says that the applicant did not inquire and the application is treated as withdrawn.

## Rules of this kind of step

- Bring each rule message of this evaluator to part F1: one sentence of at most 25 words that says what the record shows (the value, the date, the party, the fact that is not recorded, or what a reviewer judges). No "must", no "shall", no citation. A rule gives different messages for a finding outcome and for another outcome.
- The sentence of a requirement stays in the catalog and the specification. Do not put it in a message.
- Do not change an outcome, a classification or a result. Raise `EVALUATOR_VERSION` and repair the tests of this regime that hold a message, a hash or a decision ID.

## Do not change

- An outcome, the order of the rules, the specification and the catalog.
- A shared test or a shared loan file.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_wording.py ecoa --messages && PYTHONPATH=tests python3 scripts/trace_spec.py ecoa --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_ecoa_evaluator`
Result: each command passed (68 tests). Date: 2026-12-12.
Note: `EVALUATOR_VERSION` and the pack manifest version are now 0.2.10. No pack hash changed.

## Resume notes

(none)
