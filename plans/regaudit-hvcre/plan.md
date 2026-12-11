---
gist: "Read me when: you run or review the plan that brings the regime `hvcre` in line with its regulation audit of 2026-12-11."
---

# Plan: regulation audit of the regime `hvcre`

High volatility commercial real estate (12 CFR 628.2). This plan is one of the series that plan [regaudit](../regaudit/plan.md) drives. Do not start it by hand before the opening steps of `regaudit` are done: its gates need `scripts/check_wording.py` and the tight forms in the shared code. `plans/regaudit/tools/series.py` starts it, on a branch that comes from the plan branch of `regaudit`, and merges the result back.

The requirements and the protected checks are in [spec.md](./spec.md). The audit report is [reference/audits/hvcre.md](../regaudit/reference/audits/hvcre.md) of plan `regaudit`.

`plans/regaudit/tools/make_regime_plans.py` wrote this folder from `plans/regaudit/reference/regimes/hvcre.yaml`. Before the plan starts, change that file and run the generator. After the plan started, change the step files.

## Approach

The steps follow the order "the specification leads": first the specification and the issue file, then the evaluator and its tests, then the wording (rule messages, then the catalog), then the prompt, then one step that runs each check of the regime. Each step is small enough for one worker session. The steps make one chain, so one worker runs at a time.

Verdict of the audit: needs-work. Findings: S1 1, S2 1, S3 9, S4 6.

## Steps

| Step | Goal | Findings | Executor |
| --- | --- | --- | --- |
| `s01-issues` | The issue file records the open questions, the readings and the three gaps that the plan closes | HVCRE-F01, HVCRE-F02, HVCRE-F03, HVCRE-F13, HVCRE-F15, issue "HVCRE-EXCL-AGRICULTURAL sections that are not pinned", issue "HVCRE-EXCL-CAPITAL appraisal and evaluation rules", issue "HVCRE-EXCL-CAPITAL Appendix A limit" | Sonnet |
| `s02-reclass-conditions` | A recorded reclassification with a failed condition of paragraph (6) is a finding | HVCRE-F01 | Sonnet |
| `s03-scope-and-result` | The exclusions decide an unknown definition, and each classification has a stated compliance result | HVCRE-F02, HVCRE-F03, HVCRE-F17 | Sonnet |
| `s04-capital-exclusion` | HVCRE-EXCL-CAPITAL takes its limit from Appendix A and tests the basis of the value | HVCRE-F07, issue "HVCRE-EXCL-CAPITAL Appendix A limit", issue "HVCRE-EXCL-CAPITAL appraisal and evaluation rules" | Sonnet |
| `s05-facts-and-quotes` | A section "Facts of the case" defines each field in the words of the text | HVCRE-F09, HVCRE-F10, HVCRE-F16, issue "HVCRE-EXCL-AGRICULTURAL sections that are not pinned" | Sonnet |
| `e01-reclass-conditions` | A failed condition of a recorded reclassification gives the result of the specification and a finding | HVCRE-F01 | Sonnet |
| `e02-precedence-and-result` | An exclusion that applies decides an unknown definition, and each classification gets its stated result | HVCRE-F02, HVCRE-F03 | Sonnet |
| `e03-appendix-a-limit` | HVCRE-EXCL-CAPITAL takes the limit from the pinned Appendix A table and the record shows it | HVCRE-F07, issue "HVCRE-EXCL-CAPITAL Appendix A limit" | Sonnet |
| `e04-value-basis` | The capital exclusion tests the basis of the value, rejects a zero value and names the missing field | HVCRE-F11, HVCRE-F12, issue "HVCRE-EXCL-CAPITAL appraisal and evaluation rules" | Sonnet |
| `e05-agricultural-facts` | The agricultural exclusion reads three supplied facts in place of one | HVCRE-F05, issue "HVCRE-EXCL-AGRICULTURAL sections that are not pinned" | Sonnet |
| `e06-record-and-schema` | The schema defines each fact, accepts an unknown number, and the record lists the facts that decided it | HVCRE-F09, HVCRE-F16, HVCRE-F17 | Sonnet |
| `e07-test-gaps` | The tests cover each case that the audit names as not exercised | HVCRE-F14 | Sonnet |
| `m01-messages` | The rule messages state the fact of the case | HVCRE-F01, HVCRE-F07, HVCRE-F15 | Sonnet |
| `c01-catalog` | The catalog uses the words of the text and routes each fact of the institution to a referral | HVCRE-F04, HVCRE-F05, HVCRE-F06, HVCRE-F07, HVCRE-F08, HVCRE-F09 | Sonnet |
| `a01-prompt` | Build the prompt of the agent again from the specification | HVCRE-F01, HVCRE-F03, HVCRE-F07 | Sonnet |
| `v01-verify` | Run each check of the regime | - | script |

## New regulation text

The audit found that the rule pack lacks the text below. The operator pins it in step `a11-pin-sources` of plan `regaudit`, before the series starts.

- Appendix A to 12 CFR part 628: the loan-to-value limit of each loan category for HVCRE-EXCL-CAPITAL (deferred issue "Appendix A limit", HVCRE-F07)
- 12 CFR 619.9025: the definition of agricultural land for HVCRE-EXCL-AGRICULTURAL (deferred issue "sections that are not pinned")
- 12 CFR 613.3000: bona fide farmers for HVCRE-EXCL-AGRICULTURAL (deferred issue "sections that are not pinned"); the `elig` pack already pins the same section
- 12 CFR 614.4260: evaluations in lieu of appraisals, paragraph (c), for HVCRE-EXCL-CAPITAL (deferred issue "appraisal and evaluation rules"); the `cev` pack already pins the same section

