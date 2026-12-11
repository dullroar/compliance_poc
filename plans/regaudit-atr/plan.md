---
gist: "Read me when: you run or review the plan that brings the regime `atr` in line with its regulation audit of 2026-12-11."
---

# Plan: regulation audit of the regime `atr`

Ability to repay and qualified mortgages (12 CFR 1026.43). This plan is one of the series that plan [regaudit](../regaudit/plan.md) drives. Do not start it by hand before the opening steps of `regaudit` are done: its gates need `scripts/check_wording.py` and the tight forms in the shared code. `plans/regaudit/tools/series.py` starts it, on a branch that comes from the plan branch of `regaudit`, and merges the result back.

The requirements and the protected checks are in [spec.md](./spec.md). The audit report is [reference/audits/atr.md](../regaudit/reference/audits/atr.md) of plan `regaudit`.

`plans/regaudit/tools/make_regime_plans.py` wrote this folder from `plans/regaudit/reference/regimes/atr.yaml`. Before the plan starts, change that file and run the generator. After the plan started, change the step files.

## Approach

The steps follow the order "the specification leads": first the specification and the issue file, then the evaluator and its tests, then the wording (rule messages, then the catalog), then the prompt, then one step that runs each check of the regime. Each step is small enough for one worker session. The steps make one chain, so one worker runs at a time.

Verdict of the audit: needs-work. Findings: S1 5, S2 4, S3 8, S4 2.

## Steps

| Step | Goal | Findings | Executor |
| --- | --- | --- | --- |
| `s01-issues` | The issue file holds each open question and the answers of the audit | ATR-F01, ATR-F04, ATR-F05, ATR-F07, ATR-F15, ATR-F17, ATR-F19, issue "Safe harbor and presumption of compliance", issue "Refinancing of a non-standard mortgage", issue "Prepayment penalty offers through a broker or an originator" | Sonnet |
| `s02-consideration` | The debt, total and ratio requirements test what the file records | ATR-F01, ATR-F02, ATR-F04, ATR-F06, ATR-F15 | Sonnet |
| `s03-verification` | Each factor that the determination relies on has a verification requirement | ATR-F03, ATR-F07, ATR-F19 | Sonnet |
| `s04-applicability-and-results` | The applicability rules and the result mapping follow paragraphs (a), (c), (d) and (e) | ATR-F08, ATR-F10, ATR-F12, ATR-F19, issue "Safe harbor and presumption of compliance", issue "Refinancing of a non-standard mortgage" | Sonnet |
| `s05-payment-and-penalties` | The payment rule, the designations and the prepayment rules give no firm result on an untested fact | ATR-F09, ATR-F16, ATR-F17, ATR-F19, issue "Prepayment penalty offers through a broker or an originator" | Sonnet |
| `s06-citations-and-scope` | Each citation points to the paragraph that holds the quoted words | ATR-F13, ATR-F19 | Sonnet |
| `e01-debts-total` | A debt left out of the total, or a total less than its parts, is a finding | ATR-F01, ATR-F02 | Sonnet |
| `e02-income-and-ratio` | A rounding difference is a question for a reviewer, and the ratio does not depend on the pack year | ATR-F04, ATR-F06, ATR-F15 | Sonnet |
| `e03-third-party-records` | A record that a third party reviewed is a third-party record | ATR-F03, ATR-F19 | Sonnet |
| `e04-other-verification` | Mortgage-related obligations, the simultaneous loan and the credit history need a third-party record | ATR-F07 | Sonnet |
| `e05-applicability-and-results` | The right rules run, and a qualified mortgage or a claimed refinance with a paragraph (c) finding is a question for a reviewer | ATR-F08, ATR-F10, ATR-F19, issue "Safe harbor and presumption of compliance", issue "Refinancing of a non-standard mortgage" | Sonnet |
| `e06-payment-and-designations` | The payment rule reads the facts of its method, and the designations agency and seasoned have their own outcomes | ATR-F11, ATR-F16, ATR-F17, ATR-F19 | Sonnet |
| `e07-prepayment` | The prepayment rules read the other-law fact, the seasoned designation and the consummation date | ATR-F09, ATR-F19, issue "Prepayment penalty offers through a broker or an originator" | Sonnet |
| `e08-test-gaps` | Each boundary that the audit names has a test | ATR-F18 | Sonnet |
| `m01-messages` | The rule messages state the fact of the case | ATR-F13, ATR-F14 | Sonnet |
| `c01-catalog` | The catalog entries feed the examiner line and the loan-officer sheet | ATR-F01, ATR-F03, ATR-F08, ATR-F13, ATR-F14, ATR-F15 | Sonnet |
| `a01-prompt` | Build the prompt of the agent again from the specification | ATR-F14, issue "Safe harbor and presumption of compliance", issue "Prepayment penalty offers through a broker or an originator" | Sonnet |
| `v01-verify` | Run each check of the regime | - | script |

