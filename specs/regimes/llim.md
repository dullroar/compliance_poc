---
gist: "Read me when: you change the LLIM evaluator, its tests, its response templates or its prompt."
regime: llim
prefix: LLIM
title: Lending and leasing limit of a direct lender association
revision: 3
---

# Lending and leasing limit of a direct lender association - regime specification

## Scope

The evaluator reviews one loan file at origination: one loan or lease transaction of a direct lender association, the loans of the borrower and of related borrowers, and the records in the file. It decides:

- whether the lending and leasing limit applies to the transaction;
- whether the limit base has the correct date;
- which amounts are in the total of the borrower, including the loans of related borrowers;
- whether each amount that the file leaves out of the total is permitted;
- whether the total is within the limit;
- whether a required plan for a violation is in the file.

The facts come from the case. The evaluator does not read documents. A fact that is not recorded is never compliance. The case gives the lending and leasing limit base and its as-of date as facts.

The pinned sources are 12 CFR 614.4350, 614.4351, 614.4353, 614.4358, 614.4359, 614.4360, 614.4361 and 614.4362, with 77 FR 39387 and 75 FR 50936, in `compliance_mcp/llim/pack/sources/`.

The loan origination specification has this regime under AR-15 and DL-34. It is not a source.

Terms and order of the rules:

- Under 12 CFR 614.4350(b), a commitment is a legally binding obligation to extend credit, enter into lease financing, purchase or participate in loans or leases, or pay another person's obligation. The obligation takes effect when the institution makes the commitment.
- Under 12 CFR 614.4350(c), a loan is an extension of credit, or a commitment to extend credit, authorized under the Act. The definition covers credit negotiated directly with a borrower, purchased from another lender or discounted for another lender. It includes participation interests, outstanding loans and leases, obligated but undisbursed commitments to lend or lease, contracts of sale, notes receivable, other similar obligations, guarantees and all types of leases. The date of the loan is the date on which the institution makes the loan or lease.
- The limit is 15 percent of the lending and leasing limit base. The institution of this demonstration sets no lower internal hold limit.
- An old loan stays in the total of a new loan. An advance on a commitment that the case records as made before 2012-07-01 can be funded under LLIM-TRANSITION-COMMITMENT. Any other advance that takes the total over the limit is `not_satisfied`.
- When a portion of a loan is excluded and the loan is also attributed to the borrower, the attributed amount is the smaller of the liability and the loan amount minus the excluded portion.
- The total is the sum of the new amount and each other amount of LLIM-TOTAL-INCLUSIONS, LLIM-PURCHASED-INTERESTS and the attribution rules, minus each amount that an exclusion rule permits. One amount is counted one time.
- Method of the total. Each recorded amount has the fact `in_total`: whether the total in the file holds it. The gross recorded total is the sum of the recorded amounts before exclusions. The lower recorded total subtracts each exclusion that is `satisfied`. The upper recorded total subtracts each exclusion that is `satisfied` or `unable_to_determine`. A rule of inclusion compares the total in the file with the sum of the amounts up to that rule: own loans and the new amount, then purchased interests, then attributed loans.
- A total in the file that is more than the gross recorded total is a conflict. The lists of the case do not hold each amount, or the total in the file is wrong. The evaluator does not use it as compliance. LLIM-LIMIT is `unable_to_determine` and names `total_in_file`, unless the recorded amounts alone are over the limit.
- A shortfall of the total in the file that holds against the lower recorded total and does not hold against the upper recorded total depends on an exclusion that is `unable_to_determine`. Its outcome is `unable_to_determine`, not `not_satisfied`.
- For a transaction of the kind `purchase`, the new amount holds the purchased amount. It is not counted a second time as a purchased interest.
- When LLIM-COVERAGE is `does_not_apply` because the lender is not a direct lender association or the borrower is an excluded borrower, the evaluator gives no other rule. When it is `does_not_apply` because the transaction makes no loan, the evaluator gives no other rule except LLIM-VIOLATION-PLAN, and gives that rule when the case records `violation_identified` or `violation_identified_date`. When it is `unable_to_determine`, the evaluator gives all other rules that the facts reach.
- The evaluator gives each rule one time for a case. With more than one related borrower, loan or claimed amount, an attribution rule is `applies` when one applies. If none applies, it is `unable_to_determine` when one is not known. A duty rule or an exclusion rule is `not_satisfied` when one fails. If none fails, it is `unable_to_determine` when one is not known.
- The three attribution rules are `does_not_apply` when the case records that there is no related borrower. They are `unable_to_determine` when the case does not record if there is one.
- An exclusion rule is `does_not_apply` when the case does not record a claim of that exclusion. Then nothing is subtracted.
- The permission rules are the six exclusion rules, LLIM-ABUNDANCE-OF-CAUTION, LLIM-MERGER-ADVANCE and LLIM-TRANSITION-COMMITMENT. A permission may be used and is not a duty. When a failed permission rule (`not_satisfied`) is the only finding, the compliance result is Potential Issue. LLIM-TOTAL-INCLUSIONS and LLIM-LIMIT carry a violation.
- Two exclusion claims on one loan count as separate portions only when the case records that they are separate. Otherwise only the larger claim is subtracted, and when the sum of the claims changes the outcome of LLIM-LIMIT, LLIM-LIMIT is `unable_to_determine`.

