---
gist: "Read me when: you review the gaps and open questions of the Military Lending Act regime."
---

# MLA regime specification issues

An entry with the status `open` is a change that a later step must make. An entry with the status `deferred` is a duty or a question that this plan does not add to the evaluator.

## Regulation Z meanings and exemptions are not pinned

Kind: gap
Status: deferred

- Text: 32 CFR 232.3(f)(2)(iv) removes a transaction that is exempt for the purposes of Regulation Z. 232.3(d), (n), (q) and (s) take "open-end credit", "finance charge" and other words from Regulation Z. The pinned files of this regime do not hold Regulation Z.
- Code: the evaluator follows the specification.
- Specification: MLA-COVERAGE-EXCEPTION reads the recorded Regulation Z result. A loan for an agricultural or business purpose is removed by MLA-COVERAGE-PURPOSE, from the words of 232.3(f)(1).

## MLA-RATE-CAP: a split word in the pinned statute

Kind: error
Status: deferred

- Text: the pinned file of 10 U.S.C. 987 has a page marker inside the word "annual" in subsection (b). The text of the checker does not have the word whole.
- Code: the evaluator follows the specification.
- Specification: the quote of 10 U.S.C. 987(b) starts after that word. The quote of 32 CFR 232.4(b) states the full duty.

## MLA-COVERAGE-PURPOSE: primary purpose of a farm loan

Kind: unclear
Status: applied

- Text: 232.3(f)(1) uses "primarily for personal, family, or household purposes". It gives no test of the primary purpose.
- Code: the evaluator follows the specification.
- Specification: the case records the primary purpose. When it is not recorded, the outcome is `unable_to_determine`. Open question: how does the institution decide the primary purpose of a loan to a family farm?
Decision (orchestrator, owner direction 2026-12-10): the use of the largest part of the proceeds decides it, and the lender records it. A loan to produce agricultural products has an agricultural purpose and is not consumer credit.

## MLA-COVERAGE-EXCEPTION: purchase credit with other money

Kind: unclear
Status: deferred

- Text: 232.3(f)(2)(ii) and (iii) remove a transaction "expressly intended to finance the purchase" when the purchased property secures it. The text does not say what applies when the credit also gives money for another purpose.
- Code: the evaluator follows the specification.
- Specification: the more restrictive reading. The outcome is `unable_to_determine`, so the duties are evaluated.

## MLA-COVERAGE: creditor

Kind: gap
Status: deferred

- Text: 232.3(i) defines a creditor as a person engaged in the business of extending consumer credit, with the transaction standard of Regulation Z for extensions to covered borrowers, or an assignee. The standard is not pinned.
- Code: the evaluator follows the specification.
- Specification: no requirement. The evaluator treats the institution as a creditor. This is the more restrictive reading.

## MLA-COVERAGE-BORROWER: dependent

Kind: gap
Status: deferred

- Text: 232.3(g)(3) names the persons of 10 U.S.C. 1072(2)(A), (D), (E) and (I). That section is not pinned.
- Code: the evaluator follows the specification.
- Specification: the case records whether a borrower is a dependent. The evaluator does not decide it from a family relation.

## MLA-COVERAGE-BORROWER: paragraph reference in 232.3(g)(4)

Kind: error
Status: deferred

- Text: 232.3(g)(4) refers to "a dependent (as defined in paragraph (g)(2) of this section)". Paragraph (g)(3) defines "dependent".
- Code: the evaluator follows the specification.
- Specification: not used by a rule. At origination only the status on the obligation date counts. The end of a covered status after that date is a servicing event.

## MLA-STATUS-SAFE-HARBOR: own method

Kind: unclear
Status: deferred

- Text: 232.5(a) permits a creditor to apply its own method. 232.5(b) gives the conclusive safe harbor. The text does not say how much weight a result of an own method has.
- Code: the evaluator follows the specification.
- Specification: the more restrictive reading. A result of an own method is not conclusive (`review_required`), and it does not alone give `does_not_apply` in MLA-COVERAGE-BORROWER.

## MLA-PROHIBIT-ROLLOVER: the statute has no limit to payday-type lenders

Kind: contradiction
Status: deferred

