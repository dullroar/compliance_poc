---
gist: "Read me when: you work on a finding of the regulation audit of the regime `hpml` (2026-12-11), or you review what the audit found."
---

> Audit record of 2026-12-11, model Claude Fable 5.2 at high effort, read-only. It is the reading of a model, not a legal review. `<audit work folder>` is the work folder of the auditor: the probe scripts and the fetched regulation text are not kept in the repository. Each probe input and output that a finding needs is in the finding. The brief of the audit is [audit-brief.md](../audit-brief.md).

# Audit: hpml (Higher-priced mortgage loans (Regulation Z)), specification revision 2
Auditor: Claude Fable 5.2, effort high, 2026-12-11. Method: brief of 2026-12-11.

## Verdict

NEEDS WORK. 15 findings: 2 S1, 3 S2, 7 S3, 3 S4. Two deferred issues are in class 3.

The evaluator follows its specification closely. The defects are mostly in the specification. The three that matter most:

1. The deferred issue "HPML-APPRAISAL exemption amounts and criteria" is a class 3 defect. A case that only names `small_credit_amount` on a 400,000 loan gets `does_not_apply` for the four appraisal rules and the result Compliant. The 2026 threshold amount is 34,200 (comment 35(c)(2)(ii)-3, fetched). The same is true for a `refinance` that records none of the three criteria of 1026.35(c)(2)(vii).
2. HPML-APPRAISAL-COPY does not define the date of a copy (HPML-F03). The official commentary says that "provide" means "deliver", and that a mailed copy is delivered three business days after mailing. A mailing date that is three business days before consummation gives `satisfied`.
3. HPML-APPRAISAL-DISCLOSURE gives `not_satisfied` and Non-Compliant when the statement is recorded as not given, also when the third business day has not ended (HPML-F01).

The pinned text of 12 CFR 1026.35 is current. It is equal to the eCFR text as of 2026-12-09.

## Checks run

- `.venv/bin/python scripts/check_regime_spec.py hpml`: `ok hpml: 8 requirements`.
- `.venv/bin/python scripts/check_regime_spec.py --current hpml`: `ok`. `authorities.yaml` is equal to a new export.
- `.venv/bin/python scripts/trace_spec.py hpml`: `ok hpml: 8 requirements traced (stage code)`.
- `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_hpml_evaluator`: 42 tests, OK.
- eCFR versions API for 12 CFR 1026.35: the last version is dated 2026-03-01. The earlier versions are 2025-01-10, 2021-02-17, 2018-02-13 and 2017-01-01.
- eCFR full text of 1026.35 as of 2026-12-09: equal to the pinned file, paragraph for paragraph (only the `hierarchy_metadata` attribute differs).
- eCFR full text of 1026.35 as of 2025-06-01: 110 paragraphs against 111. The one difference is that (b)(2)(i)(E), the PACE exemption, is absent.
- eCFR 12 CFR 1026.2(a)(6) as of 2026-12-09: fetched. Section 1026.35 is not in the list of sections that use the specific business day.
- eCFR Supplement I to part 1026 as of 2026-12-09, section 1026.35: fetched and read for 35(a), 35(b)(2)(v), 35(c)(2) to 35(c)(6).
- Two eCFR requests returned HTTP 503 (1026.35 as of 2020-06-01, and the first tries of two others). The 2020 version is not verified.
- Probes: `<audit work folder>/probe/hpml/probe1.py` and `<audit work folder>/probe/hpml/probe2.py`. Each probe case is the base case of `tests/test_hpml_evaluator.py:16-27` with the changes that the finding names.
- The pinned FHFA release was converted to text with the pandoc server and read: "the 2026 CLL value for one-unit properties will be $832,750, an increase of $26,250 from 2025". The pack values 832750 and 806500 agree.
- No file of the repository was changed. `git status` shows only changes that were there before the audit.

## Coverage table

