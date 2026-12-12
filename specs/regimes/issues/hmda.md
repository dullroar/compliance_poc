---
gist: "Read me when: you change the HMDA evaluator to follow its specification, or you review the gaps and open questions of the HMDA regime."
---

# HMDA regime specification issues

An entry with the status `open` is a change that the code step must make. An entry with the status `deferred` is a duty or a question that this plan does not add to the evaluator.

## HMDA register requirements

Kind: gap
Status: applied

- Text: 12 CFR 1003.4(a) lists the items of the loan/application register.
- Code: one rule for each item that fails, and one roll-up rule. Their rule IDs have the prefix `HMDA-LAR-`.
- Specification: `HMDA-LAR-ITEMS`, `HMDA-LAR-01` to `HMDA-LAR-38` and `HMDA-LAR-DENIAL-REASON-LIMIT`. Each entry below says where the code differs.

## HMDA catalog citations and exclusion entries

Kind: error
Status: applied

- Text: see each requirement.
- Code: the catalog entries cite fewer or wider paragraphs than the requirements. One entry, `HMDA-EXCL-*`, serves several exclusions.
- Specification: each exclusion has its own requirement, so it needs its own catalog entry. Each catalog `cite` is the citations of its requirement, joined with "; ".

## HMDA-INSTITUTION criteria not tested

Kind: gap
Status: deferred

- Text: 1003.2(g) sets tests for assets, offices, loan counts and federal relation. The asset threshold is published each year and is not in the pinned files.
- Code: the case supplies one fact, `financial_institution`.
- Specification: as the code. A reviewer must confirm the fact. The case cannot record that the fact is unknown.
- Audit answer (class 2): for a nondepository institution, 1003.2(g)(2) needs no asset threshold. The tests are a home or branch office in an MSA on the preceding December 31 and the two-year loan counts. The pinned text states these tests. Whether an ACA is a "for-profit mortgage-lending institution" stays a question for counsel. For a depository institution, comment 2(g)-2 of Supplement I sets the asset threshold of each year.
- Counsel confirms this answer. This plan adds no test of these criteria.

## HMDA exclusions that are purchases

Kind: error
Status: applied

- Text: 1003.3(c)(4), (5), (6) and (8) exclude a purchase. 1003.3(c)(1) excludes a loan that the institution originated or purchased.
- Code: each recorded flag excludes the transaction, for each action.
- Specification: the flag of a purchase exclusion excludes only a purchase. The fiduciary flag excludes only an origination or a purchase. For another action, the rule gives `does_not_apply` and the review continues. A test that gives one of these flags with another action must expect the new outcome.
- Change (HMDA-F15): the fiduciary sentence of this entry changes. For the fiduciary flag with an action other than an origination or a purchase, the rule gives `review_required`, not `does_not_apply`. See the entry "HMDA-EXCL-FIDUCIARY-CAPACITY and applications". The sentences on purchase exclusions stay.

## HMDA-EXCL-FIDUCIARY-CAPACITY and applications

Kind: unclear
Status: open

- Question: does the fiduciary exclusion of 1003.3(c)(1) reach an application that the institution took as a fiduciary?
- Text: 1003.3(c)(1) excludes a loan "originated or purchased by a financial institution acting in a fiduciary capacity". 1003.2(b)(1) defines an application as a request for a covered loan, and 1003.2(e) says that a covered loan is not an excluded transaction.
- Reading 1 (structural): a request for a loan that is excluded is not a request for a covered loan. It is not an application, so it is excluded. Comment 3(c)(11)-1 reads a loan exclusion to hold applications. The evaluator already applies 1003.3(c)(2), (c)(3) and (c)(9) to applications in this way.
- Reading 2 (textual): the words "originated or purchased" limit the exclusion. Paragraph 1003.3(c)(7) names an application where it means one. So a denied application that the institution took as a fiduciary stays covered.
- Code: the exclusion gives `does_not_apply` for an application, so the transaction is Covered. The audit probe: `fiduciary_capacity=true` with the action `denied` gives Covered and Compliant.
- Specification: the sources do not settle the question. With the fiduciary capacity recorded, an origination or a purchase gives `applies` (Not Covered). Each other action gives `review_required` for HMDA-EXCL-FIDUCIARY-CAPACITY: Potentially Covered, status Review Required, result Potential Issue. The register checks run. The message names both readings. This changes the fiduciary sentence of the applied entry "HMDA exclusions that are purchases" from `does_not_apply` to `review_required`.
- Decision: decided by the plan author for the owner on 2026-12-11; counsel must confirm. Counsel decides between the two readings. Confidence: medium.
- Basis:
  - https://www.ecfr.gov/api/versioner/v1/full/2026-10-07/title-12.xml?part=1003&section=1003.2 - 1003.2(b)(1) and (e): "Application means an oral or written request for a covered loan", and a covered loan is one "that is not an excluded transaction under" 1003.3(c).
  - https://www.ecfr.gov/api/versioner/v1/full/2026-10-07/title-12.xml?part=1003&appendix=Supplement%20I%20to%20Part%201003 - comment 3(c)(1)-1 does not speak of applications. Comment 3(c)(11)-1: "closed-end mortgage loans that the bank originated or purchased, or for which it received applications, during 2018 are excluded transactions".
  - https://www.federalreserve.gov/supervisionreg/caletters/CA%2024-3%20attachment.pdf - FFIEC, "A Guide to HMDA Reporting: Getting It Right!", 2024 edition: "Regulation C does not apply to transactions that are specifically excluded from coverage. 12 CFR 1003.3(c). Therefore, an excluded transaction is not a covered loan."
  - https://files-prod.consumerfinance.gov/f/documents/cfpb_hmda-transactional-coverage_2023.pdf - CFPB chart, version 5.0: "a transaction is reportable only if it is an Application for, an origination of, or a purchase of a Covered Loan". Its step 4 asks the fiduciary question of each transaction.

