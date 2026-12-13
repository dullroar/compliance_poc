---
gist: "Read me when: you review the gaps and open questions of the Farm Credit borrower rights regime."
---

# BRR regime specification issues

An entry with the status `open` is a change that a later step must make. An entry with the status `deferred` is a duty or a question that this plan does not add to the evaluator.

## Section 617.7135 is not pinned

Kind: gap
Status: closed

- Text: 12 CFR 617.7120(b) names "§§ 617.7130 and 617.7135". The pack now pins 617.7135 (`12-cfr-617-7135.xml`).
- Code: no code yet.
- Specification: no requirement from 617.7135. BRR-EIR-FORM tests the ban on unrelated information with the quoted words only.
Decision (orchestrator, owner direction 2026-12-10): the disclosures of 617.7135 stay out of scope until that section is pinned. No rule is written without its text.
Answer (audit of 2026-12-11, class 2): the pinned text of 617.7135 has notices of a rate change, a one-time notice after April 1, 2010 and a notice of a stock increase during the term. All of them come after closing. One line under "Out of scope" answers the question: the disclosures of 617.7135 are servicing duties, and a loan file at origination does not show them. A later specification step writes the line. Counsel confirms the list.
Specification (step s07-scope-and-wording): "Out of scope" has the line for the disclosures after closing (12 CFR 617.7135). The pinned list of sources in "Scope" does not name 617.7135, because no rule reads it.

## Section 617.7015 is not pinned

Kind: gap
Status: closed

- Text: 12 CFR 617.7010(b) permits a waiver "in connection with a loan sale as provided in § 617.7015". The pack now pins 617.7015 (`12-cfr-617-7015.xml`).
- Code (step e05-loan-sale, evaluator 0.1.5): the loan sale path of BRR-WAIVER-PERMITTED reads the facts `waiver.sale_disclosure`, `waiver.signed_consent_states_waiver` and `waiver.loan_conditioned_on_consent`. The rule no longer gives `review_required`. Each BRR-CRC rule reads `secondary_market` (`designated_when_made`, `designation_date`, `sold`, `sale_date`).
- Specification: BRR-WAIVER-PERMITTED gives `review_required` for a waiver that relies on a loan sale.
- Audit finding BRR-F05 names three items of 617.7015 that no line holds:
  1. The conditions of the loan sale waiver: a written disclosure to the borrower of four items before the consent, and a signed written consent that "clearly states the borrower waives statutory borrower rights" (617.7015(c)(1)(ii) and (c)(2)).
  2. The ban on a loan made on the condition that the borrower consents to the sale and waives the rights (617.7015(c)(4)).
  3. The secondary market designation: the provisions of sections 4.14, 4.14A, 4.14B, 4.14C, 4.14D and 4.36 of the Act "do not apply to a loan made on or after February 10, 1996" that was designated for sale at the time it was made (617.7015(b)(1)). Paragraph (b)(2) returns the rights when the loan is not sold in 180 days.
- Decision (plan `regaudit-brr`, decision 3): the regime takes on all three items. BRR-WAIVER-PERMITTED decides the loan sale path from the conditions of item 1, and a loan that depends on the consent is `not_satisfied` (item 2). The designation removes the BRR-CRC rules only (section 4.14 of the Act, 12 U.S.C. 2202), for a loan that was made, while it is sold or the 180 days have not ended. It removes no disclosure rule and no decision notice rule, because the notice of the decision is section 4.13B (12 U.S.C. 2201), which paragraph (b)(1) does not name.
- Basis: 12 CFR 617.7015(b)(1) and (c)(4); https://www.govinfo.gov/content/pkg/USCODE-2023-title12/html/USCODE-2023-title12-chap23-subchapIV-partC-sec2202.htm; https://www.govinfo.gov/content/pkg/USCODE-2023-title12/html/USCODE-2023-title12-chap23-subchapIV-partC-sec2201.htm ("prompt written notice of ... the action on the application"); https://www.govinfo.gov/content/pkg/USCODE-2023-title12/html/USCODE-2023-title12-chap23-subchapIV-partC-sec2202a.htm (12 U.S.C. 2202a(a)(5)(B): the rights return when the loan "is not sold into a secondary market during the 180-day period that begins on the date of the designation"). Confidence: medium.
- Decided by the plan author for the owner on 2026-12-11; counsel must confirm. Counsel confirms that a denied application keeps the review right (no loan was made), and that the decision notice of a designated loan still states the review right.
- Specification (revision 4): BRR-WAIVER-PERMITTED decides the loan sale path from four facts: the written disclosure of the four items of 617.7015(c)(2) before the consent, the signed written consent that states the waiver of rights (617.7015(c)(1)(ii)), that the waiver covers only the three rights of 617.7010(b), and that the loan was not made conditioned on the consent (617.7015(c)(4)). The outcome `review_required` is no longer given by this rule. The facts of 617.7015(b) are: the loan was made (it closed), it was designated for secondary market sale when it was made, the designation date, and the sale and its date. While the loan is sold, or while the 180 days of 617.7015(b)(2) have not ended, each BRR-CRC rule is `does_not_apply`. A denied application has no loan made, so it keeps the CRC rules. A designation that is not recorded, or one with no recorded sale after the 180 days, removes no rule. The designation removes no other rule: sections 4.13 and 4.13B of the Act (12 U.S.C. 2199 and 2201) are not in the list of 617.7015(b)(1), and section 4.14 is 12 U.S.C. 2202, the CRC. When the loan is recorded as designated and the designation date or the review date is not recorded, each CRC rule gives `unable_to_determine`.
- Open for counsel: whether the 180 days end on the 180th day after the designation date (the specification reads it so), and whether a sale of part of a loan counts as a sale.

