---
gist: "Read me when: you change the HMDA evaluator, its tests, its response templates or its prompt."
regime: hmda
prefix: HMDA
title: Home Mortgage Disclosure Act (Regulation C)
revision: 1
---

# Home Mortgage Disclosure Act (Regulation C) - regime specification

## Scope

The evaluator reviews one application, origination or purchase of a loan. It decides:

- whether Regulation C applies to the institution, as the case records it;
- whether a lien on a dwelling secures the loan;
- whether an excluded transaction of 12 CFR 1003.3(c) applies;
- for a covered loan, and for a loan that is potentially covered: the action taken and its date, the rate spread, a claimed partial exemption, and the items of the loan/application register.

The facts come from the case. The evaluator does not read documents. A fact that is not recorded is never compliance.

The coverage tests run in this order: the institution, the dwelling, the excluded transactions. A failed institution test or dwelling test ends the review. One excluded transaction is enough to end the review, also when other facts are missing.

The pinned sources are 12 CFR 1003.2, 1003.3 and 1003.4, and appendices B and C to part 1003, in `compliance_mcp/hmda/pack/sources/`.

The amount of $500, the counts of 25 and 200 originations and the partial exemption limit of 500 are in the quoted regulation text. The pack files repeat them. They are not institution policy requirements.

## Out of scope

- Fair lending analysis of the reported data.
- Filing and publication of the register (12 CFR 1003.5 and 1003.6). The pack does not pin them.
- The commentary to part 1003 and the FFIEC Filing Instructions Guide. The pack does not pin them.
- CRA data reporting.
- Funds pricing, loan servicing and the general ledger.
- Duties of the pinned sections that the evaluator does not decide today. The issue file `specs/regimes/issues/hmda.md` lists them.

## Requirements

### HMDA-INSTITUTION

Is the institution a financial institution to which Regulation C applies? The case records the answer. The evaluator does not test the criteria of 1003.2(g).

- `applies`: the case records that the institution is a financial institution and is not exempt.
- `does_not_apply`: the case records that it is not a financial institution, or that it is exempt because of a state law. The review ends. The loan is not covered.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-2-2026-10-07
    cite: "12 CFR 1003.2(g)"
    quote: "Financial institution means a depository financial institution or a nondepository financial institution, where:"
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(a)(1)"
    quote: "A state-chartered or state-licensed financial institution is exempt from the requirements of this part if the Bureau determines that the institution is subject to a state disclosure law that contains requirements substantially similar to those imposed by this part and that contains adequate provisions for enforcement."
outcomes: [applies, does_not_apply]
```

### HMDA-DWELLING

Does a lien on a dwelling secure the loan?

- `applies`: a lien on a dwelling secures the loan.
- `does_not_apply`: no lien on a dwelling secures it. The loan is not a closed-end mortgage loan or an open-end line of credit. The review ends.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-2-2026-10-07
    cite: "12 CFR 1003.2(d)"
    quote: "Closed-end mortgage loan means an extension of credit that is secured by a lien on a dwelling and that is not an open-end line of credit under paragraph (o) of this section."
  - source: ecfr-12-cfr-1003-2-2026-10-07
    cite: "12 CFR 1003.2(o)"
    quote: "Open-end line of credit means an extension of credit that: (1) Is secured by a lien on a dwelling; and"
  - source: ecfr-12-cfr-1003-2-2026-10-07
    cite: "12 CFR 1003.2(f)"
    quote: "Dwelling means a residential structure, whether or not attached to real property."
outcomes: [applies, does_not_apply]
```

### HMDA-EXCL-FIDUCIARY-CAPACITY

Did the institution originate or purchase the loan in a fiduciary capacity? The rule runs when the case records a fiduciary capacity.

- `applies`: the action is an origination or a purchase. The transaction is excluded.
- `does_not_apply`: the action is another action. The text excludes only a loan that the institution originated or purchased.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)"
    quote: "Excluded transactions. The requirements of this part do not apply to:"
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)(1)"
    quote: "A closed-end mortgage loan or open-end line of credit originated or purchased by a financial institution acting in a fiduciary capacity;"
