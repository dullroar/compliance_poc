---
gist: "Read me when: you review the gaps and open questions of the Fair Credit Reporting Act notice regime."
---

# FCRA regime specification issues

An entry with the status `open` is a change that a later step must make. An entry with the status `deferred` is a duty or a question that this plan does not add to the evaluator.

## Definitions that the pack does not pin

Kind: gap
Status: applied

- Text: 12 CFR 1022.71 takes "adverse action", "consumer", "consumer report", "consumer reporting agency" and "credit score" from 15 U.S.C. 1681a and 1681g. The pack now pins 15 U.S.C. 1681a and 1681g (2024 edition), 15 U.S.C. 1691 and 12 CFR 1002.2 (plan step `a11-pin-sources`). The case still records each classification as a fact.
- Text (FCRA-F04): 12 CFR 1022.71 also defines terms that the pack does not hold as a requirement or as a fact description: (b) annual percentage rate, (c) closed-end credit, (e) consummation (the meaning of 12 CFR 1026.2(a)(13)), (m) firm offer of credit, (n) material terms (for closed-end credit, the annual percentage rate of 12 CFR 1026.17(c) and 1026.18(e)), (o) materially less favorable ("the cost of credit to the first consumer would be significantly greater than the cost of credit granted, extended, or otherwise provided to the other consumer") and (p) open-end credit plan. The terms of Regulation Z (12 CFR part 1026) are not pinned. The facts `pricing.terms_materially_less_favorable`, `credit_type`, `consummation_date` and `prescreened_firm_offer` depend on these definitions. The case records each classification. A later step adds the descriptions to the schema and names 1022.71(n) and (o) in "Scope".
- Text (FCRA-F17): 15 U.S.C. 1681a(k)(1)(A) gives adverse action "the same meaning as in section 1691(d)(6)", and 12 CFR 1002.2 holds the findings that 1681a(k)(2) makes apply. Clause 1681a(k)(1)(B)(iv) is wider. The institution reads it as the clause for transactions other than credit, and adopts that reading as its policy (decision 7, below). The staff report of the Federal Trade Commission, "40 Years of Experience with the Fair Credit Reporting Act" (July 2011), comment 603(k)(1)(B)(iv)-1, supports the reading. It is guidance and it is not pinned.
- Code: no code yet.
- Specification: the case records whether the applicant is a consumer, whether an action is adverse action, and whether a document is a consumer report. A denial is adverse action. "Scope" now quotes 15 U.S.C. 1681a(c) and (k)(1), 15 U.S.C. 1691(d)(6) and 12 CFR 1002.2(c)(1)(i) next to each classification (step s09-consumer-and-start-date). Open question, now answered: how does the institution classify a counteroffer, an incomplete application and an applicant that is a sole proprietor or a partnership?
Decision (orchestrator, owner direction 2026-12-10): a sole proprietor is a consumer and a partnership is not. A counteroffer that is not accepted and the denial of an incomplete application are adverse action. The case records the classification. Credit on less favorable terms that the consumer accepts is not adverse action (12 CFR 1002.2(c)(1)(i)); the risk-based pricing rules cover it (75 FR 2724, at 2730).

## Classification of adverse action and consumer by the pinned definitions

Kind: unclear
Status: applied

- Text: 15 U.S.C. 1681a(c) and (k), 15 U.S.C. 1691(d)(6) and 12 CFR 1002.2 are now pinned. "Scope" and FCRA-COVERAGE-ADVERSE-ACTION quote them (step s09-consumer-and-start-date).
- Code: no code yet.
- Question (FCRA-F17): does the institution classify adverse action by 15 U.S.C. 1681a(k)(1)(A) only, or also by clause (k)(1)(B)(iv)?
- Decision (decision 7): the plan pins 15 U.S.C. 1681a, 15 U.S.C. 1691 and 12 CFR 1002.2, and "Scope" and FCRA-COVERAGE-ADVERSE-ACTION quote them. For credit, the institution classifies adverse action by 1681a(k)(1)(A), the meaning of the Equal Credit Opportunity Act. It reads clause (k)(1)(B)(iv) as the clause for transactions other than credit, and adopts that reading as its policy. The specification step `consumer-and-start-date` applied it.
- Basis: (1) https://www.govinfo.gov/content/pkg/USCODE-2024-title15/html/USCODE-2024-title15-chap41-subchapIII-sec1681a.htm - (c): the term consumer "means an individual". (k)(1)(A): adverse action "has the same meaning as in section 1691(d)(6) of this title". (2) https://www.govinfo.gov/content/pkg/USCODE-2024-title15/html/USCODE-2024-title15-chap41-subchapIV-sec1691.htm - (d)(6): adverse action is also "a refusal to grant credit in substantially the amount or on substantially the terms requested". (3) https://www.ftc.gov/sites/default/files/documents/reports/40-years-experience-fair-credit-reporting-act-ftc-staff-report-summary-interpretations/110720fcrareport.pdf - staff report of the Federal Trade Commission, "40 Years of Experience with the Fair Credit Reporting Act" (July 2011; a PDF, guidance, not pinned), comment 603(k)(1)(B)(iv)-1: the clause is for "consumer transactions other than those involving credit, insurance, employment or government benefits". (4) https://www.govinfo.gov/content/pkg/FR-2010-01-15/html/E9-30678.htm - 75 FR 2724, at 2730: the risk-based pricing notice "was designed to be a substitute for adverse action notices when a consumer received less favorable credit terms". Confidence: medium.
- Note: Counsel confirms the reading of 15 U.S.C. 1681a(k)(1)(B)(iv). It rests on a staff report, which is guidance and not law, and on the structure of the definition.
- Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

