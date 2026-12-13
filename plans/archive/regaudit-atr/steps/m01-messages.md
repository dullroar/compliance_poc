---
id: m01-messages
status: done
depends_on: [e11-test-gaps]
touches:
  - compliance_mcp/atr/*
  - tests/test_atr_evaluator.py
  - tests/fixtures/regimes/atr.json
  - compliance_common/templates/catalog/atr.yaml
lane: none
gate: python3 scripts/check_wording.py atr --messages && PYTHONPATH=tests python3 scripts/trace_spec.py atr --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_atr_evaluator
requirements: [R3]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T03:06:06Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The rule messages state the fact of the case

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-atr/goal.md` and `plans/archive/regaudit-atr/plan.md`.
- `plans/archive/regaudit/reference/audits/atr.md`: the findings ATR-F13, ATR-F14. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/formats.md`, part F1: what a rule message says.
- `compliance_mcp/atr/rules.py` and `tests/test_atr_evaluator.py`.

## Change

- Each message names what the record shows. Today 12 rules have one fixed sentence for each outcome, and no rule says which of its conditions failed (part "Narrative facts" of the report). ATR-PREPAY-ALTERNATIVE, ATR-PREPAY-PERMITTED and ATR-APPLIES-REFINANCE name the failed condition.
- Use the terms of the text that ATR-F14 lists - "higher-priced mortgage loan", "an annual percentage rate that cannot increase", "primarily for a business, commercial or agricultural purpose". Remove the citation of `rules.py:476` (ATR-F13).
- ATR-APPLIES-REPAYMENT and ATR-DETERMINATION give a message for each outcome. The message of ATR-DETERMINATION does not say that the determination was reasonable or in good faith.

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

Gate: `python3 scripts/check_wording.py atr --messages && PYTHONPATH=tests python3 scripts/trace_spec.py atr --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_atr_evaluator`
Result: all three parts pass (71 tests ok). Date: 2026-12-12.
Change: `compliance_mcp/atr/rules.py` gives a message for each outcome that states the recorded fact. `EVALUATOR_VERSION` is 0.1.12. No outcome changed. Message paths that the tests do not reach were not run.

## Resume notes

(none)