## Section 4.14A(a)(6) of the Act is not pinned

Kind: gap
Status: deferred

- Text: 12 CFR 617.7010(c) limits the syndication waiver to lenders that this part of the Act does not require to give borrower rights. The pack does not pin the Act.
- Code: no code yet.
- Specification: the case records as a fact whether the Act otherwise requires borrower rights. The evaluator does not decide it.

## BRR-RATE-REVIEW-NOTICE and the Truth in Lending Act

Kind: unclear
Status: open

- Text: 12 CFR 617.7100(a) requires the disclosures of "subparts B and C" for loans not subject to the Truth in Lending Act. 12 CFR 617.7200 requires notice to "each borrower". The pinned final rule 69 FR 16455 (`fr-69-16455.htm`) shows that subpart C is 617.7200 alone.
- Code: no code yet.
- Specification (revision 4): BRR-RATE-REVIEW-NOTICE is `does_not_apply` when the case records that the loan is subject to the Truth in Lending Act (probe P11), with 12 CFR 617.7100(a) as an authority. When that fact is not recorded, the rule reads the other facts. The reading of revision 3 (the notice applies also to such a loan) is replaced.
- Answer (plan `regaudit-brr`, decision 2): No. The notice is a disclosure of subpart C, and 617.7100(a) requires the disclosures of subparts B and C for loans not subject to that Act. BRR-RATE-REVIEW-NOTICE gives `does_not_apply` on a loan that the case records as subject to it. This answer replaces the reading of revision 3.
- Basis: (1) https://www.ecfr.gov/api/versioner/v1/full/2026-12-07/title-12.xml?part=617 - 617.7100(a): "the disclosures required by subparts B and C of this part to borrowers for all loans not subject to the Truth in Lending Act". (2) https://www.govinfo.gov/content/pkg/FR-2004-03-30/html/04-6968.htm - preamble: "The requirements of section 4.13 of the Act are applicable to all loans made by qualified lenders not subject to the Truth in Lending Act". (3) https://www.govinfo.gov/content/pkg/USCODE-2023-title12/html/USCODE-2023-title12-chap23-subchapIV-partC-sec2199.htm - 12 U.S.C. 2199(a) limits the closing disclosures to "all loans that are not subject to the Truth in Lending Act"; (b) gives the review on request and no notice duty. (4) FCA page https://www.fca.gov/bank-oversight/guidance-faqs/borrower-rights, updated 2026-03-05, question 63 (guidance, not a pinned source): "All loans not covered by the Truth in Lending Act (TILA) receive effective interest rate disclosures". Confidence: medium.
- Decided by the plan author for the owner on 2026-12-11; counsel must confirm. Counsel confirms that no other text makes the notice due on such a loan. The review on request of 12 U.S.C. 2199(b) stays out of scope.

## BRR-RATE-REVIEW-NOTICE and the written form

Kind: unclear
Status: open