### Result mapping

- When LLIM-COVERAGE is `applies`, the classification is Covered. The status is Review Required when a rule is `review_required`. Otherwise the status is Determined. The compliance result is Non-Compliant when a regulatory duty is `not_satisfied`. Otherwise it is Potential Issue when a permission is `not_satisfied` or a rule is `unable_to_determine` or `review_required`. In all other cases it is Compliant.
- When LLIM-COVERAGE is `does_not_apply`, the classification is Not Covered and the status is Determined. The compliance result is Not Applicable unless LLIM-VIOLATION-PLAN tests a recorded violation. If that rule is `not_satisfied`, the result is Non-Compliant. If it is `unable_to_determine`, the result is Potential Issue. If it is `satisfied`, the result is Compliant. If it is `does_not_apply`, the result is Not Applicable.
- Suite convention S-1 applies when LLIM-COVERAGE is `unable_to_determine`. The classification and status are Unable To Determine. The compliance result is Potential Issue if a rule is `not_satisfied`. Otherwise the compliance result is Unable To Determine. The record shows the failed rule. A recorded failure is a violation only when the record shows that the duty applies.
- Suite convention S-3 does not apply. Each requirement has the mark V and the basis `regulatory`.

## Out of scope

- The calculation of the lending and leasing limit base from the general ledger. The case gives the base as a fact.
- The limits of a bank.
- Continued compliance with the limit after the date of the loan. The review includes the plan duty for a recorded violation under 12 CFR 614.4360(c).
- Treatment of a violating loan under 12 CFR 615.5090, including the exemptions in 12 CFR 614.4360(b).
- FCA administrative action under 12 CFR 614.4360(e).
- Whether an old loan on its own is a violation under 12 CFR 614.4361(a). The loan stays in the total when the review tests a new loan.
- The board's concentration risk policy under 12 CFR 614.4362, including a stricter single-borrower limit. The pack has no institution policy source.
- Funds pricing, loan servicing and the general ledger.
- The issue file `specs/regimes/issues/llim.md` lists the other duties that this specification leaves out.

## Requirements

### LLIM-COVERAGE

Does the lending and leasing limit apply to the transaction? The rule reads the kind of lender, the kind of transaction and the kind of borrower.

The purpose of the loan does not remove it from the regime. An agricultural or business loan is covered.

- `applies`: the lender is a direct lender association, and the transaction is a commitment to lend or lease, an advance of new funds, a substitution of a borrower, an addition of the liability of a person, or a purchase of a loan or interest. The borrower is not an excluded borrower.
- `does_not_apply`: the case records that the lender is not a direct lender association, that the transaction is none of these, or that the borrower is a Farm Credit System association or other financing institution that complies with the criteria of section 1.7(b) of the Act and subpart P.
- `unable_to_determine`: the kind of lender, of transaction or of borrower is not recorded, or the borrower is such an association or institution and its compliance with the criteria is not recorded. No recorded fact removes the transaction.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4353-2026-12-07
    cite: "12 CFR 614.4353"
    quote: "No direct lender association may make a loan to a borrower if the consolidated amount of all loans outstanding and undisbursed commitments to that borrower exceed 15 percent of the association's lending and leasing limit base."
  - source: ecfr-12-cfr-614-4350-2026-12-07
    cite: "12 CFR 614.4350(c), making a loan or lease"
    quote: "An institution “makes a loan or lease” when it enters into a commitment to lend or lease, advances new funds, substitutes a different borrower or lessee for a borrower or lessee who is released, or where any other person's liability is added to the outstanding loan, lease or commitment."
  - source: ecfr-12-cfr-614-4350-2026-12-07
    cite: "12 CFR 614.4350(c), purchased credit"
    quote: "Loan means any extension of, or commitment to extend, credit authorized under the Act whether it results from direct negotiations between a lender and a borrower or is purchased from or discounted for another lender."
  - source: ecfr-12-cfr-614-4350-2026-12-07
    cite: "12 CFR 614.4350(a)"
    quote: "Excluded are a Farm Credit System association or other financing institution that comply with the criteria in section 1.7(b) of the Act and the regulations in subpart P of this part."
