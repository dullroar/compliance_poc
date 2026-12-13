---
id: m01-messages
status: done
depends_on: [e03-record-names]
touches:
  - compliance_mcp/terr/*
  - tests/test_terr_evaluator.py
  - tests/fixtures/regimes/terr.json
  - compliance_common/templates/catalog/terr.yaml
lane: none
gate: python3 scripts/check_wording.py terr --messages && PYTHONPATH=tests python3 scripts/trace_spec.py terr --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_terr_evaluator
requirements: [R3]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T21:41:33Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The rule messages state the fact of the case

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-terr/goal.md` and `plans/archive/regaudit-terr/plan.md`.
- `plans/archive/regaudit/reference/audits/terr.md`: the findings TERR-F06, TERR-F07, TERR-F08, TERR-F10. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/formats.md`, part F1: what a rule message says.
- `compliance_mcp/terr/rules.py` and `tests/test_terr_evaluator.py`.

## Change

- Each message names what the record shows - the recorded location, the institution IDs, "late" or "not given", the finding of the lender, the reason of Not Covered. Today each of the nine rules has one fixed sentence for every outcome (part "Narrative facts" of the report).
- Use the terms of the regulation text that TERR-F08 lists.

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

Gate: `python3 scripts/check_wording.py terr --messages && PYTHONPATH=tests python3 scripts/trace_spec.py terr --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_terr_evaluator`
Result: each part exits 0 (90 tests ok). Date: 2026-12-12.
`EVALUATOR_VERSION` is 0.5.0. The pack manifest version is unchanged.

## Resume notes

(none)
