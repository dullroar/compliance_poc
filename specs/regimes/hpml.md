---
gist: "Read me when: you change the HPML evaluator, its tests, its response templates or its prompt."
regime: hpml
prefix: HPML
title: Higher-priced mortgage loans (Regulation Z)
revision: 3
---

# Higher-priced mortgage loans (Regulation Z) - regime specification

## Scope

The evaluator reviews one closed-end mortgage transaction at origination. It decides:

- whether the transaction is of the type that 12 CFR 1026.35 covers;
- whether the loan is a higher-priced mortgage loan;
- for a higher-priced mortgage loan, whether the creditor met the duties for escrow, appraisal, second appraisal, appraisal disclosure and appraisal copy.

The five duty rules (HPML-ESCROW and the four HPML-APPRAISAL rules) give a result only for a loan that HPML-SPREAD finds higher-priced.

The facts come from the case. The evaluator does not read documents. It does not calculate the annual percentage rate (APR). It does not look up the average prime offer rate (APOR). A fact that is not recorded is never compliance.

The pinned regulation text is 12 CFR 1026.35 in `compliance_mcp/hpml/pack/sources/`, as issued on 2026-10-07. The pack file `thresholds.yaml` repeats the three spread thresholds of the quoted text. They are not institution policy requirements.

### Joined review and release evidence

The standalone `evaluate_hpml` keeps the historical pack behavior. A joined review can call `compliance_mcp.hpml.rules.evaluate_hpml_current`. This entry point verifies the installed Foundation release before it reads its settings. The decision records the bundle and selected row IDs. It selects the national limit and county table on the rate-set date. It selects the small-credit appraisal amount on the consummation date. A county lookup requires the state and county FIPS codes and the number of units. A conflicting supplied limit leaves the comparison undetermined. The county workbook and the selected row are bound to the released digest.

The Foundation 1.0 wire contract does not admit the two local FIPS fields. The joined adapter must use admitted evidence or hold geography-limited cases until the shared contract is amended and repinned. The local lookup tests do not prove that the fields can cross that boundary.

The current path also requires independent `pricing_product` evidence. It compares fixed or adjustable amortization and term with the recorded APOR product and its dated table. For an adjustable loan the term is years to first adjustment. Unsupported, missing or conflicting product evidence holds the spread. The Foundation 1.0 wire contract does not admit this local object. Step 12 must establish it from verified admitted fields or hold the comparison; it must not infer the loan product from the APOR record itself.

The release bounds its spread and resale settings to their source dates. A date outside those windows remains undetermined. The release does not contain the future February 2027 APOR observation. A synthetic observation does not close that gap. The current path requires a dated independent review before accepting a selected small-creditor escrow exemption. Other recorded exceptions remain separate.

For step 07a, the shared creditor calendar needs actual dated office closures and exceptional open dates. A weekday pattern alone cannot establish a holiday or an exceptional office closure. HPML uses the general creditor-business-day definition; the TRID precise calendar is a separate clock. Until dated office evidence is supported, a case crossing such a date requires review.

## Out of scope

- Funds pricing, loan servicing and the general ledger. This includes the operation and the cancellation of an escrow account (1026.35(b)(3)).
- The structure of a loan as an open-end plan to evade the section (1026.35(d)).
- High-cost mortgage status, ability to repay, and the timing and content of other disclosures.
- The content of an appraisal report and the elements of appendix N.
- The official commentary and the other sections of part 1026, except the pinned parts: 12 CFR 1026.2 and Supplement I to part 1026.
- Earlier versions of 12 CFR 1026.35. The evaluator applies the text issued 2026-10-07 to each rate-set date. A PACE exemption on a rate-set date before 2026-03-01 is a known limit.
- The exemption of 1026.35(b)(2)(vi). It applies only to a creditor that is an insured depository institution or an insured credit union. The evaluator does not accept it.
- The issue file `specs/regimes/issues/hpml.md` lists each other duty that the evaluator does not decide.