- Text: 12 CFR 617.7120(a) requires the information of "subparts B and C" in writing, clear and conspicuous, in a form that the borrower may keep. Audit finding BRR-F03: the rule passes on the date alone, and the schema has no form fact.
- Code: no code yet.
- Specification (revision 4): BRR-RATE-REVIEW-NOTICE has 12 CFR 617.7120(a) as an authority and reads the four form facts of BRR-EIR-FORM (clear and conspicuous, in writing, easy to read, a form the borrower may keep). A fact recorded as not met gives `not_satisfied` (probe P3). A fact that is not recorded gives `unable_to_determine` (probe P3b: the base case has no form fact). The rule does not read 12 CFR 617.7120(b).
- Answer (plan `regaudit-brr`, decision 1): Yes. 617.7120(a) binds the notice of 617.7200. BRR-RATE-REVIEW-NOTICE reads the form facts that BRR-EIR-FORM reads for 617.7120(a). A fact that is not recorded gives `unable_to_determine`.
- Basis: (1) https://www.govinfo.gov/content/pkg/FR-2004-03-30/html/04-6968.htm - the final rule of 2004 adds subpart C with one section: "Subpart C--Disclosure of Differential Interest Rates Sec. 617.7200". (2) https://www.ecfr.gov/api/versioner/v1/full/2026-12-07/title-12.xml?part=617 - 617.7200 is the only section of subpart C; 617.7120(a) names the "information required by subparts B and C of this part". Confidence: high.
- Decided by the plan author for the owner on 2026-12-11; counsel must confirm. Counsel confirms that each form word of 617.7120(a) applies to a notice of one sentence.

## BRR-RATE-REVIEW-NOTICE for a loan with more than one borrower

Kind: unclear
Status: open

- Text: 12 CFR 617.7200 says "must notify each borrower". 12 CFR 617.7100(b) says that for a single loan with more than one borrower the lender provides "only one set of disclosures to borrowers". Audit finding BRR-F08 item 2, probe P21: two borrowers, `satisfied`, and the rule reads no recipient.
- Code: no code yet.
- Specification (revision 4): BRR-RATE-REVIEW-NOTICE has 12 CFR 617.7100(b) as an authority. With one borrower it reads no recipient. With more than one borrower, `satisfied` needs the person that all borrowers designated in writing or, with no designation, a primarily liable borrower. A notice to no permitted recipient is `not_satisfied`. Recipients, a designation or a number of borrowers that are not recorded give `unable_to_determine` (probe P21).
- Answer (plan `regaudit-brr`, decision 7): "only one set of disclosures" governs. For one loan with more than one borrower, one notice is enough when the person that all borrowers designated in writing received it. With no designation, a notice to a borrower who is primarily liable is enough. BRR-RATE-REVIEW-NOTICE reads the recipients of the notice.
- Basis: (1) https://www.ecfr.gov/api/versioner/v1/full/2026-12-07/title-12.xml?part=617 - 617.7100(b): "For a single loan involving more than one borrower, a qualified lender is required to provide only one set of disclosures to borrowers". (2) https://www.govinfo.gov/content/pkg/FR-2004-03-30/html/04-6968.htm - preamble, on 617.7100(b): "we believe that where there is one loan, allowing disclosure to one borrower complies with the Act and is less burdensome to lenders". Confidence: medium.
- Decided by the plan author for the owner on 2026-12-11; counsel must confirm. Counsel confirms that the written designation of 617.7100(b), which names the effective interest rate disclosure, also covers the rate review notice.

## BRR-WAIVER-FORM and the legal counsel statement

Kind: unclear
Status: open

- Text: 12 CFR 617.7010(b) requires a waiver to be "voluntary and in writing" and clear about the rights. 12 CFR 617.7010(c) repeats these two sentences for a syndication waiver, and adds the statement that the borrower had legal counsel. Audit finding BRR-F01, probes P2 and P2b: the code asked for the counsel statement on each waiver of a loan that is a syndication with non-System lenders.
- Code: no code yet.
- Specification (revision 3): the counsel statement is read for a syndication.
- Answer (plan `regaudit-brr`, step s02-waiver): the counsel statement is required only when the waiver rests on paragraph (c). Paragraph (c) is the only open path when the waiver covers rights beyond the three rights of paragraph (b), or when no paragraph (b) path (SBA guarantee, loan sale) is recorded, and the syndication is recorded as qualifying. When the waiver rests on paragraph (b) (paragraph (c) is closed), no counsel statement is required. When both paragraphs are open, or the record does not show which path applies, the outcome for the counsel statement is `unable_to_determine`. Probe P2b (SBA guarantee, syndication created to avoid borrower rights, no counsel statement): `satisfied`. Probe P2 (SBA guarantee, qualifying syndication, no counsel statement): `unable_to_determine`, because both paths are open and the case does not record which one the waiver rests on. A counsel statement that is recorded as present is `satisfied` in each case. The two paragraph (c) sentences on form are authorities of BRR-WAIVER-FORM.
- Basis: 12 CFR 617.7010(b) and (c), pinned. Confidence: medium. Counsel confirms the outcome of probe P2. A later step can add a fact that records the paragraph of the waiver. That fact would turn `unable_to_determine` into a decided outcome.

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
Status: closed

