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
Status: closed

- Text: the pinned file of 10 U.S.C. 987 has a page marker inside the word "annual" in subsection (b). The text of the checker does not have the word whole.
- Code: the evaluator follows the specification.
- Specification: the quote of 10 U.S.C. 987(b) starts after that word. The quote of 32 CFR 232.4(b) states the full duty.
- Answer (audit of 2026-12-11, class 2): the pinned file has `an<!-- PDFPage:895 -->nual` in 987(b). The quote that starts after the word is correct, and 232.4(b) states the full duty. No legal question is open.

## MLA-COVERAGE-PURPOSE: primary purpose of a farm loan

Kind: unclear
Status: applied

- Text: 232.3(f)(1) uses "primarily for personal, family, or household purposes". It gives no test of the primary purpose.
- Code: the evaluator follows the specification.
- Specification: the case records the primary purpose. When it is not recorded, the outcome is `unable_to_determine`. Open question: how does the institution decide the primary purpose of a loan to a family farm?
Decision (orchestrator, owner direction 2026-12-10): the use of the largest part of the proceeds decides it, and the lender records it. A loan to produce agricultural products has an agricultural purpose and is not consumer credit.
Decision (plan `regaudit-mla`, MLA-F12, narrows the owner direction of 2026-12-10): Regulation Z decides the primary purpose, as 232.3(s) says. The proceeds test is an institution aid. It does not override the factors of comments 3(a)-1 and 3(a)-3 of Supplement I to 12 CFR part 1026 (not pinned). No outcome changes. The step `scope-and-terms` moves the proceeds test out of the requirement with the mark V into a note. Decided by the plan author for the owner on 2026-12-11; counsel must confirm. Confidence: high. Counsel must also confirm the institution aid for a loan with a farm part and a household part.
Basis: (1) https://www.ecfr.gov/api/versioner/v1/full/2026-12-07/title-32.xml?part=232&section=232.3 - 232.3(s): "Words that are not defined in this part have the same meanings given to them in Regulation Z". (2) https://www.consumerfinance.gov/rules-policy/regulations/1026/interp-3/ - comment 3(a)-1: "A creditor must determine in each case if the transaction is primarily for an exempt purpose." Comment 3(a)-3 lists five factors and no proceeds test. (3) https://www.govinfo.gov/content/pkg/FR-2016-08-26/html/2016-20486.htm - 81 FR 58840, footnote 4: "this part should wherever possible be interpreted consistently with Regulation Z as it evolves".

## MLA-COVERAGE-EXCEPTION: purchase credit with other money

Kind: unclear
Status: open

- Text: 232.3(f)(2)(ii) and (iii) remove a transaction "expressly intended to finance the purchase" when the purchased property secures it. The text does not say what applies when the credit also gives money for another purpose.
- Code: the evaluator follows the specification.
- Specification: MLA-COVERAGE-EXCEPTION now states the Department answer (85 FR 11842, answer 2): purchase credit that also finances an amount that is not the acquisition of the property is `applies`. For a motor vehicle, the specification states the same outcome as the more restrictive reading. A fact that is not recorded stays `unable_to_determine`. Step `e06-coverage-exception` (evaluator) follows it.
- Audit (2026-12-11, class 3): The Department answered it. 81 FR 58840, answer 2, put back by 85 FR 11842 ("Any credit transaction that provides purchase money secured financing of personal property along with additional "cash-out" financing is not eligible for the exception"), so the outcome should be `applies` after the pin. See also MLA-F10 for the wrong missing fact.
- Question: does purchase credit that also finances another amount stay consumer credit?
- Decision: yes. Purchase credit that finances another amount is consumer credit, and the exception does not apply. Decided by the plan author for the owner on 2026-12-11; counsel must confirm. Confidence: high.
- Basis: (1) https://www.govinfo.gov/content/pkg/FR-2020-02-28/html/2020-04041.htm - 85 FR 11842 withdraws the 2017 answer 2 and restores the 2016 answer: "a loan must finance only the acquisition of personal property". (2) https://www.govinfo.gov/content/pkg/FR-2016-08-26/html/2016-20486.htm - 81 FR 58840, answer 2.
- History: 85 FR 11842 withdrew answer 2 of 82 FR 58739. A search on 2026-12-11 found no later interpretive rule.
- Open for counsel: the reading for a motor vehicle with other money, on which the Department takes no position after the withdrawal (confidence medium for that part).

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
Status: closed