## Compliance result and classification

The evaluator maps the rule outcomes to the classification, the status and the compliance result:

- "Not Covered": HPML-SCOPE is `does_not_apply`. The result is "Not Applicable".
- "Not HPML": HPML-SPREAD is `does_not_apply`. The result is "Not Applicable".
- "HPML": HPML-SPREAD is `applies`. The result is "Non-Compliant" if one duty rule is `not_satisfied`. Otherwise it is "Potential Issue" if one duty rule is `unable_to_determine`. Otherwise it is "Compliant".
- "Unable To Determine": the rate window, the spread or a fact that the spread needs is `unable_to_determine`. The status is "Unable To Determine".

**S-1.** S-1 applies, because HPML-SPREAD decides whether the regime covers the transaction. When a duty rule is `not_satisfied` and the coverage is `unable_to_determine`, the compliance result is "Potential Issue" and the status is "Unable To Determine", not "Non-Compliant". The record then lists the duty rules. A recorded failure is a violation only when the record shows that the duty exists. When no duty rule is `not_satisfied`, the result is "Unable To Determine".

**S-3.** S-3 does not apply. The only requirement with the basis `institution_policy` is HPML-RATE-WINDOW (mark S). Its only outcome is `unable_to_determine`, so it is never `not_satisfied`. Every duty rule has the basis `regulatory`, so each `not_satisfied` rule gives "Non-Compliant".

## Requirements

### HPML-RATE-WINDOW

The pack covers rate-set dates from 2014-01-10. `unable_to_determine` means that no threshold record of the pack covers the rate-set date. The evaluator then decides no other rule. This rule gives no result when a record covers the date.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-hpml-thresholds
    cite: "HPML pack thresholds.yaml, authority_note"
    quote: "this pack has only been tested from 2014-01-10 forward and returns Unable To Determine for earlier rate-set dates."
outcomes: [unable_to_determine]
```

### HPML-SCOPE

Is the transaction closed-end consumer credit that the consumer's principal dwelling secures?

- `applies`: the credit is for a consumer purpose, it is closed-end, and the principal dwelling secures it.
- `does_not_apply`: one of these three facts is false.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(a)(1)"
    quote: "means a closed-end consumer credit transaction secured by the consumer's principal dwelling with an annual percentage rate that exceeds the average prime offer rate for a comparable transaction as of the date the interest rate is set:"
outcomes: [applies, does_not_apply]
```

### HPML-SPREAD

Is the loan a higher-priced mortgage loan? The spread is the APR minus the APOR. The threshold depends on the lien and, for a first lien, on the principal obligation at consummation and the Freddie Mac limit in effect on the rate-set date. Use decimal arithmetic. A spread that is equal to the threshold meets it.

- `applies`: the spread is equal to or more than the threshold.
- `does_not_apply`: the spread is less than the threshold.
- `unable_to_determine`: the APOR or its reference (table date, product and source) is not recorded or cannot be used, or the necessary conforming limit or its source is not recorded, or the supplied conforming limit is lower than the pinned baseline of the year and the loan is above the baseline.

Readings of this specification:

