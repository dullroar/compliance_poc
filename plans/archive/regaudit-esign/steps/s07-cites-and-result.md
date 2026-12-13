---
id: s07-cites-and-result
status: done
depends_on: [s06-each-consumer]
touches:
  - specs/regimes/esign.md
  - specs/regimes/issues/esign.md
  - compliance_mcp/esign/pack/manifest.yaml
  - compliance_common/templates/catalog/esign.yaml
lane: none
gate: python3 scripts/check_regime_spec.py esign && PYTHONPATH=tests python3 scripts/trace_spec.py esign --stage spec && python3 plans/archive/regaudit/tools/plan_tool.py check-conventions esign
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T03:21:12Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Each requirement cites its subclause, ESIGN-RECORD-RETAINABLE asks for a review, and the specification states the result

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-esign/goal.md` and `plans/archive/regaudit-esign/plan.md`.
- `plans/archive/regaudit/reference/audits/esign.md`: the findings ESIGN-F10, ESIGN-F13, ESIGN-F16. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/esign.md` and `specs/regimes/issues/esign.md`.
- The pinned text in `compliance_mcp/esign/pack/sources/`. It is your only regulation text.

## Change

- Cite (B)(i)(I), (B)(i)(II), (B)(iv)(I), (B)(iv)(II), (D)(i)(I) and (D)(i)(II) of 15 U.S.C. 7001(c)(1) in the six requirements that ESIGN-F13 names, each with the quote of its subclause.
- ESIGN-RECORD-RETAINABLE says that 7001(e) states a consequence ("may be denied") and no duty. A record that the case records as not retainable gives `review_required` in place of `not_satisfied`: a reviewer judges if the lender gives the record again.
- The outcomes of ESIGN-RECORD-RETAINABLE are `satisfied`, `review_required` and `unable_to_determine`. A result that is not recorded stays `unable_to_determine`. Update the issue entry of ESIGN-F10.
- Add a section "Result" with the mapping from the rule outcomes to the classification, the status and the compliance result. A `review_required` rule with no `not_satisfied` rule gives Potential Issue with the status Review Required.
- With ESIGN-COVERAGE `unable_to_determine` and a rule `not_satisfied`, the result is Potential Issue and the status is Unable To Determine (suite convention S-1).

## Rules of this kind of step

- Orchestrator, 2026-12-12: `tests/test_esign_evaluator.py` (`test_each_catalog_cite_is_the_citations_of_the_requirement`) checks that the `cite` of each catalog entry joins the cites of its requirement, and the gate of this step runs it. When you add, remove or change an authority of a requirement, change the `cite` of that entry in `compliance_common/templates/catalog/esign.yaml` to match, in the same step. Change nothing else in the catalog: the step `c01-catalog` does the rest.
- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".
- Suite convention S-1 (`plans/archive/regaudit/reference/owner-decisions.md`): the specification states the mapping from the rule outcomes to the classification, the status and the compliance result. A recorded failure is a violation only when the record shows that the duty exists. When a rule is `not_satisfied` and the rule or the fact that decides whether the regime covers the transaction is `unable_to_determine`, the compliance result is Potential Issue and the status is Unable To Determine, not Non-Compliant. If the specification states another mapping, change it and add an issue entry that names the old mapping. If the regime has no coverage rule, state that S-1 does not apply.
- Suite convention S-3: when each `not_satisfied` rule of a record has the basis `institution_policy` (mark P or S), the compliance result is Potential Issue, not Non-Compliant. Non-Compliant needs one `not_satisfied` rule with the basis `regulatory`. State this in the mapping. If the regime has no requirement with the mark P or S, state that S-3 does not apply.
- Distinct cites, for the whole specification (not only the requirements of this step): within one requirement, each authority has its own `cite`. When two quotes come from the same paragraph, add the point of each quote to its cite, for example "12 CFR 1024.17(c)(1)(i), cushion" and "12 CFR 1024.17(c)(1)(i), escrow shortage". Change only the cite, never the quote. The catalog step joins these cites, and the wording check rejects a repeated cite.

## Do not change

- Code, tests, the prompt, and the catalog except the cite rule above. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate (run as three simple commands): `check_regime_spec.py esign` ok (20 requirements); `trace_spec.py esign --stage spec` ok; `plan_tool.py check-conventions esign` ok. Also `tests.test_esign_evaluator` `each_catalog_cite` ok. Date: 2026-12-12.
The code still gives `not_satisfied` for ESIGN-RECORD-RETAINABLE and the old result mapping. Steps `e05-missing-facts` and `c01-catalog` change them.

## Resume notes

(none)
