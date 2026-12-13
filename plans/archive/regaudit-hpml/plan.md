---
gist: "Read me when: you run or review the plan that brings the regime `hpml` in line with its regulation audit of 2026-12-11."
---

# Plan: regulation audit of the regime `hpml`

Higher-priced mortgage loans (12 CFR 1026.35). This plan is one of the series that plan [regaudit](../regaudit/plan.md) drives. Do not start it by hand before the opening steps of `regaudit` are done: its gates need `scripts/check_wording.py` and the tight forms in the shared code. `plans/archive/regaudit/tools/series.py` starts it, on a branch that comes from the plan branch of `regaudit`, and merges the result back.

The requirements and the protected checks are in [spec.md](./spec.md). The audit report is [reference/audits/hpml.md](../regaudit/reference/audits/hpml.md) of plan `regaudit`.

`plans/archive/regaudit/tools/make_regime_plans.py` wrote this folder from `plans/archive/regaudit/reference/regimes/hpml.yaml`. Before the plan starts, change that file and run the generator. After the plan started, change the step files.

## Approach

The steps follow the order "the specification leads": first the specification and the issue file, then the evaluator and its tests, then the wording (rule messages, then the catalog), then the prompt, then one step that runs each check of the regime. Each step is small enough for one worker session. The steps make one chain, so one worker runs at a time.

Verdict of the audit: needs-work. Findings: S1 2, S2 3, S3 7, S4 3.

## Steps

| Step | Goal | Findings | Executor |
| --- | --- | --- | --- |
| `s01-issues` | Record the new open questions and the answers of the audit in the issue file | HPML-F03, HPML-F04, HPML-F05, HPML-F06 | Sonnet |
| `s02-open-periods` | A duty whose period has not ended, or whose facts conflict, is not a failure | HPML-F01, HPML-F02, HPML-F11, HPML-F13 | Sonnet |
| `s03-copy-and-diligence` | The date of a copy is the delivery date, and prior sale facts need written source documents | HPML-F03, HPML-F04 | Sonnet |
| `s04-exemptions-and-days` | An appraisal exemption counts only with its amount or criteria, and business days follow 12 CFR 1026.2(a)(6) | HPML-F15, issue "HPML-APPRAISAL exemption amounts and criteria", issue "HPML business day" | Sonnet |
| `s05-scope-and-authorities` | Each authority cites the paragraph that states the duty, and the scope lines state the limits | HPML-F05, HPML-F06, HPML-F07, HPML-F08 | Sonnet |
| `e01-business-days` | The evaluator counts the business days from the open days of the creditor | HPML-F15, issue "HPML business day" | Sonnet |
| `e02-open-periods` | A statement or copy that is not yet due gives unable_to_determine, not a failure | HPML-F01, HPML-F11 | Sonnet |
| `e03-conflicting-facts` | Conflicting appraisal facts and a limit below the baseline give unable_to_determine | HPML-F02, HPML-F13 | Sonnet |
| `e04-copy-delivery` | A mailed copy counts from its delivery date | HPML-F03 | Sonnet |
| `e05-prior-sale-source` | Two appraisals are not needed only when written source documents show it | HPML-F04, HPML-F08 | Sonnet |
| `e06-appraisal-exemptions` | A small credit amount or refinance exemption counts only with its amount or criteria | issue "HPML-APPRAISAL exemption amounts and criteria" | Sonnet |
| `e07-test-gaps` | The tests cover each boundary and the pack notes agree with the pack | HPML-F14, HPML-F15, issue "HPML-ESCROW contents of the account" | Sonnet |
| `m01-messages` | The rule messages state the fact of the case | HPML-F06, HPML-F07 | Sonnet |
| `c01-catalog` | The catalog and the scope note use the terms of the text and state the real limits | HPML-F03, HPML-F04, HPML-F05, HPML-F06, HPML-F07, HPML-F08, HPML-F09, HPML-F10, HPML-F11, HPML-F12 | Sonnet |
| `a01-prompt` | Build the prompt of the agent again from the specification | HPML-F05, HPML-F06 | Sonnet |
| `v01-verify` | Run each check of the regime | - | script |

## New regulation text

The audit found that the rule pack lacks the text below. The operator pins it in step `a11-pin-sources` of plan `regaudit`, before the series starts.

