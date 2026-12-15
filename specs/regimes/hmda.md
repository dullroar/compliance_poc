---
gist: "Read me when: you change the HMDA evaluator, its tests, its response templates or its prompt."
regime: hmda
prefix: HMDA
title: Home Mortgage Disclosure Act (Regulation C)
revision: 3
---

# Home Mortgage Disclosure Act (Regulation C) - regime specification

## Current register evidence

The current review matches institution, reporting year, application and
request before comparing register evidence. A locked register keeps its exact
original record. A documented and independently approved originator correction
is a linked amendment proposal for a locked register. An editable draft may
propose a successor with the same lineage. The responsible person is the
person supported at the action event, not merely the current assignee. A
recorded time is not the action time. Conflicting assignments require review.
Purchased loans and organizations retain their own scope and evidence rules.

Select the filing instructions by reporting year and verify their acquired
object. The guide's presence does not prove all code-list parity or filing
readiness. D13 describes a synthetic institution-year draft and D14 describes
correction practice. A policy row does not establish real reporter coverage or
extend a legal source beyond its dated window. D09 escrow support remains a
separate decision from qualified mortgage and HMDA reporting.

## Scope

The evaluator reviews one application, origination or purchase of a loan. It decides:

- whether Regulation C applies to the institution, as the case records it;
- whether a lien on a dwelling secures the loan;
- whether an excluded transaction of 12 CFR 1003.3(c) applies;
- for a covered loan, and for a loan that is potentially covered: the action taken and its date, the rate spread, a claimed partial exemption, and the items of the loan/application register.

The facts come from the case. The evaluator does not read documents. A fact that is not recorded is never compliance.

The coverage tests run in this order: the institution, the dwelling, the excluded transactions. A failed institution test or dwelling test ends the review. One excluded transaction is enough to end the review, also when other facts are missing.

The pinned sources are 12 CFR 1003.2, 1003.3 and 1003.4, appendices B and C to part 1003, and Supplement I to part 1003 (the official interpretations), in `compliance_mcp/hmda/pack/sources/`.

The amount of $500, the counts of 25 and 200 originations and the partial exemption limit of 500 are in the quoted regulation text. The pack files repeat them. They are not institution policy requirements.

## Out of scope

- Fair lending analysis of the reported data.
- Filing and publication of the register (12 CFR 1003.5 and 1003.6). The pack does not pin them.
- The FFIEC Filing Instructions Guide. The pack does not pin it.
- CRA data reporting.
- Funds pricing, loan servicing and the general ledger.
- Duties of the pinned sections that the evaluator does not decide today. The issue file `specs/regimes/issues/hmda.md` lists them.

## Compliance result and classification

The classification follows HMDA-COVERAGE: Covered, Not Covered, Potentially Covered or Unable To Determine. The compliance result follows the rule outcomes of the reporting checks.

- **S-1:** HMDA-COVERAGE is the coverage rule of this regime. When a rule is `not_satisfied` and HMDA-COVERAGE or a fact that it needs is `unable_to_determine`, the compliance result is "Potential Issue" and the status is "Unable To Determine". It is not "Non-Compliant". A recorded failure is a violation only when the record shows that the duty exists. The failure stays in the rule results.
- **S-3:** This regime has no requirement with the mark P or S. Each requirement has the basis `regulatory`. S-3 does not apply.
- When coverage is confirmed (Covered) and a rule is `not_satisfied`, the result is "Non-Compliant". When no rule is `not_satisfied` and a rule is `unable_to_determine`, the result is "Potential Issue". Otherwise the result is "Compliant".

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
- `review_required`: the action is another action, for example an application that is denied or withdrawn. The sources do not say if the exclusion reaches an application. HMDA-COVERAGE then gives `review_required` and the loan is potentially covered, unless another exclusion applies or a coverage fact is not recorded. The message names both readings.

Reading 1 (structural): 1003.2(b)(1) defines an application as a request for a covered loan, and 1003.2(e) says that a covered loan is not an excluded transaction. A request for an excluded loan is then not an application. Comment 3(c)(11)-1 reads a loan exclusion to hold applications.

Reading 2 (textual): the words "originated or purchased" in 1003.3(c)(1) limit the exclusion, and comment 3(c)(1)-1 does not speak of applications. 1003.3(c)(7) names an application where it means one. An application that the institution took as a fiduciary then stays covered.

Counsel decides between the readings (see the issue file).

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
  - source: ecfr-12-cfr-1003-2-2026-10-07
    cite: "12 CFR 1003.2(b)(1)"
    quote: "Application means an oral or written request for a covered loan that is made in accordance with procedures used by a financial institution for the type of credit requested."
  - source: ecfr-12-cfr-1003-2-2026-10-07
    cite: "12 CFR 1003.2(e)"
    quote: "Covered loan means a closed-end mortgage loan or an open-end line of credit that is not an excluded transaction under § 1003.3(c)."
  - source: ecfr-12-cfr-1003-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1003, comment 3(c)(1)-1"
    quote: "Section 1003.3(c)(1) provides that a closed-end mortgage loan or an open-end line of credit originated or purchased by a financial institution acting in a fiduciary capacity is an excluded transaction. A financial institution acts in a fiduciary capacity if, for example, the financial institution acts as a trustee."
  - source: ecfr-12-cfr-1003-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1003, comment 3(c)(11)-1"
    quote: "However, the closed-end mortgage loans that the bank originated or purchased, or for which it received applications, during 2018 are excluded transactions under § 1003.3(c)(11) and need not be reported."
outcomes: [applies, review_required]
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
  - source: ecfr-12-cfr-1003-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1003, comment 3(c)(2)-1"
    quote: "A loan or line of credit is secured by a lien on unimproved land if the loan or line of credit is secured by vacant or unimproved property, unless the institution knows, based on information that it receives from the applicant or borrower at the time the application is received or the credit decision is made, that the proceeds of that loan or credit line will be used within two years after closing or account opening to construct a dwelling on, or to purchase a dwelling to be placed on, the land."