- Text: 10 U.S.C. 987(e)(1) makes a refinance by the same creditor unlawful for any creditor. 32 CFR 232.8(a) limits "creditor" for this paragraph to a payday-type lender that is not a bank, savings association or credit union. 10 U.S.C. 987(i)(5) and (h)(2)(D) give the definition of "creditor" to the regulation.
- Code: the evaluator follows the specification.
- Specification: follows 232.8(a), because the statute gives the definition to the regulation. This is not the more restrictive reading of the statute words. A reviewer must confirm it.

## MLA-PROHIBIT-ACCOUNT-ACCESS: exceptions that the statute does not have

Kind: unclear
Status: deferred

- Text: 32 CFR 232.8(e) permits three uses of account access when the MAPR is within the limit. 10 U.S.C. 987(e)(5) has no such words.
- Code: the evaluator follows the specification.
- Specification: follows 232.8(e).

## MLA-PROHIBIT-VEHICLE-TITLE: a Farm Credit institution

Kind: unclear
Status: applied

- Text: 232.8(a) and (f) exclude a person chartered or licensed "as a bank, savings association, or credit union". The text does not name a Farm Credit System institution.
- Code: the evaluator follows the specification.
- Specification: the exclusion applies only when the case records one of the three charters. Open question: does the institution hold that one of these words includes its charter?
Decision (orchestrator, owner direction 2026-12-10): no. A Farm Credit System charter is not one of the three that the text names, so the ban applies to the institution.

## Regulation Z disclosures under 232.6(a)(2)

Kind: gap
Status: deferred

- Text: 232.6(a)(2) requires each disclosure of Regulation Z, only in accordance with Regulation Z. 10 U.S.C. 987(c)(2) presents the disclosures under the terms of that regulation.
- Code: the evaluator follows the specification.
- Specification: no requirement. The regimes of Regulation Z decide those disclosures.

## New disclosures on a refinance or renewal

Kind: gap
Status: deferred

- Text: 232.6(e) requires new disclosures only when the transaction is a new transaction that needs disclosures under Regulation Z. 232.6(b)(1) does not require the statement and the payment description more than once.
- Code: the evaluator follows the specification.
- Specification: no requirement. The evaluator reviews one new transaction at origination. A case for a refinance that is not a new transaction can give a result that is too strict.

## Open-end fee in a billing cycle with no balance

Kind: gap
Status: deferred

- Text: 232.4(c)(2)(ii)(B) permits no fee in a billing cycle with no balance, except a participation fee of not more than $100 per annum or a bona fide participation fee.
- Code: the evaluator follows the specification.
- Specification: no requirement. A billing cycle is after the origination, so it is loan servicing.

## MAPR calculation and bona fide fee tests

Kind: gap
Status: deferred

- Text: 232.4(c)(2) gives the method of calculation. 232.4(d)(3) and (4) give the tests for a bona fide credit card fee.
- Code: the evaluator follows the specification.
- Specification: the case gives the MAPR. A bona fide fee gives `review_required` in MLA-MAPR-CHARGES.

## Preemption and State law

Kind: gap
Status: deferred

- Text: 232.7 and 10 U.S.C. 987(d) preempt inconsistent law, keep greater State protection and forbid different treatment under State law. The pinned files hold no State law.
- Code: the evaluator follows the specification.
- Specification: no requirement. MLA-CHARGES-AGREED reads the recorded result of the check that law permits each charge.

## Penalties and remedies

Kind: gap
Status: deferred

- Text: 10 U.S.C. 987(f) makes a prohibited contract void and gives penalties and civil liability, with a bona fide error defense.
- Code: the evaluator follows the specification.
- Specification: no requirement. These are results of a violation, not duties that a loan file shows at origination.

## MLA-STATUS-SAFE-HARBOR: date of the check for a firm offer

Kind: unclear
Status: applied

- Decision needed: counsel must say how near to the offer date the check can be.
- Text: 232.5(b)(3)(iii) permits the determination at the time the creditor "develops or processes" a firm offer. It gives no number of days for the check before the offer.
- Code: the check is in time only when its date is the date of the firm offer. The 60 days run from that date.
- Specification: `MLA-STATUS-SAFE-HARBOR` now states this reading.
Decision (orchestrator, owner direction 2026-12-10): the check is in time only when its date is the date of the firm offer. The text gives no other number of days, and this reading cannot give a false pass.

## MLA-STATUS-SAFE-HARBOR: reliance and more than one borrower

Kind: unclear
Status: applied

