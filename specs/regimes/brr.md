---
gist: "Read me when: you change the BRR evaluator, its tests, its response templates or its prompt."
regime: brr
prefix: BRR
title: Farm Credit borrower rights at origination
revision: 4
---

# Farm Credit borrower rights at origination - regime specification

## Scope

The evaluator reviews one loan file at origination: one application, the decision on it, and the loan closing when there is one. It decides:

- whether the borrower rights rules apply to the loan;
- whether the effective interest rate disclosure was made, was made in time, and had the required form and content;
- whether the borrower got notice of the right to a review of the interest rate;
- whether a waiver of borrower rights was permitted, also for a loan sale;
- whether a loan that was designated for sale into a secondary market is outside the CRC rules;
- whether the notice of the decision on the application was given and had the required content;
- whether a requested review of an adverse credit decision followed the credit review committee (CRC) duties that a loan file can show. The eight CRC rules are BRR-CRC-MEMBERS, BRR-CRC-MEETING-NOTICE, BRR-CRC-APPEARANCE, BRR-CRC-COPIES, BRR-CRC-EVALUATION, BRR-CRC-CONSIDERATION, BRR-CRC-DECISION and BRR-CRC-RECORD.

The facts come from the case. The evaluator does not read documents. A fact that is not recorded is never compliance.

The pinned sources are 12 CFR 617.7000, 617.7005, 617.7010, 617.7015, 617.7100, 617.7105, 617.7110, 617.7115, 617.7120, 617.7125, 617.7130, 617.7200, 617.7300, 617.7305, 617.7310 and 617.7315 in `compliance_mcp/brr/pack/sources/`.

Order of the rules:

- When BRR-COVERAGE is `does_not_apply`, the evaluator gives no other rule. When it is `unable_to_determine`, the evaluator gives all other rules that the facts reach.
- The effective interest rate rules after BRR-EIR-COVERAGE are given only when the loan was approved or closed. They are not given when BRR-EIR-COVERAGE is `does_not_apply`. They are given when it is `unable_to_determine`.
- When BRR-EIR-TIMING is `does_not_apply`, no new disclosure is due, and the evaluator gives no other effective interest rate rule.
- When the case records that the loan closed with no disclosure, BRR-EIR-RECIPIENT, BRR-EIR-FORM, BRR-EIR-CONTENT, BRR-EIR-STOCK-RISK, BRR-EIR-LOAN-OPTIONS and BRR-EIR-ADJUSTABLE are `not_satisfied` where the rule applies to the loan.
- When it is not recorded that a rule applies to the loan (the number of borrowers, the rate type, the stock requirement, or that the decision is adverse), the rule is `unable_to_determine`, also when the case records that the loan closed with no disclosure or that no notice was sent.
- A duty to give notice of a decision starts with the decision. BRR-DECISION-NOTICE, BRR-DECISION-RECIPIENT, BRR-ADVERSE-REASONS, BRR-ADVERSE-REVIEW-RIGHT, BRR-ADVERSE-REVIEW-PROCESS and BRR-CRC-DECISION give `not_satisfied` for "no notice" only when a decision is recorded (for the CRC, a committee decision date). With no decision recorded, the outcome is `unable_to_determine` and `decision` is the missing fact. A pending application has no failure for a notice.
- When two recorded facts are in conflict, the rule is `unable_to_determine` and names both facts. The conflicts are: a notice dated before the decision it states (BRR-DECISION-NOTICE, BRR-CRC-DECISION); a committee decision dated before the committee meeting (BRR-CRC-DECISION); and an evaluation recorded as not requested with a refusal of the request (BRR-CRC-EVALUATION: a recorded refusal counts as a request, so the rule is `not_satisfied`).
- BRR-RATE-REVIEW-NOTICE is given only when the loan was approved or closed.
- The decision notice rules for an adverse credit decision are given when BRR-ADVERSE-DECISION is `applies` or `unable_to_determine`.
- The CRC rules are given when BRR-ADVERSE-DECISION is `applies` or `unable_to_determine`.
- The secondary market designation removes the CRC rules only. The CRC rules are BRR-CRC-MEMBERS, BRR-CRC-MEETING-NOTICE, BRR-CRC-APPEARANCE, BRR-CRC-COPIES, BRR-CRC-EVALUATION, BRR-CRC-CONSIDERATION, BRR-CRC-DECISION and BRR-CRC-RECORD, and each later BRR-CRC rule. The designation facts are: the loan was made (the case records that it closed), it was designated for sale into a secondary market when it was made, the date of the designation, whether the loan was sold into a secondary market, and the date of the sale. Each BRR-CRC rule is `does_not_apply` when the loan was made on or after February 10, 1996, was designated when it was made, and either the loan was sold on or before the review date, or the review date is 180 days or less after the designation date and the loan is not sold. A designation that is not recorded removes no rule. A loan that is designated and not sold, with a review date more than 180 days after the designation date, keeps the CRC rules. If it is sold later, the CRC rules do not apply from the date of sale. A denied application has no loan made, so it keeps the CRC rules. When the case records the designation and no sale, and the designation date or the review date is not recorded, each BRR-CRC rule is `unable_to_determine`. The designation removes no other rule. Sections 4.13 and 4.13B of the Act (12 U.S.C. 2199 and 2201: the disclosures and the notice of the decision) are not in the list of 12 CFR 617.7015(b)(1). Section 4.14 of the Act is 12 U.S.C. 2202, the CRC.
- A rule that has two paths that can permit the same thing gives `satisfied` when one path is met, else `not_satisfied` when each path is closed, else `unable_to_determine`. A path is closed only by a recorded fact.

All periods are in calendar days.

## Current release review evidence

The joined review needs a separate, typed evidence path. The legacy case and
its outcomes remain available for historical replay. The current path checks
the actual recipient of the formal rate-review notice, including for one
borrower. It holds formal scope when TILA status is unknown. A TILA loan has
no formal subpart C notice duty under the reading above. The D02 written
notice to each borrower is a separate lender courtesy, including on a TILA
loan. A missed courtesy is a policy exception, not a statutory failure.

D01 selects the dated release controls for the decision event. It measures
the 15-day target and 30-day outer control from application completeness to
decision. It compares each decision and committee decision to its own actual
dispatch date. A planned meeting or planned dispatch is not an actual event.
These internal controls do not decide legal promptness. Missing, conflicting,
or unsupported dated evidence is a hold. Earlier legal clocks remain separate.
The Foundation 1.1 native case does not carry all of these facts. The joined
mapping must hold them until an admitted typed path exists.
The current reader selects the 180-day secondary-market designation value by
review date from the verified release or the continuity overlay. The designation
date is day one. An unsold loan is exempt at elapsed day 179; borrower rights
attach at elapsed day 180. Actual sale is a separate event. The legacy rule
retains its historical constant and inclusive replay behavior. The current
reader uses the receipt date for each borrower to separate timely CRC requests
from discretionary requests. It records missing party evidence as review.

