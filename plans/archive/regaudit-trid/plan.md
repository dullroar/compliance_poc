---
gist: "Read me when: you run or review the plan that brings the regime `trid` in line with its regulation audit of 2026-12-11."
---

# Plan: regulation audit of the regime `trid`

Coverage and timing of the integrated disclosures (12 CFR 1026.19(e) and (f)). This plan is one of the series that plan [regaudit](../regaudit/plan.md) drives. Do not start it by hand before the opening steps of `regaudit` are done: its gates need `scripts/check_wording.py` and the tight forms in the shared code. `plans/archive/regaudit/tools/series.py` starts it, on a branch that comes from the plan branch of `regaudit`, and merges the result back.

The requirements and the protected checks are in [spec.md](./spec.md). The audit report is [reference/audits/trid.md](../regaudit/reference/audits/trid.md) of plan `regaudit`.

`plans/archive/regaudit/tools/make_regime_plans.py` wrote this folder from `plans/archive/regaudit/reference/regimes/trid.yaml`. Before the plan starts, change that file and run the generator. After the plan started, change the step files.

## Approach

The steps follow the order "the specification leads": first the specification and the issue file, then the evaluator and its tests, then the wording (rule messages, then the catalog), then the prompt, then one step that runs each check of the regime. Each step is small enough for one worker session. The steps make one chain, so one worker runs at a time.

Verdict of the audit: needs-work. Findings: S1 4, S2 4, S3 7, S4 2.

## Steps

| Step | Goal | Findings | Executor |
| --- | --- | --- | --- |
| `s01-issues` | Record the new open questions in the issue file | TRID-F01, TRID-F02, TRID-F03, TRID-F05, TRID-F06, TRID-F07, TRID-F09, TRID-F17, issue "TRID text that is not pinned" | Sonnet |
| `s02-closing-disclosures` | The receipt rule, the authorities and the corrected Closing Disclosures follow the pinned text | TRID-F01, TRID-F08, TRID-F13 | Sonnet |
| `s03-business-days` | The specification states the closed dates, the compliance result, the defaults and the definitions that the code uses | TRID-F03, TRID-F04, TRID-F14, TRID-F17, issue "TRID revised Loan Estimates" | Sonnet |
| `s04-coverage` | TRID-SCOPE tests the borrower and the exemptions of 1026.3, and the window starts where the pinned text is mandatory | TRID-F05, TRID-F07, TRID-F15, TRID-F17 | Sonnet |
| `s05-good-faith` | TRID-TOLERANCE leaves out services not performed, counts lender credits and does not pass an untested charge | TRID-F02, TRID-F06, TRID-F12, issue "TRID charges of (e)(3)(iii)" | Sonnet |
| `s06-revised-estimates` | A revised estimate below the original estimate does not lower the good faith baseline, except after a rate lock | TRID-F09 | Sonnet |
| `e01-receipt-evidence` | A recorded earlier receipt with evidence replaces the three-day presumption | TRID-F01, TRID-F16 | Sonnet |
| `e02-closed-dates` | A holiday inside the three creditor business days is not guessed | TRID-F03, TRID-F16, TRID-F17 | Sonnet |
| `e03-services-performed` | The ten percent baseline leaves out services that were not performed | TRID-F02, TRID-F16 | Sonnet |
| `e04-failed-cure` | A cure that failed on the record is Non-Compliant, and the result follows the stated mapping | TRID-F04, TRID-F14, TRID-F16, TRID-F17 | Sonnet |
| `e05-coverage` | TRID-SCOPE tests the natural person and the partial exemption of 1026.3(h), and the window starts on 2018-10-01 | TRID-F05, TRID-F07, TRID-F16 | Sonnet |
| `e06-good-faith` | Lender credits and the charges of (e)(3)(iii) get a result only from recorded facts | TRID-F06, TRID-F17, issue "TRID charges of (e)(3)(iii)" | Sonnet |
| `e07-revised-estimates` | A lower revised estimate lowers the baseline only after a rate lock | TRID-F09 | Sonnet |
| `e08-corrected-list` | Each corrected Closing Disclosure gets its own limit | TRID-F08, TRID-F16 | Sonnet |
| `m01-messages` | The rule messages state the fact of the case in the terms of the regulation | TRID-F03, TRID-F07, TRID-F09, TRID-F11, TRID-F12, TRID-F13, TRID-F15, issue "TRID charges of (e)(3)(iii)" | Sonnet |
| `c01-catalog` | The catalog entries feed the examiner line and the loan-officer sheet | TRID-F01, TRID-F03, TRID-F07, TRID-F10, TRID-F11, TRID-F13, TRID-F15 | Sonnet |
| `a01-prompt` | Build the prompt of the agent again from the specification | TRID-F01, TRID-F05, TRID-F07, TRID-F11, TRID-F15 | Sonnet |
| `v01-verify` | Run each check of the regime | - | script |

