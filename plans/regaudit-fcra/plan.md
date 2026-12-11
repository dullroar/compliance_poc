---
gist: "Read me when: you run or review the plan that brings the regime `fcra` in line with its regulation audit of 2026-12-11."
---

# Plan: regulation audit of the regime `fcra`

FCRA adverse action and risk-based pricing notices (15 U.S.C. 1681m, 12 CFR 1022.70 to 1022.75). This plan is one of the series that plan [regaudit](../regaudit/plan.md) drives. Do not start it by hand before the opening steps of `regaudit` are done: its gates need `scripts/check_wording.py` and the tight forms in the shared code. `plans/regaudit/tools/series.py` starts it, on a branch that comes from the plan branch of `regaudit`, and merges the result back.

The requirements and the protected checks are in [spec.md](./spec.md). The audit report is [reference/audits/fcra.md](../regaudit/reference/audits/fcra.md) of plan `regaudit`.

`plans/regaudit/tools/make_regime_plans.py` wrote this folder from `plans/regaudit/reference/regimes/fcra.yaml`. Before the plan starts, change that file and run the generator. After the plan started, change the step files.

## Approach

The steps follow the order "the specification leads": first the specification and the issue file, then the evaluator and its tests, then the wording (rule messages, then the catalog), then the prompt, then one step that runs each check of the regime. Each step is small enough for one worker session. The steps make one chain, so one worker runs at a time.

Verdict of the audit: needs-work. Findings: S1 3, S2 2, S3 8, S4 4.

## Steps

| Step | Goal | Findings | Executor |
| --- | --- | --- | --- |
| `s01-issues` | Record the open questions and the answers of the audit in the issue file | FCRA-F02, FCRA-F04, FCRA-F06, FCRA-F07, FCRA-F15, FCRA-F17, issue "Content of 15 U.S.C. 1681g(f)(1)" | Sonnet |
| `s02-open-end-timing` | A credit score disclosure for an open-end plan comes before the first transaction | FCRA-F01, FCRA-F16 | Sonnet |
| `s03-open-duty` | A recorded failure is a violation only when the record shows that the duty exists | FCRA-F02 | Sonnet |
| `s04-who-is-due` | The rules on who is due a notice follow the tiers, the method and the exceptions of the text | FCRA-F03, FCRA-F06, FCRA-F07, FCRA-F16, issue "Tiered pricing with five or more tiers" | Sonnet |
| `s05-affiliate-conditions` | The third party and affiliate rules hold the conditions of 15 U.S.C. 1681m(b) | FCRA-F05, FCRA-F11 | Sonnet |
| `s06-scope-and-cites` | The Scope names the definitions and the result of a loan with no notice due, and each authority cites its own paragraph | FCRA-F04, FCRA-F09, FCRA-F13 | Sonnet |
| `e01-open-end-timing` | A credit score disclosure on the day of the first transaction of an open-end plan needs a recorded order | FCRA-F01 | Sonnet |
| `e02-open-duty` | A recorded failure on an open duty gives unable_to_determine and Potential Issue | FCRA-F02 | Sonnet |
| `e03-notice-or-disclosure` | No risk-based pricing notice fails only when the file also holds no credit score disclosure | FCRA-F03 | Sonnet |
| `e04-tiered-top-group` | The tiered method tests the lender's top group against the range of the text | FCRA-F16, issue "Tiered pricing with five or more tiers" | Sonnet |
| `e05-pricing-method` | A lender with no pricing method can be recorded, and the proxy method conflicts with no score in the terms | FCRA-F06, FCRA-F07, FCRA-F16 | Sonnet |
| `e06-affiliate-conditions` | The affiliate and third party rules test the conditions of 15 U.S.C. 1681m(b) | FCRA-F05, FCRA-F11 | Sonnet |
| `e07-definitions-and-boundaries` | The schema names the definitions, and the tests hold the boundary days | FCRA-F04, FCRA-F13, FCRA-F14 | Sonnet |
| `m01-messages` | The rule messages state the fact of the case | FCRA-F01, FCRA-F08, FCRA-F09, FCRA-F11 | Sonnet |
| `c01-catalog` | The catalog entries feed the examiner line and the loan-officer sheet | FCRA-F09, FCRA-F10, FCRA-F11, FCRA-F12 | Sonnet |
| `a01-prompt` | Build the prompt of the agent again from the specification | FCRA-F12 | Sonnet |
| `v01-verify` | Run each check of the regime | - | script |

## New regulation text