## No purpose limit for adverse action

Kind: unclear
Status: applied

- Text: 12 CFR 1022.70(a)(2) excludes business credit from "this subpart", which holds the risk-based pricing rules. 15 U.S.C. 1681m(a) and (b)(2) have no purpose limit in the pinned text. 15 U.S.C. 1681m(b)(1) is limited to personal, family or household purposes.
- Code: no code yet.
- Specification: the adverse action duties apply to a consumer applicant for each loan purpose, also an agricultural purpose. This is the more restrictive reading. Open question for counsel: do these duties apply to a business or agricultural loan to an individual?
Decision (orchestrator, owner direction 2026-12-10): yes. The pinned text of 1681m(a) and (b)(2) has no purpose limit, so the evaluator keeps these duties for each loan to a consumer.

## Business purpose and agricultural purpose

Kind: unclear
Status: deferred

- Text: 12 CFR 1022.70(a)(2) excludes credit "primarily for a business purpose". The pinned text does not name agriculture and does not say how to find the primary purpose of mixed credit.
- Code: no code yet.
- Specification: agricultural production is read as a business purpose. The case records the primary purpose.

## Content of 15 U.S.C. 1681g(f)(1)

Kind: gap
Status: applied

- Text: 15 U.S.C. 1681m(a)(2)(B) requires the information of 1681g(f)(1)(B) to (E). The pack now pins section 1681g (2024 edition). The four items are the range, the key factors (at most 4, subject to paragraph (9)), the date and the name of the provider.
- Code: no code yet. The evaluator step `adverse-score-items` applies the specification.
- Specification: FCRA-ADVERSE-SCORE reads one recorded fact for each item: the range (B), the key factors (C), the date (D) and the name of the provider (E). It also reads the number of key factors and whether the number of enquiries is a key factor. It keeps one requirement ID. The items of 12 CFR 1022.73(a)(1)(ix) are for risk-based pricing and are not used here.
- Decision (decision 6): FCRA-ADVERSE-SCORE tests each item: the range, the key factors (at most 4, or 5 when the number of enquiries is a key factor), the date and the name of the provider. An item that the case records as absent gives `not_satisfied`. An item that is not recorded gives `unable_to_determine`. The specification has an authority for each of (f)(1)(B), (C), (D), (E) and (f)(9).
- Basis: (1) https://www.govinfo.gov/content/pkg/USCODE-2024-title15/html/USCODE-2024-title15-chap41-subchapIII-sec1681g.htm - (f)(1)(C): "the key factors that adversely affected the credit score of the consumer in the model used, the total number of which shall not exceed 4". (2) The same URL - (f)(9): the enquiries factor "shall be included in the disclosure pursuant to paragraph (1)(C) without regard to the numerical limitation". (3) Pinned text of 15 U.S.C. 1681m(a)(2)(B) (`15-usc-1681m.htm`): the notice holds "the information set forth in subparagraphs (B) through (E) of section 1681g(f)(1) of this title". Confidence: high.
- Note: Counsel confirms the maximum of 5 key factors when the number of enquiries is a key factor. The text says only that the limit of 4 does not count that factor.
- Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

## No deadline for the adverse action notice

Kind: gap
Status: closed

- Text: 15 U.S.C. 1681m(a) sets no time for the notice.
- Code: no code yet.
- Specification: FCRA-ADVERSE-NOTICE tests only that a notice went. The ECOA regime tests the day counts of Regulation B.
- Answer (audit, "Known issues review", class 2): the pinned 1681m(a) sets no time, so the entry is correct. It closes. The scope note names the limit (FCRA-F12).

## Section 609(g) disclosure

Kind: gap
Status: closed

