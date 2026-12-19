---
gist: "Read me when: you prepare the first meeting of a project, as a project team or a prospective vendor."
---

# Kickoff: what is already discovered

This page is for a project team and a prospective vendor. The material sets the agenda of the first meeting. The discovery of these regimes is done. Come prepared, and do not sell or buy that discovery again.

## What is proven and what is not

A script proved that each quote is in the pinned regulation text. Nothing proves that a rule reads the regulation correctly. No lawyer reviewed the specifications.

## What you get

| Item | Location | What it is for |
| --- | --- | --- |
| Regime specifications | [specs/regimes/](../specs/regimes/README.md) | What each regime decides, from which regulation text, with rule IDs and outcomes. |
| Evaluator tests | `tests/test_<key>_evaluator.py` | Examples of each outcome of each requirement. A new system must give the same answers or explain why not. |
| Traceability file | [traceability.md](./traceability.md) | Each requirement with its basis, mark, citations and tested outcomes. |
| Open questions | the list below, from `specs/regimes/issues/` | The agenda items. |

The values with the mark S were made up for the demonstration. Your institution must replace them. The regimes review a loan file at origination. The flood regime also keeps the force placement duty. Funds pricing, loan servicing and the general ledger are not included.

## Open questions

There were 150 open questions on 2026-12-13. There were 223 on 2026-12-10. Each one is an entry with the status `deferred` in the issue file of its regime. The heading there has the same topic, and the entry gives the regulation text, the behavior of the code and the present reading. To count the entries again, count the lines that start with `Status: deferred`.

The audit of December 2026 closed or changed many of the questions. The number in each heading below is the historical count from that audit. For live issue dispositions and residuals, see [the joined issue ledger](./rdd-issues.md). The tables list the questions that the first discovery found, so the issue file of the regime is the current list. The audit also added answers that counsel must confirm: see [the audit of December 2026](./audit-2026-12.md).

"Who decides" is a proposal for the meeting, not a finding:

- **Institution**: policy, procedure, scope or a fact about how the lender works. Includes the question whether to add a duty that this plan left out.
- **Counsel**: how to read a regulation or a statute.
- **Vendor**: what a system must record, calculate or enforce.

Many questions need more than one of these. The column names the one that decides first.

### Ability to repay and qualified mortgages ([12](../specs/regimes/issues/atr.md))

| Question | Who decides |
| --- | --- |
| Which definitions in sections that are not pinned must be added, and who gives each result as a fact? | Counsel |
| When does a qualified mortgage get the safe harbor or the presumption of compliance? | Counsel |
| Must the debt ratio be tested again with the qualified mortgage payment? | Counsel |
| Which other qualified mortgage types does the lender use? | Institution |
| Does the points and fees cure for old loans matter to the portfolio? | Institution |
| Does any lender of the group claim the nonprofit creditor exemption? | Institution |
| Which other exemptions of 12 CFR 1026.3 apply to the products? | Counsel |
| What is a "materially lower" payment for a non-standard refinance? | Counsel |
| What debt-to-income or residual income limit does the lender set? | Institution |
| Does the lender offer prepayment penalties through brokers or originators? | Institution |
| Can an exempt loan have a prepayment penalty? | Counsel |
| How does the lender watch for open-end plans that evade the rule? | Institution |
| Do PACE escrow and PACE company duties apply? | Institution |
| Which text sets record retention for the determination? | Counsel |

### Cross-regime audit ([1](../specs/regimes/issues/auditor.md))

| Question | Who decides |
| --- | --- |
| Which two decision dates are the same event and must agree? | Institution |
| What is the written policy for the consistency checks, severities and rounding? | Institution |
| Must the audit record the checks that did not run? | Institution |
| Must shared missing facts use the full field name? | Vendor |
| Must the auditor check the citations of examiner paragraphs again? | Institution |

### Farm Credit borrower rights ([13](../specs/regimes/issues/brr.md))

| Question | Who decides |
| --- | --- |
| Which disclosures does 12 CFR 617.7135 require? | Counsel |
| What does 12 CFR 617.7015 require for a waiver on a loan sale? | Counsel |
| When does the Act otherwise require borrower rights for a syndication? | Counsel |
| Does the rate review notice apply to a loan under the Truth in Lending Act? | Counsel |
| How many days make a decision notice prompt? | Institution |
| Is an approval on other terms an adverse credit decision? | Counsel |
| What does the lender do with a late or oral request for review? | Institution |
| Must rate review and explanation on request be in scope? | Institution |
| Which other credit review committee duties must be tested? | Institution |
| Where are the effective interest rate policies, and who tests them? | Institution |
| How are paper notices for a primary residence controlled after closing? | Institution |
| Which day is the last day for a disclosure to an existing borrower with no named event? | Counsel |
| How must the system handle a notice recorded as not sent that also has a date? | Vendor |
| Which outcome applies when two waiver paths are open? | Counsel |
| Can a review notice have a date before the decision? | Vendor |
| How does the file show that no review decision exists? | Vendor |
| From which effective date do the day counts apply? | Counsel |
| Must distressed loan rights be part of a servicing review? | Institution |