## HMDA-EXCL-NY-SUPPLEMENTAL-CONSOLIDATION same year

Kind: error
Status: applied

- Text: the transaction is excluded only if the final action on the consolidation is in the same calendar year as the final action on the new funds (1003.3(c)(13)).
- Code: the flag `exclusions.ny_supplemental_consolidation` is enough.
- Specification: the code step adds the fact `exclusions.ny_consolidation_same_year`. Not recorded gives `unable_to_determine`. The old outcome of a test that gives only the flag was wrong.

## HMDA-COVERAGE business purpose with a home loan purpose

Kind: error
Status: applied

- Text: the business-purpose exclusion does not apply to a home improvement loan, a home purchase loan or a refinancing (1003.3(c)(10)).
- Code: a business purpose that is not decided gives `review_required`, and one that is not recorded gives `unable_to_determine`, also for these loan purposes.
- Specification: for these loan purposes the business purpose does not change coverage. The old outcome of a test that expects "Potentially Covered" for such a loan was wrong. The register item for the business purpose still needs the fact.

## HMDA loan purpose in part

Kind: unclear
Status: deferred

- Text: a home improvement loan and a home purchase loan are loans for that purpose "in whole or in part" (1003.2(i) and (j)).
- Code: the case has one `loan_purpose`.
- Specification: as the code. A reviewer must confirm that a loan with the purpose `other` has no home purchase or home improvement part.
- Audit answer (class 2): 1003.2(i) and (j) say "in whole or in part". A later step writes this in the schema description and the catalog text of `loan_purpose`. A mixed loan that is recorded as `other` with a business purpose is excluded by HMDA-EXCL-BUSINESS, so the recorder must choose the purpose with care.
- Counsel confirms this answer.

## HMDA-EXCL-TEMPORARY-FINANCING and unimproved land not defined

Kind: gap
Status: deferred

- Text: 1003.3(c)(2) and (3) name unimproved land and temporary financing. The pinned files do not define them.
- Code: the case supplies a flag for each.
- Specification: as the code. The case records the judgment.
- Audit answer (class 2): comments 3(c)(2)-1, 3(c)(3)-1 and 3(c)(3)-2 of Supplement I define unimproved land and temporary financing. A construction loan that converts to permanent financing is not temporary financing. Supplement I is now a pinned source. Specification revision 3 quotes these comments in HMDA-EXCL-UNIMPROVED-LAND and HMDA-EXCL-TEMPORARY-FINANCING.
- Counsel confirms this answer.

## HMDA-EXCL-VOLUME voluntary reporting

Kind: gap
Status: deferred

- Text: an institution can report a loan that the volume exclusion removes, if it does so for all such loans of the year (1003.3(c)(11) and (12)).
- Code: no rule and no fact.
- Specification: the loan is excluded. The review does not test voluntary data.
- Audit answer (class 1): the question depends on a choice of the institution. It stays open.

## HMDA-ACTION date order

Kind: unclear
Status: deferred

- Text: the pinned text asks for the application date and the action date (1003.4(a)(1)(ii) and (a)(8)(ii)). It does not state that one date must come before the other.
- Code: an action date before the application date gives `not_satisfied`.
- Specification: as the code. An action on an application cannot be before the institution has the application, so one of the dates is wrong.
- Audit answer (class 1): the question stays open. The requirement says that the rule is a consistency check that the specification derives. It is not a duty of the pinned text.
- Change (s05-citations): HMDA-ACTION now states that its date order is a consistency check that the specification derives.

## HMDA preapproval requests

Kind: gap
Status: decided

- Text: data on a preapproval request are collected only if it is denied, approved but not accepted, or results in a home purchase loan (1003.4(a)). A preapproval program does not include an open-end line, a reverse mortgage or a multifamily dwelling (1003.2(b)(2)).
- Code: no rule tests these limits.
- Specification: HMDA-LAR-04 states them. "Requested" is not valid for an open-end line of credit, a reverse mortgage, a multifamily dwelling, a purchased loan, or a denied, withdrawn or closed-for-incompleteness application (1003.2(b)(2), the second sentence of 1003.4(a), comment 4(a)(4)-2). A fact that decides the case and is not recorded leaves the item open.
- Audit answer (class 3): the text is pinned and clear, and comment 4(a)(4)-2 of Supplement I lists the same cases. The code gives item 4 `satisfied` for "requested" with an open-end line, a reverse mortgage, a multifamily dwelling, a purchased loan, a denied application and a withdrawn application. That answer is wrong. Step `s04-item-validity` writes the limits in the specification, and step `e05-preapproval` builds them.
- Note: the preapproval actions are `preapproval_denied` and `preapproval_approved_not_accepted`. A request that is withdrawn is not collected (1003.4(a), second sentence), so a request that was withdrawn or closed for incompleteness is not a preapproval request that the register holds. Counsel confirms this reading.