- Text: 12 CFR 1022.74(d) refers to the information and the notice of section 609(g) of the FCRA. The pack now pins 15 U.S.C. 1681g, which holds section 1681g(g).
- Code: no code yet.
- Specification: the case records whether that information is present, and the date of that disclosure.
- Decision: the pinned section holds 1681g(g). Paragraph (g)(1)(A) and (D) name the content: a copy of the information of subsection (f), and the notice to home loan applicants. The pinned 1022.74(d)(1)(ii)(D) needs only the one fact that this information is present, so the content rule keeps its one fact. The entry closes. The wording of the specification and the schema that still say that the pack does not pin the section is for a later step to change.
- Decided by the plan author for the owner on 2026-12-11; counsel must confirm.
- Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

## Reasonable periods have no policy value

Kind: gap
Status: applied

- Text: 15 U.S.C. 1681m(b)(1) says "within a reasonable period of time". 12 CFR 1022.74(e)(3) and (f)(4) say "as soon as reasonably practicable".
- Code: no code yet.
- Specification: the pack has no policy source, so there is no institution policy requirement for a day count. The rules read a recorded judgment. Open question: how many days does the institution permit for each of these periods?
Decision (orchestrator, owner direction 2026-12-10): the institution sets no day count, because the text sets a standard of reasonableness and not a number. The lender judges each case and records the judgment, and the rules read it.

## Tiered pricing with five or more tiers

Kind: unclear
Status: applied

- Text: 12 CFR 1022.72(b)(2)(iii) names "the top two tiers" and a top group of 30 to 40 percent of the tiers. With seven tiers, no whole number of tiers is in that range. With ten tiers, three and four tiers are both in it.
- Code: no code yet.
- Specification (before revision 5, step s04-who-is-due): FCRA-RBP-REQUIRED used the smallest top group in the range, and two tiers when no number is in the range. This gave more notices.
- Specification (revision 5, step s04-who-is-due): FCRA-RBP-REQUIRED now applies decision 4. The permitted groups are the whole numbers from 2 up that are 30 to 40 percent of the tiers, and the two top tiers when none is in that range. A consumer in a tier of the smallest permitted group is due no notice. A consumer below the largest permitted group is due a notice. Between them, the recorded top group decides, and a top group that is not recorded gives `unable_to_determine` that names the fact. A recorded top group that is larger than the text permits does not remove a notice. Outcomes: 7 tiers (permitted group 2): tier 1 to 2 no notice, tier 3 and below a notice, with or without a recorded top group. 10 tiers (3 to 4): tier 4 depends on the recorded top group. 13 tiers (4 to 5): tier 5 depends. 15 tiers (5 to 6): tier 6 depends. 20 tiers (6 to 8): tier 7 and 8 depend. A later step (evaluator `tiered-top-group`) adds the fact `pricing.top_group_tiers` and the tests.
- Audit (probe P2): with 10 tiers, tier 4 and no notice, the evaluator gives `FCRA-RBP-REQUIRED: applies` and `Non-Compliant`, where a top group of four tiers (40 percent) is in the text. The same holds for 13, 15 and 20 tiers.
- Decision (decision 4): the two top tiers are always in the top group. For seven tiers, the top group is the two top tiers (28.6 percent; three tiers are 42.9 percent), so a consumer in tier 3 is due a notice. For the other numbers of tiers, the top group of the lender is a recorded fact, and the rule tests that it is in the range. The specification step `who-is-due` applies it in the specification, and the evaluator step `tiered-top-group` applies it in code.
- Basis: (1) Pinned text of 12 CFR 1022.72(b)(2)(iii) (`12-cfr-1022-72.xml`): the two top tiers are always in the top group; another tier is in it only when the group is "no less than the top 30 percent but no more than the top 40 percent". (2) https://www.govinfo.gov/content/pkg/FR-2010-01-15/html/E9-30678.htm - 75 FR 2724, at 2735: "the top two (lowest-priced) tiers, plus any other tier that represents at least the top 30 percent but no more than the top 40 percent". The preamble does not name seven tiers. Confidence: medium.
- Note: Counsel confirms the reading for seven tiers. The text and the preamble do not name that case, and the plan builds the reading that gives more notices.
- Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

## Model forms

Kind: gap
Status: deferred

- Text: 12 CFR 1022.73(b)(2), 1022.74(d)(5), (e)(5) and (f)(5) say that appropriate use of a model form in appendix H meets the requirements. The pack does not pin appendix H.
- Code: no code yet.
- Specification: no safe harbor for a model form. The content rules test each item.

## Graphs of score distribution

Kind: unclear
Status: applied

- Text: 12 CFR 1022.74(d)(1)(ii)(E) and (e)(1)(ii)(F) permit a bar graph with six bars or more, another graph, or a statement that compares the score with the scores of other consumers.
- Code: no code yet.
- Specification: the content rules read one recorded fact for this item. The quote of each rule now runs past "a minimum of six bars" and holds the two other forms (step s08-scope-and-cites).