### Collateral evaluation ([6](../specs/regimes/issues/cev.md))

| Question | Who decides |
| --- | --- |
| Is it correct that no loan purpose is exempt? | Counsel |
| What are the board criteria for appraisals and the age limit of an evaluation? | Institution |
| What periodic collateral inspections do the standards require? | Institution |
| When has the FCA required an appraisal? | Institution |
| How does section 1.10(a) of the Act affect the appraisal value? | Counsel |
| Does the evaluator interest ban reach all collateral? | Counsel |
| Do the director and officer bans reach all collateral? | Counsel |
| What do the internal control procedures of 12 CFR 618.8430 require? | Institution |
| How are appraiser credentials and USPAP compliance checked? | Vendor |
| When is a staff evaluator of another institution under joint management? | Institution |

### Equal Credit Opportunity Act ([10](../specs/regimes/issues/ecoa.md))

| Question | Who decides |
| --- | --- |
| Which small business notice exceptions does the lender use? | Institution |
| Which credit is trade credit or factoring, and does the system record it? | Vendor |
| Who is the primary applicant of a joint application? | Institution |
| Which state law and instrument support a spouse signature? | Counsel |
| Did the lender require that the spouse be the additional party? | Vendor |
| Does the lender treat an approved application as withdrawn? | Institution |
| How are third-party applications and their notices handled? | Institution |
| How does the system track requests for a statement of reasons? | Vendor |
| How are oral requests for information recorded? | Vendor |
| Which account action exclusions must the system record? | Vendor |
| Which limits on information requests must be tested? | Institution |
| Which evaluation duties must be tested? | Institution |
| Which credit extension duties must be tested? | Institution |
| How does the system record a counteroffer notice that was not sent? | Vendor |
| Which loan origination IDs match these rules? | Institution |

### Eligibility and scope of financing ([9](../specs/regimes/issues/elig.md))

| Question | Who decides |
| --- | --- |
| Which rules apply to loans of other financing institutions? | Counsel |
| Does the lender make similar-entity participations or title III loans? | Institution |
| What do agricultural and aquatic terms mean for this lender? | Institution |
| How does the lender decide that a loan is primarily agricultural? | Institution |
| Does the preferred part-time farmer position permit a need that is not agricultural? | Counsel |
| What measure limits conservative and restricted credit? | Institution |
| Are the five processing and marketing paths alternatives? | Counsel |
| Who monitors the 15 percent portfolio limits? | Institution |
| Who tests the reports and board policies? | Institution |
| What do sections 1.7(a) and 8.0 of the Act require? | Counsel |
| Can a home value above the 75th percentile be moderately priced? | Counsel |
| How are homes counted for the one rural home rule? | Counsel |
| Which outcome wins for a similar-entity participation under title III? | Counsel |
| What does a recorded path 1 that the facts do not meet give? | Counsel |
| Are the two facts for credit that is not agricultural one fact? | Vendor |
| How does the system record a loan that did not close? | Vendor |
| Does the lender operate under section 1.7(a)? | Institution |
| From which effective date do the pack values apply? | Counsel |

### E-SIGN consumer consent ([4](../specs/regimes/issues/esign.md))

| Question | Who decides |
| --- | --- |
| Which definitions of 15 U.S.C. 7006 apply? | Counsel |
| When is a loan in or affecting interstate commerce? | Counsel |
| How many days make a withdrawal effective? | Institution |
| Which institution policy values must the pack hold? | Institution |
| Must non-consumer electronic records be checked for retention? | Counsel |
| How are the content and time of other disclosures preserved? | Counsel |
| What is the effect of no electronic consent on a contract? | Counsel |
| How are records kept after the loan closes? | Vendor |
| Do the validity, signature and agency provisions matter to the products? | Counsel |
| How is the proximity of posted notices kept? | Institution |
| Do student loans or guaranteed loans occur in the portfolio? | Institution |

### Fair Credit Reporting Act ([9](../specs/regimes/issues/fcra.md))

