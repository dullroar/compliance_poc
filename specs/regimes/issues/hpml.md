---
gist: "Read me when: you change the HPML evaluator to follow its specification, or you review the gaps and open questions of the HPML regime."
---

# HPML regime specification issues

An entry with the status `open` is a change that the code step must make. An entry with the status `deferred` is a duty or a question that this plan does not add to the evaluator.

The code step also adds the new facts of these entries to the input schema, the tests, the sample cases that it can change and the template catalog.

## HPML catalog citations

Kind: error
Status: applied

- Text: see each requirement.
- Code: the catalog entries and the rule messages cite fewer or wider paragraphs than the requirements. For example, HPML-SCOPE cites 12 CFR 1026.35(a) and HPML-APPRAISAL cites 12 CFR 1026.35(c). The thresholds are in (a)(1)(i) to (iii).
- Specification: each catalog `cite` is the citations of its requirement, joined with "; ". HPML-RATE-WINDOW has the basis `institution policy`.

## HPML-RATE-WINDOW rule

Kind: gap
Status: applied

- Text: the pinned section gives no start date for the pack. The date 2014-01-10 is a choice of the pack.
- Code: for a date with no threshold record, the evaluator records a missing fact and gives no rule result.
- Specification: HPML-RATE-WINDOW gives `unable_to_determine`. Its catalog entry takes the field `rate_set_date`, which HPML-SPREAD has today.

## HPML-SPREAD result when a fact is missing

Kind: gap
Status: applied

- Text: the loan is higher-priced only by the comparison of the APR with the APOR (1026.35(a)(1)).
- Code: if the APOR or the conforming limit is missing, the evaluator records a missing fact and gives no HPML-SPREAD result.
- Specification: HPML-SPREAD gives `unable_to_determine`.

## HPML-SPREAD APOR table date

Kind: unclear
Status: applied

- Text: the APOR is for a comparable transaction as of the date the interest rate is set, from a table updated at least weekly (1026.35(a)(1) and (a)(2)).
- Code: the evaluator does not compare `apor_reference.table_date` with `rate_set_date`.
- Specification: the table date must be on or before the rate-set date and less than 7 days before it. If not, the outcome is `unable_to_determine`. The 7 days are a reading of "at least weekly".

## HPML-SPREAD comparable transaction

Kind: gap
Status: deferred

- Text: the APOR must be for a comparable transaction (1026.35(a)(1)). The text does not say how to select the comparable type.
- Code: the evaluator accepts the recorded product. It does not compare it with the amortization type or the term.
- Specification: as the code. A reviewer must confirm the product.

## HPML-SPREAD conforming limit

Kind: error
Status: applied

- Text: the limit is the one in effect on the rate-set date for purchase by Freddie Mac (1026.35(a)(1)(i) and (ii)).
- Code: a supplied `applicable_conforming_limit` replaces the pinned baseline, also when it is lower than the baseline. `conforming_limit_source` is not necessary.
- Specification: an amount that is not more than the pinned baseline is within the limit. Above the baseline, the supplied limit needs a recorded source. Without it the outcome is `unable_to_determine`.

## HPML-SPREAD baseline method

Kind: unclear
Status: deferred

- Text: the pinned section does not hold the Freddie Mac limits.
- Code: the baseline values are reference data in `conforming_limits.yaml`. The statement that no limit is lower than the baseline is a note of the pack. The pack has no institution policy source for this method.
- Specification: HPML-SPREAD uses the method. An error in it gives the lower threshold of 1.5, which is the more restrictive result. A reviewer must confirm the method and the values.
- Audit answer (HPML-F audit, class 2): the pinned FHFA release holds the words "the 2026 CLL value for one-unit properties will be $832,750, an increase of $26,250 from 2025" and, for high-cost areas, "the applicable loan limit will be higher than the baseline loan limit". Add the release as a reference authority of HPML-SPREAD. The statement about multi-unit limits is not in the pinned text, so it stays a note of the pack.
- Applied in the specification: HPML-SPREAD has two reference authorities from the pinned FHFA release, with the words above. The pack manifest gives the source `fhfa-2026-cll-release` the type `regulatory`, because the specification check accepts only a source of that type as the authority of a regulatory requirement. The release is an agency publication of the limit. It is not a rule text. Counsel confirms that this use is correct.
- Counsel confirms: this answer is the reading of the plan author. Counsel must confirm it before the status changes.