- Text: at the request of a borrower, the lender reviews the rate, explains the basis in writing and explains how to improve the credit status (12 CFR 617.7200(a)-(c)).
- Code: no code yet.
- Specification: no requirement. The request normally comes after closing and is close to loan pricing and servicing.
- Answer (audit of 2026-12-11, class 2): the pinned text makes the duty depend on a request of the borrower. A later specification step adds a line under "Out of scope" and a sentence to the `scope_note`. Counsel confirms.
Specification (step s07-scope-and-wording): "Out of scope" has the line for 12 CFR 617.7200(a)-(c). The sentence of the `scope_note` in `compliance_mcp/brr/regime.yaml` is a change for a later step (BRR-F13).

## Other CRC duties

Kind: gap
Status: open

- Text: the board establishes the committees, and the committee reviews only on request and has the final authority (12 CFR 617.7305). The applicant can appear in person with counsel, submit evidence and get a copy of each independent collateral evaluation that the lender used (12 CFR 617.7310(b)-(c)). The applicant contracts with an evaluator within 30 days and pays, and the committee considers the result (12 CFR 617.7310(d)(2)-(3)).
- Code: no code yet.
- Specification: no requirement. The notice rules test that the applicant is told of the right to appear. Duties of the applicant are not duties of the lender.
- Specification (step s06-crc-duties): three new rules with the mark V. BRR-CRC-APPEARANCE reads whether the committee refused a personal appearance, or refused counsel or another representative. BRR-CRC-COPIES reads whether the applicant asked for a copy, whether the lender used a collateral evaluation, and whether the copy was given. A request with no decision yet is `unable_to_determine`. BRR-CRC-CONSIDERATION reads whether the committee considered the delivered evaluation before its decision, and whether the evaluation conforms to part 614, subpart F. It is `review_required` when the committee decided before the applicant delivered a requested evaluation. The secondary market designation removes the three rules, as it removes the other CRC rules. The board duties of 617.7305 and the applicant duties of 617.7310(d)(2) get no rule.
- Open: 617.7310(d)(2) says the evaluation must be completed "within a reasonable period of time". The text gives no number of days. The specification gives no limit and uses `review_required` for the case of a decision before delivery. Counsel decides how long the committee waits.
- Answer (plan `regaudit-brr`, decision 6): Yes, the CRC review covers three lender duties. They become three rules with the mark V: BRR-CRC-APPEARANCE (617.7310(b)), BRR-CRC-COPIES (617.7310(c), due on a request, as 12 U.S.C. 2200 says) and BRR-CRC-CONSIDERATION (617.7310(d)(3)). A fact that is not recorded gives `unable_to_determine`.
- Basis: (1) https://www.ecfr.gov/api/versioner/v1/full/2026-12-07/title-12.xml?part=617 - 617.7310(b): "Each applicant or borrower who has requested a review may appear in person before the CRC"; (c): "is entitled to a copy of each independent collateral evaluation used by the qualified lender". (2) https://www.govinfo.gov/content/pkg/USCODE-2023-title12/html/USCODE-2023-title12-chap23-subchapIV-partC-sec2202.htm - 12 U.S.C. 2202(c) and (d)(2): "may appear in person before the credit review committee"; "shall consider the results of such appraisal in any final determination". (3) https://www.govinfo.gov/content/pkg/USCODE-2023-title12/html/USCODE-2023-title12-chap23-subchapIV-partC-sec2200.htm - 12 U.S.C. 2200: on request, "copies of each appraisal of the borrower's assets made or used by the qualified lender". (4) FCA page https://www.fca.gov/bank-oversight/guidance-faqs/borrower-rights, updated 2026-03-05, question 35 (guidance, not a pinned source): "On the request of the borrower, a qualified lender must provide copies of all collateral evaluations". Confidence: high.
- Decided by the plan author for the owner on 2026-12-11; counsel must confirm. Counsel confirms that the copy of 617.7310(c) is due on a request and not without one.
- Specification (step s07-scope-and-wording): "Scope" names the eight CRC rules. "Out of scope" has two lines for the duties that get no rule: the duty of the board to establish the CRCs and to select its members (12 CFR 617.7305), and the duties of the applicant in 12 CFR 617.7310(d)(2).

## BRR-EIR-STOCK-RISK when the loan requires no new purchase of stock

Kind: unclear
Status: open

