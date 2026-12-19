---
gist: "Read me when: you build or change the ATR evaluator, its tests, its response templates or its prompt."
regime: atr
prefix: ATR
title: Ability to repay and qualified mortgages
revision: 5
---

# Ability to repay and qualified mortgages - regime specification

## Current lender evidence

D17 is a separate lender review. Reconcile verified income, mortgage payments,
simultaneous loans, mortgage-related obligations and each tradeline to the
recorded debt, debt-to-income ratio and residual income. Use the dated
release tolerances for agreement only. Missing or conflicting components,
unmatched debts and unsupported exclusions require review. The subject
dwelling is not repayment evidence. A signed supported ability finding is
separate from the arithmetic. Nonpositive residual needs a second review; a
positive residual alone is insufficient. A documented portfolio qualified
mortgage claim is distinct from general repayment ability and is not itself
proof of a qualified mortgage. The legacy evaluator remains available for
historical replay. Annual fee arithmetic uses the selected release year and
does not establish the other conditions of a qualified mortgage.

## Scope

The evaluator reviews one loan file at origination. It decides:

- whether the repayment ability rules apply to the loan;
- whether the creditor made the repayment ability determination, considered the necessary factors and verified them;
- whether the creditor calculated the payments that the determination uses;
- whether a loan that the file calls a general qualified mortgage meets the conditions that a loan file can show;
- whether a prepayment penalty stays in the limits.

The facts come from the case. The evaluator does not read documents, calculate an annual percentage rate or calculate points and fees. A fact that is not recorded is never compliance.

The pinned sources are 12 CFR 1026.3, 1026.43 and 1026.36, Supplement I to 12 CFR part 1026 and 91 FR 80837 in `compliance_mcp/atr/pack/sources/`. They are the only regulation text. The evaluator uses only the comments of Supplement I and of 91 FR 80837 that a requirement quotes.

The loan origination specification has this regime under 038, AR-22 (reserved). It is not a source.

### How the requirements work together

- The four `ATR-APPLIES-*` requirements run first. `applies` means that the duties apply. `does_not_apply` means that they do not apply.
- When `ATR-APPLIES-PURPOSE` or `ATR-APPLIES-SCOPE` gives `does_not_apply`, the regime does not apply. No other requirement runs.
- When `ATR-APPLIES-REPAYMENT` gives `does_not_apply`, the repayment ability and qualified mortgage requirements do not run. The prepayment penalty requirements still run.
- When `ATR-APPLIES-REPAYMENT` gives `does_not_apply`, `ATR-APPLIES-REFINANCE` does not run, because paragraph (d) is one of the paragraphs (c) through (f) that the exemption removes.
- When an `ATR-APPLIES-*` requirement gives `unable_to_determine` or `review_required`, the other requirements still run.
- The `ATR-QM-*` requirements, except `ATR-QM-PACE`, read the fact "qualified mortgage designation". The values are `none`, `general` (paragraph (e)(2)), `small_creditor` (paragraph (e)(5), (e)(6) or (f)) `agency` (paragraph (e)(4)) and `seasoned` (paragraph (e)(7)). `none` gives `does_not_apply`. `small_creditor` and `agency` give `review_required`. `seasoned` gives `review_required`, except in `ATR-QM-PACE` and `ATR-PREPAY-PERMITTED`, which give `not_satisfied`. A designation that is not recorded gives `unable_to_determine`. Only `general` gives a test.
- The evaluator checks the repayment ability requirements also for a loan that is a qualified mortgage. It does not give the safe harbor or the presumption of compliance. The next two points change only the compliance result of a failed requirement.
- Paragraph (c)(2) begins "Except as provided otherwise in paragraphs (d), (e), and (f)", so a creditor of a qualified mortgage need not meet each factor of paragraph (c). The requirements that only paragraph (c) requires are `ATR-DETERMINATION`, `ATR-CONSIDER-EMPLOYMENT`, `ATR-PAYMENT-CALCULATION`, `ATR-SIMULTANEOUS-LOAN`, `ATR-MORTGAGE-OBLIGATIONS`, `ATR-CONSIDER-CREDIT-HISTORY` and `ATR-VERIFY-EMPLOYMENT`. When the designation is `general`, each `ATR-QM-*` result is `satisfied`, `ATR-CONSIDER-INCOME`, `ATR-CONSIDER-DEBTS`, `ATR-CONSIDER-DTI`, `ATR-VERIFY-INCOME` and `ATR-VERIFY-DEBTS` are `satisfied`, and the loan is not a higher-priced covered transaction, a `not_satisfied` result of one of these seven requirements gives the classification `Potential Issue` and the compliance result `Review Required`, not `Non-Compliant`. The result stays `Non-Compliant` when any other requirement is `not_satisfied`. `ATR-QM-PACE` is an `ATR-QM-*` result of this test. (Probe cases Q2 and Q3.)
- The test "not a higher-priced covered transaction" of that mapping uses the rate spread of 1026.43(b)(4). For a loan whose interest rate may or will change within the first five years after the first regular periodic payment is due, the annual percentage rate of the test treats the maximum interest rate that may apply in that period as the rate for the full term, as the second sentence of (b)(4) says. When the file does not record that annual percentage rate, the test is not met.
- While `ATR-APPLIES-REFINANCE` gives `review_required`, a `not_satisfied` result of a requirement that only paragraph (c) requires gives the same mapping: `Potential Issue` and `Review Required`, not `Non-Compliant`. The exemption of paragraph (d)(3) waits for a reviewer. (Probe case P22c.) When `ATR-APPLIES-REFINANCE` gives `does_not_apply`, the requirements that only paragraph (c) requires do not run. The five income and debt requirements (`ATR-CONSIDER-INCOME`, `ATR-CONSIDER-DEBTS`, `ATR-CONSIDER-DTI`, `ATR-VERIFY-INCOME` and `ATR-VERIFY-DEBTS`) run only when the qualified mortgage designation is not `none`, because paragraph (e)(2)(v) of a qualified mortgage requires them. The `ATR-QM-*` and `ATR-PREPAY-*` requirements run, and the classification stays `Covered`.
- When `ATR-APPLIES-PURPOSE` or `ATR-APPLIES-SCOPE` gives `unable_to_determine`, the classification is `Unable To Determine`. A `not_satisfied` rule does not then give `Non-Compliant`, because the file does not show that the duty exists (suite convention S-1). The compliance result is `Potential Issue` and the status is `Unable To Determine` when a rule is `not_satisfied`, and `Unable To Determine` in all other cases.
- Suite convention S-3: `Non-Compliant` needs one `not_satisfied` rule with the basis `regulatory`. When each `not_satisfied` rule of a record has the basis `institution_policy` (mark P or S), the compliance result is `Potential Issue`, not `Non-Compliant`. The only requirement with the mark S is `ATR-DTI-AGREEMENT`, and its outcomes do not include `not_satisfied`, so this case does not arise today. The mapping holds if a later change adds such an outcome.
- A covered loan that is exempt from repayment ability and has no prepayment penalty has the compliance result `Not Applicable`.
- The `ATR-VERIFY-*` requirements read three facts of each record: `record_type`, `record_prepared_by` and `record_reviewed_by`. The values of the two party facts are `consumer`, `creditor`, `creditor_agent`, `mortgage_broker`, `mortgage_broker_agent` and `third_party`. `record_reviewed_by` also has the value `none`. A record that a person other than the consumer, the creditor, the mortgage broker or their agents prepared or reviewed is a third-party record (1026.43(b)(13)(i)). The evaluator reads the party that the file records. It does not decide whether a reviewer is an appropriate person.
- The rules read these words of `record_type`, as a closed list: `none` (no record), `stated` (a statement of the consumer), `filed_tax_return` ((b)(13)(ii)), `creditor_account_record` ((b)(13)(iii)), `creditor_employee_record` ((b)(13)(iv), for a consumer who is an employee of the creditor or the broker) and `other_record` (a record that (b)(13)(i) decides by its preparer and reviewer). A word outside the list gives `unable_to_determine`, never `not_satisfied`.

### Pack values

The regulation adjusts the dollar amounts of the qualified mortgage limits each year. The rules read these amounts from the pack values, with an effective date: the loan amount tiers and the dollar limits of points and fees, and the loan amount tiers of the rate spread. The percentages and the percentage points are in the quoted text.

The pack holds one dated record for each year from 2024 to 2027. The year of the consummation date selects the record. Each record holds the points and fees tiers and dollar limits, in this order: the 3 percent tier, the dollar tier, its limit, the 5 percent tier, the low tier and its limit. The two price tiers of a record equal its first two amounts. The amounts come from the official interpretation, as the final rule 91 FR 80837 (source `fr-91-80837`) prints them:

| Year | 3 percent tier | Dollar tier | Dollar limit | 5 percent tier | Low tier | Low limit |
| --- | --- | --- | --- | --- | --- | --- |
| 2024 | 130461 | 78277 | 3914 | 26092 | 16308 | 1305 |
| 2025 | 134841 | 80905 | 4045 | 26968 | 16855 | 1348 |
| 2026 | 137958 | 82775 | 4139 | 27592 | 17245 | 1380 |
| 2027 | 143215 | 85929 | 4296 | 28643 | 17902 | 1432 |

