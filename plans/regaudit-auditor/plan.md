---
gist: "Read me when: you run or review the plan that brings the regime `auditor` in line with its regulation audit of 2026-12-11."
---

# Plan: regulation audit of the regime `auditor`

Cross-regime audit (institution audit policy; no regulation). This plan is one of the series that plan [regaudit](../regaudit/plan.md) drives. Do not start it by hand before the opening steps of `regaudit` are done: its gates need `scripts/check_wording.py` and the tight forms in the shared code. `plans/regaudit/tools/series.py` starts it, on a branch that comes from the plan branch of `regaudit`, and merges the result back.

The requirements and the protected checks are in [spec.md](./spec.md). The audit report is [reference/audits/auditor.md](../regaudit/reference/audits/auditor.md) of plan `regaudit`.

`plans/regaudit/tools/make_regime_plans.py` wrote this folder from `plans/regaudit/reference/regimes/auditor.yaml`. Before the plan starts, change that file and run the generator. After the plan started, change the step files.

## Approach

The steps follow the order "the specification leads": first the specification and the issue file, then the evaluator and its tests, then the wording (rule messages, then the catalog), then the prompt, then one step that runs each check of the regime. Each step is small enough for one worker session. The steps make one chain, so one worker runs at a time.

Verdict of the audit: needs-work. Findings: S1 1, S2 7, S3 7, S4 6.

## Steps

| Step | Goal | Findings | Executor |
| --- | --- | --- | --- |
| `s01-issues` | The issue file records the open questions of the audit | AUD-F10, AUD-F14, AUD-F16, AUD-F19, AUD-F20, issue "AUD-DATES decision date", issue "AUD-SHARED-GAP field names" | Sonnet |
| `s02-audit-policy` | A pinned policy file of the pack holds the audit policy, and each requirement quotes it | AUD-F17, issue "Policy text of the consistency checks" | Sonnet |
| `s03-conclusion` | A domain result that is not clean is a finding, and each line of the conclusion has a status | AUD-F01, AUD-F14, AUD-F21, issue "Checks that do not run" | Sonnet |
| `s04-same-event` | AUD-AMOUNT, AUD-DATES and AUD-PRICING name each field of each case that gives the value | AUD-F02, AUD-F03, AUD-F04, AUD-F10, issue "AUD-DATES decision date" | Sonnet |
| `s05-coverage-facts` | New requirements compare the HPML flag of ATR and the coverage facts that the regimes share | AUD-F04, AUD-F05 | Sonnet |
| `s06-identities` | Shared gaps, the case ID, the evaluation date, the rule IDs and the authority IDs are defined | AUD-F06, AUD-F07, AUD-F08, AUD-F16, AUD-F19, issue "AUD-SHARED-GAP field names" | Sonnet |
| `s07-terms` | The terms of the audit, the explained results and the wording of actions are defined | AUD-F09, AUD-F11, AUD-F13 | Sonnet |
| `e01-not-clean-result` | A domain result that is not clean, or a failed agent, never gives Pass | AUD-F01, AUD-F21 | Sonnet |
| `e02-same-event` | The amount, date and pricing checks read each field of the table of shared facts | AUD-F02, AUD-F03, AUD-F04, issue "AUD-DATES decision date" | Sonnet |
| `e03-coverage-rules` | The HPML flag and the coverage facts are compared | AUD-F04, AUD-F05 | Sonnet |
| `e04-shared-gap` | AUD-SHARED-GAP matches missing facts by the table of shared facts | AUD-F06, issue "AUD-SHARED-GAP field names" | Sonnet |
| `e05-rule-ids` | Each comparison has its own rule ID, and the explained results name real HMDA rules | AUD-F09, AUD-F16 | Sonnet |
| `e06-record-facts` | The record has a valid evaluation date, the loan file case ID, the checks that did not run and the authority check | AUD-F07, AUD-F08, AUD-F19, issue "Checks that do not run" | Sonnet |
| `e07-tests` | The test gaps of the audit are closed | AUD-F14, AUD-F17, AUD-F18 | Sonnet |
| `m01-messages` | The rule messages say what the record shows, and the actions do not say which value is correct | AUD-F10, AUD-F11, AUD-F12, AUD-F15, AUD-F16 | Sonnet |
| `c01-catalog` | The catalog and the scope note say what the evaluator compares | AUD-F10, AUD-F12 | Sonnet |
| `a01-prompt` | Build the prompt of the agent again from the specification | AUD-F10, AUD-F13 | Sonnet |
| `v01-verify` | Run each check of the regime | - | script |