| Paragraph of 12 CFR 1026.35 | Requirement, issue heading, out of scope, or GAP |
| --- | --- |
| (a)(1) definition of the loan type, "comparable transaction", "date the interest rate is set" | HPML-SCOPE, HPML-SPREAD; issue "HPML-SPREAD comparable transaction" |
| (a)(1)(i), (ii), (iii) spread thresholds and the Freddie Mac limit | HPML-SPREAD; issue "HPML-SPREAD baseline method" |
| (a)(2) average prime offer rate | HPML-SPREAD (reading: table date less than 7 days old) |
| (a)(3), (a)(4) insured credit union, insured depository institution | issue "HPML-ESCROW insured depository exemption" |
| (b)(1) escrow before consummation | HPML-ESCROW; contents: issue "HPML-ESCROW contents of the account" |
| (b)(2)(i)(A) to (E) transaction exemptions | HPML-ESCROW; text version: HPML-F05 |
| (b)(2)(ii) master policy insurance | issue "HPML-ESCROW contents of the account" |
| (b)(2)(iii)(A) to (D), (b)(2)(iv) small creditor exemption, rural and underserved | HPML-ESCROW (one fact); issue "HPML-ESCROW exemption conditions" |
| (b)(2)(v) commitment to a person that does not meet the conditions | HPML-ESCROW |
| (b)(2)(vi) insured depository exemption | issue "HPML-ESCROW insured depository exemption" |
| (b)(3) cancellation | out of scope |
| (c)(1)(i) to (vii) definitions | carried by case facts; issues "HPML-APPRAISAL elements of the appraisal" and "HPML-APPRAISAL exemption amounts and criteria" |
| (c)(2) introduction and (i) to (vi) | HPML-APPRAISAL and the three other appraisal rules; issue "HPML-APPRAISAL exemption amounts and criteria" (class 3) |
| (c)(2)(vii)(A) to (C) refinancing | HPML-APPRAISAL (first lien only); same issue (class 3) |
| (c)(2)(viii)(A), (B)(1) to (3) manufactured homes | HPML-APPRAISAL |
| (c)(3)(i) written appraisal | HPML-APPRAISAL; issue "HPML-APPRAISAL elements of the appraisal" |
| (c)(3)(ii) safe harbor | issue "HPML-APPRAISAL elements of the appraisal"; appendix N is out of scope |
| (c)(4)(i)(A), (B) two appraisals | HPML-APPRAISAL-SECOND |
| (c)(4)(ii) different appraisers | HPML-APPRAISAL-SECOND |
| (c)(4)(iii) each appraisal meets (c)(3)(i) | HPML-APPRAISAL-SECOND (in the text, no authority): HPML-F07 |
| (c)(4)(iv)(A) to (C) required analysis | HPML-APPRAISAL-SECOND (quote holds (A) only): HPML-F08 |
| (c)(4)(v) charge for only one | HPML-APPRAISAL-SECOND |
| (c)(4)(vi)(A) reasonable diligence, written source documents | GAP: HPML-F04 |
| (c)(4)(vi)(B) prior sale cannot be determined | HPML-APPRAISAL-SECOND |
| (c)(4)(vii)(A) to (H) exemptions | HPML-APPRAISAL-SECOND (eight named values) |
| (c)(5)(i) written statement; Regulation B alternative | HPML-APPRAISAL-DISCLOSURE |
| (c)(5)(ii) third business day | HPML-APPRAISAL-DISCLOSURE: HPML-F01; issue "HPML business day" (class 3) |
| (c)(6)(i) copy of each written appraisal | HPML-APPRAISAL-COPY: HPML-F02 |
| (c)(6)(ii)(A), (B) timing | HPML-APPRAISAL-COPY: HPML-F03; issue "HPML business day" |
| (c)(6)(iii) electronic copy | issue "HPML-APPRAISAL-COPY electronic copy" |
| (c)(6)(iv) no charge | HPML-APPRAISAL-COPY |
| (c)(7) relation to other rules | no duty |
| (d) evasion by an open-end plan | out of scope; issue "HPML open-end evasion" |

Sections that are not pinned in this pack and that the Scope needs:

- 12 CFR 1026.2(a)(6), business day. Fetched. The TRID pack pins it (`compliance_mcp/trid/pack/sources/12-cfr-1026-2.xml`).
- Supplement I, comments to 1026.35. Fetched. Comments 35(c)(6)(ii)-1 (HPML-F03), 35(c)(2)(ii)-3 (the threshold amounts), 35(c)(2)(iii)-1 (a mobile home does not include a manufactured home), 35(a)(1)-2 (the rate-set date is the last date the rate is set before consummation) and 35(c)(4)(vi)(A)-2 and -3 change how a fact must be recorded.
- Comment 35(c)(4)(i)-2 (the 90-day and 180-day count) agrees with the date arithmetic of `rules.py:178`. Its example (April 17 to October 15, 181 days) gives the same number.
- 12 CFR 1026.3(a) (business and agricultural credit is exempt) and 1026.2(a)(13) (consummation). From knowledge, not verified against text. The fact `consumer_purpose` carries the first one.
- Appendix O (written source documents). Not pinned, not in "Out of scope". See HPML-F04.

## Findings

### HPML-F01 The appraisal statement is "not satisfied" before the third business day has ended

- Severity / dimension / confidence: S1 (narrow) / B and C / confirmed.
- Regulation: 12 CFR 1026.35(c)(5)(ii), `12-cfr-1026-35.xml` line 106: "shall be delivered or placed in the mail no later than the third business day after the creditor receives the consumer's application".
- Repository: `specs/regimes/hpml.md:223` ("is recorded as not given"); `compliance_mcp/hpml/rules.py:281-282`.
- What is wrong: `appraisal_disclosure.provided: false` gives `not_satisfied` at once. The rule does not test whether the period has ended. HPML-APPRAISAL-COPY makes this test (`rules.py:348-353`). The disclosure rule does not. A file that is reviewed one day after the application is Non-Compliant, and the text permits two more business days.
- Evidence: base case with `application_date: "2026-06-29"`, `review_date: "2026-06-30"`, no `consummation_date`, `appraisal_disclosure: {"provided": false}`. Output: `HPML-APPRAISAL-DISCLOSURE -> not_satisfied | The written appraisal statement is recorded as not given (1026.35(c)(5)(i)).`, `compliance_result: Non-Compliant`.
- Fix: specification first. In HPML-APPRAISAL-DISCLOSURE, change `not_satisfied` to: the statement is recorded as not given and the period has ended. Add to `unable_to_determine`: the statement is recorded as not given and the case does not show that the period has ended. State how the case shows it (for example: `consummation_date` is recorded, or the business-day count from the start date to `review_date` is more than 3). Then `rules.py` (`_disclosure`), `input.schema.json` if a count to the review date is added, `tests/test_hpml_evaluator.py` (two new cases in `HPMLDisclosureTests`). The same start date rule applies to a later determination date.

### HPML-F02 The copy rule gives "does not apply" when the case records written appraisals