outcomes: [applies]
```

### HMDA-EXCL-TEMPORARY-FINANCING

Is the loan temporary financing? The rule runs when the case records it. The case records the judgment.

- `applies`: the transaction is excluded.

A construction loan that converts to permanent financing from the same lender is not temporary financing (comment 3(c)(3)-1.iv). A short term does not make a loan temporary financing.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)"
    quote: "Excluded transactions. The requirements of this part do not apply to:"
  - source: ecfr-12-cfr-1003-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1003, comment 3(c)(3)-1"
    quote: "A loan or line of credit is considered temporary financing and excluded under § 1003.3(c)(3) if the loan or line of credit is designed to be replaced by separate permanent financing extended by any financial institution to the same borrower at a later time."
  - source: ecfr-12-cfr-1003-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1003, comment 3(c)(3)-1.iv"
    quote: "The loan automatically will convert to permanent financing extended to the same borrower with Lender A once the construction phase is complete. Under § 1003.3(c)(3), the loan is not designed to be replaced by separate permanent financing extended to the same borrower, and therefore the temporary financing exclusion does not apply."
  - source: ecfr-12-cfr-1003-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1003, comment 3(c)(3)-2"
    quote: "A construction-only loan or line of credit is considered temporary financing and excluded under § 1003.3(c)(3) if the loan or line of credit is extended to a person exclusively to construct a dwelling for sale."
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

Is the loan used primarily for agricultural purposes? Comment 3(c)(9)-1 gives two prongs. Either prong excludes the loan:

- the funds of the loan are used primarily for agricultural purposes (the use of the funds); or
- the loan is secured by a dwelling that is located on real property that is used primarily for agricultural purposes, for example a farm (the property).

The case records the judgment for each prong. The rule runs when the case records that one prong is met. If the purpose is not decided, HMDA-COVERAGE sends the loan to a reviewer. A prong that is not recorded gives `unable_to_determine` when no other prong is met. The property prong is a fact of the institution (route `refer`).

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
  - source: ecfr-12-cfr-1003-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1003, comment 3(c)(9)-1"
    quote: "A loan or line of credit is used primarily for agricultural purposes if its funds will be used primarily for agricultural purposes, or if the loan or line of credit is secured by a dwelling that is located on real property that is used primarily for agricultural purposes ( e.g., a farm)."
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
- `review_required`: each needed fact is recorded, but the case records that the agricultural purpose or the business purpose is not decided, or HMDA-EXCL-FIDUCIARY-CAPACITY gives `review_required`. The loan is potentially covered (status Review Required, result Potential Issue), and the register checks run. Another exclusion that applies still gives Not Covered. A coverage fact that is not recorded still gives `unable_to_determine`.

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
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)(1)"
    quote: "(1) A closed-end mortgage loan or open-end line of credit originated or purchased by a financial institution acting in a fiduciary capacity;"
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)(4)"
    quote: "(4) The purchase of an interest in a pool of closed-end mortgage loans or open-end lines of credit;"
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)(5)"
    quote: "(5) The purchase solely of the right to service closed-end mortgage loans or open-end lines of credit;"
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)(6)"
    quote: "(6) The purchase of closed-end mortgage loans or open-end lines of credit as part of a merger or acquisition, or as part of the acquisition of all of the assets and liabilities of a branch office as defined in § 1003.2(c);"
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)(8)"
    quote: "(8) The purchase of a partial interest in a closed-end mortgage loan or open-end line of credit;"
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)(9)"
    quote: "(9) A closed-end mortgage loan or open-end line of credit used primarily for agricultural purposes;"
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)(10)"
    quote: "(10) A closed-end mortgage loan or open-end line of credit that is or will be made primarily for a business or commercial purpose, unless the closed-end mortgage loan or open-end line of credit is a home improvement loan under § 1003.2(i), a home purchase loan under § 1003.2(j), or a refinancing under § 1003.2(p);"
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)(11)"
    quote: "(11) A closed-end mortgage loan, if the financial institution originated fewer than 25 closed-end mortgage loans in either of the two preceding calendar years; a financial institution may collect, record, report, and disclose information, as described in §§ 1003.4 and 1003.5, for such an excluded closed-end mortgage loan as though it were a covered loan, provided that the financial institution complies with such requirements for all applications for closed-end mortgage loans that it receives, closed-end mortgage loans that it originates, and closed-end mortgage loans that it purchases that otherwise would have been covered loans during the calendar year during which final action is taken on the excluded closed-end mortgage loan;"
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)(13)"
    quote: "(13) A transaction that provided or, in the case of an application, proposed to provide new funds to the applicant or borrower in advance of being consolidated in a New York State consolidation, extension, and modification agreement classified as a supplemental mortgage under New York Tax Law section 255; the transaction is excluded only if final action on the consolidation was taken in the same calendar year as final action on the new funds transaction."
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)(2)"
    quote: "(2) A closed-end mortgage loan or open-end line of credit secured by a lien on unimproved land;"
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)(7)"
    quote: "(7) A closed-end mortgage loan or open-end line of credit, or an application for a closed-end mortgage loan or open-end line of credit, for which the total dollar amount is less than $500;"
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(c)(12)"
    quote: "(12) An open-end line of credit, if the financial institution originated fewer than 200 open-end lines of credit in either of the two preceding calendar years;"
outcomes: [applies, unable_to_determine, review_required]
```

### HMDA-ACTION

Are the action taken and its date recorded correctly?

- `satisfied`: the loan is a purchased loan, and the action and its date are recorded. For each other action, the application date is also recorded, and the action date is on or after it.
- `not_satisfied`: the action date is before the application date. Then one of the two dates is not the date that the text asks for.
- `unable_to_determine`: the loan is not a purchased loan, and the application date is not recorded.

The pinned text does not state the order of the two dates. The date order is a consistency check that this specification derives: an action on an application cannot come before the institution has the application. It is not a duty of the pinned text (see the issue "HMDA-ACTION date order").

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
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(8)"
    quote: "(8) The following information about the financial institution's action:"
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### HMDA-RATE-SPREAD

Is the reported rate spread the APR minus the APOR?

The item exists for an originated loan and for an application that is approved but not accepted. A preapproval request that is approved but not accepted is such an application. The loan must be subject to Regulation Z. Assumptions, purchased loans and reverse mortgages are outside the item. The case facts `subject_to_reg_z`, `assumption` and `reverse_mortgage` decide it. A fact that is not recorded leaves the item open: the item is not assumed to exist, and it is not assumed to be absent. The field is in `missing_facts`.

A primarily business or commercial purpose with `subject_to_reg_z` true is a conflict. A loan that is primarily for a business or commercial purpose is not subject to Regulation Z (comments 3(c)(10)-2 and 4(a)(22)-1). The item is open, and the reason names both facts.

