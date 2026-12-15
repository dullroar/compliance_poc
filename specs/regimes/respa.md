---
gist: "Read me when: you change the RESPA evaluator, its tests, its response templates or its prompt."
regime: respa
prefix: RESPA
title: Real Estate Settlement Procedures Act (Regulation X), origination
revision: 6
---

# Real Estate Settlement Procedures Act (Regulation X), origination - regime specification

## Scope

The evaluator reviews one loan file at origination. It decides:

- whether the loan is a federally related mortgage loan that Regulation X covers;
- whether the recorded fees and referral arrangements stay in the limits of section 8;
- whether an affiliated business arrangement meets the conditions of its exemption;
- whether each escrow account that is set up at or before settlement stays in the limits and has an initial statement, and whether loan approval depends on an agreement about the disbursement basis;
- whether the applicant got the list of homeownership counseling organizations in time and in the required form.

The facts come from the case. The evaluator does not read documents and does not calculate an escrow account analysis. It compares the amounts that the file records. A fact that is not recorded is never compliance.

The separate local `compliance_mcp.respa.current.review_counseling_list` check reviews the list duty without inferring a referral from an application. It selects the verified list-age row and pinned section 1024.20 source for the actual application and review event. It uses an independently evidenced business-day calendar, tests the actual provider and primary-liable recipient evidence, and keeps denial, withdrawal, HELOC timing, E-SIGN and source/form facts distinct. A 30-day-old list is allowed by the pinned provision; a 31-day-old list is not. A missing route or date is not a delivery. The Foundation snapshot takes precedence on its dated window. The standing continuity overlay supplies later legal values; it does not establish off-file referral, provider or delivery facts.

`compliance_mcp.respa.current.review_referral_activity` separately tests the recorded section 8 activity, recipient, referral agreement and thing of value. A documented payment for an actual independently valued service is assessed on its own evidence; no service label by itself proves an exemption. The check neither proves all unrecorded business arrangements nor decides a full RESPA case. The historical evaluator remains available unchanged. D21 does not authorize automatic deletion or alter a separately applicable section 8 retention minimum. D22's stock allocation is outside this regime.

The pinned sources are 12 CFR 1024.2, 1024.5, 1024.14, 1024.15, 1024.17 and 1024.20 in `compliance_mcp/respa/pack/sources/`. The pack also holds 12 CFR 1024.3, 1026.2, 1026.3, 1026.20 and 1026.40, 12 U.S.C. 2604, 2607 and 2609, 78 FR 79730 and 59 FR 6506. Only RESPA-EXEMPT-BUSINESS-PURPOSE quotes one of them, 12 CFR 1026.3(a)(1). The other requirements do not quote them yet. The issue file `specs/regimes/issues/respa.md` records what each one decides.

The numbers (5 years, 45 calendar days, three business days, 30 days, one-sixth, one-twelfth, two years, $1,000,000) are in the quoted regulation text or in the pinned definition that the rule quotes. This specification has three institution readings. They are not words of the regulation, and counsel must confirm them:

- The monthly escrow limit is one-twelfth rounded up to the next whole cent (RESPA-ESCROW-MONTHLY-PAYMENT).
- The lender finds the primary purpose of the credit with the test of 12 CFR 1026.3(a)(1) and its Commentary, and the institution applies its own proceeds test (see the issue file). The evaluator reads only the recorded result (RESPA-EXEMPT-BUSINESS-PURPOSE).
- The start date of the pack values in `thresholds.yaml` is made up for the demonstration. A review date before it gives `unable_to_determine`.

The issue file `specs/regimes/issues/respa.md` records each reading.

The partial exemption of 12 CFR 1024.5(d) removes sections 1024.6, 1024.7, 1024.8, 1024.10 and 1024.33(a) for some loans. It does not remove a duty of this specification.

The loan origination specification has this regime under AR-20 (reserved). It is not a source.

### How the requirements work together

- The coverage rules are RESPA-COVERAGE-SECURITY, RESPA-COVERAGE-LENDER, RESPA-COVERAGE-STATE and the four RESPA-EXEMPT rules. In each of them, `applies` means that the rule does not remove the loan from the regime. `does_not_apply` means that the loan is outside the regime.
- When one coverage rule is `does_not_apply`, the evaluator gives the coverage rules only.
- When a coverage rule is `unable_to_determine` and no coverage rule is `does_not_apply`, the evaluator gives all other rules that the facts reach.
- The affiliated business arrangement rules are `does_not_apply` when the file records that there is no referral to an affiliated provider.
- The escrow rules are `does_not_apply` when the file records that no escrow account is established at or before settlement.
- When the file does not record whether an arrangement or an account exists, the rules that depend on it are `unable_to_determine`.

## Classification and result

The classification, the status and the compliance result follow from the rule outcomes. This is the mapping of `compliance_mcp/respa/rules.py`, with the decision of RESPA-F22 in the last row.

| Case | Classification | Status | Result |
| --- | --- | --- | --- |
| A coverage rule is `does_not_apply` | Not Covered | Determined | Not Applicable |
| No coverage rule is `does_not_apply`, and each coverage rule is `applies` | Covered | Determined | Non-Compliant if a duty rule is `not_satisfied`; else Potential Issue if a duty rule is `unable_to_determine` or `review_required`; else Compliant |
| Same, and a duty rule is `review_required` but none is `not_satisfied` | Covered | Review Required | Potential Issue |
| No coverage rule is `does_not_apply`, and a coverage rule is `unable_to_determine`, and no duty rule is `not_satisfied` | Unable To Determine | Unable To Determine | Unable To Determine |
| Same, and a duty rule is `not_satisfied` | Unable To Determine | Unable To Determine | Potential Issue |

A duty of Regulation X exists only for a covered loan: 12 CFR 1024.5(a) says that "RESPA and this part apply to federally related mortgage loans". When coverage is not determined, the evaluator cannot state that a recorded failure is a violation. The result is then Potential Issue, not Non-Compliant. This is the owner decision of 2026-12-11 (RESPA-F22). The code gives Non-Compliant in this case until step `e08-coverage-result` changes it.

### A failed condition of the affiliated business exemption

The five RESPA-AFBA rules test the conditions of the exemption. 12 CFR 1024.15(b): "An affiliated business arrangement is not a violation of section 8 of RESPA (12 U.S.C. 2607) and of § 1024.14 if the conditions set forth in this section are satisfied." A `not_satisfied` outcome of RESPA-AFBA-DISCLOSURE, RESPA-AFBA-DISCLOSURE-CONTENT, RESPA-AFBA-DISCLOSURE-TIMING or RESPA-AFBA-REQUIRED-USE means that the arrangement has no exemption. It does not by itself record a violation. The prohibition is in 12 CFR 1024.14(b): "No person shall give and no person shall accept any fee, kickback or other thing of value pursuant to any agreement or understanding". A thing of value is broad. 12 CFR 1024.14(d) includes "retained or increased earnings, increased equity in a parent or subsidiary entity". 12 CFR 1024.14(e): the receipt of a thing of value that is repeated and connected with the volume or value of the business referred "is evidence that it is made pursuant to an agreement or understanding for the referral of business".

For a covered loan, the result of such a rule follows this mapping. The facts are in `affiliated_business.payments`.

| Case | Status | Result |
| --- | --- | --- |
| A rule listed above is `not_satisfied`, and `affiliated_business.payments` records a thing of value of the kind `return_on_ownership_or_franchise` or `other`, which 12 CFR 1024.14(g) does not list | Determined | Non-Compliant |
| Same, and another duty rule is `not_satisfied` | Determined | Non-Compliant |
| A rule listed above is `not_satisfied`, and `affiliated_business.payments` is a recorded list with no such thing of value (the list is empty, or each payment is a kind that 1024.14(g) lists), and no other duty rule is `not_satisfied` | Review Required | Potential Issue |
| A rule listed above is `not_satisfied`, and `affiliated_business.payments` is not recorded, and no other duty rule is `not_satisfied` | Review Required | Potential Issue, never Compliant |
| RESPA-AFBA-RETURN is `not_satisfied` | Determined | Non-Compliant |

RESPA-AFBA-RETURN is `not_satisfied` only for a recorded thing of value that 12 CFR 1024.14(g) does not list or that 12 CFR 1024.15(b)(3) does not permit. The arrangement then records a thing of value with no exemption, so the result is Non-Compliant.

With an empty list, the evaluator cannot see a thing of value. A reviewer confirms that no thing of value goes to the person who refers: the list shows what the file records, not what the parties pay. The rows for the coverage rules above apply to this mapping as well: when coverage is not determined, the result is Potential Issue.

S-1 applies. The regime has coverage rules, and the first table states the result when a coverage fact is missing. S-3 does not apply: each requirement has the mark V and the basis `regulatory`. This mapping is the decision of RESPA-F18 (owner question 7). The code follows in step `e09-exemption-result`. Counsel confirms the reading (see the issue file).