- Text: 232.3(g)(4) refers to "a dependent (as defined in paragraph (g)(2) of this section)". Paragraph (g)(3) defines "dependent".
- Code: the evaluator follows the specification.
- Specification: not used by a rule. At origination only the status on the obligation date counts. The end of a covered status after that date is a servicing event.
- Answer (audit of 2026-12-11, class 2): the pinned text has the wrong reference "(g)(2)" for "dependent". No rule uses the paragraph at origination, so nothing changes.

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
- Answer (audit of 2026-12-11, class 2): 10 U.S.C. 987(i)(5)(A)(ii) makes a creditor a person who "meets such additional criteria as are specified for such purpose in regulations", and 987(h)(2)(D) gives the definition to the regulation. The step `citations` adds that quote as an authority. Counsel must still confirm the reading.

## MLA-PROHIBIT-ACCOUNT-ACCESS: exceptions that the statute does not have

Kind: unclear
Status: open

- Text: 32 CFR 232.8(e) permits three uses of account access when the MAPR is within the limit. 10 U.S.C. 987(e)(5) has no such words.
- Code: the evaluator follows the specification.
- Specification: follows 232.8(e). Steps `access-and-terms` (specification) and `e07-account-access` (evaluator) change this.
- Audit (2026-12-11, class 3): the rule also fails uses that the Department reads as not prohibited. See MLA-F02.
- Question: which uses of account access does 232.8(e) prohibit, when the Department has interpreted the paragraph?
- Decision: a security interest that the covered borrower grants, a check that the borrower tenders and a payment that the borrower authorizes are not prohibited. A remotely created check or payment order, and a post-dated check taken at or near the time of the credit, are prohibited. Decided by the plan author for the owner on 2026-12-11; counsel must confirm. Confidence: high.
- Basis: (1) https://www.govinfo.gov/content/pkg/FR-2016-08-26/html/2016-20486.htm - 81 FR 58840, answer 16: "In no case does paragraph (e) prevent covered borrowers from tendering a check or authorizing access". (2) https://www.govinfo.gov/content/pkg/FR-2017-12-14/html/2017-26974.htm - 82 FR 58739, answers 17 and 18: 232.8(e) "does not prohibit covered borrowers from granting a security interest".
- Open for counsel: the weight of an interpretive rule against the words of 232.8(e)(3).
- Specification (step `s04-access-and-terms`): `MLA-PROHIBIT-ACCOUNT-ACCESS` now fails only a remotely created check or payment order, a post-dated check taken at or near the time of the credit, a use that other law prohibits, and a required transfer, required direct deposit or security interest with a MAPR greater than the limit. It no longer tests the time of the deposit or the purpose of the account. It adds the quotes of 81 FR 58840, answer 16, and of 82 FR 58739, answers 17 and 18. It does not quote answers 17 and 18 of 81 FR 58840, because the 2017 rule amended them.
- Distinct outcomes (probes of the audit): P14 (a security interest in an account that was not set up for the credit, with other law not prohibiting it and a MAPR within the limit) is `satisfied`. P14b (the record that other law may prohibit the use) is `review_required`. A record that other law prohibits the use is `not_satisfied`. The step `e07-account-access` builds these outcomes.
- Open for counsel: a payment that the borrower authorizes is `satisfied` only with a record that other law does not prohibit it. The Department says that recurring payments must comply with other law (81 FR 58840, answer 16). The pinned text does not say how a creditor shows this, so the specification requires the record.

## MLA-PROHIBIT-WAIVER, -ARBITRATION, -NOTICE-PROVISIONS, -PREPAYMENT: savings clause

Kind: unclear
Status: open