- `satisfied`: the item exists, and the reported rate spread is equal to the APR minus the APOR.
- `not_satisfied`: the item exists and the two values are different, or the item does not exist and a rate spread is reported. With a valid partial exemption and a wrong reported rate spread, the result is `not_satisfied` also, and item 12 has the same result.
- `unable_to_determine`: a fact that decides if the item exists is not recorded, or the facts conflict, or the item exists and the APR, the APOR or the reported rate spread is not recorded.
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
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(12)"
    quote: "(12)(i) For covered loans and applications that are approved but not accepted, and that are subject to Regulation Z, 12 CFR part 1026, other than assumptions, purchased covered loans, and reverse mortgages, the difference between the covered loan's annual percentage rate and the average prime offer rate for a comparable transaction as of the date the interest rate is set."
  - source: ecfr-12-cfr-1003-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1003, comment 3(c)(10)-2"
    quote: "If a closed-end mortgage loan or an open-end line of credit is deemed to be primarily for a business, commercial, or organizational purpose under Regulation Z, 12 CFR 1026.3(a) and its related commentary, then the loan or line of credit also is deemed to be primarily for a business or commercial purpose under § 1003.3(c)(10)."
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
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(d)"
    quote: "(d) Partially exempt transactions. (1) For purposes of this paragraph (d), the following definitions apply:"
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### HMDA-LAR-ITEMS

The loan/application register: are all items of 1003.4(a) that apply reported correctly? The rule counts the results of the 38 items. It runs for a covered loan and for a loan that is potentially covered.

- `satisfied`: no item is not satisfied, and no item is open.
- `not_satisfied`: one item or more is not satisfied.
- `unable_to_determine`: no item is not satisfied, and one item or more is open.

These rules apply to each item requirement `HMDA-LAR-01` to `HMDA-LAR-38`:

- The values are the facts `lar` of the case. The facts `lar_context` say which items apply.
- An item gives a rule result only when it is not satisfied or open. A satisfied item, an item that does not apply and an exempt item show only in the item list and in the counts.
- `not_satisfied`: the item applies, and a value is not valid. A value of "not applicable" for an item that applies is not valid, unless the requirement of the item permits it. Items 9, 10 (age and income), 22, 25, 33 and 34 permit it in the cases that their requirements name. A "not applicable" report is `satisfied` when the case records the fact that decides it, and the fact shows the named case. It is `not_satisfied` when the fact shows that the item applies. If the fact is not recorded, the item is open. A value that is not valid gives `not_satisfied`, also when other facts are missing.
- `unable_to_determine`: the item applies and a value is not recorded, or a fact that decides if the item applies is not recorded.
- The items 1 (identifier only), 9 (street address only), 12, 15 to 30 and 32 to 38 are optional data. When HMDA-PARTIAL-EXEMPTION is `satisfied`, an optional item is exempt. When it is not, the item stays required.
- A request for a preapproval that did not result in a loan, and was denied or approved but not accepted, is reported in the same items as an application, as each requirement says.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a), data to collect"
    quote: "A financial institution shall collect data regarding applications for covered loans that it receives, covered loans that it originates, and covered loans that it purchases for each calendar year."
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a), items of data"
    quote: "Except as provided in § 1003.3(d), the data collected shall include the following items:"
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### HMDA-LAR-01

Item 1, the loan identifier. The date of the application is part of 1003.4(a)(1) also; HMDA-ACTION decides it.

A universal loan identifier (ULI) has only letters and numerals. It is an LEI of 20 characters, then up to 23 more characters, then a check digit of 2 characters. The check digit is two numerals, and it must be correct by the method of appendix C. A ULI whose last two characters are not both numerals is not valid, also when the validation procedure of appendix C gives 1. When the partial exemption is valid and no ULI is recorded, a non-universal loan identifier (NULI) of 1 to 22 letters and numerals is accepted. A NULI without a valid partial exemption is not valid (`not_satisfied`). When the case does not record whether the partial exemption is valid, the item is open.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(1)(i)"
    quote: "A universal loan identifier (ULI) or, for a partially exempt transaction under § 1003.3(d), either a ULI or a non-universal loan identifier (NULI) as described in § 1003.3(d)(5) for the covered loan or application that can be used to identify and retrieve the covered loan or application file."
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(1)(i)(B)"
    quote: "Follows the LEI with up to 23 additional characters to identify the covered loan or application, which:"
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(1)(i)(C)"
    quote: "Ends with a two-character check digit, as prescribed in appendix C to this part."
  - source: ecfr-12-cfr-1003-appendix-c-2026-10-07
    cite: "12 CFR part 1003 Appendix C, example"
    quote: "For example, assume the LEI for a financial institution is 10Bx939c5543TqA1144M and the financial institution assigned the following string of characters to identify the covered loan: 999143X."
  - source: ecfr-12-cfr-1003-appendix-c-2026-10-07
    cite: "12 CFR part 1003 Appendix C, check digit validation"
    quote: "If the result is 1, the ULI does not contain transcription errors."
  - source: ecfr-12-cfr-1003-3-2026-10-07
    cite: "12 CFR 1003.3(d)(5)"
    quote: "The NULI must be composed of up to 22 characters to identify the covered loan or application, which:"
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(1)"
    quote: "(1)(i) A universal loan identifier (ULI) or, for a partially exempt transaction under § 1003.3(d), either a ULI or a non-universal loan identifier (NULI) as described in § 1003.3(d)(5) for the covered loan or application that can be used to identify and retrieve the covered loan or application file. Except for a purchased covered loan or application described in paragraphs (a)(1)(i)(D) and (E) of this section or a partially exempt transaction for which a NULI is assigned and reported under § 1003.3(d), the financial institution shall assign and report a ULI that:"
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-02

Item 2, insurance or guarantee. The value is one of: not insured or guaranteed, FHA, VA, or RHS or FSA.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(2)"
    quote: "Whether the covered loan is, or in the case of an application would have been, insured by the Federal Housing Administration, guaranteed by the Department of Veterans Affairs, or guaranteed by the Rural Housing Service or the Farm Service Agency."
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-03

Item 3, loan purpose. The value is one of: home purchase, home improvement, refinancing, cash-out refinancing, or other. It must be equal to the loan purpose of the case, when the case records one.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(3)"
    quote: "Whether the covered loan is, or the application is for, a home purchase loan, a home improvement loan, a refinancing, a cash-out refinancing, or for a purpose other than home purchase, home improvement, refinancing, or cash-out refinancing."
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-04

Item 4, preapproval. The value is "requested" or "not requested". "Not applicable" is not valid. "Not requested" is not valid when the action taken is a denied preapproval request or a preapproval request approved but not accepted.

"Requested" is not valid when the case records one of these facts (1003.2(b)(2), the second sentence of 1003.4(a), comment 4(a)(4)-2):

- the loan purpose is not home purchase;
- the credit structure is an open-end line of credit;
- the loan is a reverse mortgage (`reverse_mortgage` is true);
- the dwelling is a multifamily dwelling (`lar_context.is_multifamily` is true);
- the action taken is `purchased`;
- the action taken is `denied`, `withdrawn` or `closed_incomplete`. These are actions on an application, not on a preapproval request. A preapproval request is collected only when the action is `preapproval_denied`, `preapproval_approved_not_accepted` or `originated`.

