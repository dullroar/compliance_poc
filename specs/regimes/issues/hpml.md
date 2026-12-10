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

## HPML-ESCROW contents of the account

Kind: gap
Status: deferred

- Text: the account is for property taxes and mortgage-related insurance that the creditor requires (1026.35(b)(1)). Insurance under a master policy of a governing association need not be included (1026.35(b)(2)(ii)).
- Code: one fact records that escrow was established.
- Specification: the fact means an account that the text requires. The evaluator does not test its contents.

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
Status: deferred

- Text: the small credit amount of 1026.35(c)(2)(ii) is in the official commentary, which is not pinned. The qualified mortgage and refinancing exemptions have their own criteria.
- Code: the input records only a documented exemption.
- Specification: the named exemption is a fact of the case. A reviewer must confirm that its criteria are met.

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
Status: deferred

- Text: the disclosure and the copy periods use business days. The pinned section does not define "business day".
- Code: no rule uses it.
- Specification: the case supplies the number of business days. A reviewer must confirm the count. A pinned definition lets the evaluator count the days.

## HPML-APPRAISAL-COPY electronic copy

Kind: gap
Status: deferred

- Text: an electronic copy is subject to the consent rules of the E-Sign Act (1026.35(c)(6)(iii)).
- Code: no rule.
- Specification: not decided here. The E-SIGN regime of this plan has the consent rules.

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

## Citations in code-written wording with no authority

Kind: unclear
Status: applied

- Decision needed: for each citation, the owner of the specification must add the authority to the requirement, with a quote from a pinned source, or change the wording.
- Text: the record of a rule holds no authority for the paragraph that the wording cites. This entry makes no claim about the paragraph.
- Code: rule messages and missing-fact reasons cite: 1026.35(c)(4) (second appraisal rule); 1026.35(c)(5) (appraisal disclosure rule); 1026.35(c)(6) (appraisal copy rule).
- Specification: no change.
- Decision (step r04): the requirement has each cited paragraph as an authority with a verified quote.