- Text: 12 CFR 617.7130(a)(5) lists "That stock or participation certificates that borrowers are required to purchase are at risk" with no condition of the one loan. Compare (a)(3), "in connection with the loan". Audit finding BRR-F06, probe P10: no purchase and an absent statement gave `does_not_apply`.
- Code: no code yet.
- Specification: `does_not_apply` when the case records that the loan requires no stock and no participation certificates.
- Specification (step s05-readings): the rule reads the new fact "the borrower holds stock or participation certificates of the lender". `does_not_apply` needs no purchase and that fact recorded as false. Else an absent or incomplete statement is `not_satisfied`. With the fact not recorded, the rule is `unable_to_determine`. 12 U.S.C. 2199(a)(5) is a second authority. Probe P10 is `not_satisfied` when the borrower holds stock.
- Answer (plan `regaudit-brr`, decision 4): the statement is due when the loan requires a purchase of stock or participation certificates, or the borrower holds them. `does_not_apply` needs both facts (no purchase for this loan, and the borrower holds none). Otherwise an absent statement is `not_satisfied`.
- Basis: (1) https://www.ecfr.gov/api/versioner/v1/full/2026-12-07/title-12.xml?part=617 - 617.7130(a)(5) and (a)(3). (2) https://www.govinfo.gov/content/pkg/USCODE-2023-title12/html/USCODE-2023-title12-chap23-subchapIV-partC-sec2199.htm - 12 U.S.C. 2199(a)(5): "except with respect to stock guaranteed under section 2162 of this title, a statement indicating that stock that is purchased is at risk". (3) https://www.govinfo.gov/content/pkg/FR-2004-03-30/html/04-6968.htm - preamble: "Congress further provided that borrower stock is an at-risk equity investment". Confidence: medium.
- Decided by the plan author for the owner on 2026-12-11; counsel must confirm. Counsel confirms that a borrower who holds stock and buys none for the new loan gets the statement.

## BRR-CRC-EVALUATION and agricultural real estate

Kind: unclear
Status: open

- Text: 12 CFR 617.7310(d), first sentence: "an applicant may request an independent collateral evaluation of the agricultural real estate securing the loan or being offered as security". The second sentence says "any interest(s) in the property securing the loan, except stock or participation certificates". 12 U.S.C. 2202(d)(1) says "any interests in property securing the loan". Audit finding BRR-F07, probes P7 and P7b.
- Code: no code yet.
- Specification: each refused request is `not_satisfied`. The schema has no fact about the kind of collateral.
- Specification (step s05-readings): the rule covers any interest in property that secures the loan or is offered as security, except stock or participation certificates of the lender. The second sentence of 617.7310(d) and 12 U.S.C. 2202(d)(1) are authorities. Probes P7 and P7b stay `not_satisfied` for a refused request.
- Answer (plan `regaudit-brr`, decision 5): the right covers any interest in property that secures the loan or is offered as security, except stock or participation certificates of the lender. No fact "agricultural real estate" is added, and a refused request stays `not_satisfied`. BRR-CRC-EVALUATION gets the second sentence of 617.7310(d) and 12 U.S.C. 2202(d)(1) as authorities.
- Basis: (1) https://www.govinfo.gov/content/pkg/USCODE-2023-title12/html/USCODE-2023-title12-chap23-subchapIV-partC-sec2202.htm - 12 U.S.C. 2202(d)(1): "a request for an independent appraisal, by an accredited appraiser, of any interests in property securing the loan". (2) https://www.ecfr.gov/api/versioner/v1/full/2026-12-07/title-12.xml?part=617 - 617.7310(d), second sentence. (3) https://www.govinfo.gov/content/pkg/FR-2003-02-04/html/03-2506.htm - preamble of the proposed rule (68 FR 5595): "The Act does not place conditions on the right to an independent collateral evaluation." (4) https://www.govinfo.gov/content/pkg/FR-2004-03-09/html/04-5138.htm - preamble of the final rule (69 FR 10901): "Congress limited such requests to only collateral being offered to secure loans related to the adverse credit decision". Confidence: high.
- Decided by the plan author for the owner on 2026-12-11; counsel must confirm. Counsel confirms that the words "agricultural real estate" in the first sentence of 617.7310(d) do not limit the right.

## Small duties of subpart D and 617.7005 with no rule

Kind: gap
Status: deferred

- Text (audit finding BRR-F08):
  1. 12 CFR 617.7315 names "participation in state mediation programs". BRR-CRC-RECORD reads the request, the minutes and the disposition.
  3. 12 CFR 617.7005: "Part 609 of this chapter addresses when a qualified lender may use E-commerce." Part 609 is not pinned.
  4. 12 CFR 617.7310(e): the CRC "must make every reasonable effort to conduct reviews and render decisions in as expeditious a manner as possible."