outcomes: [applies, does_not_apply, unable_to_determine]
los: [AR-15, DL-34]
```

### LLIM-LIMIT-BASE

Does the limit use the base of the correct date? The rule reads the amount of the base, its as-of date and the date of the loan.

- `satisfied`: the as-of date of the base is the last day of the month before the month of the date of the loan.
- `not_satisfied`: the as-of date is a different date.
- `unable_to_determine`: the base, its as-of date or the date of the loan is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4351-2026-12-07
    cite: "12 CFR 614.4351(b)"
    quote: "The lending limit base will be calculated on a monthly basis as of the preceding month end."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### LLIM-TOTAL-INCLUSIONS

Does the total in the file hold all principal, balances and undisbursed commitments of the borrower? The rule reads the list of the loans and leases of the borrower and the total in the file. A loan that was charged off and not collected stays in the total, unless it is not legally collectible. With no recorded uncollectible amount, the full charged-off amount stays in the total.

- `satisfied`: the total in the file holds each recorded unpaid principal, lease balance, undisbursed commitment and collectible charged-off amount of the borrower, and the new amount.
- `not_satisfied`: one of these amounts is not in the total, and no exclusion rule permits that. The shortfall must hold after the subtraction of each exclusion that is `satisfied` or `unable_to_determine`.
- `unable_to_determine`: the list of loans, one of its amounts or the total in the file is not recorded. Also when the shortfall depends on an exclusion that is `unable_to_determine`, or when the total in the file is more than the gross recorded total (it holds an amount that the lists do not hold).

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4358-2026-12-07
    cite: "12 CFR 614.4358(a)(1)"
    quote: "The total unpaid principal of all loans and lease balances outstanding and the total amount of undisbursed commitments except as excluded by paragraph (b) of this section. This amount shall include loans that have been charged off on the books of the institution in whole or in part but have not been collected, except to the extent that such amounts are not legally collectible;"
  - source: ecfr-12-cfr-614-4350-2026-12-07
    cite: "12 CFR 614.4350(c)"
    quote: "The term “loan” includes loans and leases outstanding, obligated but undisbursed commitments to lend or lease, contracts of sale, notes receivable, other similar obligations, guarantees, and all types of leases."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### LLIM-PURCHASED-INTERESTS

Does the total hold each purchased interest in a loan to the borrower? The rule reads the purchased interests, with their amounts and undisbursed commitments.

- `does_not_apply`: the case records that the institution holds and buys no purchased interest in a loan to the borrower. Also when the transaction is of the kind `purchase` and the recorded list of purchased interests is empty, because the new amount holds the purchased amount.
- `satisfied`: the total holds each purchased amount and its undisbursed commitment.
- `not_satisfied`: one of these amounts is not in the total, and no exclusion rule permits that. The shortfall must hold after the subtraction of each exclusion that is `satisfied` or `unable_to_determine`; if it depends on an exclusion that is `unable_to_determine`, the outcome is `unable_to_determine`.
- `unable_to_determine`: the case does not record if there are purchased interests, or an amount of one is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4358-2026-12-07
    cite: "12 CFR 614.4358(a)(2)"
    quote: "Purchased interests in loans, including participation interests, to the extent of the amount of the purchased interest, including any undisbursed commitment;"
outcomes: [satisfied, not_satisfied, does_not_apply, unable_to_determine]
```

### LLIM-ATTRIBUTION-LIABILITY

Are loans to a related borrower attributed because the borrower is liable on them? The rule reads the primary or secondary liability of the borrower, the amount of the liability and the abundance of caution exception.

The amount that this rule attributes is not more than the amount of the liability. When another attribution rule also applies to the same loan, the full loan is attributed one time.

- `applies`: the borrower has primary or secondary liability on a loan to a related borrower, and LLIM-ABUNDANCE-OF-CAUTION is not `satisfied` for that liability.
- `does_not_apply`: the borrower has no such liability, or LLIM-ABUNDANCE-OF-CAUTION is `satisfied` for each liability.
- `unable_to_determine`: the liability of the borrower is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4359-2026-12-07
    cite: "12 CFR 614.4359(a)(1)(i)"
    quote: "The borrower has primary or secondary liability on a loan made to the related borrower. The amount of such loan attributable to the borrower is limited to the amount of the borrower's liability."