## Result mapping

- Non-Compliant: a rule is `not_satisfied` and the record shows that the duty exists.
- Potential Issue, status Unable To Determine (suite convention S-1): a rule is `not_satisfied`, and BRR-COVERAGE is `unable_to_determine`, or the fact that decides whether the rule applies is `unable_to_determine`. That fact is the result of BRR-EIR-COVERAGE for the effective interest rate rules, the result of BRR-ADVERSE-DECISION for the adverse decision rules and the CRC rules, and the secondary market designation facts for the CRC rules. The record still names the failure. It is not Non-Compliant.
- Suite convention S-3 does not apply. Each requirement has the mark V and the basis `regulatory`. No requirement has the mark P or S.

## Out of scope

- Distressed loan restructuring, restructuring directives and the right of first refusal. They are loan servicing.
- The notices of default, acceleration, repossession, foreclosure, eviction and the right to cure.
- The cost of funds of the lender. Funds pricing, loan servicing and the general ledger are always out of scope.
- The value of the effective interest rate. The evaluator does not calculate it again. It reads what the case records about the method and the inputs.
- The review of the interest rate on request, and the two written explanations that follow it (12 CFR 617.7200(a)-(c)). The duty starts with a request of the borrower, which a loan file at origination does not show. BRR-RATE-REVIEW-NOTICE tests the notice of the right only.
- The disclosures after closing (12 CFR 617.7135): the notice of a rate change, the one-time notice of the index information, and the notice of an increase of the stock purchase requirement. They are servicing duties.
- The duty of the board to establish the CRCs and to select its members (12 CFR 617.7305). The rule BRR-CRC-MEMBERS reads the members of one review only.
- The duties of the applicant in 12 CFR 617.7310(d)(2): to contract with the evaluator, to pay, and to complete the evaluation in a reasonable period of time.
- The policies and procedures of the institution for the effective interest rate (12 CFR 617.7125(c)), the participation in state mediation programs (12 CFR 617.7315) and the rules of electronic commerce in part 609.
- Duties of the board and of the institution that one loan file cannot show. The issue file `specs/regimes/issues/brr.md` lists them with the other duties that this specification leaves out.

## Requirements

### BRR-COVERAGE

Is this a loan of a qualified lender? The rule reads the kind of lender, whether the borrower is a farmer, rancher, or producer or harvester of aquatic products, and, for another financing institution, whether the loan is discounted or pledged under section 1.7(b)(1) of the Act.

A loan of a covered borrower also covers the other credit needs of the borrower. A non-agricultural purpose does not remove the loan from the regime. The pinned definition of a loan names these borrowers only, so the regime gives no rights under this part to another borrower, for example a rural homeowner.

- `applies`: the lender is a System institution other than a bank for cooperatives, or another financing institution and the loan is discounted or pledged, and the borrower is of a covered kind.
- `does_not_apply`: the case records that the lender is not a qualified lender, or that the borrower is not of a covered kind.
- `unable_to_determine`: one of these facts is not recorded and no recorded fact removes the loan.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-617-7000-2026-12-07
    cite: "12 CFR 617.7000 (Loan)"
    quote: "Loan means an extension of credit made to a farmer, rancher, or producer or harvester of aquatic products, for any agricultural or aquatic purpose and other credit needs of the borrower"
  - source: ecfr-12-cfr-617-7000-2026-12-07
    cite: "12 CFR 617.7000 (Qualified lender)(1)"
    quote: "A System institution, except a bank for cooperatives, that makes loans as defined in this section; and"
  - source: ecfr-12-cfr-617-7000-2026-12-07
    cite: "12 CFR 617.7000 (Qualified lender)(2)"
    quote: "commonly referred to as an other financing institution), but only with respect to loans discounted or pledged under section 1.7(b)(1)."
outcomes: [applies, does_not_apply, unable_to_determine]
```

### BRR-EIR-COVERAGE

Do the effective interest rate disclosure duties apply? The rule reads whether the loan is subject to the Truth in Lending Act.

- `applies`: the loan is not subject to the Truth in Lending Act.
- `does_not_apply`: the loan is subject to the Truth in Lending Act.
- `unable_to_determine`: it is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-617-7100-2026-12-07
    cite: "12 CFR 617.7100(a)"
    quote: "A qualified lender must make the disclosures required by subparts B and C of this part to borrowers for all loans not subject to the Truth in Lending Act."
outcomes: [applies, does_not_apply, unable_to_determine]
```

### BRR-EIR-TIMING

Was the written effective interest rate disclosure provided in time? The rule reads the disclosure date, the closing date, whether the borrower is an existing borrower, and the events of the transaction.

The last day is the closing date. For an existing borrower the last day is the earlier of the closing date and the earliest event date. An event date is the date of a new note, of a purchase of more stock or participation certificates as a condition of new funds, or of an added origination charge as a condition of new funds. Section 617.7105(a) binds a new loan to an existing borrower also.

A disclosure after the closing date is `not_satisfied` for an existing borrower, also when it is on or before a later event date. Example (probe P13): closing 2026-03-05, new note 2026-03-10, disclosure 2026-03-08 gives `not_satisfied`.

For an existing borrower with no recorded event, the closing date is the last day. When the loan closed and the closing date is not recorded, a disclosure on or before the event date gives `unable_to_determine`, because the closing date can be earlier. A disclosure after the earliest recorded event date is `not_satisfied`.

- `does_not_apply`: the transaction is an advance to an existing borrower under a contract that provides for future advances, and none of the three events occurred.
- `satisfied`: the written disclosure date is on or before the last day.
- `not_satisfied`: the disclosure date is after the last day, or it is not in writing, or the case records that the loan closed with no disclosure.
- `unable_to_determine`: the disclosure date or the last day is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-617-7105-2026-12-07
    cite: "12 CFR 617.7105(a)"
    quote: "A qualified lender must provide written effective interest rate disclosure for each loan no later than the time of loan closing."
  - source: usc-12-2199
    cite: "12 U.S.C. 2199(a)"
    quote: "meaningful and timely disclosure not later than the time of the loan closing"
  - source: ecfr-12-cfr-617-7105-2026-12-07
    cite: "12 CFR 617.7105(b)(1)"
    quote: "A qualified lender must provide a new effective interest rate disclosure to an existing borrower on or before the date:"
  - source: ecfr-12-cfr-617-7105-2026-12-07
    cite: "12 CFR 617.7105(b)(2)"
    quote: "A qualified lender is not required to provide a new effective interest rate disclosure when it advances new funds to an existing borrower if none of the conditions of paragraph (b)(1) of this section apply and the advance is made pursuant to a preexisting contract that specifically provides for future advances."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### BRR-EIR-RECIPIENT