## HMDA-RATE-SPREAD preapproval approved but not accepted

Kind: error
Status: applied

- Text: the item applies to applications that are approved but not accepted (1003.4(a)(12)(i)). A preapproval request under a program is an application (1003.2(b)(2)).
- Code: the action `preapproval_approved_not_accepted` is outside the rate spread actions, so a reported spread gives `not_satisfied`.
- Specification: the item exists for this action.

## HMDA-RATE-SPREAD comparison precision

Kind: error
Status: applied

- Text: the item is the difference between the APR and the APOR (1003.4(a)(12)(i)). The pinned text gives no rounding rule.
- Code: it rounds both values to three decimal places before it compares them.
- Specification: the values must be equal. The code step removes the rounding.

## HMDA-RATE-SPREAD applicability facts not recorded

Kind: unclear
Status: decided

- Text: the item is for loans that are subject to Regulation Z, other than assumptions and reverse mortgages (1003.4(a)(12)(i)). Items 22 and 36 depend on the same facts (1003.4(a)(22), (a)(36)).
- Code: if `subject_to_reg_z`, `assumption` or `reverse_mortgage` is not recorded, it assumes that the item exists. Item 36 reads a `reverse_mortgage` fact that is not recorded as "not a reverse mortgage".
- Specification: HMDA-RATE-SPREAD, HMDA-LAR-22 and HMDA-LAR-36 leave the item open when a fact that decides it is not recorded. The field is in `missing_facts`. A primarily business purpose with `subject_to_reg_z` true is a conflict (comment 3(c)(10)-2): the item is open for review, and the rate spread is not `satisfied`. This follows HMDA-LAR-38, which already leaves the item open.
- Audit answer (class 3): the answer of the code is wrong. A fact that is not recorded gives `satisfied`, against the rule that absence is never compliance. Comments 3(c)(10)-2 and 4(a)(22)-1 say that a business-purpose loan is not subject to Regulation Z. Step `s04-item-validity` writes that a fact that is not recorded leaves the item open, together with HMDA-F04. Step `e04-applicability-facts` builds it.
- Note: the conflict is `unable_to_determine` and not `not_satisfied`, because the case holds two facts that disagree and the evaluator cannot tell which one is wrong. Counsel confirms this reading.

## HMDA-LAR-01 check digit and NULI

Kind: error
Status: decided

- Text: the ULI "Ends with a two-character check digit, as prescribed in appendix C" (1003.4(a)(1)(i)(C)). A NULI is allowed only "for a partially exempt transaction under § 1003.3(d)" (1003.4(a)(1)(i)).
- Code: it applies only the validation procedure of appendix C, so a ULI whose last two characters are letters can pass. With no valid partial exemption, a NULI and no ULI leaves item 1 open.
- Specification: HMDA-LAR-01 states that the check digit is two numerals. A NULI without a valid partial exemption is not valid (`not_satisfied`). Findings HMDA-F03 and HMDA-F17 (probe3 C). Step `e01-item-one` builds it.

## HMDA-RATE-SPREAD with a valid partial exemption and a wrong rate spread

Kind: unclear
Status: decided

- Text: the rate spread is an optional datum (1003.3(d)(1)(iii)). A partially exempt transaction need not report it (1003.3(d)(2) and (3)). The text does not say what a reported value that is wrong means.
- Code: HMDA-RATE-SPREAD is `not_satisfied` for a wrong reported value, and item 12 shows `exempt`.
- Specification: with a valid partial exemption and a wrong reported rate spread, HMDA-RATE-SPREAD is `not_satisfied` and item 12 has the same result (`not_satisfied`). With no reported rate spread, HMDA-RATE-SPREAD is `does_not_apply` and item 12 is `exempt`. This is the more restrictive reading: the institution chose to report the value (1003.3(d)(4)), and a value that it reports must be correct. The text does not say so. Probe3 B of HMDA-F17. Step `e07-small-differences` builds it. Counsel confirms this reading.

## HMDA-LAR-31 total units of a multifamily dwelling

Kind: gap
Status: decided

- Text: a multifamily dwelling "contains five or more individual dwelling units" (1003.2(n)).
- Code: with `is_multifamily` true and a total of 1 unit, item 31 is `satisfied`.
- Specification: when the case records a multifamily dwelling, a total below 5 is not valid (`not_satisfied`). Finding HMDA-F16. Step `e07-small-differences` builds it.
- Code (evaluator 0.3.7): item 31 gives `not_satisfied` for a multifamily dwelling with fewer than 5 units. The numbers of `lar.py` (ULI length, NULI length, age, percentage bound, multifamily minimum) are now in `limits` of `pack/lar_items.yaml`. The manifest and pack files have the type `regulatory`.

## HMDA-PARTIAL-EXEMPTION CRA rating and credit unions

Kind: error
Status: applied

- Text: the CRA rating condition applies to an insured depository institution (1003.3(d)(6)).
- Code: a poor rating removes the exemption of an insured credit union also.
- Specification: the condition does not apply to an insured credit union.

## HMDA-PARTIAL-EXEMPTION facts not recorded

Kind: error
Status: applied

- Text: see 1003.3(d)(2), (3) and (6).
- Code: if the CRA rating is not recorded, the exemption is valid. If the institution type is not recorded, the outcome is `not_satisfied`.
- Specification: both give `unable_to_determine`. The CRA rating counts only for an insured depository institution. A test that expects a valid exemption for such an institution must record the rating.