- Text: 232.5(b) speaks of one consumer, so each borrower has a separate determination.
- Code: the lender does not rely on a "not covered" determination when the result of the check is `covered` or `inconclusive`, or when the case records no check and no result. A result that is not recorded is `unable_to_determine`. For more than one borrower, `review_required` wins, then `unable_to_determine`, then `satisfied`.
- Specification: `MLA-STATUS-SAFE-HARBOR` now states reliance and the order.

## MLA-COVERAGE-BORROWER: the check and the recorded status disagree

Kind: unclear
Status: applied

- Text: 232.5(b)(1) and (3) make a safe harbor determination conclusive, covered or not.
- Code: a conclusive result `covered` gives `applies`, also when the recorded facts say that the borrower is not covered. A result `covered` that is not conclusive, against such facts, gives `unable_to_determine` with the missing fact `borrowers.conclusive_status_determination`.
- Specification: `MLA-COVERAGE-BORROWER` now states both and cites 232.5(b)(1).

## MLA-STATUS-NO-LOOKBACK: a failure on a loan that the regime does not cover

Kind: contradiction
Status: applied

- Decision needed: counsel must say if 232.2(a)(1) removes the lookback ban for a consumer who was not covered.
- Text: 232.5(b)(2)(i)(B) forbids the lookback for any consumer who entered into a credit transaction. 232.2(a)(1) says that nothing in the part applies to a consumer who is not a covered borrower.
- Code: when a borrower is not covered and a status rule is `not_satisfied`, the compliance result is `Non-Compliant`, not `Not Applicable`. This is the more restrictive reading.
- Specification: "Order of the rules" now states this reading.
Decision (orchestrator, owner direction 2026-12-10): the ban applies to any consumer who entered into a credit transaction, as 232.5(b)(2)(i)(B) says. A lookback is `Non-Compliant` also when the borrower is not covered.

## MLA-DISCLOSURE-TOLL-FREE-NUMBER: no number and no oral information in person

Kind: unclear
Status: applied

- Text: 232.6(d)(2)(iii) applies "if applicable" to a toll-free number.
- Code: when the case records that the lender uses no number and records the in-person fact as false, the outcome is `does_not_apply`. MLA-DISCLOSURE-ORAL gives `not_satisfied` for that loan. When the in-person fact is not recorded, the outcome is `unable_to_determine`.
- Specification: `MLA-DISCLOSURE-TOLL-FREE-NUMBER` now says that the condition is not met when the lender uses no number.

## MLA-PROHIBIT-ACCOUNT-ACCESS: other law not recorded

Kind: error
Status: applied

- Text: 232.8(e) permits the three uses only when other law does not prohibit them.
- Code: before, a use with nothing recorded about other law was `satisfied`. Now it is `unable_to_determine`. A fact that is not recorded is never compliance.
- Specification: `MLA-PROHIBIT-ACCOUNT-ACCESS` now requires the record.

## MLA-RATE-CAP: the type of credit is not recorded

Kind: unclear
Status: applied

- Text: 232.4(b) has one limit for closed-end credit and for each billing cycle of open-end credit.
- Code: a MAPR greater than the limit is `not_satisfied`. When the type of credit is not recorded and no MAPR is greater, the outcome is `unable_to_determine`.
- Specification: `MLA-RATE-CAP` now states this case.

## Interpretations of the Department of Defense

Kind: gap
Status: deferred

- Text: the pinned files hold the regulation and the statute only. They hold no interpretive rule of the Department.
- Code: the evaluator follows the specification.
- Specification: no requirement from an interpretation. A reviewer must check the interpretive rules before a rule reads a case such as purchase credit with other money.

## Citations in code-written wording with no authority

Kind: unclear
Status: applied

- Decision needed: for each citation, the owner of the specification must add the authority to the requirement, with a quote from a pinned source, or change the wording.
- Text: the record of a rule holds no authority for the paragraph that the wording cites. This entry makes no claim about the paragraph.
- Code: the code-written wording cites: 32 CFR 232.3(g) (`MLA-COVERAGE-BORROWER`); 232.3(f)(2) (`MLA-COVERAGE-EXCEPTION`); 232.6(d)(2) (`MLA-DISCLOSURE-ORAL`); 232.4(c) and (d) (`MLA-MAPR-CHARGES`); 232.5(b) (`MLA-STATUS-SAFE-HARBOR`).
- Specification: no change.
- Decision (step r04): the requirement has each cited paragraph as an authority with a verified quote.