When a loan has more than one borrower, did the disclosure go to a permitted recipient? The rule reads the number of borrowers, a written designation by all borrowers, and who received the disclosure.

- `does_not_apply`: the loan has one borrower.
- `satisfied`: the designated person received it. With no designation, a borrower who is primarily liable received it.
- `not_satisfied`: another person received it and the designated person did not. With no designation, no primarily liable borrower received it.
- `unable_to_determine`: the number of borrowers, the recipient or the designation is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-617-7100-2026-12-07
    cite: "12 CFR 617.7100(b)"
    quote: "All borrowers may designate, in writing, one person who will receive the effective interest rate disclosure. If the borrowers do not designate a particular recipient, the lender may provide the disclosure to at least one of the borrowers who is primarily liable for repayment of the loan."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### BRR-EIR-FORM

Did the disclosure have the required form? The rule reads whether it is clear and conspicuous, in writing, easy to read and understand, in a form that the borrower can keep, and not combined with information that is not directly related.

- `satisfied`: each of these facts is recorded as met.
- `not_satisfied`: one or more is recorded as not met.
- `unable_to_determine`: none is recorded as not met, and one or more is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-617-7120-2026-12-07
    cite: "12 CFR 617.7120(a)"
    quote: "clearly and conspicuously in writing, in a form that is easy to read and understand and that the borrower may keep; and"
  - source: ecfr-12-cfr-617-7120-2026-12-07
    cite: "12 CFR 617.7120(b)"
    quote: "Not combine the disclosures with any information not directly related to the information required by §§ 617.7130 and 617.7135."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### BRR-EIR-CONTENT

Did the disclosure give the rates and the costs? The rule reads whether it states the interest rate, the effective interest rate, the amount of required stock or participation certificates, and all included origination charges.

An amount of stock or a charge that does not exist for the loan counts as stated.

- `satisfied`: each item is recorded as present.
- `not_satisfied`: one or more is recorded as absent.
- `unable_to_determine`: none is recorded as absent, and one or more is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-617-7130-2026-12-07
    cite: "12 CFR 617.7130(a)(1)"
    quote: "A qualified lender must disclose in writing: (1) The interest rate on the loan;"
  - source: ecfr-12-cfr-617-7130-2026-12-07
    cite: "12 CFR 617.7130(a)(2)-(4)"
    quote: "(2) The effective interest rate of the loan; (3) The amount of stock or participation certificates that a borrower is required to purchase in connection with the loan and included in the calculation of the effective interest rate of the loan; (4) All loan origination charges included in the effective interest rate;"
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### BRR-EIR-STOCK-RISK

Did the disclosure say that required stock or participation certificates are at risk? The rule reads whether the statement is present, whether the loan requires a purchase, and whether the borrower holds stock or participation certificates of the lender.

Paragraph (a)(5) of 12 CFR 617.7130 does not have the words "in connection with the loan" that paragraph (a)(3) has. The statement is due when this loan requires a purchase, and also when the borrower holds stock or participation certificates and this loan requires no new purchase.

- `does_not_apply`: the case records that the loan requires no stock and no participation certificates, and records that the borrower holds no stock and no participation certificates of the lender. Both facts are needed.
- `satisfied`: the statement is present, with both parts: at risk, and retired only at the discretion of the board.
- `not_satisfied`: the statement is recorded as absent or incomplete, and the rule does not give `does_not_apply`.
- `unable_to_determine`: the statement is not recorded. Or the purchase requirement is recorded as absent, and the fact that the borrower holds stock or participation certificates is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-617-7130-2026-12-07
    cite: "12 CFR 617.7130(a)(5)"
    quote: "That stock or participation certificates that borrowers are required to purchase are at risk and may only be retired at the discretion of the board of the institution; and"
  - source: usc-12-2199
    cite: "12 U.S.C. 2199(a)(5)"
    quote: "(5) except with respect to stock guaranteed under section 2162 of this title, a statement indicating that stock that is purchased is at risk; and"
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### BRR-EIR-LOAN-OPTIONS

Did the disclosure give the types of loans, with the terms and the borrower rights of each type?

- `satisfied`: the case records the explanation as present.
- `not_satisfied`: the case records it as absent or incomplete.
- `unable_to_determine`: it is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-617-7130-2026-12-07
    cite: "12 CFR 617.7130(a)(6)"
    quote: "The various types of loan options available to borrowers, with an explanation of the terms and borrower rights that apply to each type of loan."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### BRR-EIR-ADJUSTABLE

For an adjustable rate loan, did the disclosure give the adjustment information? The rule reads whether the rate can change, whether it is tied to a widely publicized external index, and each item below.

The items are: the circumstances of an adjustment; the limit of one adjustment and of the term; how often; limits on amount or frequency; and the specific factors. With an external index they are also: how and where to get information on the index, and when the lender gives written notice of rate changes.

- `does_not_apply`: the rate cannot change.
- `satisfied`: each required item is recorded as present.
- `not_satisfied`: the rate is recorded as able to change, and one or more required item is recorded as absent.
- `unable_to_determine`: the rate type is not recorded, or none is recorded as absent and the index fact or a required item is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-617-7000-2026-12-07
    cite: "12 CFR 617.7000 (Adjustable rate loan)"
    quote: "Adjustable rate loan means a loan where the interest rate payable over the term of the loan may change."
  - source: ecfr-12-cfr-617-7130-2026-12-07
    cite: "12 CFR 617.7130(b)(1)-(5)"
    quote: "(1) The circumstances under which the rate can be adjusted; (2) How much the rate can be adjusted at any one time and how much the rate can be adjusted during the term of the loan; (3) How often the rate can be adjusted; (4) Any limitations on the amount or frequency of adjustments; (5) The specific factors that the qualified lender may take into account in making adjustments to the interest rate on the loan; and"
  - source: ecfr-12-cfr-617-7130-2026-12-07
    cite: "12 CFR 617.7130(b)(6)"
    quote: "If the borrower's interest rate is directly tied to a widely publicized external index: (i) How and where the borrower may obtain information on changes to the index; and (ii) When the qualified lender will provide written notice of changes to the borrower's interest rate."
  - source: ecfr-12-cfr-617-7130-2026-12-07
    cite: "12 CFR 617.7130(b)"
    quote: "(b) Adjustable rate loans. A qualified lender must provide the following information for adjustable rate loans in addition to the requirements of paragraph (a) of this section:"
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### BRR-EIR-CALCULATION

Does the effective interest rate use the required method and inputs? The rule reads the method, and whether the cash flow includes principal and interest, the cost of required stock, and each one-time origination charge, also points.

For a later loan to an existing borrower, only the cost of newly bought stock is included. A cost that does not exist for the loan counts as included.