## New regulation text

The audit found that the rule pack lacks the text below. The operator pins it in step `a11-pin-sources` of plan `regaudit`, before the series starts.

- 12 CFR 1026.3: exemptions for credit that is not to a natural person and the partial exemption of 1026.3(h) (TRID-F05)
- Supplement I to 12 CFR part 1026: comments to 1026.19 and 1026.2 that change a result or define a fact - earlier receipt (TRID-F01), services not performed (TRID-F02), lender credits (TRID-F06), corrected disclosures (TRID-F08), documented revisions (TRID-F14), trusts (TRID-F05), holidays (issue "TRID text that is not pinned"), the dates of comments 1(d)(5)-1 and 1(d)(5)-2 (TRID-F07), revised estimates and the rate lock (TRID-F09)
- 82 FR 37656 (2017-08-11), final rule, amendments to the integrated mortgage disclosures: the preamble at 37682 says that a creditor is not required to use a decreased estimate for the good faith comparison (TRID-F09); the DATES line gives the mandatory compliance date 2018-10-01 (TRID-F07)

## Decisions

Each question of the audit has an answer, and the plan builds it. The owner accepted the defaults of the plan author on 2026-12-11. The owner gave the questions that were left open to the plan author, who decided them from the regulation text and from trusted sources (`plans/archive/regaudit/reference/owner-decisions.md`). An answer of that kind has a basis and a confidence. No lawyer reviewed an answer: the issue file records each one for counsel to confirm.

1. **Does the regime pin and follow the official interpretations of Supplement I to part 1026 that change a result: earlier receipt with evidence (TRID-F01), services not performed (TRID-F02) and lender credits (TRID-F06)? The specification puts the commentary out of scope today.** Answer: Yes. The operator pins Supplement I. The specification replaces the Out-of-scope line on the commentary with the comments that the rules use. When a new fact is not recorded, the present outcome or `unable_to_determine` stays. The issue file records the question for counsel. The owner accepted this default (2026-12-11). Note: With the answer "no" the source Supplement I and the steps evaluator `receipt-evidence` and `services-performed` are removed, evaluator `good-faith` does not add lender credits, spec `closing-disclosures` and spec `good-faith` keep the present presumption and baseline, and spec `issues` records the three findings as open questions.
2. **When the creditor closed dates are not recorded, does a legal public holiday inside the three creditor business days give `unable_to_determine`, or are the pack holidays closed dates by default (TRID-F03)?** Answer: `unable_to_determine`. The evaluator computes the deadline both ways and reports the missing fact `creditor_closed_dates` when the outcome changes. The owner decision of 2026-12-10 on the weekday default stays. Decided by the plan author for the owner (2026-12-11). Basis: (1) https://www.ecfr.gov/api/versioner/v1/full/2026-12-01/title-12.xml?part=1026&appendix=Supplement%20I%20to%20Part%201026 - comment 2(a)(6)-1 makes the open day a fact of the creditor: "Activities that indicate that the creditor is open for substantially all of its business functions include the availability of personnel" (2) https://www.ecfr.gov/api/versioner/v1/full/2026-12-01/title-12.xml?part=1026&appendix=Supplement%20I%20to%20Part%201026 - comment 2(a)(6)-2 gives the holiday rule only to the listed paragraphs, and 1026.19(e)(1)(iii)(A) is not one of them: "A more precise rule for what is a business day" Confidence: high. Note: Counsel confirms that the institution records its closed dates for each file, or adopts a written holiday schedule that the pack can hold as a policy value.
3. **Does TRID-SCOPE test that the credit is extended to a natural person and the partial exemption of 12 CFR 1026.3(h), with 12 CFR 1026.3 pinned (TRID-F05)? This changes the scope of the regime.** Answer: Yes. A recorded false natural-person fact gives `does_not_apply`; a fact that is not recorded gives `unable_to_determine`. Whether the lender is a creditor and whether the lien arises by operation of law go to "Out of scope". The owner accepted this default (2026-12-11). Note: With the answer "no" the source 12 CFR 1026.3 and the step evaluator `coverage` are removed, and spec `coverage` writes out-of-scope lines for the borrower type and for 1026.3.
4. **Does the application window keep its start 2015-10-03 with the text issued 2026-10-07, or does it start on the date from which the amendments of 2017 and 2018 were mandatory (TRID-F07)? Does the date keep the mark S (TRID-F17 item 8)?** Answer: Move the start of the window to 2018-10-01, the date from which the pinned text is mandatory. An earlier application gives `unable_to_determine`, and the message names its period. TRID-APPLICATION-WINDOW gets the basis `regulatory` and the mark V, with quotes of the comments 1(d)(5)-1 and 1(d)(5)-2 of Supplement I. Decided by the plan author for the owner (2026-12-11). Basis: (1) https://www.ecfr.gov/api/versioner/v1/full/2026-12-01/title-12.xml?part=1026&appendix=Supplement%20I%20to%20Part%201026 - comment 1(d)(5)-2.i: the 2017 amendments are "mandatory with respect to transactions for which a creditor or mortgage broker received an application on or after October 1, 2018" (2) https://www.ecfr.gov/api/versioner/v1/full/2026-12-01/title-12.xml?part=1026&appendix=Supplement%20I%20to%20Part%201026 - comment 1(d)(5)-2.i.B, for an earlier application: "An act or omission violates 12 CFR part 1026 only if it violates both" the present text and the text of 2017-10-09 (3) https://www.ecfr.gov/api/versioner/v1/full/2026-12-01/title-12.xml?part=1026&appendix=Supplement%20I%20to%20Part%201026 - comment 1(d)(5)-1.i: the rule applies to loans "for which the creditor or mortgage broker receives an application on or after October 3, 2015" (4) https://www.govinfo.gov/content/pkg/FR-2018-05-02/html/2018-09243.htm - 83 FR 19159, the last amendment of 1026.19 ((e)(4)), has no application date: "The final rule is effective June 1, 2018." Confidence: high. Note: Counsel confirms that the institution wants no result for an application from 2015-10-03 to 2018-09-30; a result for those files needs the text of 1026.19 as in effect on 2017-10-09, which the pack does not pin.
5. **Is a documented revised estimate below the original estimate a choice of the creditor ("may use"), or does it always replace the disclosed amount (TRID-F09)?** Answer: A choice of the creditor. A documented revised amount below the original estimate does not lower the baseline. One exception: after a rate lock (reason `interest_rate_dependent`) the revised points and lender credits replace the original amounts, also when they are lower. For the ten percent group the evaluator compares totals, not single charges. Decided by the plan author for the owner (2026-12-11). Basis: (1) https://www.govinfo.gov/content/pkg/FR-2017-08-11/html/2017-15764.htm - 82 FR 37656 at 37682, the preamble of the final rule answers this question: "the creditor is not required to use the decreased estimate for purposes of determining good faith" (2) https://www.ecfr.gov/api/versioner/v1/full/2026-12-01/title-12.xml?part=1026&appendix=Supplement%20I%20to%20Part%201026 - comment 19(e)(3)(iv)-1: "the creditor may use a revised estimate of a charge instead of the amount originally disclosed" (3) https://www.ecfr.gov/api/versioner/v1/full/2026-12-01/title-12.xml?part=1026&appendix=Supplement%20I%20to%20Part%201026 - comment 19(e)(3)(iv)(D)-1, after a rate lock: "the actual points and lender credits are compared to the revised points and lender credits" (4) https://www.consumerfinance.gov/compliance/compliance-resources/mortgage-resources/tila-respa-integrated-disclosures/tila-respa-integrated-disclosure-faqs/ - CFPB TRID FAQ, lender credits, question 10 (2020-02-26): Regulation Z does not limit the "ability to increase the amount of lender credits disclosed on the Loan Estimate" Confidence: high. Note: Counsel confirms the two parts that are the more restrictive reading where the texts do not agree: the rate lock exception (the preamble has no exception; the comment says "are compared to the revised") and the comparison of totals in the ten percent group.