## Owner questions

A finding in this list needs a decision of the owner or of counsel. The plan does the default.

1. **What is the result when the case records a reclassification and a failed condition of paragraph (6) (HVCRE-F01)?** Default of this plan: Non-Compliant, classification HVCRE, status Determined. The message names the failed condition. The issue file records the question for counsel. Effect: With the answer "Potential Issue" the steps spec `reclass-conditions` and evaluator `reclass-conditions` map `not_satisfied` to Potential Issue and Review Required. No step is removed.
2. **Which compliance result does each classification of a definition get (HVCRE-F03)?** Default of this plan: Not Applicable when HVCRE-EFFECTIVE or HVCRE-DEFINITION is `does_not_apply`. A determined HVCRE, and a Non-HVCRE by exclusion or by reclassification, stay Compliant, and the specification states that Compliant means "the classification is determined and no recorded fact contradicts the text". The issue file records the question. Effect: With another mapping the steps spec `scope-and-result` and evaluator `precedence-and-result` follow it. The parent plan repairs the shared test in each case.
3. **Does the regime pin Appendix A to part 628 and take the loan-to-value limit from its table (deferred issue "HVCRE-EXCL-CAPITAL Appendix A limit")?** Default of this plan: Yes. The pack pins the appendix, the case records the loan category, and the evaluator takes the limit from the pinned table. This changes the "Out of scope" line. Effect: With the answer "no" the source of the appendix is removed, and the steps spec `capital-exclusion` and evaluator `appendix-a-limit` keep the supplied limit and do only HVCRE-F07.
4. **Does the regime split the agricultural fact into three supplied facts and pin 12 CFR 619.9025 (deferred issue "HVCRE-EXCL-AGRICULTURAL sections that are not pinned")?** Default of this plan: Yes. The three facts are the land (agricultural land or aquatic real estate), the agricultural or aquatic needs, and the bona fide farmer status under 12 CFR 613.3000. Effect: With the answer "no" the sources 12 CFR 619.9025 and 613.3000 are removed, and the step evaluator `agricultural-facts` is removed. The catalog step still routes the one fact to `refer` (HVCRE-F05).
5. **Does the regime add supplied facts for the basis of the value and the 12 CFR 614.4260(c) permission (deferred issue "HVCRE-EXCL-CAPITAL appraisal and evaluation rules")?** Default of this plan: Yes. A fact that is not recorded gives `unable_to_determine` for HVCRE-EXCL-CAPITAL. Effect: With the answer "no" the source 12 CFR 614.4260 is removed, the issue stays deferred, and the step evaluator `value-basis` does only HVCRE-F11 and HVCRE-F12.
6. **What do "farm property construction and land development" ("and" read as "or") and "any loan made prior to January 1, 2025" mean for a renewed or refinanced loan (HVCRE-F13)?** Default of this plan: Not in this plan. The present readings stay ("or"; `loan_date` is the date the loan was made). The step spec `issues` records both readings for counsel. Effect: With another answer a later plan changes HVCRE-EXCL-AGRICULTURAL or HVCRE-EFFECTIVE. No step of this plan changes.
7. **Do the pack value files that hold regulatory numbers keep the type `institution_policy` (HVCRE-F15)?** Default of this plan: Not in this plan. The type stays, because other packs use the same type. The step spec `issues` records the question. The messages step builds the percent text from the pack value. Effect: With the answer "change it" the parent plan changes the type for all packs. No step of this plan changes.

## Findings with no step

- HVCRE-F03: Shared part only (the steps do the rest): `tests/test_agent_runner.py:385` expects `("Non-HVCRE", "Compliant")` for the sample loan; the parent plan changes it to the result of the new mapping (Not Applicable with the default).
- HVCRE-F05: Shared part only (the catalog step does the rest): `tests/test_loan_officer_sheet.py:210` holds the old customer sentence of `property.agricultural_land_bona_fide_farmer` as golden text; the parent plan replaces it with the new fields and `route: refer`.
- HVCRE-F14: Shared part only (the step evaluator `test-gaps` does the rest): `sample_loan.json` has `loan_date` 2024-05-01, so the sample run stops at HVCRE-EFFECTIVE, and `hvcre_case` has no agricultural fact; a second sample case after 2025-01-01 is an owner decision of the parent plan.
- HVCRE-F15: Shared part only (the messages step does the rest): the type `institution_policy` of the pack value files is a convention of all packs; the parent plan decides the type name for all regimes.

## Parallelism

None in this plan. The regime plans of the series can run at the same time, because each one changes only the files of its regime.

## Risks

- A fix changes a result of a shared loan file, and a shared test fails. The steps of this plan do not run the shared tests. The closing step `z01-join` of plan `regaudit` repairs them with the full suite.
- A finding rests on text that the rule pack does not pin, and the fetch fails. The specification step then keeps the more restrictive reading and records the open question.
- An audit finding is wrong. The worker reads the pinned text first. Where the text does not support the finding, the worker makes no change and records the difference.