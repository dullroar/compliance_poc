---
gist: "Read me when: you run or review the plan that brings the regime `ecoa` in line with its regulation audit of 2026-12-11."
---

# Plan: regulation audit of the regime `ecoa`

Equal Credit Opportunity Act, Regulation B (12 CFR part 1002). This plan is one of the series that plan [regaudit](../regaudit/plan.md) drives. Do not start it by hand before the opening steps of `regaudit` are done: its gates need `scripts/check_wording.py` and the tight forms in the shared code. `plans/regaudit/tools/series.py` starts it, on a branch that comes from the plan branch of `regaudit`, and merges the result back.

The requirements and the protected checks are in [spec.md](./spec.md). The audit report is [reference/audits/ecoa.md](../regaudit/reference/audits/ecoa.md) of plan `regaudit`.

`plans/regaudit/tools/make_regime_plans.py` wrote this folder from `plans/regaudit/reference/regimes/ecoa.yaml`. Before the plan starts, change that file and run the generator. After the plan started, change the step files.

## Approach

The steps follow the order "the specification leads": first the specification and the issue file, then the evaluator and its tests, then the wording (rule messages, then the catalog), then the prompt, then one step that runs each check of the regime. Each step is small enough for one worker session. The steps make one chain, so one worker runs at a time.

Verdict of the audit: needs-work. Findings: S1 4, S2 4, S3 8, S4 2.

## Steps

| Step | Goal | Findings | Executor |
| --- | --- | --- | --- |
| `s01-issues` | Record the new open questions and the answers of the audit in the issue file | ECOA-F01, ECOA-F02, ECOA-F03, ECOA-F05, ECOA-F06, ECOA-F07, ECOA-F08, ECOA-F16, ECOA-F18, issue "ECOA-NOTICE-CONTENT small business exceptions", issue "ECOA-NOTICE-RECIPIENT facts", issue "ECOA-SPOUSE-SIGNATURE state law flag", issue "ECOA-SPOUSE-SIGNATURE additional party", issue "ECOA oral request for information", issue "ECOA-NOTICE-TIMING counteroffer notice not sent" | Sonnet |
| `s02-notice-not-due` | A notice that is not sent is a failure only after its period ends | ECOA-F01, ECOA-F10 | Sonnet |
| `s03-incomplete-application` | Each notice on an incomplete application is tested as a whole, with a stated start date | ECOA-F03, ECOA-F04, ECOA-F05, ECOA-F16, issue "ECOA oral request for information" | Sonnet |
| `s04-prohibitions` | The inquiry, signature and age rules fail only on a recorded fact | ECOA-F02, ECOA-F07, ECOA-F08, ECOA-F18, issue "ECOA-SPOUSE-SIGNATURE state law flag", issue "ECOA-SPOUSE-SIGNATURE additional party" | Sonnet |
| `s05-notice-content` | The notice rules hold the disclosure content, the small business rules, the recipients and an unsent counteroffer notice | ECOA-F06, issue "ECOA-NOTICE-CONTENT small business exceptions", issue "ECOA-NOTICE-RECIPIENT facts", issue "ECOA-NOTICE-TIMING counteroffer notice not sent" | Sonnet |
| `s06-result-and-citations` | The classification is specified, each cite has one authority, and the out-of-scope line names the sections that are not tested | ECOA-F09, ECOA-F13, ECOA-F15 | Sonnet |
| `e01-notice-not-due` | A notice that is not due yet gives no failure | ECOA-F01, ECOA-F10, issue "ECOA-NOTICE-TIMING counteroffer notice not sent" | Sonnet |
| `e02-incomplete-application` | On an incomplete application one notice must conform as a whole | ECOA-F03, ECOA-F04, issue "ECOA oral request for information" | Sonnet |
| `e03-start-date-and-fields` | A denial of an incomplete application has a start date, and each missing fact has one name and a catalog entry | ECOA-F05, ECOA-F14 | Sonnet |
| `e04-inquiry-and-age` | The marital inquiry rule reads an unrecorded fact as unknown, and the age rule permits the capacity use | ECOA-F02, ECOA-F08 | Sonnet |
| `e05-spouse-signature` | The spouse signature rule passes only on recorded joint intent, security and choice of the additional party | ECOA-F07, issue "ECOA-SPOUSE-SIGNATURE state law flag", issue "ECOA-SPOUSE-SIGNATURE additional party" | Sonnet |
| `e06-notice-content` | The notice content rule tests the disclosure of the right to reasons and the small business rules | ECOA-F06, issue "ECOA-NOTICE-CONTENT small business exceptions" | Sonnet |
| `e07-record-and-tests` | The record states the classification, the facts used and the review date, and the test gaps are closed | ECOA-F09, ECOA-F17, ECOA-F18, issue "ECOA-NOTICE-RECIPIENT facts" | Sonnet |
| `m01-messages` | The rule messages state the fact of the case | ECOA-F10, ECOA-F13, ECOA-F16, ECOA-F18 | Sonnet |
| `c01-catalog` | The catalog entries feed the examiner line and the loan-officer sheet | ECOA-F10, ECOA-F11, ECOA-F12, ECOA-F13, ECOA-F14, ECOA-F15 | Sonnet |
| `a01-prompt` | Build the prompt of the agent again from the specification | ECOA-F15 | Sonnet |
| `v01-verify` | Run each check of the regime | - | script |

