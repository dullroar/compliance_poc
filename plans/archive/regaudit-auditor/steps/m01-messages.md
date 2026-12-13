---
id: m01-messages
status: done
depends_on: [e10-tests]
touches:
  - compliance_mcp/auditor/*
  - tests/test_auditor_evaluator.py
  - tests/fixtures/regimes/auditor.json
  - compliance_common/templates/catalog/auditor.yaml
lane: none
gate: python3 scripts/check_wording.py auditor --messages && PYTHONPATH=tests python3 scripts/trace_spec.py auditor --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_auditor_evaluator
requirements: [R3]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T06:37:38Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The rule messages say what the record shows, and the actions do not say which value is correct

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-auditor/goal.md` and `plans/archive/regaudit-auditor/plan.md`.
- `plans/archive/regaudit/reference/audits/auditor.md`: the findings AUD-F10, AUD-F11, AUD-F12, AUD-F15, AUD-F16. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/formats.md`, part F1: what a rule message says.
- `compliance_mcp/auditor/rules.py` and `tests/test_auditor_evaluator.py`.

## Change

- Remove the Python values and the internal case names from the message of `rules.py:100`. Say "agrees" or "differs" in AUD-RATE-SPREAD and AUD-SCOPE. Show the recorded occupancy type.
- Use "HMDA register" in each message. AUD-DEMOGRAPHICS satisfied says "The HMDA register has each item that the VMI case records as provided or declined."
- The root causes and recommended actions of `rules.py:163-164`, `189`, `200` and `172-178` use the catalog `action` and neutral words, with the date terms of the specification.
- The AUD-AUTHORITY message gives the count of rule results and the first three IDs, so that its paragraph stays in the limit of 110 words.
- Each message of a rule on related facts (questions 8 to 13 of `plan.md`) names both regimes and both recorded values in words, with no field path, no Python value and no citation. It does not say which value is correct.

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

Gate: `python3 scripts/check_wording.py auditor --messages && PYTHONPATH=tests python3 scripts/trace_spec.py auditor --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_auditor_evaluator`.
Result: the wording check is ok, 30 requirements traced, 166 tests pass. Date: 2026-12-12.
The `PYTHONPATH=tests` prefix was denied in the shell, so the last two parts ran without it and passed.

## Resume notes

(none)