- The price tiers of a year are its first two amounts: 130461 and 78277 (2024), 134841 and 80905 (2025), 137958 and 82775 (2026), 143215 and 85929 (2027).
- Each amount is in a quote of the source `fr-91-80837` that an authority of `ATR-QM-POINTS-FEES` or `ATR-QM-PRICE` holds.
- Do not quote an amount from Supplement I. Its comment 43(e)(3)(ii)-1.xi.D for 2025 prints $1,305. The final rule 91 FR 80837 corrects it to $1,348 and the pack holds $1,348.
- A consummation date before 2024 or after 2027 has no record. A rule that needs a dated amount gives `unable_to_determine` and reports the missing fact `pack_amounts_for_consummation_date`. It never reports `consummation_date` for this reason.
- The probe cases give these outcomes. R1: loan 60000, total loan amount 58000, points and fees 2950, consummation in 2026: the 2026 limit is 5 percent of 58000, which is $2,900, so `ATR-QM-POINTS-FEES` is `not_satisfied`. R2: loan 12500, total loan amount 12000, points and fees 990, consummation in 2026: the limit is 8 percent of 12000, which is $960, so `not_satisfied`. P5a: loan 120000, total loan amount 118000, points and fees 4000, consummation in 2026: the limit is $4,139, so `satisfied`. P5b: loan 90000, points and fees 3500, consummation in 2026: the limit is $4,139, so `satisfied`. P5c: first lien, loan 120000, spread 2.5, consummation in 2026: the tier limit is 3.5, so `ATR-QM-PRICE` is `satisfied`. P5d: first lien, loan 80000, spread 4.0, consummation in 2026: the loan is below $82,775 and the limit is 6.5, so `satisfied`. A spread of 3.5 for a loan of 80000 in 2026 is also `satisfied`.

`pack/annual_amounts.yaml` holds only these amounts. Its source type is `reference_data`. It holds no tolerance.

The pack file `pack/thresholds.yaml` holds two agreement tolerances for `ATR-DTI-AGREEMENT`. They are values of institution policy. They do not depend on the year of the consummation date, and no rule reads them from a dated record. `ATR-CONSIDER-DTI` and `ATR-DTI-AGREEMENT` give the same result for a consummation date in any year, including a date before 2024 or after 2027 (probe cases P1 and P14: the sample loan of 2024-05-01, and dates of 2025-12-31 and 2027-01-04, do not give `unable_to_determine` for these two rules).

- `dti_agreement_tolerance_points`: 0.05 percentage points for a debt-to-income ratio.
- `residual_agreement_tolerance_dollars`: 0.50 dollars for a residual income.

## Out of scope

- Pricing of the loan. The annual percentage rate, the average prime offer rate and the points and fees are facts of the case.
- Whether the determination was reasonable and in good faith. A reviewer judges it.
- A minimum residual income or a maximum debt-to-income ratio of the institution.
- Qualified mortgages of the paragraphs (e)(4), (e)(5), (e)(6), (e)(7) and (f).
- Funds pricing, loan servicing and the general ledger.
- Definitions that are in sections that the pack does not pin. The case gives the result of each as a fact.
- The pinned definitions of 1026.43(b)(3) (fully indexed rate), (b)(7) (maximum loan amount) and (b)(12) (simultaneous loan). The case gives the value of each as a fact. The evaluator does not calculate them.
- The points and fees cure of 1026.43(e)(3)(iii) and (iv). Paragraph (e)(3)(iii) is for "covered transactions consummated on or before January 10, 2021", so it cannot apply to a file at origination now.
- The official commentary, except the comments that a requirement quotes. The pack pins Supplement I to 12 CFR part 1026, 91 FR 80837 and 12 CFR 1026.36. The evaluator uses only the comments that an authority quotes, and no other comment.
- Duties of the pinned sections that the evaluator does not decide. The issue file `specs/regimes/issues/atr.md` lists them.

## Requirements

### ATR-APPLIES-PURPOSE

Is the credit outside Regulation Z because of its purpose or its borrower?

The rule reads the primary purpose of the credit (consumer, business, commercial or agricultural) and whether the borrower is a natural person.

- `does_not_apply`: the primary purpose is business, commercial or agricultural, or the borrower is not a natural person.
- `applies`: the primary purpose is consumer and the borrower is a natural person.
- `unable_to_determine`: the purpose or the borrower type is not recorded, and no recorded fact gives `does_not_apply`.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-3-2026-12-07
    cite: "12 CFR 1026.3(a)(1)"
    quote: "An extension of credit primarily for a business, commercial or agricultural purpose."
  - source: ecfr-12-cfr-1026-3-2026-12-07
    cite: "12 CFR 1026.3(a)(2)"
    quote: "An extension of credit to other than a natural person, including credit to government agencies or instrumentalities."
  - source: ecfr-12-cfr-1026-3-2026-12-07
    cite: "12 CFR 1026.3(a)"
    quote: "(a) Business, commercial, agricultural, or organizational credit. (1) An extension of credit primarily for a business, commercial or agricultural purpose."
outcomes: [applies, does_not_apply, unable_to_determine]
```

### ATR-APPLIES-SCOPE

Is the loan a closed-end credit transaction that is secured by a dwelling?

The rule reads whether a dwelling secures the loan, whether the loan is a home equity line of credit and whether the security is an interest in a timeshare plan.

- `does_not_apply`: no dwelling secures the loan, or the loan is a home equity line of credit, or the security is a timeshare interest.
- `applies`: a dwelling secures the loan, and the loan is not one of the two exclusions.
- `unable_to_determine`: a necessary fact is not recorded, and no recorded fact gives `does_not_apply`.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(a)"
    quote: "This section applies to any consumer credit transaction that is secured by a dwelling, as defined in § 1026.2(a)(19), including any real property attached to a dwelling, other than:"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(a)(1)"
    quote: "A home equity line of credit subject to § 1026.40;"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(a)(2)"
    quote: "A mortgage transaction secured by a consumer's interest in a timeshare plan, as defined in 11 U.S.C. 101(53(D)); or"
outcomes: [applies, does_not_apply, unable_to_determine]
```

### ATR-APPLIES-REPAYMENT

Is the loan exempt from the repayment ability and qualified mortgage paragraphs (c) through (f)?

The rule reads the exemption type of the file and, for a temporary loan or a construction phase, the term in months. For the exemption type `construction_phase` it also reads the fact `permanent_phase_in_this_case`.

- `does_not_apply`: the loan is a reverse mortgage, a bridge loan with a term of 12 months or less, a construction phase of 12 months or less of a construction-to-permanent loan, a Housing Finance Agency program loan, a loan of a creditor of paragraph (a)(3)(v)(A), (B) or (C), or a loan of the Emergency Economic Stabilization Act program. The exemption of (C) applies only when the file records that the creditor has the commitment with a participating jurisdiction and does a HOME project. A recorded "no" gives `applies`, and a fact that is not recorded gives `unable_to_determine`.
- The exemption type `construction_phase` is for a case that holds only the construction phase. The permanent phase of the loan is a case of its own, with the exemption type `none` (comment 43(a)(3)-2: the two phases may be treated as separate transactions). When the file records the fact `permanent_phase_in_this_case` as true, the outcome is `applies` and the duties run. A construction phase case with that fact not recorded is treated as a case with the construction phase only.
- `exemption_term_months` is the initial term of the bridge loan or of the construction phase. It does not include a renewal of one year or less (comment 43(a)(3)-1).
- The exemption type `downpayment_assistance_provider` means that the file records both the designation under 24 CFR 200.194(a) and the operation under the regulations of the U.S. Department of Housing and Urban Development that apply to such persons. Paragraph (a)(3)(v)(B) states both conditions. The evaluator reads the exemption type and does not test either condition.
- `applies`: the file records no exemption, or the term is more than 12 months for a bridge loan or a construction phase, or the file records that the case holds the permanent phase, or the file claims the exemption of paragraph (a)(3)(v)(D) (the evaluator does not decide it).
- `unable_to_determine`: the exemption type is not recorded, or the term of a bridge loan or a construction phase is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(a)(3)(i)"
    quote: "A reverse mortgage subject to § 1026.33;"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(a)(3)(ii)"
    quote: "A temporary or “bridge” loan with a term of 12 months or less, such as a loan to finance the purchase of a new dwelling where the consumer plans to sell a current dwelling within 12 months or a loan to finance the initial construction of a dwelling;"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(a)(3)(iii)"
    quote: "A construction phase of 12 months or less of a construction-to-permanent loan;"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(a)(3)(iv)"
    quote: "An extension of credit made pursuant to a program administered by a Housing Finance Agency, as defined under 24 CFR 266.5;"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(a)(3)(v)(A)"
    quote: "A creditor designated as a Community Development Financial Institution, as defined under 12 CFR 1805.104(h);"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(a)(3)(v)(B)"
    quote: "A creditor designated as a Downpayment Assistance through Secondary Financing Provider, pursuant to 24 CFR 200.194(a), operating in accordance with regulations prescribed by the U.S. Department of Housing and Urban Development applicable to such persons;"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(a)(3)(v)(C)"
    quote: "A creditor designated as a Community Housing Development Organization provided that the creditor has entered into a commitment with a participating jurisdiction and is undertaking a project under the HOME program"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(a)(3)(vi)"
    quote: "An extension of credit made pursuant to a program authorized by sections 101 and 109 of the Emergency Economic Stabilization Act of 2008 (12 U.S.C. 5211; 5219);"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(a)(3)"
    quote: "(3) For purposes of paragraphs (c) through (f) of this section:"
