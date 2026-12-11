---
gist: "Read me when: you run or review the plan that brings the regime `hmda` in line with its regulation audit of 2026-12-11."
---

# Plan: regulation audit of the regime `hmda`

Home Mortgage Disclosure Act, Regulation C (12 CFR part 1003). This plan is one of the series that plan [regaudit](../regaudit/plan.md) drives. Do not start it by hand before the opening steps of `regaudit` are done: its gates need `scripts/check_wording.py` and the tight forms in the shared code. `plans/regaudit/tools/series.py` starts it, on a branch that comes from the plan branch of `regaudit`, and merges the result back.

The requirements and the protected checks are in [spec.md](./spec.md). The audit report is [reference/audits/hmda.md](../regaudit/reference/audits/hmda.md) of plan `regaudit`.

`plans/regaudit/tools/make_regime_plans.py` wrote this folder from `plans/regaudit/reference/regimes/hmda.yaml`. Before the plan starts, change that file and run the generator. After the plan started, change the step files.

## Approach

The steps follow the order "the specification leads": first the specification and the issue file, then the evaluator and its tests, then the wording (rule messages, then the catalog), then the prompt, then one step that runs each check of the regime. Each step is small enough for one worker session. The steps make one chain, so one worker runs at a time.

Verdict of the audit: needs-work. Findings: S1 4, S2 4, S3 6, S4 6.

## Steps

| Step | Goal | Findings | Executor |
| --- | --- | --- | --- |
| `s01-issues` | The issue file records each open question of the audit and the answers of the known issues review | HMDA-F01, HMDA-F02, HMDA-F05, HMDA-F06, HMDA-F07, HMDA-F08, HMDA-F15 | Sonnet |
| `s02-supplement-i` | Supplement I is a pinned source, and the exclusions and the limit of four denial reasons quote it | HMDA-F05, HMDA-F06, HMDA-F09 | Sonnet |
| `s03-not-applicable` | Items 9, 10, 22, 25, 33 and 34 state when "not applicable" is the valid report | HMDA-F01, HMDA-F02, issue "HMDA-LAR-10 age and income of an applicant who is not a natural person", issue "HMDA-LAR-34 purchased loans" | Sonnet |
| `s04-item-validity` | A fact that is not recorded leaves an item open, and items 1, 4, 12 and 31 state their valid reports | HMDA-F03, HMDA-F04, HMDA-F16, HMDA-F17, issue "HMDA preapproval requests", issue "HMDA-RATE-SPREAD applicability facts not recorded" | Sonnet |
| `s05-citations` | Each cited paragraph is an authority of its rule, and appendix B is complete in HMDA-LAR-10 | HMDA-F07, HMDA-F08, HMDA-F13, issue "HMDA-LAR-10 appendix B duties not tested" | Sonnet |
| `e01-item-one` | Item 1 accepts only a check digit of two numerals and a NULI only with a partial exemption | HMDA-F03, HMDA-F17 | Sonnet |
| `e02-not-applicable` | A "not applicable" report that the specification permits is not a failure | HMDA-F01, HMDA-F18, issue "HMDA-LAR-34 purchased loans" | Sonnet |
| `e03-item-ten` | Item 10 accepts a negative income, the entity reports and the absent co-applicant report | HMDA-F02, HMDA-F18, issue "HMDA-LAR-10 age and income of an applicant who is not a natural person", issue "HMDA-LAR-10 appendix B duties not tested" | Sonnet |
| `e04-applicability-facts` | A reverse mortgage, Regulation Z or assumption fact that is not recorded leaves the item open | HMDA-F04, HMDA-F17, issue "HMDA-RATE-SPREAD applicability facts not recorded" | Sonnet |
| `e05-preapproval` | A preapproval request outside a preapproval program is not a valid report | HMDA-F18, issue "HMDA preapproval requests" | Sonnet |
| `e06-agricultural` | Either prong of the agricultural-purpose exclusion excludes the loan | HMDA-F05 | Sonnet |
| `e07-small-differences` | The code, the pack files and the specification agree on the denial limit, the unit count, the numbers and the NMLSR name | HMDA-F09, HMDA-F11, HMDA-F16, HMDA-F17 | Sonnet |
| `e08-descriptions-and-tests` | The schema descriptions name the legal tests, and the test gaps of the audit are closed | HMDA-F07, HMDA-F08, HMDA-F13, HMDA-F18, HMDA-F19 | Sonnet |
| `m01-messages` | The rule messages state the fact of the case | HMDA-F02, HMDA-F14 | Sonnet |
| `c01-catalog` | The catalog entries feed the examiner line and the loan-officer sheet | HMDA-F05, HMDA-F07, HMDA-F09, HMDA-F10, HMDA-F11, HMDA-F12, HMDA-F13, HMDA-F14 | Sonnet |
| `a01-prompt` | Build the prompt of the agent again from the specification | HMDA-F11, HMDA-F14 | Sonnet |
| `v01-verify` | Run each check of the regime | - | script |

## New regulation text

The audit found that the rule pack lacks the text below. The operator pins it in step `a11-pin-sources` of plan `regaudit`, before the series starts.

- Supplement I to 12 CFR part 1003: official interpretations that decide the "not applicable" reports, the agricultural-purpose prongs, the limit of four denial reasons, temporary financing, unimproved land, the income unit, entity applicants and the NMLSR identifier (HMDA-F01, HMDA-F02, HMDA-F05, HMDA-F06, HMDA-F09)