## Account review

Kind: gap
Status: deferred

- Text: 12 CFR 1022.72(d), 1022.73(a)(2) and (c)(1)(iii) set a notice when a review of existing credit increases the annual percentage rate. 12 CFR 1022.75(a) permits one more notice for that case.
- Code: no code yet.
- Specification: no requirement. The evaluator reviews origination only.

## Credit card, automobile and contemporaneous purchase rules

Kind: gap
Status: deferred

- Text: 12 CFR 1022.72(c) has methods for credit card issuers. 12 CFR 1022.73(c)(2) permits an auto dealer to give the notice. 12 CFR 1022.73(c)(3) gives a later time for open-end credit that finances a purchase in person or by telephone.
- Code: no code yet.
- Specification: no requirement. These products are not in the scope of the plan. For such a case, the timing rule uses the general time, which is earlier.

## Method rules of the cutoff score

Kind: gap
Status: deferred

- Text: 12 CFR 1022.72(b)(1)(i)(A), (ii), (iii)(A), (B) and (D) say how to find the cutoff score, which sample to use and how to use two or more scores. 12 CFR 1022.72(b) also permits direct comparison for a specific type of credit product.
- Code: no code yet.
- Specification: no requirement. These are duties of the lender's pricing method, not of one loan file. FCRA-RBP-REQUIRED reads the cutoff score as a fact.

## One notice for each credit extension

Kind: gap
Status: closed

- Text: 12 CFR 1022.75(a) says that a consumer is entitled to no more than one notice for each grant of credit.
- Code: no code yet.
- Specification: no requirement. It is a limit on the right of the consumer, not a duty of the lender.
- Answer (audit, "Known issues review", class 2): 1022.75(a) limits what the consumer is entitled to. No requirement is necessary. The entry closes.

## Written solicitations

Kind: gap
Status: deferred

- Text: 15 U.S.C. 1681m(d) sets a statement for each written solicitation that the consumer did not start, and a three-year record of the selection criteria.
- Code: no code yet.
- Specification: no requirement. One loan file at origination does not hold the solicitation program.

## Persons and duties outside the scope

Kind: gap
Status: deferred

- Text: 12 CFR 1022.70(a)(1) excludes persons under section 1029 of the Consumer Financial Protection Act. 15 U.S.C. 1681m(e) to (g) are about identity theft.
- Code: no code yet.
- Specification: no requirement. The pack does not pin section 1029, and the lender of this repository is the user of the report.

## Liability defenses

Kind: unclear
Status: deferred

- Text: 15 U.S.C. 1681m(c) and (h)(7) say that a person is not liable when it keeps reasonable procedures.
- Code: no code yet.
- Specification: no requirement. A duty that was not met stays `not_satisfied`. A defense against liability is a question for counsel.

## Timing in the statute and in the regulation

Kind: unclear
Status: closed

- Text: 15 U.S.C. 1681m(h)(2) permits the risk-based pricing notice at the time of application, "except as provided" in the regulations. 12 CFR 1022.73(c)(1) does not permit a notice before the approval message.
- Code: no code yet.
- Specification: FCRA-RBP-NOTICE-TIMING follows the regulation.
- Answer (audit, "Known issues review", class 2): 1681m(h)(2) says "except as provided in the regulations prescribed under paragraph (6)". The regulation governs, and the specification is correct. The entry closes.

## FCRA-RBP-REQUIRED: a fact of an exception is not recorded

Kind: unclear
Status: applied

- Text: 12 CFR 1022.74(a) to (c) remove the notice only when their conditions are met.
- Code: an exception applies only when its facts are recorded. If they are not, the notice stays due. The adverse action exception also needs adverse action coverage that applies, and a notice that is not only a risk-based pricing notice.
- Specification: `FCRA-RBP-REQUIRED` now states this.

## FCRA-RBP-REQUIRED: a lender that gives each consumer a credit score disclosure

Kind: error
Status: applied

- Text: 12 CFR 1022.74(d) and (e) permit a disclosure to each consumer in place of the risk-based pricing notice. They require no pricing method.
- Code: before, a lender with no recorded method got `unable_to_determine`. Now, with the disclosure approach and a method that is not recorded or not complete, the rule is `applies`, and the disclosure rules test the disclosure.
- Specification: `FCRA-RBP-REQUIRED` now states this and cites 1022.74(d)(1)(ii) and (e)(1)(ii). `FCRA-RBP-CUTOFF-RECALCULATION` still reads the method, because the file must show that the lender does not use the proxy method.
- Change (FCRA-F06, probe P4b): decision 3 changes this first default. See the entry "FCRA-RBP-CUTOFF-RECALCULATION: a lender that gives the credit score disclosure" below. A later step applies it.