- Severity / dimension / confidence: S1 (rule outcome only; the compliance result is never Compliant in this case) / C / confirmed.
- Regulation: 12 CFR 1026.35(c)(6)(i), line 107: "a creditor shall provide to the consumer a copy of any written appraisal performed in connection with a higher-priced mortgage loan pursuant to paragraphs (c)(3) and (c)(4) of this section."
- Repository: `specs/regimes/hpml.md:254`; `compliance_mcp/hpml/rules.py:320-326`.
- What is wrong: `appraisal_copy.appraisal_performed: false` gives `does_not_apply`, unless `appraisal_requirements_met` is true. The code does not compare the fact with `second_appraisal.appraisals`. A case that records two written appraisals and also `appraisal_performed: false` is in conflict. The copy duty is then unknown, not absent.
- Evidence: base case with `appraisal_requirements_met: false`, `appraisal_copy: {"appraisal_performed": false}`, and `second_appraisal` with the flip facts and two appraisals that have `written: true`. Output: `HPML-APPRAISAL-COPY -> does_not_apply | No written appraisal was performed; HPML-APPRAISAL reports the missing appraisal.` (HPML-APPRAISAL and HPML-APPRAISAL-SECOND are `not_satisfied`, result Non-Compliant.)
- Fix: specification: `does_not_apply` only when the case records that no written appraisal was performed and no other fact records one. A recorded written appraisal together with `appraisal_performed: false` gives `unable_to_determine`. Then `rules.py` (`_copy`), one test in `HPMLCopyTests`.

### HPML-F03 The date of an appraisal copy is not defined; a mailing date can pass as a delivery date

- Severity / dimension / confidence: S2 / A / likely (the text is fetched, not pinned; the outcome depends on which date the institution records).
- Regulation: 12 CFR 1026.35(c)(6)(ii)(A), line 109: "No later than three business days prior to consummation of the loan". Supplement I, comment 35(c)(6)(ii)-1 (eCFR as of 2026-12-09, fetched): "'provide' means 'deliver.' Delivery occurs three business days after mailing or delivering the copies to the last-known address of the applicant, or when evidence indicates actual receipt by the applicant ... whichever is earlier." Comment 35(c)(6)(ii)-2: the consumer "may not waive the timing requirement".
- Repository: `specs/regimes/hpml.md:252` ("the date of the copy"); `compliance_mcp/hpml/pack/input.schema.json:279-286` (`date` has no description); `compliance_mcp/hpml/rules.py:356-363`; `tests/test_hpml_evaluator.py:283`.
- What is wrong: the specification and the schema do not say if the copy date is the mailing date or the delivery date. The disclosure rule correctly uses "delivery or mailing date", because (c)(5)(ii) says "delivered or placed in the mail". Paragraph (c)(6)(ii) does not say that. The blanket line "The official commentary ... The pack does not pin them" hides a definition that decides this rule. No issue entry records it.
- Evidence: base case with one copy `{"provided": true, "date": "2026-06-26", "business_days_before_consummation": 3, "consumer_charged": false}` and consummation on 2026-07-01. Output: `HPML-APPRAISAL-COPY -> satisfied`, result Compliant. If 2026-06-26 is a mailing date, the comment puts delivery on the consummation date.
- Fix: pin the comments to 1026.35 (a Supplement I extract) in `compliance_mcp/hpml/pack/sources/`, with `manifest.yaml` and `builders/sources.yaml`. Specification: add to HPML-APPRAISAL-COPY the reading that the date of a copy is the date of delivery; a mailed copy is delivered three business days after mailing, or on the date of actual receipt if that is earlier; no waiver exists. Add an authority with the quote of the comment. Schema: describe `copies[].date` and add a fact for the basis of the date (for example `delivery_basis: actual_receipt | mailed`). Code: a mailed copy needs the three days of delivery before the three days of the rule. Tests: one case for each basis. Catalog: the field wording of `appraisal_copy.copies.*`. Counsel must confirm that the comment also decides the copy of 1026.35(c)(2)(viii)(B).

### HPML-F04 The reasonable diligence rule of (c)(4)(vi)(A) has no requirement, no issue and no out-of-scope line

- Severity / dimension / confidence: S2 / A / likely.
- Regulation: 12 CFR 1026.35(c)(4)(vi)(A), line 94: "A creditor must obtain two written appraisals under paragraph (c)(4)(i) of this section unless the creditor can demonstrate by exercising reasonable diligence that the requirement to obtain two appraisals does not apply. A creditor acts with reasonable diligence if the creditor bases its determination on information contained in written source documents, such as the documents listed in appendix O to this part." Comment 35(c)(4)(vi)(A)-2 (fetched): oral statements of interested parties are not reasonable diligence.
- Repository: `specs/regimes/hpml.md:172-185` (only (vi)(B) is an authority, line 203-205); `compliance_mcp/hpml/rules.py:180-181` and `256-257`; `input.schema.json:146-187` (no fact for the source of the prior sale facts).
- What is wrong: the outcome `does_not_apply` ("the recorded dates and prices show that neither price condition is true") needs only four recorded values. The text puts the burden on the creditor: two appraisals are necessary unless written source documents show that they are not. The case cannot record that the dates and prices come from written source documents. Appendix O is not named anywhere.
- Evidence: comparison. The base case (seller acquisition 2020-03-02, no source fact) gives `HPML-APPRAISAL-SECOND -> does_not_apply | The recorded dates and prices meet neither price condition of 1026.35(c)(4)(i).`
- Fix: specification: add the authority 12 CFR 1026.35(c)(4)(vi)(A) with the first sentence as its quote. Add the fact "the prior sale date and price come from written source documents". `does_not_apply` by dates and prices only when the fact is true; when it is false or not recorded, the outcome is `unable_to_determine`, unless two appraisals that meet all conditions are recorded. If the owner does not want the fact, add an issue entry and an "Out of scope" line for (c)(4)(vi)(A) and appendix O. Then schema, `rules.py` (`_two_needed`), tests, and the catalog `action` of HPML-APPRAISAL-SECOND.