| Question | Who decides |
| --- | --- |
| How is the primary purpose of mixed credit found, and is agriculture a business purpose? | Counsel |
| What must the adverse action score disclosure contain under 15 U.S.C. 1681g? | Counsel |
| Does a deadline apply to the adverse action notice? | Counsel |
| What is the section 609(g) disclosure, and does the system record it? | Vendor |
| Which top tier group applies with five or more pricing tiers? | Counsel |
| Does the lender use the model forms of appendix H? | Institution |
| Which score distribution display does the lender use? | Vendor |
| Does the lender raise rates after an account review? | Institution |
| Do card, automobile or point-of-sale credit rules apply? | Institution |
| Who validates the cutoff score method? | Institution |
| Does the system limit notices to one for each credit extension? | Vendor |
| Does the lender send written solicitations? | Institution |
| Are any persons or identity theft duties in scope? | Institution |
| When can a liability defense apply to a duty that was not met? | Counsel |
| Is a risk-based pricing notice at the time of application permitted? | Counsel |
| Which loan origination IDs match these rules? | Institution |

### Flood zone determination and flood insurance ([10](../specs/regimes/issues/fzd.md))

| Question | Who decides |
| --- | --- |
| Must a repeated citation appear once in the catalog? | Institution |
| How does the system record a private policy that the institution refused? | Vendor |
| Must the policy cover the full term of the loan? | Counsel |
| Is the outcome correct when no insurance record exists? | Institution |
| Must the determination form be dated before the transaction? | Counsel |
| When is the servicer notice late? | Counsel |
| When is statement (b)(3) of the flood notice applicable? | Counsel |
| How much time before the transaction is reasonable for the notice? | Institution |
| Do force placement duties belong to a servicing review? | Institution |
| Which loan origination IDs match these rules? | Institution |

### Home Mortgage Disclosure Act ([15](../specs/regimes/issues/hmda.md))

| Question | Who decides |
| --- | --- |
| Is the lender a covered financial institution, and how is it shown? | Institution |
| Does a loan with the purpose "other" have a home purchase or improvement part? | Institution |
| How does the lender judge unimproved land and temporary financing? | Institution |
| Does the institution report volume-excluded loans voluntarily? | Institution |
| Must the action date be on or after the application date? | Counsel |
| Which preapproval requests does the system collect? | Vendor |
| Which facts show that a rate spread applies? | Vendor |
| Does the institution report part of the optional data? | Institution |
| Do the loan counts leave out excluded transactions? | Vendor |
| Who controls quarterly recording? | Institution |
| What is the length of the LEI? | Vendor |
| Who tests that the ULI is unique and does not identify the applicant? | Vendor |
| Which value formats must the register accept? | Vendor |
| Which amount basis applies to each transaction type? | Vendor |
| What age and income are reported for an applicant that is not a natural person? | Counsel |
| How are the other appendix B collection duties handled? | Counsel |
| When does a purchased loan have no originator identifier? | Counsel |
| Which loan origination IDs match these rules? | Institution |

### Higher-priced mortgage loans ([12](../specs/regimes/issues/hpml.md))

| Question | Who decides |
| --- | --- |
| How is the comparable transaction for the APOR selected? | Vendor |
| Is the conforming limit baseline method correct? | Institution |
| Is the creditor eligible for the escrow exemption? | Counsel |
| Does the insured depository escrow exemption apply? | Counsel |
| Which contents must the escrow account have? | Vendor |
| Must each appraisal element and the safe harbor be tested? | Institution |
| Are the criteria of a named appraisal exemption met? | Counsel |
| Which definition of business day does the system count with? | Vendor |
| How is E-SIGN consent applied to an electronic appraisal copy? | Vendor |
| How does the lender watch for open-end evasion? | Institution |
| Which loan origination IDs match these rules? | Institution |

### High volatility commercial real estate ([0](../specs/regimes/issues/hvcre.md))

| Question | Who decides |
| --- | --- |
| What do the definitions of agricultural land and eligible borrower require? | Counsel |
| How is the value made, and is it a permitted appraisal or evaluation? | Institution |
| What is the Appendix A loan-to-value limit for each property type? | Counsel |

### Lending and leasing limit ([4](../specs/regimes/issues/llim.md))

| Question | Who decides |
| --- | --- |
| Is it correct that no loan purpose is exempt? | Counsel |
| What do the exemptions of 12 CFR 615.5090 change? | Counsel |
| Can an advance on an earlier commitment exceed the limit? | Counsel |
| What is the effect of the extension after a merger? | Counsel |
| Who monitors a market value decline of United States obligations? | Institution |
| Who monitors compliance after the loan is made? | Institution |
| What must a guaranty agreement contain under 12 CFR 614.4345? | Counsel |
| Which borrowers does the definition exclude? | Counsel |
| Which underwriting standards of 12 CFR 614.4150 apply? | Institution |
| Do look-through note limits matter? | Institution |
| How is the lending limit base calculated and approved? | Institution |
| Does the attribution table or the paragraph text govern? | Counsel |
| Does the institution need a duty from FCA administrative action in the file? | Institution |
| How does the system treat a borrower of a kind that is not recorded? | Vendor |
| How does the loan file show what its total holds? | Vendor |
| What does an absent collectibility fact mean for a charged-off amount? | Counsel |
| What applies to a purchase with no recorded purchased interest? | Counsel |
| Can two excluded portions of one loan overlap? | Counsel |
| What is the compliance result when a claimed exclusion fails but the total is within the limit? | Institution |
| From which effective date do the pack values apply? | Counsel |