The value "requested" with a fact that is not recorded, and that would make it not valid, leaves the item open. The field is in `missing_facts`.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(4)"
    quote: "Whether the application or covered loan involved a request for a preapproval of a home purchase loan under a preapproval program."
  - source: ecfr-12-cfr-1003-2-2026-10-07
    cite: "12 CFR 1003.2(b)(2)"
    quote: "A request for preapproval for a home purchase loan, other than a home purchase loan that will be an open-end line of credit, a reverse mortgage, or secured by a multifamily dwelling, is an application under this section"
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)"
    quote: "A financial institution shall collect data regarding requests under a preapproval program, as defined in § 1003.2(b)(2), only if the preapproval request is denied, is approved by the financial institution but not accepted by the applicant, or results in the origination of a home purchase loan."
  - source: ecfr-12-cfr-1003-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1003, comment 4(a)(4)-2"
    quote: "A financial institution reports that the application or covered loan did not involve a preapproval request for a purchased covered loan; an application or covered loan for any purpose other than a home purchase loan; an application for a home purchase loan or a covered loan that is a home purchase loan secured by a multifamily dwelling; an application or covered loan that is an open-end line of credit or a reverse mortgage; or an application that is denied, withdrawn by the applicant, or closed for incompleteness."
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-05

Item 5, construction method. The value is "site-built" or "manufactured home". It must agree with `lar_context.is_manufactured_home`, when the case records that fact.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(5)"
    quote: "Whether the construction method for the dwelling related to the property identified in paragraph (a)(9) of this section is site-built or a manufactured home."
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-06

Item 6, occupancy. The value is one of: principal residence, second residence, or investment property.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(6)"
    quote: "Whether the property identified in paragraph (a)(9) of this section is or will be used by the applicant or borrower as a principal residence, as a second residence, or as an investment property."
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-07

Item 7, amount. The value is a number greater than zero, equal to the amount of the case. The case supplies the amount that 1003.4(a)(7)(i) to (iii) asks for.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(7)"
    quote: "The amount of the covered loan or the amount applied for, as applicable."
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-08

Item 8, action taken and date. The result of the item is the result of HMDA-ACTION: `not_satisfied` and `unable_to_determine` are the same for the two rules.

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
    cite: "12 CFR 1003.4(a)(8)"
    quote: "(8) The following information about the financial institution's action:"
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-09

Item 9, property location.

- The street address is required. It is optional data.
- State, county and census tract are required when the property is in an MSA or MD in which the institution has a home or branch office, or when the institution must report CRA data on small business, small farm and community development lending (`lar_context.subject_to_cra_data_reporting`). If the first fact is false and the CRA fact is not recorded, the item is open.
- The institution is not a bank, savings association or credit union. It can be a financial institution only as a nondepository institution (1003.2(g)(2)). So the deemed branch office of 1003.2(c)(2) counts for `lar_context.property_in_msa_with_office`: an MSA or MD with five or more covered loans of the institution in the preceding calendar year (applications received, originations and purchases) is an MSA or MD with a branch office. Paragraph 1003.4(e) applies only to banks and savings associations, so it does not apply.
- The census tract is required only in a county with a population of more than 30,000.
- The state is a code of 2 letters. The census tract is a code of 11 digits.
- "Not applicable" is not valid for a part that is required, except in the cases below.
- Street address: "not applicable" is valid when the property address is not known (`lar_context.property_address_known` is false), for example when the property had no address at closing, or when the applicant did not give it before the application was denied, withdrawn or closed for incompleteness (comment 4(a)(9)(i)-3). When the fact is true, "not applicable" is not valid. If the fact is not recorded and the value is "not applicable", the item is open.
- State, county and census tract: for an application, "not applicable" is valid for a part that was not known before the application was denied, withdrawn or closed for incompleteness (`lar_context.property_location_known` is false; comments 4(a)(9)(ii)(A)-1, (B)-2 and (C)-2). When the site of a manufactured home is not identified, "not applicable" is valid for the whole item (comment 4(a)(9)-5). When the fact is true, "not applicable" is not valid for a part that is required. If the fact is not recorded and the value is "not applicable", the item is open.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1003, comment 4(a)(9)(i)-3"
    quote: "A financial institution complies with § 1003.4(a)(9)(i) by reporting that the requirement is not applicable if the property address of the property securing the covered loan is not known."
  - source: ecfr-12-cfr-1003-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1003, comment 4(a)(9)(ii)(A)-1"
    quote: "When reporting an application, a financial institution complies with § 1003.4(a)(9)(ii)(A) by reporting that the requirement is not applicable if the State in which the property is located was not known before the application was denied, withdrawn, or closed for incompleteness."
  - source: ecfr-12-cfr-1003-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1003, comment 4(a)(9)(ii)(B)-2"
    quote: "When reporting an application, a financial institution complies with § 1003.4(a)(9)(ii)(B) by reporting that the requirement is not applicable if the county in which the property is located was not known before the application was denied, withdrawn, or closed for incompleteness."
  - source: ecfr-12-cfr-1003-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1003, comment 4(a)(9)(ii)(C)-2"
    quote: "When reporting an application, a financial institution complies with § 1003.4(a)(9)(ii)(C) by reporting that the requirement is not applicable if the census tract in which the property is located was not known before the application was denied, withdrawn, or closed for incompleteness."
  - source: ecfr-12-cfr-1003-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1003, comment 4(a)(9)-5"
    quote: "If the site of a manufactured home has not been identified, a financial institution complies by reporting that the information required by § 1003.4(a)(9) is not applicable."
  - source: ecfr-12-cfr-1003-2-2026-10-07
    cite: "12 CFR 1003.2(c)(2)"
    quote: "A for-profit mortgage-lending institution (other than a bank, savings association, or credit union) is also deemed to have a branch office in an MSA or in an MD, if, in the preceding calendar year, it received applications for, originated, or purchased five or more covered loans related to property located in that MSA or MD, respectively."
  - source: ecfr-12-cfr-1003-2-2026-10-07
    cite: "12 CFR 1003.2(g)(2)"
    quote: "Nondepository financial institution means a for-profit mortgage-lending institution (other than a bank, savings association, or credit union) that:"
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(9)(i)"
    quote: "(9) The following information about the location of the property securing the covered loan or, in the case of an application, proposed to secure the covered loan: (i) The property address; and"
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(9)(ii)(B)"
    quote: "(ii) If the property is located in an MSA or MD in which the financial institution has a home or branch office, or if the institution is subject to paragraph (e) of this section, the location of the property by: (A) State; (B) County; and"
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(9)(ii)"
    quote: "If the property is located in an MSA or MD in which the financial institution has a home or branch office, or if the institution is subject to paragraph (e) of this section, the location of the property by:"
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(9)(ii)(C)"
    quote: "Census tract if the property is located in a county with a population of more than 30,000 according to the most recent decennial census conducted by the U.S. Census Bureau."
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(9)"
    quote: "The following information about the location of the property securing the covered loan or, in the case of an application, proposed to secure the covered loan:"
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(e)"
    quote: "shall also collect the information required by paragraph (a)(9)(ii) of this section for property located outside MSAs and MDs in which the institution has a home or branch office, or outside any MSA."
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(9)(ii)(A)"
    quote: "(ii) If the property is located in an MSA or MD in which the financial institution has a home or branch office, or if the institution is subject to paragraph (e) of this section, the location of the property by: (A) State;"
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-10