## New regulation text

The audit found that the rule pack lacks the text below. The operator pins it in step `a11-pin-sources` of plan `regaudit`, before the series starts.

None.

## Decisions

Each question of the audit has an answer, and the plan builds it. The owner accepted the defaults of the plan author on 2026-12-11. The owner gave the questions that were left open to the plan author, who decided them from the regulation text and from trusted sources (`plans/regaudit/reference/owner-decisions.md`). An answer of that kind has a basis and a confidence. No lawyer reviewed an answer: the issue file records each one for counsel to confirm.

1. **Which dates of the cases are the same event (AUD-F10)? The application date has three definitions in Regulations B, C and Z, and consummation is not closing.** Answer: The institution uses one application date, one consummation date and one decision date for all regimes. The pack policy file records this as a more restrictive policy reading, and a difference is a finding that names the dates and does not say which one is correct. The CEV and ELIG `transaction_date` stays out of the comparison. The owner accepted this default (2026-12-11). Note: With the answer "compare only dates with the same definition", the steps spec `same-event` and evaluator `same-event` compare fewer dates, and AUD-DATES can lose the application date comparison.
2. **Do the ATR flag for a higher-priced mortgage loan and the shared coverage facts get new rules (AUD-F04, AUD-F05)? This adds about eight rules to the audit.** Answer: Yes. Each fact gets a requirement, because a different coverage fact gives Not Covered today with no audit finding. The owner accepted this default (2026-12-11). Note: With the answer "no", the step spec `coverage-facts` writes one out-of-scope line for each fact, and the step evaluator `coverage-rules` is removed.
3. **When the audit has findings and an expected agent is missing, is the determination status Determined or Review Required (AUD-F14)?** Answer: Determined, as the code does today. The specification states it, and the issue file records the question. The owner accepted this default (2026-12-11). Note: With the answer "Review Required", the step spec `conclusion` states it, and the step evaluator `not-clean-result` changes the status in `rules.py`.
4. **Does a check that gives more than one result get one rule ID for each comparison, or does the examiner check match paragraphs by order (AUD-F16)?** Answer: One rule ID for each comparison (for example `AUD-PRICING-APR`, `AUD-DATES-CLOSING`), in this regime only. The shared `check_paragraphs` does not change. The owner accepted this default (2026-12-11). Note: With the answer "match by order", the steps spec `identities` and evaluator `rule-ids` drop AUD-F16, and plan `regaudit` changes `compliance_common/narrative.py`.
5. **Does AUD-AUTHORITY get a fourth condition, an authority ID of the record that the authority table of its pack does not have (AUD-F19)?** Answer: Yes. An invented authority gives a pass today. The issue file records the question. The owner accepted this default (2026-12-11). Note: With the answer "no", the steps spec `identities` and evaluator `record-facts` drop AUD-F19, and the issue entry stays open.
6. **Does Pass need a minimum number of checks that ran (issue "Checks that do not run")?** Answer: No minimum in this plan. The record lists each check that did not run with the values that it lacked, and the narrative states the count. The issue file keeps the question for the institution. The owner accepted this default (2026-12-11). Note: With a minimum, the steps spec `conclusion` and evaluator `record-facts` add the condition to the conclusion.

## Findings with no step

- AUD-F20: The two wrong sentences are in the standard block that `builders/` adds to each prompt, not in the body. Plan `regaudit` changes the standard block for a regime with `NARRATE_CASE = False` and for authorities with no quote. The spec step `audit-policy` of this plan gives the auditor authorities a quote.

## Parallelism

None in this plan. The regime plans of the series can run at the same time, because each one changes only the files of its regime.

## Risks

- A fix changes a result of a shared loan file, and a shared test fails. The steps of this plan do not run the shared tests. The closing step `z01-join` of plan `regaudit` repairs them with the full suite.
- A finding rests on text that the rule pack does not pin, and the fetch fails. The specification step then keeps the more restrictive reading and records the open question.
- An audit finding is wrong. The worker reads the pinned text first. Where the text does not support the finding, the worker makes no change and records the difference.