outcomes: [applies, does_not_apply, unable_to_determine]
```

### ATR-APPLIES-REFINANCE

When the file claims the exemption for the refinancing of a non-standard mortgage, are its conditions met?

The rule reads the claim; the creditor relation to the current loan; the type of each of the two mortgages; the term, rate fixed period, points and fees result and use of proceeds of the new loan; the two monthly payments; the application date, the recast date and the late payments of the old loan; the consummation date of the old loan and whether it was made under paragraph (c) or (e); and whether the creditor considered that the new loan likely prevents a default. The regulation does not give a number for "materially lower". Comment 43(d)(2)(ii)-1 says that a payment reduction of 10 percent or more meets the standard in all cases. The case gives the two payments as facts, calculated under paragraph (d)(5); the evaluator does not check that calculation. A smaller reduction is for a reviewer.

The conditions are:

- The creditor is the current holder of the old loan or the servicer that acts for the holder.
- The old loan is an adjustable-rate mortgage with an introductory fixed rate of one year or longer, an interest-only loan or a negative amortization loan.
- The new loan has regular payments with no increase of principal, no deferral of principal and no balloon payment. Its points and fees stay in the limit of paragraph (e)(3). Its term is 40 years or less. Its rate is fixed for at least five years. Its proceeds only pay off the old principal and the closing charges.
- The creditor received the written application no later than two months after the recast.
- The consumer made no more than one payment more than 30 days late in the 12 months before the application, and none in the last six months.
- An old loan that was consummated on or after 2014-01-10 was made under paragraph (c) or (e).
- The creditor considered whether the new loan likely prevents a default.

With each other condition met, a reduction of 10 percent gives `does_not_apply`, a reduction of less than 10 percent (for example 5 percent) gives `review_required`, and a reduction of zero gives `applies`.

The outcomes are:

- `applies`: the file does not claim the exemption, or a recorded fact fails a condition. A new payment that is not lower than the old payment fails.
- `does_not_apply`: all other conditions are met and the new payment is at least 10 percent lower than the old payment. The creditor "is not required to comply with the requirements of paragraph (c)", so the requirements that only paragraph (c) requires do not run.
- `review_required`: all other conditions are met and the new payment is lower, but less than 10 percent lower. A reviewer judges whether it is materially lower. The result mapping of "How the requirements work together" applies to a failed paragraph (c) requirement.
- `unable_to_determine`: the claim is not recorded, or a fact that a claimed exemption needs is not recorded and no recorded fact fails a condition.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(d)(2)(i)"
    quote: "The creditor for the standard mortgage is the current holder of the existing non-standard mortgage or the servicer acting on behalf of the current holder;"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(d)(2)(ii)"
    quote: "The monthly payment for the standard mortgage is materially lower than the monthly payment for the non-standard mortgage, as calculated under paragraph (d)(5) of this section."
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(d)(2)(iii)"
    quote: "The creditor receives the consumer's written application for the standard mortgage no later than two months after the non-standard mortgage has recast."
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(d)(2)(iv)"
    quote: "The consumer has made no more than one payment more than 30 days late on the non-standard mortgage during the 12 months immediately preceding the creditor's receipt of the consumer's written application for the standard mortgage."
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(d)(2)(v)"
    quote: "The consumer has made no payments more than 30 days late during the six months immediately preceding the creditor's receipt of the consumer's written application for the standard mortgage; and"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(d)(2)(vi)"
    quote: "If the non-standard mortgage was consummated on or after January 10, 2014, the non-standard mortgage was made in accordance with paragraph (c) or (e) of this section, as applicable."
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(d)(3)(ii)"
    quote: "The creditor has considered whether the standard mortgage likely will prevent a default by the consumer on the non-standard mortgage once the loan is recast."
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(d)(1)(i)(A)"
    quote: "An adjustable-rate mortgage, as defined in § 1026.18(s)(7)(i), with an introductory fixed interest rate for a period of one year or longer;"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(d)(1)(ii)(A)"
    quote: "That provides for regular periodic payments that do not:"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(d)(1)(ii)(B)"
    quote: "For which the total points and fees payable in connection with the transaction do not exceed the amounts specified in paragraph (e)(3) of this section;"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(d)(1)(ii)(E)"
    quote: "For which the proceeds from the loan are used solely for the following purposes:"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(d)(1)(ii)(C)"
    quote: "For which the term does not exceed 40 years;"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(d)(1)(ii)(D)"
    quote: "For which the interest rate is fixed for at least the first five years after consummation; and"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(d)"
    quote: "(d) Refinancing of non-standard mortgages —(1) Definitions. For purposes of this paragraph (d), the following definitions apply:"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(d)(3)"
    quote: "A creditor is not required to comply with the requirements of paragraph (c) of this section if:"
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 43(d)(2)(ii)-1"
    quote: "In all cases, a payment reduction of 10 percent or more meets the “materially lower” standard."
outcomes: [applies, does_not_apply, review_required, unable_to_determine]
```

### ATR-DETERMINATION

Did the creditor make the repayment ability determination at or before consummation?

The rule reads the determination date, its conclusion and the consummation date. The rule does not judge whether the determination was reasonable.

- `satisfied`: the determination is dated on or before consummation and concludes that the consumer can repay.
- `not_satisfied`: the file records that no determination was made, or the date is after consummation, or the conclusion is that the consumer cannot repay.
- `unable_to_determine`: the determination, its date, its conclusion or the consummation date is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(1)"
    quote: "A creditor shall not make a loan that is a covered transaction unless the creditor makes a reasonable and good faith determination at or before consummation that the consumer will have a reasonable ability to repay the loan according to its terms."
