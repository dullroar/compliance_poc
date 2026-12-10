---
gist: "Read me when: you review the gaps and open questions of the lending and leasing limit regime."
---

# LLIM regime specification issues

An entry with the status `open` is a change that a later step must make. An entry with the status `deferred` is a duty or a question that this plan does not add to the evaluator.

## No consumer purpose exemption

Kind: unclear
Status: deferred

- Text: the pinned sections have no exemption for an agricultural or business purpose. 12 CFR 614.4353 applies to each loan of a direct lender association to a borrower.
- Code: LLIM-COVERAGE does not read the loan purpose.
- Specification: LLIM-COVERAGE does not read the loan purpose.

## Grandfathered loans

Kind: gap
Status: applied

- Text: 12 CFR 614.4360(a) and (d) except loans and leases under 614.4361. That section is not pinned.
- Code: no grandfather exception.
- Specification: LLIM-LIMIT does not except a loan as grandfathered. An old amount stays in the total. Open question: can an advance under a grandfathered commitment exceed the limit?
Decision (orchestrator, owner direction 2026-12-10): no. No grandfather exception is given without the text of 614.4361, so an advance that takes the total over the limit is `not_satisfied`.

## Exemptions from 12 CFR 615.5090

Kind: gap
Status: deferred

- Text: 12 CFR 614.4360(a) and (b) say that a violating loan complies with 615.5090, with exemptions for a decline in permanent capital (b)(1) and for advances on a commitment that was within the limit when it was made (b)(2). 615.5090 is not pinned.
- Code: no rule for 615.5090.
- Specification: no requirement. Section 615.5090 is about the treatment of the loan after it is made. LLIM-LIMIT gives no exemption for (b)(2).

## Advance on an earlier commitment

Kind: unclear
Status: deferred

- Text: 614.4350(c) says that an advance of new funds makes a loan. 614.4353 prohibits a loan over the limit. 614.4360(b)(2) exempts an advance on a commitment that was within the limit only from 615.5090, not expressly from 614.4353.
- Code: such an advance over the limit is `not_satisfied`.
- Specification: LLIM-LIMIT reads this strictly: such an advance over the limit is `not_satisfied`.

## Extension after a merger

Kind: unclear
Status: deferred

- Text: 614.4360(b) names an exemption from 615.5090. Paragraph (b)(3) also permits an extension or renewal for 1 year. It does not say that 614.4353 does not apply. It does not say if the cap is for the total of the advances in the period.
- Code: the case gives all advances of the period, with this one, as one amount.
- Specification: LLIM-LIMIT is `review_required`, not `satisfied`. LLIM-MERGER-ADVANCE counts all advances of the period.

## Market value decline of United States obligations

Kind: gap
Status: deferred

- Text: 614.4358(b)(3) gives the institution 5 business days to bring a loan into conformance after the market value declines.
- Code: no rule for the 5 business days.
- Specification: no requirement. The duty occurs after the loan is made.

## Compliance at all times after the loan

Kind: gap
Status: deferred

- Text: 614.4360(a) and (d) require compliance at all times after the loan or lease is made.
- Code: the date of the loan only.
- Specification: LLIM-LIMIT tests the date of the loan only. Later monitoring is loan servicing.

## Guaranty agreements

Kind: gap
Status: deferred

- Text: 614.4358(b)(2) refers to the provisions of 614.4345. That section is not pinned.
- Code: reads the fact `agreement_under_614_4345`.
- Specification: LLIM-EXCLUSION-SYSTEM-GUARANTY reads a recorded fact that the agreement is under 614.4345. It does not test the agreement.

## Excluded borrowers

Kind: gap
Status: deferred

- Text: the definition of borrower in 614.4350(a) refers to section 1.7(b) of the Act and to subpart P. Neither is pinned.
- Code: reads the fact `borrower_complies_with_system_borrower_criteria`.
- Specification: LLIM-COVERAGE reads a recorded fact that the association or institution complies with the criteria.

## Underwriting standards

Kind: gap
Status: deferred

- Text: 614.4359(a)(1)(ii) refers to the standards of 614.4150. That section is not pinned.
- Code: reads the facts of the recorded analysis.
- Specification: LLIM-ABUNDANCE-OF-CAUTION reads the recorded analysis. It does not test the standards.

## Look-through notes and bank limits

Kind: gap
Status: deferred

- Text: 614.4359(a)(1)(iii) exempts look-through notes of banks for cooperatives and agricultural credit banks under 614.4357. That section is not pinned.
- Code: no rule for look-through notes.
- Specification: no requirement. The limits of a bank are out of scope. Open question: does an agricultural credit association with title III authority exist for which this exemption matters?
Decision (orchestrator, owner direction 2026-12-10): the limits of a bank, with the look-through note exemption, stay out of scope. The demonstration reviews an association loan against the association limit.

## Content of the limit base

Kind: gap
Status: deferred