## FCRA-RBP-CUTOFF-RECALCULATION: a lender that gives the credit score disclosure

Kind: unclear
Status: applied

- Text: 12 CFR 1022.72(b)(1)(iii)(C) says "A person using the credit score proxy method must recalculate its cutoff score(s)". 12 CFR 1022.74(d)(1) and (e)(1) need no method.
- Code: a lender with the disclosure approach and the proxy method that has an old cutoff score gets `not_satisfied` and `Non-Compliant` (probe P4b). A lender with no recorded method gets `unable_to_determine` (probe P4).
- Question (FCRA-F06): does a lender that gives each consumer a credit score disclosure and records the proxy method have the duty to recalculate its cutoff score?
- Decision (decision 3): No, when the file shows the disclosure. FCRA-RBP-CUTOFF-RECALCULATION is `does_not_apply` when the notice approach of the credit is the credit score disclosure and the case records that the disclosure was provided. When the disclosure is not recorded or was not provided, the present outcome stays. This changes the first default of this input ("yes, the present outcome stays"). A later step (specification `prescreened-and-cutoff`, evaluator `pricing-method`) applies it.
- Specification (step s05-prescreened-and-cutoff): FCRA-RBP-CUTOFF-RECALCULATION now states both cases of `does_not_apply` (the lender uses no method to find who is due a notice, and the disclosure approach with a recorded disclosure) and quotes the preamble at 2740. The evaluator step `pricing-method` applies it in code.
- Basis: (1) https://www.govinfo.gov/content/pkg/FR-2010-01-15/html/E9-30678.htm - 75 FR 2724, at 2740: with the disclosure to each consumer, "a creditor would not need to apply a test to determine which consumers likely were offered or received materially less favorable material terms". (2) Pinned text of 12 CFR 1022.72(b)(1)(i) (`12-cfr-1022-72.xml`): the credit score proxy method is a way in which a person "may comply with the requirements of paragraph (a) of this section". (3) Pinned text of 12 CFR 1022.74(d)(1) and (e)(1) (`12-cfr-1022-74.xml`): with the disclosure, "A person is not required to provide a risk-based pricing notice to a consumer" under paragraph (a) of section 1022.72. Confidence: medium.
- Note: Counsel confirms that the recalculation duty of 12 CFR 1022.72(b)(1)(iii)(C) does not reach a credit for which the lender gives the disclosure. The rule text does not say this in those words.
- Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

## FCRA-RBP-REQUIRED: the prescreened exception and a later consumer report

Kind: unclear
Status: applied

- Text: 12 CFR 1022.74(c)(1) has two conditions: the report "is a prescreened list" and the person uses it "for the purpose of making a firm offer of credit to the consumer". The specification quotes only (c)(1)(ii) and reads one fact, `prescreened_firm_offer`.
- Code: probe P5: a score of 640, a cutoff score of 720, terms set from the score, `prescreened_firm_offer: true` and no notice gives `FCRA-RBP-REQUIRED: does_not_apply` and `Compliant`.
- Question (FCRA-F07): does the exception cover a later use of a full consumer report that sets the terms?
- Decision (decision 2): No. The exception covers only the use of the prescreened list to make the firm offer. FCRA-RBP-REQUIRED gives `does_not_apply` for it only when the case also records that the lender set no material term from a consumer report after the consumer responded. In each other case the notice stays due by the method. A later step (specification `prescreened-and-cutoff`, evaluator `prescreened-exception`) applies it.
- Specification (step s05-prescreened-and-cutoff): FCRA-RBP-REQUIRED now states the two facts, quotes 12 CFR 1022.74(c)(1)(i) and quotes the preamble at 2739. The evaluator step `prescreened-exception` applies it in code and adds the fact to the schema.
- Basis: (1) https://www.govinfo.gov/content/pkg/FR-2010-01-15/html/E9-30678.htm - 75 FR 2724, at 2739 (preamble of the final rule): the exception "did not eliminate the requirement to provide a risk-based pricing notice later in connection with the credit extension". (2) The same URL, the example at 2739: when the consumer "does not receive the lowest rate, the creditor generally would be required to provide a risk-based pricing notice". Paragraph (c) was "adopted as proposed". (3) https://www.govinfo.gov/content/pkg/FR-2008-05-19/html/E8-10640.htm - 73 FR 28966 (proposed rule): the same statement, that the exception "applies only when a consumer report is used to set the terms offered in a prescreened solicitation". (4) Pinned text of 12 CFR 1022.74(c)(1) (`12-cfr-1022-74.xml`): both conditions are in the rule text. Confidence: high.
- Note: Counsel confirms the reading. The two conditions are in the rule text; the statement on the later credit extension is in the preamble. The preamble is now pinned (`fr-75-2724.htm`).
- Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

