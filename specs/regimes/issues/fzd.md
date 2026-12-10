---
gist: "Read me when: you change the FZD (flood) evaluator or its specification and you want the differences between the pinned text, the code and the template catalog."
---

# FZD (flood) - issues

The code step applies each entry with `Status: open`. An entry with `Status: deferred` needs a decision of a person or is out of scope. The code does not change for it.

## FZD-APPLICABILITY and FZD-NOTICE when availability is unknown

Kind: error
Status: applied

The text (614.4955(a)) requires the notice in all cases, whether or not insurance is available. The code returns before the notice test when `sfha.flood_insurance_available` is not recorded. The specification says that FZD-NOTICE is decided for each loan with property in an SFHA.

## FZD-INSURANCE personal property

Kind: gap
Status: applied

The text (614.4930(a)) requires cover of the building or mobile home and of any personal property that secures the loan. The code has no fact for personal property. The specification requires the case to say whether personal property secures the loan, and to record its cover if it does. If the case does not say, the outcome is `unable_to_determine`. The old outcome `satisfied` for a case that does not say was wrong. The code step adds the facts to the input schema and to the test cases.

## FZD-INSURANCE amount for personal property

Kind: unclear
Status: applied

The text (614.4930(a)) names the maximum limit of coverage "for the particular type of property". The specification does not say how to test the amount for personal property. The code uses the more restrictive reading: the cover of the personal property has its own amount and maximum, and it must be at least the lesser of the outstanding principal balance and that maximum. A reviewer must confirm the reading.

## FZD-INSURANCE written conclusion or FCA determination not recorded

Kind: unclear
Status: applied

The specification gives `unable_to_determine` for a fact that is not recorded. The code gives `not_satisfied` when the written sufficiency conclusion or the FCA determination is not recorded. A document that the file does not show does not exist for the review. This is the more restrictive reading, and the code did this before. The status of the insurer and the loss payees give `unable_to_determine` when they are not recorded.

## FZD-APPLICABILITY result when a notice duty is broken

Kind: unclear
Status: applied

The specification does not give the compliance result when the designation cannot be decided and FZD-NOTICE is `not_satisfied`. The code gives the classification "Unable To Determine" and the result "Non-Compliant".

## Repeated citations in the catalog

Kind: unclear
Status: deferred

The checker joins the citation of each authority. A requirement with two quotes from one paragraph repeats the citation in `cite`. The long `cite` text also made the examiner paragraph longer, so the code step raised `examiner_limit` of this regime from 90 to 115 words. A change of the join rule is a decision for the owner of the plan.

## FZD-INSURANCE private and mutual aid conditions

Kind: gap
Status: applied

For a policy that does not meet the definition of private flood insurance, 614.4930(c)(3) has four conditions. The code tests the amount and the written conclusion. It does not test the status of the insurer or the loss payees. For a mutual aid plan, 614.4930(c)(4) has four conditions. The code tests the amount and the FCA determination. It does not test the loss payees or the written conclusion. The specification requires all conditions. The code step adds the facts.

## FZD-INSURANCE mandatory acceptance of private insurance

Kind: gap
Status: deferred

614.4930(c)(1) requires the institution to accept a private policy that meets the definition and the coverage requirements. The code cannot see a policy that the institution refused. It accepts a policy of the type `private_compliant` and tests its amount. The specification keeps that.

## FZD-INSURANCE term of the loan

Kind: unclear
Status: deferred

614.4930(a) requires cover "for the term of the loan". A flood policy usually has a shorter term than a loan. The code tests that the policy is in force on the transaction date. The specification keeps that reading. Later lapses are the subject of FZD-FORCE-PLACEMENT. A reviewer must confirm the reading.

## FZD-INSURANCE with no insurance record

Kind: unclear
Status: deferred

When the case has no insurance type, the code gives `not_satisfied`. The institution must not make the loan without cover, so the specification keeps the more restrictive outcome ("no policy is recorded").

## FZD-DETERMINATION date of the form

Kind: unclear
Status: deferred

614.4940 does not say that the form must be dated before the transaction. The code and the catalog require it. 614.4930(a) does not let the institution make a designated loan without insurance, and the institution cannot know that without the determination. The specification keeps the test of the date as the more restrictive reading. The catalog sentence "before the transaction" rests on this reading.

## FZD-NOTICE seller or lessor assurance

Kind: gap
Status: applied

614.4955(e) lets the institution use a written assurance from a seller or lessor instead of its own notice to the borrower, if it keeps a record. The code does not have this method. The specification has it. It replaces only the notice to the borrower. The code step adds the facts. With no recorded notice and no retained assurance, the outcome stays `unable_to_determine`.

## FZD-NOTICE record of receipt

Kind: unclear
Status: applied