## Out of scope

- Mortgage servicing (12 CFR part 1024 subpart C).
- Each escrow duty after the loan closes. The two exceptions are the initial escrow account statement, which the text permits within 45 calendar days of settlement or of the establishment of the account, and the voluntary agreement of 12 CFR 1024.17(f)(2)(iii), which changes the limits of paragraph (c).
- The special information booklet, the good faith estimate and the settlement statement. The pack does not pin their sections.
- The calculation of an escrow account analysis.
- Funds pricing, loan servicing and the general ledger.
- Duties of the pinned sections that the evaluator does not decide. The issue file `specs/regimes/issues/respa.md` lists them.

## Requirements

### RESPA-COVERAGE-SECURITY

Does a lien on residential real property with a home secure the loan? The rule reads the lien, the kind of property and the structure that is on the property or that the loan proceeds will construct or place.

- `applies`: a first or subordinate lien on residential real property secures the loan, and a structure for one to four families or a manufactured home is on the property or will be there after settlement with the loan proceeds. An installment sales contract, land contract or contract for deed on such property also `applies` when a maker of mortgage loans of the definition funds it in whole or in part.
- `does_not_apply`: the file records that no such lien secures the loan, and that it is no such contract or that no maker of mortgage loans funds the contract, or that no such structure and no manufactured home is or will be on the property.
- `unable_to_determine`: one of these facts is not recorded and no recorded fact removes the loan.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1024-2-2026-12-07
    cite: "12 CFR 1024.2(b) (Federally related mortgage loan)(1)(i)"
    quote: "That is secured by a first or subordinate lien on residential real property, including a refinancing of any secured loan on residential real property, upon which there is either:"
  - source: ecfr-12-cfr-1024-2-2026-12-07
    cite: "12 CFR 1024.2(b) (Federally related mortgage loan)(1)(i)(A)"
    quote: "Located or, following settlement, will be constructed using proceeds of the loan, a structure or structures designed principally for occupancy of from one to four families"
  - source: ecfr-12-cfr-1024-2-2026-12-07
    cite: "12 CFR 1024.2(b) (Federally related mortgage loan)(1)(i)(B)"
    quote: "Located or, following settlement, will be placed using proceeds of the loan, a manufactured home; and"
  - source: ecfr-12-cfr-1024-2-2026-12-07
    cite: "12 CFR 1024.2(b) (Federally related mortgage loan)(2)"
    quote: "Any installment sales contract, land contract, or contract for deed on otherwise qualifying residential property is a federally related mortgage loan if the contract is funded in whole or in part by proceeds of a loan made by any maker of mortgage loans"
outcomes: [applies, does_not_apply, unable_to_determine]
```

### RESPA-COVERAGE-LENDER

Is the loan made, backed, sold or originated in one of the ways that the definition names? The rule reads whether a federal agency regulates the lender or insures its deposits, whether a federal agency or program assists the loan, whether the lender intends to sell it to a named agency, the yearly residential real estate loans of the lender, whether a dealer or a mortgage broker originates it, and whether it is a reverse mortgage.

- `applies`: the file records one of these facts as true.
- `does_not_apply`: the file records each of these facts as false.
- `unable_to_determine`: no fact is recorded as true, and one or more is not recorded.

The (D) path needs two more facts. It is true only when the file records a creditor, as 15 U.S.C. 1602(g) defines it, that is not an agency or instrumentality of a State, and that makes or invests in residential real estate loans of more than $1,000,000 per year. A recorded State agency or instrumentality does not meet (D). If the file does not record the creditor or the State agency fact, (D) is not recorded as true. 15 U.S.C. 1602(g) is not pinned: the case records the result. An association that the Farm Credit Administration regulates meets paragraph (1)(ii)(A), so this path does not decide its loans.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1024-2-2026-12-07
    cite: "12 CFR 1024.2(b)(1)(ii)(A)"
    quote: "Is made in whole or in part by any lender that is either regulated by or whose deposits or accounts are insured by any agency of the Federal Government;"
  - source: ecfr-12-cfr-1024-2-2026-12-07
    cite: "12 CFR 1024.2(b)(1)(ii)(B)"
    quote: "Is made in whole or in part, or is insured, guaranteed, supplemented, or assisted in any way:"
  - source: ecfr-12-cfr-1024-2-2026-12-07
    cite: "12 CFR 1024.2(b)(1)(ii)(C)"
    quote: "Is intended to be sold by the originating lender to the Federal National Mortgage Association, the Government National Mortgage Association, the Federal Home Loan Mortgage Corporation"
  - source: ecfr-12-cfr-1024-2-2026-12-07
    cite: "12 CFR 1024.2(b)(1)(ii)(D)"
    quote: "Is made in whole or in part by a “creditor,” as defined in section 103(g) of the Consumer Credit Protection Act (15 U.S.C. 1602(g)), that makes or invests in residential real estate loans aggregating more than $1,000,000 per year. For purposes of this definition, the term “creditor” does not include any agency or instrumentality of any State"
  - source: ecfr-12-cfr-1024-2-2026-12-07
    cite: "12 CFR 1024.2(b)(1)(ii)(E)"
    quote: "Is originated either by a dealer or, if the obligation is to be assigned to any maker of mortgage loans specified in paragraphs (1)(ii)(A) through (D) of this definition, by a mortgage broker; or"
  - source: ecfr-12-cfr-1024-2-2026-12-07
    cite: "12 CFR 1024.2(b)(1)(ii)(F)"
    quote: "Is the subject of a home equity conversion mortgage, also frequently called a “reverse mortgage,” issued by any maker of mortgage loans specified in paragraphs (1)(ii)(A) through (D) of this definition."
outcomes: [applies, does_not_apply, unable_to_determine]
```

### RESPA-COVERAGE-STATE

Is the property in a State? The rule reads the location of the property that secures the loan. A territory or possession and the District of Columbia are States for this regime.

- `applies`: the property is in a State.
- `does_not_apply`: the property is not in a State.
- `unable_to_determine`: the location is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1024-2-2026-12-07
    cite: "12 CFR 1024.2(b) (Federally related mortgage loan)(3)"
    quote: "If the residential real property securing a mortgage loan is not located in a State, the loan is not a federally related mortgage loan."
  - source: ecfr-12-cfr-1024-2-2026-12-07
    cite: "12 CFR 1024.2(b) (State)"
    quote: "any state of the United States, the District of Columbia, the Commonwealth of Puerto Rico, and any territory or possession of the United States."
outcomes: [applies, does_not_apply, unable_to_determine]
```

### RESPA-EXEMPT-BUSINESS-PURPOSE

Is the credit primarily for a business, commercial or agricultural purpose? The rule reads the primary purpose of the credit. A lien on a farm home does not change an agricultural primary purpose. The lender applies 12 CFR 1026.3(a)(1) and its Commentary, and records the result. The evaluator does not derive it from the collateral.

- `applies`: the primary purpose is not business, commercial or agricultural.
- `does_not_apply`: the primary purpose is business, commercial or agricultural.
- `unable_to_determine`: the primary purpose is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1024-5-2026-12-07
    cite: "12 CFR 1024.5(b)(2)"
    quote: "An extension of credit primarily for a business, commercial, or agricultural purpose, as defined by 12 CFR 1026.3(a)(1) of Regulation Z."
  - source: ecfr-12-cfr-1024-5-2026-12-07
    cite: "12 CFR 1024.5(a)"
    quote: "RESPA and this part apply to federally related mortgage loans, except as provided in paragraphs (b) and (d) of this section."
  - source: ecfr-12-cfr-1026-3-2026-12-10
    cite: "12 CFR 1026.3(a)(1)"
    quote: "An extension of credit primarily for a business, commercial or agricultural purpose."
outcomes: [applies, does_not_apply, unable_to_determine]
```

### RESPA-EXEMPT-TEMPORARY-FINANCING

Is the loan temporary financing? The rule reads whether the loan is temporary or a bridge loan, whether it can become permanent financing of the same lender, whether it finances the transfer of title to the first user, whether the lender gave a commitment for permanent financing, the term, and whether the borrower is a bona fide builder.

- `applies`: the loan is not temporary financing and not a bridge loan. A construction loan also `applies` when it can become permanent financing of the same lender, finances the transfer of title to the first user, has a commitment for permanent financing, or has a term of two years or more and the borrower is not a bona fide builder.
- `does_not_apply`: the loan is a bridge or swing loan, or it is temporary financing and the file records that none of the conditions in `applies` exists. It is also `does_not_apply` when the file records that a temporary loan does not finance construction of 1- to 4-family residential property and that the lender gave no commitment for permanent financing.
- `unable_to_determine`: the file does not record whether the loan is temporary, or it is temporary, no condition is recorded as true, and one condition or more is not recorded.