- Code: no code yet.
- Specification: no requirement for these three items. Reasons: (1) state mediation is a program of the state and a loan file at origination does not show it; (3) the rules of part 609 are not pinned, and no rule is written without its text; (4) the text gives no number of days, like the entry "BRR-DECISION-NOTICE period for prompt notice". The tests of BRR-CRC-DECISION and BRR-CRC-RECORD read the 30-day period only.
- Item 2 of the finding is the entry "BRR-RATE-REVIEW-NOTICE for a loan with more than one borrower". Item 5 (the description of `evaluator_count` in the schema) is a code change for a later step: the case cannot show that the evaluators are independent and approved by the lender.

## Effective interest rate policies

Kind: gap
Status: deferred

- Text: the lender establishes policies and procedures for the disclosures and for major assumptions, for example the allocation of stock cost and charges among loans (12 CFR 617.7125(c)).
- Code: no code yet.
- Specification: no requirement. This is a duty of the institution, not a fact of one loan file.

## Paper notices for a primary residence

Kind: gap
Status: closed

- Text: electronic communication is not permitted for a notice of default, acceleration, repossession, foreclosure, eviction or the right to cure when a primary residence secures the loan (12 CFR 617.7005).
- Code: no code yet.
- Specification: no requirement. These notices are loan servicing.
- Answer (audit of 2026-12-11, class 2): the "Out of scope" lines of the specification already hold these notices. The entry is closed.

## BRR-EIR-TIMING for an existing borrower with no recorded event

Kind: unclear
Status: open

- Text: 12 CFR 617.7105(a) sets closing as the last day for each loan. Paragraph (b)(1) names three events for an existing borrower.
- Code: when the case records that none of the three events occurred, and records that the transaction is not an advance under a contract for future advances, the closing date is the last day. When an event occurred, the earliest event date is the last day. A late disclosure against one recorded event date is `not_satisfied`, also when another event is not recorded.
- Specification: it does not say which day applies to an existing borrower with no event. The code builds the more restrictive reading.
- Specification (step s05-readings): the last day for an existing borrower is the earlier of the closing date and the earliest event date. Probe P13 is `not_satisfied`. When the loan closed and the closing date is not recorded, a disclosure on or before the event date gives `unable_to_determine`. 12 U.S.C. 2199(a) is a second authority.
- Audit finding BRR-F15 item 3, probe P13: an existing borrower with closing 2026-03-05, a new note dated 2026-03-10 and a disclosure dated 2026-03-08 is `satisfied`. 617.7105(a) says "for each loan no later than the time of loan closing".
- Answer (plan `regaudit-brr`, decision 8): 617.7105(a) also binds a new loan to an existing borrower. For an existing borrower the last day is the earlier of the closing date and the earliest event date of 617.7105(b)(1). A disclosure after the closing is `not_satisfied`, also when it is on or before a later event date (probe P13).
- Basis: (1) https://www.ecfr.gov/api/versioner/v1/full/2026-12-07/title-12.xml?part=617 - 617.7105(a): "A qualified lender must provide written effective interest rate disclosure for each loan no later than the time of loan closing". (2) https://www.govinfo.gov/content/pkg/USCODE-2023-title12/html/USCODE-2023-title12-chap23-subchapIV-partC-sec2199.htm - 12 U.S.C. 2199(a): "meaningful and timely disclosure not later than the time of the loan closing". (3) https://www.govinfo.gov/content/pkg/FR-2003-02-04/html/03-2401.htm - preamble of the proposed rule (68 FR 5587): "Section 4.13 of the Act requires EIR disclosure not later than the time of loan closing for all covered loans". Confidence: medium.
- Decided by the plan author for the owner on 2026-12-11; counsel must confirm. Counsel confirms the reading for a transaction whose closing date is before the date of the new note.

## A disclosure or notice recorded as not provided, with other facts

Kind: unclear
Status: deferred

- Text: none.
- Code: when the case records that a disclosure or a notice was not provided, the code does not use its date. For the effective interest rate disclosure it also does not use its content. When the loan did not close, the rules give `unable_to_determine`. The same applies to a meeting date of information when the case records that the applicant was not informed.
- Specification: silent on facts that are in conflict.
- Answer (plan `regaudit-brr`, step s03-decisions-and-conflicts): "Order of the rules" now says that two recorded facts in conflict give `unable_to_determine` and name both facts. A recorded "no notice" is a failure only when a decision is recorded (audit findings BRR-F02 and BRR-F09). The rules BRR-CRC-DECISION, BRR-DECISION-NOTICE, BRR-DECISION-RECIPIENT and the three BRR-ADVERSE content rules give `unable_to_determine` with `decision` as the missing fact when no decision is recorded. BRR-ADVERSE-REASONS, BRR-ADVERSE-REVIEW-RIGHT and BRR-ADVERSE-REVIEW-PROCESS also give `unable_to_determine` when it is not recorded that the decision is adverse. BRR-EIR-RECIPIENT, BRR-EIR-STOCK-RISK and BRR-EIR-ADJUSTABLE give `unable_to_determine` when it is not recorded that the rule applies to the loan, also when the loan closed with no disclosure. The approved loan that is recorded as not closed (probe P9) is covered by the same rule. Probes: P5 (meeting held, no decision), P5b (meeting not yet held) and P6 (pending application) give `unable_to_determine`; P4, P16 and P7c are in the entry "Facts in conflict".
- Status stays `deferred` until the evaluator step applies it. Counsel confirms.