### Military Lending Act ([10](../specs/regimes/issues/mla.md))

| Question | Who decides |
| --- | --- |
| Which Regulation Z meanings and exemptions apply? | Counsel |
| Is the split word in the pinned statute acceptable? | Counsel |
| Does a purchase exemption apply when the credit also gives other money? | Counsel |
| Is the lender a creditor under the definition? | Counsel |
| How is a dependent identified? | Vendor |
| Is the paragraph reference in 232.3(g)(4) an error? | Counsel |
| How much weight does an own method of status check have? | Counsel |
| Does the rollover ban follow the regulation or the statute words? | Counsel |
| Are the account access exceptions valid against the statute? | Counsel |
| How are the Regulation Z disclosures of 232.6(a)(2) tested? | Institution |
| When is a refinance or renewal a new transaction? | Counsel |
| Who monitors fees in a billing cycle with no balance? | Vendor |
| Which system calculates the MAPR and tests bona fide fees? | Vendor |
| Which State laws give greater protection? | Counsel |
| How are penalties and remedies handled? | Counsel |
| Which Department of Defense interpretive rules apply? | Counsel |

### RESPA at origination ([6](../specs/regimes/issues/respa.md))

| Question | Who decides |
| --- | --- |
| Must the booklet, estimate and settlement statement duties be added? | Institution |
| Who covers escrow duties after closing? | Institution |
| Which other escrow duties must be added? | Institution |
| Does a vacant land loan with a lien have a time limit? | Counsel |
| Which referenced definitions must be pinned? | Counsel |
| How much cushion can a monthly escrow payment include? | Counsel |
| Which counseling list timing applies to a home equity line, and which calendar counts business days? | Vendor |
| How do lenders share one counseling list? | Institution |
| How does the file show the affiliate relationship and control test? | Institution |

### Loans and chartered territory ([13](../specs/regimes/issues/terr.md))

| Question | Who decides |
| --- | --- |
| Is it correct that no loan purpose is exempt? | Counsel |
| Does the institution buy loans from the FDIC, and how is notice given? | Institution |
| Are participations and sales outside this regime? | Counsel |
| What is the deadline for notice and concurrence? | Counsel |
| Which form, response period and refusal process apply? | Institution |
| Whose policies must authorize the loan? | Counsel |
| Which paragraph applies when the headquarters is inside and operations are outside the territory? | Counsel |
| How is the chartered territory and each location of operations known? | Vendor |
| Which regime decides the eligibility of the operations? | Institution |
| How is the out-of-territory portfolio monitored and reported? | Institution |

### Integrated disclosures, Regulation Z ([9](../specs/regimes/issues/trid.md))

| Question | Who decides |
| --- | --- |
| Is an excess "not satisfied" before the cure date? | Counsel |
| How does the system test the timing of revised Loan Estimates? | Vendor |
| Who confirms the conditions of each changed circumstance? | Institution |
| How are charges with no tolerance tested for good faith? | Institution |
| Which other duties of 12 CFR 1026.19 must be added? | Institution |
| Which holiday calendar and APR accuracy rule apply? | Counsel |
| Which loan origination IDs match these rules? | Institution |

### Voluntary monitoring information ([5](../specs/regimes/issues/vmi.md))

| Question | Who decides |
| --- | --- |
| Do the conditions of an excluded transaction permit the collection? | Counsel |
| What must the file show when the application is not face to face? | Institution |
| Which categories does the form use, and do the appendix B limits apply? | Vendor |
| How does the system record the answers of a first co-applicant? | Vendor |
| How is it controlled that the answer stays optional? | Vendor |
| Which ethnicity and race categories does the form use? | Institution |

### Young, beginning and small farmers ([2](../specs/regimes/issues/ybs.md))

| Question | Who decides |
| --- | --- |
| Is an aquatic producer recorded as a producer? | Institution |
| Must the case always mark a trust or a successor? | Vendor |
| What applies when one attributed person fails and another is not decided? | Institution |
| What is the rule for joint borrowers? | Institution |
| Who tests the program goals and reports? | Institution |
| Does the loan count for the program by title and territory? | Institution |