## HMDA partial exemption voluntary optional data

Kind: gap
Status: deferred

- Text: an exempt institution that reports part of some optional data must report all of that data (1003.3(d)(4)(i) and (ii)).
- Code: no rule.
- Specification: not decided.
- Audit answer (class 2): 1003.3(d)(4)(i) and (ii) are clear. An ACA cannot use the partial exemption, so the rule has low value for this review. It stays out of the evaluator.
- Counsel confirms this answer.

## HMDA partial exemption loan counts

Kind: unclear
Status: deferred

- Text: the counts of the partial exemption and of the volume exclusion leave out excluded transactions (1003.3(d)(2) and (3), 1003.2(g)).
- Code: the case supplies one set of counts, and each test uses it.
- Specification: as the code. The counts of the case must leave out excluded transactions.
- Audit answer (class 2): the words "not excluded from this part pursuant to" are in 1003.2(g) and in 1003.3(d)(2) and (3). They are not in 1003.3(c)(11) and (12), so this entry is wrong to give them to the volume exclusion. A later step writes the definition of each count in the schema description. For an ACA, agricultural-purpose loans are outside the counts of (g) and (d).
- Counsel confirms this answer.

## HMDA quarterly recording

Kind: gap
Status: deferred

- Text: the institution records the data on the register within 30 calendar days after the end of the calendar quarter of the final action (1003.4(f)).
- Code: no rule and no fact.
- Specification: not decided.
- Audit answer (class 2): 1003.4(f) sets 30 calendar days after the end of the calendar quarter of the final action. A rule needs one new fact, the date of the register entry. The `scope_note` names this check as not made. If the check stays out, a later step adds a line to "Out of scope".
- Counsel confirms this answer.

## HMDA-LAR-08 action not mirrored

Kind: error
Status: applied

- Text: the register holds the action taken and its date (1003.4(a)(8)).
- Code: item 8 is always `satisfied`, also when HMDA-ACTION fails. The rule `HMDA-LAR-08` is never given.
- Specification: item 8 has the result of HMDA-ACTION.

## HMDA-LAR-01 length of the LEI

Kind: gap
Status: deferred

- Text: the ULI is the LEI, up to 23 more characters and a check digit (1003.4(a)(1)(i)). The pinned files do not state the length of an LEI. The example of appendix C uses 20 characters.
- Code: it accepts 23 to 45 characters.
- Specification: as the code, which assumes an LEI of 20 characters. A reviewer must confirm the length.
- Audit answer (class 1): the pinned text gives no length. The 20 characters come from the ISO 17442 standard, which is not pinned. The question stays open.

## HMDA identifier duties not tested

Kind: gap
Status: deferred

- Text: the ULI begins with the LEI of the institution, is unique, and does not identify the applicant. A purchaser uses the ULI that was reported before (1003.4(a)(1)(i)(A), (B) and (D)).
- Code: no rule.
- Specification: not decided.
- Audit answer (class 1): uniqueness and the reuse of an earlier ULI cannot be decided from one file. The question stays open.
- NULI duties: a NULI "Must be unique within the annual loan/application register in which the covered loan or application is included" (1003.3(d)(5)(ii)), and "Must not include any information that could be used to directly identify the applicant or borrower" (1003.3(d)(5)(iii)). No rule tests them. The first needs the whole register. A reviewer must confirm both duties.

## HMDA-LAR value formats with no pinned text

Kind: unclear
Status: deferred

- Text: the pinned files give no format or range for the state and the census tract (1003.4(a)(9)), the age (a)(10)(ii), the interest rate (a)(21) or the form of the NMLSR identifier (a)(34).
- Code: a 2-letter state code, an 11-digit census tract, an age from 0 to 150 and an interest rate above 0 and below 100.
- Specification: as the code, which is the more restrictive reading. A reviewer must confirm these checks.
- Lower limits (HMDA-F02): the specification states "zero or more" for item 23 (debt-to-income ratio) and for item 24 (combined loan-to-value ratio). No pinned text gives a lower limit for either item. The upper age of 150 years has no text either.
- Audit answer (class 2): comment 4(a)(9)(i)-2.iii of Supplement I confirms the two-letter State code. Comment 4(a)(10)(ii)-1 confirms the age in whole years. The limits of 150 years and "above 0 and below 100 percent" have no text. A later step marks each one as an institution policy requirement (mark S) or removes it.
- Counsel confirms each of these answers.

## HMDA-LAR-04 preapproval values

Kind: error
Status: applied

- Text: the item says whether the application involved a request for a preapproval of a home purchase loan (1003.4(a)(4)).
- Code: it has a branch that permits "not applicable" for a loan that is not a home purchase loan, but the branch cannot be reached. It permits "requested" for each loan purpose, and "not requested" for a preapproval action.
- Specification: "not applicable" is not valid. "Requested" with another loan purpose and "not requested" with a preapproval action are not valid.

## HMDA-LAR-05 manufactured home fact

Kind: unclear
Status: applied

- Text: items 29 and 30 apply to a manufactured home (1003.4(a)(29) and (30)). Item 5 reports the construction method (a)(5).
- Code: it does not compare the construction method with `lar_context.is_manufactured_home`.
- Specification: the two must agree. A test that has a site-built value and a true fact must expect `not_satisfied` for item 5.

## HMDA-LAR-07 amount basis