## New regulation text

The audit found that the rule pack lacks the text below. The operator pins it in step `a11-pin-sources` of plan `regaudit`, before the series starts.

None.

## Owner questions

A finding in this list needs a decision of the owner or of counsel. The plan does the default.

1. **Does the pack use the 2026 amounts of the official commentary (comments 43(e)(3)(ii)-1 and 43(e)(2)(vi)-3) in place of the base amounts that the regulation prints (ATR-F05)? This reverses the owner decision of 2026-12-10 in the issue "Annual dollar amounts have no pinned source and no policy source".** Default of this plan: Not in this plan. The amounts stay demonstration values. The step spec `issues` records the evidence of ATR-F05 in that issue entry, with the two bands of loan amounts where ATR-QM-POINTS-FEES gives a false `satisfied`. The catalog step names the demonstration values in the `scope_note` (ATR-F14). No evaluator step changes the amounts. Effect: With the answer yes, add the source Supplement I to 12 CFR part 1026 (kind ecfr_appendix), add ATR-F05 to the steps spec `consideration` and evaluator `income-and-ratio` (2026 record, and 2024 and 2025 records if the sample loan stays in 2024), and generate the plan again.
2. **Does the agreement of the recorded debt-to-income value with the two totals become a requirement of institution policy (`ATR-DTI-AGREEMENT`, mark S, source `pack-atr-thresholds`, outcome `review_required`) (ATR-F04)?** Default of this plan: Yes. The text of 1026.43(c)(7) sets no precision, so a rounding difference is not a failure of the regulation. ATR-CONSIDER-DTI keeps the mark V for "a measure was considered and recorded". The issue file records the question. Effect: With the answer no, the steps spec `consideration` and evaluator `income-and-ratio` keep the agreement test in ATR-CONSIDER-DTI with the outcome `not_satisfied`, and only name the two tolerances in "Pack values".
3. **When the credit report shows a debt that the file leaves out of the total, does the plan add a fact `debts[].exclusion_reason` that gives `review_required` (a debt paid off at consummation, a disputed item) (ATR-F01)? The reason rests on commentary only.** Default of this plan: Not in this plan. A recorded debt, alimony or child support item with `included_in_total` false gives `not_satisfied`. The step spec `issues` records the question for counsel. Effect: With the answer yes, the steps spec `consideration` and evaluator `debts-total` add the fact and the outcome `review_required`.
4. **Does the regime add requirements for the verification of mortgage-related obligations, simultaneous loans and credit history under 1026.43(c)(3) (ATR-F07)?** Default of this plan: Yes. Paragraph (c)(3) is pinned and covers each factor of (c)(2). The plan adds ATR-VERIFY-OBLIGATIONS, ATR-VERIFY-SIMULTANEOUS-LOAN and ATR-VERIFY-CREDIT-HISTORY. Effect: With the answer defer, the step evaluator `other-verification` is removed, and the step spec `verification` writes one issue entry and one line under "Out of scope" in place of the three requirements.
5. **When the file calls the loan a general qualified mortgage, each ATR-QM-* result and each of the five income and debt results is `satisfied`, and the loan is not a higher-priced covered transaction, does a failed rule that only paragraph (c) requires give Potential Issue and Review Required in place of Non-Compliant (issue "Safe harbor and presumption of compliance")?** Default of this plan: Yes. Paragraph (c)(2) begins "Except as provided otherwise in paragraphs (d), (e), and (f)". The evaluator still does not give the safe harbor or the presumption. The issue file records the question for counsel. Effect: With the answer no, the steps spec `applicability-and-results` and evaluator `applicability-and-results` keep the present result mapping for this issue, and the issue entry stays deferred.
6. **While ATR-APPLIES-REFINANCE gives `review_required` for a claimed refinance exemption, does a failed paragraph (c) rule give Potential Issue and Review Required in place of Non-Compliant (issue "Refinancing of a non-standard mortgage")?** Default of this plan: Yes. Paragraph (d)(3) says that the creditor "is not required to comply with the requirements of paragraph (c)" when the conditions are met. The 10 percent reading of "materially lower" rests on commentary that is not pinned, so it stays open. Effect: With the answer no, the steps spec `applicability-and-results` and evaluator `applicability-and-results` keep the present result mapping for a claimed refinance exemption.
7. **Does ATR-PREPAY-PERMITTED read a new fact `prepayment_penalty.permitted_by_other_law` for 1026.43(g)(1)(i) (issue "Prepayment penalty offers through a broker or an originator")?** Default of this plan: Yes. A recorded false gives `not_satisfied`, and a fact that is not recorded gives `unable_to_determine`. The evaluator reads the fact and does not decide the other law. Paragraphs (g)(4) and (g)(5) stay deferred. Effect: With the answer no, the steps spec `payment-and-penalties` and evaluator `prepayment` drop the fact, and the prompt step does not name it.
8. **Does ATR-CONSIDER-INCOME fail only when the income or assets that the determination counts include the value of the dwelling, and not when the creditor also took the loan-to-value ratio into account (ATR-F15, a reading for counsel)?** Default of this plan: Yes. The specification defines the fact in the narrow reading of 1026.43(c)(2)(i) and renames it `dwelling_value_counted_as_asset`. The issue file records the question for counsel. Effect: With the answer no, the step spec `consideration` records the broad reading as the more restrictive one, and the step evaluator `income-and-ratio` does not rename the fact.
9. **Is a PACE transaction that the file calls an agency qualified mortgage of 1026.43(e)(4) a failure of ATR-QM-PACE (ATR-F17, a reading for counsel)? Paragraph (i)(2) lists (e)(2), (e)(5), (e)(7) and (f) only.** Default of this plan: No. With the designation `agency` the rule gives `review_required`. The designation `seasoned` ((e)(7)) gives `not_satisfied`. The issue file records the question for counsel. Effect: With the answer yes, the step evaluator `payment-and-designations` gives `not_satisfied` for `agency` also.