### HPML-F05 The evaluator applies the text of 2026 to each rate-set date from 2014-01-10

- Severity / dimension / confidence: S2 / A (currency, reverse direction) / confirmed for 2025-06-01; earlier versions not compared.
- Regulation: 12 CFR 1026.35(b)(2)(i)(E), line 19: "A PACE transaction, as defined in § 1026.43(b)(15)." The eCFR version of 2025-06-01 does not have this paragraph (fetched; it is the only difference). The versions API lists changes on 2018-02-13, 2021-02-17, 2025-01-10 and 2026-03-01.
- Repository: `specs/regimes/hpml.md:23` and `36-48` (HPML-RATE-WINDOW); `compliance_mcp/hpml/pack/thresholds.yaml:1-8`; `compliance_common/templates/catalog/hpml.yaml:7`; `sample_loan.json` (`hpml_case.rate_set_date: "2024-04-10"`).
- What is wrong: the pack says that it covers rate-set dates from 2014-01-10. It pins one text, issued 2026-10-07. Each decision record for an earlier loan shows this text as its authority. The note of `thresholds.yaml` makes "no claim about earlier legal history" only for dates before 2014-01-10. No requirement, issue or out-of-scope line says that the duty rules use the current text for all dates. The three spread thresholds did not change between 2025-06-01 and the pin. The exemptions did.
- Evidence: base case with `rate_set_date: "2024-06-03"`, a 2024 limit and source, `escrow_exemption: "pace"`, `escrow_established_before_consummation: false`. Output: `HPML-ESCROW -> does_not_apply | Escrow exempt: pace (1026.35(b)(2)(i)).`, result Compliant.
- Fix: owner decision between two options. (a) Add an issue entry and an "Out of scope" line: "The evaluator applies the text issued 2026-10-07 to each rate-set date. It does not hold earlier versions of the section." Add the same limit to the `scope_note`. (b) Start the window of HPML-RATE-WINDOW at the date of the pinned version (2026-03-01), and move the sample loan and the every-regime test loan to 2026 dates. Files: `specs/regimes/hpml.md`, `specs/regimes/issues/hpml.md`, `pack/thresholds.yaml` (under change control), the catalog entry of HPML-RATE-WINDOW, `sample_loan.json`.

### HPML-F06 Three authorities cite a parent paragraph and repeat the quote of sub-paragraph (i); the catalog cite of the disclosure rule repeats two citations

- Severity / dimension / confidence: S3 / B and D / confirmed.
- Regulation: lines 84, 105 and 107. The words "Except as provided in paragraphs (c)(2) and (c)(4)(vii) of this section, a creditor shall not extend ..." are paragraph (c)(4)(i), not (c)(4). The same is true for (c)(5)(i) and (c)(6)(i).
- Repository: `specs/regimes/hpml.md:209-211`, `242-244`, `272-274`; `compliance_common/templates/catalog/hpml.yaml:46`, `54`, `62`; `compliance_mcp/hpml/rules.py:198`, `260`, `274`, `283`, `319`, `369`; `prompts/hpml.md:68-69`.
- What is wrong: the issue "Citations in code-written wording with no authority" was closed by adding the authorities "12 CFR 1026.35(c)(4)", "(c)(5)" and "(c)(6)". Each quote starts with the heading of the parent and is the text of sub-paragraph (i). The requirement already has that sub-paragraph as an authority. The result in an examiner paragraph is "HPML-APPRAISAL-DISCLOSURE, 12 CFR 1026.35(c)(5)(i); 12 CFR 1026.35(c)(5)(i); 12 CFR 1026.35(c)(5)(ii); 12 CFR 1026.35(c)(5)(ii); 12 CFR 1026.35(c)(5)". The prompt contract tells the narrator "Do not cite a whole section, a parent paragraph", and the authorities of the record are parent paragraphs.
- Evidence: probe Q1 (`probe2.py`), the paragraph text above.
- Fix: specification: remove the three parent authorities. Join the two (c)(5)(i) quotes into one authority and the two (c)(5)(ii) quotes into one authority (the two sentences of each paragraph are adjacent in the text). Then `rules.py`: each message and each missing-fact reason cites the sub-paragraph that it uses ((c)(4)(i), (c)(5)(ii), (c)(6)(ii) and so on). Then export the authorities and change the catalog `cite` lines. Check: `scripts/check_regime_spec.py hpml`, `scripts/trace_spec.py hpml`, `python3 -m builders.build verify-prompts`.

### HPML-F07 Three rules use 1026.35(c)(2), and one uses (c)(4)(iii), with no authority for it

- Severity / dimension / confidence: S3 / B and D / confirmed.
- Regulation: line 56: "Unless otherwise specified, the requirements in paragraph (c)(3) through (6) of this section do not apply to the following types of transactions:". Line 88: "If two appraisals must be obtained under paragraph (c)(4)(i) of this section, each appraisal shall meet the requirements of paragraph (c)(3)(i) of this section."
- Repository: `specs/regimes/hpml.md:178`, `182`, `221`, `254`; `compliance_mcp/hpml/rules.py:245`, `263`, `273`, `315`.
- What is wrong: HPML-APPRAISAL-SECOND, HPML-APPRAISAL-DISCLOSURE and HPML-APPRAISAL-COPY give `does_not_apply` because of a (c)(2) exemption. Their messages say "A 1026.35(c)(2) exemption is recorded." Only HPML-APPRAISAL has (c)(2) as an authority. The message "must meet 1026.35(c)(4)(i) to (v)" covers (c)(4)(iii), and the specification tests that condition ("both ... meet 1026.35(c)(3)(i)"), but (c)(4)(iii) is not an authority.
- Evidence: the authority lists of the three requirements against the four message lines.
- Fix: specification: add the (c)(2) introduction (the quote above) to the three requirements, and (c)(4)(iii) to HPML-APPRAISAL-SECOND. Export. Change the three catalog `cite` lines. No code change is necessary for this finding alone.