- `satisfied`: the method is discounted cash flow and each input is recorded as included.
- `not_satisfied`: another method is recorded, or an input is recorded as left out.
- `unable_to_determine`: no failure is recorded, and the method or an input is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-617-7125-2026-12-07
    cite: "12 CFR 617.7125(a)"
    quote: "A qualified lender must calculate the effective interest rate on a loan using the discounted cash flow method showing the effect of the time value of money."
  - source: ecfr-12-cfr-617-7125-2026-12-07
    cite: "12 CFR 617.7125(b)"
    quote: "For all loans, the cash flow stream used for calculating the effective interest rate of a loan must include: (1) Principal and interest; (2) The cost of stock or participation certificates that a borrower is required to purchase in connection with the loan; and (3) Loan origination charges described in § 617.7115."
  - source: ecfr-12-cfr-617-7115-2026-12-07
    cite: "12 CFR 617.7115"
    quote: "Any one-time charge paid by a borrower to a qualified lender in consideration for making a loan must be included in the effective interest rate as a loan origination charge."
  - source: ecfr-12-cfr-617-7110-2026-12-07
    cite: "12 CFR 617.7110"
    quote: "For subsequent loans to existing borrowers, only the cost of new stock or participation certificates, if any, purchased in connection with a new loan or advance of new funds must be included in the effective interest rate calculation for the transaction."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### BRR-RATE-REVIEW-NOTICE

When the lender offers more than one rate of interest, did the borrower get notice of the right to a review of the rate no later than closing? The rule reads whether the loan is subject to the Truth in Lending Act, whether the lender offers more than one rate, the notice date, the closing date, the form of the notice, the number of borrowers and the recipients of the notice. See the issue file.

The pinned final rule 69 FR 16455 shows that subpart C is 12 CFR 617.7200 alone. Its preamble can be a further authority for the Truth in Lending Act and for one notice for one loan. The notice is information that subpart C requires, so 12 CFR 617.7120(a) gives its form and 12 CFR 617.7100(b) gives its recipient.

Form facts: the notice is clear and conspicuous, it is in writing, it is easy to read and understand, and it is in a form that the borrower may keep. These are the facts that BRR-EIR-FORM reads for 12 CFR 617.7120(a). The rule does not read the ban on unrelated information of 12 CFR 617.7120(b).

Recipient facts: the number of borrowers, a written designation by all borrowers, who received the notice, and whether that person is a borrower who is primarily liable for repayment of the loan. With one borrower the rule reads no recipient.

- `does_not_apply`: the case records that the loan is subject to the Truth in Lending Act (12 CFR 617.7100(a)), or the lender offers one rate only. When the Truth in Lending Act fact is not recorded, the rule reads the other facts, as the rules after BRR-EIR-COVERAGE do.
- `satisfied`: the notice date is on or before the closing date, each form fact is recorded as met, and the recipient is permitted. With one borrower, the recipient is permitted. With more than one borrower, the person that all borrowers designated in writing received the notice or, with no designation, a primarily liable borrower received it.
- `not_satisfied`: the notice date is after the closing date, or the case records that the loan closed with no notice, or one form fact is recorded as not met, or the notice went to no permitted recipient. With more than one borrower and a designation, a notice to another person only is `not_satisfied`. With no designation, a notice to no primarily liable borrower is `not_satisfied`.
- `unable_to_determine`: none of the above is recorded as failed, and the number of rates, the notice date, the closing date, a form fact, the number of borrowers, or (with more than one borrower) the recipients or the designation is not recorded.

A fact recorded as not met gives `not_satisfied` also when another fact is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-617-7200-2026-12-07
    cite: "12 CFR 617.7200"
    quote: "A qualified lender that offers more than one rate of interest to borrowers must notify each borrower of the right to request a review of the interest rate charged on his or her loan no later than the time of loan closing."
  - source: ecfr-12-cfr-617-7120-2026-12-07
    cite: "12 CFR 617.7120(a)"
    quote: "clearly and conspicuously in writing, in a form that is easy to read and understand and that the borrower may keep; and"
  - source: ecfr-12-cfr-617-7100-2026-12-07
    cite: "12 CFR 617.7100(a)"
    quote: "A qualified lender must make the disclosures required by subparts B and C of this part to borrowers for all loans not subject to the Truth in Lending Act."
  - source: ecfr-12-cfr-617-7100-2026-12-07
    cite: "12 CFR 617.7100(b)"
    quote: "For a single loan involving more than one borrower, a qualified lender is required to provide only one set of disclosures to borrowers. All borrowers may designate, in writing, one person who will receive the effective interest rate disclosure. If the borrowers do not designate a particular recipient, the lender may provide the disclosure to at least one of the borrowers who is primarily liable for repayment of the loan."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### BRR-WAIVER-PERMITTED

Is a waiver of borrower rights in the file a permitted waiver? The rule reads whether a waiver was obtained, which rights it waives, whether the Small Business Administration guarantees the loan, whether it is connected with a loan sale, and whether the transaction is a loan syndication with non-System lenders. For a loan sale it also reads: whether the lender disclosed in writing the four items of 12 CFR 617.7015(c)(2) before it obtained the consent, whether the borrower signed a written consent that states the waiver of statutory borrower rights, and whether the loan was made conditioned on the consent.

Three paths can permit a waiver: the SBA guarantee, the loan sale and the loan syndication. A path is met when each of its conditions is recorded as met. A path is closed when a recorded fact shows that it does not apply. Else it is unknown.

- `does_not_apply`: the case records that no waiver was obtained.
- `satisfied`: one path is met.
  - Syndication path: the transaction is a loan syndication in which each lender has a direct contract with the borrower, it was not made to avoid borrower rights, and the Act does not otherwise require borrower rights.
  - SBA path: the loan has an SBA guarantee and the waiver covers only distressed loan restructuring, credit reviews and the right of first refusal.
  - Loan sale path: the waiver covers only those three rights, it is connected with a loan sale, the lender disclosed in writing the four items before the consent (a complete description of the rights waived; the changes in the loan terms if the loan is not sold; that the waiver is not effective unless the loan is sold; that the rights become effective again on a repurchase), the borrower signed a written consent that clearly states the waiver of statutory borrower rights, and the loan was not made conditioned on the consent.
- `not_satisfied`: a waiver was obtained and each path is closed. A loan made conditioned on the consent to the loan sale and the waiver closes the loan sale path (12 CFR 617.7015(c)(4)). A loan sale with a disclosure item, or the signed consent, recorded as absent also closes the loan sale path.
- `unable_to_determine`: it is not recorded whether a waiver was obtained, or no path is met, at least one path is unknown, and a fact that decides that path is not recorded. This rule gives no `review_required`.