## New regulation text

The audit found that the rule pack lacks the text below. The operator pins it in step `a11-pin-sources` of plan `regaudit`, before the series starts.

None.

## Owner questions

A finding in this list needs a decision of the owner or of counsel. The plan does the default.

1. **On an application that never became complete, when does the 30-day period start for an action notice: on receipt of the application (1002.9(c)(1)) or on the date of the adverse action (1002.9(a)(1)(ii)) (ECOA-F03, ECOA-F05, issue "ECOA oral request for information")?** Default of this plan: Counsel decides. Until then a notice that is in time by one reading and late by the other gives `review_required`, and the message names both last days. A notice in time by both readings is `satisfied`; late by both is `not_satisfied`. Effect: With either answer, the start-date bullet of the steps spec `incomplete-application`, evaluator `incomplete-application` and evaluator `start-date-and-fields` uses that one start date, and the `review_required` case is removed.
2. **Does the evaluator apply the small business rules of 1002.9(a)(3)(i)(A) to (C) to business credit with revenue of $1 million or less, which includes agricultural credit (1002.2(g)) (issue "ECOA-NOTICE-CONTENT small business exceptions")?** Default of this plan: Yes. The rules are pinned text, and today an oral statement of action that (A) permits gives Non-Compliant. Revenue that is not recorded gives `unable_to_determine`. Effect: With the answer "no", the small business bullets leave the steps spec `notice-content` and evaluator `notice-content`, the issue stays deferred, and the catalog step names the exception as not tested in the `scope_note`.
3. **Is an application closed as incomplete adverse action (owner decision of 2026-12-10, ECOA-F16)?** Default of this plan: Keep the owner decision. The specification says that it is the reading of the institution and that counsel must confirm it, and the message no longer says that 1002.2(c) defines it. Effect: With the answer "no", a new plan changes ECOA-ADVERSE-ACTION and ECOA-NOTICE-CONTENT. The steps of this plan do not change.

## Findings with no step

- ECOA-F18: One note only (the other notes are in steps): the thresholds source `pack-ecoa-thresholds` has the type `institution_policy` for regulatory numbers, which is the convention of the packs of ten regimes, so the parent plan decides the type for all packs.
- ECOA-F18: One note only: the tests and the sample `ecoa_case` use dates of 2024, and the quoted paragraphs are the same in the 2024 text and the pinned text, so no change is necessary.

## Parallelism

None in this plan. The regime plans of the series can run at the same time, because each one changes only the files of its regime.

## Risks

- A fix changes a result of a shared loan file, and a shared test fails. The steps of this plan do not run the shared tests. The closing step `z01-join` of plan `regaudit` repairs them with the full suite.
- A finding rests on text that the rule pack does not pin, and the fetch fails. The specification step then keeps the more restrictive reading and records the open question.
- An audit finding is wrong. The worker reads the pinned text first. Where the text does not support the finding, the worker makes no change and records the difference.