### HPML-F08 The authority for the required analysis quotes one of three parts, and the fact is named for that part

- Severity / dimension / confidence: S3 / B and D / confirmed.
- Regulation: 12 CFR 1026.35(c)(4)(iv), lines 89-92: an analysis of "(A) The difference between the price ...; (B) Changes in market conditions ...; and (C) Any improvements made to the property".
- Repository: `specs/regimes/hpml.md:197-199` (the quote stops after (A)); `input.schema.json:212-215` (`price_analysis_included`); `rules.py:226-231`; `compliance_common/templates/catalog/hpml.yaml:123-127` (prints "price analysis included").
- What is wrong: an examiner who reads the authority and the field name sees a duty to analyse the price difference only. The text has three parts joined with "and".
- Fix: specification: extend the quote through (C). Schema: keep the field or rename it to `required_analysis_included`, and name the three parts in the description. If renamed: `rules.py`, the tests, and the every-regime test loan if it uses the field.

### HPML-F09 Three catalog requirement sentences state a rule that the text does not have

- Severity / dimension / confidence: S3 / D / confirmed (first item by probe).
- Regulation: (a)(1)(iii), line 8: "By 3.5 or more percentage points for loans secured by a subordinate lien." (c)(4)(i)(A) and (B), lines 85-86 (90 or fewer days and more than 10 percent; 91 to 180 days and more than 20 percent). (c)(3)(i), line 78: "prior to consummation ... performed by a certified or licensed appraiser".
- Repository: `compliance_common/templates/catalog/hpml.yaml:23`, `47`, `39`.
- What is wrong:
  - HPML-SPREAD: "A first-lien loan is higher-priced when the APR exceeds the APOR by the regulatory margin". The rule also decides subordinate liens. Probe P8 (subordinate lien, no APOR) prints this sentence as the Requirement of the finding.
  - HPML-APPRAISAL-SECOND: "A purchase of a recently resold home at a higher price needs two appraisals." A price that is 5 percent higher after 30 days does not need two. "Recently" and "higher price" are not terms of the text.
  - HPML-APPRAISAL: "a written appraisal with an interior visit". The sentence does not have "by a certified or licensed appraiser" and "before consummation".
- Fix: catalog only. For example: "A loan is higher-priced when the APR exceeds the APOR by the threshold for its lien and amount, or more"; "A loan to buy the principal dwelling needs two appraisals when the seller acquired the property 180 or fewer days before and the price rose by more than the limit of 1026.35(c)(4)(i)"; "A higher-priced mortgage loan needs, before consummation, a written appraisal by a certified or licensed appraiser who visited the interior, unless an exemption applies." Check: `tests/test_loan_officer_sheet.py`, `scripts/trace_spec.py hpml`.

### HPML-F10 The catalog uses "closing", "borrower", "higher-priced loan" and "commitment to sell" for terms that the text defines differently

- Severity / dimension / confidence: S3 / D / confirmed.
- Regulation: the section uses "consummation" (lines 12, 78, 109) and "consumer" (lines 74, 107). The defined term is "Higher-priced mortgage loan" (line 5). Line 37: "subject to a commitment to be acquired by a person that does not satisfy the conditions in paragraph (b)(2)(iii) or (vi)".
- Repository: `compliance_common/templates/catalog/hpml.yaml`:
  - line 34 "before closing"; line 97 "set up before closing"; lines 151-152 label "the closing date" and "the date the loan closed, or will not close" for `consummation_date`. The second half names a different fact (`appraisal_copy.not_consummated_determination_date`).
  - line 117 "whether the borrower got the value document".
  - lines 31, 39, 42, 107 "higher-priced loan".
  - lines 32, 101-102 "commitment to sell the loan". A commitment to a person that meets the conditions does not remove the exemption.
- What is wrong: two terms for one thing in the same finding paragraph (the Requirement says "consummation", the missing fact says "the closing date", probe Q3).
- Fix: catalog only: "consummation", "the consummation date", "consumer", "higher-priced mortgage loan", "commitment to a person that does not meet the exemption conditions". Give `appraisal_copy.not_consummated_determination_date` its own wording through the `appraisal_copy.*` entry.

### HPML-F11 Two findings name the wrong missing fact, or none

- Severity / dimension / confidence: S3 / D / confirmed.
- Regulation: (c)(6)(ii)(B), line 110: "no later than 30 days after the creditor determines that the loan will not be consummated".
- Repository: `compliance_mcp/hpml/rules.py:348-353`; `compliance_mcp/hpml/rules.py:213-215`; `compliance_common/templates/catalog/hpml.yaml:148-157`.
- What is wrong:
  - A copy that is recorded as not provided, for a loan that will not be consummated, inside the 30 days: the code records the missing fact `review_date`, also when the case has a review date. The finding says "missing: the review date". The record is not incomplete: the copy is not yet due.
  - HPML-APPRAISAL-SECOND records the missing fact `consummation_date`. The catalog gives this field to HPML-APPRAISAL-COPY only. The paragraph of HPML-APPRAISAL-SECOND then names no missing fact, and its Condition is the rule sentence.
  - The field `review_date` says "Loan operations must record ..." and its `who` is "closing staff".
