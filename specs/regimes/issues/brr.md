---
gist: "Read me when: you review the gaps and open questions of the Farm Credit borrower rights regime."
---

# BRR regime specification issues

An entry with the status `open` is a change that a later step must make. An entry with the status `deferred` is a duty or a question that this plan does not add to the evaluator.

## Section 617.7135 is not pinned

Kind: gap
Status: deferred

- Text: 12 CFR 617.7120(b) names "§§ 617.7130 and 617.7135". The pack does not pin 617.7135.
- Code: no code yet.
- Specification: no requirement from 617.7135. BRR-EIR-FORM tests the ban on unrelated information with the quoted words only. Open question: which disclosures does 617.7135 require, and does a loan file at origination show them?
Decision (orchestrator, owner direction 2026-12-10): the disclosures of 617.7135 stay out of scope until that section is pinned. No rule is written without its text.

## Section 617.7015 is not pinned

Kind: gap
Status: deferred

- Text: 12 CFR 617.7010(b) permits a waiver "in connection with a loan sale as provided in § 617.7015". The pack does not pin 617.7015.
- Code: no code yet.
- Specification: BRR-WAIVER-PERMITTED gives `review_required` for a waiver that relies on a loan sale.

## Section 4.14A(a)(6) of the Act is not pinned

Kind: gap
Status: deferred

- Text: 12 CFR 617.7010(c) limits the syndication waiver to lenders that this part of the Act does not require to give borrower rights. The pack does not pin the Act.
- Code: no code yet.
- Specification: the case records as a fact whether the Act otherwise requires borrower rights. The evaluator does not decide it.

## BRR-RATE-REVIEW-NOTICE and the Truth in Lending Act

Kind: unclear
Status: deferred

- Text: 12 CFR 617.7100(a) requires the disclosures of "subparts B and C" for loans not subject to the Truth in Lending Act. 12 CFR 617.7200 requires notice to "each borrower". The pinned files do not say which sections are in subpart C.
- Code: no code yet.
- Specification: the more restrictive reading. The rate review notice applies also to a loan that is subject to the Truth in Lending Act. A reviewer confirms this.

## BRR-COVERAGE for a borrower that is not a farmer or rancher

Kind: unclear
Status: applied

- Text: the definition of "Loan" in 12 CFR 617.7000 names farmers, ranchers, and producers or harvesters of aquatic products. It also names basic processing and marketing that relates to their operations. The pinned files say nothing about other borrowers of a System institution, for example a rural home borrower or a farm-related business.
- Code: no code yet.
- Specification: `does_not_apply` for a borrower that is not of a covered kind. Open question: does another rule give such a borrower these rights?
Decision (orchestrator, owner direction 2026-12-10): the regime follows the pinned definition of a loan, so BRR-COVERAGE stays `does_not_apply` for such a borrower. The demonstration reads no other rule into it.

## BRR-DECISION-NOTICE period for prompt notice

Kind: gap
Status: deferred

- Text: "as quickly as possible" and "prompt written notice". The pinned files give no number of days.
- Code: no code yet.
- Specification: a notice on the decision date is `satisfied`. A later notice is `review_required`. BRR-CRC-DECISION does the same for "promptly". The institution can set a number of days. That needs a policy file in the pack, which the pack does not have. The duty to decide as quickly as possible has no separate rule.

## BRR-ADVERSE-DECISION incomplete applications and other terms

Kind: unclear
Status: deferred

- Text: a loan application is complete when the lender receives all the information that it normally uses (12 CFR 617.7000). The definition of an adverse credit decision names a refusal and a lower amount only.
- Code: no code yet.
- Specification: the rule reads each recorded decision, also on an application that is not recorded as complete. An approval of the full amount on other terms (rate, term, collateral) is not an adverse credit decision. A reviewer confirms this.

## BRR-CRC review request after the 30-day period

Kind: unclear
Status: deferred

- Text: the notice states that a written request must be made within 30 days after receipt (12 CFR 617.7300(c)). The pinned files do not say what the lender does with a late request or an oral request.
- Code: no code yet.
- Specification: the CRC rules test each review that the case records, also a late one. The evaluator does not decide if a request was in time.

## Rate review and explanation on request

Kind: gap
Status: deferred

- Text: at the request of a borrower, the lender reviews the rate, explains the basis in writing and explains how to improve the credit status (12 CFR 617.7200(a)-(c)).
- Code: no code yet.
- Specification: no requirement. The request normally comes after closing and is close to loan pricing and servicing.

## Other CRC duties

Kind: gap
Status: deferred