## FCRA-THIRD-PARTY-NOTICE: a disclosure before the action

Kind: unclear
Status: applied

- Text: 15 U.S.C. 1681m(b)(1) requires the disclosure "at the time such adverse action is communicated to the consumer".
- Code: a disclosure date before or after the date of the action message gives `not_satisfied`.
- Specification: `FCRA-THIRD-PARTY-NOTICE` now names both.

## FCRA-AFFILIATE-NOTICE and FCRA-THIRD-PARTY-NOTICE: conditions of 15 U.S.C. 1681m(b)

Kind: unclear
Status: open

- Text: 15 U.S.C. 1681m(b)(2)(B) limits the action to one "taken in connection with a transaction initiated by the consumer". (b)(2)(C)(i)(II) limits the information to information that "bears on the credit worthiness, credit standing, credit capacity, character, general reputation, personal characteristics, or mode of living of the consumer". (b)(2)(C)(ii)(II) excludes "information in a consumer report". (b)(1) has the same "bearing upon" words for third party information.
- Code: the evaluator applies the duties without the two conditions of (b)(2)(B) and (C)(i)(II). The schema has no fact for either condition (FCRA-F05).
- Question: how does the rule treat a case that does not record the two conditions?
- Reading: the rule treats each condition as a fact that the case must record. A recorded "no" gives `does_not_apply`. A condition that is not recorded gives `unable_to_determine` when no other recorded fact excludes the duty. This is the more restrictive reading: absence of a fact is never compliance.
- Specification (step s06-affiliate-conditions): FCRA-AFFILIATE-NOTICE names both conditions and quotes (b)(2)(B), (C)(i)(II) and (C)(ii)(II). FCRA-THIRD-PARTY-NOTICE reads the "bearing upon" words of (b)(1). FCRA-ADVERSE-AGENCY names both halves of the statement of 1681m(a)(3)(B) (FCRA-F11).
- Open: the schema fact for each condition, the code and the tests. Step `e07-affiliate-conditions` builds them.
- Note: Counsel confirms that the "bears on" condition is a recorded fact and not a judgment of the lender.

## FCRA-RBP-NOTICE-TIMING: the day of the first transaction

Kind: unclear
Status: applied

- Text: 12 CFR 1022.73(c)(1)(ii) requires the notice before the first transaction.
- Code: a notice on the day of the first transaction is in time only when the case records that it came before the transaction, as for consummation.
- Specification: `FCRA-RBP-NOTICE-TIMING` now names both days.

## FCRA-RBP-NOTICE-TIMING: no notice and a disclosure in the file

Kind: error
Status: open

- Text: 12 CFR 1022.74(d)(1) and (e)(1) say that a person "is not required to provide a risk-based pricing notice" when it gives each consumer the credit score disclosure. The text needs no election of an approach.
- Code: `_notice_timing` fails a recorded "no notice" (`risk_based_pricing_notice.provided: false`) with no regard to the disclosure (FCRA-F03, probes P7 and P7b: a complete credit score disclosure in the file, result `Non-Compliant`).
- Specification (revision 5, step s04-who-is-due): FCRA-RBP-NOTICE-TIMING gives `not_satisfied` for "no notice" only when the case also records that no credit score disclosure was provided. When the case records the disclosure, the rule gives `does_not_apply`, and the disclosure rules test the disclosure. When the recorded approach is the risk-based pricing notice and the file holds only the disclosure, the recorded approach and the document differ: the rule gives `unable_to_determine` and names the difference. When the disclosure is not recorded, the rule gives `unable_to_determine` and names that fact. Step `e03-notice-or-disclosure` builds the code and the tests for both probes (evaluator 0.1.3).
- Basis: pinned text of 12 CFR 1022.74(d)(1) and (e)(1) (`12-cfr-1022-74.xml`). The reading for a recorded approach that differs from the document is the more restrictive one.
- Note: Counsel confirms that the document in the file decides, and that a differing approach is a point to resolve and not a failure.

## FCRA-RBP-NOTICE-SCORE: the proxy method and no score in the terms

Kind: unclear
Status: open