- Evidence: probe P7: `review_date: "2026-06-10"`, determination 2026-06-01, copy `provided: false`. Output: `unable_to_determine`, `missing: [('review_date', 'needed to test the copy of each appraisal (1026.35(c)(6))')]`, paragraph "... missing: the review date". Probe Q3: flip case with two appraisals and no `consummation_date`: the HPML-APPRAISAL-SECOND paragraph has no "missing:" part.
- Fix: `rules.py`: when the review date is recorded and the 30 days have not ended, give `unable_to_determine` with a message that says so and no missing fact (the specification must name this case under HPML-APPRAISAL-COPY first). Catalog: let `consummation_date` and `review_date` resolve to both rules (pattern `HPML-APPRAISAL-*` if the catalog format permits it), and make the `why` agree with the `who`.

### HPML-F12 The scope note names limits outside the section and omits the limits inside it

- Severity / dimension / confidence: S3 / D / confirmed.
- Regulation: not a text conflict. The limits are those that the specification and its issue file record.
- Repository: `compliance_mcp/hpml/regime.yaml:5`; printed in each code-written examiner statement by `compliance_common/narrative.py:47`.
- What is wrong: the note says: "This review does not decide ability-to-repay, disclosures other than the appraisal statement, or HOEPA high-cost status." The real limits of the evaluator are these: it does not calculate the APR or look up the APOR; it does not test that the APOR is for a comparable transaction; it accepts a named exemption without its criteria; it accepts the business-day counts of the case; it does not test the contents of the escrow account or of the appraisal. An examiner who reads "Compliant" with this note cannot see them. "HOEPA" is not a term of the specification, which says "high-cost mortgage".
- Fix: `regime.yaml` `scope_note`, for example: "The APR, the APOR, each exemption and each business-day count are facts of the case; the review does not verify them. It does not decide ability to repay, high-cost mortgage status or other disclosures." Check: `tests/test_regime_registry.py` and the narrative tests that read the note.

### HPML-F13 A supplied conforming limit below the pinned baseline moves the loan to the 2.5 threshold

- Severity / dimension / confidence: S4 / C / confirmed.
- Regulation: (a)(1)(i) and (ii), lines 6-7. Pinned FHFA release: in high-cost areas "the applicable loan limit will be higher than the baseline loan limit".
- Repository: `compliance_mcp/hpml/rules.py:68-79`; `compliance_mcp/hpml/pack/conforming_limits.yaml:3`.
- What is wrong: the pack says that no limit is lower than the baseline. Above the baseline the code accepts each supplied limit with a source that is not empty.
- Evidence: `principal_obligation: 900000`, `applicable_conforming_limit: 300000`, `conforming_limit_source: "x"`, `apr: 7.75`. Output: `HPML-SPREAD -> does_not_apply | APR minus APOR is 2.00 points; first lien above the Freddie Mac limit threshold is 2.5 or more.`, Not HPML.
- Fix: specification reading under HPML-SPREAD: a supplied limit that is lower than the pinned baseline of the year cannot be used; the outcome is `unable_to_determine`. Then `_limit` and one test.

### HPML-F14 Test gaps

- Severity / dimension / confidence: S4 / E / confirmed by reading and by probes (all probe results agree with the text).
- No test expects an answer that the pinned text contradicts.
- Boundaries and branches with no test:
  - principal obligation equal to a supplied limit above the baseline (probe: 1.5 threshold, correct);
  - a year with no pinned baseline (2024 or 2027), and the 2025 baseline 806500 and 806501;
  - the window boundary 2014-01-09 and 2014-01-10;
  - a subordinate lien above the baseline with no limit (correct: no limit is necessary);
  - `appraisal_exemption_documented: false` with a named exemption;
  - the exemptions `small_credit_amount` and `mobile_home_boat_trailer`, and seven of the eight (c)(4)(vii) values;
  - a seller acquisition date after the agreement date;
  - `prior_sale_undeterminable_after_diligence: true` with two good appraisals;
  - a disclosure on the application date, and a disclosure after the application and before a later determination date;
  - a commitment to a non-exempt acquirer with an established account.
- The numbers 90, 180, 10 percent, 20 percent, 3 business days, 30 days and 7 days are constants of `rules.py` (lines 27, 89, 305, 350, 362, 365). Only the three spreads have a test against the pinned text (`test_spread_thresholds_match_the_pinned_regulation_text`).
- Fix: add the cases to `tests/test_hpml_evaluator.py`.

### HPML-F15 Pack and document notes

- Severity / dimension / confidence: S4 / A and C / confirmed unless marked.
- `compliance_mcp/hpml/pack/APOR.md:70-72` says that the sample loan uses the APOR 7.02 and that the number is invented. `sample_loan.json` now has 6.86 with the rate-spread API as its source. Line 45 quotes (a)(2) with words that the pinned text does not have ("publishes tables of average prime offer rates").
- `pack/manifest.yaml:21-27`: the FHFA source has no `issue_date`. The pinned page is dated November 25, 2025.
- `conforming_limits.yaml` has 2025 and 2026 only. FHFA announces the next year in late November (from knowledge, not verified). For a 2027 rate-set date the evaluator asks for a supplied limit (probe Q7), so no wrong answer follows.
- `input.schema.json:44-48` `units` is not read by the evaluator. `amortization_type` and `apor_term_years` are read by the intake only.
- `input.schema.json:19-23`: the description of `rate_set_date` does not say "the last date the rate is set before consummation" (comment 35(a)(1)-2, fetched).
- `input.schema.json:112-114`: `escrow_established_before_consummation` has no description. The meaning is only in the issue file.
- `pack/thresholds.yaml:12` `operator: gte` is not read. The code has `>=` at `rules.py:449`.
- When the calendar days alone decide the result, the code still asks for the business-day count: a disclosure 2 calendar days after the application with no count gives `unable_to_determine` (probe P4b); a copy 2 calendar days before consummation with no count gives `unable_to_determine`, where `not_satisfied` is certain (probe P5b).