## HPML-ESCROW commitment to a different acquirer

Kind: error
Status: applied

- Text: the exemption of 1026.35(b)(2)(iii) does not apply to a loan that at consummation is subject to a commitment to be acquired by a person that does not meet the conditions (1026.35(b)(2)(v)).
- Code: `escrow_exemption_documented: true` gives `does_not_apply`. No fact records a commitment.
- Specification: the case must record whether such a commitment applies. If it applies, the escrow duty applies. If it is not recorded and no account was established, the outcome is `unable_to_determine`.

## HPML-ESCROW exemption conditions

Kind: gap
Status: deferred

- Text: the exemption of 1026.35(b)(2)(iii) has conditions on rural or underserved lending, loan count, assets and other escrow accounts. Some thresholds are in the commentary, which is not pinned.
- Code: the input records only that the creditor documented eligibility.
- Specification: as the code. A reviewer must confirm eligibility.

## HPML-ESCROW insured depository exemption

Kind: gap
Status: deferred

- Text: 1026.35(b)(2)(vi) gives an exemption to an insured depository institution or an insured credit union.
- Code: no rule and no fact.
- Specification: the more restrictive reading. The evaluator does not accept this exemption.
- Audit answer (class 2): paragraph (b)(2)(vi) applies only to "a creditor that is an insured depository institution or insured credit union". An agricultural credit association is neither (from knowledge, not from a pinned file). Move the entry to "Out of scope" with this reason. Keep (vi) in the description of the commitment fact, because (b)(2)(v) names it for the acquirer. A later step makes the change.
- Applied in the specification: the "Out of scope" section states that paragraph (b)(2)(vi) applies only to an insured depository institution or an insured credit union. The status stays deferred until a later step makes the code and catalog change.
- Counsel confirms: counsel must confirm that the creditors of this regime are not insured depository institutions or insured credit unions.

## HPML-ESCROW contents of the account

Kind: gap
Status: deferred

- Text: the account is for property taxes and mortgage-related insurance that the creditor requires (1026.35(b)(1)). Insurance under a master policy of a governing association need not be included (1026.35(b)(2)(ii)).
- Code: one fact records that escrow was established.
- Specification: the fact means an account that the text requires. The evaluator does not test its contents.
- Audit answer (class 2): the text answers the question ((b)(1) and (b)(2)(ii)). The account holds property taxes and the mortgage-related insurance that the creditor requires, less insurance under a master policy. Put this meaning in the schema description of `escrow_established_before_consummation` and in the catalog. A later step makes the change.
- Applied in the pack: the schema description of `escrow_established_before_consummation` states the contents of the account. The status stays deferred until the catalog step states the same meaning.
- Counsel confirms: counsel must confirm this reading of the contents.

## HPML-APPRAISAL unnamed exemption

Kind: error
Status: applied

- Text: the exemptions of 1026.35(c)(2) are different. Item (viii)(A) removes only the interior visit. Item (viii)(B) has a condition on a copy to the consumer.
- Code: `appraisal_exemption_documented: true` gives `does_not_apply` for each case.
- Specification: the case must name the exemption and record its conditions. An unnamed exemption gives `unable_to_determine`, unless the appraisal is recorded as met.

## HPML-APPRAISAL elements of the appraisal

Kind: gap
Status: deferred

- Text: the appraisal is written, by a certified or licensed appraiser, with an interior visit (1026.35(c)(3)(i)). The safe harbor has four steps (1026.35(c)(3)(ii)).
- Code: one fact, `appraisal_requirements_met`.
- Specification: the fact records that 1026.35(c)(3)(i) was met. For a new manufactured home with land, it does not include the interior visit. The evaluator does not test each element or the safe harbor.

## HPML-APPRAISAL exemption amounts and criteria

Kind: gap
Status: applied