Kind: gap
Status: deferred

- Text: the amount depends on the type of transaction (1003.4(a)(7)(i) to (iii)).
- Code: the item must be equal to the case amount.
- Specification: as the code. The case must supply the correct basis.
- Audit answer (class 2): comments 4(a)(7)-1 to -9 of Supplement I state the basis for each action. A later step puts the basis in the schema description of `amount`. No rule is needed.
- Counsel confirms this answer.

## HMDA-LAR-09 institutions with CRA data reporting

Kind: error
Status: applied

- Text: an institution that is subject to 1003.4(e) reports state, county and census tract also for property outside an MSA or MD with a home or branch office.
- Code: when `property_in_msa_with_office` is false, it asks for no location.
- Specification: the code step adds the fact `lar_context.subject_to_cra_data_reporting`. A test that expects item 9 `satisfied` with no location must record that fact as false.

## HMDA-LAR-09 not applicable text

Kind: error
Status: superseded

- Superseded by HMDA-F01 (see the entry "HMDA-LAR not applicable reports" below). Supplement I to part 1003 now permits "not applicable" for the address when the property address is not known (comment 4(a)(9)(i)-3). The text below is the old reading.

- Text: 1003.4(a)(9) asks for the address and the location. The pinned text permits no "not applicable" value.
- Code: the text "not_applicable" as an address counts as a value.
- Specification: it is not valid.

## HMDA-LAR not applicable reports

Kind: unclear
Status: applied

- Question (HMDA-F01): is a "not applicable" report valid for items 9, 10 (income), 22, 25, 33 and 34 in the cases that the official interpretations name?
- Text: the pinned regulation is silent on "not applicable". Supplement I to part 1003 (now pinned) says: comment 4(a)(9)(i)-3 for the address that is not known; comments 4(a)(9)(ii)(A)-1, (B)-2 and (C)-2 for State, county and census tract of an application; comment 4(a)(9)-5 for a manufactured home site that is not identified; comment 4(a)(22)-2 for a loan with no prepayment penalty; comment 4(a)(25)-5 for a loan with no definite term; comments 4(a)(10)(iii)-3 and -8 for income of an employee loan and of a multifamily dwelling; comment 4(a)(33)(ii)-2 for a loan whose initial payee is not determined.
- Code: a "not applicable" report of these items gives `not_satisfied`. The audit shows six probes that give Non-Compliant.
- Specification: yes, a valid "not applicable" report gives `satisfied`. A report with the deciding fact not recorded gives `unable_to_determine`. This replaces the false Non-Compliant. The entry "HMDA-LAR-09 not applicable text" is superseded. The general rule that "not applicable" is not valid for an item that applies stays, unless the requirement of the item permits it. The new `lar_context` facts are `property_address_known`, `property_location_known`, `has_prepayment_penalty`, `has_definite_term`, `initially_payable_determined`, `loan_to_employee`, `mlo_has_nmlsr_id` and `purchased_before_nmlsr_dates`. Specification revision 3 (step `s03-not-applicable`) states each case with a quote of its comment.
- Decision: the owner accepted this default on 2026-12-11. Counsel must confirm it.
- Steps: `s03-not-applicable` writes the specification. `e02-not-applicable` builds it.

## HMDA-LAR-10 negative income and unit

Kind: unclear
Status: decided

- Question (HMDA-F02): is a negative gross annual income a valid report for item 10?
- Text: 1003.4(a)(10)(iii) gives no lower limit: "the gross annual income relied on in making the credit decision". Comment 4(a)(10)(iii)-10 gives the unit: thousands of dollars, rounded to the nearest thousand.
- Code: a negative income gives `not_satisfied`, with the message that the income "must be a number".
- Specification: yes, a negative number is a valid report. The specification removes "zero or more" and states the unit from comment 4(a)(10)(iii)-10. The requirement keeps the basis `regulatory` (1003.4(a)(10)(iii)).
- Decision: decided by the plan author for the owner on 2026-12-11; counsel must confirm. Counsel confirms that the institution adopts the reading. The Filing Instructions Guide is guidance and is not pinned. Confidence: high.
- Basis:
  - https://ffiec.cfpb.gov/documentation/fig/2026/overview - the 2026 Filing Instructions Guide (FFIEC), data field Income: "The HMDA Platform can accept negative numbers for Income."
  - https://ffiec.cfpb.gov/documentation/fig/2026/overview - edit V654 of the same guide: "Income must be either a positive or negative integer rounded to the nearest thousand or NA, and cannot be left blank."
  - https://files.ffiec.cfpb.gov/documentation/2024-hmda-fig.pdf - the guide for data collected in 2024 (November 2023) has the same two sentences (paragraph 4(a)(10)(iii) and edit V654).
  - https://www.ecfr.gov/api/versioner/v1/full/2026-10-07/title-12.xml?part=1003&section=1003.4 - 1003.4(a)(10)(iii) gives no lower limit.

## HMDA-LAR-10 appendix B duties of the institution

Kind: gap
Status: deferred