## Findings with no step

- TRID-F01: Shared part only. `README.md` (lines 166 to 168) states the receipt presumption as absolute; the parent plan changes it to "is considered to have received" and names the evidence of earlier receipt. The steps hold the rest.
- TRID-F04: Shared part only. The `trid_case` of `sample_loan.json` has no `review_date`; after evaluator `failed-cure` an uncured excess reports it as a missing fact. The parent plan decides whether the sample case gets a review date.
- TRID-F05: Shared part only. The `trid_case` of `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json` need the new natural-person fact, or TRID-SCOPE gives `unable_to_determine`. The parent plan adds it.
- TRID-F15: Shared part only. The title of the regime changes; the parent plan changes the row in `docs/suite.md` and the line in `specs/regimes/README.md`.
- TRID-F17: Item 10 only. Electronic delivery without E-Sign consent does not satisfy 1026.19(e)(1)(i) or (f)(1)(i); the case has no link to the `esign` regime. Plan `regaudit-auditor` builds the comparison in stage 2 (rule `AUD-ESIGN-TRID`).

## Parallelism

None in this plan. The regime plans of the series can run at the same time, because each one changes only the files of its regime.

## Risks

- A fix changes a result of a shared loan file, and a shared test fails. The steps of this plan do not run the shared tests. The closing step `z01-join` of plan `regaudit` repairs them with the full suite.
- A finding rests on text that the rule pack does not pin, and the fetch fails. The specification step then keeps the more restrictive reading and records the open question.
- An audit finding is wrong. The worker reads the pinned text first. Where the text does not support the finding, the worker makes no change and records the difference.