outcomes: [satisfied, not_satisfied, unable_to_determine]
los: ["038", "AR-22"]
```

### ATR-CONSIDER-INCOME

Did the creditor consider the current or reasonably expected income or assets, other than the value of the dwelling?

The rule reads whether the creditor considered income or assets, and the fact `dwelling_value_counted_as_asset`. This fact is true when the income or assets that the determination counts include the value of the dwelling that secures the loan. It is not true when the creditor only took the loan-to-value ratio into account. The issue file records the question for counsel.

- `satisfied`: the file records that the creditor considered income or assets, and that `dwelling_value_counted_as_asset` is false.
- `not_satisfied`: the file records that the creditor did not consider income or assets, or that `dwelling_value_counted_as_asset` is true.
- `unable_to_determine`: a necessary fact is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(2)(i)"
    quote: "The consumer's current or reasonably expected income or assets, other than the value of the dwelling, including any real property attached to the dwelling, that secures the loan;"
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ATR-CONSIDER-EMPLOYMENT

When the creditor relies on employment income, did it consider the current employment status?

- `does_not_apply`: the creditor does not rely on employment income.
- `satisfied`: the file records that the creditor considered the employment status.
- `not_satisfied`: the file records that the creditor did not consider it.
- `unable_to_determine`: the reliance or the consideration is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(2)(ii)"
    quote: "If the creditor relies on income from the consumer's employment in determining repayment ability, the consumer's current employment status;"
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### ATR-PAYMENT-CALCULATION

Did the creditor consider a monthly payment on the loan that it calculated as the regulation says?

The rule reads the payment considered, the payment type of the loan (amortizing, balloon, interest-only or negative amortization), the rate used, the fully indexed rate, the introductory rate, and the basis of the payment (monthly, fully amortizing, substantially equal, the principal and the term that it repays). For a balloon loan it reads the highest payment in the first five years and the highest payment in the schedule. It also reads the annual percentage rate, the average prime offer rate, the lien position and the qualified mortgage designation to decide if the loan is a higher-priced covered transaction.

- A loan with no balloon, interest-only or negative amortization feature: the rate is the greater of the fully indexed rate and the introductory rate, and the payments are monthly, fully amortizing and substantially equal.
- A balloon loan that is not higher-priced: the payment is at least the highest payment in the first five years after the first regular payment is due.
- A balloon loan that is higher-priced: the payment is at least the highest payment in the schedule, with the balloon payment.
- A loan with more than one of these features meets each method that applies. The text does not say how the features combine, so this is the more restrictive reading, and the institution of this demonstration uses it.
- An interest-only loan: the greater rate, and equal monthly principal and interest payments that repay the loan amount over the term that remains at recast.
- A negative amortization loan: the greater rate, and equal monthly principal and interest payments that repay the maximum loan amount over the term that remains at recast.
- The loan is higher-priced when the spread is 1.5 points or more for a first lien, 3.5 points or more for a first lien that has the designation `small_creditor`, and 3.5 points or more for a subordinate lien.
- A first-lien balloon loan with the designation `small_creditor`, a spread of 1.5 points or more and less than 3.5 points, and a payment that does not meet the schedule maximum gives `review_required`. The loan is higher-priced only if the loan is not a qualified mortgage of (e)(5), (e)(6) or (f), and the evaluator does not test the designation. (Probe P21.)
- `satisfied` when the applicable method is met, `not_satisfied` when a recorded fact fails it or no payment was considered, `review_required` in the case above, `unable_to_determine` when a necessary fact is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(2)(iii)"
    quote: "The consumer's monthly payment on the covered transaction, calculated in accordance with paragraph (c)(5) of this section;"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(5)(i)(A)"
    quote: "The fully indexed rate or any introductory interest rate, whichever is greater; and"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(5)(i)(B)"
    quote: "Monthly, fully amortizing payments that are substantially equal."
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(5)(ii)(A)(1)"
    quote: "The maximum payment scheduled during the first five years after the date on which the first regular periodic payment will be due for a loan that is not a higher-priced covered transaction; or"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(5)(ii)(A)(2)"
    quote: "The maximum payment in the payment schedule, including any balloon payment, for a higher-priced covered transaction;"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(5)(ii)(B)(2)"
    quote: "Substantially equal, monthly payments of principal and interest that will repay the loan amount over the term of the loan remaining as of the date the loan is recast."
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(5)(ii)(C)(2)"
    quote: "Substantially equal, monthly payments of principal and interest that will repay the maximum loan amount over the term of the loan remaining as of the date the loan is recast."
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(b)(4)"
    quote: "with an annual percentage rate that exceeds the average prime offer rate for a comparable transaction as of the date the interest rate is set by 1.5 or more percentage points for a first-lien covered transaction, other than a qualified mortgage under paragraph (e)(5), (e)(6), or (f) of this section; by 3.5 or more percentage points for a first-lien covered transaction that is a qualified mortgage under paragraph (e)(5), (e)(6), or (f) of this section; or by 3.5 or more percentage points for a subordinate-lien covered transaction."
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(5)"
    quote: "(5) Payment calculation —(i) General rule. Except as provided in paragraph (c)(5)(ii) of this section, a creditor must make the consideration required under paragraph (c)(2)(iii) of this section using:"
outcomes: [satisfied, not_satisfied, unable_to_determine, review_required]
```

### ATR-SIMULTANEOUS-LOAN

When the creditor knows or has reason to know of a simultaneous loan, did it consider the payment on that loan?

The rule reads whether a simultaneous loan is known, its type (covered transaction or home equity line of credit), the payment considered, whether its mortgage-related obligations were taken into account, and, for a line of credit, whether the payment uses the terms of the plan and the amount to be drawn at or before consummation.

- `does_not_apply`: the file records that no simultaneous loan is known.
- `satisfied`: the payment was considered by the method of its type.
- `not_satisfied`: no payment was considered, or the method is not correct.
- `unable_to_determine`: a necessary fact is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(2)(iv)"
    quote: "The consumer's monthly payment on any simultaneous loan that the creditor knows or has reason to know will be made, calculated in accordance with paragraph (c)(6) of this section;"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(6)(ii)"
    quote: "A home equity line of credit subject to § 1026.40, by using the periodic payment required under the terms of the plan and the amount of credit to be drawn at or before consummation of the covered transaction."
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(6)"
    quote: "(6) Payment calculation for simultaneous loans. For purposes of making the evaluation required under paragraph (c)(2)(iv) of this section, a creditor must consider, taking into account any mortgage-related obligations, a consumer's payment on a simultaneous loan that is:"
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### ATR-MORTGAGE-OBLIGATIONS

Did the creditor consider the monthly payment for mortgage-related obligations?

The rule reads the obligations that the file records for the property and the amount that the determination included.

- `satisfied`: each recorded obligation is in the amount.
- `not_satisfied`: a recorded obligation is not in the amount.
- `unable_to_determine`: the list of obligations or the included amounts are not recorded. An empty list is not a record that there are no obligations. A file that has no obligation of this kind records one item with a monthly amount and an included amount of zero.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(2)(v)"
    quote: "The consumer's monthly payment for mortgage-related obligations;"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(b)(8)"
    quote: "mean property taxes; premiums and similar charges identified in § 1026.4(b)(5), (7), (8), and (10) that are required by the creditor; fees and special assessments imposed by a condominium, cooperative, or homeowners association; ground rent; and leasehold payments."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ATR-CONSIDER-DEBTS

Did the creditor consider the current debt obligations, alimony and child support?

The rule tests each debt, alimony and child support item that the file records. It tests an item that the application does not state, for example an item that only the credit report shows. The rule reads `debts[].included_in_total` and `debts[].exclusion_reason`. The values of `exclusion_reason` are `paid_off_at_or_before_consummation`, `likely_paid_off_soon_after_consummation` and `credit_report_item_inaccurate_or_disputed`. A reason has no effect on an item that is in the total. The evaluator does not read the payoff record or the dispute record, because the standard is facts and circumstances. An item that is left out with a reason is therefore never `satisfied`.

- `satisfied`: the file records that the creditor considered them, and each recorded item is in the total. An empty list of debts is a record that the consumer has no debts.
- `not_satisfied`: the creditor did not consider them, or a recorded item is not in the total and has no `exclusion_reason`.
- `review_required`: no recorded fact gives `not_satisfied`, and a recorded item is not in the total and has an `exclusion_reason` of the three values. A reviewer judges the reason.
- `unable_to_determine`: the consideration, the recorded items or the total is not recorded, and no recorded fact gives `not_satisfied`.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(2)(vi)"
    quote: "The consumer's current debt obligations, alimony, and child support;"
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 43(c)(2)(vi)-1"
    quote: "Examples of current debt obligations include student loans, automobile loans, revolving debt, and existing mortgages that will not be paid off at or before consummation. Creditors have significant flexibility to consider current debt obligations in light of attendant facts and circumstances, including that an obligation is likely to be paid off soon after consummation."
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 43(c)(3)-3, debt not listed"
    quote: "If a credit report reflects a current debt obligation that a consumer has not listed on the application, the creditor complies with § 1026.43(c)(3) if the creditor considers the existence and amount of the debt obligation as it is reflected in the credit report."
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 43(c)(3)-3, inaccurate report"
    quote: "If a creditor knows or has reason to know that a credit report may be inaccurate in whole or in part, the creditor complies with § 1026.43(c)(3) by disregarding an inaccurate or disputed item, items, or credit report, but does not have to obtain additional third-party records."
outcomes: [satisfied, not_satisfied, review_required, unable_to_determine]
```

### ATR-CONSIDER-DTI

Did the creditor consider the monthly debt-to-income ratio or the residual income?

The rule reads which measure the creditor used, its value, the total monthly debt obligations and the total monthly income. The total monthly debt obligations is the sum of four parts: the payment on the covered transaction (`payment.monthly_payment`), the payment on a simultaneous loan (`simultaneous_loan.monthly_payment`, zero when the file records that no simultaneous loan is known), the included amounts of the mortgage-related obligations and the debts that are in the total. The agreement of the recorded value with the two totals is not tested here. `ATR-DTI-AGREEMENT` tests it.

- `satisfied`: the file records the measure, its value and the two totals, and the total monthly debt obligations is not less than the sum of its recorded parts.
- `not_satisfied`: the creditor considered no measure, or the total monthly debt obligations is less than the sum of its recorded parts.
- `unable_to_determine`: the measure, its value or a total is not recorded, or a part is not recorded, and no recorded fact gives `not_satisfied`.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(2)(vii)"
    quote: "The consumer's monthly debt-to-income ratio or residual income in accordance with paragraph (c)(7) of this section; and"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(7)(ii)(A)"
    quote: "the creditor must consider the ratio of the consumer's total monthly debt obligations to the consumer's total monthly income."
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(7)(ii)(B)"
    quote: "the creditor must consider the consumer's remaining income after subtracting the consumer's total monthly debt obligations from the consumer's total monthly income."
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(7)"
    quote: "(7) Monthly debt-to-income ratio or residual income —(i) Definitions. For purposes of this paragraph (c)(7), the following definitions apply:"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(7)(i)(A)"
    quote: "The term total monthly debt obligations means the sum of: the payment on the covered transaction, as required to be calculated by paragraphs (c)(2)(iii) and (c)(5) of this section; simultaneous loans, as required by paragraphs (c)(2)(iv) and (c)(6) of this section; mortgage-related obligations, as required by paragraph (c)(2)(v) of this section; and current debt obligations, alimony, and child support, as required by paragraph (c)(2)(vi) of this section."
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(7)(i)(B)"
    quote: "The term total monthly income means the sum of the consumer's current or reasonably expected income, including any income from assets, as required by paragraphs (c)(2)(i) and (c)(4) of this section."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ATR-DTI-AGREEMENT

Does the recorded debt-to-income ratio or residual income agree with the two recorded totals?

The rule reads the measure, its recorded value, the total monthly debt obligations and the total monthly income. It computes the ratio (the total monthly debt obligations divided by the total monthly income, in percent) or the residual income (the total monthly income less the total monthly debt obligations). The text of 1026.43(c)(7) sets no precision for a recorded value, so this is a rule of institution policy. A rounding difference is not a failure of the regulation. The tolerances are in "Pack values".

- `satisfied`: the recorded value differs from the computed value by no more than the tolerance (0.05 points for a ratio, 0.50 dollars for a residual income).
- `review_required`: the recorded value differs from the computed value by more than the tolerance. A reviewer judges the difference.
- `unable_to_determine`: the measure, its value or a total is not recorded.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-atr-thresholds
    cite: "ATR pack: agreement tolerances of the debt-to-income value"
outcomes: [satisfied, review_required, unable_to_determine]
```