- Text: 12 CFR 1022.72(b)(1)(i) says that a person that sets the material terms "based in whole or in part on a credit score" may use the credit score proxy method. 12 CFR 1022.73(a)(1)(ix) needs the score items "if a credit score … is used in setting the material terms of credit".
- Code: with the proxy method, a score of 640 and `credit_score_used_in_terms: false`, FCRA-RBP-NOTICE-SCORE gives `does_not_apply` and the result is `Compliant` (FCRA-F16, probe P14).
- Specification (revision 5, step s04-who-is-due): the case conflicts with itself when the method is the credit score proxy and the case records a score and "no score in the terms". FCRA-RBP-NOTICE-SCORE then gives `unable_to_determine` and names the conflict. The rule does not choose one of the two facts.
- Basis: pinned text of 12 CFR 1022.72(b)(1)(i) and 1022.73(a)(1)(ix). The proxy method compares the credit score of each consumer with the cutoff score, so the method needs the score in the terms.
- Note: Counsel confirms that the conflict is a point to resolve. A later step (evaluator `pricing-method`) adds the test.

## FCRA-CSD-TIMING: the day of the first transaction

Kind: error
Status: open

- Text: 12 CFR 1022.74(d)(3) and (e)(3) say "before the first transaction is made under an open-end credit plan". 12 CFR 1022.74(f)(4) says "when the first transaction is made", so the same day is in time for the (f) notice.
- Code: `_disclosure_timing` fails only a notice that is later than the end date (FCRA-F01, probe: an open-end case with a notice on the day of the first transaction gives `satisfied` and `Compliant`).
- Specification (revision 5): for a (d) or (e) notice on an open-end plan, a notice on the day of the first transaction is in time only when the case records that it came before the transaction. For the (f) notice and for closed-end credit, a notice on the day of consummation or of the first transaction is in time. A later step (evaluator `open-end-timing`) adds the fact and the test.
- Choices of the product (FCRA-F16): the text does not state three points, and the specification now names each as a choice of the product: (1) a (d), (e) or (f) notice on the day of the score or of the score request meets "as soon as reasonably practicable" (FCRA-CSD-TIMING); (2) a notice on the day of the approval message is in time with no fact about the order, and a notice on the day of consummation or of the first transaction is not (FCRA-RBP-NOTICE-TIMING); (3) the cutoff score is tested on the decision date (FCRA-RBP-CUTOFF-RECALCULATION). The code of FCRA-F16 (the top group minimum, the proxy method conflict) is for later steps.
- Basis: pinned text of 12 CFR 1022.74(d)(3), (e)(3) and (f)(4) (`12-cfr-1022-74.xml`).
- Note: Counsel confirms the three choices. The text does not state them.

## A recorded failure while the duty is open

Kind: unclear
Status: applied

- Text: each duty has a condition. The pinned text does not say how to report a file that does not show the condition. This is a method of the product: a recorded failure wins over a missing fact.
- Code: a recorded failure gives `not_satisfied`, also when it is not recorded whether the duty applies. With no recorded failure, an open duty gives `unable_to_determine`, also when each item is present.
- Specification: "Scope" now states this for each rule.
- Reversal (FCRA-F02, decision 1): the suite convention S-1 reverses this method. When the coverage rule of a duty is `unable_to_determine`, the rule that reads the recorded failure gives `unable_to_determine`, and the result is Potential Issue with the status Unable To Determine, not Non-Compliant. Probes: Q1 (an approved loan with a complete risk-based pricing notice, no `action_is_adverse` and `adverse_action_notice.sent: false` gave `FCRA-ADVERSE-NOTICE: not_satisfied` and `Non-Compliant`), Q2 (the same with an agricultural purpose gave the status `Unable To Determine` and the result `Non-Compliant`) and P3 (`pricing.method` `direct_comparison` with no `terms_materially_less_favorable` and no notice gave `FCRA-RBP-NOTICE-TIMING: not_satisfied` and `Non-Compliant`). Specification (revision 5, step s03-open-duty): "Scope" and the outcome lines of FCRA-ADVERSE-NOTICE, FCRA-RBP-NOTICE-TIMING and FCRA-CSD-TIMING now state the reversal. A recorded failure gives `not_satisfied` only when the coverage rule of the duty is `applies`. When the coverage rule, or a fact that it needs, is `unable_to_determine`, the rule gives `unable_to_determine` and names the missing coverage fact. The result is then Potential Issue with the status Unable To Determine (S-1). A later step (evaluator `open-duty`) applies the reversal in code and tests.
- Basis: the owner accepted this default on 2026-12-11. The text imposes no notice when the condition of the duty is not met: 15 U.S.C. 1681m(a) applies when a person "takes any adverse action", and 12 CFR 1022.72(a) applies when the person meets both conditions of the paragraph. Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

## A loan with no duty to test

Kind: unclear
Status: applied