The conditions on conversion, transfer of title and term are for construction loans. A temporary loan that the file does not record as another kind of loan gets them. This is the more restrictive reading.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1024-5-2026-12-07
    cite: "12 CFR 1024.5(b)(3), construction loan used as permanent financing"
    quote: "The exemption for temporary financing does not apply to a loan made to finance construction of 1- to 4-family residential property if the loan is used as, or may be converted to, permanent financing by the same lender or is used to finance transfer of title to the first user."
  - source: ecfr-12-cfr-1024-5-2026-12-07
    cite: "12 CFR 1024.5(b)(3), commitment for permanent financing"
    quote: "If a lender issues a commitment for permanent financing, with or without conditions, the loan is covered by this part."
  - source: ecfr-12-cfr-1024-5-2026-12-07
    cite: "12 CFR 1024.5(b)(3), term of two years or more"
    quote: "other than a loan to a bona fide builder (a person who regularly constructs 1- to 4-family residential structures for sale or lease), is subject to this part if its term is for two years or more."
  - source: ecfr-12-cfr-1024-5-2026-12-07
    cite: "12 CFR 1024.5(b)(3), security interest"
    quote: "in which a lender takes a security interest in otherwise covered 1- to 4-family residential property is not covered by RESPA and this part."
outcomes: [applies, does_not_apply, unable_to_determine]
```

### RESPA-EXEMPT-VACANT-LAND

Is the loan secured by vacant or unimproved property with no home to follow? The rule reads whether the property is vacant, whether the loan proceeds will construct or place a structure or a manufactured home on it, the planned time, and whether the lien is on that property.

- `applies`: the property is not vacant, or the loan proceeds will construct or place a structure or a manufactured home on it within two years of settlement. It also `applies` when the loan is for such a structure or home and the lien is on that property, with any planned time.
- `does_not_apply`: the property is vacant and the file records that the loan proceeds will construct or place no structure and no manufactured home on it. It is also `does_not_apply` when the home comes more than two years after settlement and the file records no lien on that property.
- `unable_to_determine`: the facts that decide this are not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1024-5-2026-12-07
    cite: "12 CFR 1024.5(b)(4), two years"
    quote: "Any loan secured by vacant or unimproved property, unless within two years from the date of the settlement of the loan, a structure or a manufactured home will be constructed or placed on the real property using the loan proceeds."
  - source: ecfr-12-cfr-1024-5-2026-12-07
    cite: "12 CFR 1024.5(b)(4), lien on that property"
    quote: "If a loan for a structure or manufactured home to be placed on vacant or unimproved property will be secured by a lien on that property, the transaction is covered by this part."
outcomes: [applies, does_not_apply, unable_to_determine]
```

### RESPA-EXEMPT-TRANSACTION

Is the transaction one that does not make a new covered loan? The rule reads the kind of transaction: a new loan, a refinancing, a change of an existing obligation, an assumption, a conversion or a secondary market transfer.

- `applies`: the transaction is a new loan or a refinancing, or an assumption for which the lender's permission is required, or a table-funded broker transaction. A change of an existing obligation that is one of the five kinds below is a refinancing, and `applies`, when the lender is a new lender or when the file records the conditions of its paragraph as not met.
- `does_not_apply`: the transaction is an assumption that the lender has no right to approve, a conversion to terms of the original instrument with no new note, or a bona fide secondary market transfer. A recorded change of one of the five kinds, with the same lender and with the conditions of its paragraph recorded as met, is also `does_not_apply`.
- `unable_to_determine`: the kind of transaction is not recorded. A change of one of the five kinds with the lender, or the conditions of its paragraph, not recorded is also `unable_to_determine`.

The five kinds are the paragraphs (1) to (5) of the definition "Refinancing": a renewal of a single payment obligation with no change in the original terms, a reduction in the annual percentage rate with a corresponding change in the payment schedule, an agreement involving a court proceeding, a workout agreement, and the renewal of optional insurance. The definition says that none of them is a refinancing "even when the existing obligation is satisfied and replaced by a new obligation with the same lender". The definition is the same as 12 CFR 1026.20(a) for a same lender change. The preamble of 59 FR 6506 says that such a modification with the same borrower is not covered. The preamble also names an exception for a change from a fixed rate to a variable rate. This specification does not hold that exception: counsel decides it (see the issue file).

The first assignment of a dealer loan is not a secondary market transaction. Neither is the creation of a dealer loan. The rule does not give `does_not_apply` for them.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1024-5-2026-12-07
    cite: "12 CFR 1024.5(b)(5)"
    quote: "Any assumption in which the lender does not have the right expressly to approve a subsequent person as the borrower on an existing federally related mortgage loan."
  - source: ecfr-12-cfr-1024-5-2026-12-07
    cite: "12 CFR 1024.5(b)(6)"
    quote: "Any conversion of a federally related mortgage loan to different terms that are consistent with provisions of the original mortgage instrument, as long as a new note is not required"
  - source: ecfr-12-cfr-1024-5-2026-12-07
    cite: "12 CFR 1024.5(b)(7), secondary market transfer"
    quote: "A bona fide transfer of a loan obligation in the secondary market is not covered by RESPA and this part"
  - source: ecfr-12-cfr-1024-5-2026-12-07
    cite: "12 CFR 1024.5(b)(7), table funding"
    quote: "Mortgage broker transactions that are table-funded are not secondary market transactions."
  - source: ecfr-12-cfr-1024-5-2026-12-07
    cite: "12 CFR 1024.5(b)(7), dealer loan"
    quote: "Neither the creation of a dealer loan or dealer consumer credit contract, nor the first assignment of such loan or contract to a lender, is a secondary market transaction"
  - source: ecfr-12-cfr-1024-2-2026-12-07
    cite: "12 CFR 1024.2(b) (Refinancing)"
    quote: "The following shall not be treated as a refinancing, even when the existing obligation is satisfied and replaced by a new obligation with the same lender"
  - source: ecfr-12-cfr-1026-20-2026-12-10
    cite: "12 CFR 1026.20(a)"
    quote: "A refinancing is a new transaction requiring new disclosures to the consumer."
  - source: fr-59-6506
    cite: "59 FR 6506 (1994-02-10), final rule, Regulation X, refinancings and subordinate liens, preamble, 2. Refinancing Transactions"
    quote: "If the transaction only involves a modification of an existing obligation with the same borrower (except for converting a fixed-term obligation to a variable rate obligation, see Sec. 226.19(b), Regulation Z), the transaction is not covered"
outcomes: [applies, does_not_apply, unable_to_determine]
```

### RESPA-REFERRAL-FEE

Did a person give or accept a thing of value for a referral of settlement service business? The rule reads the referral arrangements and payments that the file records. A payment that section 1024.14(g)(1) permits does not break the rule. An employer's payment to its own employees is one of them.

- `satisfied`: the file records that no thing of value was given or accepted for a referral, or each recorded payment is of a permitted kind.
- `not_satisfied`: the file records a thing of value for a referral that is not of a permitted kind.
- `review_required`: the file records repeated receipt of a thing of value that is connected with the volume or value of referred business, or a payment of a permitted kind with a price that the file records as not reasonably related to the market value.
- `unable_to_determine`: the referral payments are not recorded, or a recorded payment has no fact for repeated receipt or no fact for the relation of its price to the market value (the price fact for the kinds of 1024.14(g)(1)(i) to (iv)). A payment with only a recorded kind is not `satisfied`.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1024-14-2026-12-07
    cite: "12 CFR 1024.14(b)"
    quote: "No person shall give and no person shall accept any fee, kickback or other thing of value pursuant to any agreement or understanding, oral or otherwise, that business incident to or part of a settlement service involving a federally related mortgage loan shall be referred to any person."
  - source: ecfr-12-cfr-1024-14-2026-12-07
    cite: "12 CFR 1024.14(g)(1)"
    quote: "Fees, salaries, compensation, or other payments. (1) Section 8 of RESPA permits:"
  - source: ecfr-12-cfr-1024-14-2026-12-07
    cite: "12 CFR 1024.14(g)(1)(i)"
    quote: "A payment to an attorney at law for services actually rendered;"
  - source: ecfr-12-cfr-1024-14-2026-12-07
    cite: "12 CFR 1024.14(g)(1)(ii)"
    quote: "A payment by a title company to its duly appointed agent for services actually performed in the issuance of a policy of title insurance;"
  - source: ecfr-12-cfr-1024-14-2026-12-07
    cite: "12 CFR 1024.14(g)(1)(iii)"
    quote: "A payment by a lender to its duly appointed agent or contractor for services actually performed in the origination, processing, or funding of a loan;"
  - source: ecfr-12-cfr-1024-14-2026-12-07
    cite: "12 CFR 1024.14(g)(1)(iv)"
    quote: "A payment to any person of a bona fide salary or compensation or other payment for goods or facilities actually furnished or for services actually performed;"
  - source: ecfr-12-cfr-1024-14-2026-12-07
    cite: "12 CFR 1024.14(g)(1)(v)"
    quote: "A payment pursuant to cooperative brokerage and referral arrangements or agreements between real estate agents and real estate brokers."
  - source: ecfr-12-cfr-1024-14-2026-12-07
    cite: "12 CFR 1024.14(g)(1)(vi)"
    quote: "Normal promotional and educational activities that are not conditioned on the referral of business and that do not involve the defraying of expenses that otherwise would be incurred by persons in a position to refer settlement services or business incident thereto; or"
  - source: ecfr-12-cfr-1024-14-2026-12-07
    cite: "12 CFR 1024.14(g)(1)(vii)"
    quote: "An employer's payment to its own employees for any referral activities."
  - source: ecfr-12-cfr-1024-14-2026-12-07
    cite: "12 CFR 1024.14(e)"
    quote: "When a thing of value is received repeatedly and is connected in any way with the volume or value of the business referred, the receipt of the thing of value is evidence that it is made pursuant to an agreement or understanding for the referral of business."
  - source: ecfr-12-cfr-1024-14-2026-12-07
    cite: "12 CFR 1024.14(g)(2)"
    quote: "If the payment of a thing of value bears no reasonable relationship to the market value of the goods or services provided, then the excess is not for services or goods actually performed or provided."
outcomes: [satisfied, not_satisfied, review_required, unable_to_determine]
```