Item 10, applicant ethnicity, race, sex, age and income. The item checks the applicant and, when one is present, the first co-applicant.

Ethnicity, race and sex:

- The institution reports if they were collected by visual observation or surname (true or false). Data collected in this way use only the aggregate categories.
- A value is a category or subcategory of appendix B, or the text that the applicant gave. No more than five ethnicity entries and five race entries are permitted. An "Other" subcategory, or the American Indian or Alaska Native category, together with the text of the applicant for it, counts as one entry.
- "Information not provided" is not valid for an application taken in person. If `lar_context.application_mode` is not recorded and a value is "information not provided", the item is open.
- The application mode follows appendix B paragraph 3. An application by electronic media with a video component (for example, by video) is taken in person (`in_person`). An application by electronic media without a video component (for example, by facsimile) is accepted by mail (`mail`).
- If the case records that no co-applicant is present, the report must say that there is no co-applicant. A report that is not recorded leaves the item open. A co-applicant block is then not valid.
- For an absent co-applicant, whose information is not provided, the report is "information not provided by applicant in mail, internet, or telephone application" (appendix B paragraph 5). This report is valid for each application mode: `in_person`, `mail`, `internet` and `telephone`. The rule for an applicant in the bullet above does not apply to it. The case does not record that a co-applicant is absent, so the evaluator does not test that fact (see the issue "HMDA-LAR-10 appendix B duties not tested"). Appendix B paragraphs 12 and 13 stay open.
- "Not applicable" is valid for an applicant or co-applicant who is not a natural person (`lar_context.applicant_is_natural_person`, `lar_context.co_applicant_is_natural_person`), and then it is required: a block of ethnicity, race and sex is not valid. "Not applicable" is valid also for a purchased loan. For a natural person on another loan it is not valid. If the fact is not recorded and the value is "not applicable", the item is open.
- For a purchased loan, the institution need not collect the data. If it does not report them, it must report "not applicable". A value that is not recorded leaves the item open.

Age: a whole number of years from 0 to 150. It is required, except for a purchased loan. The age of the first co-applicant is reported when a co-applicant is present (comment 4(a)(10)(ii)-2). "Not applicable" is valid for a purchased loan, and for an applicant or co-applicant who is not a natural person, for example a corporation, partnership or trust (comment 4(a)(10)(ii)-4; `lar_context.applicant_is_natural_person`, `lar_context.co_applicant_is_natural_person`). For a natural person on another loan it is not valid. If the fact is not recorded and the value is "not applicable", the item is open.

Income: the gross annual income that the decision relied on. It is a number of thousands of dollars, rounded to the nearest thousand (comment 4(a)(10)(iii)-10: $35,500 is reported as 36). It has no lower limit: a negative number is a valid report. It is required when `lar_context.income_considered` is true, except for a purchased loan. When that fact is false, a reported income is not valid. For a loan that is not purchased, the item is open if the fact is not recorded.

Income "not applicable" is valid in these cases:

- The loan is secured by a multifamily dwelling, or the application is proposed to be secured by one (`lar_context.is_multifamily` is true; comment 4(a)(10)(iii)-8).
- The loan is to the employee of the institution, or the application is from one (`lar_context.loan_to_employee` is true; comment 4(a)(10)(iii)-3).
- The applicant or co-applicant is not a natural person (comment 4(a)(10)(iii)-7).
- The credit decision did not or would not have considered income (`lar_context.income_considered` is false; comment 4(a)(10)(iii)-6).
- The loan is purchased, and the institution chooses not to report the income (comment 4(a)(10)(iii)-9).

When the fact that decides a case is false, "not applicable" is not valid. If the fact is not recorded and the value is "not applicable", the item is open.

