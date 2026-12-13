---
gist: "Read me when: you run or review the plan that brings the regime `vmi` in line with its regulation audit of 2026-12-11."
---

# Plan: regulation audit of the regime `vmi`

Monitoring information under Regulation B (12 CFR 1002.13 and 1002.5). This plan is one of the series that plan [regaudit](../regaudit/plan.md) drives. Do not start it by hand before the opening steps of `regaudit` are done: its gates need `scripts/check_wording.py` and the tight forms in the shared code. `plans/archive/regaudit/tools/series.py` starts it, on a branch that comes from the plan branch of `regaudit`, and merges the result back.

The requirements and the protected checks are in [spec.md](./spec.md). The audit report is [reference/audits/vmi.md](../regaudit/reference/audits/vmi.md) of plan `regaudit`.

`plans/archive/regaudit/tools/make_regime_plans.py` wrote this folder from `plans/archive/regaudit/reference/regimes/vmi.yaml`. Before the plan starts, change that file and run the generator. After the plan started, change the step files.

## Approach

The steps follow the order "the specification leads": first the specification and the issue file, then the evaluator and its tests, then the wording (rule messages, then the catalog), then the prompt, then one step that runs each check of the regime. Each step is small enough for one worker session. The steps make one chain, so one worker runs at a time.

Verdict of the audit: needs-work. Findings: S1 1, S2 3, S3 9, S4 6.

## Steps

| Step | Goal | Findings | Executor |
| --- | --- | --- | --- |
| `s01-issues` | The issue file records the new open questions and the answers of the audit | VMI-F01, VMI-F02, VMI-F03, VMI-F04, VMI-F05, VMI-F08, VMI-F18 | Sonnet |
| `s02-not-required-results` | An unrecorded community property fact is not a violation, and each result names what failed | VMI-F01, VMI-F05, VMI-F15 | Sonnet |
| `s03-coverage-exceptions` | The coverage holds the exceptions of the interpretation, the written application and the first co-applicant | VMI-F02, VMI-F04, VMI-F17, issue "VMI co-applicants" | Sonnet |
| `s04-channels` | Mail, online and video applications and an unrecorded channel get the outcome that the interpretation gives | VMI-F03, VMI-F11 | Sonnet |
| `s05-authorities` | Each authority cites the paragraph that it quotes, and the passages with no line get one | VMI-F06, VMI-F07, VMI-F08, VMI-F09, VMI-F17 | Sonnet |
| `s06-inquiry-decisions` | The self-test disclosure has a rule, and each permitted inquiry about marital status uses the three terms | VMI-F08, VMI-F18 | Sonnet |
| `e01-community-property` | VMI-PROHIBITED gives a violation only when the case records no community property state | VMI-F01, VMI-F14 | Sonnet |
| `e02-coverage-exceptions` | The evaluator applies the exceptions of the interpretation to the duty to request | VMI-F02 | Sonnet |
| `e03-application-duties` | The evaluator tests the written application and the first co-applicant | VMI-F04, issue "VMI co-applicants" | Sonnet |
| `e04-channels` | The channel decides the outcome of a blank item and of a missing note | VMI-F03, VMI-F11 | Sonnet |
| `e05-inquiry-decisions` | The evaluator tests the self-test disclosure and the terms of an inquiry under the community property exception | VMI-F08, VMI-F18 | Sonnet |
| `e06-results-missing-facts` | The classification and the missing facts of a record tell what is wrong and who has the fact | VMI-F05, VMI-F12, VMI-F15 | Sonnet |
| `e07-tests-schema` | The input schema defines each field, and the tests cover each open case | VMI-F14, VMI-F16 | Sonnet |
| `m01-messages` | The rule messages state the fact of the case | VMI-F06, VMI-F08, VMI-F09, VMI-F11 | Sonnet |
| `c01-catalog` | The catalog entries feed the examiner line and the loan-officer sheet | VMI-F06, VMI-F07, VMI-F08, VMI-F09, VMI-F10, VMI-F12, VMI-F13, VMI-F17 | Sonnet |
| `a01-prompt` | Build the prompt of the agent again from the specification | VMI-F19, VMI-F02, VMI-F04, VMI-F05, VMI-F08 | Sonnet |
| `v01-verify` | Run each check of the regime | - | script |

## New regulation text