- Question (HMDA-F08): do appendix B paragraphs 1, 2 and 4 need a rule?
- Text: paragraph 1: the institution must ask the applicant for the information, but cannot require it. Paragraph 2: the institution must inform the applicant that Federal law requires the information, and that it notes the information by visual observation or surname if the application is taken in person and the applicant gives none. Paragraph 4: the institution does not report the ethnicity, race and sex of a guarantor. 1003.4(b)(1) asks the institution to collect the data as appendix B prescribes.
- Code: no rule.
- Specification: deferred. Paragraphs 1 and 2 are duties of the institution at the application for one loan file, and the case has no fact of what the institution said to the applicant. Paragraph 4 is not a fact of the case: the case has no guarantor. Paragraph 3 is not deferred: it decides the value of `application_mode`, and a later step adds it to the requirement and to the schema description.
- Decision: the audit lets the entry stand in place of a rule. Counsel confirms.
- Change (s05-citations): HMDA-LAR-10 now has the authorities 1003.4(b)(1) and appendix B paragraphs 3, 9.iv and 9.v. It states that an application by video is taken in person and one by facsimile is accepted by mail (paragraph 3).

## HMDA-LAR-09 deemed branch office

Kind: unclear
Status: decided

- Question (HMDA-F07): is an ACA a for-profit mortgage-lending institution under 1003.2(c)(2) and 1003.2(g)(2), so that the deemed branch office decides when State, county and census tract are reported?
- Text: 1003.2(c)(2) deems a for-profit mortgage-lending institution (other than a bank, savings association or credit union) to have a branch office in an MSA or MD, if in the preceding calendar year it received applications for, originated or purchased five or more covered loans related to property in that MSA or MD.
- Code: the fact `property_in_msa_with_office` decides item 9. No code change.
- Specification: an ACA is not a bank, a savings association or a credit union, so it can be a financial institution only under 1003.2(g)(2). HMDA-LAR-09 states that the deemed branch office counts for `property_in_msa_with_office`, and that 1003.4(e) does not apply. The case fact `financial_institution` records whether the tests of 1003.2(g)(2) are met.
- Change (s05-citations): HMDA-LAR-09 has the authorities 1003.2(c)(2), 1003.2(g)(2), 1003.4(a)(9)(i) and 1003.4(a)(9)(ii)(B). HMDA-COVERAGE has the authorities 1003.3(c)(2), (c)(7) and (c)(12), and its mixed quote is removed (HMDA-F13). HMDA-EXCL-TEMPORARY-FINANCING no longer quotes the words of (c)(4).
- Decision: decided by the plan author for the owner on 2026-12-11; counsel must confirm that the association is a "for-profit mortgage-lending institution" and meets the tests of 1003.2(g)(2). Confidence: high.
- Basis:
  - https://www.ecfr.gov/api/versioner/v1/full/2026-10-07/title-12.xml?part=1003&section=1003.2 - 1003.2(g)(1): "Depository financial institution means a bank, savings association, or credit union that".
  - https://www.ecfr.gov/api/versioner/v1/full/2026-10-07/title-12.xml?part=1003&section=1003.2 - 1003.2(g)(2): "Nondepository financial institution means a for-profit mortgage-lending institution (other than a bank, savings association, or credit union)".
  - https://www.ecfr.gov/api/versioner/v1/full/2026-10-07/title-12.xml?part=1003&section=1003.4 - 1003.4(e) names only "Banks and savings associations that are required to report data on small business, small farm, and community development lending".

## HMDA-EXCL-AGRICULTURAL second prong

Kind: unclear
Status: decided

- Question (HMDA-F05): does the agricultural-purpose exclusion hold the second prong of comment 3(c)(9)-1, a dwelling on real property that is used primarily for agricultural purposes?
- Text: 1003.3(c)(9) excludes a loan "used primarily for agricultural purposes". Comment 3(c)(9)-1 of Supplement I gives two prongs: the funds are used primarily for agricultural purposes, or the loan is secured by a dwelling on real property that is used primarily for agricultural purposes.
- Code: the fact `agricultural_purpose` holds only the use of the funds.
- Specification: yes, both prongs. This changes the scope of the regime: more transactions are excluded. The property prong is a fact of the institution (route `refer`). A fact that is not recorded gives `unable_to_determine`. Specification revision 3 quotes the comment in HMDA-EXCL-AGRICULTURAL.
- Decision: the owner accepted this default on 2026-12-11; counsel must confirm.
- Steps: `s02-supplement-i` writes the specification. `e06-agricultural` builds it.

## Supplement I to part 1003 as a source

Kind: gap
Status: decided

- Question (HMDA-F06): does the regime pin Supplement I to part 1003, and remove it from the "Out of scope" line?
- Specification: yes. Supplement I is part of 12 CFR part 1003. The operator pinned it as the source `ecfr-12-cfr-1003-supplement-i-2026-12-10` in the manifest of the pack. The fixes of HMDA-F01, HMDA-F05 and HMDA-F09 quote it. Specification revision 3 names it in the Scope and leaves only the FFIEC Filing Instructions Guide in "Out of scope".
- Decision: the owner accepted this default on 2026-12-11; counsel must confirm.
- Open: the shared source registry `builders/sources.yaml` needs the new source. The closing steps of plan `regaudit` change that shared file.

## HMDA-LAR-10 applicant who is not a natural person

Kind: error
Status: applied

- Text: for an applicant or co-applicant who is not a natural person, the institution must report that ethnicity, race and sex are not applicable (appendix B, paragraph 7).
- Code: "not applicable" fails on each loan that is not purchased. A demographic block for such an applicant is accepted.
- Specification: the code step adds the facts `lar_context.applicant_is_natural_person` and `lar_context.co_applicant_is_natural_person`.

