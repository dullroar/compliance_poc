---
id: r04-code-citations
status: done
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
claimed_by: claude sonnet
claimed_at: "2026-12-10T23:18:22Z"
evidence: gate passed 2026-12-10 (driver-verified)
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

2026-12-10, in the step worktree: `python3 plans/reg-driven-regimes/tools/plan_tool.py check-group all && python3 plans/reg-driven-regimes/tools/plan_tool.py check-install && python3 plans/reg-driven-regimes/tools/plan_tool.py suite` gave exit 0 (suite: 1426 tests, 8 skipped, about 34 minutes). The three commands ran one at a time.

## Resume notes

Cases fixed on 2026-12-10, by kind. "Authority added" counts the paragraphs added to a requirement.

| Regime | Authority added | Wording changed |
| --- | --- | --- |
| atr | 9 | 0 |
| brr | 1 | 0 |
| ecoa | 4 | 2 (statute section, scope note) |
| elig | 0 | 1 (rule message) |
| fcra | 5 | 2 (two field labels) |
| fzd | 4 | 0 |
| hmda | 24 | 1 (reasons of open facts when an exclusion decides) |
| hpml | 3 | 0 |
| mla | 6 | 0 |
| respa | 2 | 1 (rule message) |
| trid | 2 | 0 |
| vmi | 3 | 1 (template of VMI-SUBSTITUTE) |
| ybs | 0 | 1 (scope note) |

auditor, cev, esign, hvcre, llim and terr had no case.

- The added authorities made the audit request of the every-regime loan 102509 bytes, above the 100000-byte input bound of the live harness. The bound did not change. The auditor adapter now sends each different source hash of a record one time (`source_hashes`), not one time for each authority. `AUD-AUTHORITY` reads the same facts. The request is now 87428 bytes.
- The new test also reads the examiner drafts, which are code-written wording.
- The section summary string of HMDA in `compliance_common/templates/examiner.py` lists each item of a section. A draft names only the failing items, so the test does not read that string. The file is outside `touches`.
- The test sees only the records that the two loans and the evaluator tests make.
