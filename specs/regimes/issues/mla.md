---
gist: "Read me when: you review the gaps and open questions of the Military Lending Act regime."
---

# MLA regime specification issues

An entry with the status `open` is a change that a later step must make. An entry with the status `deferred` is a duty or a question that this plan does not add to the evaluator.

## Regulation Z meanings and exemptions are not pinned

Kind: gap
Status: deferred

- Text: 32 CFR 232.3(f)(2)(iv) removes a transaction that is exempt for the purposes of Regulation Z. 232.3(d), (n), (q) and (s) take "open-end credit", "finance charge" and other words from Regulation Z. The pinned files of this regime do not hold Regulation Z.
- Code: no code yet.
- Specification: MLA-COVERAGE-EXCEPTION reads the recorded Regulation Z result. A loan for an agricultural or business purpose is removed by MLA-COVERAGE-PURPOSE, from the words of 232.3(f)(1).

## MLA-RATE-CAP: a split word in the pinned statute

Kind: error
Status: deferred

- Text: the pinned file of 10 U.S.C. 987 has a page marker inside the word "annual" in subsection (b). The text of the checker does not have the word whole.
- Code: no code yet.
- Specification: the quote of 10 U.S.C. 987(b) starts after that word. The quote of 32 CFR 232.4(b) states the full duty.

## MLA-COVERAGE-PURPOSE: primary purpose of a farm loan

Kind: unclear
Status: deferred

- Text: 232.3(f)(1) uses "primarily for personal, family, or household purposes". It gives no test of the primary purpose.
- Code: no code yet.
- Specification: the case records the primary purpose. When it is not recorded, the outcome is `unable_to_determine`. Open question: how does the institution decide the primary purpose of a loan to a family farm?

## MLA-COVERAGE-EXCEPTION: purchase credit with other money

Kind: unclear
Status: deferred

- Text: 232.3(f)(2)(ii) and (iii) remove a transaction "expressly intended to finance the purchase" when the purchased property secures it. The text does not say what applies when the credit also gives money for another purpose.
- Code: no code yet.
- Specification: the more restrictive reading. The outcome is `unable_to_determine`, so the duties are evaluated.

## MLA-COVERAGE: creditor

Kind: gap
Status: deferred

- Text: 232.3(i) defines a creditor as a person engaged in the business of extending consumer credit, with the transaction standard of Regulation Z for extensions to covered borrowers, or an assignee. The standard is not pinned.
- Code: no code yet.
- Specification: no requirement. The evaluator treats the institution as a creditor. This is the more restrictive reading.

## MLA-COVERAGE-BORROWER: dependent

Kind: gap
Status: deferred

- Text: 232.3(g)(3) names the persons of 10 U.S.C. 1072(2)(A), (D), (E) and (I). That section is not pinned.
- Code: no code yet.
- Specification: the case records whether a borrower is a dependent. The evaluator does not decide it from a family relation.

## MLA-COVERAGE-BORROWER: paragraph reference in 232.3(g)(4)

Kind: error
Status: deferred

- Text: 232.3(g)(4) refers to "a dependent (as defined in paragraph (g)(2) of this section)". Paragraph (g)(3) defines "dependent".
- Code: no code yet.
- Specification: not used by a rule. At origination only the status on the obligation date counts. The end of a covered status after that date is a servicing event.

## MLA-STATUS-SAFE-HARBOR: own method

Kind: unclear
Status: deferred

- Text: 232.5(a) permits a creditor to apply its own method. 232.5(b) gives the conclusive safe harbor. The text does not say how much weight a result of an own method has.
- Code: no code yet.
- Specification: the more restrictive reading. A result of an own method is not conclusive (`review_required`), and it does not alone give `does_not_apply` in MLA-COVERAGE-BORROWER.

## MLA-PROHIBIT-ROLLOVER: the statute has no limit to payday-type lenders

Kind: contradiction
Status: deferred

- Text: 10 U.S.C. 987(e)(1) makes a refinance by the same creditor unlawful for any creditor. 32 CFR 232.8(a) limits "creditor" for this paragraph to a payday-type lender that is not a bank, savings association or credit union. 10 U.S.C. 987(i)(5) and (h)(2)(D) give the definition of "creditor" to the regulation.
- Code: no code yet.
- Specification: follows 232.8(a), because the statute gives the definition to the regulation. This is not the more restrictive reading of the statute words. A reviewer must confirm it.

## MLA-PROHIBIT-ACCOUNT-ACCESS: exceptions that the statute does not have

Kind: unclear
Status: deferred

- Text: 32 CFR 232.8(e) permits three uses of account access when the MAPR is within the limit. 10 U.S.C. 987(e)(5) has no such words.
- Code: no code yet.
- Specification: follows 232.8(e).

## MLA-PROHIBIT-VEHICLE-TITLE: a Farm Credit institution

Kind: unclear
Status: deferred

- Text: 232.8(a) and (f) exclude a person chartered or licensed "as a bank, savings association, or credit union". The text does not name a Farm Credit System institution.
- Code: no code yet.
- Specification: the exclusion applies only when the case records one of the three charters. Open question: does the institution hold that one of these words includes its charter?

## Regulation Z disclosures under 232.6(a)(2)

Kind: gap
Status: deferred

- Text: 232.6(a)(2) requires each disclosure of Regulation Z, only in accordance with Regulation Z. 10 U.S.C. 987(c)(2) presents the disclosures under the terms of that regulation.
- Code: no code yet.
- Specification: no requirement. The regimes of Regulation Z decide those disclosures.

## New disclosures on a refinance or renewal

Kind: gap
Status: deferred

- Text: 232.6(e) requires new disclosures only when the transaction is a new transaction that needs disclosures under Regulation Z. 232.6(b)(1) does not require the statement and the payment description more than once.
- Code: no code yet.
- Specification: no requirement. The evaluator reviews one new transaction at origination. A case for a refinance that is not a new transaction can give a result that is too strict.

## Open-end fee in a billing cycle with no balance

Kind: gap
Status: deferred

- Text: 232.4(c)(2)(ii)(B) permits no fee in a billing cycle with no balance, except a participation fee of not more than $100 per annum or a bona fide participation fee.
- Code: no code yet.
- Specification: no requirement. A billing cycle is after the origination, so it is loan servicing.

## MAPR calculation and bona fide fee tests

Kind: gap
Status: deferred

- Text: 232.4(c)(2) gives the method of calculation. 232.4(d)(3) and (4) give the tests for a bona fide credit card fee.
- Code: no code yet.
- Specification: the case gives the MAPR. A bona fide fee gives `review_required` in MLA-MAPR-CHARGES.

## Preemption and State law

Kind: gap
Status: deferred

- Text: 232.7 and 10 U.S.C. 987(d) preempt inconsistent law, keep greater State protection and forbid different treatment under State law. The pinned files hold no State law.
- Code: no code yet.
- Specification: no requirement. MLA-CHARGES-AGREED reads the recorded result of the check that law permits each charge.

## Penalties and remedies

Kind: gap
Status: deferred

- Text: 10 U.S.C. 987(f) makes a prohibited contract void and gives penalties and civil liability, with a bona fide error defense.
- Code: no code yet.
- Specification: no requirement. These are results of a violation, not duties that a loan file shows at origination.

## Interpretations of the Department of Defense

Kind: gap
Status: deferred

- Text: the pinned files hold the regulation and the statute only. They hold no interpretive rule of the Department.
- Code: no code yet.
- Specification: no requirement from an interpretation. A reviewer must check the interpretive rules before a rule reads a case such as purchase credit with other money.
