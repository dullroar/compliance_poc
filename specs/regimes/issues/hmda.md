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

## HMDA exclusions that are purchases

Kind: error
Status: applied

- Text: 1003.3(c)(4), (5), (6) and (8) exclude a purchase. 1003.3(c)(1) excludes a loan that the institution originated or purchased.
- Code: each recorded flag excludes the transaction, for each action.
- Specification: the flag of a purchase exclusion excludes only a purchase. The fiduciary flag excludes only an origination or a purchase. For another action, the rule gives `does_not_apply` and the review continues. A test that gives one of these flags with another action must expect the new outcome.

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

## HMDA-EXCL-TEMPORARY-FINANCING and unimproved land not defined

Kind: gap
Status: deferred

- Text: 1003.3(c)(2) and (3) name unimproved land and temporary financing. The pinned files do not define them.
- Code: the case supplies a flag for each.
- Specification: as the code. The case records the judgment.

## HMDA-EXCL-VOLUME voluntary reporting

Kind: gap
Status: deferred

- Text: an institution can report a loan that the volume exclusion removes, if it does so for all such loans of the year (1003.3(c)(11) and (12)).
- Code: no rule and no fact.
- Specification: the loan is excluded. The review does not test voluntary data.

## HMDA-ACTION date order

Kind: unclear
Status: deferred

- Text: the pinned text asks for the application date and the action date (1003.4(a)(1)(ii) and (a)(8)(ii)). It does not state that one date must come before the other.
- Code: an action date before the application date gives `not_satisfied`.
- Specification: as the code. An action on an application cannot be before the institution has the application, so one of the dates is wrong.

## HMDA preapproval requests

Kind: gap
Status: deferred

- Text: data on a preapproval request are collected only if it is denied, approved but not accepted, or results in a home purchase loan (1003.4(a)). A preapproval program does not include an open-end line, a reverse mortgage or a multifamily dwelling (1003.2(b)(2)).
- Code: no rule tests these limits.
- Specification: not decided.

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
Status: deferred

- Text: the item is for loans that are subject to Regulation Z, other than assumptions and reverse mortgages (1003.4(a)(12)(i)).
- Code: if `subject_to_reg_z`, `assumption` or `reverse_mortgage` is not recorded, it assumes that the item exists.
- Specification: as the code, which keeps the duty. A loan outside Regulation Z can then show `satisfied` for a spread that must not be reported. A reviewer must confirm the facts.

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

## HMDA partial exemption loan counts

Kind: unclear
Status: deferred

- Text: the counts of the partial exemption and of the volume exclusion leave out excluded transactions (1003.3(d)(2) and (3), 1003.2(g)).
- Code: the case supplies one set of counts, and each test uses it.
- Specification: as the code. The counts of the case must leave out excluded transactions.

## HMDA quarterly recording

Kind: gap
Status: deferred

- Text: the institution records the data on the register within 30 calendar days after the end of the calendar quarter of the final action (1003.4(f)).
- Code: no rule and no fact.
- Specification: not decided.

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

## HMDA identifier duties not tested

Kind: gap
Status: deferred

- Text: the ULI begins with the LEI of the institution, is unique, and does not identify the applicant. A purchaser uses the ULI that was reported before (1003.4(a)(1)(i)(A), (B) and (D)).
- Code: no rule.
- Specification: not decided.

## HMDA-LAR value formats with no pinned text

Kind: unclear
Status: deferred

- Text: the pinned files give no format or range for the state and the census tract (1003.4(a)(9)), the age (a)(10)(ii), the interest rate (a)(21) or the form of the NMLSR identifier (a)(34).
- Code: a 2-letter state code, an 11-digit census tract, an age from 0 to 150 and an interest rate above 0 and below 100.
- Specification: as the code, which is the more restrictive reading. A reviewer must confirm these checks.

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

## HMDA-LAR-09 institutions with CRA data reporting

Kind: error
Status: applied

- Text: an institution that is subject to 1003.4(e) reports state, county and census tract also for property outside an MSA or MD with a home or branch office.
- Code: when `property_in_msa_with_office` is false, it asks for no location.
- Specification: the code step adds the fact `lar_context.subject_to_cra_data_reporting`. A test that expects item 9 `satisfied` with no location must record that fact as false.

## HMDA-LAR-09 not applicable text

Kind: error
Status: applied

- Text: 1003.4(a)(9) asks for the address and the location. The pinned text permits no "not applicable" value.
- Code: the text "not_applicable" as an address counts as a value.
- Specification: it is not valid.

## HMDA-LAR-10 applicant who is not a natural person

Kind: error
Status: applied

- Text: for an applicant or co-applicant who is not a natural person, the institution must report that ethnicity, race and sex are not applicable (appendix B, paragraph 7).
- Code: "not applicable" fails on each loan that is not purchased. A demographic block for such an applicant is accepted.
- Specification: the code step adds the facts `lar_context.applicant_is_natural_person` and `lar_context.co_applicant_is_natural_person`.

## HMDA-LAR-10 age and income of an applicant who is not a natural person

Kind: gap
Status: deferred

- Text: 1003.4(a)(10)(ii) asks for the age of the applicant. The pinned text does not say what to report for an entity. It does not say whether the age of a co-applicant is reported.
- Code: it requires an age for each loan that is not purchased, and checks no co-applicant age.
- Specification: as the code. The commentary and the Filing Instructions Guide are not pinned.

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
- Specification: as the code. A reviewer must confirm these cases.

## HMDA-LAR-DENIAL-REASON-LIMIT value with no pinned text

Kind: gap
Status: applied

- Text: the item is the principal reason or reasons (1003.4(a)(16)). The pinned files give no largest number.
- Code: more than 4 reasons fail item 16 as a regulatory rule.
- Specification: the limit is the pack value `max_denial_reasons`, as an institution policy requirement with the mark S. The code step gives the rule `HMDA-LAR-DENIAL-REASON-LIMIT` in place of `HMDA-LAR-16`, reads the pack value and adds the catalog entry.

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
Status: deferred

- Text: the identifier is reported "as applicable" (1003.4(a)(34)). The pinned files do not say when an originator has none.
- Code: it requires text for each loan.
- Specification: as the code.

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

## Citations in code-written wording with no authority

Kind: unclear
Status: applied

- Decision needed: for each citation, the owner of the specification must add the authority to the requirement, with a quote from a pinned source, or change the wording.
- Text: the record of a rule holds no authority for the paragraph that the wording cites. This entry makes no claim about the paragraph.
- Code: rule messages and missing-fact reasons cite: 1003.4(a)(8) (action rule, LAR-08); 1003.3(c)(9) or (10) (coverage rule); 1003.4(a)(1) (LAR-01); 1003.4(a)(9)(ii)(A) (LAR-09); 1003.4(a)(10)(ii) (LAR-10); 1003.4(a)(12) (LAR-12 and the rate spread rule); 1003.4(a)(15), (30), (33) and (35) (LAR-15, LAR-30, LAR-33 and LAR-35); 1003.3(d) (partial exemption rule); 1003.3(c)(1), (3), (4), (5), (6), (8), (9), (11) and (13) and 1003.4(a)(10) (missing-fact reasons).
- Specification: no change.
- Decision (step r04): the requirement has each cited paragraph as an authority with a verified quote. When an exclusion already decides, the reason of another open fact cites no paragraph.