outcomes: [applies, does_not_apply, unable_to_determine]
```

### LLIM-ABUNDANCE-OF-CAUTION

Is a claimed abundance of caution exception for a guarantee, and is it documented? The rule reads the kind of liability, the claim for a guarantee of the borrower and the analysis in the loan file.

- `does_not_apply`: the case does not record a claim of the exception.
- `satisfied`: the case records that the liability is a guarantee, and the loan file documents that the loan, under the underwriting standards and without the guarantee, supports the credit decision under the same basic terms and conditions.
- `not_satisfied`: the case records that the liability is another kind than a guarantee, or that the file has no such documentation, or that the loan does not support the decision without the guarantee.
- `unable_to_determine`: a claim is recorded, and the kind of liability or the documentation is not recorded, and no condition is recorded as not met.

An exception that is not `satisfied` does not remove the amount from the total.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4359-2026-12-07
    cite: "12 CFR 614.4359(a)(1)(ii), guarantee exception"
    quote: "This section does not require attribution of a guarantee taken out of an abundance of caution."
  - source: ecfr-12-cfr-614-4359-2026-12-07
    cite: "12 CFR 614.4359(a)(1)(ii), loan file documentation"
    quote: "To qualify for the abundance of caution exception to the requirements of this subpart, the institution must document in the loan file that the loan, when evaluated under the loan underwriting standards adopted pursuant to § 614.4150 of this part without considering the guarantee, would support the credit decision under the same basic terms and conditions."
outcomes: [satisfied, not_satisfied, does_not_apply, unable_to_determine]
```

### LLIM-ATTRIBUTION-INTERDEPENDENCE

Are loans to a related borrower attributed because the operations are financially interdependent? The rule reads the share of the gross receipts of the related borrower that the borrower is obligated to supply, the reliance on that income, and the commingling of assets or operations.

- `applies`: the borrower is obligated to supply 50 percent or more of the annual gross receipts, and the debt service of the related borrower cannot be met without that income. Or the assets or operations are commingled.
- `does_not_apply`: the case records that neither condition exists.
- `unable_to_determine`: a fact of one condition is not recorded, and the other condition does not apply the rule.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4359-2026-12-07
    cite: "12 CFR 614.4359(a)(2)(i), primary source of repayment"
    quote: "The borrower shall be considered the primary source of repayment on the loan to the related borrower if the borrower is obligated to supply 50 percent or more of the related borrower's annual gross receipts, and reliance on the income from one another is such that, regardless of the solvency and liquidity of the borrower's operations, the debt service obligation of the related borrower could not be met if income flow from the borrower is interrupted or terminated."
  - source: ecfr-12-cfr-614-4359-2026-12-07
    cite: "12 CFR 614.4359(a)(2)(i), gross receipts"
    quote: "For the purpose of this paragraph, gross receipts include, but are not limited to, revenues, intercompany loans, dividends and capital contributions."
  - source: ecfr-12-cfr-614-4359-2026-12-07
    cite: "12 CFR 614.4359(a)(2)(ii)"
    quote: "The assets or operations of the borrower and related borrower are considered to be commingled if they cannot be separated without materially impacting the economic survival of the individual operations and their ability to repay their loans."
outcomes: [applies, does_not_apply, unable_to_determine]
```

### LLIM-ATTRIBUTION-CONTROL

Are loans to a related borrower attributed because the borrower controls the related borrower? The rule reads the shares of stock and of voting stock, directly or through other persons, and the facts of common directors, common management, election of directors and controlling influence.

- `applies`: the borrower owns 50 percent or more of the stock. Or the borrower owns or can vote 25 percent or more of the voting stock, and one of these exists: a common directorate or management, control of the election of a majority of directors, or a controlling influence over management.
- `does_not_apply`: the case records that neither condition exists.
- `unable_to_determine`: a share or a fact that can change the result is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4359-2026-12-07
    cite: "12 CFR 614.4359(a)(3)(i)"
    quote: "The borrower, directly or acting through one or more other persons, owns 50 percent or more of the stock of the related borrower; or"
  - source: ecfr-12-cfr-614-4359-2026-12-07
    cite: "12 CFR 614.4359(a)(3)(ii)"
    quote: "The borrower, directly or acting through one or more other persons, owns or has the power to vote 25 percent or more of the voting stock of a related borrower, and meets at least one of the following three conditions:"
  - source: ecfr-12-cfr-614-4359-2026-12-07
    cite: "12 CFR 614.4359(a)(3)(ii)(A)"
    quote: "A common directorate is deemed to exist when a majority of the directors, trustees, or other persons performing similar functions of one borrower also serves the other borrower in a like capacity. A common management is deemed to exist if any employee of the borrower holds the position of chief executive officer, chief operating officer, chief financial officer, or an equivalent position in the related borrower's organization."
  - source: ecfr-12-cfr-614-4359-2026-12-07
    cite: "12 CFR 614.4359(a)(3)(ii)(B)"
    quote: "The borrower controls in any manner the election of a majority of directors of a related borrower."
  - source: ecfr-12-cfr-614-4359-2026-12-07
    cite: "12 CFR 614.4359(a)(3)(ii)(C)"
    quote: "The borrower exercises or has the power to exercise a controlling influence over management of a related borrower's operations through the provisions of management placement or marketing agreements, or providing services such as insurance carrier or bookkeeping."
outcomes: [applies, does_not_apply, unable_to_determine]
```