When two paths are open, `satisfied` wins when one path is met. With no met path, `unable_to_determine` wins over `not_satisfied` while any path is unknown. See the issue file.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-617-7010-2026-12-07
    cite: "12 CFR 617.7010(a)"
    quote: "A qualified lender may not obtain a waiver of borrower rights, except as indicated in paragraphs (b) and (c) of this section."
  - source: ecfr-12-cfr-617-7010-2026-12-07
    cite: "12 CFR 617.7010(b)"
    quote: "A borrower may waive rights relating to distressed loan restructuring, credit reviews, and the right of first refusal when a loan is guaranteed by the Small Business Administration or in connection with a loan sale as provided in § 617.7015."
  - source: ecfr-12-cfr-617-7010-2026-12-07
    cite: "12 CFR 617.7010(c), syndication waiver"
    quote: "A borrower may waive all borrower rights provided for in part 617 of these regulations in connection with a loan syndication transaction with non-System lenders that are otherwise not required by section 4.14A(a)(6) of the Act to provide borrower rights."
  - source: ecfr-12-cfr-617-7010-2026-12-07
    cite: "12 CFR 617.7010(c), loan syndication"
    quote: "a “loan syndication” is a multi-lender transaction in which each member of the lending syndicate has a direct contractual relationship with the borrower, but does not include a transaction created for the primary purpose of avoiding borrower rights."
  - source: ecfr-12-cfr-617-7015-2026-12-10
    cite: "12 CFR 617.7015(c)(1)(ii)"
    quote: "The qualified lender must obtain from the borrower a signed written consent to the sale, which clearly states the borrower waives statutory borrower rights."
  - source: ecfr-12-cfr-617-7015-2026-12-10
    cite: "12 CFR 617.7015(c)(2)"
    quote: "Before the qualified lender obtains the borrower's consent to the sale of the loan and the waiver of borrower rights under paragraph (c)(1)(ii) of this section, the qualified lender must disclose in writing to the borrower:"
  - source: ecfr-12-cfr-617-7015-2026-12-10
    cite: "12 CFR 617.7015(c)(2)(i)"
    quote: "(i) A complete description of the statutory rights the borrower will waive;"
  - source: ecfr-12-cfr-617-7015-2026-12-10
    cite: "12 CFR 617.7015(c)(2)(ii)"
    quote: "(ii) Any changes in the loan terms or conditions that will occur if the qualified lender does not sell the loan;"
  - source: ecfr-12-cfr-617-7015-2026-12-10
    cite: "12 CFR 617.7015(c)(2)(iii)"
    quote: "(iii) That waiving borrower rights will not become effective unless the qualified lender sells the loan; and"
  - source: ecfr-12-cfr-617-7015-2026-12-10
    cite: "12 CFR 617.7015(c)(2)(iv)"
    quote: "(iv) That borrower rights will become effective again if any qualified lender repurchases the loan or any interest in the loan."
  - source: ecfr-12-cfr-617-7015-2026-12-10
    cite: "12 CFR 617.7015(c)(4)"
    quote: "A qualified lender may not make a loan conditioned on the borrower consenting to the loan's sale and a waiver of borrower rights."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### BRR-WAIVER-FORM

Does a waiver have the required form? The rule reads whether it is voluntary, in writing and clear about the rights, and, for a waiver that rests on paragraph (c) of 12 CFR 617.7010, whether it states that legal counsel represented the borrower.

The counsel statement is required only when the waiver rests on paragraph (c). The waiver rests on paragraph (c) when the paragraph (b) paths are closed (the waiver covers rights beyond the three rights of paragraph (b), or neither an SBA guarantee nor a loan sale is recorded) and the syndication path is open. The waiver rests on paragraph (b) when the syndication path is closed (the transaction is not a syndication, it was made to avoid borrower rights, or the Act otherwise requires borrower rights) and an SBA guarantee or a loan sale is recorded. When both paragraphs are open, or the record does not show which paragraph applies, the counsel statement is `unable_to_determine` if it is not recorded as present.

- `does_not_apply`: the case records that no waiver was obtained.
- `satisfied`: each required item is recorded as met. The counsel statement is a required item only for a waiver that rests on paragraph (c).
- `not_satisfied`: one or more required item is recorded as not met. A counsel statement that is recorded as absent counts only for a waiver that rests on paragraph (c).
- `unable_to_determine`: none is recorded as not met, and the waiver fact, a required item or the paragraph of the waiver is not recorded.
```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-617-7010-2026-12-07
    cite: "12 CFR 617.7010(b)"
    quote: "Waivers obtained pursuant to this paragraph must be voluntary and in writing. The document evidencing the waiver must clearly explain the rights the borrower is being asked to waive."
  - source: ecfr-12-cfr-617-7010-2026-12-07
    cite: "12 CFR 617.7010(c), form"
    quote: "Waivers obtained pursuant to this paragraph must be voluntary and in writing. The document evidencing the waiver must clearly disclose the rights the borrower is waiving."
  - source: ecfr-12-cfr-617-7010-2026-12-07
    cite: "12 CFR 617.7010(c), counsel statement"
    quote: "Additionally, the borrower's written waiver must contain a statement that the borrower was represented by legal counsel in connection with execution of the waiver."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### BRR-ELECTRONIC-DELIVERY

When a borrower rights disclosure or notice went by electronic communication, did the parties agree to it? The rule reads the delivery method and the recorded agreement.

- `does_not_apply`: each disclosure and notice was on paper.
- `satisfied`: the agreement of the parties is recorded.
- `not_satisfied`: the case records that there was no agreement.
- `unable_to_determine`: the delivery method or the agreement is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-617-7005-2026-12-07
    cite: "12 CFR 617.7005"
    quote: "Qualified lenders may use, with the parties' agreement, electronic commerce (E-commerce), including electronic communications for borrower rights disclosures."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### BRR-ADVERSE-DECISION

Is the decision on the application an adverse credit decision? The rule reads the decision, the requested amount and the approved amount.

- `applies`: the lender decided not to make the loan, or approved less than the applicant requested. A later acceptance of the lower amount does not change this.
- `does_not_apply`: the lender approved the requested amount or more, or the applicant withdrew before a decision.
- `unable_to_determine`: the decision or an amount is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-617-7000-2026-12-07
    cite: "12 CFR 617.7000 (Adverse credit decision)(1)-(2)"
    quote: "Adverse credit decision means a credit decision where a qualified lender: (1) Decides not to make a loan to an applicant; (2) Approves a loan in an amount less than the applicant requested; or"
outcomes: [applies, does_not_apply, unable_to_determine]
```

### BRR-DECISION-NOTICE

Did the lender give prompt written notice of its decision? The rule reads the decision date, the notice date and the form of the notice. The text gives no number of days. A reviewer judges a later notice.