## HMDA-LAR-10 age and income of an applicant who is not a natural person

Kind: gap
Status: decided

- Text: 1003.4(a)(10)(ii) asks for the age of the applicant. Comment 4(a)(10)(ii)-4 of Supplement I (now pinned) says that "not applicable" is the report for an applicant or co-applicant who is not a natural person. Comment 4(a)(10)(ii)-2 says that the age of the first co-applicant is reported. Comments 4(a)(10)(iii)-7 and -8 give the same report for income.
- Code: it requires an age for each loan that is not purchased, and checks no co-applicant age.
- Specification: age and income are "not applicable" for an applicant or co-applicant who is not a natural person, and the age of the first co-applicant is reported. The facts `lar_context.applicant_is_natural_person` and `lar_context.co_applicant_is_natural_person` decide it; a fact that is not recorded leaves the item open. Specification step `s03-not-applicable` writes it. Step `e03-item-ten` builds it.
- Decision: follows the entry "HMDA-LAR not applicable reports", which the owner accepted on 2026-12-11. Counsel must confirm.

## HMDA-LAR-10 purchased loans

Kind: error
Status: applied

- Text: the data need not be collected for a purchased loan (1003.4(b)(2)). If the institution does not report ethnicity, race and sex, it must report "not applicable" (appendix B, paragraph 6).
- Code: a block that is not recorded gives `satisfied` for a purchased loan. With a block, an age or an income that is not recorded leaves the item open.
- Specification: a block that is not recorded leaves the item open. An age or an income that is not recorded is not a finding. A test that expects `satisfied` with no block was wrong.

## HMDA-LAR-10 no co-applicant not recorded

Kind: error
Status: applied

- Text: if there is no co-applicant, the institution must report that there is no co-applicant (appendix B, paragraph 5).
- Code: when no co-applicant is present, a block that is not recorded passes.
- Specification: the item is open.

## HMDA-LAR-10 application mode not recorded

Kind: error
Status: applied

- Text: "information not provided" is for an application by mail, internet or telephone (appendix B, paragraphs 10 and 11).
- Code: when `application_mode` is not recorded, the value passes.
- Specification: the item is open.

## HMDA-LAR-10 Other entries and the limit of five

Kind: error
Status: applied

- Text: an "Other" subcategory, or the American Indian or Alaska Native category, together with the text that the applicant gave for it, is one selection (appendix B, paragraphs 9.ii, 9.iv and 9.v).
- Code: it counts each entry. A valid report can fail.
- Specification: they count as one entry. The entry for a tribe or a race has no group in the case. The code step must decide how the case links a text to its category.

## HMDA-LAR-10 appendix B duties not tested

Kind: gap
Status: deferred

- Text: appendix B has rules for an absent co-applicant (paragraph 5), the self-selection of subcategories (8), an in-person meeting after another channel (12) and partial information (13). It does not say whether two values of sex can be reported.
- Code: no rule. A co-applicant "information not provided" fails when the application mode is in person. Two values of sex pass.
- Specification: paragraph 5 is stated in HMDA-LAR-10 for each application mode (HMDA-F08). The report "information not provided by applicant in mail, internet, or telephone application" is valid for an absent co-applicant in each mode, also in person. The old outcome of the code (Non-Compliant in person) is wrong; the code step `e03-item-ten` builds the specification. The case has no fact that records that the co-applicant is absent, so the review does not test that fact. A reviewer must confirm it. Paragraphs 12 and 13 stay open: the case does not record a change of channel or partial information. Paragraph 8 and the question of two values of sex stay as the code has them.

## HMDA-LAR-DENIAL-REASON-LIMIT value with no pinned text

Kind: gap
Status: applied

- Text: the item is the principal reason or reasons (1003.4(a)(16)). Comment 4(a)(16)-1 of Supplement I, now pinned, says "indicating up to four reasons". 1003.4(a)(16) itself gives no largest number.
- Code: more than 4 reasons fail item 16 as a regulatory rule.
- Specification: the limit is the pack value `max_denial_reasons`, which is 4. The requirement has the basis `regulatory`, the mark V and the authority comment 4(a)(16)-1 with its quote (revision 3). The code step gives the rule `HMDA-LAR-DENIAL-REASON-LIMIT` in place of `HMDA-LAR-16`, reads the pack value and adds the catalog entry.
- Change (HMDA-F09): the older text said that no pinned file holds the limit and that the basis is institution policy. Supplement I is now pinned, so that text is superseded.

## HMDA-LAR-17 purchased loans and unknown disclosure

Kind: error
Status: applied

- Text: total points and fees are for a loan that is not subject to 12 CFR 1026.19(f) and is not purchased (1003.4(a)(17)(ii)).
- Code: it asks a purchased loan with no disclosure for a value. When `subject_to_1026_19f` is not recorded, it asks for points and fees.
- Specification: the item does not apply to such a purchased loan. A fact that is not recorded leaves the item open.

## HMDA-LAR-21 preapproval approved but not accepted

Kind: error
Status: applied

- Text: the item is the interest rate of the approved application (1003.4(a)(21)).
- Code: it does not apply to the action `preapproval_approved_not_accepted`.
- Specification: it applies.

## HMDA-LAR-32 more affordable units than units

Kind: unclear
Status: applied

- Text: the item counts the units of the property that are income-restricted (1003.4(a)(32)).
- Code: it does not compare the number with the total units.
- Specification: a number above the total units is not valid.