### LLIM-RELATED-DESIGNATION

Are the attributed loans designated and combined with the loans of the borrower? The rule reads the designation of each attributed loan and the total in the file.

- `does_not_apply`: the three attribution rules are `does_not_apply`.
- `satisfied`: each attributed loan is designated as a loan of a related borrower, and its attributed amount is in the total.
- `not_satisfied`: one attribution rule is `applies`, and an attributed loan is not designated or is not in the total. A shortfall of the total must hold after the subtraction of each exclusion that is `satisfied` or `unable_to_determine`.
- `unable_to_determine`: no failure is recorded, and an attribution rule is `unable_to_determine`, or the designation or the attributed amount is not recorded. Also when the shortfall depends on an exclusion that is `unable_to_determine`.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4359-2026-12-07
    cite: "12 CFR 614.4359(b)"
    quote: "Each institution shall make provisions for appropriately designating loans to a related borrower that are combined with the borrower's loan and attributed to the borrower to ensure that loans to the borrower are within the lending and leasing limits."
  - source: ecfr-12-cfr-614-4358-2026-12-07
    cite: "12 CFR 614.4358(a)(3)"
    quote: "Loans attributed to a borrower in accordance with § 614.4359."
  - source: ecfr-12-cfr-614-4359-2026-12-07
    cite: "12 CFR 614.4359(a)"
    quote: "For the purpose of applying the lending and leasing limit to the indebtedness of a borrower, loans to a related borrower shall be combined with loans outstanding to the borrower and attributed to the borrower when any one of the following three conditions exist:"
outcomes: [satisfied, not_satisfied, does_not_apply, unable_to_determine]
```

### LLIM-EXCLUSION-US-GUARANTY

Is an amount with a United States government guaranty correctly left out of the total? The rule reads the claim, the full faith and credit of the guaranty, evidence that it became unenforceable, compliance with its terms and the documentation in the loan file.

- `satisfied`: the guaranty is a full faith and credit performance guaranty of a United States agency, no evidence shows that it is unenforceable, the institution can show compliance with its terms, and the loan file documents these facts.
- `not_satisfied`: one of these conditions is recorded as not met.
- `unable_to_determine`: one of these conditions is not recorded, and none is recorded as not met.

Only the guaranteed portion of a `satisfied` claim is subtracted.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4358-2026-12-07
    cite: "12 CFR 614.4358(b)"
    quote: "The following loans when adequately documented in the loan file, may be excluded from loans to a borrower subject to the lending and leasing limit:"
  - source: ecfr-12-cfr-614-4358-2026-12-07
    cite: "12 CFR 614.4358(b)(1)"
    quote: "Any loan or portion of a loan that carries a full faith and credit performance guaranty or surety of any department, agency, bureau, board, commission, or establishment of the United States government, provided there is no evidence to suggest that the guaranty has become unenforceable and the institution can demonstrate that it is in compliance with the terms and conditions of the guaranty."
outcomes: [satisfied, not_satisfied, does_not_apply, unable_to_determine]
```

### LLIM-EXCLUSION-SYSTEM-GUARANTY

Is an amount with a Farm Credit System guaranty correctly left out of the total? The rule reads the claim, the guarantor, the guaranty agreement, the institution that reviews and the documentation in the loan file.

- `satisfied`: a Farm Credit System institution guarantees the amount under a guaranty agreement of 12 CFR 614.4345, the reviewing institution is not the guarantor, and the loan file documents these facts.
- `not_satisfied`: one of these conditions is recorded as not met.
- `unable_to_determine`: one of these conditions is not recorded, and none is recorded as not met.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4358-2026-12-07
    cite: "12 CFR 614.4358(b)"
    quote: "The following loans when adequately documented in the loan file, may be excluded from loans to a borrower subject to the lending and leasing limit:"
  - source: ecfr-12-cfr-614-4358-2026-12-07
    cite: "12 CFR 614.4358(b)(2)"
    quote: "Any loan or portion of a loan guaranteed by a Farm Credit System institution, pursuant to the provisions of § 614.4345 on guaranty agreements. This exclusion does not apply to the institution providing the guaranty."
