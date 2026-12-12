---
gist: "Read me when: you review the gaps and open questions of the chartered territory regime."
---

# TERR regime specification issues

An entry with the status `open` is a change that a later step must make. An entry with the status `deferred` is a duty or a question that this plan does not add to the evaluator.

## No consumer purpose exemption

Kind: unclear
Status: applied

- Text: 12 CFR 614.4070 has no exemption for a loan purpose. It is about the financing of borrower operations. No paragraph holds a purpose test.
- Code: no code yet.
- Specification: TERR-COVERAGE does not read the loan purpose.
Answer (audit TERR-F13 review, 2026-12-11): closed as answered. The purpose of the loan does not remove a loan from the regime. Counsel confirms this answer.

## Loan purchases from the Federal Deposit Insurance Corporation

Kind: gap
Status: deferred

- Text: 614.4070(d) permits the purchase of loans from the FDIC for operations outside the territory. It requires notice to the Farm Credit System institution that serves the territory of the headquarters of the operation. Additional financing after the purchase must comply with paragraphs (a), (b) and (c). It refers to 614.4325(b)(3), which is not pinned.
- Code: no code yet.
- Specification: no requirement. The "Out of scope" section names loan purchases and 614.4070(d), and says that the regime does not review the notice duty of paragraph (d). Loan purchases and sales are out of scope. TERR-COVERAGE is `does_not_apply` for the purchase. Additional financing is a loan, and the other rules apply to it. Open question: does the institution buy such loans?
Decision (orchestrator, owner direction 2026-12-10): a purchase of loans stays outside this regime, so the evaluator does not need to know if the institution buys them. Additional financing is a loan and the rules apply to it.

## Loan participations and loan sales

Kind: gap
Status: deferred

- Text: the pinned section does not name participations. The regime scope leaves them out.
- Code: no code yet.
- Specification: TERR-COVERAGE is `does_not_apply`. This statement comes from the scope of the regime and not from the quoted text.
Answer (audit, part "Known issues review"): the pinned section speaks of financing, lending and loans made. It does not name participations or sales. 12 CFR 614.4325 and 614.4330 (not pinned) hold no notice or concurrence duty for them. 614.4325(c)(4) holds only a policy limit "to assure that service to the territory is not impeded". The scope stays as it is. Counsel confirms this answer.

## Time of notice and concurrence

Kind: unclear
Status: deferred

- Text: 614.4070(b) and (c)(1) make notice and concurrence conditions of the financing. They give no deadline.
- Code: no code yet.
- Specification: a notice or a concurrence after the date of the loan is `not_satisfied`. This is the more restrictive reading. For concurrence the text supports it ("only if the concurrence ... is obtained"; "If a loan is made ... shall obtain"). For notice the text gives no time: the date of the loan is a reading of the institution, and the specification says so in "Terms and order of the rules" and in TERR-PARTIAL-NOTICE. Counsel decides.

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

## Notice or concurrence not given before the loan is made

Kind: unclear
Status: open

- Text: 614.4070(b) says the institution "may finance the operations of a borrower ... provided notice is given to all Farm Credit institutions". 614.4070(b) says it "may lend ... only if the concurrence ... is obtained". 614.4070(c)(1) says "If a loan is made ... the lending institution shall obtain concurrence". Each duty is a condition of the financing. The text has no duty that is due before the loan is made.
- Code: a record "notice not given" or "concurrence not given" gives `not_satisfied` in all cases, also when the loan is not made yet.
- Specification: revision 4 changes "Terms and order of the rules" and the outcome lines of TERR-PARTIAL-NOTICE, TERR-PARTIAL-CONCURRENCE and TERR-OUTSIDE-CONCURRENCE. A planned date and a "not given" record before the loan is made now both give `unable_to_determine`.
Decision (plan author, owner accepted the default 2026-12-11): before the loan is made, a "not given" record is an open condition and the three rules give `unable_to_determine`. The loan is made when the date of the loan is recorded and is not after the date of the review. After the loan is made, "not given" is `not_satisfied`. Counsel confirms this answer. The next steps change the evaluator and the tests.

## Result mapping of the regime

Kind: unclear
Status: open

