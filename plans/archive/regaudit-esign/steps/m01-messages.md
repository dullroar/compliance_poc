---
id: m01-messages
status: done
depends_on: [e07-boundary-tests]
touches:
  - compliance_mcp/esign/*
  - tests/test_esign_evaluator.py
  - tests/fixtures/regimes/esign.json
  - compliance_common/templates/catalog/esign.yaml
lane: none
gate: python3 scripts/check_wording.py esign --messages && PYTHONPATH=tests python3 scripts/trace_spec.py esign --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_esign_evaluator
requirements: [R3]
tier: standard
claimed_by: codex cli-default
claimed_at: "2026-12-13T03:49:32Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The rule messages state the recorded dates and facts of the case

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-esign/goal.md` and `plans/archive/regaudit-esign/plan.md`.
- `plans/archive/regaudit/reference/audits/esign.md`: the findings ESIGN-F01, ESIGN-F07, ESIGN-F08, ESIGN-F09, ESIGN-F10, ESIGN-F14. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/formats.md`, part F1: what a rule message says.
- `compliance_mcp/esign/rules.py` and `tests/test_esign_evaluator.py`.

## Change

- Each message names the dates and the record ID that decided the outcome, for example "The consent is dated 2026-03-06; the first electronic-only required record is dated 2026-03-05." Today there are 23 fixed strings and no f-string (part "Narrative facts").
- The `does_not_apply` message of ESIGN-COVERAGE names the fact that removed the loan: no individual, an agricultural or business purpose, no writing requirement, no electronic record, not in commerce, or a consent before October 1, 2000.
- Use the three statement terms of the specification and the words that ESIGN-F14 lists ("has not withdrawn such consent", "expressly requires", "by a specified method").
- A message of a consumer rule names the consumer whose facts gave the outcome, when the case holds two or more. The `review_required` message of ESIGN-RECORD-RETAINABLE names the record that cannot be kept or reproduced.
- Add a test that the `not_satisfied` message of ESIGN-CONSENT-AFFIRMATIVE has both dates.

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