## Owner questions

A finding in this list needs a decision of the owner or of counsel. The plan does the default.

1. **Does the regime pin Supplement I to part 1003 (the official interpretations), and remove it from the "Out of scope" line (HMDA-F06)?** Default of this plan: Yes. Supplement I is part of 12 CFR part 1003, and the fixes of HMDA-F01, HMDA-F05, HMDA-F09 and of the deferred issues "HMDA-LAR-10 age and income of an applicant who is not a natural person" and "HMDA-LAR-34 purchased loans" quote it. The issue file records the question for counsel. Effect: With the answer "no", the source is removed, and the steps spec `supplement-i`, spec `not-applicable`, evaluator `not-applicable` and evaluator `agricultural` are removed; their findings become issue entries of spec `issues` only. The changes that pinned text supports (HMDA-F02 sign, HMDA-F03, HMDA-F04, the preapproval limits) stay.
2. **Is a "not applicable" report valid for the items 9, 10 (income), 22, 25, 33 and 34 in the cases of the official interpretations, with new facts that decide it (HMDA-F01)?** Default of this plan: Yes. It replaces a false Non-Compliant: a valid "not applicable" report gives `satisfied`, and a report with the deciding fact not recorded gives `unable_to_determine`. The applied entry "HMDA-LAR-09 not applicable text" is marked superseded, and the issue file records the question for counsel. Effect: With the answer "no", the steps spec `not-applicable` and evaluator `not-applicable` are removed, and the present outcomes stay.
3. **Is a negative gross annual income a valid report for item 10 (HMDA-F02)? The reading rests on the Filing Instructions Guide, which is not pinned and was not verified.** Default of this plan: Yes. The pinned text of 1003.4(a)(10)(iii) has no lower limit, so the specification removes "zero or more" and states the unit (thousands of dollars) from comment 4(a)(10)(iii)-10. The issue file records the question for counsel. Effect: With the answer "no", spec `not-applicable` keeps "zero or more" as a recorded restrictive reading in the issue file, and evaluator `item-ten` changes only the unit and the message.
4. **Does the agricultural-purpose exclusion hold the second prong of comment 3(c)(9)-1, a dwelling on real property used primarily for agricultural purposes (HMDA-F05)?** Default of this plan: Yes. It follows the official interpretation, and it changes the scope of the regime: more transactions are excluded. The property prong is a fact of the institution (route `refer`); a fact that is not recorded gives `unable_to_determine`. Effect: With the answer "no", the steps spec `supplement-i` and evaluator `agricultural` hold only the schema description of the use of the funds, and the issue entry records the comment.
5. **Is an ACA a for-profit mortgage-lending institution under 1003.2(c)(2) and 1003.2(g)(2), so that the deemed branch office decides when State, county and census tract are reported (HMDA-F07)?** Default of this plan: The plan does not decide the class of the ACA. Spec `citations` adds the authority 1003.2(c)(2) and one sentence on the deemed office to HMDA-LAR-09 as a condition of a nondepository institution. The schema description tells the recorder. No code change. Effect: With the answer "no", spec `citations` adds no 1003.2(c)(2) authority, and the descriptions in evaluator `descriptions-and-tests` and in the catalog step say that the deemed office does not apply.
6. **Does the fiduciary exclusion of 1003.3(c)(1) reach an application that the institution took as a fiduciary (HMDA-F15)?** Default of this plan: Not in this plan. The present reading ("originated or purchased" is a limit, so the application is Covered) stays. Spec `issues` records the entry "HMDA-EXCL-FIDUCIARY-CAPACITY and applications" for counsel. Effect: With the answer "yes", a later plan changes HMDA-EXCL-FIDUCIARY-CAPACITY. No step of this plan changes.

## Findings with no step

- HMDA-F20: The parent plan changes `scripts/trace_spec.py` (add `tests/` to the path of its test run) or the command in `docs/regimes.md`; both are shared files. The gates of this plan already set `PYTHONPATH=tests`.
- HMDA-F19: The parent plan changes `sample_loan.json`: the county facts of `hmda_case` (`county_population_over_30000`, `property_in_msa_with_office`, the census tract) disagree with the address in Shelby County, Illinois. The test constants `LAR` and `CTX` hold the same values; evaluator `descriptions-and-tests` changes them.
- HMDA-F01: The part about shared files only. The parent plan changes `prepayment_penalty_term_months` of `sample_loan.json` to the value that the new HMDA-LAR-22 asks for, and records the new `lar_context` facts there.
- HMDA-F04: The part about shared files only. The parent plan records `reverse_mortgage`, `subject_to_reg_z` and `assumption` in the `hmda_case` of `sample_loan.json`.
- HMDA-F05: The part about shared files only. The parent plan records the new property prong fact of the agricultural-purpose exclusion in `sample_loan.json`.
- HMDA-F06: The part about shared files only. The parent plan adds Supplement I to part 1003 to the source registry `builders/sources.yaml`.

## Parallelism

None in this plan. The regime plans of the series can run at the same time, because each one changes only the files of its regime.

## Risks

- A fix changes a result of a shared loan file, and a shared test fails. The steps of this plan do not run the shared tests. The closing step `z01-join` of plan `regaudit` repairs them with the full suite.
- A finding rests on text that the rule pack does not pin, and the fetch fails. The specification step then keeps the more restrictive reading and records the open question.
- An audit finding is wrong. The worker reads the pinned text first. Where the text does not support the finding, the worker makes no change and records the difference.