## Known issues review

- HPML-SPREAD comparable transaction | class 1 | The text gives no selection method (comment 35(a)(1)-1 points to the Bureau table), so a reviewer must confirm the product; a check of `apor_reference.product` against `amortization_type` and `apor_term_years` is a possible improvement.
- HPML-SPREAD baseline method | class 2 | The pinned FHFA release holds the words ("the 2026 CLL value for one-unit properties will be $832,750, an increase of $26,250 from 2025"; in high-cost areas "the applicable loan limit will be higher than the baseline loan limit"), so add it as a reference authority of HPML-SPREAD; the statement about multi-unit limits is not in the pinned text.
- HPML-ESCROW exemption conditions | class 1 | The four conditions are facts of the creditor for a calendar year, and the asset threshold is in a comment that changes each year; the institution must decide them, and one documented fact is a fair record.
- HPML-ESCROW insured depository exemption | class 2 | Paragraph (b)(2)(vi) applies only to "a creditor that is an insured depository institution or insured credit union" ((a)(3) and (a)(4)); an agricultural credit association is neither (from knowledge), so move the entry to "Out of scope" with this reason, and keep (vi) in the description of the commitment fact, because (b)(2)(v) names it for the acquirer.
- HPML-ESCROW contents of the account | class 2 | The text answers it ((b)(1) and (b)(2)(ii)); put the meaning in the schema description of `escrow_established_before_consummation` and in the catalog (property taxes and the mortgage-related insurance that the creditor requires, less master policy insurance).
- HPML-APPRAISAL elements of the appraisal | class 1 | One fact is a fair record; the safe harbor is optional (comment 35(c)(3)(ii)-1, fetched: a creditor outside it "does not necessarily violate" (c)(3)(i)).
- HPML-APPRAISAL exemption amounts and criteria | class 3 | Probe P2: `appraisal_exemption: "small_credit_amount"` with `principal_obligation: 400000` and `appraisal_requirements_met: false` gives four `does_not_apply` and Compliant, and the 2026 threshold is 34,200 (comment 35(c)(2)(ii)-3, fetched; it changes each January 1); probe P3: `refinance` with no criteria gives the same, and the three criteria (A) to (C) are in the pinned text; comment 35(c)(2)(iii)-1 says that a mobile home does not include a manufactured home.
- HPML business day | class 3 | The answer is the general definition of 12 CFR 1026.2(a)(6) ("a day on which the creditor's offices are open to the public for carrying on substantially all of its business functions"), because 1026.35 is not in the list for the specific definition (fetched; pinned in the TRID pack); the TRID evaluator already counts these days with `compliance_common/calendar.py`, and here probe P4 shows `satisfied` for a statement 30 calendar days after the application with `business_days: 3`.
- HPML-APPRAISAL-COPY electronic copy | class 1 | It stays a cross-regime pointer, but `specs/regimes/esign.md` does not name appraisal copies, and comment 35(c)(6)(ii)-1 ties electronic receipt to E-Sign consent, so decide it together with HPML-F03.
- HPML open-end evasion | class 1 | A case does not show intent; the "Out of scope" line is correct.
- HPML loan origination pointers | class 2 | The sibling repository `reg-driven-los-poc` uses AR-05 for the higher-priced status (its test results say "AR-05 says not HPML"), so HPML-SPREAD can get that pointer; DL-15, DL-16 and DL-17 were not checked.

Two applied entries need a note. "HPML-SPREAD APOR table date": the 7 days are a recorded reading inside a rule with mark V; that is acceptable as written. "Citations in code-written wording with no authority": its decision produced the parent authorities of HPML-F06.

## Narrative facts

1. Rule messages. `rules.py` has 27 different message strings. 5 of them carry a fact of the case (HPML-SCOPE false field, HPML-SPREAD figures, the escrow exemption value, two exemption names). 22 are fixed sentences. The evaluator can give a finding outcome (`not_satisfied` or `unable_to_determine`) by 17 message paths. None of the 17 carries a date, a count or the condition that failed. 10 of the 17 are the one sentence that restates the rule for each outcome of that rule: HPML-ESCROW (`rules.py:133`), HPML-APPRAISAL (`:149`), HPML-APPRAISAL-SECOND (`:263`), HPML-APPRAISAL-DISCLOSURE (`:274`) and HPML-APPRAISAL-COPY (`:369`), two finding outcomes each. Example (probe Q1, statement on the fourth business day): "Requirement: ... The written appraisal statement is due by the third business day after the application. Condition: The written appraisal statement is due by the third business day (1026.35(c)(5))." The same is true for a second appraisal by the same appraiser (probe Q2): the Condition does not say which of the five conditions failed.
2. Longest `cite` lists in the catalog: HPML-APPRAISAL-SECOND, 7 citations; HPML-APPRAISAL-DISCLOSURE, 5 citations (3 different); HPML-APPRAISAL, 5 citations. HPML-F06 and HPML-F07 change these lists.
3. Long requirement sentences: none. The longest is HPML-SPREAD with 23 words. The requirement sentences are short and loose, not long (HPML-F09).
4. Other wording facts: messages print enum values ("Escrow exempt: bridge_loan_12_months_or_less", "A 1026.35(c)(2) exemption is recorded: manufactured_home_without_land"). "Escrow exempt: ..." (`rules.py:123`) states a conclusion; the appraisal rules say "is recorded". The paragraphs in the probes have 66 to 105 words against the limit of 115.