- An APOR can be used only if its table date is on or before the rate-set date and less than 7 days before it.
- A first-lien principal obligation that is not more than the pinned one-unit baseline of the rate-set year is within the limit. A supplied limit does not change this.
- Above the baseline, or when the pack has no baseline for the year, the case must supply the applicable limit and the source of the limit.
- A supplied limit that is lower than the pinned baseline of the year cannot be used for a loan above the baseline. No limit is lower than the baseline. The outcome is `unable_to_determine`, and the loan does not move to the threshold of 2.5 points.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(a)(1)(i)"
    quote: "By 1.5 or more percentage points for loans secured by a first lien with a principal obligation at consummation that does not exceed the limit in effect as of the date the transaction's interest rate is set for the maximum principal obligation eligible for purchase by Freddie Mac;"
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(a)(1)(ii)"
    quote: "By 2.5 or more percentage points for loans secured by a first lien with a principal obligation at consummation that exceeds the limit in effect as of the date the transaction's interest rate is set for the maximum principal obligation eligible for purchase by Freddie Mac; or"
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(a)(1)(iii)"
    quote: "By 3.5 or more percentage points for loans secured by a subordinate lien."
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(a)(2)"
    quote: "The Bureau publishes average prime offer rates for a broad range of types of transactions in a table updated at least weekly"
  - source: fhfa-2026-cll-release
    cite: "FHFA announces conforming loan limit values for 2026, one-unit limit"
    quote: "the 2026 CLL value for one-unit properties will be $832,750, an increase of $26,250 from 2025"
  - source: fhfa-2026-cll-release
    cite: "FHFA announces conforming loan limit values for 2026, high-cost areas"
    quote: "the applicable loan limit will be higher than the baseline loan limit"
  - source: fhfa-national-2027
    cite: "FHFA 2027 national limit release"
    quote: "the 2027 CLL for one-unit properties will be $855,400, an increase of $22,650 from 2026"
