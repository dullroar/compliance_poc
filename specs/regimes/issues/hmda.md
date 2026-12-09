---
gist: "Read me when: you change the HMDA evaluator to follow its specification, or you review the gaps and open questions of the HMDA regime."
---

# HMDA regime specification issues

An entry with the status `open` is a change that the code step must make. An entry with the status `deferred` is a duty or a question that this plan does not add to the evaluator.

## HMDA register requirements

Kind: gap
Status: open

- Text: 12 CFR 1003.4(a) lists the items of the loan/application register.
- Code: one rule for each item that fails, and one roll-up rule. Their rule IDs have the prefix `HMDA-LAR-`.
- Specification: part 1 of the specification does not have these requirements. Step `b-hmda-spec-2` adds them.

## HMDA catalog citations and exclusion entries

Kind: error
Status: open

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
Status: open

- Text: 1003.3(c)(4), (5), (6) and (8) exclude a purchase. 1003.3(c)(1) excludes a loan that the institution originated or purchased.
- Code: each recorded flag excludes the transaction, for each action.
- Specification: the flag of a purchase exclusion excludes only a purchase. The fiduciary flag excludes only an origination or a purchase. For another action, the rule gives `does_not_apply` and the review continues. A test that gives one of these flags with another action must expect the new outcome.

## HMDA-EXCL-NY-SUPPLEMENTAL-CONSOLIDATION same year

Kind: error
Status: open

- Text: the transaction is excluded only if the final action on the consolidation is in the same calendar year as the final action on the new funds (1003.3(c)(13)).
- Code: the flag `exclusions.ny_supplemental_consolidation` is enough.
- Specification: the code step adds the fact `exclusions.ny_consolidation_same_year`. Not recorded gives `unable_to_determine`. The old outcome of a test that gives only the flag was wrong.

## HMDA-COVERAGE business purpose with a home loan purpose

Kind: error
Status: open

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
Status: open

- Text: the item applies to applications that are approved but not accepted (1003.4(a)(12)(i)). A preapproval request under a program is an application (1003.2(b)(2)).
- Code: the action `preapproval_approved_not_accepted` is outside the rate spread actions, so a reported spread gives `not_satisfied`.
- Specification: the item exists for this action.

## HMDA-RATE-SPREAD comparison precision

Kind: error
Status: open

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
Status: open

- Text: the CRA rating condition applies to an insured depository institution (1003.3(d)(6)).
- Code: a poor rating removes the exemption of an insured credit union also.
- Specification: the condition does not apply to an insured credit union.

## HMDA-PARTIAL-EXEMPTION facts not recorded

Kind: error
Status: open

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

## HMDA loan origination pointers

Kind: unclear
Status: deferred

- Text: the step names the loan origination IDs AR-08, DL-31, DL-32 and G-08. This repository does not hold the text of those IDs.
- Code: not applicable.
- Specification: no requirement has a `los` field, because the step could not confirm that a rule is the same.