- Text: 81 FR 58840, answer 15, says that a creditor may put a proscribed term in a standard credit agreement "provided that the agreement includes a contractual ``savings'' clause limiting the application of the proscribed term to only non-covered borrowers". The answer names the notice, waiver, arbitration and "other terms" of 232.8. The specification gave the savings clause to arbitration only (MLA-F18 item 5, probe P18).
- Code: the evaluator follows the specification. It reads the savings clause fact for arbitration only.
- Specification (step `s04-access-and-terms`): the waiver, arbitration, notice and prepayment rules are `satisfied` when the case records a savings clause that limits the prohibited term to borrowers who are not covered. With no such record, each outcome stays. A savings clause that is recorded with the fact that the term is required (P18: clause true, requirement not recorded) gives `satisfied`.
- Question: does the savings clause reach the prepayment rule, which the answer does not name in words?
- Decision: yes, as the more complete reading of "other terms". Decided by the plan author for the owner on 2026-12-12; counsel must confirm. Confidence: medium. The step `e10-term-rules` builds the evaluator.
- Basis: 81 FR 58840, answer 15 (pinned): "a creditor may include a proscribed term under Sec. 232.8, such as a mandatory arbitration clause, within a standard written credit agreement with a covered borrower, provided that the agreement includes a contractual ``savings'' clause".

## MLA-PROHIBIT-VEHICLE-TITLE: a Farm Credit institution

Kind: unclear
Status: applied

- Text: 232.8(a) and (f) exclude a person chartered or licensed "as a bank, savings association, or credit union". The text does not name a Farm Credit System institution.
- Code: the evaluator follows the specification.
- Specification: the exclusion applies only when the case records one of the three charters. Open question: does the institution hold that one of these words includes its charter?
Decision (orchestrator, owner direction 2026-12-10): no. A Farm Credit System charter is not one of the three that the text names, so the ban applies to the institution.

## Regulation Z disclosures under 232.6(a)(2)

Kind: gap
Status: open

- Text: 232.6(a)(2) requires each disclosure of Regulation Z, only in accordance with Regulation Z. 10 U.S.C. 987(c)(2) presents the disclosures under the terms of that regulation.
- Code: the evaluator follows the specification.
- Specification: the requirement MLA-DISCLOSURE-REGULATION-Z reads two recorded facts (the Regulation Z disclosures were given; they were given before or at the obligation). The out-of-scope line now says that no other regime tests them for a loan that this regime covers. Step `e09-disclosures` (evaluator) builds the rule.
- Audit (2026-12-11, class 3): the entry and the old out-of-scope line of the specification said that the regimes of Regulation Z decide these disclosures. But the `trid` regime reviews only mortgage transactions under 12 CFR 1026.19(e) and (f), and a dwelling-secured loan is never consumer credit here (232.3(f)(2)(i)). So no regime tests the Regulation Z disclosures of a loan that this regime covers. Confidence: likely.
- Question: does this regime add a requirement for the Regulation Z disclosures of 232.6(a)(2)?
- Decision: yes. A new requirement reads two recorded facts: the Regulation Z disclosures were given, and they were given before or at the obligation. It does not test their content. The owner accepted this default on 2026-12-11. Counsel must confirm.

## New disclosures on a refinance or renewal

Kind: gap
Status: open

