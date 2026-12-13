---
gist: "Read me when: you review the gaps and open questions of the RESPA origination regime."
---

# RESPA regime specification issues

An entry with the status `open` is a change that a later step must make. An entry with the status `deferred` is a duty or a question that this plan does not add to the evaluator.

## Booklet, good faith estimate, settlement statement and other sections

Kind: gap
Status: deferred

- Text: 12 CFR 1024.5(d) names sections 1024.6, 1024.7, 1024.8, 1024.10 and 1024.33(a). The special information booklet, the good faith estimate and the settlement statement have duties in sections that the pack does not pin. Sections 1024.9, 1024.11, 1024.12 and 1024.13 are not pinned. 12 CFR 1024.12 forbids a fee for the escrow account statements that section 10 of RESPA requires: it touches a document that is in scope. 12 CFR 1024.3 (electronic form of each disclosure of part 1024) is now pinned. RESPA-AFBA-DISCLOSURE and the initial escrow account statement use it (see "RESPA-AFBA-DISCLOSURE: a separate electronic document" below).
- Code: the evaluator follows the specification.
- Specification: no requirement. For a loan that 1024.5(d) does not remove from those sections, the evaluator decides nothing about them. Pin the sections before a rule is written. The audit (RESPA-F12) asks that this entry names 12 CFR 1024.3 and 1024.12. The scope decision stays open.

## Escrow duties after the loan closes

Kind: gap
Status: deferred

- Text: 12 CFR 1024.17 has these duties: later account analyses ((c)(3), (f)(1)), surplus, shortage and deficiency ((f)(1), (f)(2)(i), (f)(2)(ii), (f)(3), (f)(4)), the shortage notice ((f)(5)), annual and short year statements ((i), (j)), timely payments and force-placed insurance ((k)), transfer of servicing ((e)), and discretionary payments on annual statements ((l)).
- Code: the evaluator follows the specification.
- Specification: out of scope. They are loan servicing or happen after the loan closes. Paragraph (f)(2)(iii) is not in this list: the voluntary agreement of (f)(2)(iii) is an exception to the limits of paragraph (c) and can start after the initial analysis. See "RESPA-ESCROW-*: voluntary agreement above the limits".

## Other escrow duties that are left out

Kind: gap
Status: deferred

- Text: 1024.17(c)(7) limits the estimate of a disbursement, with a Consumer Price Index value. 1024.17(c)(9) sets the collection for items billed for more than one year. 1024.17(g)(2) sets a time for an account that is set up after settlement and is not a condition of the loan. 1024.17(h) gives a format in Public Guidance Documents. 1024.17(k)(4) says that loan approval and loan terms must not depend on an agreement about the disbursement basis.
- Audit correction (RESPA-F01, RESPA-F09, known issues review): (g)(2) is part of "RESPA-ESCROW-STATEMENT-TIMING: an account at settlement that is not a loan condition". 1024.17(g)(1)(ii) (the statement is a separate document unless it is in the HUD-1 or HUD-1A) and (h)(3) (the statement shows each payee, each payment and each disbursement date) are pinned text with duties. The pinned text of (h)(3) is not a format in documents that are not pinned. A later step puts both in the content rule. (k)(4) is a prohibition at loan approval that one recorded fact can decide. (c)(7) and (c)(9) stay open.
- Code: the evaluator follows the specification, which now holds (g)(1)(ii), (h)(3) and (k)(4) (step s03-escrow). The code holds (g)(1)(ii), (h)(3) and (g)(2) now (step e01-escrow-statement). It holds (k)(4) now (step e02-escrow-limits, rule RESPA-ESCROW-DISBURSEMENT-BASIS, fact `escrow.disbursement_basis_condition`).
- Specification: step s03-escrow adds three things. RESPA-ESCROW-STATEMENT-CONTENT has the separate-document item of (g)(1)(ii) and the payee and date items of (h)(3), with quotes. RESPA-ESCROW-DISBURSEMENT-BASIS is a new requirement for (k)(4): one recorded fact decides, which is whether loan approval or a loan term depends on the borrower's agreement to a different disbursement basis or date. RESPA-ESCROW-STATEMENT-TIMING holds (g)(2) (see "RESPA-ESCROW-STATEMENT-TIMING: an account at settlement that is not a loan condition"). The evaluator tests no other duty of this entry. A loan file does not show (c)(7) and (c)(9). The pinned files do not hold the Public Guidance Documents or the index values. Those two stay deferred.

## RESPA-EXEMPT-BUSINESS-PURPOSE: Regulation Z test is not pinned

Kind: gap
Status: applied

- Text: 1024.5(b)(2) uses the purpose test "as defined by 12 CFR 1026.3(a)(1) of Regulation Z". The definition "Regulation Z" of 12 CFR 1024.2(b) "includes the Commentary on Regulation Z". 12 CFR 1026.3 is now pinned (`12-cfr-1026-3.xml`). The pinned files do not hold the Commentary.
- Reading of the institution (RESPA-F17, owner question 6, decided by the plan author for the owner on 2026-12-11; counsel must confirm): the use of the largest part of the proceeds as the test of the primary purpose is an institution reading. It is not a word of the regulation. It changes no outcome, because the evaluator reads only the recorded primary purpose. The lender applies 12 CFR 1026.3(a)(1) and its Commentary and records the result.
- Code: the evaluator follows the specification.
- Specification: the case records the primary purpose. Open question: how does the institution decide the primary purpose of a loan that is secured by a farm home and also finances the farm?
Decision (orchestrator, owner direction 2026-12-10): the use of the largest part of the proceeds decides the primary purpose. The lender records it, and a farm home as collateral does not change an agricultural primary purpose.
Institution practice (RESPA-F17, step s02-citations): this proceeds test is not in the specification. `RESPA-EXEMPT-BUSINESS-PURPOSE` says that the lender applies 12 CFR 1026.3(a)(1) and its Commentary and records the result. The proceeds test is how this institution finds that result. Counsel confirms it. The pinned files do not hold the Commentary.