- Text: the regulation does not state how rule outcomes give a result. This is the contract between the specification and the code.
- Code: when TERR-COVERAGE is `unable_to_determine`, the classification and the compliance result are both Unable To Determine, also when a duty rule is `not_satisfied`. Otherwise `not_satisfied` gives Non-Compliant, `unable_to_determine` gives Potential Issue and the rest gives Compliant.
- Specification: "Result mapping" states the mapping. It replaces the old mapping, "Unable To Determine for a record with unknown coverage, also when a rule is `not_satisfied`", with suite convention S-1: a recorded failure with unknown coverage is Potential Issue with the status Unable To Determine. Suite convention S-3 does not apply, because each requirement has the mark V. A step of the evaluator changes the code.
Open question (audit TERR-F12): with the operations partly outside the territory and the headquarters not recorded, one of the two (b) rules must fail when an institution has neither notice nor concurrence. The specification keeps `unable_to_determine` for both rules, which is the more restrictive reading of the recorded facts. Counsel decides.

## What the record names

Kind: unclear
Status: open

- Text: 614.4070(b) requires notice only. 614.4070(c)(1) requires concurrence only. No paragraph requires both from one institution.
- Code: the record lists institutions without timely notice and without timely concurrence for every covered case, also for a rule that does not apply. A planned date is reported as a missing date. A missing fact has no institution ID. The finding of the lender that no institution provides similar credit is not in the record.
- Specification: "Terms and order of the rules" states what the record names: an institution only for a rule that applies; the institutions with an unrecorded or a planned notice or concurrence, each with its reason; the finding of the lender, as the finding of the lender. A step of the evaluator changes the code.
Open question (audit TERR-F10): the finding that no institution provides similar credit is an unverified statement of the lender. The review does not verify it. Counsel decides what base the examiner needs for it.

## Leases outside the chartered territory

Kind: gap
Status: applied

- Text: 12 CFR 616.6200 (pinned): "A System institution may make leases outside its chartered territory." The section holds no notice or concurrence duty.
- Code: `transaction_kind` has no value for a lease. A lease recorded as `loan` gets the duties of 614.4070. A lease with no `transaction_kind` gives `unable_to_determine`.
- Specification: revision 4 adds to TERR-COVERAGE the `does_not_apply` case "the transaction is a lease", with the quote of 616.6200 as a second authority. The "Out of scope" section names leases.
Decision (plan author, owner accepted the default 2026-12-11): a lease is a transaction that the regime does not cover. TERR-COVERAGE gives `does_not_apply` with the quote of 616.6200. The next steps change the evaluator. Counsel confirms this answer. The source text is pinned in `compliance_mcp/terr/pack/sources/12-cfr-616-6200.xml`.

## Notice and concurrence of all institutions in paragraph (b)

Kind: unclear
Status: deferred

- Text: 614.4070(b) sentence 2 says "the concurrence of Farm Credit institutions providing similar credit". It has no "all". Sentence 1 and (c)(1) say "all".
- Code: no code yet.
- Specification: TERR-PARTIAL-CONCURRENCE needs the concurrence of each listed institution. This is the more restrictive reading. Counsel decides.

## Operations of the borrower and operations financed

Kind: unclear
Status: deferred

- Text: 614.4070(c)(1) says "an eligible borrower whose operations are conducted wholly outside", that is, the operations of the borrower. The lead-in of (c) says "finance eligible borrower operations conducted wholly outside".
- Code: no code yet.
- Specification: the specification reads the financed operations. A borrower with other operations in the territory and a financed operation wholly outside needs concurrence under (c)(1). This is the more restrictive reading. Counsel decides. See also "Headquarters in the territory and operations wholly outside it".

## Meaning of similar credit

Kind: unclear
Status: deferred

- Text: the pinned text does not define "similar credit".
- Code: no code yet.
- Specification: the case gives the list of institutions that provide similar credit as a fact. The regime does not decide which institution provides similar credit.

## Definitions of the Act and of association

Kind: gap
Status: deferred

- Text: 12 CFR part 619 defines "the Act" and "association" (619.9050, not pinned). The heading of 614.4070 gives the six kinds of institution.
- Code: no code yet.
- Specification: this is a note only. TERR-COVERAGE does not need the definitions.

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