### ATR-CONSIDER-CREDIT-HISTORY

Did the creditor consider the credit history?

- `satisfied`: the file records that the creditor considered it.
- `not_satisfied`: the file records that the creditor did not consider it.
- `unable_to_determine`: the consideration is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(2)"
    quote: "in making the repayment ability determination required under paragraph (c)(1) of this section, a creditor must consider the following:"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(2)(viii)"
    quote: "(viii) The consumer's credit history."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ATR-VERIFY-INCOME

Did the creditor verify the income or assets that it relied on with third-party records?

The rule reads each income or asset item that the creditor relied on and its record: the record type, who prepared it and who reviewed it.

- `satisfied`: each item has a third-party record. A record that the consumer, the creditor, the broker or their agents prepared is a third-party record when a person other than those parties reviewed it. For example, a profit-and-loss statement that a self-employed consumer prepared and a third-party accountant reviewed is one. A statement of the consumer, such as a stated income, is not a third-party record. A copy of a filed tax return is one, and so is a record that the creditor keeps for an account of the consumer that the creditor holds. For income of a consumer who is an employee of the creditor or the broker, an employee record of that employer is one.
- `not_satisfied`: an item has no third-party record. A record that only the consumer, the creditor, the broker or their agents prepared, with no reviewer or a reviewer from that group, is not a third-party record.
- `unable_to_determine`: the items or their records are not recorded, or a `record_type` is not in the closed list. An empty list of items is not a record of a verification.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(4)"
    quote: "A creditor must verify the amounts of income or assets that the creditor relies on under § 1026.43(c)(2)(i) to determine a consumer's ability to repay a covered transaction using third-party records that provide reasonably reliable evidence of the consumer's income or assets."
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(b)(13)(i)"
    quote: "A document or other record prepared or reviewed by an appropriate person other than the consumer, the creditor, or the mortgage broker, as defined in § 1026.36(a)(2), or an agent of the creditor or mortgage broker;"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(b)(13)(ii)"
    quote: "A copy of a tax return filed with the Internal Revenue Service or a State taxing authority;"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(b)(13)(iii)"
    quote: "A record the creditor maintains for an account of the consumer held by the creditor; or"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(b)(13)(iv)"
    quote: "If the consumer is an employee of the creditor or the mortgage broker, a document or other record maintained by the creditor or mortgage broker regarding the consumer's employment status or employment income."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ATR-VERIFY-EMPLOYMENT

When the creditor relies on employment income, did it verify the employment status?

- `does_not_apply`: the creditor does not rely on employment income.
- `satisfied`: the file has a third-party record of the status (a record that a third party prepared, or that a third party reviewed after the consumer, the creditor, the broker or their agents prepared it), or an oral verification with a record that the creditor prepared. For a consumer who is an employee of the creditor or the broker, an employee record of that employer is a third-party record.
- `not_satisfied`: the status was not verified, or an oral verification has no prepared record.
- `unable_to_determine`: the reliance or the verification is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(3)"
    quote: "A creditor must verify the information that the creditor relies on in determining a consumer's repayment ability under § 1026.43(c)(2) using reasonably reliable third-party records, except that:"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(3)(ii)"
    quote: "a creditor may verify a consumer's employment status orally if the creditor prepares a record of the information obtained orally; and"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(b)(13)(iv)"
    quote: "If the consumer is an employee of the creditor or the mortgage broker, a document or other record maintained by the creditor or mortgage broker regarding the consumer's employment status or employment income."
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(b)(13)(i)"
    quote: "A document or other record prepared or reviewed by an appropriate person other than the consumer, the creditor, or the mortgage broker, as defined in § 1026.36(a)(2), or an agent of the creditor or mortgage broker;"
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### ATR-VERIFY-DEBTS

Did the creditor verify the debt obligations, alimony and child support with reasonably reliable third-party records?

The rule reads each obligation, its record (the record type, who prepared it and who reviewed it), whether a credit report shows it and whether the application states it.

- `satisfied`: each obligation has a third-party record, or the creditor relies on a credit report and the application states an obligation that the report does not show. The creditor need not verify that obligation again. A filed tax return and a record that the creditor keeps for an account of the consumer are third-party records. A record that the consumer, the creditor, the broker or their agents prepared is a third-party record when a third party reviewed it.
- `not_satisfied`: another obligation has no third-party record.
- `unable_to_determine`: the obligations or their records are not recorded, or a `record_type` is not in the closed list.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(3)"
    quote: "A creditor must verify the information that the creditor relies on in determining a consumer's repayment ability under § 1026.43(c)(2) using reasonably reliable third-party records, except that:"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(3)(iii)"
    quote: "if a creditor relies on a consumer's credit report to verify a consumer's current debt obligations and a consumer's application states a current debt obligation not shown in the consumer's credit report, the creditor need not independently verify such an obligation."
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(b)(13)(i)"
    quote: "A document or other record prepared or reviewed by an appropriate person other than the consumer, the creditor, or the mortgage broker, as defined in § 1026.36(a)(2), or an agent of the creditor or mortgage broker;"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(b)(13)(ii)"
    quote: "A copy of a tax return filed with the Internal Revenue Service or a State taxing authority;"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(b)(13)(iii)"
    quote: "A record the creditor maintains for an account of the consumer held by the creditor; or"
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ATR-VERIFY-OBLIGATIONS

Did the creditor verify the mortgage-related obligations with reasonably reliable third-party records?

The rule reads each mortgage-related obligation of the file and its record: the record type, who prepared it and who reviewed it. A record of a governmental organization, such as a taxing authority, is a third-party record of a property tax.

- `satisfied`: each recorded obligation has a third-party record.
- `not_satisfied`: a recorded obligation has no third-party record. A statement of the consumer is not one. A record that only the consumer, the creditor, the broker or their agents prepared, with no reviewer or a reviewer from that group, is not one.
- `unable_to_determine`: the obligations or their records are not recorded, or a `record_type` is not in the closed list. An empty list is not a record of a verification.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(3)"
    quote: "A creditor must verify the information that the creditor relies on in determining a consumer's repayment ability under § 1026.43(c)(2) using reasonably reliable third-party records, except that:"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(b)(13)(i)"
    quote: "A document or other record prepared or reviewed by an appropriate person other than the consumer, the creditor, or the mortgage broker, as defined in § 1026.36(a)(2), or an agent of the creditor or mortgage broker;"
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 43(c)(3)-5"
    quote: "With respect to the verification of mortgage-related obligations that are property taxes required to be considered under § 1026.43(c)(2)(v), a record is reasonably reliable if the information in the record was provided by a governmental organization, such as a taxing authority or local government."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ATR-VERIFY-SIMULTANEOUS-LOAN

When the creditor knows or has reason to know of a simultaneous loan, did it verify the loan with a third-party record?

The rule reads whether a simultaneous loan is known and its record: the record type, who prepared it and who reviewed it. A credit report does not show a simultaneous loan that is not yet consummated. A copy of the promissory note or a written verification from the third-party creditor is a third-party record.

- `does_not_apply`: the file records that no simultaneous loan is known.
- `satisfied`: the simultaneous loan has a third-party record.
- `not_satisfied`: the simultaneous loan has no third-party record. A statement of the consumer is not one.
- `unable_to_determine`: the knowledge of a simultaneous loan or its record is not recorded, or a `record_type` is not in the closed list.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(3)"
    quote: "A creditor must verify the information that the creditor relies on in determining a consumer's repayment ability under § 1026.43(c)(2) using reasonably reliable third-party records, except that:"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(b)(13)(i)"
    quote: "A document or other record prepared or reviewed by an appropriate person other than the consumer, the creditor, or the mortgage broker, as defined in § 1026.36(a)(2), or an agent of the creditor or mortgage broker;"
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 43(c)(3)-4"
    quote: "If the creditor knows or has reason to know that there will be a simultaneous loan extended at or before consummation, the creditor may verify the simultaneous loan by obtaining third-party verification from the third-party creditor of the simultaneous loan."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### ATR-VERIFY-CREDIT-HISTORY