outcomes: [applies, does_not_apply]
```

### HMDA-EXCL-UNIMPROVED-LAND

Is the loan secured by a lien on unimproved land? The rule runs when the case records it.

- `applies`: the transaction is excluded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)"
    quote: "Excluded transactions. The requirements of this part do not apply to:"
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)(2)"
    quote: "A closed-end mortgage loan or open-end line of credit secured by a lien on unimproved land;"
outcomes: [applies]
```

### HMDA-EXCL-TEMPORARY-FINANCING

Is the loan temporary financing? The rule runs when the case records it. The case records the judgment.

- `applies`: the transaction is excluded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)"
    quote: "Excluded transactions. The requirements of this part do not apply to:"
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)(3)"
    quote: "(3) Temporary financing; (4) The purchase of an interest in a pool"
outcomes: [applies]
```

### HMDA-EXCL-POOL-INTEREST-PURCHASE

Is the transaction the purchase of an interest in a pool of loans? The rule runs when the case records it.

- `applies`: the action is a purchase. The transaction is excluded.
- `does_not_apply`: the action is not a purchase. The text excludes only a purchase.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)"
    quote: "Excluded transactions. The requirements of this part do not apply to:"
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)(4)"
    quote: "The purchase of an interest in a pool of closed-end mortgage loans or open-end lines of credit;"
outcomes: [applies, does_not_apply]
```

### HMDA-EXCL-SERVICING-RIGHTS-PURCHASE

Is the transaction a purchase of only the right to service loans? The rule runs when the case records it.

- `applies`: the action is a purchase. The transaction is excluded.
- `does_not_apply`: the action is not a purchase. The text excludes only a purchase.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)"
    quote: "Excluded transactions. The requirements of this part do not apply to:"
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)(5)"
    quote: "The purchase solely of the right to service closed-end mortgage loans or open-end lines of credit;"
outcomes: [applies, does_not_apply]
```

### HMDA-EXCL-MERGER-ACQUISITION-PURCHASE

Did the institution purchase the loan as part of a merger or an acquisition? The rule runs when the case records it.

- `applies`: the action is a purchase. The transaction is excluded.
- `does_not_apply`: the action is not a purchase. The text excludes only a purchase.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)"
    quote: "Excluded transactions. The requirements of this part do not apply to:"
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)(6)"
    quote: "The purchase of closed-end mortgage loans or open-end lines of credit as part of a merger or acquisition, or as part of the acquisition of all of the assets and liabilities of a branch office as defined in § 1003.2(c);"
outcomes: [applies, does_not_apply]
```

### HMDA-EXCL-AMOUNT

Is the total dollar amount of the transaction less than $500? The rule runs when it is.

- `applies`: the transaction is excluded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)"
    quote: "Excluded transactions. The requirements of this part do not apply to:"
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)(7)"
    quote: "A closed-end mortgage loan or open-end line of credit, or an application for a closed-end mortgage loan or open-end line of credit, for which the total dollar amount is less than $500;"
outcomes: [applies]
```

### HMDA-EXCL-PARTIAL-INTEREST-PURCHASE

Is the transaction the purchase of a partial interest in a loan? The rule runs when the case records it.

- `applies`: the action is a purchase. The transaction is excluded.
- `does_not_apply`: the action is not a purchase. The text excludes only a purchase.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)"
    quote: "Excluded transactions. The requirements of this part do not apply to:"
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)(8)"
    quote: "The purchase of a partial interest in a closed-end mortgage loan or open-end line of credit;"
outcomes: [applies, does_not_apply]
```

### HMDA-EXCL-AGRICULTURAL

Is the loan used primarily for agricultural purposes? The rule runs when the case records that it is. The case records the judgment. If the purpose is not decided, HMDA-COVERAGE sends the loan to a reviewer.

- `applies`: the transaction is excluded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)"
    quote: "Excluded transactions. The requirements of this part do not apply to:"
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)(9)"
    quote: "A closed-end mortgage loan or open-end line of credit used primarily for agricultural purposes;"