- Text: 614.4351(a) builds the base from total capital under part 628, with adjustments.
- Code: reads the base as a fact.
- Specification: no requirement for the amount. The case gives the base. LLIM-LIMIT-BASE tests the date only.

## Attribution table and text differ

Kind: contradiction
Status: deferred

- Text: 614.4359(a)(2)(ii) says that operations are commingled when separation materially affects the economic survival of the operations and their ability to repay. Table 1 of 614.4359(c) says "repayment capacity" and does not name economic survival. The table also marks the abundance of caution case "No" and does not state the documentation condition of (a)(1)(ii).
- Code: follows paragraph (a).
- Specification: the requirements follow paragraph (a), not the table.

## Indirect liability and joint obligations

Kind: unclear
Status: applied

- Text: 614.4359(a)(1)(i) limits the attributed amount to the liability of the borrower. It does not say how to count a loan that two of these rules attribute.
- Code: each loan ID occurs one time. A case that lists one ID two times is not valid.
- Specification: one amount is counted one time. When control or interdependence also applies, the full loan is attributed. Open question: is this the practice of the institution?
Decision (orchestrator, owner direction 2026-12-10): yes. One amount is counted one time, and control or interdependence attributes the full loan.

## FCA administrative action

Kind: gap
Status: deferred

- Text: 614.4360(e) keeps the authority of the FCA to take administrative action.
- Code: no rule.
- Specification: no requirement. It is not a duty that a loan file can show.

## Institution limits

Kind: gap
Status: applied

- Text: the pinned sections set no internal limit that is lower than 15 percent and no policy for approval near the limit. The pack has no policy source.
- Code: no institution policy rule.
- Specification: no institution policy requirement. Open question: what internal hold limit does the institution use?
Decision (orchestrator, owner direction 2026-12-10): none below the regulation limit. The demonstration tests the 15 percent limit only.

## LLIM-COVERAGE

Kind: unclear
Status: deferred

- Text: 614.4350(a) excludes some associations and institutions from the definition of borrower.
- Code: when the case does not record the kind of borrower, the outcome is `unable_to_determine`.
- Specification: the list of `unable_to_determine` does not name an unrecorded kind of borrower. The code builds the reading that an absent fact is not a finding.

## LLIM-TOTAL-INCLUSIONS

Kind: unclear
Status: deferred

- Text: 614.4358(a) names the amounts of the total. It does not say how a loan file shows that its total holds them.
- Code: each item has the fact `in_total`. The total in the file must also be not less than the sum of the amounts up to the rule: own loans and the new amount, then purchased interests, then attributed loans. So one short total can fail more than one of these rules. The same applies to LLIM-PURCHASED-INTERESTS and LLIM-RELATED-DESIGNATION. An absent `in_total` is `unable_to_determine`.
- Specification: it says that the rule reads the list and the total in the file. It does not give a method.

## Charged-off amount with no recorded collectibility

Kind: unclear
Status: deferred

- Text: 614.4358(a)(1) leaves a charged-off amount out only to the extent that it is not legally collectible.
- Code: only a recorded `charged_off_not_legally_collectible` amount leaves the total.
- Specification: the same rule. It does not say what an absent fact means.

## Purchase with no purchased interest

Kind: unclear
Status: deferred

- Text: 614.4358(a)(2) puts purchased interests in the total.
- Code: a transaction of the kind `purchase` with an empty list of interests is `unable_to_determine` for LLIM-PURCHASED-INTERESTS.
- Specification: `does_not_apply` when the case records no purchased interest. It does not say what to do when the transaction is itself a purchase.

## More than one exclusion claim on one loan

Kind: unclear
Status: deferred

- Text: 614.4358(b) lets a portion of a loan be left out. It does not say if two portions can overlap.
- Code: only the largest claim on one loan counts. So the total can be too high, never too low.
- Specification: one amount is counted one time.

## Exclusion and liability on one loan

Kind: unclear
Status: applied

- Text: 614.4359(a)(1)(i) limits the attributed amount to the liability. It does not say how an excluded portion of that loan changes the liability.
- Code: the attributed amount is the smaller of the liability and the loan amount minus the excluded portion.
- Specification: silent. Open question: must the excluded portion reduce the liability amount?
Decision (orchestrator, owner direction 2026-12-10): it reduces the loan amount, not the liability. The attributed amount is the smaller of the liability and the loan amount minus the excluded portion.

## Failed exception or exclusion claim

Kind: unclear
Status: deferred

- Text: 614.4358(b) and 614.4359(a)(1)(ii) permit an exclusion or an exception. They do not require a claim.
- Code: a `not_satisfied` claim rule gives the compliance result `Non-Compliant`, also when the total keeps the amount and is within the limit.
- Specification: the outcome is `not_satisfied`. It does not give the compliance result.

## Date of the pack values

Kind: unclear
Status: deferred

- Text: the last amendment note in the pinned sections is of 2021-10-01 (614.4351).
- Code: the pack values start on that date. For an earlier date of the loan, the evaluator compares no percentage or period.
- Specification: silent.
