---
id: m01-messages
status: done
depends_on: [e09-exemption-result]
touches:
  - compliance_mcp/respa/*
  - tests/test_respa_evaluator.py
  - tests/fixtures/regimes/respa.json
  - compliance_common/templates/catalog/respa.yaml
lane: none
gate: python3 scripts/check_wording.py respa --messages && PYTHONPATH=tests python3 scripts/trace_spec.py respa --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_respa_evaluator
requirements: [R3]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T01:15:19Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The rule messages state the fact of the case

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-respa/goal.md` and `plans/archive/regaudit-respa/plan.md`.
- `plans/archive/regaudit/reference/audits/respa.md`: the findings RESPA-F13, RESPA-F14, RESPA-F18, RESPA-F25. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/formats.md`, part F1: what a rule message says.
- `compliance_mcp/respa/rules.py` and `tests/test_respa_evaluator.py`.

## Change

- Each of the 25 rules gets one message for each outcome, with the recorded amounts, dates and parties. Today each message is one fixed sentence that states compliance (part "Narrative facts" of the report).
- A coverage message for `does_not_apply` names the recorded fact that puts the loan outside Regulation X. Remove the citations from the messages (RESPA-F14). Use "settlement", not "closing" (RESPA-F25).
- RESPA-F18: the `not_satisfied` message of each of the five RESPA-AFBA rules says that the arrangement does not have the exemption for the recorded reason. It does not say that a referral fee was paid.

## Rules of this kind of step

- Bring each rule message of this evaluator to part F1: one sentence of at most 25 words that says what the record shows (the value, the date, the party, the fact that is not recorded, or what a reviewer judges). No "must", no "shall", no citation. A rule gives different messages for a finding outcome and for another outcome.
- The sentence of a requirement stays in the catalog and the specification. Do not put it in a message.
- Do not change an outcome, a classification or a result. Raise `EVALUATOR_VERSION` and repair the tests of this regime that hold a message, a hash or a decision ID.

## Do not change

- An outcome, the order of the rules, the specification and the catalog.
- A shared test or a shared loan file.
- A file outside `touches`. The gate command.

## Done when

- A test shows that the `not_satisfied` message of a rule differs from its `satisfied` message, and `tests/test_code_wording_citations.py` passes.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_wording.py respa --messages && PYTHONPATH=tests python3 scripts/trace_spec.py respa --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_respa_evaluator`
Result: all three commands pass (68 tests OK). `EVALUATOR_VERSION` is 0.11.0. Date: 2026-12-12.
`tests.test_code_wording_citations` still fails for `respa` (and other regimes). The failing text is the citation list that the catalog `cite` entries print (for example "12 CFR 1024.2(b) (Federally related mortgage loan)(1)(i)"), not a rule message. Step `c01-catalog` owns it.

## Resume notes

(none)
