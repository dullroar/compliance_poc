---
gist: "Read me when: you run or review the plan that brings the regime `mla` in line with its regulation audit of 2026-12-11."
---

# Plan: regulation audit of the regime `mla`

Military Lending Act (32 CFR 232, 10 U.S.C. 987). This plan is one of the series that plan [regaudit](../regaudit/plan.md) drives. Do not start it by hand before the opening steps of `regaudit` are done: its gates need `scripts/check_wording.py` and the tight forms in the shared code. `plans/regaudit/tools/series.py` starts it, on a branch that comes from the plan branch of `regaudit`, and merges the result back.

The requirements and the protected checks are in [spec.md](./spec.md). The audit report is [reference/audits/mla.md](../regaudit/reference/audits/mla.md) of plan `regaudit`.

`plans/regaudit/tools/make_regime_plans.py` wrote this folder from `plans/regaudit/reference/regimes/mla.yaml`. Before the plan starts, change that file and run the generator. After the plan started, change the step files.

## Approach

The steps follow the order "the specification leads": first the specification and the issue file, then the evaluator and its tests, then the wording (rule messages, then the catalog), then the prompt, then one step that runs each check of the regime. Each step is small enough for one worker session. The steps make one chain, so one worker runs at a time.

Verdict of the audit: needs-work. Findings: S1 5, S2 2, S3 8, S4 6.

## Steps

| Step | Goal | Findings | Executor |
| --- | --- | --- | --- |
| `s01-issues` | Record the open questions and the unpinned interpretations in the issue file | MLA-F02, MLA-F03, MLA-F04, MLA-F06, MLA-F11, MLA-F12, MLA-F14, MLA-F16, issue "Interpretations of the Department of Defense", issue "MLA-COVERAGE-EXCEPTION: purchase credit with other money", issue "MLA-PROHIBIT-ACCOUNT-ACCESS: exceptions that the statute does not have", issue "Regulation Z disclosures under 232.6(a)(2)", issue "New disclosures on a refinance or renewal" | Sonnet |
| `s02-results` | The specification states the result mapping, the rate limit by type of credit and the lookback readings | MLA-F03, MLA-F04, MLA-F05, MLA-F16 | Sonnet |
| `s03-scope-and-terms` | One term for each defined thing, and the scope lines that the text needs | MLA-F12, MLA-F13, MLA-F21 | Sonnet |
| `s04-disclosures` | The time of the oral information, the Regulation Z disclosures and new disclosures on a refinance | MLA-F07, issue "Regulation Z disclosures under 232.6(a)(2)", issue "New disclosures on a refinance or renewal" | Sonnet |
| `s05-edge-cases` | The specification states each edge case where the code and the text differ | MLA-F17, MLA-F18, MLA-F19 | Sonnet |
| `s06-citations` | Each authority cites the paragraph of its quote, once | MLA-F09, MLA-F11 | Sonnet |
| `e01-inconclusive-check` | An inconclusive status check is not a determination that the borrower is not covered | MLA-F01, MLA-F20 | Sonnet |
| `e02-result-mapping` | The compliance result and the status follow the section "Results" | MLA-F03, MLA-F04, MLA-F20 | Sonnet |
| `e03-rate-cap` | MLA-RATE-CAP uses the type of credit to decide which MAPR is necessary | MLA-F05, MLA-F20 | Sonnet |
| `e04-status-cases` | The status rules follow the specification for a firm offer, a dependent and the lookback readings | MLA-F16, MLA-F18, MLA-F20 | Sonnet |
| `e05-disclosures` | The evaluator tests the time of the oral information, the Regulation Z disclosures and the refinance fact | MLA-F07, MLA-F13, issue "Regulation Z disclosures under 232.6(a)(2)", issue "New disclosures on a refinance or renewal" | Sonnet |
| `e06-charges-and-terms` | The charge, account access and allotment rules give the outcomes of the edge cases | MLA-F18, MLA-F19, MLA-F20, MLA-F21 | Sonnet |
| `e07-missing-facts` | The record names the right missing fact, and the pack values cover the whole compliance period | MLA-F10, MLA-F17 | Sonnet |
| `m01-messages` | The rule messages state the fact of the case | MLA-F08, MLA-F09, MLA-F13, MLA-F17 | Sonnet |
| `c01-catalog` | The catalog entries feed the examiner line and the loan-officer sheet | MLA-F09, MLA-F10, MLA-F11, MLA-F13, MLA-F15 | Sonnet |
| `a01-prompt` | Build the prompt of the agent again from the specification | MLA-F12, MLA-F13, MLA-F15 | Sonnet |
| `v01-verify` | Run each check of the regime | - | script |

## New regulation text

The audit found that the rule pack lacks the text below. The operator pins it in step `a11-pin-sources` of plan `regaudit`, before the series starts.

- 32 CFR 232.12: effective dates, for the start date of the pack values (MLA-F17)
- 32 CFR 232.13: compliance dates, for the start date of the pack values (MLA-F17)

