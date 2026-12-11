---
gist: "Read me when: you run or review the plan that brings the regime `cev` in line with its regulation audit of 2026-12-11."
---

# Plan: regulation audit of the regime `cev`

Collateral evaluation (12 CFR 614, subpart F). This plan is one of the series that plan [regaudit](../regaudit/plan.md) drives. Do not start it by hand before the opening steps of `regaudit` are done: its gates need `scripts/check_wording.py` and the tight forms in the shared code. `plans/regaudit/tools/series.py` starts it, on a branch that comes from the plan branch of `regaudit`, and merges the result back.

The requirements and the protected checks are in [spec.md](./spec.md). The audit report is [reference/audits/cev.md](../regaudit/reference/audits/cev.md) of plan `regaudit`.

`plans/regaudit/tools/make_regime_plans.py` wrote this folder from `plans/regaudit/reference/regimes/cev.yaml`. Before the plan starts, change that file and run the generator. After the plan started, change the step files.

## Approach

The steps follow the order "the specification leads": first the specification and the issue file, then the evaluator and its tests, then the wording (rule messages, then the catalog), then the prompt, then one step that runs each check of the regime. Each step is small enough for one worker session. The steps make one chain, so one worker runs at a time.

Verdict of the audit: needs-work. Findings: S1 3, S2 3, S3 4, S4 4.

## Steps

| Step | Goal | Findings | Executor |
| --- | --- | --- | --- |
| `s01-issues` | Record the new open questions in the issue file | CEV-F01, CEV-F02, CEV-F05, CEV-F09, CEV-F11, CEV-F14 | Sonnet |
| `s02-independence` | The credit decision role and the property classes decide the independence rules | CEV-F01, CEV-F03, CEV-F07, issue "CEV-EVALUATOR-INTEREST", issue "CEV-DIRECTOR-ROLE" | Sonnet |
| `s03-exceptions` | The appraisal exceptions follow their definitions, and the transaction value is defined by transaction type | CEV-F02, CEV-F05, CEV-F07, CEV-F08, CEV-F14 | Sonnet |
| `s04-qualification` | The qualification of an evaluator cites 12 CFR 614.4267(b) | CEV-F04, CEV-F07, CEV-F14 | Sonnet |
| `s05-report-content` | Each report states a date of value, and the stricter readings of the report content are named | CEV-F06, CEV-F09 | Sonnet |
| `e01-independence` | The independence rule reads the credit decision role and does not fail when it is not known that it applies | CEV-F01, CEV-F03 | Sonnet |
| `e02-property-classes` | The interest, director and officer rules follow the property classes of the specification | CEV-F01, issue "CEV-EVALUATOR-INTEREST", issue "CEV-DIRECTOR-ROLE" | Sonnet |
| `e03-abundance-caution` | A statutorily required lien defeats the abundance of caution exception | CEV-F02 | Sonnet |
| `e04-lease-and-date` | A lease of real property is not tested against the loan amount, and a report records its date of value | CEV-F05, CEV-F06, CEV-F11 | Sonnet |
| `e05-report-values` | A subject that is not appropriate and a single approach are recorded as such | CEV-F04, CEV-F09 | Sonnet |
| `e06-small-corrections` | The exceptions, the schema and the threshold record agree with the specification | CEV-F13, CEV-F14 | Sonnet |
| `e07-missing-tests` | Each path and boundary that the audit names has a test | CEV-F13 | Sonnet |
| `m01-messages` | The rule messages state the item, the failed condition and the amounts | CEV-F08, CEV-F12 | Sonnet |
| `c01-catalog` | The catalog entries feed the examiner line and the loan-officer sheet | CEV-F01, CEV-F04, CEV-F05, CEV-F07, CEV-F08, CEV-F09, CEV-F10 | Sonnet |
| `a01-prompt` | Build the prompt of the agent again from the specification | CEV-F01, CEV-F04, CEV-F05, CEV-F10 | Sonnet |
| `v01-verify` | Run each check of the regime | - | script |

## New regulation text

The audit found that the rule pack lacks the text below. The operator pins it in step `a11-pin-sources` of plan `regaudit`, before the series starts.

- 12 CFR 614.4267: competency of staff and fee evaluators and selection of appraisers, the last section of subpart F (CEV-F04)
- 12 CFR 618.8430: the internal control policy that 614.4255(b) names, so that the cite of CEV-OFFICER-ROLE resolves (known issue "CEV-OFFICER-ROLE")

## Owner questions

A finding in this list needs a decision of the owner or of counsel. The plan does the default.