For a purchased loan, an age or an income that is not recorded is not a finding. A value that is recorded must be valid.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1003, comment 4(a)(10)(ii)-2"
    quote: "If there is more than one co-applicant, the financial institution reports the age only for the first co-applicant listed on the application form."
  - source: ecfr-12-cfr-1003-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1003, comment 4(a)(10)(ii)-4"
    quote: "A financial institution complies with § 1003.4(a)(10)(ii) by reporting that the requirement is not applicable if the applicant or co-applicant is not a natural person (for example, a corporation, partnership, or trust)."
  - source: ecfr-12-cfr-1003-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1003, comment 4(a)(10)(iii)-3"
    quote: "A financial institution complies with § 1003.4(a)(10)(iii) by reporting that the requirement is not applicable for a covered loan to, or an application from, its employee to protect the employee's privacy"
  - source: ecfr-12-cfr-1003-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1003, comment 4(a)(10)(iii)-6"
    quote: "A financial institution complies with § 1003.4(a)(10)(iii) by reporting that the requirement is not applicable if the application did not or would not have required a credit decision that considered income under the financial institution's policies and procedures."
  - source: ecfr-12-cfr-1003-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1003, comment 4(a)(10)(iii)-7"
    quote: "A financial institution reports that the requirement is not applicable when the applicant or co-applicant is not a natural person"
  - source: ecfr-12-cfr-1003-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1003, comment 4(a)(10)(iii)-8"
    quote: "A financial institution complies with § 1003.4(a)(10)(iii) by reporting that the requirement is not applicable when the covered loan is secured by, or application is proposed to be secured by, a multifamily dwelling."
  - source: ecfr-12-cfr-1003-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1003, comment 4(a)(10)(iii)-9"
    quote: "A financial institution complies with § 1003.4(a)(10)(iii) by reporting that the requirement is not applicable when reporting a purchased covered loan for which the institution chooses not to report the income."
  - source: ecfr-12-cfr-1003-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1003, comment 4(a)(10)(iii)-10"
    quote: "A financial institution complies by reporting the dollar amount of the income in thousands, rounded to the nearest thousand ($500 rounds up to the next $1,000). For example, $35,500 is reported as 36."
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(10)(i)"
    quote: "Ethnicity, race, and sex, and whether this information was collected on the basis of visual observation or surname;"
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(10)(iii)"
    quote: "Except for covered loans or applications for which the credit decision did not consider or would not have considered income, the gross annual income relied on in making the credit decision"
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(b)(1)"
    quote: "A financial institution shall collect data about the ethnicity, race, and sex of the applicant or borrower as prescribed in appendix B to this part."
  - source: ecfr-12-cfr-1003-appendix-b-2026-10-07
    cite: "12 CFR part 1003 Appendix B, paragraph 3"
    quote: "If you accept an application through electronic media with a video component, you must treat the application as taken in person. If you accept an application through electronic media without a video component (for example, facsimile), you must treat the application as accepted by mail."
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(b)(2)"
    quote: "Ethnicity, race, sex, age, and income data may but need not be collected for covered loans purchased by a financial institution."
  - source: ecfr-12-cfr-1003-appendix-b-2026-10-07
    cite: "12 CFR part 1003 Appendix B, paragraph 5"
    quote: "If there are no co-applicants, you must report that there is no co-applicant. If there is more than one co-applicant, you must provide the ethnicity, race, and sex only for the first co-applicant listed on the collection form."
  - source: ecfr-12-cfr-1003-appendix-b-2026-10-07
    cite: "12 CFR part 1003 Appendix B, paragraph 6"
    quote: "When you purchase a covered loan and you choose not to report the applicant's or co-applicant's ethnicity, race, and sex, you must report that the requirement is not applicable."
  - source: ecfr-12-cfr-1003-appendix-b-2026-10-07
    cite: "12 CFR part 1003 Appendix B, paragraph 7"
    quote: "You must report that the requirement to report the applicant's or co-applicant's ethnicity, race, and sex is not applicable when the applicant or co-applicant is not a natural person"
  - source: ecfr-12-cfr-1003-appendix-b-2026-10-07
    cite: "12 CFR part 1003 Appendix B, paragraph 9.i"
    quote: "except that you must not report more than a total of five aggregate ethnicity categories and ethnicity subcategories combined."
  - source: ecfr-12-cfr-1003-appendix-b-2026-10-07
    cite: "12 CFR part 1003 Appendix B, paragraph 9.ii"
    quote: "the Other Hispanic or Latino subcategory and additional information provided by the applicant together constitute only one selection."
  - source: ecfr-12-cfr-1003-appendix-b-2026-10-07
    cite: "12 CFR part 1003 Appendix B, paragraph 9.iii"
    quote: "except that you must not report more than a total of five aggregate race categories and race subcategories combined."
  - source: ecfr-12-cfr-1003-appendix-b-2026-10-07
    cite: "12 CFR part 1003 Appendix B, paragraph 9.iv"
    quote: "If the applicant provides only a particular Asian race or Pacific Islander race in the space provided, you are permitted, but are not required, to report Other Asian or Other Pacific Islander, as applicable, in addition to reporting the particular Asian race or Pacific Islander race provided by the applicant."
  - source: ecfr-12-cfr-1003-appendix-b-2026-10-07
    cite: "12 CFR part 1003 Appendix B, paragraph 9.v"
    quote: "If the applicant provides only a particular American Indian or Alaska Native enrolled or principal tribe in the space provided, you are permitted, but are not required, to report American Indian or Alaska Native in addition to reporting the particular American Indian or Alaska Native enrolled or principal tribe provided by the applicant."
  - source: ecfr-12-cfr-1003-appendix-b-2026-10-07
    cite: "12 CFR part 1003 Appendix B, paragraph 10"
    quote: "When you collect an applicant's ethnicity, race, and sex on the basis of visual observation or surname, you must select from the following aggregate categories:"
  - source: ecfr-12-cfr-1003-appendix-b-2026-10-07
    cite: "12 CFR part 1003 Appendix B, paragraph 11"
    quote: "you must report “information not provided by applicant in mail, internet, or telephone application.”"
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(10)(ii)"
    quote: "(i) Ethnicity, race, and sex, and whether this information was collected on the basis of visual observation or surname; (ii) Age; and"
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(10)"
    quote: "(10) The following information about the applicant or borrower:"
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-11

Item 11, type of purchaser. It applies when the institution originated or purchased the loan and sold it in the same calendar year (`lar_context.sold_same_year`). The value is text that is not empty.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(11)"
    quote: "The type of entity purchasing a covered loan that the financial institution originates or purchases and then sells within the same calendar year."
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-12

Item 12, rate spread. The result of the item is the result of HMDA-RATE-SPREAD. When that rule gives `does_not_apply`, the item does not apply. With a valid partial exemption and a wrong reported rate spread, HMDA-RATE-SPREAD is `not_satisfied`, so item 12 is `not_satisfied` and not `exempt`. With a valid partial exemption and no reported rate spread, item 12 is `exempt`. A fact that decides if the item exists (`subject_to_reg_z`, `assumption`, `reverse_mortgage`) and is not recorded leaves the item open.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(12)(i)"
    quote: "For covered loans and applications that are approved but not accepted, and that are subject to Regulation Z, 12 CFR part 1026, other than assumptions, purchased covered loans, and reverse mortgages, the difference between the covered loan's annual percentage rate and the average prime offer rate for a comparable transaction as of the date the interest rate is set."
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(12)"
    quote: "(12)(i) For covered loans and applications that are approved but not accepted, and that are subject to Regulation Z, 12 CFR part 1026, other than assumptions, purchased covered loans, and reverse mortgages, the difference between the covered loan's annual percentage rate and the average prime offer rate for a comparable transaction as of the date the interest rate is set."
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-13

Item 13, HOEPA status. It applies to an originated or purchased loan that is subject to HOEPA (`lar_context.subject_to_hoepa`). The value says if the loan is a high-cost mortgage or not.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(13)"
    quote: "For covered loans subject to the Home Ownership and Equity Protection Act of 1994, as implemented in Regulation Z, 12 CFR 1026.32, whether the covered loan is a high-cost mortgage under Regulation Z, 12 CFR 1026.32(a)."
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-14

Item 14, lien status. The value is first lien or subordinate lien.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(14)"
    quote: "The lien status (first or subordinate lien) of the property identified under paragraph (a)(9) of this section."
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-15

Item 15, credit score. It applies when the decision relied on a score (`lar_context.credit_score_relied_on`), except for a purchased loan. Each score is a number, with the name and the version of the scoring model.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(15)(i)"
    quote: "Except for purchased covered loans, the credit score or scores relied on in making the credit decision and the name and version of the scoring model used to generate each credit score."
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(15)"
    quote: "(15)(i) Except for purchased covered loans, the credit score or scores relied on in making the credit decision and the name and version of the scoring model used to generate each credit score."
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-16