Did the creditor verify the credit history with a third-party record?

The rule reads the record of the credit history: the record type, who prepared it and who reviewed it. A credit report of a consumer reporting agency is a third-party record. A record of a nontraditional credit reference, such as rental payment history or public utility payments, is one when a third party prepared or reviewed it.

- `satisfied`: the credit history has a third-party record.
- `not_satisfied`: the credit history has no third-party record. A statement of the consumer is not one.
- `unable_to_determine`: the record is not recorded, or a `record_type` is not in the closed list.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(c)(3)"
    quote: "A creditor must verify the information that the creditor relies on in determining a consumer's repayment ability under § 1026.43(c)(2) using reasonably reliable third-party records, except that:"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(b)(13)(i)"
    quote: "A document or other record prepared or reviewed by an appropriate person other than the consumer, the creditor, or the mortgage broker, as defined in § 1026.36(a)(2), or an agent of the creditor or mortgage broker;"
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 43(c)(3)-7"
    quote: "To verify credit history, a creditor may, for example, look to credit reports from credit bureaus or to reasonably reliable third-party records that evidence nontraditional credit references, such as evidence of rental payment history or public utility payments."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ATR-QM-PAYMENTS

Do the periodic payments of a general qualified mortgage have no prohibited feature?

The rule reads whether the payments are substantially equal (a rate change of an adjustable-rate or step-rate loan does not count), whether the principal can increase, whether the consumer can defer principal and whether there is a balloon payment.

- `satisfied`: the payments are substantially equal and the three features are absent.
- `not_satisfied`: the payments are not substantially equal, or one feature is present.
- `unable_to_determine`: a necessary fact or the designation is not recorded.
- `does_not_apply` and `review_required`: see the qualified mortgage designation in "How the requirements work together".

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(e)(2)(i)"
    quote: "That provides for regular periodic payments that are substantially equal, except for the effect that any interest rate change after consummation has on the payment in the case of an adjustable-rate or step-rate mortgage, that do not:"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(e)(2)(i)(A)"
    quote: "Result in an increase of the principal balance;"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(e)(2)(i)(B)"
    quote: "Allow the consumer to defer repayment of principal, except as provided in paragraph (f) of this section; or"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(e)(2)(i)(C)"
    quote: "Result in a balloon payment, as defined in § 1026.18(s)(5)(i), except as provided in paragraph (f) of this section;"
outcomes: [satisfied, not_satisfied, unable_to_determine, review_required, does_not_apply]
```

### ATR-QM-TERM

Is the term of a general qualified mortgage 30 years or less?

- `satisfied`: the term is 360 months or less.
- `not_satisfied`: the term is more than 360 months.
- `unable_to_determine`: the term or the designation is not recorded.
- `does_not_apply` and `review_required`: see the qualified mortgage designation.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(e)(2)(ii)"
    quote: "For which the loan term does not exceed 30 years;"
outcomes: [satisfied, not_satisfied, unable_to_determine, review_required, does_not_apply]
```

### ATR-QM-POINTS-FEES

Do the total points and fees of a general qualified mortgage stay in the limit for the loan amount?

The rule reads the loan amount, the total loan amount, the total points and fees and the consummation date. The tier amounts and the dollar limits are pack values.

- The limit is, from the highest tier: 3 percent of the total loan amount, a dollar amount, 5 percent of the total loan amount, a dollar amount, 8 percent of the total loan amount.
- `satisfied`: the points and fees are not more than the limit.
- `not_satisfied`: they are more than the limit.
- `unable_to_determine`: a necessary fact, the designation or the pack amount for the date is not recorded.
- `does_not_apply` and `review_required`: see the qualified mortgage designation.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(e)(3)(i)(A)"
    quote: "For a loan amount greater than or equal to $100,000 (indexed for inflation): 3 percent of the total loan amount;"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(e)(3)(i)(B)"
    quote: "For a loan amount greater than or equal to $60,000 (indexed for inflation) but less than $100,000 (indexed for inflation): $3,000 (indexed for inflation);"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(e)(3)(i)(C)"
    quote: "For a loan amount greater than or equal to $20,000 (indexed for inflation) but less than $60,000 (indexed for inflation): 5 percent of the total loan amount;"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(e)(3)(i)(D)"
    quote: "For a loan amount greater than or equal to $12,500 (indexed for inflation) but less than $20,000 (indexed for inflation): $1,000 (indexed for inflation);"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(e)(3)(i)(E)"
    quote: "For a loan amount less than $12,500 (indexed for inflation): 8 percent of the total loan amount."
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(e)(3)(ii)"
    quote: "The dollar amounts, including the loan amounts, in paragraph (e)(3)(i) of this section shall be adjusted annually on January 1"
  - source: fr-91-80837
    cite: "91 FR 80837, comment 43(e)(3)(ii)-1.x (2024)"
    quote: "A. For a loan amount greater than or equal to $130,461: 3 percent of the total loan amount; B. For a loan amount greater than or equal to $78,277 but less than $130,461: $3,914; C. For a loan amount greater than or equal to $26,092 but less than $78,277: 5 percent of the total loan amount; D. For a loan amount greater than or equal to $16,308 but less than $26,092: $1,305; E. For a loan amount less than $16,308: 8 percent of the total loan amount."
  - source: fr-91-80837
    cite: "91 FR 80837, comment 43(e)(3)(ii)-1.xi.A and B (2025)"
    quote: "A. For a loan amount greater than or equal to $134,841: 3 percent of the total loan amount; B. For a loan amount greater than or equal to $80,905 but less than $134,841: $4,045;"
  - source: fr-91-80837
    cite: "91 FR 80837, comment 43(e)(3)(ii)-1.xi.C to E (2025)"
    quote: "C. For a loan amount greater than or equal to $26,968 but less than $80,905: 5 percent of the total loan amount; D. For a loan amount greater than or equal to $16,855 but less than $26,968: $1,348; E. For a loan amount less than $16,855: 8 percent of the total loan amount."
  - source: fr-91-80837
    cite: "91 FR 80837, comment 43(e)(3)(ii)-1.xii (2026)"
    quote: "A. For a loan amount greater than or equal to $137,958: 3 percent of the total loan amount; B. For a loan amount greater than or equal to $82,775 but less than $137,958: $4,139; C. For a loan amount greater than or equal to $27,592 but less than $82,775: 5 percent of the total loan amount; D. For a loan amount greater than or equal to $17,245 but less than $27,592: $1,380; E. For a loan amount less than $17,245: 8 percent of the total loan amount."
  - source: fr-91-80837
    cite: "91 FR 80837, comment 43(e)(3)(ii)-1.xiii (2027)"
    quote: "A. For a loan amount greater than or equal to $143,215: 3 percent of the total loan amount; B. For a loan amount greater than or equal to $85,929 but less than $143,215: $4,296; C. For a loan amount greater than or equal to $28,643 but less than $85,929: 5 percent of the total loan amount; D. For a loan amount greater than or equal to $17,902 but less than $28,643: $1,432; E. For a loan amount less than $17,902: 8 percent of the total loan amount."
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(e)(3)"
    quote: "(3) Limits on points and fees for qualified mortgages. (i) Except as provided in paragraph (e)(3)(iii) of this section, a covered transaction is not a qualified mortgage unless the transaction's total points and fees, as defined in § 1026.32(b)(1), do not exceed:"
outcomes: [satisfied, not_satisfied, unable_to_determine, review_required, does_not_apply]
```

### ATR-QM-UNDERWRITING

Did the creditor underwrite a general qualified mortgage with the maximum rate of the first five years?

The rule reads the underwriting rate, the maximum rate that can apply during the five years after the first regular payment is due, the payment basis and whether the mortgage-related obligations are in the payment.

- `satisfied`: the rate is not less than that maximum rate, the payments repay the loan amount over the loan term, or the balance over the remaining term at the date of the maximum rate, and the obligations are in the payment.
- `not_satisfied`: a recorded fact fails one of these conditions.
- `unable_to_determine`: a necessary fact or the designation is not recorded.
- `does_not_apply` and `review_required`: see the qualified mortgage designation.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(e)(2)(iv)"
    quote: "For which the creditor underwrites the loan, taking into account the monthly payment for mortgage-related obligations, using:"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(e)(2)(iv)(A)"
    quote: "The maximum interest rate that may apply during the first five years after the date on which the first regular periodic payment will be due; and"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(e)(2)(iv)(B)(1)"
    quote: "The outstanding principal balance over the remaining term of the loan as of the date the interest rate adjusts to the maximum interest rate set forth in paragraph (e)(2)(iv)(A) of this section, assuming the consumer will have made all required payments as due prior to that date; or"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(e)(2)(iv)(B)(2)"
    quote: "The loan amount over the loan term;"
outcomes: [satisfied, not_satisfied, unable_to_determine, review_required, does_not_apply]
```