## Owner questions

A finding in this list needs a decision of the owner or of counsel. The plan does the default.

1. **When the coverage is not determined and a cost, information or term rule is `not_satisfied`, is the compliance result Non-Compliant, as the shared convention of the suite gives it (MLA-F03)?** Default of this plan: No, for this regime. 32 CFR 232.2(a)(1) applies the part only to a covered borrower, so the result is `Potential Issue` and the status stays `Unable To Determine`. A `not_satisfied` status rule stays Non-Compliant. The issue file records the question for the suite. Effect: With the answer "yes", the step spec `results` records Non-Compliant as a more restrictive reading, and the step evaluator `result-mapping` does MLA-F04 only.
2. **Does 32 CFR 232.2(a)(1) remove the lookback ban of 232.5(b)(2)(i)(B) for a consumer who is not covered (MLA-F04, MLA-F16 item 3, issue "MLA-STATUS-NO-LOOKBACK: a failure on a loan that the regime does not cover")?** Default of this plan: No, as the owner direction of 2026-12-10 says. An open lookback rule for a borrower who is not covered gives `Potential Issue` and the status `Unable To Determine`. The issue file keeps the question for counsel. Effect: With the answer "yes", the two status rules do not run for a borrower who is not covered: the steps spec `results` and evaluator `result-mapping` change, and the step evaluator `status-cases` drops the lookback tests of a borrower who is not covered.
3. **Does the regime pin and apply the interpretive rules of the Department of Defense (81 FR 58840, 82 FR 58739, 85 FR 11842) (MLA-F02, MLA-F06, issue "MLA-COVERAGE-EXCEPTION: purchase credit with other money")?** Default of this plan: Not in this plan. The texts are guidance, not regulation, and the report gives no URL to pin them. The steps spec `issues` records the evidence and the present outcomes stay as the more restrictive reading. Effect: With the answer "yes", the parent plan pins the three documents, and the plan gets a spec step and evaluator steps for MLA-PROHIBIT-ACCOUNT-ACCESS (new enum values), the time of the safe harbor check, and purchase credit with cash out.
4. **Does MLA-CHARGES-AGREED test each charge, as 10 U.S.C. 987(a) and (i)(3) read "interest", or only the charges of the MAPR, as 32 CFR 232.4(a) reads (MLA-F11)?** Default of this plan: Each charge. The step spec `citations` adds 987(a) and 987(i)(3) as authorities, and the outcomes stay. The issue file records the question for counsel. Effect: With the answer "only the MAPR", the step spec `citations` limits the rule to the charges of 232.4(c)(1), and the step evaluator `charges-and-terms` changes `_charges_agreed` and its tests.
5. **Is "the use of the largest part of the proceeds" the test of the primary purpose of a loan with a farm part and a household part (MLA-F12)?** Default of this plan: Keep the owner direction of 2026-12-10 as institution policy. The step spec `scope-and-terms` moves the sentence out of the requirement with the mark V into a note. No outcome changes. The issue file records the question for counsel. Effect: With the answer "Regulation Z decides", the parent plan pins 12 CFR 1026.3(a) and its commentary, and the step spec `scope-and-terms` quotes that text in MLA-COVERAGE-PURPOSE.
6. **Does "if applicable" in 32 CFR 232.6(d)(2)(iii) mean "if the creditor relies on the toll-free number", so that the rule does not apply when the oral information was given in person (MLA-F14)?** Default of this plan: Not in this plan. The text is unclear and the report asks counsel first. The step spec `issues` records the question, and the rule keeps its present outcome, which is the more restrictive reading. Effect: With the answer "yes", the step spec `disclosures` states `does_not_apply` for in-person information, and the step evaluator `disclosures` changes `_toll_free` and adds one test row.
7. **Does the regime add a requirement for the Regulation Z disclosures of 32 CFR 232.6(a)(2), because no other regime tests them for a loan that this regime covers (issue "Regulation Z disclosures under 232.6(a)(2)")?** Default of this plan: Yes. A new requirement reads two recorded facts: the Regulation Z disclosures were given, and they were given before or at the obligation. It does not test their content. Effect: With the answer "no", the steps spec `disclosures` and evaluator `disclosures` add no rule, and correct only the out-of-scope line and the issue entry with the true reason of the gap.

## Findings with no step

None.

## Parallelism

None in this plan. The regime plans of the series can run at the same time, because each one changes only the files of its regime.

## Risks

- A fix changes a result of a shared loan file, and a shared test fails. The steps of this plan do not run the shared tests. The closing step `z01-join` of plan `regaudit` repairs them with the full suite.
- A finding rests on text that the rule pack does not pin, and the fetch fails. The specification step then keeps the more restrictive reading and records the open question.
- An audit finding is wrong. The worker reads the pinned text first. Where the text does not support the finding, the worker makes no change and records the difference.