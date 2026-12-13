---
id: m01-messages
status: done
depends_on: [e07-tests-schema]
touches:
  - compliance_mcp/vmi/*
  - tests/test_vmi_evaluator.py
  - tests/fixtures/regimes/vmi.json
  - compliance_common/templates/catalog/vmi.yaml
lane: none
gate: python3 scripts/check_wording.py vmi --messages && PYTHONPATH=tests python3 scripts/trace_spec.py vmi --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_vmi_evaluator
requirements: [R3]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T21:32:02Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The rule messages state the fact of the case

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-vmi/goal.md` and `plans/archive/regaudit-vmi/plan.md`.
- `plans/archive/regaudit/reference/audits/vmi.md`: the findings VMI-F06, VMI-F08, VMI-F09, VMI-F11. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/formats.md`, part F1: what a rule message says.
- `compliance_mcp/vmi/rules.py` and `tests/test_vmi_evaluator.py`.

## Change

- VMI-DISCLOSURE, VMI-USE and VMI-FIREWALL get one message for each outcome; VMI-FIREWALL names the failed control. VMI-MARITAL-TERMS `not_satisfied` states the recorded terms, not the rule.
- VMI-COVERAGE `does_not_apply` names the false fact. VMI-INQUIRY-LIMIT names the requested item and the recorded permission.
- VMI-SELF-TEST-DISCLOSURE has one message for each outcome. The `not_satisfied` message states that the case records no disclosure for the self-test inquiry, and cites 1002.5(b)(1).
- Remove the parent citations from the messages and the missing-fact reasons of `rules.py` (VMI-F09).
- VMI-OBSERVATION-* `review_required`: "A reviewer judges whether a note by observation or surname was possible." (VMI-F11).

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

Gate (run as three commands; the `PYTHONPATH=tests` prefix was denied in this session, and the commands pass without it):
`check_wording.py vmi --messages` ok; `trace_spec.py vmi --no-catalog` ok (16 requirements); `unittest tests.test_vmi_evaluator` ok (56 tests). Date: 2026-12-12.
Note: the step text asks the self-test message to cite 1002.5(b)(1). The gate forbids a citation in a message, so the message has none.

## Resume notes

(none)