### ATR-QM-PRICE

Does the annual percentage rate of a general qualified mortgage stay below the limit above the average prime offer rate?

The rule reads the annual percentage rate (for a rate that can change in the first five years, the rate that the creditor determined with the maximum rate), the average prime offer rate at the rate set date, the lien position, the loan amount, whether a manufactured home secures the loan and the consummation date. The loan amount tiers are pack values.

- The loan fails when the spread is equal to or more than: for a first lien, 2.25 points in the highest tier, 3.5 in the middle tier, 6.5 in the lowest tier; for a first lien on a manufactured home below the highest tier, 6.5; for a subordinate lien, 3.5 at or above the lower tier amount and 6.5 below it.
- `satisfied`: the spread is less than the limit.
- `not_satisfied`: the spread is equal to or more than the limit.
- `unable_to_determine`: a necessary fact, the designation or the pack amount for the date is not recorded.
- `does_not_apply` and `review_required`: see the qualified mortgage designation.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(e)(2)(vi)"
    quote: "For which the annual percentage rate does not exceed the average prime offer rate for a comparable transaction as of the date the interest rate is set by the amounts specified in paragraphs (e)(2)(vi)(A) through (F) of this section."
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(e)(2)(vi)(A)"
    quote: "For a first-lien covered transaction with a loan amount greater than or equal to $110,260 (indexed for inflation), 2.25 or more percentage points;"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(e)(2)(vi)(B)"
    quote: "For a first-lien covered transaction with a loan amount greater than or equal to $66,156 (indexed for inflation) but less than $110,260 (indexed for inflation), 3.5 or more percentage points;"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(e)(2)(vi)(C)"
    quote: "For a first-lien covered transaction with a loan amount less than $66,156 (indexed for inflation), 6.5 or more percentage points;"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(e)(2)(vi)(D)"
    quote: "For a first-lien covered transaction secured by a manufactured home with a loan amount less than $110,260 (indexed for inflation), 6.5 or more percentage points;"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(e)(2)(vi)(E)"
    quote: "For a subordinate-lien covered transaction with a loan amount greater than or equal to $66,156 (indexed for inflation), 3.5 or more percentage points;"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(e)(2)(vi)(F)"
    quote: "For a subordinate-lien covered transaction with a loan amount less than $66,156 (indexed for inflation), 6.5 or more percentage points."
  - source: fr-91-80837
    cite: "91 FR 80837, comment 43(e)(2)(vi)-3.iii (2024)"
    quote: "A. For a first-lien covered transaction with a loan amount greater than or equal to $130,461, 2.25 or more percentage points; B. For a first-lien covered transaction with a loan amount greater than or equal to $78,277 but less than $130,461, 3.5 or more percentage points; C. For a first-lien covered transaction with a loan amount less than $78,277, 6.5 or more percentage points;"
  - source: fr-91-80837
    cite: "91 FR 80837, comment 43(e)(2)(vi)-3.iv.A and B (2025)"
    quote: "A. For a first-lien covered transaction with a loan amount greater than or equal to $134,841, 2.25 or more percentage points; B. For a first-lien covered transaction with a loan amount greater than or equal to $80,905 but less than $134,841, 3.5 or more percentage points;"
  - source: fr-91-80837
    cite: "91 FR 80837, comment 43(e)(2)(vi)-3.v (2026)"
    quote: "A. For a first-lien covered transaction with a loan amount greater than or equal to $137,958, 2.25 or more percentage points; B. For a first-lien covered transaction with a loan amount greater than or equal to $82,775 but less than $137,958, 3.5 or more percentage points; C. For a first-lien covered transaction with a loan amount less than $82,775, 6.5 or more percentage points;"
  - source: fr-91-80837
    cite: "91 FR 80837, comment 43(e)(2)(vi)-3.vi (2027)"
    quote: "A. For a first-lien covered transaction with a loan amount greater than or equal to $143,215, 2.25 or more percentage points; B. For a first-lien covered transaction with a loan amount greater than or equal to $85,929 but less than $143,215, 3.5 or more percentage points; C. For a first-lien covered transaction with a loan amount less than $85,929, 6.5 or more percentage points;"
outcomes: [satisfied, not_satisfied, unable_to_determine, review_required, does_not_apply]
```

### ATR-QM-PACE

Is a PACE transaction called a qualified mortgage?

The rule reads whether the loan is a PACE transaction and the qualified mortgage designation.

- `does_not_apply`: the loan is not a PACE transaction.
- `satisfied`: the loan is a PACE transaction with the designation `none`.
- `review_required`: the loan is a PACE transaction with the designation `agency`. Paragraph (i)(2) lists (e)(2), (e)(5), (e)(7) and (f), and does not list (e)(4). (Probe P8.)
- `not_satisfied`: the loan is a PACE transaction with the designation `general`, `small_creditor` or `seasoned`.
- `unable_to_determine`: the PACE fact or the designation is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(i)(2)"
    quote: "Notwithstanding paragraphs (e)(2), (e)(5), (e)(7), or (f) of this section, a PACE transaction is not a qualified mortgage as defined in this section."
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(b)(15)"
    quote: "means financing to cover the costs of home improvements that results in a tax assessment on the real property of the consumer."
outcomes: [satisfied, not_satisfied, unable_to_determine, review_required, does_not_apply]
```

### ATR-PREPAY-PERMITTED

Is a prepayment penalty permitted for this loan?

The rule reads whether the loan has a prepayment penalty, whether the annual percentage rate can increase after consummation, the qualified mortgage designation, the results of the `ATR-QM-*` requirements, the results of the income and debt requirements (`ATR-CONSIDER-INCOME`, `ATR-CONSIDER-DEBTS`, `ATR-CONSIDER-DTI`, `ATR-VERIFY-INCOME`, `ATR-VERIFY-DEBTS`) and whether the loan is a higher-priced mortgage loan under 12 CFR 1026.35(a) (a fact of the case). It also reads the fact `prepayment_penalty.permitted_by_other_law`. The rule does not decide whether other law permits the penalty. It reads the fact that the file records.

A loan that is exempt from repayment ability stays under paragraph (g). Paragraph (a)(3) removes these loans only "For purposes of paragraphs (c) through (f)". Paragraph (b)(1) makes a covered transaction any consumer credit transaction secured by a dwelling, other than a transaction that paragraph (a) exempts, and paragraph (a)(3) is not that kind of exemption for (g). Paragraph (g)(1)(ii)(B) needs a qualified mortgage under (e)(2), (e)(4), (e)(5), (e)(6) or (f), and these paragraphs do not reach an exempt loan. So a penalty on an exempt loan is `not_satisfied`. This is the more restrictive reading. The issue file keeps it for counsel.

Paragraph (g)(6) says that paragraph (g) applies only if a covered transaction is consummated with a prepayment penalty. The three `ATR-PREPAY-*` requirements read the terms with which the loan is, or will be, consummated. When the file has no consummation date, a failed condition of these requirements gives `review_required`, not `not_satisfied`. The message says that the penalty must be removed before consummation. (Probe P9.)

- `does_not_apply`: the loan has no prepayment penalty.
- `not_satisfied`: the rate can increase, or the designation is `none` or `seasoned`, or `ATR-APPLIES-REPAYMENT` gives `does_not_apply`, or one of the listed results is `not_satisfied`, or the loan is a higher-priced mortgage loan, or `prepayment_penalty.permitted_by_other_law` is false. With no consummation date, each of these gives `review_required`.
- `review_required`: the designation is `small_creditor` or `agency`, and no recorded fact gives `not_satisfied`. Also, a failed condition above when the file has no consummation date.
- `satisfied`: the rate cannot increase, the designation is `general`, each listed result is `satisfied` (`ATR-QM-PACE` can be `does_not_apply`), the loan is not a higher-priced mortgage loan, and `prepayment_penalty.permitted_by_other_law` is true. (Probe P16.)
- `unable_to_determine`: a necessary fact is not recorded, including `prepayment_penalty.permitted_by_other_law`, and no recorded fact gives `not_satisfied`.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(g)(1)"
    quote: "A covered transaction must not include a prepayment penalty unless:"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(g)(1)(i)"
    quote: "(i) The prepayment penalty is otherwise permitted by law; and"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(g)(6)"
    quote: "This paragraph (g) applies only if a covered transaction is consummated with a prepayment penalty and is not violated if:"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(a)(3)"
    quote: "For purposes of paragraphs (c) through (f) of this section:"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(b)(1)"
    quote: "means a consumer credit transaction that is secured by a dwelling, as defined in § 1026.2(a)(19), including any real property attached to a dwelling, other than a transaction exempt from coverage under paragraph (a) of this section."
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(g)(1)(ii)(A)"
    quote: "Has an annual percentage rate that cannot increase after consummation;"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(g)(1)(ii)(B)"
    quote: "Is a qualified mortgage under paragraph (e)(2), (e)(4), (e)(5), (e)(6), or (f) of this section; and"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(g)(1)(ii)(C)"
    quote: "Is not a higher-priced mortgage loan, as defined in § 1026.35(a)."