- Text: 12 CFR 1026.35(c)(2)(ii) exempts a loan whose amount of credit is "equal to or less than the applicable threshold amount". Comment 35(c)(2)(ii)-3 states the amount for each year (for example $34,200 for 2026), and comment 35(c)(2)(ii)-4 says that the transaction is exempt if the extension of credit at consummation is equal to or below the threshold amount in effect at consummation. Paragraph (c)(2)(vii) exempts a refinancing only if it meets the criteria (A) to (C). Comment 35(c)(2)(iii)-1 says that a mobile home does not include a manufactured home. (HPML-F15, probes P2 and P3)
- Code: the input records only a documented exemption. A named `small_credit_amount` with a principal obligation of 400000, and a named `refinance` with no criteria, both give `does_not_apply` and Compliant.
- Specification: `small_credit_amount` counts only when the principal obligation is not more than the threshold of the year of consummation. The amounts by year are in a new pack value file, `compliance_mcp/hpml/pack/appraisal_exemption_amounts.yaml`, from comment 35(c)(2)(ii)-3. `refinance` counts only when the case records that criteria (A), (B) and (C) of (c)(2)(vii) are met. An amount, a year with no recorded amount, or a criterion that is not recorded gives `unable_to_determine`. A criterion that is recorded as not met, or an amount above the threshold, removes the exemption. A mobile home is not a manufactured home: the exemption `mobile_home_boat_trailer` does not cover a manufactured home. The exemption `qualified_mortgage` stays a named fact that a reviewer confirms, because the test of 15 U.S.C. 1639c is not pinned. The code step adds the pack file, the facts, the tests and the version change.
- Counsel confirms: counsel must confirm that the year of consummation decides the threshold, and that the qualified mortgage exemption needs no more than the named fact.

## HPML-APPRAISAL-SECOND missing rule

Kind: gap
Status: applied

- Text: two appraisals are necessary for some acquisitions of recently acquired property (1026.35(c)(4)).
- Code: no rule and no fact.
- Specification: HPML-APPRAISAL-SECOND. The facts are: whether the loan finances the acquisition; the date and price of the seller's acquisition; the date and price of the consumer's agreement; a named exemption of 1026.35(c)(4)(vii); whether reasonable diligence could not determine the prior sale facts; and for the two appraisals, the dates, the appraisers, the requirements met, the analysis and the charge.

## HPML-APPRAISAL-DISCLOSURE missing rule

Kind: gap
Status: applied

- Text: a creditor shall give a written statement about the appraisal in three business days (1026.35(c)(5)).
- Code: no rule and no fact.
- Specification: HPML-APPRAISAL-DISCLOSURE. The facts are: the application date; the delivery or mailing date; the number of business days between them; whether the statement was in writing; and the date of the determination, if the loan became higher-priced after the application.

## HPML-APPRAISAL-COPY missing rule

Kind: gap
Status: applied

- Text: a creditor shall give a free copy of each written appraisal (1026.35(c)(6)).
- Code: no rule and no fact.
- Specification: HPML-APPRAISAL-COPY. The facts are: whether a written appraisal was performed; the date of each copy; the consummation date or the date of the determination not to consummate; the number of business days from the copy to consummation; and whether the consumer paid for a copy.

## HPML business day

Kind: gap
Status: applied

- Text: the disclosure and the copy periods use business days. 12 CFR 1026.2(a)(6) says: "Business day means a day on which the creditor's offices are open to the public for carrying on substantially all of its business functions." The second sentence of the definition (all days except Sundays and legal public holidays) lists sections of part 1026, and 1026.35 is not one of them. The pack pins 12 CFR 1026.2. (HPML-F15, probes P4, P4b, P5b)
- Code: the case supplies each business-day count, and the evaluator does not check it. A statement 30 calendar days after the application with a count of 3 gives `satisfied`. When the calendar days alone decide the result, the evaluator still asks for the count.
- Specification: the general definition applies. The evaluator counts the business days from the open days of the creditor, which the case records. Without the open days, the outcome follows from the calendar days when they alone decide it: a disclosure delivered or mailed no more than 3 calendar days after the start date is on time, and a copy delivered less than 3 calendar days before consummation is late. Otherwise the outcome is `unable_to_determine`. The code step makes the evaluator count the days, with `compliance_common/calendar.py` as the TRID evaluator does, and removes the supplied count.
- Counsel confirms: counsel must confirm that the general definition applies to 1026.35(c)(5) and (c)(6).