## Facts in conflict

Kind: unclear
Status: deferred

- Text: 12 CFR 617.7300 requires "prompt written notice of its decision". 12 CFR 617.7310(e) sets "not later than 30 days after the meeting" and requires notice "After making its decision". 12 CFR 617.7310(d) says "an applicant may request an independent collateral evaluation". The pinned text gives no outcome for a notice that is older than the decision or for a decision that is older than the meeting.
- Code: the code gives `satisfied` for a notice dated before the decision (probe P4) and for a CRC decision dated before the meeting (probe P16). It gives `does_not_apply` for a recorded refusal of an evaluation when no request is recorded (probe P7c).
- Specification (revision 4): silent.
- Answer (plan `regaudit-brr`, step s03-decisions-and-conflicts; audit finding BRR-F04): two recorded facts in conflict give `unable_to_determine`, and the rule names both facts. BRR-DECISION-NOTICE is `satisfied` only when the notice is dated on the decision date. A notice dated before it gives `unable_to_determine` (P4). BRR-CRC-DECISION gives `unable_to_determine` when the committee decision is dated before the meeting (P16). A recorded refusal of an independent collateral evaluation counts as a request, so BRR-CRC-EVALUATION is `not_satisfied` for it (P7c).
- Basis: the three quoted sentences, all pinned. Confidence: medium (the behavior is certain; the pinned text does not say how to read a conflict, so this is the more restrictive reading). Counsel confirms.
- Status stays `deferred` until the evaluator step applies it.

## BRR-DECISION-RECIPIENT and the designated applicant

Kind: gap
Status: deferred

- Text: 12 CFR 617.7300: the lender "may send the original notice to the applicant designated to receive notices and may send copies to all other applicants".
- Code: the case has one list of who received "the original or a copy". No fact holds the designated applicant, and the code reads none.
- Specification (revision 4): the rule reads the primary applicants and who received the original or a copy. It does not tell the original from a copy, and it does not read the designated applicant. The outcomes need neither.
- Answer (audit finding BRR-F10): no change of the outcomes. A later step can add the two facts. No code change in this plan.

## BRR-WAIVER-PERMITTED when two paths are open

Kind: unclear
Status: deferred

- Text: 12 CFR 617.7010(b)-(c).
- Code: when the loan sale path is recorded and the other paths are not shown to apply, the outcome is `review_required`, also when a syndication fact is not recorded.
- Specification (revision 3): `review_required` for a waiver that relies on a loan sale. It does not say which outcome wins over `unable_to_determine`.
- Answer (plan `regaudit-brr`, step s02-waiver): three paths can permit a waiver: the SBA guarantee, the loan sale and the loan syndication. A path is closed when a recorded fact shows that it does not apply. It is met when each of its conditions is recorded as met. Else it is unknown. The outcome is: `satisfied` when one path is met; else `not_satisfied` when each path is closed; else `unable_to_determine`. A loan made conditioned on the consent (617.7015(c)(4)) closes the loan sale path. With no other open path, the outcome is `not_satisfied`. `satisfied` wins over `not_satisfied`, and `not_satisfied` wins over `unable_to_determine` only when no path is unknown. The outcome `review_required` is retired for this rule.
- Basis: 12 CFR 617.7010(b)-(c) and 617.7015(c)(1)(ii), (c)(2), (c)(4), all pinned. Confidence: medium. Counsel confirms that a met path permits the waiver when a conditioned loan sale path is also recorded.
- Status stays `deferred` until the evaluator step applies it.

## BRR-CRC-DECISION with a notice dated before the decision

Kind: unclear
Status: deferred

- Text: 12 CFR 617.7310(e) says to notify after the decision.
- Code: `unable_to_determine`, because the two dates are in conflict.
- Specification: silent.
- Answer (plan `regaudit-brr`, step s03-decisions-and-conflicts): the general rule in "Order of the rules" covers it. A written notice dated before the committee decision gives `unable_to_determine`, and the rule names both dates. See the entry "Facts in conflict".