outcomes: [applies]
```

### HMDA-EXCL-BUSINESS

Does the business-purpose exclusion apply? The rule runs when the case records a primarily business or commercial purpose.

- `applies`: the loan is not a home purchase loan, a home improvement loan or a refinancing. The transaction is excluded.
- `does_not_apply`: the loan purpose is home purchase, home improvement, refinancing or cash-out refinancing. The loan stays in scope.

If the loan purpose is not recorded, the rule gives no result and HMDA-COVERAGE gives `unable_to_determine`.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)(10)"
    quote: "A closed-end mortgage loan or open-end line of credit that is or will be made primarily for a business or commercial purpose, unless the closed-end mortgage loan or open-end line of credit is a home improvement loan under § 1003.2(i), a home purchase loan under § 1003.2(j), or a refinancing under § 1003.2(p);"
  - source: ecfr-12-cfr-1003-2-2026-10-07
    cite: "12 CFR 1003.2(p)"
    quote: "Refinancing means a closed-end mortgage loan or an open-end line of credit in which a new, dwelling-secured debt obligation satisfies and replaces an existing, dwelling-secured debt obligation by the same borrower."
outcomes: [applies, does_not_apply]
```

### HMDA-EXCL-VOLUME

Did the institution make fewer originations than the exclusion allows? The rule uses the count for the credit structure of the loan: closed-end or open-end. The rule runs when one of the two preceding calendar years is below the count.

- `applies`: fewer than 25 closed-end mortgage loans, or fewer than 200 open-end lines of credit, in one of the two years. The transaction is excluded.

If the counts are not recorded, the rule gives no result and HMDA-COVERAGE gives `unable_to_determine`.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)(11)"
    quote: "A closed-end mortgage loan, if the financial institution originated fewer than 25 closed-end mortgage loans in either of the two preceding calendar years;"
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)(12)"
    quote: "An open-end line of credit, if the financial institution originated fewer than 200 open-end lines of credit in either of the two preceding calendar years;"
outcomes: [applies]
```

### HMDA-EXCL-NY-SUPPLEMENTAL-CONSOLIDATION

Is the transaction new funds in advance of a New York consolidation agreement? The rule runs when the case records it. The exclusion also needs the final action on the consolidation in the same calendar year as the final action on the new funds.

- `applies`: the case records that both final actions are in the same calendar year. The transaction is excluded.
- `does_not_apply`: the case records that they are in different years.
- `unable_to_determine`: the case does not record it. HMDA-COVERAGE then gives `unable_to_determine`, unless another exclusion applies.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)(13)"
    quote: "A transaction that provided or, in the case of an application, proposed to provide new funds to the applicant or borrower in advance of being consolidated in a New York State consolidation, extension, and modification agreement classified as a supplemental mortgage under New York Tax Law section 255; the transaction is excluded only if final action on the consolidation was taken in the same calendar year as final action on the new funds transaction."
outcomes: [applies, does_not_apply, unable_to_determine]
```

### HMDA-COVERAGE

When no exclusion applies, is the transaction a covered loan? The rule runs after the institution test and the dwelling test.

- `applies`: each exclusion is tested and none applies. The transaction is a covered loan.
- `unable_to_determine`: a fact that an exclusion needs is not recorded.
- `review_required`: each needed fact is recorded, but the case records that the agricultural purpose or the business purpose is not decided. The loan is potentially covered.

The business purpose does not change coverage for a home purchase, home improvement, refinancing or cash-out refinancing loan. For these purposes, a business purpose that is not recorded or not decided does not stop the result `applies`.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-2-2026-10-07
    cite: "12 CFR 1003.2(e)"
    quote: "Covered loan means a closed-end mortgage loan or an open-end line of credit that is not an excluded transaction under § 1003.3(c)."
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)"
    quote: "Excluded transactions. The requirements of this part do not apply to:"