### RESPA-UNEARNED-FEE

Is each settlement charge, and each split of a charge, for a service that was performed? The rule reads each charge and each split that the file records, the service for it and whether another charge pays for the same service. A person who can refer business and gets a payment for an added service must perform a service that is actual, necessary and distinct.

- `satisfied`: each recorded charge and split has a performed service and no charge is a duplicate.
- `not_satisfied`: a charge or split has no or nominal service, is a duplicate, or pays for an added service that is not actual, necessary and distinct.
- `unable_to_determine`: the charges are not recorded, or the service of one charge or split, or whether it is a duplicate, is not recorded. For a payment to a person who can refer business, the added-service facts are also needed: `added_service_by_referral_source` and, when it is true, `actual_necessary_and_distinct`. If one of them is not recorded, the outcome is `unable_to_determine`. An empty list of charges records that there is no charge.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1024-14-2026-12-07
    cite: "12 CFR 1024.14(c), split of a charge"
    quote: "No person shall give and no person shall accept any portion, split, or percentage of any charge made or received for the rendering of a settlement service in connection with a transaction involving a federally related mortgage loan other than for services actually performed."
  - source: ecfr-12-cfr-1024-14-2026-12-07
    cite: "12 CFR 1024.14(c), unearned fee"
    quote: "A charge by a person for which no or nominal services are performed or for which duplicative fees are charged is an unearned fee and violates this section."
  - source: ecfr-12-cfr-1024-14-2026-12-07
    cite: "12 CFR 1024.14(g)(3)"
    quote: "such payment must be for services that are actual, necessary and distinct from the primary services provided by such person."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### RESPA-AFBA-DISCLOSURE

Did the person who referred business to an affiliated provider give a written disclosure on a separate paper? The rule reads the referral, the disclosure, its format and whether it was separate. "Separate" is a separate paper, or a separate electronic document with the consumer consent of the E-Sign Act that the file records (12 CFR 1024.3). The E-Sign Act is not pinned: the file records the consent. A claim of a bona fide error is a matter for a reviewer.

The disclosure is a condition of the exemption. The statute permits an affiliated business arrangement "so long as" the conditions are met, and 12 CFR 1024.15(b) says that the arrangement is not a violation "if the conditions set forth in this section are satisfied". `not_satisfied` means that the arrangement has no exemption. It does not by itself state a violation (see "Classification and result").

- `does_not_apply`: there is no referral to an affiliated provider.
- `satisfied`: a written disclosure in the format of the Affiliated Business Arrangement Disclosure Statement was given on a separate paper, or as a separate electronic document with recorded consent.
- `not_satisfied`: no disclosure was given, or it was not written, not in the format or not separate, or it was an electronic document with the consent recorded as not given, and the file claims no bona fide error.
- `review_required`: one of these failures exists and the file claims an unintentional bona fide error with procedures to comply.
- `unable_to_determine`: the facts of the disclosure are not recorded. An electronic document with no recorded consent fact is `unable_to_determine`.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1024-15-2026-12-07
    cite: "12 CFR 1024.15(b), first sentence"
    quote: "An affiliated business arrangement is not a violation of section 8 of RESPA (12 U.S.C. 2607) and of § 1024.14 if the conditions set forth in this section are satisfied."
  - source: usc-12-2607
    cite: "12 U.S.C. 2607(c)(4), so long as"
    quote: "affiliated business arrangements so long as (A) a disclosure is made of the existence of such an arrangement to the person being referred"
  - source: ecfr-12-cfr-1024-15-2026-12-07
    cite: "12 CFR 1024.15(b)(1), written disclosure"
    quote: "The person making each referral has provided to each person whose business is referred a written disclosure, in the format of the Affiliated Business Arrangement Disclosure Statement set forth in appendix D of this part"
  - source: ecfr-12-cfr-1024-15-2026-12-07
    cite: "12 CFR 1024.15(b)(1), separate piece of paper"
    quote: "The disclosures must be provided on a separate piece of paper no later than the time of each referral"
  - source: ecfr-12-cfr-1024-3-2026-12-10
    cite: "12 CFR 1024.3"
    quote: "The disclosures required by this part may be provided in electronic form, subject to compliance with the consumer consent and other applicable provisions of the Electronic Signatures in Global and National Commerce Act (E-Sign Act)"
  - source: ecfr-12-cfr-1024-15-2026-12-07
    cite: "12 CFR 1024.15(b)(1)(iii)"
    quote: "Failure to comply with the disclosure requirements of this section may be overcome if the person making a referral can prove by a preponderance of the evidence that procedures reasonably adopted to result in compliance with these conditions have been maintained"
outcomes: [satisfied, not_satisfied, review_required, unable_to_determine, does_not_apply]
```

### RESPA-AFBA-DISCLOSURE-CONTENT

Does the disclosure state the relationship and the charge? The rule reads whether the disclosure explains the nature of the relationship, with the ownership and financial interest, and gives an estimated charge or range of charges of the provider. This is a condition of the exemption. `not_satisfied` means that the arrangement has no exemption.

- `does_not_apply`: there is no referral to an affiliated provider.
- `satisfied`: both items are recorded as present.
- `not_satisfied`: one item is recorded as absent, or no disclosure was given, and the file claims no bona fide error.
- `review_required`: one of these failures exists and the file claims an unintentional bona fide error with procedures to comply (12 CFR 1024.15(b)(1)(iii)).
- `unable_to_determine`: no item is recorded as absent, and one item or more is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1024-15-2026-12-07
    cite: "12 CFR 1024.15(b), first sentence"
    quote: "An affiliated business arrangement is not a violation of section 8 of RESPA (12 U.S.C. 2607) and of § 1024.14 if the conditions set forth in this section are satisfied."
  - source: ecfr-12-cfr-1024-15-2026-12-07
    cite: "12 CFR 1024.15(b)(1)"
    quote: "of the nature of the relationship (explaining the ownership and financial interest) between the provider of settlement services (or business incident thereto) and the person making the referral and of an estimated charge or range of charges generally made by such provider"
  - source: ecfr-12-cfr-1024-15-2026-12-07
    cite: "12 CFR 1024.15(b)(1)(iii)"
    quote: "Failure to comply with the disclosure requirements of this section may be overcome if the person making a referral can prove by a preponderance of the evidence that procedures reasonably adopted to result in compliance with these conditions have been maintained"
outcomes: [satisfied, not_satisfied, review_required, unable_to_determine, does_not_apply]
```

### RESPA-AFBA-DISCLOSURE-TIMING

Was the disclosure given in time? The time is a condition of the exemption. `not_satisfied` means that the arrangement has no exemption. The rule reads the disclosure date, the referral date, who made the referral, whether the lender requires the provider, the application date, the date of the estimates (`affiliated_business.loan_estimate_date`, and the date of a good faith estimate or of a statement under section 1024.7(d)), and for a referral by telephone the facts `referral_by_telephone`, `verbal_disclosure_during_call` and `third_business_day_after_referral`.

Section 1024.15(b) says that paragraph (b)(1) does not apply to the extent that it is inconsistent with 12 U.S.C. 2607(c)(4)(A). The rule reads both texts. The test of the time is by date. A disclosure on the day of the referral, after the referral, is in time.

