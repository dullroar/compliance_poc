---
gist: "Read me when: you review the gaps and open questions of the borrower eligibility regime."
---

# ELIG regime specification issues

An entry with the status `open` is a change that a later step must make. An entry with the status `deferred` is a duty or a question that this plan does not add to the evaluator.

## Other financing institutions

Kind: gap
Status: deferred

- Text: 12 CFR 613.3000(b) names "Farm Credit institutions that operate under titles I or II of the Act". The pinned files say nothing about loans that an other financing institution makes and discounts with a System institution.
- Code: follows the specification.
- Specification: ELIG-COVERAGE is `unable_to_determine` and the other rules run. Open question: which pinned text applies these eligibility rules to such a loan?
Decision (orchestrator, owner direction 2026-12-10): loans of other financing institutions stay outside the claim of this regime until their rules are pinned. ELIG-COVERAGE stays `unable_to_determine`, and the other rules run for information.

## Similar-entity participations and title III

Kind: gap
Status: deferred

- Text: subparts B and C of part 613 are not pinned. The plan puts them out of scope.
- Code: follows the specification.
- Specification: a similar-entity participation gives `unable_to_determine` for ELIG-COVERAGE and no other rule. The evaluator does not claim an exemption that it cannot quote. A title III loan is `does_not_apply`, because the quoted text covers titles I and II.

## Meaning of agricultural and aquatic terms

Kind: gap
Status: deferred

- Text: the pinned files do not define agricultural land, agricultural products, agricultural purpose, aquatic products or "regularly produces".
- Code: follows the specification.
- Specification: the case records these as facts. The evaluator does not decide them.

## ELIG-TOTAL-AGRICULTURAL and the measure of "primarily"

Kind: unclear
Status: deferred

- Text: 12 CFR 613.3005 says "primarily an agricultural loan" and gives no measure. It also does not say if "total credit" is this loan or all credit of the borrower.
- Code: follows the specification.
- Specification: the case records the finding of the lender. A reviewer confirms how the lender makes it.

## ELIG-NONFARM-PURPOSE and the preferred part-time farmer

Kind: contradiction
Status: deferred

- Text: 12 CFR 613.3005 finances "agricultural needs only" for an applicant whose business is essentially other than farming. It also gives a part-time farmer who supplements off-farm income credit for family needs "in the preferred position". One applicant can be both.
- Code: follows the specification.
- Specification: the more restrictive reading. The preferred position does not permit a need that is not agricultural when the business of the applicant is essentially other than farming. A reviewer confirms this.

## Conservative and restricted credit

Kind: gap
Status: deferred

- Text: 12 CFR 613.3005 asks for full credit to full-time farmers, "conservative credit" to others and "more restricted credit" for other requirements, and credit "to the extent of creditworthiness".
- Code: follows the specification.
- Specification: no requirement on the amount of credit. The pinned files give no number, and creditworthiness is underwriting.

## ELIG-PERSON-STATUS for service businesses and rural homeowners

Kind: unclear
Status: applied

- Text: the definition of "Person" in 12 CFR 613.3000(a)(3) applies to the subpart. 12 CFR 613.3020(a) and 613.3030 say "individual", not "person".
- Code: follows the specification.
- Specification: the status rule applies only to the bases `farmer`, `aquatic` and `processing_marketing`. Open question: must a service borrower or a rural homeowner also be a citizen or a lawfully admitted foreign national?
Decision (orchestrator, owner direction 2026-12-10): no. Sections 613.3020(a) and 613.3030 say "individual", so the status condition of the definition of a person is not applied to these two categories.

## ELIG-PM-ELIGIBILITY and the word "or" after path 4

Kind: unclear
Status: deferred

- Text: 12 CFR 613.3010(a)(1)-(3) end with "or". Paragraph (a)(4) ends with a period.
- Code: follows the specification.
- Specification: the five paths are alternatives. A borrower must meet one.

## Portfolio limits

Kind: gap
Status: deferred

- Text: processing and marketing loans to borrowers who supply less than 20 percent of the throughput, and rural home loans, have limits of 15 percent of outstanding loans (12 CFR 613.3010(b), 613.3030(d)).
- Code: follows the specification.
- Specification: no requirement. These are limits on the totals of institutions. One loan file does not show them.

## Reports and policies of the institution

Kind: gap
Status: deferred