- Text: 232.6(e) requires new disclosures only when the transaction is a new transaction that needs disclosures under Regulation Z. 232.6(b)(1) does not require the statement and the payment description more than once.
- Code: the evaluator follows the specification.
- Specification: the section "Requirements" now gives `does_not_apply` for the disclosure rules when the case records that a refinance or renewal is not a new transaction under Regulation Z. When the fact is not recorded, the rules stay as before. Step `e09-disclosures` (evaluator) builds the fact.
- Audit (2026-12-11, class 3): the entry itself said that the result can be too strict. 232.6(e) gives the test, so add one recorded fact (the refinance is a new transaction under Regulation Z) and `does_not_apply` for the disclosure rules when it is false.
- Note: the audit names "the five disclosure rules". The specification applies the fact to all six existing disclosure rules and to MLA-DISCLOSURE-REGULATION-Z, because 232.6(e) speaks of "new disclosures under this section" and a number rule has no duty without the oral duty. Counsel may narrow this.
- Decision: yes, as the audit says. Decided by the plan author for the owner on 2026-12-12; counsel must confirm. Confidence: high.
- Basis: 32 CFR 232.6(e): "The refinancing or renewal of consumer credit requires new disclosures under this section only when the transaction for that credit would be considered a new transaction that requires disclosures under Regulation Z."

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
Decision (plan `regaudit-mla`, question 2, with item 3 of MLA-F16): 232.2(a)(1) does not remove the ban for a consumer who is not covered. The owner direction stays. An open lookback rule for a borrower who is not covered gives `Potential Issue` and the status `Unable To Determine` (MLA-F04). The rule does not run for a credit that MLA-COVERAGE-PURPOSE or MLA-COVERAGE-EXCEPTION removes, because only a consumer credit transaction can have a covered borrower. Decided by the plan author for the owner on 2026-12-11; counsel must confirm. Confidence: medium. Counsel must confirm that 232.2(a)(1) does not remove the ban for a consumer who is not covered, and that the ban does not reach a credit that is not consumer credit.
Basis: (1) https://www.ecfr.gov/api/versioner/v1/full/2026-12-07/title-32.xml?part=232&section=232.5 - 232.5(b)(2)(i)(B) names a consumer, not a covered borrower: "At any time after a consumer has entered into a transaction or established an account involving an extension of credit". (2) https://www.govinfo.gov/content/pkg/FR-2016-08-26/html/2016-20486.htm - 81 FR 58840, answer 10: the ban "prohibits a creditor from accessing the DMDC database after the time a consumer entered into a transaction". (3) https://www.ecfr.gov/api/versioner/v1/full/2026-12-07/title-32.xml?part=232&section=232.3 - 232.3(g)(1) ties the status to consumer credit: "a consumer who, at the time the consumer becomes obligated on a consumer credit transaction".

## MLA-DISCLOSURE-TOLL-FREE-NUMBER: no number and no oral information in person

Kind: unclear
Status: applied

- Text: 232.6(d)(2)(iii) applies "if applicable" to a toll-free number.
- Code: when the case records that the lender uses no number and records the in-person fact as false, the outcome is `does_not_apply`. MLA-DISCLOSURE-ORAL gives `not_satisfied` for that loan. When the in-person fact is not recorded, the outcome is `unable_to_determine`.
- Specification: `MLA-DISCLOSURE-TOLL-FREE-NUMBER` now says that the condition is not met when the lender uses no number.
- Audit (MLA-F14, 2026-12-11): the rule fails when the creditor gave the oral information in person and the number is on neither document. 232.6(d)(2)(ii) gives two means joined by "or".
- Question: does "if applicable" in 232.6(d)(2)(iii) mean "if the creditor relies on the toll-free number"?
- Decision: yes. The words mean: if the creditor elects the toll-free number as its means to give the oral information. When the case records that the creditor gave the information in person, the rule is `does_not_apply`. When that fact is not recorded and the number is on neither document, the outcome is `unable_to_determine`. Decided by the plan author for the owner on 2026-12-11; counsel must confirm. Confidence: medium. Counsel must confirm the case in which the creditor gave the information in person and also gave a number that is on neither document. The step `disclosures` changed the specification (MLA-DISCLOSURE-TOLL-FREE-NUMBER, with the quote of 81 FR 58840, answer 13). Step `e09-disclosures` changes the evaluator.
- Basis: (1) https://www.govinfo.gov/content/pkg/FR-2015-07-22/html/2015-17480.htm - 80 FR 43560, 43588: "if a creditor elects to provide the toll-free number, then the creditor must include that number". (2) https://www.govinfo.gov/content/pkg/FR-2016-08-26/html/2016-20486.htm - 81 FR 58840, answer 13: "If the creditor decides to provide the borrower with a toll-free telephone number". (3) https://www.ecfr.gov/api/versioner/v1/full/2026-12-07/title-32.xml?part=232&section=232.6 - 232.6(d)(2)(ii).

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
- Audit (MLA-F05, 2026-12-11): the rule passed a closed-end loan with no `mapr`, and an open-end account with no billing cycle value. Revision 5 of `MLA-RATE-CAP` uses the type: closed-end credit needs `mapr`; open-end credit needs `mapr` at the opening and tests each recorded billing cycle. A missing necessary value is `unable_to_determine`. The out-of-scope line about billing cycles now says that the rule tests only the cycles that the case records. The step `cost-rules` (evaluator) follows it. Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