## Findings with no step

- ATR-F02: Shared part for plan regaudit: `sample_loan.json` (`atr_case`) needs `payment.monthly_payment`, and the loan in which every regime fails may need the new facts; the steps of this plan change only the fixture of the regime.
- ATR-F06: Shared part for plan regaudit: change `tests/test_agent_runner.py:386` to the true result of the sample loan after step evaluator `income-and-ratio`; keep the workaround of `tests/test_auditor_evaluator.py:252`, because the 2024 amounts stay out of the pack.
- ATR-F07: Shared part for plan regaudit: `sample_loan.json` (`atr_case`) has no record of its property tax, its simultaneous loan or its credit history, so the three new verification rules give `unable_to_determine` until the loan records them.
- ATR-F15: Shared part for plan regaudit: rename `relied_on_dwelling_value` to `dwelling_value_counted_as_asset` in `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`.
- ATR-F19: Two notes are not for this plan: the comparison of `higher_priced_mortgage_loan` with `apr` and `apor` belongs to the regime `hpml` or `auditor`, and the audit brief gives the command of `trace_spec.py` without `PYTHONPATH=tests`.

## Parallelism

None in this plan. The regime plans of the series can run at the same time, because each one changes only the files of its regime.

## Risks

- A fix changes a result of a shared loan file, and a shared test fails. The steps of this plan do not run the shared tests. The closing step `z01-join` of plan `regaudit` repairs them with the full suite.
- A finding rests on text that the rule pack does not pin, and the fetch fails. The specification step then keeps the more restrictive reading and records the open question.
- An audit finding is wrong. The worker reads the pinned text first. Where the text does not support the finding, the worker makes no change and records the difference.