---
gist: "Read me when: you review the gaps and open questions of the borrower eligibility regime."
---

# ELIG regime specification issues

An entry with the status `open` is a change that a later step must make. An entry with the status `deferred` is a duty or a question that this plan does not add to the evaluator.

## Other financing institutions

Kind: gap
Status: deferred

- Text: 12 CFR 613.3000(b) names "Farm Credit institutions that operate under titles I or II of the Act". The pinned files say nothing about loans that an other financing institution makes and discounts with a System institution.
- Code: no code yet.
- Specification: ELIG-COVERAGE is `unable_to_determine` and the other rules run. Open question: which pinned text applies these eligibility rules to such a loan?

## Similar-entity participations and title III

Kind: gap
Status: deferred

- Text: subparts B and C of part 613 are not pinned. The plan puts them out of scope.
- Code: no code yet.
- Specification: a similar-entity participation gives `unable_to_determine` for ELIG-COVERAGE and no other rule. The evaluator does not claim an exemption that it cannot quote. A title III loan is `does_not_apply`, because the quoted text covers titles I and II.

## Meaning of agricultural and aquatic terms

Kind: gap
Status: deferred

- Text: the pinned files do not define agricultural land, agricultural products, agricultural purpose, aquatic products or "regularly produces".
- Code: no code yet.
- Specification: the case records these as facts. The evaluator does not decide them.

## ELIG-TOTAL-AGRICULTURAL and the measure of "primarily"

Kind: unclear
Status: deferred

- Text: 12 CFR 613.3005 says "primarily an agricultural loan" and gives no measure. It also does not say if "total credit" is this loan or all credit of the borrower.
- Code: no code yet.
- Specification: the case records the finding of the lender. A reviewer confirms how the lender makes it.

## ELIG-NONFARM-PURPOSE and the preferred part-time farmer

Kind: contradiction
Status: deferred

- Text: 12 CFR 613.3005 finances "agricultural needs only" for an applicant whose business is essentially other than farming. It also gives a part-time farmer who supplements off-farm income credit for family needs "in the preferred position". One applicant can be both.
- Code: no code yet.
- Specification: the more restrictive reading. The preferred position does not permit a need that is not agricultural when the business of the applicant is essentially other than farming. A reviewer confirms this.

## Conservative and restricted credit

Kind: gap
Status: deferred

- Text: 12 CFR 613.3005 asks for full credit to full-time farmers, "conservative credit" to others and "more restricted credit" for other requirements, and credit "to the extent of creditworthiness".
- Code: no code yet.
- Specification: no requirement on the amount of credit. The pinned files give no number, and creditworthiness is underwriting.

## ELIG-PERSON-STATUS for service businesses and rural homeowners

Kind: unclear
Status: deferred

- Text: the definition of "Person" in 12 CFR 613.3000(a)(3) applies to the subpart. 12 CFR 613.3020(a) and 613.3030 say "individual", not "person".
- Code: no code yet.
- Specification: the status rule applies only to the bases `farmer`, `aquatic` and `processing_marketing`. Open question: must a service borrower or a rural homeowner also be a citizen or a lawfully admitted foreign national?

## ELIG-PM-ELIGIBILITY and the word "or" after path 4

Kind: unclear
Status: deferred

- Text: 12 CFR 613.3010(a)(1)-(3) end with "or". Paragraph (a)(4) ends with a period.
- Code: no code yet.
- Specification: the five paths are alternatives. A borrower must meet one.

## Portfolio limits

Kind: gap
Status: deferred

- Text: processing and marketing loans to borrowers who supply less than 20 percent of the throughput, and rural home loans, have limits of 15 percent of outstanding loans (12 CFR 613.3010(b), 613.3030(d)).
- Code: no code yet.
- Specification: no requirement. These are limits on the totals of institutions. One loan file does not show them.

## Reports and policies of the institution

Kind: gap
Status: deferred

- Text: the institution reports processing and marketing loans (12 CFR 613.3010(c)), and its board adopts a policy with procedures, also to encourage loans on path 4 and for portfolio limits and reports (12 CFR 613.3010(d)(2), (4), (5)).
- Code: no code yet.
- Specification: no requirement. These are duties of the institution. The file duties of paragraphs (d)(1) and (d)(3) are requirements.

## Section 1.7(a) and section 8.0 of the Act are not pinned

Kind: gap
Status: deferred

- Text: 12 CFR 613.3020(c) names section 1.7(a) of the Act. 12 CFR 613.3030(a)(4)(i) names section 8.0.
- Code: no code yet.
- Specification: the case records whether the lender operates under section 1.7(a). A home that relies on section 8.0 gives `review_required`.

## ELIG-RURAL-PRICE above the 75th percentile

Kind: unclear
Status: deferred

- Text: a value at or below the 75th percentile is deemed moderately priced. 12 CFR 613.3030(a)(4)(ii) does not say if a higher value can be "otherwise determined" to be moderately priced.
- Code: no code yet.
- Specification: a higher value with a recorded determination and good data is `review_required`, never `satisfied`.

## ELIG-RURAL-ONE-HOME and a refinance

Kind: unclear
Status: deferred

- Text: "No borrower shall have a loan from the Farm Credit System on more than one rural home at any one time."
- Code: no code yet.
- Specification: the case records the number of homes after this loan. A second loan on the same home counts as one home.