The last time is the time of the referral. When the lender requires the provider, it is the time of the loan application. When an attorney requires the client to use a title insurance agent, it is the time of the engagement.

Referral by a lender (12 U.S.C. 2607(c)(4)(A)(iii)): the time is also the time at which "the estimates required under section 2604(c)" are provided. The estimates are the good faith estimate or, for a loan that 12 CFR 1024.5(d)(1) names (a loan that is subject to 12 CFR 1026.19(e), (f) and (g)), the first Loan Estimate. A disclosure on or before the recorded date of the estimates is in time. This reading reverses the decision of 2026-12-10 that a loan estimate gives no later date. Counsel must confirm that the Loan Estimate is "the estimates required under section 2604(c)" and say whether a Loan Estimate that was late gives the later time (see the issue file).

Referral by telephone (12 U.S.C. 2607(c)(4)(A)(ii)): the time is the third business day after the referral, when an abbreviated verbal disclosure was made during the call. The file records the verbal disclosure and the third business day. The rule does not count business days.

A lender that refers by telephone and discloses after the referral and after the estimates, but on or before the recorded third business day, is `review_required`. Clause (iii) says "notwithstanding clause (i) or (ii)", and the text does not say which clause governs this case.

- `does_not_apply`: there is no referral to an affiliated provider.
- `satisfied`: the disclosure date is on or before the last time. Or: a lender referral with a disclosure on or before the recorded date of the estimates. Or: a referral by telephone with a recorded verbal disclosure during the call and a written disclosure on or before the recorded third business day.
- `not_satisfied`: the disclosure date is after each recorded time that applies, or no disclosure was given, and the file claims no bona fide error. A verbal disclosure recorded as not made gives no later time than the time of the referral.
- `review_required`: one of these failures exists and the file claims an unintentional bona fide error with procedures to comply (12 CFR 1024.15(b)(1)(iii)). Or: a lender that refers by telephone discloses after the referral and after the estimates, within the 3 business days.
- `unable_to_determine`: the disclosure date or the date that sets the last time is not recorded. A lender disclosure after the time of the referral (or of the application, when the lender requires the provider) with no recorded date of the estimates: the date of the estimates is the missing fact. A telephone fact that is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1024-15-2026-12-07
    cite: "12 CFR 1024.15(b), first sentence"
    quote: "An affiliated business arrangement is not a violation of section 8 of RESPA (12 U.S.C. 2607) and of § 1024.14 if the conditions set forth in this section are satisfied."
  - source: ecfr-12-cfr-1024-15-2026-12-07
    cite: "12 CFR 1024.15(b)(1)"
    quote: "no later than the time of each referral or, if the lender requires use of a particular provider, the time of loan application"
  - source: ecfr-12-cfr-1024-15-2026-12-07
    cite: "12 CFR 1024.15(b)(1)(i)"
    quote: "may be satisfied at the time that the good faith estimate or a statement under § 1024.7(d) is provided; and"
  - source: ecfr-12-cfr-1024-15-2026-12-07
    cite: "12 CFR 1024.15(b)(1)(ii)"
    quote: "the attorney or law firm shall provide the disclosures no later than the time the attorney or law firm is engaged by the client."
  - source: ecfr-12-cfr-1024-15-2026-12-07
    cite: "12 CFR 1024.15(b)(1)(iii)"
    quote: "Failure to comply with the disclosure requirements of this section may be overcome if the person making a referral can prove by a preponderance of the evidence that procedures reasonably adopted to result in compliance with these conditions have been maintained"
  - source: ecfr-12-cfr-1024-15-2026-12-07
    cite: "12 CFR 1024.15(b), inconsistency with the statute"
    quote: "Paragraph (b)(1) of this section shall not apply to the extent it is inconsistent with section 8(c)(4)(A) of RESPA (12 U.S.C. 2607(c)(4)(A))."
  - source: usc-12-2607
    cite: "12 U.S.C. 2607(c)(4)(A)(ii), three business days"
    quote: "in the case of a referral made by telephone, within 3 business days after the referral by telephone"
  - source: usc-12-2607
    cite: "12 U.S.C. 2607(c)(4)(A)(ii), abbreviated verbal disclosure"
    quote: "an abbreviated verbal disclosure of the existence of the arrangement and the fact that a written disclosure will be provided within 3 business days shall be made to the person being referred during the telephone referral"
  - source: usc-12-2607
    cite: "12 U.S.C. 2607(c)(4)(A)(iii)"
    quote: "in the case of a referral by a lender (including a referral by a lender to an affiliated lender), at the time the estimates required under section 2604(c) of this title are provided (notwithstanding clause (i) or (ii))"
  - source: usc-12-2604
    cite: "12 U.S.C. 2604(c)"
    quote: "Each lender shall include with the booklet a good faith estimate of the amount or range of charges for specific settlement services the borrower is likely to incur in connection with the settlement as prescribed by the Bureau."
  - source: ecfr-12-cfr-1024-5-2026-12-07
    cite: "12 CFR 1024.5(d)"
    quote: "Sections 1024.6, 1024.7, 1024.8, 1024.10, and 1024.33(a) do not apply to a federally related mortgage loan: (1) That is subject to the special disclosure requirements for certain consumer credit transactions secured by real property set forth in Regulation Z, 12 CFR 1026.19(e), (f), and (g)"
  - source: fr-78-79730
    cite: "78 FR 79730 (2013-12-31), final rule, integrated mortgage disclosures, comment 29(a)-4.ii of Regulation Z"
    quote: "compliance with the requirements of Sec. Sec. 1026.19(e) and (f), 1026.37, and 1026.38 satisfies the requirements of sections 4 and 5 of RESPA"
