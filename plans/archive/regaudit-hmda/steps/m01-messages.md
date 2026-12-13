---
id: m01-messages
status: done
depends_on: [e08-descriptions-and-tests]
touches:
  - compliance_mcp/hmda/*
  - tests/test_hmda_evaluator.py
  - tests/fixtures/regimes/hmda.json
  - compliance_common/templates/catalog/hmda.yaml
lane: none
gate: python3 scripts/check_wording.py hmda --messages && PYTHONPATH=tests python3 scripts/trace_spec.py hmda --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_hmda_evaluator
requirements: [R3]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T20:33:19Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The rule messages state the fact of the case

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hmda/goal.md` and `plans/archive/regaudit-hmda/plan.md`.
- `plans/archive/regaudit/reference/audits/hmda.md`: the findings HMDA-F02, HMDA-F14, HMDA-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/formats.md`, part F1: what a rule message says.
- `compliance_mcp/hmda/rules.py` and `tests/test_hmda_evaluator.py`.

## Change

- Messages of HMDA-INSTITUTION, HMDA-DWELLING, HMDA-EXCL-AGRICULTURAL and HMDA-EXCL-FIDUCIARY-CAPACITY start with "The case records that ...". Use "partially exempt transaction", not "partially exempt institution" (`rules.py`, `lar.py`).
- The `review_required` message of HMDA-EXCL-FIDUCIARY-CAPACITY names the action and both readings in one sentence - 1003.2(b)(1), 1003.2(e) and comment 3(c)(11)-1 exclude the request; 1003.3(c)(1) names only a loan "originated or purchased".
- Remove the developer command from the missing-fact reason of `apr`/`apor` (`rules.py` line 178), and shorten the item reason that ends with "absence from the input is not proof it is absent from the register".
- Each of the 22 fixed messages of `rules.py` and the 22 fixed `not_satisfied` messages of `lar.py` names the reported value or the fact of the case (part "Narrative facts" of the report).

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

Gate: `python3 scripts/check_wording.py hmda --messages && PYTHONPATH=tests python3 scripts/trace_spec.py hmda --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_hmda_evaluator`
Result: each part passed (wording ok, 58 requirements traced, 81 tests ok). Date: 2026-12-12.
Notes: `EVALUATOR_VERSION` and the pack manifest are 0.3.9. A message with more than one problem gives the first problem and the count of the others, to keep one sentence of at most 25 words. The F1 limit of no citation replaced the instruction to name 1003.2(b)(1), 1003.2(e), comment 3(c)(11)-1 and 1003.3(c)(1) in the fiduciary message: the message names both readings and the catalog carries the citations.

## Resume notes

(none)