## BRR-CRC-RECORD when no decision date is recorded

Kind: unclear
Status: deferred

- Text: 12 CFR 617.7315 requires the disposition of each review.
- Code: a meeting occurred when the case records a decision date or a meeting date on or before the review date. With no meeting date and no decision date, the rule is `unable_to_determine`. With no decision date after the 30-day decision period, the rule is also `unable_to_determine`.
- Specification: a disposition is due after a decision. It does not say how the case shows that no decision exists.
- Answer (plan `regaudit-brr`, step s03-decisions-and-conflicts): no decision exists when no decision date is recorded. With no decision date, no disposition is due. A disposition recorded as absent is `not_satisfied` only when a decision date is recorded. With no meeting date and no decision date, or with no decision date after the 30-day decision period, the rule is `unable_to_determine` and names `decision_date` as the missing fact.

## BRR day counts have no pinned effective date

Kind: gap
Status: deferred

- Text: the pinned sections name Federal Register dates only. The latest is Dec. 22, 2009 (12 CFR 617.7130).
- Code: `pack/thresholds.yaml` starts its window on that date. For an earlier application date, the rules that use a day count or the number of evaluators do not give `satisfied` on that count. A failure that needs no count is still `not_satisfied`.
- Specification: silent. A reviewer confirms the start date.
- Answer (audit of 2026-12-11, class 2): the day counts are in 617.7300 and 617.7310. Both carry the source note of Mar. 9, 2004. The date Dec. 22, 2009 belongs to 617.7130. The window starts later than the text needs, so it gives no false pass. The effective date of the 2004 rule is not verified against pinned text; counsel confirms it. The window also does not gate the index items of 617.7130(b)(6), the paragraph that the 2009 amendment note belongs to (audit finding BRR-F15 item 4). This has no effect on a review in 2024 or 2026.

## Distressed loan rights

Kind: gap
Status: closed

- Text: the pinned definitions name restructuring, distressed loans, foreclosure and independent evaluators. The denial of a restructuring application is also an adverse credit decision (12 CFR 617.7000).
- Code: no code yet.
- Specification: no requirement. Restructuring is loan servicing and is out of scope.
- Answer (audit of 2026-12-11, class 2): the "Out of scope" lines of the specification already hold it. The entry is closed.

## Wording, pointers and result mapping (step s07-scope-and-wording)

Kind: unclear
Status: applied

- Text: 12 CFR 617.7120(a) says "easy to read and understand". 12 CFR 617.7310(d)(1) says that the CRC provides the list of evaluators and that the qualified lender provides the copy of part 614, subpart F. The definitions of 12 CFR 617.7000 are "for the purposes of this part".
- Code: not changed by this step. The wording of `rules.py`, `input.schema.json` and the catalog still has the short forms of audit finding BRR-F12 (items 2 and 3). Later steps (m01-messages, c01-catalog) change them.
- Specification (revision 4): BRR-EIR-FORM says "easy to read and understand". BRR-CRC-EVALUATION names the CRC for the list and the lender for the copy. "Scope" says "under this part".
- Pointers: the specification named the loan origination IDs AR-09, DL-18, N-04, N-05 and N-09 in prose, and no requirement had a `los` field. No file of this repository says which requirement each ID is, and a guess can give a wrong pointer. This step deletes the prose line and adds no `los` field (audit finding BRR-F15 item 5). A person with the loan origination specification can add the IDs. The parent plan writes the entry of `docs/suite.md`.
- Result mapping: the specification now has a "Result mapping" section. Suite convention S-1 applies: a failure is Non-Compliant only when the record shows that the duty exists. When BRR-COVERAGE or the fact that decides whether the rule applies is `unable_to_determine`, the result is Potential Issue with the status Unable To Determine. The code of the result mapping is a change for a later step. Suite convention S-3 does not apply, because each requirement has the mark V.
- Cites: each authority of a requirement has its own `cite`. The cites of 12 CFR 617.7010(c), 617.7305, 617.7310(b), (d)(1), (d)(3) and (e) have the point of the quote. The quotes are not changed.

## Citations in code-written wording with no authority

Kind: unclear
Status: applied

- Decision needed: the owner of the specification must add the authority to the requirement, with a quote from a pinned source, or change the wording.
- Text: the record of the rule holds no authority for the paragraph that the wording cites. This entry makes no claim about the paragraph.
- Code: the code-written wording of `BRR-EIR-ADJUSTABLE` cites 12 CFR 617.7130(b).
- Specification: no change.
- Decision (step r04): the requirement has each cited paragraph as an authority with a verified quote.
