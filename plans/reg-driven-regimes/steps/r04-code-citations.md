---
id: r04-code-citations
status: pending
depends_on: [r03-decide-earlier-regimes]
touches:
  - specs/regimes/*
  - plans/reg-driven-regimes/spec.md
  - compliance_mcp/*
  - compliance_common/templates/catalog/*
  - tests/*
lane: none
gate: python3 plans/reg-driven-regimes/tools/plan_tool.py check-group all && python3 plans/reg-driven-regimes/tools/plan_tool.py check-install && python3 plans/reg-driven-regimes/tools/plan_tool.py suite
requirements: [R1, R2, R10]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Give each citation in code-written wording an authority of its record

Write for an agent with no chat history. The orchestrator added this step on 2026-12-10, on the direction of the owner.

## Read first

- `compliance_common/narrative.py`: `_without_code_wording`, `record_citations`, `citation_violations`, `grounding_violations`.
- The issue files in `specs/regimes/issues/`. Step `e02-spec-revision` recorded there each rule message, reason or scope note that cites a paragraph that no authority of its record has.
- `specs/regimes/README.md` and `plans/reg-driven-regimes/spec.md`.

## Why

The narrative check lets a model copy wording that code wrote (rule messages, missing-fact and validation reasons, scope notes) without a check of its citations. Some of that wording names a paragraph, for example a cross-reference, whose text is not in the authorities of the record. The rule itself comes from the regulation, but a reader cannot see the cited text. In a demonstration that is driven by the regulation, each cited paragraph must have its text in the record.

## Change

1. Find each case: run each regime's evaluator on its test fixtures and on `tests/fixtures/loan_every_regime_fails.json` and `sample_loan.json`. Collect each citation in code-written wording that `record_citations` of the same record does not contain. Use the e02 entries as a start, not as the full list.
2. Fix each case in the regime:
   - If the cited paragraph is in a pinned source, add it as an authority of the rule (the specification first, with a verified quote; then the pack export).
   - If it is not pinned, change the wording so that it cites only a paragraph that the record has, or no paragraph.
3. Mark each related issue entry `Status: applied` with a one-line decision.
4. Add a test, in a new file `tests/test_code_wording_citations.py`: for every registered regime and the fixtures of step 1, each citation in code-written wording is in `record_citations` of the record.
5. Keep `_without_code_wording` as it is. It stays as a safety net for the model's copy of the wording.
6. Update `specs/regimes/README.md` (the count of deferred issues of each regime, after steps r02 and r03) and the status line of `plans/reg-driven-regimes/spec.md`.

A specification that changed gets `revision` raised by one, and a new export of its authorities. Repair the tests that hold a hash or a decision ID of a changed pack.

## Do not change

- The protected checks (see `goal.md`). A pinned source.
- A spending limit, a byte bound, a request limit, a reservation or a price.
- A requirement of `plans/reg-driven-regimes/spec.md`.

## Done when

- The new test passes for every regime, and the gate passes.

## Record

The driver records the evidence when the gate passes. Under "Resume notes", list the count of cases fixed for each regime, by kind: authority added or wording changed.

## Resume notes

(none)