## Interpretations of the Department of Defense

Kind: gap
Status: open

- Text: the pinned files held the regulation and the statute only. They held no interpretive rule of the Department. The operator has now pinned 81 FR 58840, 82 FR 58739 and 85 FR 11842 (plan `regaudit`, step `a11-pin-sources`).
- Code: the evaluator follows the specification.
- Specification: the Scope names the three rules as pinned sources. MLA-COVERAGE-EXCEPTION, MLA-STATUS-SAFE-HARBOR and MLA-PROHIBIT-VEHICLE-TITLE apply answers 2, 20 and 19. Step `access-and-terms` (specification) applies the answers about account access, and the evaluator steps follow.
- Audit (2026-12-11, class 3): pin 81 FR 58840 (FR Doc. 2016-20486), 82 FR 58739 (FR Doc. 2017-26974) and 85 FR 11842 (FR Doc. 2020-04041). They are official interpretations, and they decide MLA-F02, MLA-F06, the purchase credit entry, and parts of MLA-F16, MLA-F18 and MLA-F21.
- Question: does the regime apply the interpretive rules of the Department?
- Decision: yes. The regime applies answers 2 (as 85 FR 11842 restores it), 10, 13, 14, 15, 16, 19 and 20, and answers 17 and 18 as 82 FR 58739 amends them. Decided by the plan author for the owner on 2026-12-11; counsel must confirm. Confidence: high.
- Basis: (1) https://www.govinfo.gov/content/pkg/FR-2016-08-26/html/2016-20486.htm - 81 FR 58840 states official interpretations. (2) https://www.govinfo.gov/content/pkg/FR-2017-12-14/html/2017-26974.htm - 82 FR 58739. (3) https://www.govinfo.gov/content/pkg/FR-2020-02-28/html/2020-04041.htm - 85 FR 11842.
- History: 85 FR 11842 withdrew answer 2 of 82 FR 58739. A search on 2026-12-11 found no later interpretive rule.
- Open for counsel: the weight of an interpretive rule against the words of the regulation.

## Citations in code-written wording with no authority

Kind: unclear
Status: applied

- Decision needed: for each citation, the owner of the specification must add the authority to the requirement, with a quote from a pinned source, or change the wording.
- Text: the record of a rule holds no authority for the paragraph that the wording cites. This entry makes no claim about the paragraph.
- Code: the code-written wording cites: 32 CFR 232.3(g) (`MLA-COVERAGE-BORROWER`); 232.3(f)(2) (`MLA-COVERAGE-EXCEPTION`); 232.6(d)(2) (`MLA-DISCLOSURE-ORAL`); 232.4(c) and (d) (`MLA-MAPR-CHARGES`); 232.5(b) (`MLA-STATUS-SAFE-HARBOR`).
- Specification: no change.
- Decision (step r04): the requirement has each cited paragraph as an authority with a verified quote.
- Correction (audit of 2026-12-11, MLA-F09): a parent paragraph is not an authority for the quote of its child. The specification removes the five parent authorities (232.3(g), 232.4(c), 232.4(d), 232.5(b), 232.6(d)(2)). Each quote has its own paragraph: 232.5(b)(3)(i) and (ii), 232.8(a) once, and 232.8(e)(1) to (3). Two authorities that repeated a cite now name the point of the quote (81 FR 58840, answer 16; 85 FR 11842, answer 2). The specification adds 10 U.S.C. 987(e)(3) to MLA-PROHIBIT-ARBITRATION and MLA-PROHIBIT-NOTICE-PROVISIONS, and 987(i)(5)(A)(ii) and 987(h)(2)(D) to MLA-PROHIBIT-ROLLOVER. The evaluator messages and the catalog still hold the old cites. Later steps change them.

## Results: the compliance result when the coverage is not determined

Kind: contradiction
Status: applied