outcomes: [satisfied, not_satisfied, unable_to_determine, review_required, does_not_apply]
```

### ATR-PREPAY-LIMITS

Do the period and the amount of a prepayment penalty stay in the limits?

The rule reads the penalty period in months after consummation and the highest percentage of the prepaid balance for each year.

- `does_not_apply`: the loan has no prepayment penalty.
- `satisfied`: the penalty does not apply after 36 months, is not more than 2 percent in the first two years and is not more than 1 percent in the third year.
- `not_satisfied`: one limit is exceeded.
- `review_required`: one limit is exceeded and the file has no consummation date (paragraph (g)(6)).
- `unable_to_determine`: the penalty fact, the period or a percentage is not recorded, and no recorded value exceeds a limit.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(g)(2)(i)"
    quote: "Must not apply after the three-year period following consummation; and"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(g)(2)(ii)"
    quote: "Must not exceed the following percentages of the amount of the outstanding loan balance prepaid:"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(g)(2)(ii)(A)"
    quote: "2 percent, if incurred during the first two years following consummation; and"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(g)(2)(ii)(B)"
    quote: "1 percent, if incurred during the third year following consummation."
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(g)(2)"
    quote: "(2) Limits on prepayment penalties. A prepayment penalty:"
outcomes: [satisfied, not_satisfied, unable_to_determine, review_required, does_not_apply]
```

### ATR-PREPAY-ALTERNATIVE

Did the creditor also offer an alternative loan without a prepayment penalty?

The rule reads the alternative offer: whether it was made, whether its rate cannot increase, its rate type, its term, whether its payments meet `ATR-QM-PAYMENTS`, whether its points and fees stay in the qualified mortgage limit and whether the creditor believed in good faith that the consumer likely qualifies. It also reads the same facts of the loan with the penalty.

- `does_not_apply`: the loan has no prepayment penalty.
- `satisfied`: the offer was made and each condition is met.
- `not_satisfied`: no offer was made, or a condition fails.
- `review_required`: no offer was made, or a condition fails, and the file has no consummation date (paragraph (g)(6)).
- `unable_to_determine`: a necessary fact is not recorded, and no recorded fact fails a condition.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(g)(3)"
    quote: "A creditor must not offer a consumer a covered transaction with a prepayment penalty unless the creditor also offers the consumer an alternative covered transaction without a prepayment penalty and the alternative covered transaction:"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(g)(3)(i)"
    quote: "Has an annual percentage rate that cannot increase after consummation and has the same type of interest rate as the covered transaction with a prepayment penalty;"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(g)(3)(ii)"
    quote: "Has the same loan term as the loan term for the covered transaction with a prepayment penalty;"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(g)(3)(iii)"
    quote: "Satisfies the periodic payment conditions under paragraph (e)(2)(i) of this section;"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(g)(3)(iv)"
    quote: "Satisfies the points and fees conditions under paragraph (e)(2)(iii) of this section, based on the information known to the creditor at the time the transaction is offered; and"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(g)(3)(v)"
    quote: "Is a transaction for which the creditor has a good faith belief that the consumer likely qualifies, based on the information known to the creditor at the time the creditor offers the covered transaction without a prepayment penalty."
outcomes: [satisfied, not_satisfied, unable_to_determine, review_required, does_not_apply]
```

### ATR-PREPAY-BROKER

When the creditor offers a loan with a prepayment penalty through a mortgage broker, did it present the broker an alternative and agree that the broker presents one to the consumer?

The rule reads three facts. `prepayment_penalty.offered_through_mortgage_broker` is true when the creditor offers the covered transaction with a prepayment penalty to the consumer through a mortgage broker, that is, a loan originator that is not an employee of the creditor. `broker_given_alternative` is true when the creditor presented the mortgage broker an alternative covered transaction without a prepayment penalty that satisfies paragraph (g)(3). A rate sheet to the broker that states the terms of the alternative is one way to do it. `broker_agreement_to_present_alternative` is true when the creditor established by agreement that the broker must present the consumer an alternative covered transaction without a prepayment penalty that satisfies paragraph (g)(3), offered by the creditor or by another creditor. The agreement can be part of another agreement with the broker. The rule does not judge whether the alternative satisfies paragraph (g)(3). `ATR-PREPAY-ALTERNATIVE` tests that.

- `does_not_apply`: the loan has no prepayment penalty, or the file records that the offer is not through a mortgage broker.
- `satisfied`: the loan has a prepayment penalty, the offer is through a mortgage broker, and both `broker_given_alternative` and `broker_agreement_to_present_alternative` are true.
- `not_satisfied`: the offer is through a mortgage broker and a recorded value of `broker_given_alternative` or of `broker_agreement_to_present_alternative` is false.
- `review_required`: the condition for `not_satisfied` is met and the file has no consummation date (paragraph (g)(6)).
- `unable_to_determine`: the penalty fact, the broker fact or one of the two other facts is not recorded, and no recorded fact gives `does_not_apply` or `not_satisfied`. A fact that is not recorded is never a pass.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(g)(4)"
    quote: "If the creditor offers a covered transaction with a prepayment penalty to the consumer through a mortgage broker, as defined in § 1026.36(a)(2), the creditor must:"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(g)(4)(i)"
    quote: "Present the mortgage broker an alternative covered transaction without a prepayment penalty that satisfies the requirements of paragraph (g)(3) of this section; and"
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(g)(4)(ii)"
    quote: "Establish by agreement that the mortgage broker must present the consumer an alternative covered transaction without a prepayment penalty that satisfies the requirements of paragraph (g)(3) of this section, offered by:"
  - source: ecfr-12-cfr-1026-36-2026-12-10
    cite: "12 CFR 1026.36(a)(2)"
    quote: "For purposes of this section, a mortgage broker with respect to a particular transaction is any loan originator that is not an employee of the creditor."
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 43(g)(4)-1"
    quote: "Creditors may comply with this requirement by providing a rate sheet to the mortgage broker that states the terms of such an alternative covered transaction without a prepayment penalty."
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(g)(6)"
    quote: "This paragraph (g) applies only if a covered transaction is consummated with a prepayment penalty and is not violated if:"
outcomes: [satisfied, not_satisfied, unable_to_determine, review_required, does_not_apply]
```

### ATR-PREPAY-ORIGINATOR

When the creditor is a loan originator that presents a loan for assignment after consummation, did it present an alternative without a prepayment penalty?

The rule reads two facts. `prepayment_penalty.table_funded_for_assignee` is true when the creditor is a loan originator, as defined in 1026.36(a)(1), and presents the consumer a covered transaction offered by a person to which the creditor would assign the covered transaction after consummation. A creditor that makes use of table funding by a third party is such a loan originator. `assignee_alternative_presented` is true when the creditor presented the consumer an alternative covered transaction without a prepayment penalty that satisfies paragraph (g)(3), offered by the assignee or by another person. The rule does not judge whether the alternative satisfies paragraph (g)(3). `ATR-PREPAY-ALTERNATIVE` tests that.

- `does_not_apply`: the loan has no prepayment penalty, or the file records that the loan is not table-funded for an assignee.
- `satisfied`: the loan has a prepayment penalty, it is table-funded for an assignee, and `assignee_alternative_presented` is true.
- `not_satisfied`: the loan is table-funded for an assignee and a recorded value of `assignee_alternative_presented` is false.
- `review_required`: the condition for `not_satisfied` is met and the file has no consummation date (paragraph (g)(6)).
- `unable_to_determine`: the penalty fact, the table-funding fact or `assignee_alternative_presented` is not recorded, and no recorded fact gives `does_not_apply` or `not_satisfied`. A fact that is not recorded is never a pass.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(g)(5)"
    quote: "If the creditor is a loan originator, as defined in § 1026.36(a)(1), and the creditor presents the consumer a covered transaction offered by a person to which the creditor would assign the covered transaction after consummation, the creditor must present the consumer an alternative covered transaction without a prepayment penalty that satisfies the requirements of paragraph (g)(3) of this section, offered by:"
  - source: ecfr-12-cfr-1026-36-2026-12-10
    cite: "12 CFR 1026.36(a)(1)(i)"
    quote: "The term “loan originator” includes a creditor that engages in loan origination activities if the creditor does not finance the transaction at consummation out of the creditor's own resources, including by drawing on a bona fide warehouse line of credit or out of deposits held by the creditor."
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 43(g)(5)-1"
    quote: "Thus, a loan originator includes any creditor that satisfies the definition of loan originator but makes use of “table-funding” by a third party."
  - source: ecfr-12-cfr-1026-43-2026-12-07
    cite: "12 CFR 1026.43(g)(6)"
    quote: "This paragraph (g) applies only if a covered transaction is consummated with a prepayment penalty and is not violated if:"
outcomes: [satisfied, not_satisfied, unable_to_determine, review_required, does_not_apply]
```