## HPML-APPRAISAL-COPY electronic copy

Kind: gap
Status: deferred

- Text: an electronic copy is subject to the consent rules of the E-Sign Act (1026.35(c)(6)(iii)).
- Code: no rule.
- Specification: not decided here. The E-SIGN regime of this plan has the consent rules.
- Audit note (class 1): the entry stays a cross-regime pointer. `specs/regimes/esign.md` does not name appraisal copies. Comment 35(c)(6)(ii)-1 ties electronic receipt of a copy to E-Sign consent. Decide this entry together with the entry "HPML-APPRAISAL-COPY date of a copy". Counsel confirms the decision.

## HPML open-end evasion

Kind: gap
Status: deferred

- Text: a creditor shall not structure a home-secured loan as an open-end plan to evade the section (1026.35(d)).
- Code: `closed_end: false` gives `does_not_apply` for HPML-SCOPE.
- Specification: as the code. A case does not show the intent of a structure.

## HPML-APPRAISAL recorded exemption and the other duties

Kind: unclear
Status: applied

- Text: the exemptions of 1026.35(c)(2) remove the duties of paragraphs (c)(3) through (6).
- Code: an exemption without its name or a necessary condition makes HPML-APPRAISAL `unable_to_determine`. It does not change the other three appraisal rules. They test their facts as if no exemption exists.
- Specification: the other rules give `does_not_apply` only when an exemption applies. The code keeps this more restrictive reading. A `refinance` exemption on a subordinate lien does not count. A recorded `appraisal_exemption_documented: false` removes a named exemption.

## HPML-APPRAISAL-SECOND appraisal dates and counts

Kind: unclear
Status: applied

- Text: two written appraisals must be obtained before consummation (1026.35(c)(4)(i)).
- Code: an appraisal date on the consummation date gives `unable_to_determine`, because the date does not show the order. A recorded list with fewer than two appraisals is a condition that is not met. A seller acquisition date after the consumer's agreement is tested as 90 days or fewer.
- Specification: not stated. The code keeps the more restrictive reading.

## HPML-APPRAISAL-COPY facts of the due date

Kind: unclear
Status: applied

- Text: see 1026.35(c)(6)(ii).
- Code: a copy that is recorded as not provided is `not_satisfied` when a consummation date is recorded, or when the review date is more than 30 days after the determination not to consummate. The code needs one copy record for each written appraisal. A record of no appraisal, together with an appraisal that met the requirements, gives `unable_to_determine`.
- Specification: the case supplies these facts. `consummation_date` is the date on which the loan was consummated.

## HPML loan origination pointers

Kind: unclear
Status: deferred

- The step names the loan origination IDs AR-05, DL-15, DL-16 and DL-17. This repository does not hold the text of those IDs.
- Code: not applicable.
- Specification: no requirement has a `los` field, because the step could not confirm that a rule is the same.
- Audit answer (class 2): the sibling repository `reg-driven-los-poc` uses AR-05 for the higher-priced status (its test results say "AR-05 says not HPML"). AR-05 is a candidate pointer for HPML-SPREAD. A person must confirm it against the sibling repository. This plan adds no pointer. DL-15, DL-16 and DL-17 were not checked.
- Counsel confirms: a person confirms the AR-05 pointer; counsel confirms that the rule is the same.

## Citations in code-written wording with no authority

Kind: unclear
Status: applied