- Text: 232.2(a)(1) applies the part only to a covered borrower: "Nothing in this part applies to a credit transaction or account relating to a consumer who is not a covered borrower at the time he or she becomes obligated".
- Code: `_compliance_result` gives `Non-Compliant` for each `not_satisfied`, before it reads the classification (MLA-F03). When the coverage is `Unable To Determine`, a failed cost or term rule gives `Non-Compliant`. When the lookback rule is `unable_to_determine` for a borrower who is not covered, the result is `Not Applicable` and the status `Determined` (MLA-F04).
- Specification: revision 5 adds a section "Results" that states the mapping. The step `result-mapping` (evaluator) follows it.
- Question: when the coverage is not determined and a cost, information or term rule is `not_satisfied`, is the result Non-Compliant, as the shared convention of the suite gives it?
- Decision: no, for this regime. The result is `Potential Issue` and the status stays `Unable To Determine`. A `not_satisfied` status rule stays Non-Compliant. For MLA-F04, an open lookback rule for a borrower who is not covered gives `Potential Issue` and `Unable To Determine` (see "MLA-STATUS-NO-LOOKBACK"). The owner accepted this default on 2026-12-11. Counsel must confirm. The suite owner must decide the shared convention. If the answer is "yes", the step `results` records Non-Compliant as a more restrictive reading, and the evaluator step does MLA-F04 only.
- Basis: 32 CFR 232.2(a)(1) (pinned).

## MLA-STATUS-SAFE-HARBOR: a check during the processing of the application

Kind: unclear
Status: open

- Text: 232.5(b)(3)(i) and (ii) permit the determination "solely at the time" a consumer initiates the transaction or applies, or 30 days before. 82 FR 58739, answer 20, reads this to include a check "during the course of the creditor's processing of that application".
- Code: the check is in time only from 30 days before the application date to the application date (MLA-F06). A check after the application and before the obligation is late.
- Specification: MLA-STATUS-SAFE-HARBOR now states it. The check is in time from 30 days before the initiation or application up to the obligation date. A later check is `review_required`. With no obligation date, a check after the application is `unable_to_determine`. Step `e04-safe-harbor-time` (evaluator) follows it.
- Question: is a status check up to the obligation date in time?
- Decision: yes. Answer 20 of 82 FR 58739 applies. Decided by the plan author for the owner on 2026-12-11; counsel must confirm. Confidence: high. The firm offer case (see "date of the check for a firm offer") does not change.
- Basis: https://www.govinfo.gov/content/pkg/FR-2017-12-14/html/2017-26974.htm - 82 FR 58739, answer 20: a check is in time "during the course of the creditor's processing of that application".

## MLA-CHARGES-AGREED: each charge or the charges of the MAPR

Kind: unclear
Status: open

- Text: 232.4(a) names "an MAPR". 10 U.S.C. 987(a) and (i)(3) read "interest" as "all cost elements associated with the extension of credit".
- Code: the rule fails for a charge of the type `other` that is not in the MAPR (MLA-F11).
- Specification: the requirement now cites 232.4(a), 10 U.S.C. 987(a) and 987(i)(3), and says that the rule follows the statute for a charge that is not in the MAPR. The outcomes stay. The text says "authorized", and the requirement uses that word.
- Question: does MLA-CHARGES-AGREED test each charge, or only the charges of the MAPR?
- Decision: each charge. 232.4(a) follows 987(a), and 987(i)(3) gives "interest" the meaning of each cost of the credit. Decided by the plan author for the owner on 2026-12-11; counsel must confirm that the statute decides for a charge that is not in the MAPR, for example a late fee. Confidence: medium.
- Basis: (1) https://www.govinfo.gov/content/pkg/USCODE-2024-title10/html/USCODE-2024-title10-subtitleA-partII-chap49-sec987.htm - 987(i)(3): interest "includes all cost elements associated with the extension of credit, including fees, service charges, renewal charges". (2) https://www.govinfo.gov/content/pkg/FR-2015-07-22/html/2015-17480.htm - 80 FR 43560, 43580: "the Department adopts Sec. 232.4(a), which tracks the restrictions under 10 U.S.C. 987(a)".
- Open for the wording: the catalog and the label of the field `permitted_by_law` still say "permits". The catalog step changes the catalog.