outcomes: [satisfied, not_satisfied, does_not_apply, unable_to_determine]
```

### LLIM-EXCLUSION-US-OBLIGATIONS

Is an amount secured by United States obligations correctly left out of the total? The rule reads the claim, the kind of collateral, its current market value, the loan balance and the documentation in the loan file.

- `satisfied`: the amount is secured by bonds, notes, certificates of indebtedness or Treasury bills of the United States, or other obligations that the government guarantees as to principal and interest. Their current market value is not less than the amount, and the loan file documents these facts.
- `not_satisfied`: one of these conditions is recorded as not met.
- `unable_to_determine`: one of these conditions is not recorded, and none is recorded as not met.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4358-2026-12-07
    cite: "12 CFR 614.4358(b)"
    quote: "The following loans when adequately documented in the loan file, may be excluded from loans to a borrower subject to the lending and leasing limit:"
  - source: ecfr-12-cfr-614-4358-2026-12-07
    cite: "12 CFR 614.4358(b)(3)"
    quote: "Any loan or portion of a loan that is secured by bonds, notes, certificates of indebtedness, or Treasury bills of the United States or by other obligations guaranteed as to principal and interest by the United States government, provided the loans are fully secured by the current market value of such obligations."
outcomes: [satisfied, not_satisfied, does_not_apply, unable_to_determine]
```

### LLIM-EXCLUSION-LOAN-SALE

Is a sold interest in a loan correctly left out of the total? The rule reads the claim, the recourse term, the sharing terms of the sale agreement and the documentation in the loan file.

- `satisfied`: the interest is sold without recourse, the agreement shares all payments of principal, collection expenses, collateral proceeds and risk of loss pro rata (this can start at default or a similar event), and the loan file documents these facts.
- `not_satisfied`: one of these conditions is recorded as not met.
- `unable_to_determine`: one of these conditions is not recorded, and none is recorded as not met.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4358-2026-12-07
    cite: "12 CFR 614.4358(b)"
    quote: "The following loans when adequately documented in the loan file, may be excluded from loans to a borrower subject to the lending and leasing limit:"
  - source: ecfr-12-cfr-614-4358-2026-12-07
    cite: "12 CFR 614.4358(b)(4)(i)"
    quote: "The interest must be sold without recourse; and"
  - source: ecfr-12-cfr-614-4358-2026-12-07
    cite: "12 CFR 614.4358(b)(4)(ii)"
    quote: "The agreement under which the interest is sold must provide for the sharing of all payments of principal, collection expenses, collateral proceeds, and risk of loss on a pro rata basis according to the percentage interest in the principal amount of the loan."
outcomes: [satisfied, not_satisfied, does_not_apply, unable_to_determine]
```

### LLIM-EXCLUSION-LEASE-SALE

Is a sold interest in a lease correctly left out of the total? The rule reads the claim, the kind of interest, the recourse term, the sharing of lease payments and the documentation in the loan file.

- `satisfied`: the interest is an undivided interest in all lease payments or in the residual value of all leased property, or a fractional undivided interest in the total transaction. It is sold without recourse, lease payments are shared pro rata, and the loan file documents these facts.
- `not_satisfied`: one of these conditions is recorded as not met.
- `unable_to_determine`: one of these conditions is not recorded, and none is recorded as not met.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4358-2026-12-07
    cite: "12 CFR 614.4358(b)"
    quote: "The following loans when adequately documented in the loan file, may be excluded from loans to a borrower subject to the lending and leasing limit:"
  - source: ecfr-12-cfr-614-4358-2026-12-07
    cite: "12 CFR 614.4358(b)(5)(i)(A)"
    quote: "An undivided interest in all the lease payments or the residual value of all the leased property; or"
  - source: ecfr-12-cfr-614-4358-2026-12-07
    cite: "12 CFR 614.4358(b)(5)(i)(B)"
    quote: "A fractional undivided interest in the total lease transaction;"
  - source: ecfr-12-cfr-614-4358-2026-12-07
    cite: "12 CFR 614.4358(b)(5)(ii)"
    quote: "The interest must be sold without recourse; and"
  - source: ecfr-12-cfr-614-4358-2026-12-07
    cite: "12 CFR 614.4358(b)(5)(iii)"
    quote: "Sharing of all lease payments must be on a pro rata basis according to the percentage interest in the lease payments."
outcomes: [satisfied, not_satisfied, does_not_apply, unable_to_determine]
```

### LLIM-EXCLUSION-POOLER-SALE

Is a loan that was sold to a Farmer Mac pooler correctly left out of the total? The rule reads the claim, the extent of the sale, the certification of the pooler, the purchase of the subordinated interest and the documentation in the loan file.

- `satisfied`: the loan is sold in its entirety to a certified pooler, an interest in a pool of subordinated participation interests is purchased to satisfy title VIII of the Act, and the loan file documents these facts.
- `not_satisfied`: one of these conditions is recorded as not met.
- `unable_to_determine`: one of these conditions is not recorded, and none is recorded as not met.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4358-2026-12-07
    cite: "12 CFR 614.4358(b)"
    quote: "The following loans when adequately documented in the loan file, may be excluded from loans to a borrower subject to the lending and leasing limit:"
  - source: ecfr-12-cfr-614-4358-2026-12-07
    cite: "12 CFR 614.4358(b)(6)"
    quote: "Loans sold in their entirety to a pooler certified by the Federal Agricultural Mortgage Corporation, if an interest in a pool of subordinated participation interests is purchased to satisfy the requirements of title VIII of the Act."
