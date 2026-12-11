---
gist: "Read me when: you review the gaps and open questions of the chartered territory regime."
---

# TERR regime specification issues

An entry with the status `open` is a change that a later step must make. An entry with the status `deferred` is a duty or a question that this plan does not add to the evaluator.

## No consumer purpose exemption

Kind: unclear
Status: deferred

- Text: 12 CFR 614.4070 has no exemption for a loan purpose. It is about the financing of borrower operations.
- Code: no code yet.
- Specification: TERR-COVERAGE does not read the loan purpose.

## Loan purchases from the Federal Deposit Insurance Corporation

Kind: gap
Status: deferred

- Text: 614.4070(d) permits the purchase of loans from the FDIC for operations outside the territory. It requires notice to the Farm Credit System institution that serves the territory of the headquarters of the operation. Additional financing after the purchase must comply with paragraphs (a), (b) and (c). It refers to 614.4325(b)(3), which is not pinned.
- Code: no code yet.
- Specification: no requirement. Loan purchases and sales are out of scope. TERR-COVERAGE is `does_not_apply` for the purchase. Additional financing is a loan, and the other rules apply to it. Open question: does the institution buy such loans?
Decision (orchestrator, owner direction 2026-12-10): a purchase of loans stays outside this regime, so the evaluator does not need to know if the institution buys them. Additional financing is a loan and the rules apply to it.

## Loan participations and loan sales

Kind: gap
Status: deferred

- Text: the pinned section does not name participations. The regime scope leaves them out.
- Code: no code yet.
- Specification: TERR-COVERAGE is `does_not_apply`. This statement comes from the scope of the regime and not from the quoted text.

## Time of notice and concurrence

Kind: unclear
Status: deferred

- Text: 614.4070(b) and (c)(1) make notice and concurrence conditions of the financing. They give no deadline.
- Code: no code yet.
- Specification: a notice or a concurrence after the date of the loan is `not_satisfied`. This is the more restrictive reading.

## Form of notice and concurrence

Kind: gap
Status: deferred

- Text: the pinned section gives no form, no content, no response period and no rule for an institution that does not answer or refuses.
- Code: no code yet.
- Specification: the rules read recorded facts. A concurrence that is not recorded is not a concurrence.

## Notice or concurrence dated after the review

Kind: unclear
Status: applied

- Text: 614.4070(b) and (c)(1) make notice and concurrence conditions of the financing. A planned notice or concurrence does not meet them.
- Code: a notice date or a concurrence date after the date of the review, but not after the date of the loan, gives `unable_to_determine`. A date after the date of the loan stays `not_satisfied`.
- Specification: "Terms and order of the rules" now states this.

## No institution provides similar credit

Kind: unclear
Status: applied

- Text: 614.4070(b) and (c)(1) name all Farm Credit institutions that provide similar credit in the territories. They do not say what to do when there is none.
- Code: no code yet.
- Specification: an empty list is `unable_to_determine`. Open question: can the institution record a finding that no institution provides similar credit?
Decision (orchestrator, owner direction 2026-12-10): yes. With the recorded finding and no listed institution there is nobody to notify or to ask, so the notice and concurrence rules are `does_not_apply`. An empty list without the finding stays `unable_to_determine`.

## Significant shift in loan volume

Kind: unclear
Status: applied

- Text: 614.4070(c) does not define a significant shift. The pack has no policy source.
- Code: no code yet.
- Specification: TERR-OUTSIDE-VOLUME-SHIFT reads the determination of the lender. It sets no threshold. Open question: which measure and limit does the institution use?
Decision (orchestrator, owner direction 2026-12-10): the lender uses its own measure and records the determination, and the evaluator reads it. The demonstration institution sets no numeric limit, because the regulation gives none.

## Whose policies must authorize the loan

Kind: unclear
Status: deferred

- Text: 614.4070(c) says "the policies of the bank and/or association involved".
- Code: no code yet.
- Specification: TERR-OUTSIDE-POLICY reads one recorded fact for the policies of the institutions involved. It does not test the policy of each one separately.

## Headquarters in the territory and operations wholly outside it

Kind: unclear
Status: deferred

- Text: 614.4070(b) is about operations partly outside the territory. Paragraph (c) is about operations wholly outside it and does not name the headquarters.
- Code: no code yet.
- Specification: operations wholly outside the territory are under paragraph (c), also when the headquarters is in the territory.

## Territory of the chartered institution

Kind: gap
Status: deferred

- Text: the pinned section does not define the chartered territory, the headquarters of a borrower or where an operation is conducted. The charters are not pinned.
- Code: no code yet.
- Specification: the case gives the location of the operations and of the headquarters as facts.

## Eligible borrower operations

Kind: gap
Status: deferred

- Text: 614.4070 permits the financing of eligible borrower operations. The eligibility rules are not pinned for this regime.
- Code: no code yet.
- Specification: no requirement. The regime `elig` decides eligibility.

## Monitoring of the portfolio

Kind: gap
Status: deferred

- Text: 614.4070(c)(2) requires that the lender monitors the number and volume of out-of-territory loans.
- Code: no code yet.
- Specification: TERR-OUTSIDE-MONITORING reads only that the loan is in the monitoring. It does not test the reports or their frequency, which one loan file cannot show.