- `does_not_apply`: the applicant withdrew before a decision.
- `satisfied`: a written notice is dated on or before the decision date.
- `review_required`: a written notice is dated after the decision date.
- `not_satisfied`: a decision is recorded, and the case records that no notice was sent, or that the notice was not in writing.
- `unable_to_determine`: no decision is recorded (the missing fact is `decision`), the decision date, the notice date or the form is not recorded, or the notice is dated before the decision date (the rule names both dates).

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-617-7300-2026-12-07
    cite: "12 CFR 617.7300"
    quote: "Each qualified lender must make its decision on a loan application as quickly as possible. The qualified lender must provide prompt written notice of its decision to the applicant."
outcomes: [satisfied, not_satisfied, unable_to_determine, review_required, does_not_apply]
```

### BRR-DECISION-RECIPIENT

Did the notice of the decision reach all primary applicants? The rule reads the primary applicants and who received the notice, the original or a copy. The rule does not tell the original from a copy, and it does not read which applicant the lender designated to receive notices.

- `does_not_apply`: the applicant withdrew before a decision.
- `satisfied`: each primary applicant received the notice or a copy.
- `not_satisfied`: a decision is recorded, and one or more primary applicant received no notice and no copy.
- `unable_to_determine`: no decision is recorded (the missing fact is `decision`), or the primary applicants or the recipients are not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-617-7300-2026-12-07
    cite: "12 CFR 617.7300"
    quote: "The qualified lender is required to notify all primary applicants. If a loan application has more than one primary applicant, the qualified lender may send the original notice to the applicant designated to receive notices and may send copies to all other applicants."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### BRR-ADVERSE-REASONS

Does the notice of an adverse credit decision give the specific reasons?

- `satisfied`: the reasons are recorded as present and specific.
- `not_satisfied`: the decision is recorded as adverse, and the case records no reasons, reasons that are not specific, or no notice.
- `unable_to_determine`: it is not recorded, no decision is recorded (the missing fact is `decision`), or it is not recorded that the decision is adverse.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-617-7300-2026-12-07
    cite: "12 CFR 617.7300(a)"
    quote: "If the qualified lender makes an adverse credit decision on a loan application, the notice must include: (a) The specific reasons for the qualified lender's decision;"
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### BRR-ADVERSE-REVIEW-RIGHT

Does the notice state the right to a review and the time to request it? The rule reads the statement of the right, the statement of the period and the number of days that the notice states.

- `satisfied`: the notice states that the applicant can request a review, and that a written request must be made within 30 days after the applicant receives the notice.
- `not_satisfied`: the decision is recorded as adverse, and one of the two statements is absent, the notice states another number of days, or no notice was sent.
- `unable_to_determine`: no decision is recorded (the missing fact is `decision`), it is not recorded that the decision is adverse, or no failure is recorded and a statement or the number of days is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-617-7300-2026-12-07
    cite: "12 CFR 617.7300(b)"
    quote: "A statement that the applicant may request a review of the decision;"
  - source: ecfr-12-cfr-617-7300-2026-12-07
    cite: "12 CFR 617.7300(c)"
    quote: "A statement that a written request for review must be made within 30 days after the applicant receives the qualified lender's notice; and"
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### BRR-ADVERSE-REVIEW-PROCESS

Does the notice explain the review process? The rule reads four items: the process, the independent collateral evaluation review, whom to contact for access to information, and the right to appear in person before the CRC.

- `satisfied`: each item is recorded as present.
- `not_satisfied`: the decision is recorded as adverse, and one or more item is recorded as absent, or no notice was sent.
- `unable_to_determine`: no decision is recorded (the missing fact is `decision`), it is not recorded that the decision is adverse, or none is recorded as absent and one or more is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-617-7300-2026-12-07
    cite: "12 CFR 617.7300(d)"
    quote: "A brief explanation of the process for seeking review of the decision, including the independent collateral evaluation review process, whom to contact for access to information, and the applicant's right to appear in person before the credit review committee (CRC)."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### BRR-CRC-MEMBERS

Did a permitted committee review the decision? The rule reads whether the applicant requested a review, whether the committee included a farmer-elected board member, and whether the loan officer of the decision served on it.

- `does_not_apply`: the case records that no review was requested, or the secondary market designation removes the CRC rules (see "Order of the rules").
- `satisfied`: a farmer-elected board member served and the loan officer of the decision did not.
- `not_satisfied`: no farmer-elected board member served, or the loan officer served.
- `unable_to_determine`: the request, or a membership fact, is not recorded, and no failure is recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-617-7305-2026-12-07
    cite: "12 CFR 617.7305, farmer-elected board member"
    quote: "CRC members are selected by the board of directors of each qualified lender and must include at least one of the qualified lender's farmer-elected board members."
  - source: ecfr-12-cfr-617-7305-2026-12-07
    cite: "12 CFR 617.7305, loan officer"
    quote: "The loan officer involved in the adverse credit decision being reviewed may not serve on the CRC when it reviews that loan."
  - source: ecfr-12-cfr-617-7015-2026-12-10
    cite: "12 CFR 617.7015(b)(1)"
    quote: "the borrower rights provisions of sections 4.14, 4.14A, 4.14B, 4.14C, 4.14D, and 4.36 of the Act do not apply to a loan made on or after February 10, 1996, and designated for sale into a secondary market at the time the loan was made."
  - source: ecfr-12-cfr-617-7015-2026-12-10
    cite: "12 CFR 617.7015(b)(2)"
    quote: "Borrower rights apply to a loan designated for sale under paragraph (b)(1) of this section but not sold into a secondary market during the 180-day period that begins on the date of designation."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### BRR-CRC-MEETING-NOTICE

Did the lender tell the applicant of the committee meeting 15 days in advance? The rule reads the date of the information and the meeting date.

- `does_not_apply`: the case records that no review was requested, or the secondary market designation removes the CRC rules (see "Order of the rules").
- `satisfied`: the applicant was informed 15 days or more before the meeting.
- `not_satisfied`: the applicant was informed less than 15 days before the meeting, or the meeting occurred and the case records that the applicant was not informed.
- `unable_to_determine`: the request or a date is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-617-7310-2026-12-07
    cite: "12 CFR 617.7310(a)"
    quote: "The qualified lender must inform the applicant or borrower 15 days in advance of the CRC meeting where the applicant or borrower's request will be reviewed."
  - source: ecfr-12-cfr-617-7015-2026-12-10
    cite: "12 CFR 617.7015(b)(1)"
    quote: "the borrower rights provisions of sections 4.14, 4.14A, 4.14B, 4.14C, 4.14D, and 4.36 of the Act do not apply to a loan made on or after February 10, 1996, and designated for sale into a secondary market at the time the loan was made."
  - source: ecfr-12-cfr-617-7015-2026-12-10
    cite: "12 CFR 617.7015(b)(2)"
    quote: "Borrower rights apply to a loan designated for sale under paragraph (b)(1) of this section but not sold into a secondary market during the 180-day period that begins on the date of designation."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### BRR-CRC-APPEARANCE

Could the applicant appear before the committee with counsel? The rule reads whether the applicant requested a review, whether the committee refused a personal appearance, whether it refused counsel or another representative, and whether the meeting occurred.

- `does_not_apply`: the case records that no review was requested, or the secondary market designation removes the CRC rules (see "Order of the rules").
- `satisfied`: the meeting occurred, and the case records that the committee refused neither a personal appearance nor counsel or another representative.
- `not_satisfied`: the case records that the committee refused a personal appearance, or refused counsel or another representative.
- `unable_to_determine`: no refusal is recorded, and the request, the meeting or a refusal fact is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-617-7310-2026-12-07
    cite: "12 CFR 617.7310(b), appearance in person"
    quote: "Each applicant or borrower who has requested a review may appear in person before the CRC."
  - source: ecfr-12-cfr-617-7310-2026-12-07
    cite: "12 CFR 617.7310(b), counsel or other representative"
    quote: "The applicant or borrower may be accompanied by counsel or other representative when seeking a reversal of a decision on a loan or an application for restructuring."
  - source: ecfr-12-cfr-617-7015-2026-12-10
    cite: "12 CFR 617.7015(b)(1)"
    quote: "the borrower rights provisions of sections 4.14, 4.14A, 4.14B, 4.14C, 4.14D, and 4.36 of the Act do not apply to a loan made on or after February 10, 1996, and designated for sale into a secondary market at the time the loan was made."
  - source: ecfr-12-cfr-617-7015-2026-12-10
    cite: "12 CFR 617.7015(b)(2)"
    quote: "Borrower rights apply to a loan designated for sale under paragraph (b)(1) of this section but not sold into a secondary market during the 180-day period that begins on the date of designation."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### BRR-CRC-COPIES

Did the applicant get a copy of each collateral evaluation that the lender used? The rule reads whether the applicant requested a review, whether the lender used a collateral evaluation, whether the applicant asked for a copy, whether the lender refused, whether the copy was given, and whether a committee decision exists.

The text of 12 CFR 617.7310(c) gives the entitlement. Section 4.13A of the Act (12 U.S.C. 2200) makes the copy due on a request. The rule reads the request, so a copy that nobody asked for is not a failure.

- `does_not_apply`: the case records that no review was requested, or that the lender used no collateral evaluation, or that the applicant asked for no copy, or the secondary market designation removes the CRC rules (see "Order of the rules").
- `satisfied`: the applicant got a copy of each collateral evaluation that the lender used.
- `not_satisfied`: the applicant asked and the lender refused, or a committee decision exists and a copy was not given.
- `unable_to_determine`: no failure is recorded, and a needed fact is not recorded, or the applicant asked and there is no decision yet.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-617-7310-2026-12-07
    cite: "12 CFR 617.7310(c)"
    quote: "Additionally, the applicant or borrower is entitled to a copy of each independent collateral evaluation used by the qualified lender."
  - source: usc-12-2200
    cite: "12 U.S.C. 2200"
    quote: "copies of each appraisal of the borrower's assets made or used by the qualified lender"
  - source: ecfr-12-cfr-617-7015-2026-12-10
    cite: "12 CFR 617.7015(b)(1)"
    quote: "the borrower rights provisions of sections 4.14, 4.14A, 4.14B, 4.14C, 4.14D, and 4.36 of the Act do not apply to a loan made on or after February 10, 1996, and designated for sale into a secondary market at the time the loan was made."
  - source: ecfr-12-cfr-617-7015-2026-12-10
    cite: "12 CFR 617.7015(b)(2)"
    quote: "Borrower rights apply to a loan designated for sale under paragraph (b)(1) of this section but not sold into a secondary market during the 180-day period that begins on the date of designation."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### BRR-CRC-EVALUATION

When the applicant requested an independent collateral evaluation in the review, did the committee provide the required list, and did the lender provide the copy of part 614, subpart F? The rule reads the request date, the list date, the number of independent evaluators on the list, and the copy.

The right covers any interest in property that secures the loan or is offered as security, except stock or participation certificates of the lender. The words "agricultural real estate" in the first sentence of 12 CFR 617.7310(d) do not limit it. The case has no fact about the kind of collateral, and a refused request stays `not_satisfied`.

- `does_not_apply`: the case records that no review, or no independent collateral evaluation, was requested and records no refusal of a request, or the secondary market designation removes the CRC rules (see "Order of the rules"). A recorded refusal of a request counts as a request.
- `satisfied`: a list of three or more independent evaluators was provided within 30 days of the request, and the copy was provided.
- `not_satisfied`: the list was late or had less than three names, the request was refused, the copy was not provided, or the period ended with no list.
- `unable_to_determine`: no failure is recorded, and a needed fact is not recorded or the period has not ended.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-617-7310-2026-12-07
    cite: "12 CFR 617.7310(d)"
    quote: "As part of a CRC review, an applicant may request an independent collateral evaluation of the agricultural real estate securing the loan or being offered as security, regardless of whether collateral was an identified reason for the adverse credit decision."
  - source: ecfr-12-cfr-617-7310-2026-12-07
    cite: "12 CFR 617.7310(d) (second sentence)"
    quote: "The independent collateral evaluation may be for any interest(s) in the property securing the loan, except stock or participation certificates issued by the qualified lender and held by the applicant or borrower."
  - source: usc-12-2202
    cite: "12 U.S.C. 2202(d)(1)"
    quote: "a request for an independent appraisal, by an accredited appraiser, of any interests in property securing the loan (other than the stock or participation certificates of the qualified lender held by the borrower)"
  - source: ecfr-12-cfr-617-7310-2026-12-07
    cite: "12 CFR 617.7310(d)(1), list of evaluators"
    quote: "The CRC must provide the applicant or borrower with a list of three independent evaluators approved by the qualified lender within 30 days of the request for an independent collateral evaluation."
  - source: ecfr-12-cfr-617-7310-2026-12-07
    cite: "12 CFR 617.7310(d)(1), copy of part 614, subpart F"
    quote: "The qualified lender must provide the applicant or borrower a copy of part 614, subpart F, for presentation to the selected independent evaluator."
  - source: ecfr-12-cfr-617-7015-2026-12-10
    cite: "12 CFR 617.7015(b)(1)"
    quote: "the borrower rights provisions of sections 4.14, 4.14A, 4.14B, 4.14C, 4.14D, and 4.36 of the Act do not apply to a loan made on or after February 10, 1996, and designated for sale into a secondary market at the time the loan was made."
  - source: ecfr-12-cfr-617-7015-2026-12-10
    cite: "12 CFR 617.7015(b)(2)"
    quote: "Borrower rights apply to a loan designated for sale under paragraph (b)(1) of this section but not sold into a secondary market during the 180-day period that begins on the date of designation."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### BRR-CRC-CONSIDERATION

Did the committee consider the independent collateral evaluation before its decision? The rule reads whether the applicant requested a review and an evaluation, whether the request was refused, the date the applicant delivered the evaluation, whether the evaluation conforms to part 614, subpart F, whether the committee considered it, and the decision date.

The text says that the applicant must complete the evaluation "within a reasonable period of time" (12 CFR 617.7310(d)(2)). It gives no number of days, so the rule does not decide that period. The duties of the applicant in 617.7310(d)(2) get no rule.

- `does_not_apply`: the case records that no review was requested, or that no evaluation was requested, or that the lender refused the request, or that the evaluation does not conform to part 614, subpart F, or the secondary market designation removes the CRC rules (see "Order of the rules"). A refused request is a failure of BRR-CRC-EVALUATION.
- `satisfied`: the committee considered the delivered evaluation before its decision.
- `not_satisfied`: the committee did not consider the delivered evaluation, and the evaluation conforms to part 614, subpart F.
- `review_required`: the committee decided before the applicant delivered a requested evaluation.
- `unable_to_determine`: no failure is recorded, and a needed fact is not recorded. This includes the conformance of the evaluation, and a case with no decision yet.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-617-7310-2026-12-07
    cite: "12 CFR 617.7310(d)(3), consideration of the evaluation"
    quote: "The CRC will consider the results of any independent collateral evaluation before making a final determination with respect to the loan or restructuring"
  - source: ecfr-12-cfr-617-7310-2026-12-07
    cite: "12 CFR 617.7310(d)(3), evaluation that does not conform"
    quote: "except the CRC is not required to consider a collateral evaluation that does not conform to the collateral evaluation standards described in part 614, subpart F, of this chapter."
  - source: ecfr-12-cfr-617-7310-2026-12-07
    cite: "12 CFR 617.7310(d)(2)"
    quote: "The evaluation must be completed within a reasonable period of time, taking into consideration any extenuating circumstance."
  - source: ecfr-12-cfr-617-7015-2026-12-10
    cite: "12 CFR 617.7015(b)(1)"
    quote: "the borrower rights provisions of sections 4.14, 4.14A, 4.14B, 4.14C, 4.14D, and 4.36 of the Act do not apply to a loan made on or after February 10, 1996, and designated for sale into a secondary market at the time the loan was made."
  - source: ecfr-12-cfr-617-7015-2026-12-10
    cite: "12 CFR 617.7015(b)(2)"
    quote: "Borrower rights apply to a loan designated for sale under paragraph (b)(1) of this section but not sold into a secondary market during the 180-day period that begins on the date of designation."
outcomes: [satisfied, not_satisfied, unable_to_determine, review_required, does_not_apply]
```