1. **Is an appraiser who is recorded with a part in the credit decision engaged in the credit decision process under 12 CFR 614.4255(c), so that the internal controls of 614.4255(b) do not permit the dual role for the primary security (CEV-F01)?** Default of this plan: Yes. CEV-APPRAISER-INDEPENDENCE gives `not_satisfied` for the probe P1, and the result is Non-Compliant. The issue file records the question for counsel. Effect: With the answer "no" the steps spec `independence` and evaluator `independence` keep the present outcome for a part in the credit decision, and do only the change of CEV-F03.
2. **What outcome do CEV-EVALUATOR-INTEREST, CEV-DIRECTOR-ROLE and CEV-OFFICER-ROLE give for real property that is not exempt and is not the primary security (deferred issues "CEV-EVALUATOR-INTEREST" and "CEV-DIRECTOR-ROLE")?** Default of this plan: `does_not_apply`, as the text says: 614.4255(a) and (b) cover personal property, intangible property and exempt real property, and 614.4255(c) covers the primary security. For the primary security CEV-APPRAISER-INDEPENDENCE decides, and an interest cites 614.4255(c). Effect: With the answer "keep the more restrictive reading" the step spec `independence` names it as the more restrictive reading in each of the three rules, and the step evaluator `property-classes` changes only the cites.
3. **Do the abundance of caution facts move from the case to each real property item (CEV-F02)?** Default of this plan: Not in this plan. The two case facts stay. The exception is not met when a real property item records a statutorily required lien. The issue file records why one case fact covers each lien, as a question for counsel. Effect: With the answer "yes" the step evaluator `abundance-caution` also moves the two facts in `input.schema.json` and in the regime fixture, and the parent plan changes `sample_loan.json`.
4. **How does the regime read the transaction value of a lease of real property and of a pool of loans (12 CFR 614.4240(u)(2) and (u)(3), CEV-F05)?** Default of this plan: CEV-APPRAISAL-REQUIRED gives `unable_to_determine` for a lease with real property collateral, because the case does not carry the market value of the property interest. Pools of loans go under "Out of scope". The issue file records both. Effect: With the answer "define the value by transaction type" the steps spec `exceptions` and evaluator `lease-and-date` add a case fact for the market value of the leased property interest and test it against the thresholds.
5. **Is a date of value a required item of each evaluation report, from the definitions of an appraisal and a valuation in 12 CFR 614.4240(b) and (w) (CEV-F06)?** Default of this plan: Yes. CEV-REPORT-DESCRIPTION reads a fifth item, the date of value. A report with no date of value is `not_satisfied`. Effect: With the answer "no" the step spec `report-content` writes an issue entry with the reason instead, and the step evaluator `lease-and-date` adds no date fact.
6. **Does a report need a reason when it leaves out a subject of 614.4250(a)(6) as not appropriate, and does a report with one applicable approach need a reconciliation (CEV-F09 items 2 and 3)?** Default of this plan: No. The schema gets a value `not_appropriate` with no reason, and a recorded case of one applicable approach. Each gives `satisfied`. Effect: With the answer "yes" the steps spec `report-content` and evaluator `report-values` name the two readings as the more restrictive reading and add no new value.
7. **Is a loan to an individual engaged in a farming enterprise a business loan under 12 CFR 614.4240(e), also when its purpose is a consumer purpose (CEV-F11)?** Default of this plan: Not in this plan. The issue file records the question, the specification quotes 614.4240(e), and the schema description of `business_loan` gives its words. No outcome changes. Effect: With the answer "yes" the step spec `exceptions` adds one sentence on how the case records it, and the parent plan sets `business_loan` in `sample_loan.json`.
8. **Do the dollar thresholds apply before 2010-06-24, because the amendment note of 614.4260 ends in 1995 (CEV-F14 item 9)?** Default of this plan: Not in this plan. The owner decision of 2026-12-10 stays. The first spec step corrects the evidence of the issue entry "CEV-APPRAISAL-REQUIRED thresholds before the pinned text". Effect: With the answer "yes" an evaluator step changes the start date in `pack/thresholds.yaml` and the spec step `exceptions` changes the line in "Terms and order of the rules".

## Findings with no step

- CEV-F04: Shared part only (the steps do the rest): add 12 CFR 614.4267 and 12 CFR 618.8430 to the `cev` sources of `builders/sources.yaml`, as the pin of plan `regaudit` gives them.
- CEV-F06: Shared part only (the steps do the rest): after the step evaluator `lease-and-date`, the `cev_case` of `sample_loan.json` and of `tests/fixtures/loan_every_regime_fails.json` need the date-of-value fact on each evaluation, or the sample case loses Compliant.
- CEV-F11: Shared part only: `sample_loan.json` `cev_case.business_loan` changes only after the answer of counsel (owner question on the business loan to an individual engaged in farming).
- CEV-F13: Shared part only: the person `evaluator-a` of `tests/fixtures/loan_every_regime_fails.json` has `is_officer_or_employee` and `fee_appraiser` both true. After the step evaluator `small-corrections` the schema rejects that pair, so the parent plan corrects it.
- CEV-F14: Shared part only (item 8): `sample_loan.json` `cev_case.transaction_date` is the consummation date 2024-05-01, but the schema says the date of the credit decision (`loan_information.decision_date` 2024-04-10). The parent plan sets it. No threshold changes.

## Parallelism

None in this plan. The regime plans of the series can run at the same time, because each one changes only the files of its regime.

## Risks

- A fix changes a result of a shared loan file, and a shared test fails. The steps of this plan do not run the shared tests. The closing step `z01-join` of plan `regaudit` repairs them with the full suite.
- A finding rests on text that the rule pack does not pin, and the fetch fails. The specification step then keeps the more restrictive reading and records the open question.
- An audit finding is wrong. The worker reads the pinned text first. Where the text does not support the finding, the worker makes no change and records the difference.