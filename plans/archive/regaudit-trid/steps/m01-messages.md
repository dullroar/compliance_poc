---
id: m01-messages
status: done
depends_on: [e08-corrected-list]
touches:
  - compliance_mcp/trid/*
  - tests/test_trid_evaluator.py
  - tests/fixtures/regimes/trid.json
  - compliance_common/templates/catalog/trid.yaml
lane: none
gate: python3 scripts/check_wording.py trid --messages && PYTHONPATH=tests python3 scripts/trace_spec.py trid --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_trid_evaluator
requirements: [R3]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T16:16:05Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The rule messages state the fact of the case in the terms of the regulation

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-trid/goal.md` and `plans/archive/regaudit-trid/plan.md`.
- `plans/archive/regaudit/reference/audits/trid.md`: the findings TRID-F03, TRID-F07, TRID-F09, TRID-F11, TRID-F12, TRID-F13, TRID-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/trid.md`, part "Known issues review", and `specs/regimes/issues/trid.md`: the deferred issues "TRID charges of (e)(3)(iii)". The audit says that each one gives a wrong answer now.
- `plans/archive/regaudit/reference/formats.md`, part F1: what a rule message says.
- `compliance_mcp/trid/rules.py` and `tests/test_trid_evaluator.py`.

## Change

- Use "consummation", "corrected Closing Disclosure" and "good faith limit" in each message, and "creditor business day" or "specific business day" in the timing messages (TRID-F11). The rule IDs and the field names stay.
- For mail or electronic delivery the message says "considered received", with the delivery date and method. The waiver message says that the case records a written waiver statement and that the evaluator does not test its content.
- TRID-TOLERANCE: one `not_satisfied` message for each of the four states of the cure, with the recorded refund amount and dates; the range of the excess when the group facts are not recorded; the charges that were not tested; the revised amounts that were not used.
- TRID-SCOPE `does_not_apply` names the fact that is false (probes P19a, P19b, P19c). TRID-CREDITOR-OPEN-DAYS says how holidays were counted. Remove the citation "1026.19(e)(3)" from the TRID-TOLERANCE message (TRID-F13).
- TRID-APPLICATION-WINDOW says which period holds the application date: before 2015-10-03, or from 2015-10-03 to 2018-09-30 (TRID-F07).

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
