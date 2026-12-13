---
id: m01-messages
status: done
depends_on: [e08-boundary-tests]
touches:
  - compliance_mcp/llim/*
  - tests/test_llim_evaluator.py
  - tests/fixtures/regimes/llim.json
  - compliance_common/templates/catalog/llim.yaml
lane: none
gate: python3 scripts/check_wording.py llim --messages && PYTHONPATH=tests python3 scripts/trace_spec.py llim --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_llim_evaluator
requirements: [R3]
tier: standard
claimed_by: codex cli-default
claimed_at: "2026-12-13T04:36:46Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The rule messages state the figures of the case

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-llim/goal.md` and `plans/archive/regaudit-llim/plan.md`.
- `plans/archive/regaudit/reference/audits/llim.md`: the findings LLIM-F04, LLIM-F08, LLIM-F16. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/formats.md`, part F1: what a rule message says.
- `compliance_mcp/llim/rules.py` and `tests/test_llim_evaluator.py`.

## Change

- Each message names what the record shows. Today each of the 18 rules has one fixed sentence (part "Narrative facts" of the report). Give the total, the limit, the base, the dates and the advances from the record.
- A failed permission rule says which condition failed. It does not state the permission.
- Take the numbers 15 percent and 90 days from the pack values, not from fixed text (LLIM-F16).
- The message of LLIM-TRANSITION-COMMITMENT names the commitment date, the commitment amount and the funded amount. The message of LLIM-LIMIT for `review_required` names the permission rule that applies (LLIM-F08).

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

## Resume notes

(none)