### BRR-CRC-DECISION

Did the committee decide in time and notify the applicant in writing with the reasons? The rule reads the meeting date, the decision date, the notice date, the form of the notice, the reasons, and the review date of the file.

The text says to notify promptly and gives no number of days for the notice.

- `does_not_apply`: the case records that no review was requested, or the secondary market designation removes the CRC rules (see "Order of the rules").
- `satisfied`: the decision is on or after the meeting and 30 days or less after it, and a written notice with the reasons is dated on the decision date.
- `review_required`: the decision is in time, and a written notice with the reasons is dated after the decision date.
- `not_satisfied`: the decision is more than 30 days after the meeting, no decision exists after that period, or a committee decision date is recorded and the notice was not in writing or has no reasons, or the case records that no notice was sent. With no committee decision date, "no notice" is not a failure.
- `unable_to_determine`: no failure is recorded, and a needed fact is not recorded or the period has not ended. The rule also gives it when the decision is dated before the meeting, or the notice is dated before the decision, and it names both dates.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-617-7310-2026-12-07
    cite: "12 CFR 617.7310(e), decision in 30 days"
    quote: "The CRC must reach a decision, and it must be the final decision of the qualified lender, not later than 30 days after the meeting on the request under review."
  - source: ecfr-12-cfr-617-7310-2026-12-07
    cite: "12 CFR 617.7310(e), written notice"
    quote: "After making its decision, the committee must promptly notify the applicant or borrower in writing of the decision and the reasons for the decision."
  - source: ecfr-12-cfr-617-7015-2026-12-10
    cite: "12 CFR 617.7015(b)(1)"
    quote: "the borrower rights provisions of sections 4.14, 4.14A, 4.14B, 4.14C, 4.14D, and 4.36 of the Act do not apply to a loan made on or after February 10, 1996, and designated for sale into a secondary market at the time the loan was made."
  - source: ecfr-12-cfr-617-7015-2026-12-10
    cite: "12 CFR 617.7015(b)(2)"
    quote: "Borrower rights apply to a loan designated for sale under paragraph (b)(1) of this section but not sold into a secondary market during the 180-day period that begins on the date of designation."