614.4955(d) requires a record of the receipt by the borrower and by the servicer. The code has one fact, `notice.record_retained`, and its messages and the catalog do not say whose receipt it is. The specification reads the fact as "both records are retained". The code step says that in the input schema, the message and the catalog.

## FZD-NOTICE time of the servicer notice

Kind: unclear
Status: deferred

614.4955(c) requires the servicer notice as soon as practicable, and no later than the other similar notices to the servicer. The code tests only that a servicer date is recorded. The case has no fact for the other notices. The specification does not add a number of days, because the text gives none.

## FZD-NOTICE element (b)(3)

Kind: unclear
Status: deferred

614.4955(b)(3) requires the statement "where applicable". The code requires it in each notice. The specification keeps the more restrictive reading.

## FZD-NOTICE reasonable time

Kind: unclear
Status: deferred

614.4955(c) gives no number of days for "a reasonable time". The code gives `satisfied` for a notice before the transaction date and `review_required` for a notice on that date. This is a method of the institution inside a regulatory rule. The specification keeps it. 614.4955(f) names the sample form of appendix A, which is not pinned.

## FZD-ESCROW mobile home

Kind: error
Status: applied

614.4935(a)(1) applies to residential improved real estate or a mobile home. The code gives `does_not_apply` for a mobile home when `collateral.residential` is false or not recorded. The specification applies the rule to each mobile home.

## FZD-ESCROW residential status not recorded

Kind: error
Status: applied

When `collateral.residential` is not recorded, the code gives `does_not_apply`. Absence of a fact is not an exception. The specification gives `unable_to_determine` for a building.

## FZD-ESCROW association policy

Kind: error
Status: applied

614.4935(a)(2)(iii) has three conditions: the policy meets 614.4930, an association or other group provides it, and the group pays the premium as a common expense. The code applies the exception from the flag `insurance.condo_master_policy` only. The specification requires all three: the flag records the second and third, and the policy must also pass the test of FZD-INSURANCE.

## FZD-ESCROW small lender exception

Kind: unclear
Status: applied

614.4935(c) has conditions on total assets, on the practice on or before July 6, 2012 and on State law. A change in status (c)(2) ends the exception. The code takes one flag, `escrow.small_lender_exception`. The specification reads the flag as the conclusion of the institution that all conditions are met. The code step says that in the input schema.

## FZD-ESCROW-NOTICE

Kind: gap
Status: applied

614.4935(b) requires a written escrow notice with the notice of special flood hazards. The code has no rule for it, and the catalog has no entry. The specification adds the requirement. The words "may be required to escrow" do not say which loans with an exception can lose it. The specification takes the more restrictive reading: each residential or mobile home designated loan of 2016-01-01 or later, except with the small lender exception. The model clauses are in appendix A, which is not pinned, so the rule does not test the wording.

## FZD-FORCE-PLACEMENT time of the purchase and restored cover

Kind: unclear
Status: applied

614.4945(a) gives 45 days to the borrower. It gives no number of days for the purchase after that. The code accepts any recorded force placement date. The specification keeps that. The specification also says that restored cover must meet the amount of 614.4930. The code takes `monitoring.coverage_restored_date` as a fact. The code step says in the input schema that this date means restored cover of a sufficient amount.

## FZD-FORCE-PLACEMENT is a servicing duty

Kind: unclear
Status: deferred

This plan keeps loan servicing out of scope. The rule exists today and the catalog sends it to servicing. The specification keeps the notice and purchase duty of 614.4945(a). It does not add the termination and refund duty of 614.4945(b), which has a time limit of 30 days.

## Template catalog citations

Kind: error
Status: applied

The catalog gives one citation for each rule, for example `12 CFR 614.4925` for FZD-APPLICABILITY and `12 CFR 614.4930(a)` for FZD-INSURANCE. Those citations are not wrong, but they are not complete. The code step sets each `cite` to the citations of the requirement.

## Loan origination IDs

Kind: gap
Status: deferred

The step names the IDs AR-16, DL-26, N-06 and N-07 of the loan origination specification for this regime. No file in this repository says which rule each ID is. The specification does not have a `los` field, because a guess can give a wrong pointer. A person with that specification can add the IDs.

## Citations in code-written wording with no authority

Kind: unclear
Status: applied

- Decision needed: for each citation, the owner of the specification must add the authority to the requirement, with a quote from a pinned source, or change the wording.
- Text: the record of a rule holds no authority for the paragraph that the wording cites. This entry makes no claim about the paragraph.
- Code: the code-written wording cites: 614.4935(c) (`FZD-ESCROW`); 614.4930(c)(4)(i), (iii) and (iv) (`FZD-INSURANCE`).
- Specification: no change.
- Decision (step r04): the requirement has each cited paragraph as an authority with a verified quote.