## HMDA-LAR-34 purchased loans

Kind: unclear
Status: applied

- Text: the identifier is reported "as applicable" (1003.4(a)(34)). Comment 4(a)(34)-2 of Supplement I (now pinned) says that the identifier is not required when the originator is not required to obtain one and has none. Comment 4(a)(34)-4 gives "not applicable" for a purchased loan that was originated before 2014 or 2018, by loan type.
- Code: it requires text for each loan.
- Specification: "not applicable" is valid when `lar_context.mlo_has_nmlsr_id` is false, and for a purchased loan with `lar_context.purchased_before_nmlsr_dates` true. A fact that is not recorded leaves the item open. Specification step `s03-not-applicable` writes it. Step `e02-not-applicable` builds it.
- Decision: follows the entry "HMDA-LAR not applicable reports", which the owner accepted on 2026-12-11. Counsel must confirm. The pinned comment gives two cut-off dates by Regulation Z coverage (10 January 2014 and 1 January 2018); the one fact `purchased_before_nmlsr_dates` records that the loan meets the date that fits its type.

## HMDA-LAR-38 business purpose not decided

Kind: error
Status: applied

- Text: the item says whether the loan is made primarily for a business or commercial purpose (1003.4(a)(38)).
- Code: when the case does not record the purpose, or records that it is not decided, each true or false value passes.
- Specification: the item is open.

## HMDA loan origination pointers

Kind: unclear
Status: deferred

- Text: the step names the loan origination IDs AR-08, DL-31, DL-32 and G-08. This repository does not hold the text of those IDs.
- Code: not applicable.
- Specification: no requirement has a `los` field, because the step could not confirm that a rule is the same.

## HMDA-LAR-10 link between a text and its category

Kind: unclear
Status: applied

- Text: one of the named categories and the text of the applicant for it are one selection (appendix B, paragraphs 9.ii, 9.iv and 9.v).
- Code: a text entry can name its category (`{particular, category}`). The two then count as one entry. A text entry with no category counts alone.
- Specification: silent on the form of the case. The code uses the more restrictive reading.

## HMDA-LAR-10 co-applicant present and reported as none

Kind: unclear
Status: applied

- Text: if there is no co-applicant, the report says so (appendix B, paragraph 5).
- Code: when the case records a co-applicant and the report says "none", the item is `not_satisfied`. Before, it was open.
- Specification: silent. The code uses the more restrictive reading.

## HMDA-LAR-DENIAL-REASON-LIMIT with a reason that is not valid

Kind: unclear
Status: applied

- Text: see HMDA-LAR-16 and HMDA-LAR-DENIAL-REASON-LIMIT.
- Code: if there are too many reasons and one reason is not text, it gives both rules.
- Specification: the limit rule is the finding in place of HMDA-LAR-16 for the number of reasons. It is silent on this case.

## HMDA-LAR-32 test facts

Kind: error
Status: applied

- Text: see HMDA-LAR-32.
- Code: an old test reported 2 affordable units for a property with 1 unit and expected `satisfied`.
- Specification: the number cannot be more than the total units. The test now gives 8 units.

## HMDA recorded failure while coverage is open

Kind: unclear
Status: applied

- Decision needed: the owner of the specification must state the result for a register failure in a case whose coverage is `unable_to_determine`.
- Text: the specification does not state a result for this case. It says that the register checks run when the loan is covered or potentially covered.
- Code: suite convention S-1 (step e08). When coverage is `unable_to_determine`, the register checks run on a copy. A `not_satisfied` result adds the register rules to the record, and the result is Potential Issue with the status Unable To Determine. With no failure, the record is unchanged (result Unable To Determine).
- Specification: no change. The regime does not know that the duty applies, so the result is not Non-Compliant.

## Citations in code-written wording with no authority

Kind: unclear
Status: applied

- Decision needed: for each citation, the owner of the specification must add the authority to the requirement, with a quote from a pinned source, or change the wording.
- Text: the record of a rule holds no authority for the paragraph that the wording cites. This entry makes no claim about the paragraph.
- Code: rule messages and missing-fact reasons cite: 1003.4(a)(8) (action rule, LAR-08); 1003.3(c)(9) or (10) (coverage rule); 1003.4(a)(1) (LAR-01); 1003.4(a)(9)(ii)(A) (LAR-09); 1003.4(a)(10)(ii) (LAR-10); 1003.4(a)(12) (LAR-12 and the rate spread rule); 1003.4(a)(15), (30), (33) and (35) (LAR-15, LAR-30, LAR-33 and LAR-35); 1003.3(d) (partial exemption rule); 1003.3(c)(1), (3), (4), (5), (6), (8), (9), (11) and (13) and 1003.4(a)(10) (missing-fact reasons).
- Specification: no change.
- Decision (step r04): the requirement has each cited paragraph as an authority with a verified quote. When an exclusion already decides, the reason of another open fact cites no paragraph.
- Step e08 (HMDA-F13): HMDA-COVERAGE now holds an authority for each paragraph that its missing-fact reasons cite, except 1003.3(c)(3). The specification does not quote (c)(3) there, because the quote of the earlier text ran into paragraph (c)(4). The reason for a temporary financing fact that is not recorded names the exclusion and cites no paragraph. The owner of the specification can add a clean (c)(3) quote to HMDA-COVERAGE; the reason can then cite the paragraph again.