outcomes: [satisfied, not_satisfied, unable_to_determine, review_required, does_not_apply]
```

### BRR-CRC-RECORD

Does the lender keep the record of the review? The rule reads whether the file has the request, the minutes of the meeting and the disposition of the review.

- `does_not_apply`: the case records that no review was requested, or the secondary market designation removes the CRC rules (see "Order of the rules").
- `satisfied`: each of the records that is due is recorded as present. Minutes are due after a meeting. A disposition is due after a decision.
- `not_satisfied`: a record that is due is recorded as absent.
- `unable_to_determine`: the request or a record that is due is not recorded. With no decision date recorded, no disposition is due. With no meeting date and no decision date, or with no decision date after the 30-day decision period, the missing fact is `decision_date`.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-617-7315-2026-12-07
    cite: "12 CFR 617.7315"
    quote: "A qualified lender must maintain a complete file of all requests for CRC reviews, including participation in state mediation programs, the minutes of each CRC meeting, and the disposition of each review by the CRC."
  - source: ecfr-12-cfr-617-7015-2026-12-10
    cite: "12 CFR 617.7015(b)(1)"
    quote: "the borrower rights provisions of sections 4.14, 4.14A, 4.14B, 4.14C, 4.14D, and 4.36 of the Act do not apply to a loan made on or after February 10, 1996, and designated for sale into a secondary market at the time the loan was made."
  - source: ecfr-12-cfr-617-7015-2026-12-10
    cite: "12 CFR 617.7015(b)(2)"
    quote: "Borrower rights apply to a loan designated for sale under paragraph (b)(1) of this section but not sold into a secondary market during the 180-day period that begins on the date of designation."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```