## MLA-PROHIBIT-PREPAYMENT: "penalty or fee" in the statute

Kind: unclear
Status: open

- Text: 10 U.S.C. 987(e)(7) makes it unlawful when the member or dependent "is charged a penalty or fee for prepaying". 32 CFR 232.8(h) says "is charged a penalty fee for prepaying all or part of the consumer credit".
- Code: the evaluator follows the specification.
- Specification: MLA-PROHIBIT-PREPAYMENT follows 232.8(h), which gives the words "penalty fee". The statute can be read wider: a fee that is not a penalty, charged for prepayment, can also be unlawful. The specification does not test the difference. The case records a fee for prepayment of all or part of the credit, and the rule is `not_satisfied` for it.
- Audit (MLA-F21 item 4, 2026-12-11): the difference between the statute and the regulation is not in the issue file.
- Question: does a fee for prepayment that is not a penalty fall under 232.8(h)?
- Decision: not made in this step. The rule stays as it is, and it cannot give a false pass for a fee for prepayment. Counsel must confirm the reading. Confidence: low.
- Basis: 10 U.S.C. 987(e)(7) and 32 CFR 232.8(h) (both pinned).

## MLA-SOURCES: statute edition

Kind: gap
Status: deferred

- Text: the pinned file of 10 U.S.C. 987 is the 2024 edition (source `usc-10-987-2024`).
- Code: the evaluator follows the specification.
- Specification: the quotes of the statute come from the 2024 edition. No check against a later text was made. A search for a later amendment was not part of this step.
- Audit (MLA-F21 item 6, 2026-12-11): the edition is not verified against current text.
- Open for the operator: compare the pinned file with the current statute and pin a new edition if the text differs.

## MLA-STATUS-NO-LOOKBACK: readings that the specification does not record

Kind: unclear
Status: applied

- Text: 232.5(b)(2)(i)(B) forbids the query "At any time after" the transaction, for the status "as of the date of that transaction". 81 FR 58840, answer 10, reads the ban as a ban on access for a specific purpose, not on a query for another purpose.
- Code (MLA-F16): (1) a query on the obligation date is never a lookback (`asked <= obligated`). (2) A query after the obligation that asks the status as of a date before the obligation date is `not_satisfied`. This is a more restrictive reading.
- Specification: revision 5 records items 1 and 2 as readings in MLA-STATUS-NO-LOOKBACK, and adds the quote of answer 10. Item 3 of MLA-F16 is decided in "MLA-STATUS-NO-LOOKBACK: a failure on a loan that the regime does not cover".
- Decision: record items 1 and 2 as readings. The case has no time for a query, so item 1 cannot be tested more finely. Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

## MLA-DISCLOSURE-TIMING: the oral information and a later time under Regulation Z

Kind: gap
Status: open

- Text: 232.6(a) requires the information "before or at the time the borrower becomes obligated". 232.6(d)(2)(i) adds the oral information. 81 FR 58840, answer 13: a toll-free number must be available "from the time the creditor provides the toll-free telephone number". Answer 14: "the disclosures required in Sec. 232.6(a) may be provided at the time prescribed in Regulation Z" (for example 12 CFR 1026.17(g)).
- Code (MLA-F07, MLA-F21 item 5): the case has no date for the oral information given in person, so a statement after the obligation gives `satisfied`. MLA-DISCLOSURE-TIMING has no case for a time that Regulation Z permits.
- Specification: MLA-DISCLOSURE-TIMING reads also the oral information given in person (date and time, or "given at the obligation"). A toll-free number is in time when the document that shows it was in time. An item given after the obligation is `review_required` when the case records that Regulation Z permits the later time; without that record, `not_satisfied` stays. Steps `e08-disclosure-time` and `e09-disclosures` change the evaluator.
- Decision: as the specification says. Decided by the plan author for the owner on 2026-12-12; counsel must confirm. Confidence: medium for the toll-free number (answer 13 gives the time of the number, not of a document), high for answer 14.

## Edge cases where the code and the specification differ

Kind: gap
Status: open