outcomes: [applies, does_not_apply, unable_to_determine]
```

### HPML-ESCROW

For a first-lien higher-priced mortgage loan, was an escrow account established before consummation?

- `does_not_apply`: the lien is subordinate; or the case records a cooperative share loan, initial construction, a bridge loan of 12 months or less, a reverse mortgage or a PACE transaction; or the creditor documented the exemption of 1026.35(b)(2)(iii) and the case records that no commitment of 1026.35(b)(2)(v) applies.
- `satisfied`: the duty applies and the escrow account was established before consummation.
- `not_satisfied`: the duty applies and the account was not established before consummation.
- `unable_to_determine`: the set-up of escrow is not recorded; or the exemption of 1026.35(b)(2)(iii) is documented, the commitment fact is not recorded and the account was not established.

A documented exemption of 1026.35(b)(2)(iii) does not apply when, at consummation, the loan is subject to a commitment to be acquired by a person that does not meet the exemption conditions. The duty then applies.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(b)(1)"
    quote: "a creditor may not extend a higher-priced mortgage loan secured by a first lien on a consumer's principal dwelling unless an escrow account is established before consummation for payment of property taxes and premiums for mortgage-related insurance required by the creditor"
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(b)(2)(i)"
    quote: "An escrow account need not be established for: (A) A transaction secured by shares in a cooperative; (B) A transaction to finance the initial construction of a dwelling; (C) A temporary or “bridge” loan with a loan term of twelve months or less, such as a loan to purchase a new dwelling where the consumer plans to sell a current dwelling within twelve months; or (D) A reverse mortgage transaction subject to § 1026.33. (E) A PACE transaction, as defined in § 1026.43(b)(15)."
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(b)(2)(iii)"
    quote: "Except as provided in paragraph (b)(2)(v) of this section, an escrow account need not be established for a transaction if, at the time of consummation:"
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(b)(2)(v)"
    quote: "an escrow account must be established pursuant to paragraph (b)(1) of this section for any first-lien higher-priced mortgage loan that, at consummation, is subject to a commitment to be acquired by a person that does not satisfy the conditions in paragraph (b)(2)(iii) or (vi) of this section, unless otherwise exempted by this paragraph (b)(2)."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### HPML-APPRAISAL

Did the creditor get, before consummation, a written appraisal by a certified or licensed appraiser who visited the interior of the property?

An exemption of 1026.35(c)(2) counts only if the case names it. The same exemption then applies to HPML-APPRAISAL-SECOND, HPML-APPRAISAL-DISCLOSURE and HPML-APPRAISAL-COPY. Two manufactured home cases have limits:

- A new manufactured home with land is exempt only from the interior visit. The other duties apply.
- A manufactured home without land is exempt only if the consumer got a copy of the manufacturer's invoice, the cost estimate or the valuation that 1026.35(c)(2)(viii)(B) names, no later than three business days before consummation.

Three named exemptions have conditions that the case must record:

- `small_credit_amount`: the exemption counts only if the principal obligation is equal to or less than the threshold amount for the year of consummation. The pack value file `appraisal_exemption_amounts.yaml` holds the amounts by year, from comment 35(c)(2)(ii)-3. A principal obligation above the amount removes the exemption. An amount that is not recorded, or a year with no amount in the pack, gives `unable_to_determine`.
- `refinance`: the exemption counts only if the case records that the three criteria of 1026.35(c)(2)(vii)(A) to (C) are met, and the lien is a first lien. A criterion that is recorded as not met removes the exemption. A criterion that is not recorded gives `unable_to_determine`.
- `mobile_home_boat_trailer`: a mobile home is not a manufactured home (comment 35(c)(2)(iii)-1). A manufactured home has the exemption of (c)(2)(viii) and not this one.

The exemption `qualified_mortgage` stays a named fact. A reviewer confirms that the loan is a qualified mortgage.

Outcomes:

- `does_not_apply`: the case names an exemption of 1026.35(c)(2) that removes the duty, and its conditions, which include the amount or the criteria above, are recorded and met.
- `satisfied`: the case records that the appraisal met the requirements.
- `not_satisfied`: the case records that the requirements were not met, and no exemption applies.
- `unable_to_determine`: the appraisal fact is not recorded; or an exemption is recorded without its name or without a necessary condition, an amount or a criterion, and the appraisal is not recorded as met.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(c)(3)(i)"
    quote: "a creditor shall not extend a higher-priced mortgage loan to a consumer without obtaining, prior to consummation, a written appraisal of the property to be mortgaged. The appraisal must be performed by a certified or licensed appraiser who conducts a physical visit of the interior of the property that will secure the transaction."
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(c)(2)"
    quote: "Unless otherwise specified, the requirements in paragraph (c)(3) through (6) of this section do not apply to the following types of transactions: (i) A loan that satisfies the criteria of a qualified mortgage as defined pursuant to 15 U.S.C. 1639c; (ii) An extension of credit for which the amount of credit extended is equal to or less than the applicable threshold amount, which is adjusted every year to reflect increases in the Consumer Price Index for Urban Wage Earners and Clerical Workers, as applicable, and published in the official staff commentary to this paragraph (c)(2)(ii); (iii) A transaction secured by a mobile home, boat, or trailer. (iv) A transaction to finance the initial construction of a dwelling. (v) A loan with a maturity of 12 months or less, if the purpose of the loan is a “bridge” loan connected with the acquisition of a dwelling intended to become the consumer's principal dwelling. (vi) A reverse-mortgage transaction subject to 12 CFR 1026.33(a)."
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(c)(2)(vii)"
    quote: "An extension of credit that is a refinancing secured by a first lien, with refinancing defined as in § 1026.20(a) (except that the creditor need not be the original creditor or a holder or servicer of the original obligation), provided that the refinancing meets the following criteria:"
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(c)(2)(vii)(C)"
    quote: "The proceeds from the refinancing are used solely to satisfy the existing obligation and amounts attributed solely to the costs of the refinancing"
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 35(c)(2)(ii)-3"
    quote: "From January 1, 2026, through December 31, 2026, the threshold amount is $34,200."
  - source: hpml-2027
    cite: "2027 HPML appraisal exemption annual rule"
    quote: "$34,200 to $35,500, effective January 1, 2027."
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 35(c)(2)(ii)-4"
    quote: "A transaction is exempt under § 1026.35(c)(2)(ii) if the creditor makes an extension of credit at consummation that is equal to or below the threshold amount in effect at the time of consummation."
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 35(c)(2)(iii)-1"
    quote: "For purposes of the exemption in § 1026.35(c)(2)(iii), a mobile home does not include a manufactured home, as defined in § 1026.35(c)(1)(ii)."
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(c)(2)(viii)(A)"
    quote: "A new manufactured home and land, but the exemption shall only apply to the requirement in paragraph (c)(3)(i) of this section that the appraiser conduct a physical visit of the interior of the new manufactured home; or"
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(c)(2)(viii)(B)"
    quote: "A manufactured home and not land, for which the creditor obtains one of the following and provides a copy to the consumer no later than three business days prior to consummation of the transaction"
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### HPML-APPRAISAL-SECOND

For a loan that finances the acquisition of the principal dwelling, did the creditor get two appraisals when the seller acquired the property recently and the price rose?

Two appraisals are necessary if the loan finances the acquisition and one of these is true:

- The seller acquired the property 90 or fewer days before the consumer's agreement, and the price is more than 10 percent above the seller's acquisition price.
- The seller acquired the property 91 to 180 days before the consumer's agreement, and the price is more than 20 percent above the seller's acquisition price.
- The creditor used reasonable diligence and could not determine whether one of these conditions is true.

The two appraisals meet the duty only if all of these are true: both are written, obtained before consummation and meet 1026.35(c)(3)(i); two different appraisers performed them; one of them has the analysis of 1026.35(c)(4)(iv); and the consumer paid for no more than one. When the creditor could not determine the prior sale facts, the analysis is necessary only to the extent that the information can be determined.

The creditor must obtain two appraisals unless it can show by reasonable diligence that the duty does not apply. The creditor acts with reasonable diligence if it bases its determination on information in written source documents. The case records this in the fact `prior_sale_source_documents`: the prior sale date and price come from written source documents. An oral statement of an interested party is not a written source document.

Outcomes:

- `does_not_apply`: a 1026.35(c)(2) exemption applies; or the loan does not finance the acquisition; or the case names an exemption of 1026.35(c)(4)(vii); or the recorded dates and prices show that neither price condition is true and `prior_sale_source_documents` is true.
- `satisfied`: two appraisals are recorded that meet all conditions. This is also the outcome when the case cannot show whether two were necessary.
- `not_satisfied`: two appraisals are necessary, and a condition is recorded as not met.
- `unable_to_determine`: the case cannot show whether two appraisals are necessary and does not record two that meet all conditions; or two are necessary and a condition is not recorded; or the recorded dates and prices show that neither price condition is true and `prior_sale_source_documents` is false or not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(c)(4)(i)"
    quote: "a creditor shall not extend a higher-priced mortgage loan to a consumer to finance the acquisition of the consumer's principal dwelling without obtaining, prior to consummation, two written appraisals, if: (A) The seller acquired the property 90 or fewer days prior to the date of the consumer's agreement to acquire the property and the price in the consumer's agreement to acquire the property exceeds the seller's acquisition price by more than 10 percent; or (B) The seller acquired the property 91 to 180 days prior to the date of the consumer's agreement to acquire the property and the price in the consumer's agreement to acquire the property exceeds the seller's acquisition price by more than 20 percent."
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(c)(4)(ii)"
    quote: "The two appraisals required under paragraph (c)(4)(i) of this section may not be performed by the same certified or licensed appraiser."
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(c)(4)(iv)"
    quote: "One of the two required appraisals must include an analysis of: (A) The difference between the price at which the seller acquired the property and the price that the consumer is obligated to pay to acquire the property, as specified in the consumer's agreement to acquire the property from the seller; (B) Changes in market conditions between the date the seller acquired the property and the date of the consumer's agreement to acquire the property; and (C) Any improvements made to the property between the date the seller acquired the property and the date of the consumer's agreement to acquire the property."
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(c)(4)(iii)"
    quote: "If two appraisals must be obtained under paragraph (c)(4)(i) of this section, each appraisal shall meet the requirements of paragraph (c)(3)(i) of this section."
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(c)(2)"
    quote: "Unless otherwise specified, the requirements in paragraph (c)(3) through (6) of this section do not apply to the following types of transactions:"
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(c)(4)(v)"
    quote: "If the creditor must obtain two appraisals under paragraph (c)(4)(i) of this section, the creditor may charge the consumer for only one of the appraisals."
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(c)(4)(vi)(A)"
    quote: "A creditor must obtain two written appraisals under paragraph (c)(4)(i) of this section unless the creditor can demonstrate by exercising reasonable diligence that the requirement to obtain two appraisals does not apply."
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(c)(4)(vi)(B)"
    quote: "If, after exercising reasonable diligence, a creditor cannot determine whether the conditions in paragraphs (c)(4)(i)(A) and (c)(4)(i)(B) are present and therefore must obtain two written appraisals"
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(c)(4)(vii)"
    quote: "The additional appraisal required under paragraph (c)(4)(i) of this section shall not apply to extensions of credit that finance a consumer's acquisition of property:"
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### HPML-APPRAISAL-DISCLOSURE

Did the creditor give the written appraisal statement in time?

The statement is due no later than the third business day after the creditor receives the application. If the case records that the loan became higher-priced after the application, the period starts on the date of that determination. The disclosure of 12 CFR 1002.14(a)(2) meets this duty.

A business day is a day on which the offices of the creditor are open to the public for carrying on substantially all of its business functions (12 CFR 1026.2(a)(6), general definition). 1026.35 is not in the list of sections for the specific definition. The case records the open days of the creditor in the fact `creditor_open_days`. The evaluator counts the business days from the start date to the delivery or mailing date, and to `review_date`, from these open days. The case does not supply a count.

Without `creditor_open_days`, the calendar days decide only when they alone decide the outcome. A business day is a calendar day, so the count of business days is never more than the count of calendar days. A statement delivered or mailed no more than 3 calendar days after the start date is on time. Any other outcome needs the open days.

The period has ended when the case records the consummation date, or when the number of business days from the start date to `review_date` is more than 3. The start date is the application date, or the later determination date.

- `does_not_apply`: a 1026.35(c)(2) exemption applies.
- `satisfied`: a written statement was delivered or mailed no later than the third business day, or no more than 3 calendar days after the start date.
- `not_satisfied`: the statement was late by the count of business days, was not in writing, or is recorded as not given and the period has ended.
- `unable_to_determine`: a necessary fact is not recorded; or the calendar days do not decide the outcome and `creditor_open_days` is not recorded; or the statement is recorded as not given and the case does not show that the period has ended.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(c)(2)"
    quote: "Unless otherwise specified, the requirements in paragraph (c)(3) through (6) of this section do not apply to the following types of transactions:"
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(c)(5)(i)"
    quote: "a creditor shall disclose the following statement, in writing, to a consumer who applies for a higher-priced mortgage loan: “We may order an appraisal to determine the property's value and charge you for this appraisal. We will give you a copy of any appraisal, even if your loan does not close. You can pay for an additional appraisal for your own use at your own cost.” Compliance with the disclosure requirement in Regulation B, 12 CFR 1002.14(a)(2), satisfies the requirements of this paragraph."
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(c)(5)(ii)"
    quote: "shall be delivered or placed in the mail no later than the third business day after the creditor receives the consumer's application for a higher-priced mortgage loan subject to paragraph (c) of this section. In the case of a loan that is not a higher-priced mortgage loan subject to paragraph (c) of this section at the time of application, but becomes a higher-priced mortgage loan subject to paragraph (c) of this section after application, the disclosure shall be delivered or placed in the mail not later than the third business day after the creditor determines that the loan is a higher-priced mortgage loan subject to paragraph (c) of this section."
  - source: ecfr-12-cfr-1026-2-2026-12-10
    cite: "12 CFR 1026.2(a)(6)"
    quote: "means a day on which the creditor's offices are open to the public for carrying on substantially all of its business functions."
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(c)(5)"
    quote: "(5) Required disclosure —(i) In general. Except as provided in paragraph (c)(2) of this section, a creditor shall disclose the following statement, in writing, to a consumer who applies for a higher-priced mortgage loan: “We may order an appraisal to determine the property's value and charge you for this appraisal. We will give you a copy of any appraisal, even if your loan does not close. You can pay for an additional appraisal for your own use at your own cost.” Compliance with the disclosure requirement in Regulation B, 12 CFR 1002.14(a)(2), satisfies the requirements of this paragraph."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### HPML-APPRAISAL-COPY

Did the consumer get a free copy of each written appraisal in time?

For a loan that is consummated, each copy is due no later than three business days before consummation. For a loan that is not consummated, each copy is due no later than 30 days after the creditor determines that the loan will not be consummated. The evaluator counts the business days from the date of the copy to consummation. A business day is a day on which the offices of the creditor are open to the public for carrying on substantially all of its business functions (12 CFR 1026.2(a)(6), general definition). The case records the open days of the creditor in the fact `creditor_open_days`. The case does not supply a count. Without `creditor_open_days`, the calendar days decide only when they alone decide the outcome: a business day is a calendar day, so a copy delivered less than 3 calendar days before consummation is late. Any other outcome needs the open days.

The date of a copy is the delivery date. To "provide" a copy means to deliver it. The case records the basis of the date in the fact `delivery_basis`:

- `actual_receipt`: the recorded date is the date on which evidence shows that the consumer received the copy. The date is the delivery date. For an electronic copy, the receipt must rest on consent that complies with the E-Sign Act.
- `mailed`: the recorded date is the date of mailing or of delivery to the last-known address. Delivery occurs three business days after that date, or at actual receipt if that is earlier. The delivery date is the recorded date plus three business days.
- Not recorded: the basis is a missing fact. The outcome is `unable_to_determine` unless another fact decides the outcome.

The consumer cannot waive the timing of a copy. A waiver is not a fact of this rule.

- `does_not_apply`: a 1026.35(c)(2) exemption applies, or the case records that no written appraisal was performed and no other fact records one. HPML-APPRAISAL reports the missing appraisal.
- `satisfied`: each copy was delivered in time and without a charge.
- `not_satisfied`: a copy was delivered late by the count of business days, or less than 3 calendar days before consummation; or is recorded as not provided after the due date; or had a charge.
- `unable_to_determine`: a necessary fact is not recorded, which includes `delivery_basis`; or the calendar days do not decide the outcome and `creditor_open_days` is not recorded; or the case records `appraisal_performed: false` together with a written appraisal (for example a written appraisal in the second appraisal facts, or an appraisal that met the requirements); or the copy is not yet due, which means that the loan will not be consummated, the review date is inside the 30 days of 1026.35(c)(6)(ii)(B), and the copy is recorded as not provided. A copy that is not yet due has no missing fact.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(c)(6)(i)"
    quote: "a creditor shall provide to the consumer a copy of any written appraisal performed in connection with a higher-priced mortgage loan pursuant to paragraphs (c)(3) and (c)(4) of this section."
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(c)(6)(ii)"
    quote: "(A) No later than three business days prior to consummation of the loan; or (B) In the case of a loan that is not consummated, no later than 30 days after the creditor determines that the loan will not be consummated."
  - source: ecfr-12-cfr-1026-2-2026-12-10
    cite: "12 CFR 1026.2(a)(6)"
    quote: "means a day on which the creditor's offices are open to the public for carrying on substantially all of its business functions."
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 35(c)(6)(ii)-1"
    quote: "Delivery occurs three business days after mailing or delivering the copies to the last-known address of the applicant, or when evidence indicates actual receipt by the applicant (which, in the case of electronic receipt, must be based upon consent that complies with the E-Sign Act), whichever is earlier."
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(c)(6)(iv)"
    quote: "A creditor shall not charge the consumer for a copy of a written appraisal required to be provided to the consumer pursuant to paragraph (c)(6)(i) of this section."
  - source: ecfr-12-cfr-1026-35-2026-10-07
    cite: "12 CFR 1026.35(c)(2)"
    quote: "Unless otherwise specified, the requirements in paragraph (c)(3) through (6) of this section do not apply to the following types of transactions:"
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```