- Text: none. This is the form of the result.
- Code: when the two coverage rules, FCRA-THIRD-PARTY-NOTICE and FCRA-AFFILIATE-NOTICE give `does_not_apply`, the loan is "Not Covered" with the result `Not Applicable`, and the record holds only those four rules. A covered loan on which no notice is due also has the result `Not Applicable`.
- Specification: "Scope" now states these results.
- Correction (FCRA-F13, step s08-scope-and-cites): the sentence "A covered loan on which no notice is due also has the result `Not Applicable`" was too wide. With the credit score proxy method and a current cutoff score, FCRA-RBP-CUTOFF-RECALCULATION is `satisfied`, and the code gives `Compliant` (probe P6, the `fcra_case` of `sample_loan.json`). "Scope" now says that the result is `Not Applicable` only when no rule is `satisfied`, `not_satisfied` or open. A later step (evaluator `definitions-and-boundaries`) and the step that changes the sample loan make the code and the sample agree. No regulation text decides the form of the result.

## Start date of the pack values

Kind: gap
Status: applied

- Text: the pinned sections are the eCFR snapshot of 2026-12-07 (FCRA-F15). That date is the date of the snapshot, not the date of issue of the text. The pack does not show earlier versions.
- Code: the pack values start on 2026-01-01, a date that was made up for the demonstration. For an earlier review date, a rule that needs a value gives `unable_to_determine`.
- Specification: no requirement. "Scope" now states the start date 2011-12-30 and the effective date of 76 FR 79308 as its source (step s09-consumer-and-start-date). It holds no sentence that says the date is made up. When the review date or the decision date is before 2011-12-30, a rule that reads a pack value is `unable_to_determine`.
- Earlier decision (orchestrator, owner direction 2026-12-10): from 2026-01-01, the demonstration start date of the pack values.
- Reversal (decision 5): the owner direction of 2026-12-10 is reversed. The start date of the pack values moves to 2011-12-30. A later step (evaluator `definitions-and-boundaries`) changes `thresholds.yaml`.
- Basis: (1) https://www.govinfo.gov/content/pkg/FR-2011-12-21/html/2011-31728.htm - 76 FR 79308 (2011-12-21): "This interim final rule is effective December 30, 2011." It "does not impose any new substantive obligations". (2) https://www.ecfr.gov/api/versioner/v1/full/2026-12-07/title-12.xml?part=1022 - the source note of part 1022 is "76 FR 79312, Dec. 21, 2011, unless otherwise noted", and no section of subpart H has an amendment note. (3) https://www.ecfr.gov/api/versioner/v1/versions/title-12.json?part=1022&section=1022.72 - the version list of each section from 1022.70 to 1022.75 has no substantive version after 2017-01-01, the first date of the eCFR history. The audit named 2017-01-01; that date is only the start of the eCFR history. (4) https://www.govinfo.gov/content/pkg/FR-2011-07-15/html/2011-17649.htm - 76 FR 41602, on the last amendments of 15 U.S.C. 1681m (Public Law 111-203): "The effective date of these amendments is July 21, 2011." Confidence: high.
- Note: Counsel confirms that a file with a decision date before 2011-12-30 is outside this pack. Before that date the same duties were in 12 CFR part 222 and 16 CFR part 640, which the pack does not pin.
- Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

## Pointers to the loan origination specification

Kind: gap
Status: deferred

- Text: the step file names AR-17, AR-18 and DL-30 for the regime as a whole.
- Code: no code yet.
- Specification: no requirement has a `los` field. The pinned files do not show which ID is about which rule.

## Citations in code-written wording with no authority

Kind: unclear
Status: applied

- Decision needed: for each citation, the owner of the specification must add the authority to the requirement, with a quote from a pinned source, or change the wording.
- Text: the record of a rule holds no authority for the paragraph that the wording cites. This entry makes no claim about the paragraph.
- Code: rule messages, missing-fact and validation reasons or scope notes cite: 1022.74(f)(1) (`FCRA-CSD-NO-SCORE`); 1022.75(c) (`FCRA-NOTICE-EACH-CONSUMER`); 1022.73(a)(1)(ix) and (d) (`FCRA-RBP-NOTICE-SCORE`); 1022.73(c) (`FCRA-RBP-NOTICE-TIMING`).
- Specification: no change.
- Decision (step r04): the requirement has each cited paragraph as an authority with a verified quote. The labels that named section 609(g) now cite no paragraph.
- Correction (FCRA-F09, step s08-scope-and-cites): four authorities cited a parent paragraph for the words of a child paragraph: 12 CFR 1022.73(c) for the words of (c)(1), 12 CFR 1022.73(d) for the words of (d)(1), 12 CFR 1022.75(c) for the words of (c)(1), and 15 U.S.C. 1681m(b)(2)(C)(ii) for the words of (C)(ii)(I). A parent cite claims paragraphs that the rule does not apply. Each now cites the child paragraph. Step r04 had added two authorities only for the parent cites of 1022.73(d) and 1022.75(c). They repeated the child quotes and are removed. The cites in rule messages are the work of step `messages`.