outcomes: [satisfied, not_satisfied, review_required, unable_to_determine, does_not_apply]
```

### RESPA-AFBA-REQUIRED-USE

Did the person who referred require the use of the affiliated provider? A required use is a failed condition of the exemption. `not_satisfied` means that the arrangement has no exemption. The rule reads whether the use was required, who required it and the kind of provider. A lender can require the borrower or seller to pay for an attorney, a credit reporting agency or a real estate appraiser that the lender chose to represent the lender's interest. An attorney can arrange a title insurance policy for a client as part of the representation.

The definition of "required use" in 12 CFR 1024.2(b) has an exception. The offering of a package (or combination of settlement services), or of discounts or rebates for the purchase of multiple settlement services, is not a required use. The file records the fact "use was required" with this definition. The package or discount must be optional to the purchaser, and a discount must be a true discount below the prices that are otherwise generally available.

- `does_not_apply`: there is no referral to an affiliated provider.
- `satisfied`: the use was not required, or one of the two exceptions applies.
- `not_satisfied`: the use was required and no exception applies.
- `unable_to_determine`: whether the use was required, or the kind of provider of a required use, is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1024-15-2026-12-07
    cite: "12 CFR 1024.15(b), first sentence"
    quote: "An affiliated business arrangement is not a violation of section 8 of RESPA (12 U.S.C. 2607) and of § 1024.14 if the conditions set forth in this section are satisfied."
  - source: ecfr-12-cfr-1024-15-2026-12-07
    cite: "12 CFR 1024.15(b)(2)"
    quote: "No person making a referral has required (as defined in § 1024.2, “required use”) any person to use any particular provider of settlement services or business incident thereto, except if such person is a lender, for requiring a buyer, borrower or seller to pay for the services of an attorney, credit reporting agency, or real estate appraiser chosen by the lender to represent the lender's interest in a real estate transaction"
  - source: ecfr-12-cfr-1024-2-2026-12-07
    cite: "12 CFR 1024.2(b) (Required use)"
    quote: "However, the offering of a package (or combination of settlement services) or the offering of discounts or rebates to consumers for the purchase of multiple settlement services does not constitute a required use. Any package or discount must be optional to the purchaser."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### RESPA-AFBA-RETURN

Is the return on ownership or franchise the only thing of value from the arrangement, other than the permitted payments? A thing of value of another kind is a failed condition of the exemption. `not_satisfied` means that the arrangement has no exemption, and the recorded thing of value then has no exemption (see "Classification and result"). The rule reads the payments of the arrangement and the basis of each payment. A payment that section 1024.14(g) lists is not tested for variation with referrals. An employer's payment to its own employees is one of them. A bona fide business loan, advance or capital or equity contribution between affiliates is not prohibited, with an ordinary business purpose and no referral fee.

- `does_not_apply`: there is no referral to an affiliated provider.
- `satisfied`: each recorded thing of value is a payment that 1024.14(g) lists, a bona fide loan, advance or contribution between affiliates with a recorded ordinary business purpose, or a bona fide return on an ownership interest or franchise relationship that is none of the payments of (b)(3)(ii) and (iv).
- `not_satisfied`: a recorded payment is of another kind, or a return on ownership or franchise is recorded as a payment of (b)(3)(ii)(A), (B) or (C) or of (b)(3)(iv), such as a payment that varies with the number or amount of referrals.
- `unable_to_determine`: the payments of the arrangement are not recorded, or the basis of a return, or the purpose of a loan, advance or contribution, is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1024-15-2026-12-07
    cite: "12 CFR 1024.15(b), first sentence"
    quote: "An affiliated business arrangement is not a violation of section 8 of RESPA (12 U.S.C. 2607) and of § 1024.14 if the conditions set forth in this section are satisfied."
  - source: ecfr-12-cfr-1024-15-2026-12-07
    cite: "12 CFR 1024.15(b)(3)"
    quote: "The only thing of value that is received from the arrangement other than payments listed in § 1024.14(g) is a return on an ownership interest or franchise relationship."
  - source: ecfr-12-cfr-1024-15-2026-12-07
    cite: "12 CFR 1024.15(b)(3)(ii)(B)"
    quote: "Any payment which varies according to the relative amount of referrals by the different recipients of similar payments; or"
  - source: ecfr-12-cfr-1024-15-2026-12-07
    cite: "12 CFR 1024.15(b)(3)(i)(B)"
    quote: "Bona fide business loans, advances, and capital or equity contributions between entities in an affiliate relationship (in any direction), are not prohibited"
  - source: ecfr-12-cfr-1024-15-2026-12-07
    cite: "12 CFR 1024.15(b)(3)(ii)(A)"
    quote: "Any payment which has as a basis of calculation no apparent business motive other than distinguishing among recipients of payments on the basis of the amount of their actual, estimated or anticipated referrals;"
  - source: ecfr-12-cfr-1024-15-2026-12-07
    cite: "12 CFR 1024.15(b)(3)(ii)(C)"
    quote: "A payment based on an ownership, partnership or joint venture share which has been adjusted on the basis of previous relative referrals by recipients of similar payments."
  - source: ecfr-12-cfr-1024-15-2026-12-07
    cite: "12 CFR 1024.15(b)(3)(iv)"
    quote: "A return on franchise relationship may be a payment to or from a franchisee but it does not include any payment which is not based on the franchise agreement, nor any payment which varies according to the number or amount of referrals by the franchisor or franchisee"
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### RESPA-RECORD-RETENTION

Are the documents of section 8 and of the affiliated business arrangement kept for 5 years? The rule reads whether the file holds the documents that were provided under sections 1024.14 and 1024.15 and the retention period that the file records, counted from the date of execution.

- `does_not_apply`: the file records that no document was provided under either section, and records no disclosure of 12 CFR 1024.15(b)(1) that was given.
- A file that records a given disclosure and an empty list of documents is `unable_to_determine`, with `section_8_documents` as the missing fact. The disclosure is a document provided under section 1024.15.
- `satisfied`: each document is kept, with a retention period of 5 years or more.
- `not_satisfied`: a document is not kept, or its retention period is less than 5 years.
- `unable_to_determine`: the documents or the retention period are not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1024-14-2026-12-07
    cite: "12 CFR 1024.14(h)"
    quote: "Any documents provided pursuant to this section shall be retained for five (5) years from the date of execution."
  - source: ecfr-12-cfr-1024-15-2026-12-07
    cite: "12 CFR 1024.15(d)"
    quote: "Any documents provided pursuant to this section shall be retained for 5 years after the date of execution."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### RESPA-ESCROW-ANALYSIS

Did the lender make an escrow account analysis with the aggregate method before it established the account? The rule reads the analysis date, the method and the date on which the account was established.

- `does_not_apply`: no escrow account is established.
- `satisfied`: an aggregate analysis has a date on or before the date of the account.
- `not_satisfied`: no analysis was made, it was made after the account was established, or it used another method.
- `unable_to_determine`: a date or the method is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(c)(2)"
    quote: "Before establishing an escrow account, the servicer must conduct an escrow account analysis to determine the amount the borrower must deposit into the escrow account"
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(c)(4)"
    quote: "All servicers must use the aggregate accounting method in conducting escrow account analyses."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### RESPA-ESCROW-CUSHION

Is the cushion within the limit? The rule reads the cushion, the estimated total annual disbursements, and a lower limit of the loan documents or of State law when the file records one.

The limit is one-sixth of the estimated total annual disbursements, or the lower recorded limit.

- `does_not_apply`: no escrow account is established.
- `satisfied`: the cushion is not more than the limit. A cushion of zero is satisfied.
- `review_required`: the cushion is more than the limit, and the file records a voluntary agreement of 12 CFR 1024.17(f)(2)(iii) for one escrow accounting year.
- `not_satisfied`: the cushion is more than the limit, and the file records no such agreement or records one for more than one escrow accounting year.
- `unable_to_determine`: the cushion or the annual disbursements are not recorded.

Probe P23: a cushion of 700 with a limit of 600 is `not_satisfied` with no agreement, and `review_required` with a recorded agreement for one escrow accounting year.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(c)(5), cushion limit"
    quote: "The cushion must be no greater than one-sixth"
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(c)(5), annual disbursements"
    quote: "of the estimated total annual disbursements from the escrow account."
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(c)(8)"
    quote: "If any such documents provide for lower cushion limits, then the terms of the loan documents apply."
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(d)(2)(ii)"
    quote: "the lowest monthly target balance for the account shall be less than or equal to one-sixth of the estimated total annual escrow account disbursements or a lesser amount specified by state law or the mortgage document."
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(f)(2)(iii)"
    quote: "the servicer and the borrower may enter into a voluntary agreement for the forthcoming escrow accounting year for the borrower to deposit funds into the escrow account for that year greater than the limits established under paragraph (c) of this section. Such an agreement shall cover only one escrow accounting year"
outcomes: [satisfied, not_satisfied, review_required, unable_to_determine, does_not_apply]
```

### RESPA-ESCROW-SETTLEMENT-DEPOSIT

Is the escrow charge at settlement within the limit? The rule reads the amount charged at settlement, the amount that the file records as sufficient to pay the charges from the date of last payment to the initial payment date, the cushion limit of RESPA-ESCROW-CUSHION and the estimated total annual payments.

- `does_not_apply`: no escrow account is established.
- `satisfied`: the amount charged is not more than the sufficient amount plus the cushion limit.
- `review_required`: the amount charged is more than that sum, and the file records a voluntary agreement of 12 CFR 1024.17(f)(2)(iii) for one escrow accounting year.
- `not_satisfied`: the amount charged is more than that sum, and the file records no such agreement or records one for more than one escrow accounting year.
- `unable_to_determine`: the amount charged, the sufficient amount or the annual payments are not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(c)(1)(i), initial deposit"
    quote: "At the time a servicer creates an escrow account for a borrower, the servicer may charge the borrower an amount sufficient to pay the charges respecting the mortgaged property, such as taxes and insurance, which are attributable to the period from the date such payment(s) were last paid until the initial payment date."
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(c)(1)(i), cushion"
    quote: "In addition, the servicer may charge the borrower a cushion that shall be no greater than one-sixth"
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(c)(1)(i), annual payments"
    quote: "of the estimated total annual payments from the escrow account."
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(f)(2)(iii)"
    quote: "the servicer and the borrower may enter into a voluntary agreement for the forthcoming escrow accounting year for the borrower to deposit funds into the escrow account for that year greater than the limits established under paragraph (c) of this section. Such an agreement shall cover only one escrow accounting year"
