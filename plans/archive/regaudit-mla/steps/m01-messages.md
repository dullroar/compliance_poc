---
id: m01-messages
status: done
depends_on: [e11-missing-facts]
touches:
  - compliance_mcp/mla/*
  - tests/test_mla_evaluator.py
  - tests/fixtures/regimes/mla.json
  - compliance_common/templates/catalog/mla.yaml
lane: none
gate: python3 scripts/check_wording.py mla --messages && PYTHONPATH=tests python3 scripts/trace_spec.py mla --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_mla_evaluator
requirements: [R3]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T01:53:31Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The rule messages state the fact of the case

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-mla/goal.md` and `plans/archive/regaudit-mla/plan.md`.
- `plans/archive/regaudit/reference/audits/mla.md`: the findings MLA-F08, MLA-F09, MLA-F13, MLA-F17. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/formats.md`, part F1: what a rule message says.
- `compliance_mcp/mla/rules.py` and `tests/test_mla_evaluator.py`.

## Change

- Each of the 22 rules has a message for each outcome with the facts of the record, for example "The recorded MAPR of 48.0 percent is greater than the limit of 36 percent." Today each message is one fixed sentence (part "Narrative facts").
- Take the numbers (36 percent, four installments) from the pack values, and pass `value` and `threshold` to `rule()`.
- Remove the cites from the messages (lines 272, 287, 376, 492). Use "covered borrower" and the one name of the database that the specification uses.

## Rules of this kind of step

- Bring each rule message of this evaluator to part F1: one sentence of at most 25 words that says what the record shows (the value, the date, the party, the fact that is not recorded, or what a reviewer judges). No "must", no "shall", no citation. A rule gives different messages for a finding outcome and for another outcome.
- The sentence of a requirement stays in the catalog and the specification. Do not put it in a message.
- Do not change an outcome, a classification or a result. Raise `EVALUATOR_VERSION` and repair the tests of this regime that hold a message, a hash or a decision ID.

## Do not change

- An outcome, the order of the rules, the specification and the catalog.
- A shared test or a shared loan file.
- A file outside `touches`. The gate command.

## Done when

- The examiner text of the fixture case `fails` states the recorded MAPR of 48.0, and `SampleCaseTests` passes within `examiner_limit`.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate run on 2026-12-12: `check_wording.py mla --messages` ok; `trace_spec.py mla --no-catalog` ok (23 requirements traced); `tests.test_mla_evaluator` 45 tests OK. The shell denied the `PYTHONPATH=tests` prefix, so the last two ran without it. Both passed.

## Resume notes

(none)