- Text: the regulation gives no rule for a fact that the case does not record. The suite rule is that a fact that is not recorded is never compliance.
- Code (MLA-F18): (1) a firm offer with no check on the offer date and no application date gives `review_required`. (2) A dependent with no `status_check` object gives `unable_to_determine` for MLA-STATUS-SAFE-HARBOR, and the code needs `method: none`. (3) An allotment condition with the society fact not recorded gives `not_satisfied`, while the charter fact for the vehicle title gives `unable_to_determine`. (6) The text of MLA-DISCLOSURE-MAPR-STATEMENT says that the rule reads the content of the statement, and the input has only the fact `provided`.
- Specification: revision 5 states each case. (1) A firm offer with a check that is not on the offer date and with no recorded application date is `unable_to_determine`, because the check can still be in time under the limits of the application. The outcome is `review_required` only when each date that the rule needs is recorded. (2) A borrower with no recorded check and no recorded result is `does_not_apply`. (3) A society fact that is not recorded is `unable_to_determine`, as the charter fact is. (6) The rule reads the recorded fact that the lender gave the statement. Items 4 and 5 of MLA-F18 are in the entries "MLA-PROHIBIT-ACCOUNT-ACCESS: exceptions that the statute does not have" and "Interpretations of the Department of Defense". Step `e05-status-cases` and step `e10-term-rules` change the evaluator.
- Decision: as the specification says. Each case follows the rule "a fact that is not recorded is never compliance". Decided by the plan author for the owner on 2026-12-12; counsel must confirm. Confidence: high.
- Basis: 32 CFR 232.5(b)(3), 232.8(g) and 232.6(a)(1) (pinned).

## MLA-MAPR-CHARGES and MLA-CHARGES-AGREED: a finance charge with no charge in the list

Kind: error
Status: open

- Text: 232.4(c)(1)(iii)(A) puts "Finance charges associated with the consumer credit" in the MAPR.
- Code (MLA-F19): the case can say `has_finance_charge: true` and `charges: []`. Both rules are then `satisfied`, with nothing tested.
- Specification: a credit with a finance charge and no charge of the type `finance_charge` in the list is `unable_to_determine` (conflict) for both rules. The two recorded facts do not agree. Step `e03-cost-rules` changes the evaluator and the test row.
- Decision: as the specification says. Decided by the plan author for the owner on 2026-12-12; counsel must confirm. Confidence: high.
- Basis: 32 CFR 232.4(c)(1)(iii)(A) (pinned).

## MLA pack values: the start date

Kind: error
Status: open

- Text: 32 CFR 232.13(a) sets the compliance date: a creditor must comply "with respect to a consumer credit transaction or account for consumer credit consummated or established on or after October 3, 2016". 232.13(c)(1) exempts a credit card account until October 3, 2017, and the Secretary can extend the date by order, to October 3, 2018 at most. 232.12 and 232.13 are pinned.
- Code (MLA-F17): `thresholds.yaml` has the made-up start date 2026-01-01, and the evaluator picks the values by the review date. A review dated before that gives `unable_to_determine` for the purpose rule and for the rate cap, with the missing fact `pack_values_for_review_date`.
- Specification: the pack values start on 2016-10-03. The obligation date selects the values. The review date does not select them. When the case has no obligation date, the evaluator uses the application date, then the review date. A date before 2016-10-03 gives `unable_to_determine`. The MLA-F17 text on the credit card account exemption is a note, and the evaluator does not test it. Step `e11-missing-facts` changes `thresholds.yaml` and the evaluator.
- Decision: as the specification says. Decided by the plan author for the owner on 2026-12-12; counsel must confirm. Confidence: high for the date, medium for the fallback to the application date.
- Built (step `e11-missing-facts`): `thresholds.yaml` starts on 2016-10-03. The evaluator selects the values by the obligation date, then the application date, then the review date. The missing fact is now `pack_values_for_obligation_date`.
- Basis: 32 CFR 232.13(a) (pinned). The numbers are the same in each version of 232.3, 232.4 and 232.5 that the audit found.
- Basis: 81 FR 58840, answers 13 and 14, in the pinned file. The words "from the time the creditor provides the toll-free telephone number" support the reading that the number is in time when its document is in time.