outcomes: [satisfied, not_satisfied, review_required, unable_to_determine, does_not_apply]
```

### RESPA-ESCROW-MONTHLY-PAYMENT

Is the monthly escrow payment that the loan sets within the limit? The rule reads the monthly escrow payment, the number of escrow payments in a year, the estimated total annual escrow payments, a recorded amount that is added to maintain the cushion and a recorded voluntary agreement.

The text sets the limits for monthly payments and says that for "biweekly or any other payment period" the requirements "shall be modified accordingly". It gives no formula for another period. With a recorded number of escrow payments in a year other than 12, the rule is `review_required`.

- `does_not_apply`: no escrow account is established.
- `satisfied`: the number of escrow payments in a year is 12 or is not recorded as another number, and the monthly payment is not more than one-twelfth of the annual payments, rounded up to the next whole cent.
- `review_required`: the file records a number of escrow payments in a year other than 12. Or the monthly payment is more than that amount, and the file records the whole excess as an amount to maintain a cushion. Or the monthly payment is more than that amount, and the file records a voluntary agreement of 12 CFR 1024.17(f)(2)(iii) for one escrow accounting year.
- `not_satisfied`: the number of payments is 12, the monthly payment is more than that amount, the file records no such amount for the whole excess, and the file records no such agreement or records one for more than one escrow accounting year.
- `unable_to_determine`: the monthly payment or the annual payments are not recorded.

Probe P22: a payment of 900 with annual disbursements of 3600 and a recorded number of 4 payments in a year is `review_required`. With 12 payments in a year the same payment is `not_satisfied`.

Institution reading (not a word of the regulation; counsel must confirm): the quoted text states no rounding. The institution reads a payment as an amount in whole cents. One-twelfth of a total is often not a whole number of cents, so the limit is one-twelfth rounded up to the next whole cent. A payment that is one cent or more above that amount is more than the limit. See the issue "RESPA-ESCROW-MONTHLY-PAYMENT: rounding".

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(c)(1)(ii), monthly sum"
    quote: "Throughout the life of an escrow account, the servicer may charge the borrower a monthly sum equal to one-twelfth"
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(c)(1)(ii), annual escrow payments"
    quote: "of the total annual escrow payments which the servicer reasonably anticipates paying from the account."
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(c)(1)(ii), cushion"
    quote: "In addition, the servicer may add an amount to maintain a cushion no greater than one-sixth"
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(c)(1)(ii), annual payments"
    quote: "of the estimated total annual payments from the account."
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(a)"
    quote: "If an escrow account involves biweekly or any other payment period, the requirements in this section shall be modified accordingly."
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(f)(2)(iii)"
    quote: "the servicer and the borrower may enter into a voluntary agreement for the forthcoming escrow accounting year for the borrower to deposit funds into the escrow account for that year greater than the limits established under paragraph (c) of this section. Such an agreement shall cover only one escrow accounting year"
outcomes: [satisfied, not_satisfied, review_required, unable_to_determine, does_not_apply]
```

### RESPA-ESCROW-PREACCRUAL

Does the account require funds before the disbursement date needs them? The rule reads whether the analysis uses pre-accrual.

- `does_not_apply`: no escrow account is established.
- `satisfied`: the file records that the analysis uses no pre-accrual.
- `not_satisfied`: the file records pre-accrual.
- `unable_to_determine`: it is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(c)(6)"
    quote: "A servicer must not practice pre-accrual."
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(b) (Pre-accrual)"
    quote: "is a practice some servicers use to require borrowers to deposit funds, needed for disbursement and maintenance of a cushion, in the escrow account some period before the disbursement date."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### RESPA-ESCROW-STATEMENT-TIMING

Did the borrower get the initial escrow account statement in time? The rule reads whether an account is established, whether it is a condition of the loan, the settlement date, the date on which the account was established, the delivery date of the statement and the review date. This rule is for each account that is established at or before settlement, also an account that is not a condition of the loan.

The last day is 45 calendar days after settlement for an account that is a condition of the loan. For another account it is 45 calendar days after `escrow.established_date`.

- `does_not_apply`: the file records that no escrow account is established.
- `satisfied`: the delivery date is on or before the last day. A statement at settlement is satisfied.
- `not_satisfied`: the delivery date is after the last day, or the file records no delivery and the review date is after the last day.
- `unable_to_determine`: it is not recorded whether an account is established. Or the account is established and is a condition of the loan, and the settlement date is not recorded. Or the account is established and is not a condition of the loan, and `escrow.established_date` is not recorded. Or the delivery is not recorded. Or no delivery is recorded and the last day has not passed.

An account that is established and is not a condition of the loan is never `does_not_apply`. Probe P5: with the account established, `escrow.condition_of_loan` false, no delivery and no `escrow.established_date`, the rule is `unable_to_determine` and the missing fact is `escrow.established_date`. With `escrow.established_date` 2026-11-02, no delivery and a review date of 2027-06-01, it is `not_satisfied`.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(b) (Delivery)"
    quote: "the placing of a document in the United States mail, first-class postage paid, addressed to the last known address of the recipient. Hand delivery also constitutes delivery."
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(b) (Submission)"
    quote: "Submission (of an escrow account statement) means the delivery of the statement."
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(g)(1)"
    quote: "the servicer shall submit an initial escrow account statement to the borrower at settlement or within 45 calendar days of settlement for escrow accounts that are established as a condition of the loan."
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(c)(2)"
    quote: "Upon completing the initial escrow account analysis, the servicer must prepare and deliver an initial escrow account statement to the borrower, as set forth in paragraph (g) of this section."
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(g)(2)"
    quote: "For escrow accounts established after settlement (and which are not a condition of the loan), a servicer shall submit an initial escrow account statement to a borrower within 45 calendar days of the date of establishment of the escrow account."
  - source: usc-12-2609
    cite: "12 U.S.C. 2609(c)(1)(A)"
    quote: "Any servicer that has established an escrow account in connection with a federally related mortgage loan shall submit to the borrower for which the escrow account has been established a statement"
  - source: usc-12-2609
    cite: "12 U.S.C. 2609(c)(1)(B)"
    quote: "shall be submitted to the borrower at closing with respect to the property for which the mortgage loan is made or not later than the expiration of the 45-day period beginning on the date of the establishment of the escrow account."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### RESPA-ESCROW-STATEMENT-CONTENT

Does the initial escrow account statement have the required content? The rule reads each of these items: the monthly mortgage payment, the part that goes into escrow, the itemized estimated charges, their anticipated disbursement dates, the cushion, the trial running balance, each discretionary payment that is part of the monthly payment, the form of the statement and the identification of each payee. The form item is that the statement is a separate document, or the file records that it is part of the HUD-1 or HUD-1A settlement statement. The payee items are that the statement identifies each taxing body or insurer (by name or by the use of the funds), and that it shows each payment and disbursement date of a payee that gets more than one payment in the escrow account computation year.

- `does_not_apply`: no escrow account is established.
- `satisfied`: each required item is recorded as present.
- `not_satisfied`: one item or more is recorded as absent, or the file records that no statement was prepared.
- `unable_to_determine`: no item is recorded as absent, and one item or more, or the statement, is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(g)(1)(i), payment and charges"
    quote: "The initial escrow account statement shall include the amount of the borrower's monthly mortgage payment and the portion of the monthly payment going into the escrow account and shall itemize the estimated taxes, insurance premiums, and other charges that the servicer reasonably anticipates to be paid from the escrow account during the escrow account computation year and the anticipated disbursement dates of those charges."
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(g)(1)(i), cushion and trial balance"
    quote: "The initial escrow account statement shall indicate the amount that the servicer selects as a cushion. The statement shall include a trial running balance for the account."
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(l)"
    quote: "Any borrower's discretionary payment (such as credit life or disability insurance) made as part of a monthly mortgage payment is to be noted on the initial and annual statements."
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(g)(1)(ii)"
    quote: "If the servicer does not incorporate the initial escrow account statement into the HUD-1 or HUD-1A settlement statement, then the servicer shall submit the initial escrow account statement to the borrower as a separate document."
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(h)(3), several payments"
    quote: "If a particular payee, such as a taxing body, receives more than one payment during the escrow account computation year, the statement shall indicate each payment and disbursement date."
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(h)(3), several payees"
    quote: "If there are several taxing authorities or insurers, the statement shall identify each taxing body or insurer"
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### RESPA-ESCROW-DISBURSEMENT-BASIS

Does loan approval or a loan term depend on the borrower's agreement to a different disbursement basis or date? The rule reads one fact: whether the file records that loan approval or a term of the loan is conditioned on the borrower's agreement to a different disbursement basis (installment or annual) or disbursement date for property taxes.

- `does_not_apply`: no escrow account is established.
- `satisfied`: the file records that neither loan approval nor any term of the loan is conditioned on such an agreement.
- `not_satisfied`: the file records that loan approval or a term of the loan is conditioned on such an agreement.
- `unable_to_determine`: the fact is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1024-17-2026-12-07
    cite: "12 CFR 1024.17(k)(4)"
    quote: "The borrower must voluntarily agree; neither loan approval nor any term of the loan may be conditioned on the borrower's agreeing to a different disbursement basis or disbursement date."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### RESPA-COUNSELING-LIST-TIMING

Did the applicant get the list of homeownership counseling organizations in time? The rule reads the date of the application, the date of the list, the date of a denial or withdrawal, the review date, whether the loan is a reverse mortgage transaction subject to 12 CFR 1026.33(a), a timeshare loan or a home equity line of credit, and who provided the list. A mortgage broker or dealer can provide the list.

The last day is the third business day after the lender, broker or dealer received the application or information sufficient to complete it. The case records the last day.

Business day. 12 CFR 1024.2 defines a business day as a day on which the offices of the business entity are open to the public for carrying on substantially all of its business functions. For a home equity line, the first sentence of 12 CFR 1026.2(a)(6) defines the business day as a day on which the creditor's offices are open to the public for carrying on substantially all of its business functions. Both definitions use the days on which the offices are open. The list of sections with another definition in 12 CFR 1026.2(a)(6) does not name 12 CFR 1026.40. So one recorded third business day serves both tests. The calendar of the institution is a recorded fact. With no recorded third business day, the outcome is `unable_to_determine`.