- Decision needed: for each citation, the owner of the specification must add the authority to the requirement, with a quote from a pinned source, or change the wording.
- Text: the record of a rule holds no authority for the paragraph that the wording cites. This entry makes no claim about the paragraph.
- Code: rule messages and missing-fact reasons cite: 1026.35(c)(4) (second appraisal rule); 1026.35(c)(5) (appraisal disclosure rule); 1026.35(c)(6) (appraisal copy rule).
- Specification: no change.
- Decision (step r04): the requirement has each cited paragraph as an authority with a verified quote.
- Audit answer: this decision produced the parent authorities "12 CFR 1026.35(c)(4)", "(c)(5)" and "(c)(6)" (HPML-F06). Each quote is the text of sub-paragraph (i), which the requirement already cites. Class 3 answer 1: remove the three parent authorities. Class 3 answer 2: join the two (c)(5)(i) quotes into one authority and the two (c)(5)(ii) quotes into one authority. The next steps apply both answers, and make each rule message and missing-fact reason cite the sub-paragraph that it uses.
- Applied in the specification (HPML-F06, HPML-F07, HPML-F08): the three parent authorities are removed. HPML-APPRAISAL-DISCLOSURE has one authority for (c)(5)(i) and one for (c)(5)(ii). The introduction of (c)(2) is an authority of HPML-APPRAISAL-SECOND, HPML-APPRAISAL-DISCLOSURE and HPML-APPRAISAL-COPY. Paragraph (c)(4)(iii) is an authority of HPML-APPRAISAL-SECOND. The quote of (c)(4)(iv) holds the three parts (A), (B) and (C) of the required analysis. The rule messages and the catalog `cite` lines follow in later steps.
- Counsel confirms: counsel confirms that the sub-paragraph citations are the correct authorities.

## HPML-APPRAISAL-COPY date of a copy

Kind: unclear
Status: deferred

- Text: 12 CFR 1026.35(c)(6)(ii)(A) says "No later than three business days prior to consummation of the loan". Comment 35(c)(6)(ii)-1 says that "provide" means "deliver". Delivery occurs three business days after mailing or delivering the copies to the last-known address of the applicant, or when evidence indicates actual receipt by the applicant, whichever is earlier. Comment 35(c)(6)(ii)-2 says that the consumer may not waive the timing requirement. (HPML-F03)
- Code: the specification and the schema do not say if the date of a copy is the mailing date or the delivery date. A mailing date three business days before consummation gives `satisfied`.
- Specification: the date of a copy is the delivery date. A mailed copy is delivered three business days after mailing, or on the date of actual receipt if that is earlier. No waiver exists. The pack pins Supplement I (step a11-pin-sources). The specification (HPML-APPRAISAL-COPY) holds the reading, the authority and the fact `delivery_basis` (values `actual_receipt` and `mailed`). The evaluator, the schema and the tests follow in later steps; the entry stays deferred until then.
- Question for counsel: does comment 35(c)(6)(ii)-1 also decide the copy of 1026.35(c)(2)(viii)(B)? The comment is on paragraph (c)(6)(ii). Until counsel answers, the evaluator applies the comment to that copy as the more restrictive reading.

## HPML-APPRAISAL-SECOND reasonable diligence of the prior sale facts

Kind: gap
Status: deferred

- Text: 12 CFR 1026.35(c)(4)(vi)(A) says "A creditor must obtain two written appraisals under paragraph (c)(4)(i) of this section unless the creditor can demonstrate by exercising reasonable diligence that the requirement to obtain two appraisals does not apply. A creditor acts with reasonable diligence if the creditor bases its determination on information contained in written source documents, such as the documents listed in appendix O to this part." Comment 35(c)(4)(vi)(A)-2 says that oral statements of interested parties are not reasonable diligence. (HPML-F04)
- Code: HPML-APPRAISAL-SECOND gives `does_not_apply` when four recorded values show that neither price condition is true. The case cannot record that the dates and prices come from written source documents. No text names appendix O.
- Specification: add the authority 12 CFR 1026.35(c)(4)(vi)(A). Add the fact that the prior sale date and price come from written source documents. The outcome `does_not_apply` by dates and prices needs that fact to be true. When the fact is false or not recorded, the outcome is `unable_to_determine`, unless two appraisals that meet all conditions are recorded. Appendix O is not pinned: the list of its documents is not decided here. The specification (HPML-APPRAISAL-SECOND) holds the authority and the fact `prior_sale_source_documents`. The evaluator, the schema and the tests follow in later steps; the entry stays deferred until then.
- Counsel confirms: counsel must confirm that this fact is the record of reasonable diligence.

## HPML-APPRAISAL-DISCLOSURE period not ended

Kind: error
Status: open

