---
id: m01-messages
status: done
depends_on: [e08-test-gaps]
touches:
  - compliance_mcp/hvcre/*
  - tests/test_hvcre_evaluator.py
  - tests/fixtures/regimes/hvcre.json
  - compliance_common/templates/catalog/hvcre.yaml
lane: none
gate: python3 scripts/check_wording.py hvcre --messages && PYTHONPATH=tests python3 scripts/trace_spec.py hvcre --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_hvcre_evaluator
requirements: [R3]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T22:25:34Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The rule messages state the fact of the case

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hvcre/goal.md` and `plans/archive/regaudit-hvcre/plan.md`.
- `plans/archive/regaudit/reference/audits/hvcre.md`: the findings HVCRE-F01, HVCRE-F07, HVCRE-F13, HVCRE-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/formats.md`, part F1: what a rule message says.
- `compliance_mcp/hvcre/rules.py` and `tests/test_hvcre_evaluator.py`.

## Change

- Each `unable_to_determine` message names the missing fact, and each `does_not_apply` message names the condition that failed (part "Narrative facts" of the report, item 1).
- HVCRE-EXCL-RESIDENTIAL and HVCRE-EXCL-SMALL-LOAN give a different message for `applies` and for `does_not_apply`. The capital message names the value basis (as completed or as is) and the limit and its source.
- Build the percent text ("15%") from the pack value `minimum_capital_fraction`, not from a fixed string (HVCRE-F15).
- The messages of HVCRE-EFFECTIVE and HVCRE-IMPLEMENTATION name the closing date and the date of a recorded material change. The HVCRE-IMPLEMENTATION message names the FCA implementation date from `policy.yaml`, not a fixed string.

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

Gate parts run on 2026-12-12: `python3 scripts/check_wording.py hvcre --messages` ok; `python3 scripts/trace_spec.py hvcre --no-catalog` ok (11 requirements); `python3 -m unittest tests.test_hvcre_evaluator` ok (71 tests). `EVALUATOR_VERSION` is now 0.9.1.

## Resume notes

(none)