outcomes: [satisfied, not_satisfied, does_not_apply, unable_to_determine]
```

### LLIM-LIMIT

Is the total of the borrower within the limit on the date of the loan? The rule reads the total of this specification, the base and the results of the other rules. A total equal to the limit is within it.

The evaluator computes the total from the recorded amounts. It compares the total in the file with the gross recorded total only to find a conflict: a total in the file that is more than the gross recorded total gives `unable_to_determine` that names `total_in_file`, unless the recorded amounts alone are over the limit.

- `satisfied`: LLIM-LIMIT-BASE is `satisfied`, all facts that can raise the total are recorded, the total in the file is not more than the gross recorded total, and the total is not more than 15 percent of the base.
- `not_satisfied`: LLIM-LIMIT-BASE is `satisfied`, and the recorded amounts alone, minus each exclusion that is `satisfied` or `unable_to_determine`, are more than 15 percent of the base. LLIM-MERGER-ADVANCE is not `satisfied`, and LLIM-TRANSITION-COMMITMENT is `not_satisfied` or `does_not_apply`. With no recorded commitment date, a total over the limit stays `not_satisfied`. Two exclusion claims on one loan are subtracted as separate portions only when the case records that they are separate.
- `review_required`: the total is more than the limit, and LLIM-MERGER-ADVANCE is `satisfied` or LLIM-TRANSITION-COMMITMENT is `satisfied`.
- `unable_to_determine`: LLIM-LIMIT-BASE is not `satisfied`, or a fact that is not recorded can change the result. Also when the total is over the limit and LLIM-TRANSITION-COMMITMENT is `unable_to_determine`. Also when the case records two exclusion claims on one loan, does not record that they are separate portions, and the sum of the claims changes the outcome (the larger claim alone gives one outcome, the sum gives another). Also when the total in the file is more than the gross recorded total and the recorded amounts alone are not over the limit. The record names `total_in_file`.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4353-2026-12-07
    cite: "12 CFR 614.4353"
    quote: "No direct lender association may make a loan to a borrower if the consolidated amount of all loans outstanding and undisbursed commitments to that borrower exceed 15 percent of the association's lending and leasing limit base."
  - source: ecfr-12-cfr-614-4361-2026-12-10
    cite: "12 CFR 614.4361(a)"
    quote: "A new loan must conform with the rules set forth in this subpart."
  - source: ecfr-12-cfr-614-4360-2026-12-07
    cite: "12 CFR 614.4360(a)"
    quote: "Each loan, except loans that are grandfathered under the provisions of § 614.4361, shall be in compliance with the lending and leasing limit on the date the loan is made, and at all times thereafter."
  - source: ecfr-12-cfr-614-4360-2026-12-07
    cite: "12 CFR 614.4360(d)"
    quote: "must comply with the lending and leasing limit on the date the lease is made, and at all times after that."
outcomes: [satisfied, not_satisfied, review_required, unable_to_determine]
los: [AR-15, DL-34]
```

### LLIM-MERGER-ADVANCE

Is an extension or renewal of debt that a merger or acquisition put over the limit within the permitted period and amount? The rule reads the cause of the excess, the date of the merger or acquisition, the date of the transaction, the advances of the 3 prior calendar years and the advances in the period.

The permitted amount is the greater of 110 percent of the advances in the prior calendar year and 110 percent of the average advances of the past 3 calendar years. The rule also reads the end date of the extension or renewal.

- `does_not_apply`: the case records no consolidation of debt of two or more borrowers by a merger or acquisition.
- `satisfied`: the transaction is an extension or renewal, its date and its end date are not more than 1 year after the merger or acquisition, and the advances in the period, with this one, are not more than the permitted amount.
- `not_satisfied`: the transaction is not an extension or renewal, the date or the end date is later than 1 year after the merger or acquisition, or the advances are more than the permitted amount.
- `unable_to_determine`: the cause, a date, the end date of the extension or renewal, or an amount that the rule needs is not recorded. Also when the case records a merger excess and the total without the permission is not over the limit: the facts conflict.