Home equity line. For a federally related mortgage loan that is a home equity line of credit subject to 12 CFR 1026.40, 12 CFR 1024.20(b) permits the timing of 12 CFR 1026.40(b). That paragraph requires the disclosures at the time an application is provided. It permits a delay of up to three business days after receipt of the application only in the cases that it names (an application in a magazine or other publication, or an application received by telephone or through an intermediary agent or broker). It gives no later day than the third business day of 12 CFR 1024.20(a)(1). So a late or missing list on a home equity line is `not_satisfied`, as it is for any other loan. This is an institution reading that counsel must confirm (see the issue file).

More than one lender or applicant. Only one list is required (12 CFR 1024.20(a)(6)). It may be provided to any loan applicant with primary liability on the mortgage loan obligation. The lenders agree among themselves which lender provides it. That agreement is not a fact of one loan file: the evaluator tests no such agreement. A list provided to any applicant with primary liability counts as the list.

Reverse mortgage. Two different facts apply. The coverage fact is the one of 12 CFR 1024.2(b) (Federally related mortgage loan)(1)(ii)(F), a home equity conversion mortgage issued by a maker of mortgage loans. It is a coverage test and it does not remove the list duty. The exemption of 12 CFR 1024.20(c)(1) reads a separate fact: the loan is a reverse mortgage transaction subject to 12 CFR 1026.33(a). Only this second fact gives `does_not_apply`. If it is not recorded, the outcome is not `does_not_apply`.

The text names the lender, a mortgage broker and a dealer. A list that another person provided counts as no list. A list with no recorded provider is not a pass. An exemption that is not recorded does not remove a recorded late list.

- `does_not_apply`: the file records that the loan is a reverse mortgage transaction subject to 12 CFR 1026.33(a) or is secured by a timeshare, or the lender denied the application or the applicant withdrew it before the end of the last day.
- `satisfied`: the list was provided on or before the last day.
- `not_satisfied`: the list was provided after the last day, or none was provided and the review date is after the last day. This holds also for a home equity line of credit.
- `unable_to_determine`: the last day or the list is not recorded, or no list was provided and the review date is on or before the last day.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1024-20-2026-12-07
    cite: "12 CFR 1024.20(a)(1)"
    quote: "not later than three business days after a lender, mortgage broker, or dealer receives an application, or information sufficient to complete an application, the lender must provide the loan applicant with a clear and conspicuous written list of homeownership counseling organizations"
  - source: ecfr-12-cfr-1024-20-2026-12-07
    cite: "12 CFR 1024.20(a)(5)"
    quote: "if, before the end of the three-business-day period provided in paragraph (a)(1) of this section, the lender denies the application or the loan applicant withdraws the application."
  - source: ecfr-12-cfr-1024-20-2026-12-07
    cite: "12 CFR 1024.20(b)"
    quote: "may comply with the timing and delivery requirements set out in either paragraph (a) of this section or 12 CFR 1026.40(b)."
  - source: ecfr-12-cfr-1026-40-2026-12-10
    cite: "12 CFR 1026.40(b), time of application"
    quote: "The disclosures and brochure required by paragraphs (d) and (e) of this section shall be provided at the time an application is provided to the consumer."
  - source: ecfr-12-cfr-1026-40-2026-12-10
    cite: "12 CFR 1026.40(b), three business days"
    quote: "The disclosures and the brochure may be delivered or placed in the mail not later than three business days following receipt of a consumer's application in the case of applications contained in magazines or other publications, or when the application is received by telephone or through an intermediary agent or broker."
  - source: ecfr-12-cfr-1026-2-2026-12-10
    cite: "12 CFR 1026.2(a)(6)"
    quote: "Business day means a day on which the creditor's offices are open to the public for carrying on substantially all of its business functions."
  - source: ecfr-12-cfr-1024-20-2026-12-07
    cite: "12 CFR 1024.20(a)(6)"
    quote: "If there is more than one loan applicant, the required list of homeownership counseling organizations may be provided to any loan applicant with primary liability on the mortgage loan obligation."
  - source: ecfr-12-cfr-1024-2-2026-12-07
    cite: "12 CFR 1024.2(b) (Federally related mortgage loan)(1)(ii)(F)"
    quote: "Is the subject of a home equity conversion mortgage, also frequently called a “reverse mortgage,” issued by any maker of mortgage loans specified in paragraphs (1)(ii)(A) through (D) of this definition."
  - source: ecfr-12-cfr-1024-20-2026-12-07
    cite: "12 CFR 1024.20(c)(1)"
    quote: "A lender is not required to provide an applicant for a reverse mortgage transaction subject to 12 CFR 1026.33(a) the list of homeownership counseling organizations required under this section."
  - source: ecfr-12-cfr-1024-20-2026-12-07
    cite: "12 CFR 1024.20(c)(2)"
    quote: "A lender is not required to provide an applicant for a mortgage loan secured by a timeshare, as described under 11 U.S.C. 101(53D)"
  - source: ecfr-12-cfr-1024-20-2026-12-07
    cite: "12 CFR 1024.20(a)(3)"
    quote: "A mortgage broker or dealer may provide the list of homeownership counseling organizations required under this section to any loan applicant from whom it receives or for whom it prepares an application."
  - source: ecfr-12-cfr-1024-2-2026-12-07
    cite: "12 CFR 1024.2(b) (Business day)"
    quote: "a day on which the offices of the business entity are open to the public for carrying on substantially all of the entity's business functions."
  - source: ecfr-12-cfr-1024-2-2026-12-07
    cite: "12 CFR 1024.2(b) (Application)"
    quote: "means the submission of a borrower's financial information in anticipation of a credit decision relating to a federally related mortgage loan"
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### RESPA-COUNSELING-LIST-SOURCE

Did the list come from a permitted source and was it recent? The rule reads the source of the list, the date on which it was obtained and the date on which it was provided.

- `does_not_apply`: RESPA-COUNSELING-LIST-TIMING is `does_not_apply`.
- `satisfied`: the source is the Bureau web site, or data of the Bureau or HUD used by its instructions, and the list was obtained 30 days or less before it was provided.
- `not_satisfied`: the source is another one, the data was not used by its instructions, the list was obtained more than 30 days before, or the file records that no list was provided and RESPA-COUNSELING-LIST-TIMING is `not_satisfied`.
- `unable_to_determine`: the source or one of the two dates is not recorded, or the file records that no list was provided and RESPA-COUNSELING-LIST-TIMING is not `not_satisfied`. A list that is not yet due breaks no duty.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1024-20-2026-12-07
    cite: "12 CFR 1024.20(a)(1)"
    quote: "shall be obtained no earlier than 30 days prior to the time when the list is provided to the loan applicant from either:"
  - source: ecfr-12-cfr-1024-20-2026-12-07
    cite: "12 CFR 1024.20(a)(1)(i)"
    quote: "The Web site maintained by the Bureau for lenders to use in complying with the requirements of this section; or"
  - source: ecfr-12-cfr-1024-20-2026-12-07
    cite: "12 CFR 1024.20(a)(1)(ii)"
    quote: "Data made available by the Bureau or HUD for lenders to use in complying with the requirements of this section, provided that the data is used in accordance with instructions provided with the data."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### RESPA-COUNSELING-LIST-FORM

Does the list have the required form and delivery? The rule reads whether the list is written, clear and conspicuous, whether it gives organizations that serve the applicant's location, how it was delivered, and for electronic delivery whether the consumer consent was recorded.

- `does_not_apply`: RESPA-COUNSELING-LIST-TIMING is `does_not_apply`.
- `satisfied`: the list is written, clear and conspicuous, serves the applicant's location, and was given in person, mailed or delivered, with consent when it was electronic.
- `not_satisfied`: one of these items is recorded as absent, or the file records that no list was provided and RESPA-COUNSELING-LIST-TIMING is `not_satisfied`.
- `unable_to_determine`: no item is recorded as absent and one item or more is not recorded, or the file records that no list was provided and RESPA-COUNSELING-LIST-TIMING is not `not_satisfied`. A list that is not yet due breaks no duty.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1024-20-2026-12-07
    cite: "12 CFR 1024.20(a)(1)"
    quote: "the lender must provide the loan applicant with a clear and conspicuous written list of homeownership counseling organizations that provide relevant counseling services in the loan applicant's location."
  - source: ecfr-12-cfr-1024-20-2026-12-07
    cite: "12 CFR 1024.20(a)(4)"
    quote: "The list may be provided in electronic form, subject to compliance with the consumer consent and other applicable provisions of the Electronic Signatures in Global and National Commerce Act"
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```