- Text: 12 CFR 1026.35(c)(5)(ii) says the statement "shall be delivered or placed in the mail no later than the third business day after the creditor receives the consumer's application". The creditor can still give it until that day. (HPML-F01)
- Code: `appraisal_disclosure.provided: false` gives `not_satisfied` at once. The rule does not test if the period has ended. The copy rule makes this test.
- Specification: `not_satisfied` only when the statement is recorded as not given and the period has ended. The period has ended when the case records the consummation date, or when the business days from the start date to `review_date` are more than 3. The same start date rule applies to a later determination date. If the case does not show that the period has ended, the outcome is `unable_to_determine`.
- Test: probe HPML-F01. Application 2026-06-29, review 2026-06-30, no consummation date, statement `provided: false`: `unable_to_determine`. With a consummation date: `not_satisfied`. A later step makes the code change.

## HPML-APPRAISAL-COPY written appraisal in conflict

Kind: error
Status: open

- Text: 12 CFR 1026.35(c)(6)(i) says "a creditor shall provide to the consumer a copy of any written appraisal performed in connection with a higher-priced mortgage loan". (HPML-F02)
- Code: `appraisal_copy.appraisal_performed: false` gives `does_not_apply` unless `appraisal_requirements_met` is true. The code does not compare the fact with `second_appraisal.appraisals`.
- Specification: `does_not_apply` only when the case records that no written appraisal was performed and no other fact records one. A recorded written appraisal together with `appraisal_performed: false` gives `unable_to_determine`. The copy duty is then unknown, not absent.
- Test: probe HPML-F02. Two written appraisals in `second_appraisal` and `appraisal_performed: false`: `unable_to_determine`. A later step makes the code change.

## HPML-APPRAISAL-COPY copy not yet due

Kind: error
Status: open

- Text: 12 CFR 1026.35(c)(6)(ii)(B) says the copy is due "no later than 30 days after the creditor determines that the loan will not be consummated". (HPML-F11)
- Code: a copy that is recorded as not provided, for a loan that will not be consummated, inside the 30 days, records the missing fact `review_date`, also when the case has a review date.
- Specification: the outcome is `unable_to_determine` with no missing fact. The record is complete: the copy is not yet due. The rule message says so.
- Test: probe P7. Review date 2026-06-10, determination 2026-06-01, copy `provided: false`: `unable_to_determine` with an empty list of missing facts. The catalog part of HPML-F11 (the field of HPML-APPRAISAL-SECOND and the wording of `review_date`) is for the catalog step.

## HPML-SPREAD supplied limit below the baseline

Kind: error
Status: open

- Text: the pinned FHFA release says that in high-cost areas "the applicable loan limit will be higher than the baseline loan limit". No limit is lower than the baseline. (HPML-F13)
- Code: above the baseline, the code accepts each supplied limit with a source that is not empty. A limit of 300000 for a loan of 900000 moves the loan to the threshold of 2.5 points and gives `does_not_apply`.
- Specification: a supplied limit that is lower than the pinned baseline of the year cannot be used for a loan above the baseline. The outcome of HPML-SPREAD is `unable_to_determine`.
- Test: probe HPML-F13. Principal 900000, limit 300000, source "x", APR minus APOR 2.00: `unable_to_determine`. A later step makes the code change.

## HPML text version for earlier rate-set dates

Kind: gap
Status: deferred

- Text: 12 CFR 1026.35(b)(2)(i)(E) says "A PACE transaction, as defined in § 1026.43(b)(15)." The eCFR version of 2025-06-01 does not have this paragraph. The versions API lists changes on 2018-02-13, 2021-02-17, 2025-01-10 and 2026-03-01. (HPML-F05)
- Code: the pack covers rate-set dates from 2014-01-10 and pins one text, issued 2026-10-07. The evaluator applies that text to each rate-set date. A PACE exemption on an earlier date gives `does_not_apply` and Compliant.
- Specification: option a. The evaluator applies the text issued 2026-10-07 to each rate-set date. It does not hold earlier versions of the section. The window of HPML-RATE-WINDOW stays at 2014-01-10. A PACE exemption on a rate-set date before 2026-03-01 is a known limit. The specification now has the "Out of scope" line. A later step adds the scope note and the prompt line.
- Counsel confirms: counsel must confirm option a, and decide how a PACE exemption on a rate-set date before 2026-03-01 is to be treated.