The audit found that the rule pack lacks the text below. The operator pins it in step `a11-pin-sources` of plan `regaudit`, before the series starts.

- Supplement I to 12 CFR part 1002: exceptions to the duty to request and the rules for mail, telephone and video applications, comments 13(a)-1, -3, -5, -6, 13(b)-3, 13(b)-4 and 13(b)-5 (VMI-F02, VMI-F03)
- 12 CFR 1002.4: written application for the credit of 1002.13(a), paragraphs (c) and (d)(1) (VMI-F04)
- 12 CFR 1002.15: the conditions of a self-test that the reviewer confirms in VMI-INQUIRY-LIMIT, paragraph (b)(1) (VMI-F08)
- 12 CFR 1002.2: the definition of marital status in paragraph (u), for the terms of each permitted inquiry in VMI-MARITAL-TERMS (VMI-F18)

## Decisions

Each question of the audit has an answer, and the plan builds it. The owner accepted the defaults of the plan author on 2026-12-11. The owner gave the questions that were left open to the plan author, who decided them from the regulation text and from trusted sources (`plans/archive/regaudit/reference/owner-decisions.md`). An answer of that kind has a basis and a confidence. No lawyer reviewed an answer: the issue file records each one for counsel to confirm.

1. **Does VMI-PROHIBITED give `unable_to_determine` when the case does not record the community property fact (VMI-F01)?** Answer: Yes. `not_satisfied` only when the case records `community_property` as false. The issue file records the question for counsel, and whether `specs/regimes/ecoa.md` follows. The owner accepted this default (2026-12-11). Note: With the answer "no", the step spec `not-required-results` records the present outcome as the more restrictive reading, and the step evaluator `community-property` only changes the message.
2. **Does the regime pin Supplement I to part 1002 and apply its exceptions to the duty to request and its rules for mail, telephone and video applications (VMI-F02, VMI-F03)?** Answer: Yes. The official interpretation is part of the published regulation. Each exception replaces a false Non-Compliant with `does_not_apply` or `review_required`. The owner accepted this default (2026-12-11). Note: With the answer "no", the source is removed, the steps spec `coverage-exceptions` and evaluator `coverage-exceptions` lose VMI-F02, and the steps spec `channels` and evaluator `channels` do VMI-F11 only. The issue entries stay open.
3. **Which regime holds the written application duty of 12 CFR 1002.4(c) for the credit of 1002.13(a) (VMI-F04)?** Answer: VMI, because VMI-COVERAGE decides the same applications. A new requirement VMI-WRITTEN-APPLICATION holds it. The owner accepted this default (2026-12-11). Note: With another regime, the step spec `coverage-exceptions` writes an out-of-scope line that names that regime, and the step evaluator `application-duties` does the co-applicant fact only.
4. **Does a joint application with no record for the first co-applicant give `unable_to_determine` (deferred issue "VMI co-applicants")?** Answer: Yes. A new fact `co_applicant_present` gives `unable_to_determine` until the case holds the items of the co-applicant. The text puts the first co-applicant in the duty. The owner accepted this default (2026-12-11). Note: With the answer "no", the issue stays deferred, and the steps spec `coverage-exceptions` and evaluator `application-duties` do not add the fact.
5. **Does a failed institution policy rule (mark S) alone give "Non-Compliant", or "Potential Issue" (VMI-F05)?** Answer: "Potential Issue", by suite convention S-3. The regime names the records: a failed VMI-PROHIBITED, VMI-INQUIRY-LIMIT or VMI-SELF-TEST-DISCLOSURE gives "Prohibited Information Request"; another failed regulatory rule keeps "VMI Collection Deficiency"; a record where only VMI-USE or VMI-FIREWALL fails gives "Policy Exception". Decided by the plan author for the owner (2026-12-11). Basis: (1) https://www.ecfr.gov/api/versioner/v1/full/2026-12-09/title-12.xml?part=1002&section=1002.5 - 12 CFR 1002.5(b) limits the asking, and the section holds no firewall duty: 'A creditor shall not inquire about the race, color, religion, national origin, or sex of an applicant'. Confidence: high. Note: Counsel confirms that "Potential Issue" is enough when the case records a use in underwriting, because 12 CFR 1002.6(b)(9), which only the ECOA pack pins, forbids the use of race, color, religion, national origin and sex.
6. **Does the self-test disclosure of 12 CFR 1002.5(b)(1)(i) to (iv) get its own rule (VMI-F08)?** Answer: Yes. The new rule VMI-SELF-TEST-DISCLOSURE tests the fact `inquiry_permissions.self_test_disclosure_given` when the case claims a self-test: false gives `not_satisfied` and "Prohibited Information Request", not recorded gives `unable_to_determine`. VMI-INQUIRY-LIMIT still sends the conditions of 12 CFR 1002.15(b)(1) to a reviewer. Decided by the plan author for the owner (2026-12-11). Basis: (1) https://www.consumerfinance.gov/rules-policy/regulations/1002/5/ - 12 CFR 1002.5(b)(1) is a duty: 'A creditor that makes such an inquiry shall disclose orally or in writing, at the time the information is requested', with four statements (i) to (iv). (2) https://www.govinfo.gov/content/pkg/FR-2003-03-18/html/03-5666.htm - preamble of the final rule, 68 FR 13144 (2003-03-18): to qualify for the exception the creditor 'must provide the disclosures required by Sec. 202.5(b)(1) at the time the information is requested'. (3) https://www.fdic.gov/consumer-compliance-examination-manual/v-7-equal-credit-opportunity-act-ecoa - the FDIC examination manual (December 2024) asks for each of the four statements: 'Does the creditor disclose to the applicant, orally or in writing, when requesting the information that'. (4) https://www.ecfr.gov/api/versioner/v1/full/2026-12-09/title-12.xml?part=1002&appendix=Appendix%20C%20to%20Part%201002 - appendix C has a sample text: 'Proper use of Form C-10 will satisfy the requirements of' 12 CFR 1002.5(b)(1). Confidence: high. Note: Counsel confirms that the institution tests the disclosure for each loan file, as it does for the disclosure of 12 CFR 1002.13(c), and not one time for the form.
7. **Which reading of 12 CFR 1002.5(d)(1) do VMI and ECOA share for individual unsecured credit in a community property state (VMI-F18)?** Answer: One reading for both regimes, the reading of ECOA-MARITAL-INQUIRY: each permitted inquiry about marital status uses only the terms married, unmarried and separated, also for individual unsecured credit under the community property exception. VMI-MARITAL-TERMS now runs in that case. This is the more restrictive reading, and the specification says so. Decided by the plan author for the owner (2026-12-11). Basis: (1) https://www.consumerfinance.gov/rules-policy/regulations/1002/5/ - the text states the terms for other credit only ('a creditor may inquire about the applicant's marital status, but shall use only the terms married, unmarried, and separated'), and comment 5(d)(1)-1 of Supplement I is about indirect disclosure, not about terms. (2) https://www.ecfr.gov/api/versioner/v1/full/2026-12-09/title-12.xml?part=1002&section=1002.2 - 12 CFR 1002.2(u): 'Marital status means the state of being unmarried, married, or separated, as defined by applicable state law.' (3) https://www.ecfr.gov/api/versioner/v1/full/2026-12-09/title-12.xml?part=1002&appendix=Appendix%20B%20to%20Part%201002 - a creditor that uses a model form 'shall be deemed to be acting in compliance with the provisions of paragraphs (b), (c) and (d)'; the model form for community property (image https://img.federalregister.gov/ER21DE11.053/ER21DE11.053_original_size.png) has only the three terms. (4) https://www.fdic.gov/consumer-compliance-examination-manual/v-7-equal-credit-opportunity-act-ecoa - against this reading: the FDIC examination manual (December 2024) asks about the terms only 'For loans other than individual unsecured credit'. Confidence: medium. Note: Counsel confirms that the three terms bind an inquiry under the community property exception. The text and the examination manual state them for other credit only, so a `not_satisfied` in that case rests on the more restrictive reading.

## Findings with no step

None.

## Parallelism

None in this plan. The regime plans of the series can run at the same time, because each one changes only the files of its regime.

## Risks

- A fix changes a result of a shared loan file, and a shared test fails. The steps of this plan do not run the shared tests. The closing step `z01-join` of plan `regaudit` repairs them with the full suite.
- A finding rests on text that the rule pack does not pin, and the fetch fails. The specification step then keeps the more restrictive reading and records the open question.
- An audit finding is wrong. The worker reads the pinned text first. Where the text does not support the finding, the worker makes no change and records the difference.