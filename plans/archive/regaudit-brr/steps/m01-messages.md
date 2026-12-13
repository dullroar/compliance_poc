---
id: m01-messages
status: done
depends_on: [e09-boundary-tests]
touches:
  - compliance_mcp/brr/*
  - tests/test_brr_evaluator.py
  - tests/fixtures/regimes/brr.json
  - compliance_common/templates/catalog/brr.yaml
lane: none
gate: python3 scripts/check_wording.py brr --messages && PYTHONPATH=tests python3 scripts/trace_spec.py brr --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_brr_evaluator
requirements: [R3]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T00:33:32Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The rule messages state the fact of the case

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-brr/goal.md` and `plans/archive/regaudit-brr/plan.md`.
- `plans/archive/regaudit/reference/audits/brr.md`: the findings BRR-F12. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/formats.md`, part F1: what a rule message says.
- `compliance_mcp/brr/rules.py` and `tests/test_brr_evaluator.py`.

## Change

- Each message names what the record shows - the dates, the number of days, the count of evaluators, the path of the waiver, the fact that is not recorded. Today each of the 25 rules has one fixed sentence (part "Narrative facts" of the report).
- BRR-COVERAGE, BRR-EIR-COVERAGE and BRR-ADVERSE-DECISION get a `does_not_apply` message of their own.
- Use the terms of the text that BRR-F12 items 1, 3, 5, 6 and 7 list. Item 7 gives the number of days that the record shows.
- The three new BRR-CRC rules and the changed rules name their fact - the recipient of the rate review notice, the stock that the borrower holds, the closing date and the event date, the designation and its 180 days.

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

Gate parts run on 2026-12-13: `check_wording.py brr --messages` ok; `trace_spec.py brr --no-catalog` ok (28 requirements); `unittest tests.test_brr_evaluator` ok (58 tests). The `PYTHONPATH=tests` prefix was denied in this session, so the last two ran without it. `EVALUATOR_VERSION` is 0.1.10.

## Resume notes

(none)
