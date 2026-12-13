---
id: m01-messages
status: done
depends_on: [e07-remaining-tests]
touches:
  - compliance_mcp/elig/*
  - tests/test_elig_evaluator.py
  - tests/fixtures/regimes/elig.json
  - compliance_common/templates/catalog/elig.yaml
lane: none
gate: python3 scripts/check_wording.py elig --messages && PYTHONPATH=tests python3 scripts/trace_spec.py elig --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_elig_evaluator
requirements: [R3]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T22:45:19Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The rule messages state the fact of the case

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-elig/goal.md` and `plans/archive/regaudit-elig/plan.md`.
- `plans/archive/regaudit/reference/audits/elig.md`: the findings ELIG-F09, ELIG-F11, ELIG-F13, ELIG-F14, ELIG-F15, ELIG-F19, ELIG-F23. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/formats.md`, part F1: what a rule message says.
- `compliance_mcp/elig/rules.py` and `tests/test_elig_evaluator.py`.

## Change

- Each message names what the record shows (value and threshold for a rule that compares a number). Today each of the 22 rules has one fixed sentence for every outcome (part "Narrative facts" of the report).
- ELIG-COVERAGE gives one message for each reason: title III, bank for cooperatives, not a Farm Credit lender, other financing institution, similar-entity participation, fact not recorded (ELIG-F09). Add tests for probes Q5 and Q6.
- New messages: title III with an association or a Farm Credit Bank (a wrong record or a participation); ELIG-RURAL-HOMEOWNER `review_required` (the borrower will move to the financed home); other credit is "not agricultural and not aquatic" (ELIG-F19).
- Use the words of the text of ELIG-F11 (person), F13 (procedures, all relevant facts), F14 item 5 (2,500 persons), F15 (the lender finances) and F23 ("uncontrolled conditions", no "must" for the objective).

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

Gate: `python3 scripts/check_wording.py elig --messages && PYTHONPATH=tests python3 scripts/trace_spec.py elig --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_elig_evaluator`.
Result (2026-12-12): `check_wording.py elig --messages` passes (it runs the 70 evaluator tests with the same path); `trace_spec.py elig --no-catalog` passes (23 requirements). The shell denied the commands with a `PYTHONPATH=` prefix, so the driver runs the full gate. Messages are in the new file `compliance_mcp/elig/messages.py`. `EVALUATOR_VERSION` is 0.1.8. The catalog text is not changed here (step `c01-catalog`).

## Resume notes

(none)
