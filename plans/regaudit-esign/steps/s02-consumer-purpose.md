---
id: s02-consumer-purpose
status: pending
depends_on: [s01-issues]
touches:
  - specs/regimes/esign.md
  - specs/regimes/issues/esign.md
  - compliance_mcp/esign/pack/manifest.yaml
  - compliance_common/templates/catalog/esign.yaml
lane: none
gate: python3 scripts/check_regime_spec.py esign && PYTHONPATH=tests python3 scripts/trace_spec.py esign --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: ""
claimed_at: ""
evidence: ""
---

# ESIGN-COVERAGE takes the consumer from 15 U.S.C. 7006(1), an individual with a personal, family or household purpose

Write for an agent with no chat history.

## Read first

- `plans/regaudit-esign/goal.md` and `plans/regaudit-esign/plan.md`.
- `plans/regaudit/reference/audits/esign.md`: the findings ESIGN-F01. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/regaudit/reference/audits/esign.md`, part "Known issues review", and `specs/regimes/issues/esign.md`: the deferred issues "Definitions in 15 U.S.C. 7006 are not pinned". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/esign.md` and `specs/regimes/issues/esign.md`.
- The pinned text in `compliance_mcp/esign/pack/sources/`. It is your only regulation text.

## Change

- ESIGN-COVERAGE gets the authority 15 U.S.C. 7006(1) from the new pinned source. Quote from "means an individual who obtains" to "household purposes". Replace the paragraph that records each natural person who borrows as a consumer. Remove 7006 from "Out of scope".
- The rule reads two facts in place of `recipient_is_consumer`: `recipient_is_individual` (an individual or the legal representative of one) and `primary_purpose` (`personal_family_household`, `agricultural` or `business`). A reviewer records the main purpose of the loan.
- `applies` needs an individual and the purpose `personal_family_household`. `does_not_apply`: the case records no individual, or the purpose `agricultural` or `business`. `unable_to_determine`: one of the two facts is not recorded, and no recorded fact removes the loan.
- Scope says that the regime does not review a loan with an agricultural or business purpose. Add an "Out of scope" line: the agreement of a party that is not a consumer to electronic records (15 U.S.C. 7001(b)(2)) has no rule. Name the issue entry.

## Rules of this kind of step

- Orchestrator, 2026-12-12: `tests/test_esign_evaluator.py` (`test_each_catalog_cite_is_the_citations_of_the_requirement`) checks that the `cite` of each catalog entry joins the cites of its requirement, and the gate of this step runs it. When you add, remove or change an authority of a requirement, change the `cite` of that entry in `compliance_common/templates/catalog/esign.yaml` to match, in the same step. Change nothing else in the catalog: the step `c01-catalog` does the rest.
- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the prompt, and the catalog except the cite rule above. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The specification gives probe P13 the outcome `does_not_apply` for ESIGN-COVERAGE with the purpose `agricultural`, and `unable_to_determine` when the purpose is not recorded.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
