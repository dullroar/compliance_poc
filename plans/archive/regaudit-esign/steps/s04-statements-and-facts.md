---
id: s04-statements-and-facts
status: done
depends_on: [s03-time-order]
touches:
  - specs/regimes/esign.md
  - specs/regimes/issues/esign.md
  - compliance_mcp/esign/pack/manifest.yaml
  - compliance_common/templates/catalog/esign.yaml
lane: none
gate: python3 scripts/check_regime_spec.py esign && PYTHONPATH=tests python3 scripts/trace_spec.py esign --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T03:18:13Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Three named statements, a hardware rule of its own, a recorded access result and an outcome for each missing fact

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-esign/goal.md` and `plans/archive/regaudit-esign/plan.md`.
- `plans/archive/regaudit/reference/audits/esign.md`: the findings ESIGN-F04, ESIGN-F09, ESIGN-F11, ESIGN-F12, ESIGN-F14. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/esign.md` and `specs/regimes/issues/esign.md`.
- The pinned text in `compliance_mcp/esign/pack/sources/`. It is your only regulation text.

## Change

- Define the terms "consent statement" (7001(c)(1)(B)), "requirements statement" ((C)(i)) and "revised statement" ((D)(i)), and use them in each requirement. In "Order of the rules", the line about no consent statement does not reach ESIGN-HARDWARE-SOFTWARE-STATEMENT. Update the issue entry "ESIGN-HARDWARE-SOFTWARE-STATEMENT: no statement".
- ESIGN-ACCESS-DEMONSTRATION is `satisfied` only with the recorded result `shows_access: true`. Equal forms without it give `unable_to_determine`. Different forms give `review_required` as now.
- ESIGN-CONSENT-AFFIRMATIVE gives `does_not_apply` when each required record was also given on paper (owner question). An empty `electronic_records` list with `electronic_record_used: true` is not recorded, for each rule. With no consent, no rule asks for `consent.date`.
- State what ESIGN-STATEMENT-TIMING and ESIGN-HARDWARE-SOFTWARE-STATEMENT give when the case records no consent, and update the issue entry "ESIGN-STATEMENT-TIMING: no consent".
- Correct the loose terms of ESIGN-F14 in lines 78 to 82 and 96: one meaning for "manner", and the condition "has not withdrawn such consent" in place of "the lender stops electronic delivery".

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

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py esign && PYTHONPATH=tests python3 scripts/trace_spec.py esign --stage spec`
Result: both parts ok (20 requirements; traced at stage spec). Date: 2026-12-12.
No authority changed, so the catalog cites are unchanged.

## Resume notes

(none)