Item 16, reasons for denial. It applies to a denied application and to a denied preapproval request. The value is a list of one reason or more, and each reason is text that is not empty. HMDA-LAR-DENIAL-REASON-LIMIT sets the largest number of reasons.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(16)"
    quote: "The principal reason or reasons the financial institution denied the application, if applicable."
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-DENIAL-REASON-LIMIT

No more than 4 reasons for denial are reported. The value is `max_denial_reasons` of the pack, and it is 4. Comment 4(a)(16)-1 states the limit: a financial institution reports "up to four reasons". The rule runs when more reasons are reported and item 16 applies and is not exempt. The item list shows item 16 as not satisfied, and this rule is the finding in place of HMDA-LAR-16.

- `not_satisfied`: more than 4 reasons are reported.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1003, comment 4(a)(16)-1"
    quote: "A financial institution complies with § 1003.4(a)(16) by reporting the principal reason or reasons it denied the application, indicating up to four reasons."
outcomes: [not_satisfied]
```

### HMDA-LAR-17

Item 17, total loan costs or total points and fees. It applies to an originated or purchased loan that is subject to 12 CFR 1026.43(c) (`lar_context.subject_to_1026_43c`).

- With a disclosure under 12 CFR 1026.19(f) (`lar_context.subject_to_1026_19f`), the value is the total loan costs.
- Without it, for a loan that is not purchased, the value is the total points and fees.
- Without it, for a purchased loan, the item does not apply.
- If the case does not record if the disclosure applies, the item is open.

The value is a number of zero or more.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(17)"
    quote: "For covered loans subject to Regulation Z, 12 CFR 1026.43(c), the following information:"
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(17)(i)"
    quote: "If a disclosure is provided for the covered loan pursuant to Regulation Z, 12 CFR 1026.19(f), the amount of total loan costs, as disclosed pursuant to Regulation Z, 12 CFR 1026.38(f)(4); or"
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(17)(ii)"
    quote: "If the covered loan is not subject to the disclosure requirements in Regulation Z, 12 CFR 1026.19(f), and is not a purchased covered loan, the total points and fees charged in connection with the covered loan"
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-18

Item 18, total borrower-paid amounts. It applies to an originated or purchased loan with a disclosure under 12 CFR 1026.19(f). The value is a number of zero or more.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(18)"
    quote: "For covered loans subject to the disclosure requirements in Regulation Z, 12 CFR 1026.19(f), the total of all itemized amounts that are designated borrower-paid at or before closing, as disclosed pursuant to Regulation Z, 12 CFR 1026.38(f)(1)."
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-19

Item 19, discount points. It applies as item 18 does. The value is a number of zero or more.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(19)"
    quote: "For covered loans subject to the disclosure requirements in Regulation Z, 12 CFR 1026.19(f), the points paid to the creditor to reduce the interest rate, expressed in dollars"
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-20

Item 20, lender credits. It applies as item 18 does. The value is a number of zero or more.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(20)"
    quote: "For covered loans subject to the disclosure requirements in Regulation Z, 12 CFR 1026.19(f), the amount of lender credits, as disclosed pursuant to Regulation Z, 12 CFR 1026.38(h)(3)."
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-21

Item 21, interest rate. It applies to an originated loan, a purchased loan, an application approved but not accepted, and a preapproval request approved but not accepted. The value is a percentage greater than 0 and less than 100.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(21)"
    quote: "The interest rate applicable to the approved application, or to the covered loan at closing or account opening."
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-22

Item 22, term of the prepayment penalty. It applies to a loan or application that is subject to Regulation Z, except a reverse mortgage and a purchased loan. The case facts `subject_to_reg_z` and `reverse_mortgage` decide it. A fact that is not recorded leaves the item open, with the field in `missing_facts`. A primarily business or commercial purpose with `subject_to_reg_z` true is a conflict, and the item is open (comment 3(c)(10)-2). The value is a whole number of months, 0 or more.

"Not applicable" is the valid report when the loan or application has no prepayment penalty (`lar_context.has_prepayment_penalty` is false; comment 4(a)(22)-2). The comment names "not applicable", not 0, as the report for a loan with no penalty. When the fact is true, "not applicable" is not valid. If the fact is not recorded and the value is "not applicable", the item is open.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1003, comment 4(a)(22)-2"
    quote: "For covered loans or applications that have no prepayment penalty, a financial institution complies with § 1003.4(a)(22) by reporting that the requirement is not applicable to the transaction."
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(22)"
    quote: "For covered loans or applications subject to Regulation Z, 12 CFR part 1026, other than reverse mortgages or purchased covered loans, the term in months of any prepayment penalty"
  - source: ecfr-12-cfr-1003-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1003, comment 4(a)(22)-1"
    quote: "Section 1003.4(a)(22) does not require financial institutions to report the term of any prepayment penalty for transactions not subject to Regulation Z, 12 CFR part 1026, such as loans or lines of credit made primarily for business or commercial purposes, or for reverse mortgages or purchased covered loans."
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-23

Item 23, debt-to-income ratio. It applies when the decision relied on it (`lar_context.dti_relied_on`), except for a purchased loan. The value is a number of zero or more.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(23)"
    quote: "Except for purchased covered loans, the ratio of the applicant's or borrower's total monthly debt to the total monthly income relied on in making the credit decision."
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-24

Item 24, combined loan-to-value ratio. It applies when the decision relied on it (`lar_context.cltv_relied_on`), except for a purchased loan. The value is a number of zero or more.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(24)"
    quote: "Except for purchased covered loans, the ratio of the total amount of debt secured by the property to the value of the property relied on in making the credit decision."
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-25

Item 25, loan term. The value is a whole number of months, 1 or more.

"Not applicable" is the valid report for a loan or application without a definite term, such as a reverse mortgage (`lar_context.has_definite_term` is false; comment 4(a)(25)-5). When the fact is true, "not applicable" is not valid. If the fact is not recorded and the value is "not applicable", the item is open.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1003, comment 4(a)(25)-5"
    quote: "For a covered loan or application without a definite term, such as a reverse mortgage, a financial institution complies with § 1003.4(a)(25) by reporting that the requirement is not applicable."
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(25)"
    quote: "The scheduled number of months after which the legal obligation will mature or terminate or would have matured or terminated."
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-26

Item 26, introductory rate period. It applies when the rate may change after closing or account opening (`lar_context.rate_may_change`). The value is a whole number of months, 1 or more.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(26)"
    quote: "The number of months, or proposed number of months in the case of an application, until the first date the interest rate may change after closing or account opening."
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-27

Item 27, non-amortizing features. The report says true or false for each of the four features: balloon payment, interest-only payments, negative amortization, and other payments that are not fully amortizing.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(27)"
    quote: "Whether the contractual terms include or would have included any of the following:"
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(27)(iv)"
    quote: "Any other contractual term that would allow for payments other than fully amortizing payments, as defined in Regulation Z, 12 CFR 1026.43(b)(2), during the loan term"
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-28

Item 28, property value. It applies when the decision relied on a value (`lar_context.value_relied_on`). The value is a number greater than zero.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(28)"
    quote: "The value of the property securing the covered loan or, in the case of an application, proposed to secure the covered loan relied on in making the credit decision."
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-29

Item 29, manufactured home: what secures the loan. It applies to a manufactured home that is not a multifamily dwelling. The value is "manufactured home and land" or "manufactured home and not land".

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(29)"
    quote: "If the dwelling related to the property identified in paragraph (a)(9) of this section is a manufactured home and not a multifamily dwelling, whether the covered loan is, or in the case of an application would have been, secured by a manufactured home and land, or by a manufactured home and not land."
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-30

Item 30, manufactured home: interest in the land. It applies as item 29 does. The value is one of: direct ownership, indirect ownership, paid leasehold, or unpaid leasehold.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(30)(i)"
    quote: "Owns the land on which it is or will be located or, in the case of an application, did or would have owned the land on which it would have been located, through a direct or indirect ownership interest; or"
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(30)(ii)"
    quote: "Leases or, in the case of an application, leases or would have leased the land through a paid or unpaid leasehold."
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(30)"
    quote: "(30) If the dwelling related to the property identified in paragraph (a)(9) of this section is a manufactured home and not a multifamily dwelling, whether the applicant or borrower:"
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-31

Item 31, total units. The value is a whole number, 1 or more. When the case records a multifamily dwelling (`lar_context.is_multifamily` is true), a total below 5 is not valid, because a multifamily dwelling contains five or more individual dwelling units.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(31)"
    quote: "The number of individual dwelling units related to the property securing the covered loan or, in the case of an application, proposed to secure the covered loan."
  - source: ecfr-12-cfr-1003-2-2026-10-07
    cite: "12 CFR 1003.2(n)"
    quote: "Multifamily dwelling means a dwelling, regardless of construction method, that contains five or more individual dwelling units."
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-32

Item 32, affordable units. It applies when the property includes a multifamily dwelling (`lar_context.is_multifamily`). The value is a whole number, 0 or more, and not more than the total units of item 31.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(32)"
    quote: "the number of individual dwelling units related to the property that are income-restricted pursuant to Federal, State, or local affordable housing programs."
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-33

Item 33, application channel. It does not apply to a purchased loan. The report says true or false for each of the two facts: submitted directly to the institution, and initially payable to the institution.

For an application, "not applicable" is the valid report for the second fact when the institution had not determined whether the loan would have been initially payable to it before the application was withdrawn, denied or closed for incompleteness (`lar_context.initially_payable_determined` is false; comment 4(a)(33)(ii)-2). When the fact is true, "not applicable" is not valid. If the fact is not recorded and the value is "not applicable", the item is open.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1003, comment 4(a)(33)(ii)-2"
    quote: "A financial institution complies with § 1003.4(a)(33)(ii) by reporting that the requirement is not applicable if the institution had not determined whether the covered loan would have been initially payable to the institution reporting the application when the application was withdrawn, denied, or closed for incompleteness."
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(33)(i)"
    quote: "Whether the applicant or borrower submitted the application for the covered loan directly to the financial institution; and"
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(33)(ii)"
    quote: "Whether the obligation arising from the covered loan was, or in the case of an application, would have been initially payable to the financial institution."
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(33)"
    quote: "(33) Except for purchased covered loans, the following information about the application channel of the covered loan or application:"
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-34

Item 34, identifier of the mortgage loan originator. The value is the NMLSR identifier, as text that is not empty.

"Not applicable" is the valid report in these cases:

- The mortgage loan originator is not required to obtain an NMLSR identifier and has not been assigned one (`lar_context.mlo_has_nmlsr_id` is false; comment 4(a)(34)-2). If the originator has an identifier, the institution reports it.
- The loan is purchased, and it was originated before the dates that comment 4(a)(34)-4 names (`lar_context.purchased_before_nmlsr_dates` is true).

When the fact is true, "not applicable" is not valid. If the fact is not recorded and the value is "not applicable", the item is open.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1003, comment 4(a)(34)-2"
    quote: "An NMLSR ID for the mortgage loan originator is not required by § 1003.4(a)(34) to be reported by a financial institution if the mortgage loan originator is not required to obtain and has not been assigned an NMLSR ID."
  - source: ecfr-12-cfr-1003-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1003, comment 4(a)(34)-4"
    quote: "if a financial institution purchases a covered loan that does not satisfy the coverage criteria of Regulation Z, 12 CFR 1026.36(g), and that was originated prior to January 1, 2018, the financial institution complies with § 1003.4(a)(34) by reporting that the requirement is not applicable."
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(34)"
    quote: "For a covered loan or application, the unique identifier assigned by the Nationwide Mortgage Licensing System and Registry for the mortgage loan originator"
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-35

Item 35, automated underwriting system. It applies when the institution used one (`lar_context.aus_used`), except for a purchased loan. The report gives the name of the system and its result.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(35)(i)"
    quote: "Except for purchased covered loans, the name of the automated underwriting system used by the financial institution to evaluate the application and the result generated by that automated underwriting system."
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(35)"
    quote: "(35)(i) Except for purchased covered loans, the name of the automated underwriting system used by the financial institution to evaluate the application and the result generated by that automated underwriting system."
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-36

Item 36, reverse mortgage. The value is true or false. It must be equal to the reverse mortgage fact of the case. A `reverse_mortgage` fact that is not recorded leaves the item open, with the field in `missing_facts`. The item does not assume that the loan is not a reverse mortgage.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(36)"
    quote: "Whether the covered loan is, or the application is for, a reverse mortgage."
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-37

Item 37, open-end line of credit. The value is true or false. It must agree with the credit structure of the case.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(37)"
    quote: "Whether the covered loan is, or the application is for, an open-end line of credit."
outcomes: [not_satisfied, unable_to_determine]
```

### HMDA-LAR-38

Item 38, business or commercial purpose. The value is true or false. It must agree with the business purpose of the case. If the case does not record the business purpose, or records that it is not decided, the item is open.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1003-4-2026-10-07
    cite: "12 CFR 1003.4(a)(38)"
    quote: "Whether the covered loan is, or the application is for a covered loan that will be, made primarily for a business or commercial purpose."
outcomes: [not_satisfied, unable_to_determine]
```