## RESPA-EXEMPT-VACANT-LAND: the two sentences differ

Kind: unclear
Status: deferred

- Text: the first sentence of 1024.5(b)(4) covers a loan on vacant property only when the structure or home is there within two years. The second sentence covers a loan for such a structure or home with a lien on that property and gives no period.
- Code: the evaluator follows the specification.
- Specification: the more restrictive reading. A loan for such a structure or home with a lien on the property is covered, with any planned time.

## Other definitions and texts that the pinned files lack

Kind: gap
Status: open

- Text: the pinned sections refer to: the statutory definitions of 12 U.S.C. 2602 (thing of value, person, affiliated business arrangement), 12 U.S.C. 2607(c)(4)(A), 24 CFR 3280.2 (manufactured home), 11 U.S.C. 101(53D) (timeshare), 12 CFR 1026.19(e) to (g), 1026.3(h), 1026.33(a), 1026.40(b), the E-Sign Act, and appendices B and D of part 1024.
- Now pinned (step s01-issues, plan regaudit-respa): 12 U.S.C. 2607 (`12-usc-2607.htm`), 12 U.S.C. 2604 (`12-usc-2604.htm`), 12 U.S.C. 2609 (`12-usc-2609.htm`), 12 CFR 1024.3, 1026.2, 1026.3, 1026.20 and 1026.40, 78 FR 79730 (`fr-2013-28210.htm`) and 59 FR 6506 (`fr-94-3035.htm`). The texts that stay not pinned are the E-Sign Act, 12 CFR 1026.19(e) to (g), 1026.3(h), 1026.33(a), 12 U.S.C. 2602, 24 CFR 3280.2, 11 U.S.C. 101(53D) and appendices B and D.
- Code: the evaluator follows the specification.
- Specification: the case records the result of each of these tests. No rule decides the content of these texts. RESPA-AFBA-DISCLOSURE reads the recorded fact that the disclosure has the format of appendix D. 12 CFR 1024.15(b) says that paragraph (b)(1) does not apply where it is inconsistent with 12 U.S.C. 2607(c)(4)(A). The specification applies paragraph (b)(1) in all cases. The audit (RESPA-F06) says that this gives a wrong answer for a referral by telephone and for a referral by a lender. Step s06-disclosure-timing now writes the telephone and lender clauses of 12 U.S.C. 2607(c)(4)(A) in RESPA-AFBA-DISCLOSURE-TIMING; the evaluator follows in a later step.
- Decision (owner question 3, decided by the plan author for the owner on 2026-12-11; counsel must confirm): a referral by telephone with a recorded abbreviated verbal disclosure during the call and a written disclosure on or before the recorded third business day after the referral is `satisfied`. A fact that is not recorded gives `unable_to_determine`. A lender that refers by telephone and discloses after the referral and after the estimates gets `review_required`. Basis: 12 U.S.C. 2607(c)(4)(A)(ii), "in the case of a referral made by telephone, within 3 business days after the referral by telephone" (https://www.govinfo.gov/content/pkg/USCODE-2024-title12/html/USCODE-2024-title12-chap27-sec2607.htm); the same clause requires "an abbreviated verbal disclosure of the existence of the arrangement" during the call; 12 CFR 1024.15(b), "Paragraph (b)(1) of this section shall not apply to the extent it is inconsistent with section 8(c)(4)(A) of RESPA" (https://www.ecfr.gov/api/versioner/v1/full/2026-12-07/title-12.xml?part=1024&section=1024.15). Confidence: high; medium for the one case of a lender that refers by telephone after the estimates. Counsel confirms the reading of "notwithstanding clause (i) or (ii)" for that case. The text prints a footnote mark "1" after "by telephone," in clause (ii): no quote can cross it.

## RESPA-AFBA-DISCLOSURE-TIMING: a loan with no good faith estimate

Kind: unclear
Status: applied

- Applied (step s06-disclosure-timing, plan regaudit-respa): the specification of RESPA-AFBA-DISCLOSURE-TIMING holds the decision of 2026-12-11 below, the telephone referral and the outcome `review_required`. The code, the schema fact `affiliated_business.loan_estimate_date` and the tests follow in later steps. Counsel still confirms the readings.
- Text: 1024.15(b)(1)(i) lets a lender give the disclosure when the good faith estimate or a statement under 1024.7(d) is provided. 1024.5(d) removes section 1024.7 for most loans that Regulation Z 1026.19(e) covers. The pinned files do not say which later time applies to those loans. 12 CFR 1024.15(b) also says that paragraph (b)(1) does not apply to the extent it is inconsistent with 12 U.S.C. 2607(c)(4)(A). 12 U.S.C. 2607 and 2604 are now pinned.
- Code: the evaluator follows the specification.
- Specification: the more restrictive reading. A loan with no good faith estimate and no statement gets no later time. Open question: can a lender use the date of the loan estimate?
Decision (orchestrator, owner direction 2026-12-10): no. The date of a loan estimate gives no later time, because the pinned text does not name it, so the disclosure is due at the time of the referral.
Decision (owner question 2, RESPA-F06, decided by the plan author for the owner on 2026-12-11; counsel must confirm): this reverses the owner decision of 2026-12-10 above. The line above stays as the history. For a referral by a lender, a disclosure on or before the recorded date of the estimates is `satisfied`. The estimates are the good faith estimate or, for a loan that 12 CFR 1024.5(d)(1) names, the first Loan Estimate. With no recorded date of the estimates, a disclosure after the referral is `unable_to_determine`. Basis: 12 U.S.C. 2607(c)(4)(A)(iii), for a referral by a lender, "at the time the estimates required under section 2604(c) of this title are provided (notwithstanding clause (i) or (ii))" (https://www.govinfo.gov/content/pkg/USCODE-2024-title12/html/USCODE-2024-title12-chap27-sec2607.htm); 12 U.S.C. 2604(c), "Each lender shall include with the booklet a good faith estimate of the amount or range of charges for specific settlement services" (https://www.govinfo.gov/content/pkg/USCODE-2024-title12/html/USCODE-2024-title12-chap27-sec2604.htm); comment 29(a)-4.ii of Regulation Z in 78 FR 79730, "compliance with the requirements of Sec. Sec. 1026.19(e) and (f), 1026.37, and 1026.38 satisfies the requirements of sections 4 and 5 of RESPA" (https://www.govinfo.gov/content/pkg/FR-2013-12-31/html/2013-28210.htm); 12 CFR 1024.15(b) (https://www.ecfr.gov/api/versioner/v1/full/2026-12-07/title-12.xml?part=1024&section=1024.15). Confidence: medium. Counsel confirms that the Loan Estimate is "the estimates required under section 2604(c)" for clause (iii), and says if a Loan Estimate that was late gives the later time. No agency text states the conclusion in these words.
- Cross-reference that is old (RESPA-F25): the fact `good_faith_estimate_or_statement_date` and the quote of 1024.15(b)(1)(i) name "a statement under section 1024.7(d)". The section 1024.7(d) is now the content and form of the good faith estimate and names no statement. The fact can stay.
- Limit (RESPA-F25): the evaluator tests the time by date. A disclosure on the day of the referral, after the referral, is in time. The specification must state this limit.

## RESPA-ESCROW-MONTHLY-PAYMENT: amount to maintain the cushion

Kind: unclear
Status: deferred

- Text: 1024.17(c)(1)(ii) permits one-twelfth of the annual payments and an added amount to maintain a cushion. It does not say how much of a monthly payment the added amount can be.
- Code: the evaluator follows the specification.
- Specification: a payment above one-twelfth that the file records as cushion maintenance is `review_required`.

## RESPA-COUNSELING-LIST-TIMING: home equity lines and business days

Kind: gap
Status: applied

- Text: 1024.20(b) permits the timing of 12 CFR 1026.40(b) for a home equity line. 12 CFR 1026.40 and 1026.2 are now pinned. 12 CFR 1026.40(b) gives the disclosures "not later than three business days following receipt of a consumer's application" in three named cases, else "at the time an application is provided". 12 CFR 1026.2(a)(6) defines the business day as "a day on which the creditor's offices are open to the public for carrying on substantially all of its business functions". 1024.2 defines a business day as a day on which the offices of the business entity are open to the public.
- Code: the evaluator follows the specification.
- Specification: a late or missing list on a home equity line is `review_required`. The case records the third business day, because the calendar of the institution is not in the pinned text.
- Decision (owner question 9, decided by the plan author for the owner on 2026-12-11; counsel must confirm): a late or missing counseling list on a home equity line is `not_satisfied`, because 12 CFR 1026.40(b) gives no later day than 12 CFR 1024.20(a)(1). The business day of 12 CFR 1026.40(b) is the general business day of 12 CFR 1026.2(a)(6), the same test as 12 CFR 1024.2, so the recorded third business day serves both. The calendar of the institution stays a recorded fact. Basis: https://www.ecfr.gov/api/versioner/v1/full/2026-12-07/title-12.xml?part=1026&section=1026.40; https://www.ecfr.gov/api/versioner/v1/full/2026-12-07/title-12.xml?part=1026&section=1026.2 (the list of sections with the other definition does not name 1026.40); https://www.ecfr.gov/api/versioner/v1/full/2026-12-07/title-12.xml?part=1024&section=1024.2. Confidence: high. Counsel confirms that the list can be late under 12 CFR 1024.20(b) only by the day count, and that the institution calendar is the same for both regulations. This replaces the `review_required` line above. A later step changes the specification and the evaluator.
- Applied (step s04-counseling-list): `RESPA-COUNSELING-LIST-TIMING` now gives `not_satisfied` for a late or missing list on a home equity line. It quotes 12 CFR 1026.40(b) and 12 CFR 1026.2(a)(6), and states that one recorded third business day serves both tests. With no recorded day the outcome is `unable_to_determine`. The code does not follow this yet: a later step (e03-counseling-list) changes it.

## RESPA-COUNSELING-LIST-SOURCE and RESPA-COUNSELING-LIST-FORM: a list that is not yet due

Kind: error
Status: applied

- Text: 12 CFR 1024.20(a)(1) gives the lender until the third business day. Before the end of that day the lender has broken no duty.
- Code: before, a recorded "no list provided" gave `not_satisfied` in the source rule and the form rule at any date, so the result was Non-Compliant before the last day (RESPA-F02, probes P6 and P7).
- Specification: a recorded "no list provided" is `not_satisfied` only when `RESPA-COUNSELING-LIST-TIMING` is `not_satisfied`. In each other case it is `unable_to_determine`. For probe P6 (no list, review date on the last day) the timing, source and form rules are `unable_to_determine`. For probe P7 (home equity line, no list, review date after the last day) the three rules are `not_satisfied`. A later step (e03-counseling-list) changes `_list_source` and `_list_form`.

## RESPA-COUNSELING-LIST-TIMING: two facts for "reverse mortgage"

Kind: error
Status: applied

- Text: 12 CFR 1024.2(b) (Federally related mortgage loan)(1)(ii)(F) covers "a home equity conversion mortgage, also frequently called a 'reverse mortgage,' issued by any maker of mortgage loans" named in (1)(ii)(A) to (D). 12 CFR 1024.20(c)(1) exempts "a reverse mortgage transaction subject to 12 CFR 1026.33(a)". The two tests are different (RESPA-F23).
- Code: one fact `reverse_mortgage` serves both tests. The pinned files do not hold 12 CFR 1026.33, so the evaluator cannot test its scope.
- Specification: `RESPA-COUNSELING-LIST-TIMING` names two facts: the coverage fact of paragraph (1)(ii)(F), and a fact "reverse mortgage transaction subject to 12 CFR 1026.33(a)" for the exemption. Only the second fact gives `does_not_apply`. If it is not recorded, the outcome is not `does_not_apply`. A later step (e03-counseling-list) changes the schema, `_list_timing` and the catalog field. The new fact name is open: counsel confirms it, and the schema step chooses it.

## Counseling list: more than one lender or applicant

Kind: gap
Status: applied

- Text: 1024.20(a)(3) and (a)(6) say that one list is enough when a broker or dealer gave it, when more than one lender is in the transaction, or when more than one applicant has primary liability. (a)(2) permits the list to be combined with other disclosures. (a)(3) makes the lender responsible.
- Code: the evaluator follows the specification.
- Specification: the timing rule reads that a list was provided to the applicant, by any of these persons. It has no requirement for the agreement between lenders.
- Answer (known issues review, class 2): the pinned 12 CFR 1024.20(a)(6) answers the question. One list given to any applicant with primary liability is enough, and the lenders agree who provides it. A later step states this in RESPA-COUNSELING-LIST-TIMING with the (a)(6) quote. The agreement between lenders is not a fact of one loan file: the evaluator tests no such agreement.

## Coverage rules: three or four RESPA-EXEMPT rules

Kind: contradiction
Status: applied

- Text: 12 CFR 1024.5(b) lists each of the four tests as an exemption.
- Code: the evaluator uses all four RESPA-EXEMPT rules as coverage rules. One `does_not_apply` removes the loan from the regime.
- Specification: "How the requirements work together" now says four.

## RESPA-COVERAGE-SECURITY: a contract that is not funded by a maker of mortgage loans

Kind: unclear
Status: applied

- Text: paragraph (2) of the definition covers an installment sales contract, land contract or contract for deed only if a maker of mortgage loans funds it in whole or in part.
- Code: with no lien, a contract that the file records as not funded in that way gives `does_not_apply`.
- Specification: `RESPA-COVERAGE-SECURITY` now names the funding in `does_not_apply`.

## RESPA-EXEMPT-TEMPORARY-FINANCING: conditions and the bridge loan fact

Kind: error
Status: applied

- Text: 1024.5(b)(3) states the permanent financing, transfer of title and term conditions for construction loans. The sentence on a commitment for permanent financing names no loan kind.
- Code: before, the evaluator read the conditions for each temporary loan. Now a new fact `temporary.construction_of_1_to_4_family_residential` recorded as false leaves only the commitment condition. A loan that the file records as not temporary `applies` when the bridge loan fact is not recorded.
- Specification: `RESPA-EXEMPT-TEMPORARY-FINANCING` now states this.

## RESPA-EXEMPT-VACANT-LAND: a home after two years with no lien on that property

Kind: unclear
Status: applied

- Text: 1024.5(b)(4) exempts a loan on vacant property unless the structure or home is there within two years.
- Code: a home after two years, with a record of no lien on that property, gives `does_not_apply`.
- Specification: the `does_not_apply` line of `RESPA-EXEMPT-VACANT-LAND` now names this case.

## RESPA-UNEARNED-FEE: a duplicate that is not recorded

Kind: unclear
Status: applied

- Text: 1024.14(c) says that duplicative fees are unearned fees.
- Code: a charge or split with no duplicate fact gives `unable_to_determine`. An empty list of charges records that there is no charge.
- Specification: `RESPA-UNEARNED-FEE` now states both.

## RESPA-COUNSELING-LIST-TIMING: a list from another person

Kind: unclear
Status: applied

- Text: 1024.20(a)(1) and (a)(3) name the lender, a mortgage broker and a dealer.
- Code: a list that another person provided counts as no list. A list with no recorded provider is not a pass. An exemption that is not recorded does not remove a recorded late list.
- Specification: `RESPA-COUNSELING-LIST-TIMING` now states these three points.

## RESPA-ESCROW-MONTHLY-PAYMENT: rounding

Kind: unclear
Status: applied

- Decision needed: counsel and the loan system vendor must say if a payment can be rounded up to the next cent.
- Text: 1024.17(c)(1)(ii) permits one-twelfth. It states no rounding allowance.
- Code: a payment that is more than the exact one-twelfth by less than one cent is not `satisfied`.
- Specification: `RESPA-ESCROW-MONTHLY-PAYMENT` now states this reading.
Decision (orchestrator, owner direction 2026-12-10): a payment is in whole cents, so the limit is one-twelfth rounded up to the next cent. This replaces the reading above.
Reading of the institution (RESPA-F17, owner question 6, decided by the plan author for the owner on 2026-12-11; counsel must confirm): the rounding to the next cent is an institution reading. The pinned text states no rounding. Step s02-citations labels it in the specification and keeps the outcome. The third institution reading is the start date of the pack values in `thresholds.yaml`, which is made up for the demonstration (RESPA-F17, item 3). No outcome changes in this step.

## Section 8: duties that a loan file cannot show

Kind: gap
Status: deferred

- Text: 1024.14(d) and (f) define thing of value and referral. 1024.14(g)(1)(vi) permits promotional activities that are not conditioned on referrals. 1024.15(c) defines control and affiliate relationship, with a 20 percent test. 1024.14(a) and (i) and 1024.15(a) and (e) state no duty.
- Code: the evaluator follows the specification.
- Specification: the case records whether a referral is to an affiliated provider and whether a payment is of a permitted kind. The evaluator does not apply the control test. Open question: how does the institution find its affiliated providers and its marketing agreements, so that the file records them?
Decision (orchestrator, owner direction 2026-12-10): the institution keeps its register of affiliates and marketing agreements outside the loan file, and the file records the result for each referral and payment. The register and the control test stay out of scope, because one loan file cannot show them.

## Citations in code-written wording with no authority

Kind: unclear
Status: applied

- Decision needed: for each citation, the owner of the specification must add the authority to the requirement, with a quote from a pinned source, or change the wording.
- Text: the record of a rule holds no authority for the paragraph that the wording cites. This entry makes no claim about the paragraph.
- Code: the code-written wording cites: 12 CFR 1024.20(a) (`RESPA-COUNSELING-LIST-TIMING`); 1024.17(c) (`RESPA-ESCROW-CUSHION`); section 1024.14 (the record retention rule).
- Specification: no change.
- Decision (step r04): the requirement has each cited paragraph as an authority with a verified quote. The record retention message now cites only 1024.14(h) and 1024.15(d).
- Correction (RESPA-F14, step s02-citations, plan regaudit-respa): the two parent authorities "12 CFR 1024.17(c)" and "12 CFR 1024.20(a)" are removed from the specification. Their quotes were the text of (c)(1) and (a)(1), so the cite did not name the paragraph of the quote. A message cites the exact paragraph: "12 CFR 1024.17(c)(5) and (c)(8)" for the cushion, "12 CFR 1024.20(a)(1)" for the list, and the definition paragraphs for the coverage rules. The messages and the catalog cites change in steps `m01-messages` and `c01-catalog`. Until then the code-written wording still cites the parent paragraphs.

## RESPA-ESCROW-STATEMENT-TIMING: an account at settlement that is not a loan condition

Kind: error
Status: open

- Finding: RESPA-F01. Owner question 1.
- Text: 12 CFR 1024.17(c)(2), "the servicer must prepare and deliver an initial escrow account statement to the borrower, as set forth in paragraph (g) of this section". 12 U.S.C. 2609(c)(1)(A), "Any servicer that has established an escrow account in connection with a federally related mortgage loan shall submit to the borrower" the statement. 12 U.S.C. 2609(c)(1)(B), "at closing ... or not later than the expiration of the 45-day period beginning on the date of the establishment of the escrow account". 12 U.S.C. 2609 is now pinned.
- Code: `RESPA-ESCROW-STATEMENT-TIMING` gives `does_not_apply` when `escrow.condition_of_loan` is false, also for an established account. A file with no statement can be Compliant.
- Specification: step s03-escrow applies the decision below. RESPA-ESCROW-STATEMENT-TIMING is for each account established at or before settlement, with quotes of (c)(2), (g)(2) and 12 U.S.C. 2609(c)(1)(A) and (B). With an account that is established, is not a loan condition and has no recorded `escrow.established_date`, the rule is `unable_to_determine`. It is `does_not_apply` only when the file records that no account is established. Probe P5 (no established date, no statement, review date 2027-06-01) gives `unable_to_determine` with `escrow.established_date` as the missing fact. With the date recorded as 2026-11-02, no statement and the same review date, it gives `not_satisfied`. The code changes in step `e01-escrow-statement`.
- Decision (decided by the plan author for the owner on 2026-12-11; counsel must confirm): yes. The rule applies to each account established at or before settlement. For an account that is not a loan condition the last day is 45 calendar days after `escrow.established_date`. For a loan condition account the last day stays 45 calendar days after settlement. The rule is `does_not_apply` only when no account is established. Basis: https://www.govinfo.gov/content/pkg/USCODE-2024-title12/html/USCODE-2024-title12-chap27-sec2609.htm (12 U.S.C. 2609(c)(1)(A) and (B)); https://www.ecfr.gov/api/versioner/v1/full/2026-12-07/title-12.xml?part=1024&section=1024.17 (the pinned 12 CFR 1024.17(c)(2)). Confidence: high. Counsel confirms that 12 CFR 1024.17(g)(1) sets no earlier day than 45 calendar days for an account at settlement that is not a loan condition.

## RESPA-ESCROW-*: voluntary agreement above the limits

Kind: gap
Status: open

- Finding: RESPA-F07.
- Text: 12 CFR 1024.17(f)(2)(iii), "the servicer and the borrower may enter into a voluntary agreement for the forthcoming escrow accounting year for the borrower to deposit funds into the escrow account for that year greater than the limits established under paragraph (c) of this section". Such an agreement covers one escrow accounting year only.
- Code: a deposit above a limit is always `not_satisfied`. The schema has no fact for the agreement.
- Specification: step s03-escrow makes the change. In RESPA-ESCROW-CUSHION, RESPA-ESCROW-SETTLEMENT-DEPOSIT and RESPA-ESCROW-MONTHLY-PAYMENT, an amount above the limit with a recorded voluntary agreement of 1024.17(f)(2)(iii) for one escrow accounting year is `review_required`. A recorded agreement that covers more than one escrow accounting year is not an agreement of (f)(2)(iii): the amount stays `not_satisfied`. The text says "After an initial or annual escrow analysis has been performed", so the agreement can apply to the first year after the initial analysis. Probe P23 (cushion 700, limit 600) gives `not_satisfied` with no agreement and `review_required` with the agreement. Open question for counsel: can the agreement apply to the escrow accounting year of the initial analysis itself? The code changes in step `e02-escrow-limits`.
- Code (step e02-escrow-limits, evaluator 0.3.0): `escrow.voluntary_agreement_years` records the number of escrow accounting years that the agreement covers. A value of 1 gives `review_required` for an amount above a limit. A larger value or no value keeps `not_satisfied`. The code does not test the date of the agreement.

## RESPA-ESCROW-MONTHLY-PAYMENT: payment periods that are not monthly

Kind: gap
Status: open

- Finding: RESPA-F08.
- Text: 12 CFR 1024.17(a), "If an escrow account involves biweekly or any other payment period, the requirements in this section shall be modified accordingly."
- Code: the rule tests one-twelfth for each account. A quarterly payment fails.
- Specification: step s03-escrow quotes 1024.17(a) in RESPA-ESCROW-MONTHLY-PAYMENT and records the number of escrow payments in a year. For 12 the rule stays as it is. For another number the rule is `review_required`, because the text gives no formula. Probe P22 (a payment of 900, annual disbursements 3600, 4 payments in a year) gives `review_required`. A division of the annual payments by that number is an institution reading that the owner can add. Counsel confirms the reading. The code changes in step `e02-escrow-limits`.
- Code (step e02-escrow-limits, evaluator 0.3.0): `escrow.payments_per_year` records the number of payments. A number other than 12 gives `review_required` when the monthly payment and the annual payments are recorded. The code does not divide the annual payments by that number.

## RESPA-ESCROW-STATEMENT-CONTENT: the separate document

Kind: gap
Status: open

- Finding: RESPA-F09.
- Text: 12 CFR 1024.17(g)(1)(ii), "If the servicer does not incorporate the initial escrow account statement into the HUD-1 or HUD-1A settlement statement, then the servicer shall submit the initial escrow account statement to the borrower as a separate document."
- Code: the seven items of the content rule have no item for this duty.
- Specification: step s03-escrow adds to RESPA-ESCROW-STATEMENT-CONTENT one item for (g)(1)(ii): the statement is a separate document, or it is part of the HUD-1 or HUD-1A. It also holds 12 CFR 1024.17(h)(3): the statement identifies each payee, or the use of the funds, and shows each payment and disbursement date of a payee that gets more than one payment. An electronic statement uses 12 CFR 1024.3 (see "RESPA-AFBA-DISCLOSURE: a separate electronic document"). The code changes in step `e01-escrow-statement`.

## RESPA-AFBA-RETURN: a payment that 1024.14(g) lists and bona fide loans

Kind: error
Status: applied

- Applied (step s05-affiliated-business): `RESPA-AFBA-RETURN` now tests variation with referrals only for a return on ownership or franchise. A payment that 1024.14(g) lists is not tested for variation. The requirement quotes (b)(3)(i)(B), (ii)(A), (ii)(C) and (iv) and names a kind for a bona fide business loan, advance or capital or equity contribution between affiliates. That kind is `satisfied` with a recorded ordinary business purpose and no referral fee. With no recorded purpose it is `unable_to_determine`. The name of the kind is open: counsel confirms it and the schema step chooses it. The code does not follow this yet: a later step changes it.
- Finding: RESPA-F03.
- Text: 12 CFR 1024.15(b)(3), "The only thing of value that is received from the arrangement other than payments listed in § 1024.14(g) is a return on an ownership interest or franchise relationship." 12 CFR 1024.15(b)(3)(ii)(B), a return on an ownership interest does not include "Any payment which varies according to the relative amount of referrals". 12 CFR 1024.15(b)(3)(i)(B), "Bona fide business loans, advances, and capital or equity contributions between entities in an affiliate relationship (in any direction), are not prohibited". 12 CFR 1024.14(g)(1)(vii), "An employer's payment to its own employees for any referral activities."
- Code: the rule fails each payment with `varies_with_referrals` true, of any kind. The schema has no kind for a bona fide loan, advance or contribution.
- Specification: the variation test applies to a return on ownership or franchise only. A payment that 1024.14(g) lists is not tested for variation. A new kind holds the loans, advances and contributions of (b)(3)(i)(B) and is permitted with a recorded ordinary business purpose. The authorities (b)(3)(i)(B), (ii)(A), (ii)(C) and (iv) need quotes. A later step makes the change. Counsel confirms the new kind.

## RESPA-COVERAGE-LENDER: the creditor condition and the State agency exclusion

Kind: error
Status: applied

- Applied (step s07-coverage-result, plan regaudit-respa): the quote of paragraph (1)(ii)(D) in `RESPA-COVERAGE-LENDER` is now the whole sentence, with the State agency exclusion. The (D) path is true only when the file records a creditor, as defined in 15 U.S.C. 1602(g), that is not an agency or instrumentality of a State, and that makes or invests in residential real estate loans of more than $1,000,000 per year. The code follows in step `e08-coverage-result`: it adds two schema facts (the creditor, and the State agency or instrumentality) and changes `_lender` and `LenderTests`. The names of the facts are open: counsel confirms them and the schema step chooses them.
- Applied (step e08-coverage-result, plan regaudit-respa): the schema has `lender.creditor_under_15_usc_1602g` and `lender.state_agency_or_instrumentality`. `_lender` reads them only when the yearly volume is above the limit. The transaction kind `change_not_a_refinancing` has the facts `transaction.same_lender`, `transaction.refinancing_exclusion` (the five paragraphs) and `transaction.exclusion_conditions_met`. A failure with coverage not determined gives Potential Issue. `EVALUATOR_VERSION` and the pack version are 0.9.0. Counsel confirms the fact names.
- Finding: RESPA-F11.
- Text: 12 CFR 1024.2(b) (Federally related mortgage loan)(1)(ii)(D), "Is made in whole or in part by a "creditor," as defined in section 103(g) of the Consumer Credit Protection Act (15 U.S.C. 1602(g)), that makes or invests in residential real estate loans aggregating more than $1,000,000 per year. For purposes of this definition, the term "creditor" does not include any agency or instrumentality of any State". 15 U.S.C. 1602(g) is not pinned.
- Code: any lender with more than $1,000,000 a year gives `applies`.
- Specification: with no recorded creditor, or a recorded State agency or instrumentality, the (D) path does not give `applies`. An association that the Farm Credit Administration regulates meets paragraph (1)(ii)(A), so this path does not decide its loans.

## RESPA-EXEMPT-TRANSACTION: the limits of "Refinancing"

Kind: gap
Status: applied

- Applied (step s07-coverage-result, plan regaudit-respa): `RESPA-EXEMPT-TRANSACTION` quotes the definition "Refinancing", 12 CFR 1026.20(a) and the preamble of 59 FR 6506, and holds the rule below. It states that the first assignment of a dealer loan is not a secondary market transaction. It says "permission is required" and no longer says "and obtained" (RESPA-F25). The code and the schema follow in step `e08-coverage-result`: a transaction kind for each of the five changes, the same-lender fact and the fact that the conditions of its paragraph are met. The fixed rate to variable rate exception of the 1994 preamble is not held. It stays a question for counsel.
- Finding: RESPA-F10. Owner question 5.
- Text: 12 CFR 1024.2(b) (Refinancing), "The following shall not be treated as a refinancing, even when the existing obligation is satisfied and replaced by a new obligation with the same lender", with five transactions: a renewal of a single payment obligation with no change in the original terms, a reduction in the annual percentage rate, an agreement involving a court proceeding, a workout agreement and the renewal of optional insurance. 12 CFR 1024.5(b)(7), "Neither the creation of a dealer loan or dealer consumer credit contract, nor the first assignment of such loan or contract to a lender, is a secondary market transaction". 12 CFR 1026.20(a), "A refinancing is a new transaction requiring new disclosures to the consumer." (now pinned). 59 FR 6506 is now pinned.
- Code: the schema has only `new_loan` and `refinancing`. The five changes get each duty.
- Decision (decided by the plan author for the owner on 2026-12-11; counsel must confirm): a recorded change of one of the five kinds, with the same lender and with the conditions of its paragraph recorded as met, is `does_not_apply` in RESPA-EXEMPT-TRANSACTION. With a new lender, or with the conditions recorded as not met, it is a refinancing and `applies`. A fact that is not recorded gives `unable_to_determine`. The first assignment of a dealer loan is not a secondary market transaction. Basis: https://www.govinfo.gov/content/pkg/FR-1994-02-10/html/94-3035.htm (59 FR 6506, "a refinancing is a covered transaction if a new obligation is created to satisfy an existing obligation with the same lender" and "If the transaction only involves a modification of an existing obligation with the same borrower ..., the transaction is not covered"); https://www.ecfr.gov/api/versioner/v1/full/2026-12-07/title-12.xml?part=1024&section=1024.2; https://www.ecfr.gov/api/versioner/v1/full/2026-12-07/title-12.xml?part=1026&section=1026.20. Confidence: medium. Counsel confirms that such a change starts no duty of Regulation X at origination, and reads the exception of the 1994 preamble for a change from a fixed rate to a variable rate. The preamble is from HUD. No text of the Bureau was found.

## RESPA-AFBA-DISCLOSURE: a separate electronic document

Kind: gap
Status: applied

- Applied (step s05-affiliated-business): `RESPA-AFBA-DISCLOSURE` now reads "separate" as a separate paper, or a separate electronic document with recorded E-Sign consent, and quotes the pinned 12 CFR 1024.3. An electronic document with no recorded consent fact is `unable_to_determine`. With consent recorded as not given it is `not_satisfied`. The code does not follow this yet: a later step (e07-disclosure-record) adds the facts.
- Finding: RESPA-F12. Owner question 4.
- Text: 12 CFR 1024.3, "The disclosures required by this part may be provided in electronic form, subject to compliance with the consumer consent and other applicable provisions" of the E-Sign Act (now pinned). 12 CFR 1024.15(b)(1), "The disclosures must be provided on a separate piece of paper". 12 U.S.C. 2607(c)(4)(A)(i) names "a referral made in writing or by electronic media" and "a notation in a written, electronic, or similar system of records".
- Code: `separate_paper` cannot record an electronic disclosure. The file must record false (a failure) or true (not exact).
- Decision (decided by the plan author for the owner on 2026-12-11; counsel must confirm): yes. A recorded separate electronic document with recorded consent meets "a separate piece of paper". Electronic form with no recorded consent is `unable_to_determine`. Basis: https://www.ecfr.gov/api/versioner/v1/full/2026-12-07/title-12.xml?part=1024&section=1024.3; https://www.govinfo.gov/content/pkg/USCODE-2024-title12/html/USCODE-2024-title12-chap27-sec2607.htm; the pinned 12 CFR 1024.15(b)(1)(iii), which calls the conditions "the disclosure requirements of this section". Confidence: high. Counsel confirms that the disclosure of 12 CFR 1024.15(b)(1), a condition of an exemption, is a disclosure "required by this part" in the sense of 12 CFR 1024.3. The E-Sign Act is not pinned: the case records the consent.

## RESPA-AFBA-*: a failed condition is the loss of the exemption

Kind: unclear
Status: open

- Finding: RESPA-F18, item 2. Owner question 7.
- Text: 12 CFR 1024.15(b), an arrangement "is not a violation of section 8 of RESPA (12 U.S.C. 2607)" and of 1024.14 "if the conditions set forth in this section are satisfied". 12 U.S.C. 2607(c), "Nothing in this section shall be construed as prohibiting ... (4) affiliated business arrangements so long as" the three conditions are met. 12 CFR 1024.14(d), a thing of value includes "retained or increased earnings, increased equity in a parent or subsidiary entity".
- Code: a failed condition alone gives Non-Compliant.
- Specification (step s08-exemption-result, plan regaudit-respa): the five RESPA-AFBA rules cite the first sentence of 12 CFR 1024.15(b) and say that `not_satisfied` means that the arrangement has no exemption. RESPA-AFBA-DISCLOSURE quotes "so long as" of 12 U.S.C. 2607(c)(4). The section "Classification and result" has the mapping below. The old mapping was: any `not_satisfied` duty rule gives Non-Compliant. The code follows in step `e09-exemption-result`.
- Decision (decided by the plan author for the owner on 2026-12-11; counsel must confirm): a failed condition is the loss of the exemption. The result is Non-Compliant only when the file also records a thing of value from the arrangement that 12 CFR 1024.14(g) does not list, or another failed rule. With a recorded list that has no such thing of value, the result is Potential Issue with the status Review Required. Basis: https://www.ecfr.gov/api/versioner/v1/full/2026-12-07/title-12.xml?part=1024&section=1024.15; https://www.govinfo.gov/content/pkg/USCODE-2024-title12/html/USCODE-2024-title12-chap27-sec2607.htm; https://www.ecfr.gov/api/versioner/v1/full/2026-12-07/title-12.xml?part=1024&section=1024.14. Confidence: medium.
- Point against the decision: the consent order 2014-CFPB-0005 of 2014-05-28 (https://files.consumerfinance.gov/f/201405_cfpb_consent-order_realty-south-and-title-south.pdf, a PDF read as text) says that the respondents "violated Section 8(a) of RESPA by giving and receiving a thing of value" and that the disclosure did not meet the safe harbor of 12 U.S.C. 2607(c)(4). Also 12 U.S.C. 2607(d)(3) uses the words "a violation of the provisions of subsection (c)(4)(A)" for a person that does not give the disclosure. Counsel confirms the reading against these words, and that a return on ownership with no exemption counts as a thing of value for a referral.
- Other points of RESPA-F18 for the catalog step: the catalog says "needs" and "must not" for a condition of an exemption; the requirement of RESPA-EXEMPT-VACANT-LAND leaves out "within two years of settlement"; "this federal home loan law" is not a name of RESPA.

## RESPA-AFBA-DISCLOSURE-CONTENT and RESPA-AFBA-DISCLOSURE-TIMING: a claimed bona fide error

Kind: error
Status: applied

- Finding: RESPA-F04.
- Text: 12 CFR 1024.15(b)(1)(iii), "Failure to comply with the disclosure requirements of this section may be overcome if the person making a referral can prove by a preponderance of the evidence that procedures reasonably adopted to result in compliance with these conditions have been maintained". Content and time are disclosure requirements of that section.
- Code: only `RESPA-AFBA-DISCLOSURE` gives `review_required` for a claimed bona fide error. The content rule and the timing rule give `not_satisfied`, so the result stays Non-Compliant.
- Specification: step s05-affiliated-business adds `review_required` and the (b)(1)(iii) authority to both rules. A failure with a claimed bona fide error is `review_required`. The result is then Potential Issue with the status Review Required, unless another rule fails. The times of the timing rule do not change. The code changes in step `e05-bona-fide-error`.

## RESPA-RECORD-RETENTION: a disclosure that was given

Kind: error
Status: applied

- Finding: RESPA-F05.
- Text: 12 CFR 1024.15(d), "Any documents provided pursuant to this section shall be retained for 5 years after the date of execution." The disclosure of 12 CFR 1024.15(b)(1) is a document provided under that section.
- Code: with a given disclosure and an empty list `section_8_documents`, the rule gives `does_not_apply`, so the result can be Compliant with no record of retention.
- Specification: step s05-affiliated-business changes the `does_not_apply` line. The rule is `does_not_apply` only when the file records that no document was provided and records no disclosure that was given. With a recorded given disclosure and an empty list, the rule is `unable_to_determine` with `section_8_documents` as the missing fact. The code changes in step `e07-disclosure-record`.

## RESPA-REFERRAL-FEE and RESPA-UNEARNED-FEE: facts that the file must record

Kind: error
Status: applied

- Finding: RESPA-F19.
- Text: 12 CFR 1024.14(e), "When a thing of value is received repeatedly and is connected in any way with the volume or value of the business referred, the receipt of the thing of value is evidence". 12 CFR 1024.14(g)(2), "If the payment of a thing of value bears no reasonable relationship to the market value of the goods or services provided, then the excess is not for services or goods actually performed or provided." 12 CFR 1024.14(g)(3), the payment "must be for services that are actual, necessary and distinct from the primary services provided by such person."
- Code: a payment with a recorded kind and no other fact gives `satisfied` in `RESPA-REFERRAL-FEE`. `RESPA-UNEARNED-FEE` reads a missing added-service fact the same way.
- Specification: step s05-affiliated-business makes a recorded payment with no repeated-receipt fact or no market-value fact `unable_to_determine` in `RESPA-REFERRAL-FEE`. `RESPA-UNEARNED-FEE` names the added-service facts in `unable_to_determine`. The code changes in step `e04-section-8-payments`.

## Classification and result: a failure with coverage not determined

Kind: gap
Status: applied

- Applied (step s07-coverage-result, plan regaudit-respa): the specification has a section "Classification and result" with the mapping of `rules.py`. A recorded failure with coverage not determined gives Potential Issue. The code follows in step `e08-coverage-result`: it now gives Non-Compliant in this case, and `ClassificationTests` gets the test.

- Finding: RESPA-F22. Owner question 8.
- Text: 12 CFR 1024.5(a), "RESPA and this part apply to federally related mortgage loans, except as provided in paragraphs (b) and (d) of this section."
- Code: when a coverage fact is missing and a duty rule fails, the record says classification Unable To Determine and result Non-Compliant. The specification has no section on the mapping.
- Decision (decided by the plan author for the owner on 2026-12-11; counsel must confirm): the result is Potential Issue. A duty of Regulation X exists only for a covered loan, so the evaluator cannot state Non-Compliant. The specification gets a section "Classification and result" with the mapping. The owner accepted this default on 2026-12-11.

## Notes of the audit that need no change of outcome

Kind: unclear
Status: open

- Finding: RESPA-F25.
- `lender_requires_provider` (timing rule) and `use_required` with `required_by` (required-use rule) record one thing. A file can record `lender_requires_provider` true with `use_required` false. A later step adds a consistency check or uses one fact.
- Applied (step s07-coverage-result): `RESPA-EXEMPT-TRANSACTION` now says "permission is required" and no longer says "and obtained", because no fact records it. The code reads the right to approve only, which agrees with 12 CFR 1024.5(b)(5).
- The old cross-reference to 1024.7(d) and the date limit of the disclosure time are in "RESPA-AFBA-DISCLOSURE-TIMING: a loan with no good faith estimate".
- The specification says "settlement". The scope note and the prompt say "after closing". 12 CFR 1024.2(b) (Settlement) permits "closing". Use one term.
- The value `other` of `delivery_method` means "not delivered", because 12 CFR 1024.20(a)(4) permits delivery "by other means". The schema needs a description.
- `sample_loan.json` (`respa_case`) has each escrow amount at its limit, a list on the first business day and a "closing-file" entry in `section_8_documents` with no affiliated referral. It is a shared file: the parent plan repairs it.