- Text: the institution reports processing and marketing loans (12 CFR 613.3010(c)), and its board adopts a policy with procedures, also to encourage loans on path 4 and for portfolio limits and reports (12 CFR 613.3010(d)(2), (4), (5)).
- Code: follows the specification.
- Specification: no requirement. These are duties of the institution. The file duties of paragraphs (d)(1) and (d)(3) are requirements.

## Section 1.7(a) and section 8.0 of the Act are not pinned

Kind: gap
Status: deferred

- Text: 12 CFR 613.3020(c) names section 1.7(a) of the Act. 12 CFR 613.3030(a)(4)(i) names section 8.0.
- Code: follows the specification.
- Specification: the case records whether the lender operates under section 1.7(a). A home that relies on section 8.0 gives `review_required`.

## ELIG-RURAL-PRICE above the 75th percentile

Kind: unclear
Status: deferred

- Text: a value at or below the 75th percentile is deemed moderately priced. 12 CFR 613.3030(a)(4)(ii) does not say if a higher value can be "otherwise determined" to be moderately priced.
- Code: follows the specification.
- Specification: a higher value with a recorded determination and good data is `review_required`, never `satisfied`.

## ELIG-RURAL-ONE-HOME and a refinance

Kind: unclear
Status: deferred

- Text: "No borrower shall have a loan from the Farm Credit System on more than one rural home at any one time."
- Code: follows the specification.
- Specification: the case records the number of homes after this loan. A second loan on the same home counts as one home.

## ELIG-COVERAGE and a similar-entity participation under title III

Kind: unclear
Status: deferred

- Text: subparts B and C of part 613 are not pinned.
- Code: a recorded similar-entity participation gives `unable_to_determine` and no other rule, also when the title is III or the lender is a bank for cooperatives.
- Specification: it says `does_not_apply` for title III and `unable_to_determine` for a similar-entity participation. It does not say which one wins. The code uses the more restrictive reading.

## ELIG-PM-DOCUMENTATION and ELIG-PM-INTENT when path 1 is recorded and not shown

Kind: unclear
Status: deferred

- Text: the duties of 12 CFR 613.3010(d)(1) are for legal entities.
- Code: when the lender relies on path 1, the rules give `does_not_apply` only when the facts meet path 1. In all other cases they give `unable_to_determine`.
- Specification: `does_not_apply` when "the borrower is eligible under path 1". It does not say what a recorded path 1 gives when the facts do not meet it.

## A need that is not agricultural and credit for other requirements

Kind: unclear
Status: deferred

- Text: 12 CFR 613.3005 says "credit for other credit requirements" and "agricultural needs only".
- Code: one case fact, `includes_nonagricultural_credit`, for ELIG-TOTAL-AGRICULTURAL and ELIG-NONFARM-PURPOSE.
- Specification: the two requirements use different words for the fact. A reviewer confirms that they are one fact.

## A loan that did not close

Kind: unclear
Status: deferred

- Text: 12 CFR 613.3010(d)(1) says "at or before the time a loan is made".
- Code: the case must record `loan_closed: false`. A case with no closing date and no `loan_closed` fact gives `unable_to_determine`. A closing date with `loan_closed: false` also gives `unable_to_determine`.
- Specification: "With no closing, it reads only whether the documentation exists."

## ELIG-SERVICE-LIMIT with no fact about section 1.7(a)

Kind: unclear
Status: deferred

- Text: 12 CFR 613.3020(c) limits only the lenders that operate under section 1.7(a).
- Code: when each recorded use is a permitted use, the rule gives `satisfied`, also when the case does not record the section. The result does not depend on that fact.
- Specification: the same.

## Effective start of the pack values

Kind: gap
Status: deferred

- Text: the last amendment note in the pinned sections 613.3000 and 613.3010 is dated May 28, 2008. The note is the publication date, and the pinned files do not give an effective date.
- Code: `pack/thresholds.yaml` starts on 2008-05-28. For an earlier transaction date, a rule that compares a number gives `unable_to_determine`.
- Specification: no statement.

## Citations in code-written wording with no authority

Kind: unclear
Status: applied

- Decision needed: the owner of the specification must add the authority to the requirement, with a quote from a pinned source, or change the wording.
- Text: the record of the rule holds no authority for the paragraph that the wording cites. This entry makes no claim about the paragraph.
- Code: the code-written wording of `ELIG-SERVICE-LIMIT` cites section 1.7(a).
- Specification: no change.
- Decision (step r04): the rule message now cites no paragraph, because no pinned source holds section 1.7(a).