- Text: the board establishes the committees, and the committee reviews only on request and has the final authority (12 CFR 617.7305). The applicant can appear in person with counsel, submit evidence and get a copy of each independent collateral evaluation that the lender used (12 CFR 617.7310(b)-(c)). The applicant contracts with an evaluator within 30 days and pays, and the committee considers the result (12 CFR 617.7310(d)(2)-(3)).
- Code: no code yet.
- Specification: no requirement, to keep the regime small. The notice rules test that the applicant is told of the right to appear. Duties of the applicant are not duties of the lender. A later revision can add the right to appear and the copy of the evaluations.

## Effective interest rate policies

Kind: gap
Status: deferred

- Text: the lender establishes policies and procedures for the disclosures and for major assumptions, for example the allocation of stock cost and charges among loans (12 CFR 617.7125(c)).
- Code: no code yet.
- Specification: no requirement. This is a duty of the institution, not a fact of one loan file.

## Paper notices for a primary residence

Kind: gap
Status: deferred

- Text: electronic communication is not permitted for a notice of default, acceleration, repossession, foreclosure, eviction or the right to cure when a primary residence secures the loan (12 CFR 617.7005).
- Code: no code yet.
- Specification: no requirement. These notices are loan servicing.

## BRR-EIR-TIMING for an existing borrower with no recorded event

Kind: unclear
Status: deferred

- Text: 12 CFR 617.7105(a) sets closing as the last day for each loan. Paragraph (b)(1) names three events for an existing borrower.
- Code: when the case records that none of the three events occurred, and records that the transaction is not an advance under a contract for future advances, the closing date is the last day. When an event occurred, the earliest event date is the last day. A late disclosure against one recorded event date is `not_satisfied`, also when another event is not recorded.
- Specification: it does not say which day applies to an existing borrower with no event. The code builds the more restrictive reading.

## A disclosure or notice recorded as not provided, with other facts

Kind: unclear
Status: deferred

- Text: none.
- Code: when the case records that a disclosure or a notice was not provided, the code does not use its date. For the effective interest rate disclosure it also does not use its content. When the loan did not close, the rules give `unable_to_determine`. The same applies to a meeting date of information when the case records that the applicant was not informed.
- Specification: silent on facts that are in conflict.

## BRR-WAIVER-PERMITTED when two paths are open

Kind: unclear
Status: deferred

- Text: 12 CFR 617.7010(b)-(c).
- Code: when the loan sale path is recorded and the other paths are not shown to apply, the outcome is `review_required`, also when a syndication fact is not recorded.
- Specification: `review_required` for a waiver that relies on a loan sale. It does not say which outcome wins over `unable_to_determine`.

## BRR-CRC-DECISION with a notice dated before the decision

Kind: unclear
Status: deferred

- Text: 12 CFR 617.7310(e) says to notify after the decision.
- Code: `unable_to_determine`, because the two dates are in conflict.
- Specification: silent.

## BRR-CRC-RECORD when no decision date is recorded

Kind: unclear
Status: deferred

- Text: 12 CFR 617.7315 requires the disposition of each review.
- Code: a meeting occurred when the case records a decision date or a meeting date on or before the review date. With no meeting date and no decision date, the rule is `unable_to_determine`. With no decision date after the 30-day decision period, the rule is also `unable_to_determine`.
- Specification: a disposition is due after a decision. It does not say how the case shows that no decision exists.

## BRR day counts have no pinned effective date

Kind: gap
Status: deferred

- Text: the pinned sections name Federal Register dates only. The latest is Dec. 22, 2009 (12 CFR 617.7130).
- Code: `pack/thresholds.yaml` starts its window on that date. For an earlier application date, the rules that use a day count or the number of evaluators do not give `satisfied` on that count. A failure that needs no count is still `not_satisfied`.
- Specification: silent. A reviewer confirms the start date.

## Distressed loan rights

Kind: gap
Status: deferred

- Text: the pinned definitions name restructuring, distressed loans, foreclosure and independent evaluators. The denial of a restructuring application is also an adverse credit decision (12 CFR 617.7000).
- Code: no code yet.
- Specification: no requirement. Restructuring is loan servicing and is out of scope.

## Citations in code-written wording with no authority

Kind: unclear
Status: applied

- Decision needed: the owner of the specification must add the authority to the requirement, with a quote from a pinned source, or change the wording.
- Text: the record of the rule holds no authority for the paragraph that the wording cites. This entry makes no claim about the paragraph.
- Code: the code-written wording of `BRR-EIR-ADJUSTABLE` cites 12 CFR 617.7130(b).
- Specification: no change.
- Decision (step r04): the requirement has each cited paragraph as an authority with a verified quote.
