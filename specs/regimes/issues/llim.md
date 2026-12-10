---
gist: "Read me when: you review the gaps and open questions of the lending and leasing limit regime."
---

# LLIM regime specification issues

An entry with the status `open` is a change that a later step must make. An entry with the status `deferred` is a duty or a question that this plan does not add to the evaluator.

## No consumer purpose exemption

Kind: unclear
Status: deferred

- Text: the pinned sections have no exemption for an agricultural or business purpose. 12 CFR 614.4353 applies to each loan of a direct lender association to a borrower.
- Code: no code yet.
- Specification: LLIM-COVERAGE does not read the loan purpose.

## Grandfathered loans

Kind: gap
Status: deferred

- Text: 12 CFR 614.4360(a) and (d) except loans and leases under 614.4361. That section is not pinned.
- Code: no code yet.
- Specification: LLIM-LIMIT does not except a loan as grandfathered. An old amount stays in the total. Open question: can an advance under a grandfathered commitment exceed the limit?

## Exemptions from 12 CFR 615.5090

Kind: gap
Status: deferred

- Text: 12 CFR 614.4360(a) and (b) say that a violating loan complies with 615.5090, with exemptions for a decline in permanent capital (b)(1) and for advances on a commitment that was within the limit when it was made (b)(2). 615.5090 is not pinned.
- Code: no code yet.
- Specification: no requirement. Section 615.5090 is about the treatment of the loan after it is made. LLIM-LIMIT gives no exemption for (b)(2).

## Advance on an earlier commitment

Kind: unclear
Status: deferred

- Text: 614.4350(c) says that an advance of new funds makes a loan. 614.4353 prohibits a loan over the limit. 614.4360(b)(2) exempts an advance on a commitment that was within the limit only from 615.5090, not expressly from 614.4353.
- Code: no code yet.
- Specification: LLIM-LIMIT reads this strictly: such an advance over the limit is `not_satisfied`.

## Extension after a merger

Kind: unclear
Status: deferred

- Text: 614.4360(b) names an exemption from 615.5090. Paragraph (b)(3) also permits an extension or renewal for 1 year. It does not say that 614.4353 does not apply. It does not say if the cap is for the total of the advances in the period.
- Code: no code yet.
- Specification: LLIM-LIMIT is `review_required`, not `satisfied`. LLIM-MERGER-ADVANCE counts all advances of the period.

## Market value decline of United States obligations

Kind: gap
Status: deferred

- Text: 614.4358(b)(3) gives the institution 5 business days to bring a loan into conformance after the market value declines.
- Code: no code yet.
- Specification: no requirement. The duty occurs after the loan is made.

## Compliance at all times after the loan

Kind: gap
Status: deferred

- Text: 614.4360(a) and (d) require compliance at all times after the loan or lease is made.
- Code: no code yet.
- Specification: LLIM-LIMIT tests the date of the loan only. Later monitoring is loan servicing.

## Guaranty agreements

Kind: gap
Status: deferred

- Text: 614.4358(b)(2) refers to the provisions of 614.4345. That section is not pinned.
- Code: no code yet.
- Specification: LLIM-EXCLUSION-SYSTEM-GUARANTY reads a recorded fact that the agreement is under 614.4345. It does not test the agreement.

## Excluded borrowers

Kind: gap
Status: deferred

- Text: the definition of borrower in 614.4350(a) refers to section 1.7(b) of the Act and to subpart P. Neither is pinned.
- Code: no code yet.
- Specification: LLIM-COVERAGE reads a recorded fact that the association or institution complies with the criteria.

## Underwriting standards

Kind: gap
Status: deferred

- Text: 614.4359(a)(1)(ii) refers to the standards of 614.4150. That section is not pinned.
- Code: no code yet.
- Specification: LLIM-ABUNDANCE-OF-CAUTION reads the recorded analysis. It does not test the standards.

## Look-through notes and bank limits

Kind: gap
Status: deferred

- Text: 614.4359(a)(1)(iii) exempts look-through notes of banks for cooperatives and agricultural credit banks under 614.4357. That section is not pinned.
- Code: no code yet.
- Specification: no requirement. The limits of a bank are out of scope. Open question: does an agricultural credit association with title III authority exist for which this exemption matters?

## Content of the limit base

Kind: gap
Status: deferred

- Text: 614.4351(a) builds the base from total capital under part 628, with adjustments.
- Code: no code yet.
- Specification: no requirement for the amount. The case gives the base. LLIM-LIMIT-BASE tests the date only.

## Attribution table and text differ

Kind: contradiction
Status: deferred

- Text: 614.4359(a)(2)(ii) says that operations are commingled when separation materially affects the economic survival of the operations and their ability to repay. Table 1 of 614.4359(c) says "repayment capacity" and does not name economic survival. The table also marks the abundance of caution case "No" and does not state the documentation condition of (a)(1)(ii).
- Code: no code yet.
- Specification: the requirements follow paragraph (a), not the table.

## Indirect liability and joint obligations

Kind: unclear
Status: deferred

- Text: 614.4359(a)(1)(i) limits the attributed amount to the liability of the borrower. It does not say how to count a loan that two of these rules attribute.
- Code: no code yet.
- Specification: one amount is counted one time. When control or interdependence also applies, the full loan is attributed. Open question: is this the practice of the institution?

## FCA administrative action

Kind: gap
Status: deferred

- Text: 614.4360(e) keeps the authority of the FCA to take administrative action.
- Code: no code yet.
- Specification: no requirement. It is not a duty that a loan file can show.

## Institution limits

Kind: gap
Status: deferred

- Text: the pinned sections set no internal limit that is lower than 15 percent and no policy for approval near the limit. The pack has no policy source.
- Code: no code yet.
- Specification: no institution policy requirement. Open question: what internal hold limit does the institution use?