## Proposed plan steps

1. Pin the texts that the fixes need. Findings: HPML-F03, issues "HPML business day" and "HPML-APPRAISAL exemption amounts and criteria". Files: `compliance_mcp/hpml/pack/sources/` (Supplement I comments to 1026.35; 12 CFR 1026.2), `compliance_mcp/hpml/pack/manifest.yaml`, `builders/sources.yaml`. Change control applies. Check: `scripts/check_regime_spec.py hpml`, `HPMLContractTests.test_pack_sources_and_contracts_validate`.
2. Specification revision 3, part 1: outcomes. Findings: HPML-F01, HPML-F02, HPML-F11 (copy not yet due), HPML-F13. Files: `specs/regimes/hpml.md`, `specs/regimes/issues/hpml.md`. Check: `scripts/check_regime_spec.py hpml`.
3. Specification revision 3, part 2: new readings and facts. Findings: HPML-F03, HPML-F04, HPML-F05 (the owner chooses option a or b first). Files: `specs/regimes/hpml.md`, `specs/regimes/issues/hpml.md`. Check: `scripts/check_regime_spec.py hpml`.
4. Specification revision 3, part 3: authorities. Findings: HPML-F06, HPML-F07, HPML-F08, issue "HPML-SPREAD baseline method". Files: `specs/regimes/hpml.md`, `compliance_mcp/hpml/pack/authorities.yaml` (by `--export`), the `cite` lines of `compliance_common/templates/catalog/hpml.yaml`, the citations in the messages of `compliance_mcp/hpml/rules.py`. Check: `scripts/check_regime_spec.py --current hpml`, `scripts/trace_spec.py hpml`, `python3 -m builders.build verify-prompts`.
5. Specification: the two class 3 issues. Add the threshold amounts of comment 35(c)(2)(ii)-3 as a pack value by year, the three refinancing criteria as facts, and the business-day reading. Files: `specs/regimes/hpml.md`, `specs/regimes/issues/hpml.md`, a new pack value file with its manifest entry. Check: `scripts/check_regime_spec.py hpml`.
6. Evaluator: the disclosure and copy outcomes. Findings: HPML-F01, HPML-F02, HPML-F11. Files: `compliance_mcp/hpml/rules.py`, `compliance_mcp/hpml/pack/input.schema.json`, `tests/test_hpml_evaluator.py`. Check: `tests.test_hpml_evaluator.HPMLDisclosureTests`, `HPMLCopyTests`, `scripts/trace_spec.py hpml`.
7. Evaluator: the copy date basis and the source of the prior sale facts. Findings: HPML-F03, HPML-F04. Files: `rules.py`, `input.schema.json`, `tests/test_hpml_evaluator.py`, the every-regime test loan. Check: `HPMLCopyTests`, `HPMLSecondAppraisalTests`.
8. Evaluator: the exemption criteria. Issue "HPML-APPRAISAL exemption amounts and criteria". `small_credit_amount` counts only when the amount is not more than the threshold of the consummation year; `refinance` counts only when the three criteria are recorded as met; an unrecorded criterion gives `unable_to_determine`. Files: `rules.py` (`_exemption`), `input.schema.json`, tests. Check: `HPMLObligationTests.test_exemption_conditions` and new cases.
9. Evaluator: business days. Issue "HPML business day". Count the days with `compliance_common/calendar.py` and the open days of the creditor, as the TRID evaluator does, or keep the supplied count and refuse a count that the calendar days cannot hold. Files: `rules.py`, `input.schema.json`, pack values, tests. Check: `HPMLDisclosureTests`, `HPMLCopyTests`.
10. Evaluator: limit check and fact-specific messages. Findings: HPML-F13, narrative fact 1. Each finding message says what the record showed (the count, the date, the failed condition). Files: `rules.py`, tests that read messages. Check: `tests.test_hpml_evaluator`, `tests/test_loan_officer_sheet.py`.
11. Tests for the gaps. Finding: HPML-F14. File: `tests/test_hpml_evaluator.py`. Check: `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_hpml_evaluator`.
12. Catalog wording. Findings: HPML-F09, HPML-F10, HPML-F11 (field entries). File: `compliance_common/templates/catalog/hpml.yaml`. Check: `scripts/trace_spec.py hpml`, `tests/test_loan_officer_sheet.py`.
13. Scope note and schema descriptions. Findings: HPML-F12, HPML-F15, issue "HPML-ESCROW contents of the account". Files: `compliance_mcp/hpml/regime.yaml`, `input.schema.json` (descriptions only), `compliance_mcp/hpml/pack/APOR.md`, `manifest.yaml` (`issue_date` of the FHFA source). Check: `tests/test_regime_registry.py`, `HPMLContractTests`.
14. Issue file: close the class 2 entries. Issues "HPML-ESCROW insured depository exemption" (to "Out of scope"), "HPML-SPREAD baseline method", "HPML-ESCROW contents of the account", "HPML loan origination pointers" (add `los` for AR-05 after a check of the sibling repository). Files: `specs/regimes/issues/hpml.md`, `specs/regimes/hpml.md`, `specs/regimes/README.md` (the count of deferred issues), `docs/suite.md`. Check: `scripts/check_regime_spec.py hpml`, `python3 scripts/check_context.py`.
15. Prompt. No change to the body is necessary. After step 4, run `python3 -m builders.build verify-prompts` to prove that the prompt and the new authorities agree.