A rule that is `not_satisfied` is a failed permission (see the terms). It does not give a violation when the total is within the limit.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4360-2026-12-07
    cite: "12 CFR 614.4360(b)(3)"
    quote: "A loan that exceeds the lending and leasing limit as a result of the consolidation of the debt of two or more borrowers as a consequence of a merger or the acquisition of one borrower's operations by another borrower. Such a loan may be extended or renewed, for a period not to exceed 1 year from the date of such merger or acquisition, during which period the institution may advance and/or readvance funds not to exceed the greater of:"
  - source: ecfr-12-cfr-614-4360-2026-12-07
    cite: "12 CFR 614.4360(b)(3)(i)"
    quote: "110 percent of the advances to the borrower in the prior calendar year; or"
  - source: ecfr-12-cfr-614-4360-2026-12-07
    cite: "12 CFR 614.4360(b)(3)(ii)"
    quote: "110 percent of the average of the advances to the borrower in the past 3 calendar years."
outcomes: [satisfied, not_satisfied, does_not_apply, unable_to_determine]
```

### LLIM-TRANSITION-COMMITMENT

Is an advance on a commitment that was made before 2012-07-01 within the transition rule? The rule reads the advance of new funds, the date of the commitment, the funded amount, the legal commitment amount, whether the commitment was within the limit when made, and the contract terms since 2012-07-01. The date is a pack value. It also serves a lease, because the lease date of 12 CFR 614.4360(d) is earlier.

- `does_not_apply`: the transaction is not an advance of new funds, or the case records no commitment date (no claim), or the commitment date is 2012-07-01 or later, or the total is within the limit.
- `satisfied`: each of these facts is recorded and true: the commitment date is before 2012-07-01; the funded amount, with this advance, is not more than the legal commitment amount; the commitment was within the limit when made; the contract terms have no change, renewal, expiry or new obligor since 2012-07-01.
- `not_satisfied`: one of these facts is recorded as false.
- `unable_to_determine`: one of these facts is not recorded, and none is recorded as false. Also when the commitment date is after the date of the loan.

When this rule is `satisfied`, LLIM-LIMIT is `review_required`. When it is `unable_to_determine`, LLIM-LIMIT is `unable_to_determine`. An old loan stays in the total of a new loan. This rule does not remove an amount from the total. A failed permission (see the terms) does not give a violation when the total is within the limit.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4361-2026-12-10
    cite: "12 CFR 614.4361(b)"
    quote: "A commitment made prior to the effective date of these regulations which exceeds the lending and leasing limit may be funded to the full extent of the legal commitment. Any advances that exceed the lending and leasing limit are subject to the provisions prescribed in § 614.4360."
  - source: fr-77-39387
    cite: "77 FR 39387 (2012-07-03), notice of the effective date of the final rule 76 FR 29992, DATES"
    quote: "Under the authority of 12 U.S.C. 2252, the regulation amending 12 CFR part 614 published on May 24, 2011 (76 FR 29992) is effective July 1, 2012."
  - source: fr-75-50936
    cite: "75 FR 50936 (2010-08-18), proposed rule, lending and leasing limits and risk management, part III.H"
    quote: "However, we want to make clear that this section should be read as providing that certain nonconforming loans (including commitments) made or attributed to a borrower prior to the effective date of existing subpart J, or the amendments proposed herein, will not be considered a violation of the lending and leasing limits during the existing contract terms of such loans, provided such loans complied with the regulatory lending limit when made."
outcomes: [satisfied, not_satisfied, does_not_apply, unable_to_determine]
```

### LLIM-VIOLATION-PLAN

Is the written plan for an identified violation in the loan file in time? The rule reads the date on which the violation was identified, the date and content of the plan, its place in the loan file, the review date and the result of LLIM-LIMIT.

- `does_not_apply`: no violation is recorded and LLIM-LIMIT is `satisfied`, or LLIM-MERGER-ADVANCE is `satisfied`, or LLIM-TRANSITION-COMMITMENT is `satisfied` and the case records no violation.
- `satisfied`: the loan file holds a written plan with specific actions to bring the total within the limit, dated not more than 90 days after the identification.
- The rule is given for a transaction that makes no loan when the case records `violation_identified` or `violation_identified_date`. The duty of 12 CFR 614.4360(c) does not depend on the kind of the present transaction.
- `not_satisfied`: the 90 days ended before the review date with no such plan in the file, or the plan is dated after the 90 days.
- `unable_to_determine`: the identification date, a date of the plan or its content is not recorded, or the 90 days did not end and there is no plan. Also when the plan date is before the identification date (the dates conflict). Also when no violation is recorded and LLIM-LIMIT is not `satisfied`.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4360-2026-12-07
    cite: "12 CFR 614.4360(c)"
    quote: "For all lending and leasing limit violations except those exempted under § 614.4360(b)(3), within 90 days of the identification of the violation, the institution must develop a written plan prescribing the specific actions that will be taken by the institution to bring the total amount of loans and commitments outstanding or attributed to that borrower within the new lending and leasing limit, and must document the plan in the loan file."
outcomes: [satisfied, not_satisfied, does_not_apply, unable_to_determine]
```