The audit found that the rule pack lacks the text below. The operator pins it in step `a11-pin-sources` of plan `regaudit`, before the series starts.

None.

## Owner questions

A finding in this list needs a decision of the owner or of counsel. The plan does the default.

1. **Does a recorded "no notice" stay `not_satisfied` and Non-Compliant when the coverage rule of the duty is `unable_to_determine` (FCRA-F02, issue "A recorded failure while the duty is open")?** Default of this plan: Yes, change it (suite convention S-1). When the coverage rule of the duty is `unable_to_determine`, the rule that reads the recorded failure gives `unable_to_determine`, and the result is Potential Issue with the status Unable To Determine, not Non-Compliant. Effect: With the answer "keep the present method", the steps spec `open-duty` and evaluator `open-duty` are removed, and only the issue entry of the step spec `issues` stays.
2. **Does the prescreened exception of 12 CFR 1022.74(c) cover a later use of a full consumer report that sets the terms (FCRA-F07)?** Default of this plan: Not in this plan for the outcome. The step spec `who-is-due` adds the quote of 1022.74(c)(1)(i) and says that the fact means both conditions. The issue file records the question for counsel. Effect: With the answer "the exception covers only the use for the firm offer", a later plan adds a fact and a test to FCRA-RBP-REQUIRED and changes `test_exceptions`. No step of this plan changes.
3. **Does a lender that gives each consumer a credit score disclosure and records the credit score proxy method have the duty to recalculate its cutoff score (FCRA-F06, probe P4b)?** Default of this plan: Yes, the present outcome stays. The issue file records the question for counsel. Effect: With the answer "no", the steps spec `who-is-due` and evaluator `pricing-method` also give `does_not_apply` from FCRA-RBP-CUTOFF-RECALCULATION for that lender.
4. **With five or more tiers and no whole number of tiers from 30 to 40 percent (for example seven tiers), which top group does the lender use (issue "Tiered pricing with five or more tiers")?** Default of this plan: The two top tiers, as today. The issue file records the question for counsel. For the other numbers of tiers the lender's top group is a recorded fact that the rule tests against the range. Effect: With another answer, the steps spec `who-is-due` and evaluator `tiered-top-group` state and test that answer for seven tiers.
5. **Does the start date of the pack values move from 2026-01-01 to 2017-01-01, the latest amendment date of the pinned sections (FCRA-F15)?** Default of this plan: Not in this plan. The owner direction of 2026-12-10 keeps 2026-01-01. The step spec `issues` only corrects the sentence "issued on 2026-12-07". Effect: With the answer "yes", the step evaluator `definitions-and-boundaries` changes `effective_start` in `compliance_mcp/fcra/pack/thresholds.yaml` and `test_a_review_date_outside_the_pack_values_is_not_a_pass`.
6. **Does the regime pin 15 U.S.C. 1681g, so that FCRA-ADVERSE-SCORE tests each item of section 1681g(f)(1)(B) to (E) (issue "Content of 15 U.S.C. 1681g(f)(1)", class 3)?** Default of this plan: Not in this plan. The report names no URL for the text, so no operator step fetches it. The step spec `issues` records the four items that the report gives and keeps the entry open. Effect: With the source pinned, a spec step splits FCRA-ADVERSE-SCORE into its items, an evaluator step tests each item, and the issue "Section 609(g) disclosure" can close.
7. **Does the regime pin 15 U.S.C. 1681a, so that the classifications "consumer" and "adverse action" of "Scope" have quotes (FCRA-F17)?** Default of this plan: Not in this plan. The step spec `issues` records the question and the clause 1681a(k)(1)(B)(iv) that the institution's reading does not name. Effect: With the answer "yes", a later plan pins the section and adds the quotes to "Scope". No step of this plan changes.

## Findings with no step

- FCRA-F13: Only the part about the sample loan: `sample_loan.json` object `fcra_case` and `tests/fixtures/loan_every_regime_fails.json` need a case with a score below the cutoff score, so that the sample exercises the disclosure rules. The specification part is in the step spec `scope-and-cites`.

## Parallelism

None in this plan. The regime plans of the series can run at the same time, because each one changes only the files of its regime.

## Risks

- A fix changes a result of a shared loan file, and a shared test fails. The steps of this plan do not run the shared tests. The closing step `z01-join` of plan `regaudit` repairs them with the full suite.
- A finding rests on text that the rule pack does not pin, and the fetch fails. The specification step then keeps the more restrictive reading and records the open question.
- An audit finding is wrong. The worker reads the pinned text first. Where the text does not support the finding, the worker makes no change and records the difference.