outcomes: [applies, unable_to_determine, review_required]
```

### HMDA-ACTION

Are the action taken and its date recorded correctly?

- `satisfied`: the loan is a purchased loan, and the action and its date are recorded. For each other action, the application date is also recorded, and the action date is on or after it.
- `not_satisfied`: the action date is before the application date. Then one of the two dates is not the date that the text asks for.
- `unable_to_determine`: the loan is not a purchased loan, and the application date is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(8)(i)"
    quote: "The action taken by the financial institution, recorded as one of the following:"
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(8)(ii)"
    quote: "The date of the action taken by the financial institution."
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(1)(ii)"
    quote: "Except for purchased covered loans, the date the application was received or the date shown on the application form."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### HMDA-RATE-SPREAD

Is the reported rate spread the APR minus the APOR?

The item exists for an originated loan and for an application that is approved but not accepted. A preapproval request that is approved but not accepted is such an application. The loan must be subject to Regulation Z. Assumptions, purchased loans and reverse mortgages are outside the item. If the case does not record that the loan is outside Regulation Z, an assumption or a reverse mortgage, the item exists.

- `satisfied`: the reported rate spread is equal to the APR minus the APOR.
- `not_satisfied`: the two values are different, or a rate spread is reported where the item does not exist.
- `unable_to_determine`: the item exists, and the APR, the APOR or the reported rate spread is not recorded.
- `does_not_apply`: the item does not exist and no rate spread is reported. It also applies when a valid partial exemption removes the item and no rate spread is reported.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(12)(i)"
    quote: "For covered loans and applications that are approved but not accepted, and that are subject to Regulation Z, 12 CFR part 1026, other than assumptions, purchased covered loans, and reverse mortgages, the difference between the covered loan's annual percentage rate and the average prime offer rate for a comparable transaction as of the date the interest rate is set."
  - source: ecfr-12-cfr-1003-2-2026-10-07
    cite: "12 CFR 1003.2(b)(2)"
    quote: "is an application under this section if the request is reviewed under a program in which the financial institution, after a comprehensive analysis of the creditworthiness of the applicant, issues a written commitment to the applicant"
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(d)(1)(iii)"
    quote: "Optional data means the data identified in § 1003.4(a)(1)(i), (a)(9)(i), and (a)(12), (15) through (30), and (32) through (38)."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### HMDA-PARTIAL-EXEMPTION

Is the claimed partial exemption valid? The rule runs when the case records a claim.

The exemption is for an insured depository institution or an insured credit union that originated fewer than 500 loans of the credit structure in each of the two preceding calendar years. The poor CRA rating of 1003.3(d)(6) removes the exemption of an insured depository institution only. It does not apply to an insured credit union.

- `satisfied`: the institution type and the counts permit the exemption. For an insured depository institution, the case also records that it does not have the poor CRA rating.
- `not_satisfied`: the institution is of another type, one count is 500 or more, or an insured depository institution has the poor CRA rating.
- `unable_to_determine`: no recorded fact removes the exemption, and the institution type, the counts or, for an insured depository institution, the CRA rating is not recorded.

If the exemption is not `satisfied`, the optional data stay required.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(d)(2)"
    quote: "an insured depository institution or insured credit union that, in each of the two preceding calendar years, originated fewer than 500 closed-end mortgage loans that are not excluded from this part pursuant to paragraphs (c)(1) through (10) or paragraph (c)(13) of this section is not required to collect, record, or report optional data"
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(d)(3)"
    quote: "an insured depository institution or insured credit union that, in each of the two preceding calendar years, originated fewer than 500 open-end lines of credit that are not excluded from this part pursuant to paragraphs (c)(1) through (10) of this section is not required to collect, record, or report optional data"
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(d)(6)"
    quote: "Paragraphs (d)(2) and (3) of this section do not apply to an insured depository institution that, as of the preceding December 31, had received a rating of “needs to improve record of meeting community credit needs” during each of its two most recent examinations or a rating of “substantial noncompliance in meeting community credit needs” on its most recent examination"
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(d)(1)(iii)"
    quote: "Optional data means the data identified in § 1003.4(a)(1)(i), (a)(9)(i), and (a)(12), (15) through (30), and (32) through (38)."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```