- Supplement I to 12 CFR part 1026: comments 35(c)(6)(ii)-1 and -2 (date of a copy, HPML-F03), 35(c)(2)(ii)-3 and 35(c)(2)(iii)-1 (appraisal exemptions, class 3 issue), 35(c)(4)(vi)(A)-2 (written source documents, HPML-F04) and 35(a)(1)-2 (rate-set date, HPML-F15)
- 12 CFR 1026.2: the general definition of business day in 1026.2(a)(6) (class 3 issue "HPML business day") and consummation in 1026.2(a)(13)

## Decisions

Each question of the audit has an answer, and the plan builds it. The owner accepted the defaults of the plan author on 2026-12-11. The owner gave the questions that were left open to the plan author, who decided them from the regulation text and from trusted sources (`plans/archive/regaudit/reference/owner-decisions.md`). An answer of that kind has a basis and a confidence. No lawyer reviewed an answer: the issue file records each one for counsel to confirm.

1. **Does the regime state that it applies the text of 12 CFR 1026.35 issued 2026-10-07 to each rate-set date (option a), or does it start the window of HPML-RATE-WINDOW at 2026-03-01, the date of the pinned version (option b) (HPML-F05)?** Answer: Option a. The specification, the issue file, the scope note and the prompt state the limit. The window stays at 2014-01-10. A PACE exemption on a rate-set date before 2026-03-01 stays a known limit, recorded in the issue file for counsel. The owner accepted this default (2026-12-11). Note: With option b, the step spec `scope-and-authorities` moves the start of HPML-RATE-WINDOW instead of writing the "Out of scope" line, the step evaluator `test-gaps` also changes `pack/thresholds.yaml` and the window tests, and the parent plan moves `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json` to 2026 rate-set dates.
2. **May the evaluator decide outcomes on the official interpretation in Supplement I to part 1026: comment 35(c)(6)(ii)-1 for the date of a copy (HPML-F03), and comment 35(c)(2)(ii)-3 for the small credit amount (issue "HPML-APPRAISAL exemption amounts and criteria")?** Answer: Yes. The plan pins Supplement I and uses the two comments. Each replaces a false satisfied or a false Compliant. The issue file records for counsel whether comment 35(c)(6)(ii)-1 also decides the copy of 1026.35(c)(2)(viii)(B). The owner accepted this default (2026-12-11). Note: With the answer "no", the source Supplement I is removed, the step evaluator `copy-delivery` is removed and the issue file keeps the date of a copy as an open reading, and the step evaluator `appraisal-exemptions` gives `unable_to_determine` for each `small_credit_amount` exemption.
3. **Does the case record that the prior sale date and price come from written source documents, as 1026.35(c)(4)(vi)(A) requires for the reasonable diligence of the creditor (HPML-F04)?** Answer: Yes. Without that fact, HPML-APPRAISAL-SECOND gives `unable_to_determine` instead of `does_not_apply` by dates and prices, unless two appraisals that meet all conditions are recorded. The owner accepted this default (2026-12-11). Note: With the answer "no", the step spec `copy-and-diligence` writes an issue entry and an "Out of scope" line for (c)(4)(vi)(A) and appendix O, and the step evaluator `prior-sale-source` does HPML-F08 only.
4. **Does the evaluator count the business days of 1026.35(c)(5)(ii) and (c)(6)(ii) from the open days of the creditor, as the TRID evaluator does, or does it keep the count that the case supplies (issue "HPML business day")?** Answer: Count them with `compliance_common/calendar.py` from the recorded open days of the creditor. When the open days are not recorded and the calendar days alone do not decide, the outcome is `unable_to_determine`. The owner accepted this default (2026-12-11). Note: With the answer "keep the supplied count", the step evaluator `business-days` only refuses a count that is larger than the calendar days and uses the calendar days when they alone decide; the issue file keeps probe P4 (30 calendar days, count 3) as an open case.

## Findings with no step

None.

## Parallelism

None in this plan. The regime plans of the series can run at the same time, because each one changes only the files of its regime.

## Risks

- A fix changes a result of a shared loan file, and a shared test fails. The steps of this plan do not run the shared tests. The closing step `z01-join` of plan `regaudit` repairs them with the full suite.
- A finding rests on text that the rule pack does not pin, and the fetch fails. The specification step then keeps the more restrictive reading and records the open question.
- An audit finding is wrong. The worker reads the pinned text first. Where the text does not support the finding, the worker makes no change and records the difference.