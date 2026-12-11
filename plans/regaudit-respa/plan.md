---
gist: "Read me when: you run or review the plan that brings the regime `respa` in line with its regulation audit of 2026-12-11."
---

# Plan: regulation audit of the regime `respa`

Real Estate Settlement Procedures Act, origination (Regulation X, 12 CFR part 1024). This plan is one of the series that plan [regaudit](../regaudit/plan.md) drives. Do not start it by hand before the opening steps of `regaudit` are done: its gates need `scripts/check_wording.py` and the tight forms in the shared code. `plans/regaudit/tools/series.py` starts it, on a branch that comes from the plan branch of `regaudit`, and merges the result back.

The requirements and the protected checks are in [spec.md](./spec.md). The audit report is [reference/audits/respa.md](../regaudit/reference/audits/respa.md) of plan `regaudit`.

`plans/regaudit/tools/make_regime_plans.py` wrote this folder from `plans/regaudit/reference/regimes/respa.yaml`. Before the plan starts, change that file and run the generator. After the plan started, change the step files.

## Approach

The steps follow the order "the specification leads": first the specification and the issue file, then the evaluator and its tests, then the wording (rule messages, then the catalog), then the prompt, then one step that runs each check of the regime. Each step is small enough for one worker session. The steps make one chain, so one worker runs at a time.

Verdict of the audit: needs-work. Findings: S1 5, S2 7, S3 11, S4 2.

## Steps

| Step | Goal | Findings | Executor |
| --- | --- | --- | --- |
| `s01-issues` | The issue file records each open question, reading for counsel and gap of the audit | RESPA-F01, RESPA-F03, RESPA-F06, RESPA-F07, RESPA-F08, RESPA-F09, RESPA-F10, RESPA-F12, RESPA-F17, RESPA-F18, RESPA-F22, RESPA-F25, issue "Other definitions and texts that the pinned files lack" | Sonnet |
| `s02-citations` | Each rule cites the paragraphs it depends on, with full quotes and labeled readings | RESPA-F14, RESPA-F15, RESPA-F16, RESPA-F17, RESPA-F21 | Sonnet |
| `s03-escrow` | The escrow rules hold each account at settlement, the separate statement and the voluntary agreement | RESPA-F01, RESPA-F07, RESPA-F08, RESPA-F09, issue "Other escrow duties that are left out" | Sonnet |
| `s04-counseling-list` | The counseling list fails only after its last day, with the right reverse mortgage and home equity line tests | RESPA-F02, RESPA-F23 | Sonnet |
| `s05-affiliated-business` | The section 8 and affiliated business rules fail only where the text fails the arrangement | RESPA-F03, RESPA-F04, RESPA-F05, RESPA-F12, RESPA-F19, RESPA-F25, issue "Other definitions and texts that the pinned files lack" | Sonnet |
| `s06-coverage-result` | Coverage holds the creditor condition and the limits of refinancing, and the result mapping is written | RESPA-F10, RESPA-F11, RESPA-F22, RESPA-F25 | Sonnet |
| `e01-escrow-statement` | Each escrow account at settlement has its initial statement test | RESPA-F01, RESPA-F09, RESPA-F24, issue "Other escrow duties that are left out" | Sonnet |
| `e02-escrow-limits` | A voluntary agreement, another payment period and the disbursement basis condition have their outcomes | RESPA-F07, RESPA-F08, issue "Other escrow duties that are left out" | Sonnet |
| `e03-counseling-list` | A counseling list that is not yet due gives no failure | RESPA-F02, RESPA-F23, RESPA-F24, RESPA-F25 | Sonnet |
| `e04-section-8-payments` | A permitted payment passes, and a payment with missing facts is not a pass | RESPA-F03, RESPA-F19 | Sonnet |
| `e05-disclosure-timing` | A claimed bona fide error and a telephone referral give review, not failure | RESPA-F04, RESPA-F24, RESPA-F25, issue "Other definitions and texts that the pinned files lack" | Sonnet |
| `e06-disclosure-record` | An electronic disclosure can pass, and a given disclosure needs a retained document | RESPA-F05, RESPA-F12 | Sonnet |
| `e07-coverage-result` | Coverage reads the creditor condition and the refinancing limits, and an uncovered failure is not Non-Compliant | RESPA-F10, RESPA-F11, RESPA-F22, RESPA-F24 | Sonnet |
| `m01-messages` | The rule messages state the fact of the case | RESPA-F13, RESPA-F14, RESPA-F25 | Sonnet |
| `c01-catalog` | The catalog entries feed the examiner line and the loan-officer sheet | RESPA-F14, RESPA-F15, RESPA-F16, RESPA-F18, RESPA-F20, RESPA-F21, RESPA-F24, RESPA-F25 | Sonnet |
| `a01-prompt` | Build the prompt of the agent again from the specification | RESPA-F20, RESPA-F25 | Sonnet |
| `v01-verify` | Run each check of the regime | - | script |

## New regulation text

The audit found that the rule pack lacks the text below. The operator pins it in step `a11-pin-sources` of plan `regaudit`, before the series starts.

- 12 CFR 1024.3: electronic form of each disclosure of part 1024 (RESPA-F12)
- 12 CFR 1026.3: the purpose test of 12 CFR 1024.5(b)(2) (RESPA-F17)
- 12 CFR 1026.40: timing of the counseling list for a home equity line under 12 CFR 1024.20(b) (known issues review)

## Owner questions

A finding in this list needs a decision of the owner or of counsel. The plan does the default.

