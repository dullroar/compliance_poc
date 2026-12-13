---
id: m01-messages
status: done
depends_on: [e08-missing-tests]
touches:
  - compliance_mcp/cev/*
  - tests/test_cev_evaluator.py
  - tests/fixtures/regimes/cev.json
  - compliance_common/templates/catalog/cev.yaml
lane: none
gate: python3 scripts/check_wording.py cev --messages && PYTHONPATH=tests python3 scripts/trace_spec.py cev --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_cev_evaluator
requirements: [R3]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T00:04:22Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The rule messages state the item, the failed condition and the amounts

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-cev/goal.md` and `plans/archive/regaudit-cev/plan.md`.
- `plans/archive/regaudit/reference/audits/cev.md`: the findings CEV-F08, CEV-F12. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/formats.md`, part F1: what a rule message says.
- `compliance_mcp/cev/rules.py` and `tests/test_cev_evaluator.py`.

## Change

- Each message names what the record shows: the collateral item ID, the failed condition, the transaction value and the threshold of the pack. `_check` and `_combine` carry the item and the condition. Today each rule has one fixed sentence ("Narrative facts").
- An `unable_to_determine` result that follows from a missing fact names that fact, for each rule that needs it, not only the first (probe Q7, "Narrative facts" item 4).
- Use the terms of the text "transaction value" and "real estate-related financial transaction", and no "only" for 614.4255(b) (CEV-F08).
- Add a test that asserts the item ID and the amount in one message.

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

Gate: `python3 scripts/check_wording.py cev --messages && PYTHONPATH=tests python3 scripts/trace_spec.py cev --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_cev_evaluator`
Result: each part passed (wording ok, 24 requirements traced, 77 tests ok). Date: 2026-12-12.
Change: a `not_satisfied` verdict now carries the item and the failed condition. `_say` writes each message from the outcome, the items and the amounts. `EVALUATOR_VERSION` and the pack manifest are 0.1.9. The reason of a missing fact names each rule that needs it.

## Resume notes

(none)