1. **Is the initial escrow account statement due for an account that is set up at settlement and is not a condition of the loan, and what is its last day (RESPA-F01)?** Default of this plan: Yes. RESPA-ESCROW-STATEMENT-TIMING applies to each account established at or before settlement. For an account that is not a loan condition the last day is 45 calendar days after `escrow.established_date`. The issue file records the question for counsel. Effect: With the answer "no", the RESPA-F01 bullets of the steps spec `escrow` and evaluator `escrow-statement` are removed and the present `does_not_apply` stays.
2. **For a referral by a lender, is a disclosure given with the estimates of 12 U.S.C. 2604(c) (the Loan Estimate) in time, as 12 U.S.C. 2607(c)(4)(A)(iii) can give (RESPA-F06)?** Default of this plan: Not in this plan. The fix reverses the owner decision of 2026-12-10 in the issue file, and the statute is not pinned. Only the step spec `issues` changes: it re-opens the entry with the statute words of the audit and the question for counsel. Effect: With the answer "yes", the owner gives a source URL for 12 U.S.C. 2607 and 2604, and the steps spec `affiliated-business` and evaluator `disclosure-timing` add a `review_required` case and a fact for the date of the estimates.
3. **Does a referral by telephone with a written disclosure within 3 business days get `review_required` instead of `not_satisfied` (deferred issue "Other definitions and texts that the pinned files lack")?** Default of this plan: Yes. The authority is the pinned second sentence of 12 CFR 1024.15(b), which yields to 12 U.S.C. 2607(c)(4)(A). The statute is not pinned, so the outcome is `review_required` and not `satisfied`. The issue file records the question for counsel. Effect: With the answer "no", the telephone bullets of the steps spec `affiliated-business` and evaluator `disclosure-timing` are removed and the issue entry stays deferred.
4. **Does a separate electronic document with the consumer consent of the E-Sign Act meet "a separate piece of paper" of 12 CFR 1024.15(b)(1), through 12 CFR 1024.3 (RESPA-F12)?** Default of this plan: Yes. Pin 12 CFR 1024.3 and accept a recorded separate electronic document with recorded consent. The issue file records the question for counsel. Effect: With the answer "no", the source 12 CFR 1024.3 and the RESPA-F12 bullets of the steps spec `affiliated-business` and evaluator `disclosure-record` are removed, and the issue entry records the answer.
5. **Is a renewal, a rate reduction, a court agreement, a workout or an insurance renewal that the definition of "Refinancing" removes a new covered loan (RESPA-F10)?** Default of this plan: Open. The plan adds a transaction kind for such a change with the outcome `unable_to_determine` until counsel answers. The issue file records the question. Effect: With an answer from counsel, the steps spec `coverage-result` and evaluator `coverage-result` give that answer as `applies` or `does_not_apply` instead of `unable_to_determine`.
6. **Are the rounding of the monthly escrow limit up to the next cent and the proceeds test of the primary purpose institution readings and not words of the regulation (RESPA-F17)?** Default of this plan: Yes. Both owner decisions of 2026-12-10 stay in force with no outcome change. The step spec `citations` labels them as institution readings, names them in the Scope, and quotes the pinned 12 CFR 1026.3(a)(1) for the purpose test. Effect: With the answer "no", the step spec `citations` keeps line 25 of the specification and drops the F17 labels, and the source 12 CFR 1026.3 is removed.
7. **Is a failed condition of the affiliated business exemption alone a violation (Non-Compliant), when the text says only that the arrangement loses the exemption (RESPA-F18, item 2)?** Default of this plan: Only the wording changes in this plan: the step catalog states the conditions as conditions of the exemption, and the step spec `issues` records the question for counsel. The result of a failed condition stays Non-Compliant. Effect: With the answer "no", a later revision changes the result of a failed affiliated business rule to Potential Issue in the steps spec `coverage-result` and evaluator `coverage-result`.
8. **Is a recorded failure Non-Compliant or Potential Issue when a coverage fact is missing and no coverage rule removes the loan (RESPA-F22)?** Default of this plan: Potential Issue. A duty of Regulation X exists only for a covered loan, so the evaluator cannot state Non-Compliant. The specification gets a section "Classification and result". The issue file records the decision. Effect: With the answer "Non-Compliant", the step spec `coverage-result` writes the present mapping and the step evaluator `coverage-result` keeps the present code and adds only the test.
9. **Is a late or missing counseling list on a home equity line `not_satisfied`, because 12 CFR 1026.40(b) gives no later day than 12 CFR 1024.20(a)(1) (known issues review, class 2)?** Default of this plan: Yes. Pin 12 CFR 1026.40 and quote paragraph (b). The calendar of the institution stays a recorded fact. The issue file records the answer and asks counsel to confirm the Regulation Z business day. Effect: With the answer "no", the source 12 CFR 1026.40 and the home equity bullets of the steps spec `counseling-list` and evaluator `counseling-list` are removed, and `review_required` stays.

## Findings with no step

- RESPA-F25: The steps hold each note except the one on `sample_loan.json` (`respa_case`): the parent plan must give it amounts below each escrow limit, a list after the first business day, and no "closing-file" entry in `section_8_documents` without an affiliated referral.

## Parallelism

None in this plan. The regime plans of the series can run at the same time, because each one changes only the files of its regime.

## Risks

- A fix changes a result of a shared loan file, and a shared test fails. The steps of this plan do not run the shared tests. The closing step `z01-join` of plan `regaudit` repairs them with the full suite.
- A finding rests on text that the rule pack does not pin, and the fetch fails. The specification step then keeps the more restrictive reading and records the open question.
- An audit finding is wrong. The worker reads the pinned text first. Where the text does not support the finding, the worker makes no change and records the difference.