---
gist: "Read me when: you change the TRID evaluator, its tests, its response templates or its prompt."
regime: trid
prefix: TRID
title: Coverage and timing of the integrated disclosures (12 CFR 1026.19(e) and (f))
revision: 4
---

# Coverage and timing of the integrated disclosures (12 CFR 1026.19(e) and (f)) - regime specification

## Current calendar evidence

The current review selects the dated precise-holiday list from the verified
release. A date outside the list's window is unknown. Creditor business days
depend on the actual office record, including exceptional opening or closure.
The D19 office schedule is a separate policy. A date or planned schedule is
not proof that an office was actually open. Observed holidays and legal public
holidays use their respective dates. The legacy calendar stays available for
historical replay. These calendar facts alone do not establish a disclosure
deadline or receipt.

## Scope

The evaluator reviews one mortgage transaction. It decides:

- whether 12 CFR 1026.19(e) and (f) cover the transaction;
- whether the creditor delivered the Loan Estimate in time;
- whether the consumer received the Closing Disclosure, and each corrected Closing Disclosure, in time;
- whether the charges are within the good faith limits, or the creditor cured an excess.

The facts come from the case. The evaluator does not read documents. It does not calculate the annual percentage rate (APR). A fact that is not recorded is never compliance.

Two kinds of business day apply:

- The three business days to deliver the Loan Estimate count the days on which the offices of the creditor are open.
- All other periods in this specification count each calendar day except Sundays and legal public holidays. This specification calls these days specific business days.

A disclosure that is delivered in person is received on its delivery date. For a disclosure that is delivered in another way, the consumer is considered to have received it three specific business days after it is delivered or placed in the mail. This is the presumed receipt date.

A recorded receipt date with recorded evidence (`receipt_evidence_documented`) replaces the presumed receipt date when it is earlier than the presumed date and not before the delivery date. A receipt date with no recorded evidence keeps the presumed date. The evaluator does not read the evidence.

A recorded waiver (`waiver_documented`) means a dated written statement that describes a bona fide personal financial emergency, modifies or waives the waiting period, and has the signature of each consumer who is primarily liable. The statement is not a printed form. A waiver counts only if the consumer received the related disclosure on or before consummation.

The evaluator tests the application window first (TRID-APPLICATION-WINDOW), and then coverage (TRID-SCOPE). For a transaction that is not covered, the evaluator decides no other rule.

The pinned regulation text is 12 CFR 1026.19, 12 CFR 1026.2 and 12 CFR 1026.3 in `compliance_mcp/trid/pack/sources/`, as issued on 2026-10-07. The pack also pins Supplement I to part 1026, as issued on 2026-12-10. The rules use only the comments that they cite. The pack file `thresholds.yaml` repeats the numbers of days and the percentage of the quoted text. They are not institution policy requirements.

## Compliance result and classification

The evaluator gives each review a classification, a status and a compliance result.

- Classification and status: "Not Covered" with "Determined" when TRID-SCOPE gives `does_not_apply`; "Review Required" with "Review Required" when TRID-SCOPE gives `unable_to_determine`, because "TRID Covered" would state a coverage that the facts do not show (S-1 below changes this when a rule also gives `not_satisfied`); otherwise "TRID Covered" with "Determined". An application before the window gives "Unable To Determine" for all three values.
- Compliance result: "Not Applicable" for a transaction that is not covered.
- Suite convention S-1 (a recorded failure with coverage not determined): when a rule gives `not_satisfied` and TRID-SCOPE gives `unable_to_determine`, the compliance result is "Potential Issue", and the classification and the status are "Unable To Determine". The result is not "Non-Compliant", because the record does not show that the duty exists. The finding line still shows the failure. This convention takes the place of the earlier mapping "Review Required" with "Non-Compliant".
- Suite convention S-3 (a failure of institution policy alone): when each rule that gives `not_satisfied` has the basis `institution_policy` (mark P or S), the compliance result is "Potential Issue", not "Non-Compliant". "Non-Compliant" needs one `not_satisfied` rule with the basis `regulatory`. Today TRID-CREDITOR-OPEN-DAYS and TRID-HOLIDAY-CALENDAR have the mark S, and they give only `applies` or `does_not_apply`. So S-3 changes no result of this regime now, and a test proves it.
- Compliance result "Non-Compliant" (after S-1 and S-3): a timing rule gives `not_satisfied`; or TRID-TOLERANCE gives `not_satisfied` for an excess and the cure failed on the record. The cure failed on the record when the refund date or the delivery date of the corrected disclosures is after day 60 after consummation, or when `review_date` is after day 60 and no cure is recorded.
- Compliance result "Potential Issue": an excess is not cured, and day 60 has not passed on the record; or a rule gives `unable_to_determine`; or S-1 or S-3 applies.
- Compliance result "Compliant": no other mapping applies.

The fact `review_date` is the date of the review. When the review finds an uncured excess and the case has no `review_date`, the evaluator reports `review_date` as a missing fact. The result is then "Potential Issue", and the reader sees why it is not final. An absent `review_date` is never compliance.

A recorded refund or corrected disclosure after day 60 shows the failed cure without `review_date`. For one zero tolerance charge that exceeds its estimate by 100, with consummation on 2026-06-12 and day 60 on 2026-08-11:

- a refund of 100 and corrected disclosures both on 2026-08-12 give "Non-Compliant" (probe P5a);
- a refund on 2026-07-01 and corrected disclosures on 2026-08-12 give "Non-Compliant" (probe P5b);
- no refund and no `review_date` give "Potential Issue" and the missing fact `review_date` (probe P5c).

Defaults for a fact that the case does not record:

- `reverse_mortgage` absent means false. The transaction is not a reverse mortgage.
- `timeshare` absent means false. The transaction is not a timeshare.
- For a charge with unrecorded group facts, the evaluator tests each assignment to the ten percent group and the zero tolerance group. It does this for at most 12 such charges. For more than 12, it tests each such charge only in the ten percent group. A result `satisfied` then becomes `unable_to_determine`.
- A consummation date before the application date is an input error. The evaluator gives no result.

The fact `revision_documented` is true only if the record of the creditor shows, for the revised charge, the original estimate, the reason for the revision and how it affected the settlement costs, that the revised estimate is higher than the original only as far as the reason raised the cost, and that the timing requirements of 1026.19(e)(4) were satisfied (comment 19(e)(3)(iv)-3). Those requirements are three business days from the information that shows the reason ((e)(4)(i)), no revised Loan Estimate on or after the date of the Closing Disclosure, and receipt of the revised Loan Estimate four business days before consummation ((e)(4)(ii)). The case holds no date of a revised disclosure, so the evaluator takes the fact from the case and does not test the dates. The issue file records this gap.

## Out of scope

- Funds pricing, loan servicing and the general ledger.
- The timing of revised Loan Estimates (1026.19(e)(4)).
- The content and accuracy of the forms, the written list of settlement service providers, and the fee and document restrictions before an intent to proceed.
- Corrected disclosures for events after consummation and for clerical errors, the seller disclosures, average charges and the special information booklet.
- Reverse mortgage disclosures (1026.19(a)) and variable-rate disclosures (1026.19(b)). A reverse mortgage and open-end credit can have other Regulation Z disclosure duties. This review does not decide them.
- Whether the institution is a creditor (1026.2(a)(17)), and whether a lien arises solely by operation of law (1026.2(a)(25)). The institution decides both before it uses the result.
- The case of a timeshare that is consummated within three business days of the application, where the Closing Disclosure can take the place of the Loan Estimate (comment 19(e)(1)(iii)-4).
- The comments of Supplement I that no rule cites. The comments that the rules use are in the authorities of those rules.
- 12 CFR 1026.22 and the other sections of part 1026. The pack does not pin them.
- The issue file `specs/regimes/issues/trid.md` lists each gap.

## Requirements

### TRID-APPLICATION-WINDOW

The window starts on 2018-10-01, the date from which the pinned text of 1026.19 is mandatory. `unable_to_determine` means that the application date is before that date. The evaluator then decides no other rule. This rule gives no result for a later date.

Two earlier periods exist. For an application received from 2015-10-03 to 2018-09-30, the integrated disclosure rule applied, but the amendments of 2017 were optional. An act or omission then violates part 1026 only if it violates both the present text and the text as in effect on 2017-10-09. The pack does not pin that earlier text, so the evaluator gives no result. For an application received before 2015-10-03, the integrated disclosure rule did not apply. The message names both periods.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 1(d)(5)-1.i"
    quote: "for which the creditor or mortgage broker receives an application on or after October 3, 2015 (the effective date)"
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 1(d)(5)-2.i"
    quote: "compliance with the amendments to this part effective on October 10, 2017 (the 2017 TILA-RESPA Amendments) is mandatory with respect to transactions for which a creditor or mortgage broker received an application on or after October 1, 2018."
outcomes: [unable_to_determine]
```

### TRID-CREDITOR-OPEN-DAYS

Which days are the offices of the creditor open? The evaluator uses this value for TRID-LE-3DAY. The default is a demonstration value for a lender whose offices are open from Monday to Friday. A creditor that opens on Saturday must supply its open days in the case, because the default gives it a later deadline.

The default counts each Monday to Friday as an open day, also a legal public holiday. The case supplies the dates on which the offices are closed in `creditor_closed_dates`. Comment 2(a)(6)-2 gives the holiday rule to the listed paragraphs, and 1026.19(e)(1)(iii)(A) is not one of them, so the closed dates are a fact of the creditor. When the case does not record `creditor_closed_dates` and a holiday of the pack calendar, or the weekday on which it is observed, is inside the three-day count, the evaluator computes the deadline of TRID-LE-3DAY both ways: with each such day open, and with each such day closed. A changed outcome gives TRID-LE-3DAY `unable_to_determine`, and the evaluator reports `creditor_closed_dates` as a missing fact. A recorded `creditor_closed_dates` is always used.

- `applies`: the case does not supply the open days. The evaluator uses the pack default, Monday to Friday.
- `does_not_apply`: the case supplies the open days.

Probe P1a: the application is on Friday 2026-05-22, the Loan Estimate is delivered in person on Thursday 2026-05-28, and no closed date is recorded. Memorial Day is Monday 2026-05-25. The deadline is 2026-05-27 with the day open and 2026-05-28 with the day closed. TRID-LE-3DAY gives `unable_to_determine`, and the result is "Potential Issue". Probe P1b: the case adds `creditor_closed_dates: ["2026-05-25"]`. The deadline is 2026-05-28, TRID-LE-3DAY gives `satisfied`, and the result is "Compliant".

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-trid-thresholds
    cite: "TRID pack thresholds.yaml, authority_note"
    quote: "The default creditor open days are institution policy and are used only when the case does not supply creditor_open_days."
outcomes: [applies, does_not_apply]
```

### TRID-HOLIDAY-CALENDAR

The evaluator takes the legal public holidays from the pack calendar. It takes each holiday on its calendar date. `applies` means that the transaction is covered and the evaluator used this calendar.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-trid-calendar
    cite: "TRID pack calendar.yaml, authority_note"
    quote: "Holidays are taken on their own calendar date; a holiday on a Saturday is NOT moved to the observed Friday. That reading is an engineering interpretation awaiting compliance review."
outcomes: [applies]
```

### TRID-SCOPE

Is the transaction closed-end consumer credit, extended to a natural person, that real property or a cooperative unit secures, other than a reverse mortgage, and not exempt under 1026.3?

The case records these facts:

- the consumer purpose (`consumer_purpose`): 1026.3(a)(1) exempts credit primarily for a business, commercial or agricultural purpose;
- the natural person (`consumer_natural_person`): the credit is extended to a natural person. Credit to a trust for tax or estate planning purposes, or to a land trust, counts as credit to a natural person (comment 2(a)(11)-3). 1026.3(a)(2) exempts credit to other than a natural person;
- the partial exemption (`partial_exemption_1026_3h`, optional): the transaction meets each criterion of 1026.3(h), and the creditor does not choose to provide the disclosures of 1026.19(e) and (f). The evaluator does not test the criteria. A fact that is not recorded means false, and the evaluator then decides the other conditions;
- the closed-end term, the real property or cooperative unit security, and the reverse mortgage fact.

Outcomes:

- `applies`: the credit is for a consumer purpose, is extended to a natural person, and is closed-end, real property or a cooperative unit secures it, it is not a reverse mortgage, and the partial exemption is not recorded as true.
- `does_not_apply`: the case records that one of these conditions is false, or records the partial exemption as true. The message names the fact that is false.
- `unable_to_determine`: no condition is recorded as false, and the consumer purpose or the natural person is not recorded. The evaluator then decides the other rules as for a covered transaction.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-3-2026-12-10
    cite: "12 CFR 1026.3(a)(1)"
    quote: "An extension of credit primarily for a business, commercial or agricultural purpose."
  - source: ecfr-12-cfr-1026-3-2026-12-10
    cite: "12 CFR 1026.3(a)(2)"
    quote: "An extension of credit to other than a natural person, including credit to government agencies or instrumentalities."
  - source: ecfr-12-cfr-1026-3-2026-12-10
    cite: "12 CFR 1026.3(h)"
    quote: "The special disclosure requirements in § 1026.19(g) and, unless the creditor chooses to provide the disclosures described in § 1026.19(e) and (f), in § 1026.19(e) and (f) do not apply to a transaction that satisfies all of the following criteria:"
  - source: ecfr-12-cfr-1026-2-2026-10-07
    cite: "12 CFR 1026.2(a)(11)"
    quote: "Consumer means a cardholder or natural person to whom consumer credit is offered or extended."
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 2(a)(11)-3"
    quote: "Credit extended to trusts established for tax or estate planning purposes or to land trusts, as described in comment 3(a)-10, is considered to be extended to a natural person for purposes of the definition of consumer."
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(e)(1)(i)"
    quote: "In a closed-end consumer credit transaction secured by real property or a cooperative unit, other than a reverse mortgage subject to § 1026.33, the creditor shall provide the consumer with good faith estimates of the disclosures in § 1026.37."
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(f)(1)(i)"
    quote: "In a transaction subject to paragraph (e)(1)(i) of this section, the creditor shall provide the consumer with the disclosures required under § 1026.38 reflecting the actual terms of the transaction."
  - source: ecfr-12-cfr-1026-2-2026-10-07
    cite: "12 CFR 1026.2(a)(12)"
    quote: "means credit offered or extended to a consumer primarily for personal, family, or household purposes."
outcomes: [applies, does_not_apply, unable_to_determine]
```

### TRID-LE-3DAY

Did the creditor deliver the Loan Estimate, or place it in the mail, no later than the third business day after the creditor received the application? The business days are the days on which the offices of the creditor are open. This rule also applies to a timeshare.

- `satisfied`: the delivery date is on or before the third business day.
- `not_satisfied`: the delivery date is after the third business day.
- `unable_to_determine`: the delivery of the Loan Estimate is not recorded; or the delivery date is before the application date (conflicting evidence); or the outcome changes with the closed dates that the case does not record (see TRID-CREDITOR-OPEN-DAYS).

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 2(a)(6)-1"
    quote: "Activities that indicate that the creditor is open for substantially all of its business functions include the availability of personnel to make loan disbursements, to open new accounts, and to handle credit transaction inquiries."
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 2(a)(6)-2"
    quote: "A more precise rule for what is a business day (all calendar days except Sundays and the Federal legal holidays specified in 5 U.S.C. 6103(a)) applies when the right of rescission, the receipt of disclosures for certain dwelling- or real estate-secured mortgage transactions under §§ 1026.19(a)(1)(ii), 1026.19(a)(2), 1026.19(e)(1)(iii)(B), 1026.19(e)(1)(iv), 1026.19(e)(2)(i)(A), 1026.19(e)(4)(ii), 1026.19(f)(1)(ii), 1026.19(f)(1)(iii), 1026.20(e)(5), 1026.31(c), or the receipt of disclosures for private education loans under § 1026.46(d)(4) is involved."
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(e)(1)(iii)(A)"
    quote: "The creditor shall deliver or place in the mail the disclosures required under paragraph (e)(1)(i) of this section not later than the third business day after the creditor receives the consumer's application, as defined in § 1026.2(a)(3)."
  - source: ecfr-12-cfr-1026-2-2026-10-07
    cite: "12 CFR 1026.2(a)(3)(ii)"
    quote: "an application consists of the submission of the consumer's name, the consumer's income, the consumer's social security number to obtain a credit report, the property address, an estimate of the value of the property, and the mortgage loan amount sought."
  - source: ecfr-12-cfr-1026-2-2026-10-07
    cite: "12 CFR 1026.2(a)(6)"
    quote: "means a day on which the creditor's offices are open to the public for carrying on substantially all of its business functions."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### TRID-LE-7DAY

Did the creditor deliver the Loan Estimate, or place it in the mail, no later than the seventh specific business day before consummation?

- `does_not_apply`: a timeshare plan interest secures the transaction; or a waiver is recorded and the consumer received the Loan Estimate on or before consummation.
- `satisfied`: the delivery date is on or before the seventh specific business day before consummation.
- `not_satisfied`: the delivery date is later, and no waiver counts.
- `unable_to_determine`: the delivery of the Loan Estimate is not recorded, and the transaction is not a timeshare; or the delivery date is before the application date (conflicting evidence).

The receipt date decides only the waiver. An earlier receipt date with recorded evidence replaces the presumed receipt date. A recorded waiver then counts if that earlier date is on or before consummation, so the rule gives `does_not_apply`. A receipt date with no recorded evidence keeps the presumed date, and the outcome is the same as with no receipt date.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(e)(1)(iii)(B)"
    quote: "the creditor shall deliver or place in the mail the disclosures required under paragraph (e)(1)(i) of this section not later than the seventh business day before consummation of the transaction."
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(e)(1)(iii)(C)"
    quote: "For a transaction secured by a consumer's interest in a timeshare plan described in 11 U.S.C. 101(53D), paragraph (e)(1)(iii)(B) of this section does not apply."
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(e)(1)(iv)"
    quote: "the consumer is considered to have received the disclosures three business days after they are delivered or placed in the mail."
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(e)(1)(v)"
    quote: "the consumer may modify or waive the seven-business-day waiting period for early disclosures required under paragraph (e)(1)(iii)(B) of this section, after receiving the disclosures required under paragraph (e)(1)(i) of this section."
  - source: ecfr-12-cfr-1026-2-2026-10-07
    cite: "12 CFR 1026.2(a)(6)"
    quote: "the term means all calendar days except Sundays and the legal public holidays specified in 5 U.S.C. 6103(a)"
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 19(e)(1)(iv)-2"
    quote: "The creditor may, alternatively, rely on evidence that the consumer received the emailed disclosures earlier. For example, if the creditor emails the disclosures at 1 p.m. on Tuesday, the consumer emails the creditor with an acknowledgement of receipt of the disclosures at 5 p.m. on the same day, the creditor could demonstrate that the disclosures were received on the same day."
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 19(f)(1)(ii)-2"
    quote: "provided the requirements of § 1026.38(t)(3)(iii) relating to disclosures in electronic form are satisfied and assuming that each weekday is a business day, and provided that the creditor obtains evidence that the consumer received the emailed disclosures on Monday."
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 19(f)(1)(iii)-1"
    quote: "The creditor may, alternatively, rely on evidence that the consumer received the disclosures earlier than three business days after mailing."
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 19(f)(1)(iii)-2"
    quote: "The creditor may, alternatively, rely on evidence that the consumer received the emailed disclosures earlier after delivery."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### TRID-CD-3DAY

Did the consumer receive the Closing Disclosure in time? The limit is three specific business days before consummation. For a timeshare, the limit is consummation.

- `satisfied`: the receipt date is on or before the limit.
- `not_satisfied`: the receipt date is after the limit, and no waiver counts.
- `unable_to_determine`: the delivery of the Closing Disclosure is not recorded.
- `does_not_apply`: a waiver is recorded for a transaction that is not a timeshare, and the consumer received the Closing Disclosure on or before consummation.

The receipt date is the presumed receipt date, unless a recorded receipt date with recorded evidence is earlier (see Scope). An earlier receipt date with recorded evidence that is on or before the limit gives `satisfied`, also when the presumed date is after the limit. A receipt date with no recorded evidence keeps the presumed date: the outcome is the same as with no receipt date, and `not_satisfied` stays when the presumed date is after the limit.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(f)(1)(ii)(A)"
    quote: "the creditor shall ensure that the consumer receives the disclosures required under paragraph (f)(1)(i) of this section no later than three business days before consummation."
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(f)(1)(ii)(B)"
    quote: "For transactions secured by a consumer's interest in a timeshare plan described in 11 U.S.C. 101(53D), the creditor shall ensure that the consumer receives the disclosures required under paragraph (f)(1)(i) of this section no later than consummation."
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(f)(1)(iii)"
    quote: "If any disclosures required under paragraph (f)(1)(i) of this section are not provided to the consumer in person, the consumer is considered to have received the disclosures three business days after they are delivered or placed in the mail."
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(f)(1)(iv)"
    quote: "the consumer may modify or waive the three-business-day waiting period under paragraph (f)(1)(ii)(A) or (f)(2)(ii) of this section, after receiving the disclosures required under paragraph (f)(1)(i) of this section."
  - source: ecfr-12-cfr-1026-2-2026-10-07
    cite: "12 CFR 1026.2(a)(6)"
    quote: "the term means all calendar days except Sundays and the legal public holidays specified in 5 U.S.C. 6103(a)"
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 19(e)(1)(iv)-2"
    quote: "The creditor may, alternatively, rely on evidence that the consumer received the emailed disclosures earlier. For example, if the creditor emails the disclosures at 1 p.m. on Tuesday, the consumer emails the creditor with an acknowledgement of receipt of the disclosures at 5 p.m. on the same day, the creditor could demonstrate that the disclosures were received on the same day."
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 19(f)(1)(ii)-2"
    quote: "provided the requirements of § 1026.38(t)(3)(iii) relating to disclosures in electronic form are satisfied and assuming that each weekday is a business day, and provided that the creditor obtains evidence that the consumer received the emailed disclosures on Monday."
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 19(f)(1)(iii)-1"
    quote: "The creditor may, alternatively, rely on evidence that the consumer received the disclosures earlier than three business days after mailing."
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 19(f)(1)(iii)-2"
    quote: "The creditor may, alternatively, rely on evidence that the consumer received the emailed disclosures earlier after delivery."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### TRID-CD-REVISED-3DAY

Did a change need a new waiting period, and did the consumer receive the corrected Closing Disclosure at least three specific business days before consummation? Three changes need a new waiting period: the disclosed APR becomes inaccurate, the loan product changes, or a prepayment penalty is added. The case records them in `cd_changes_requiring_new_waiting_period`. An empty list records that no such change occurred. This rule then gives no result. The limit also applies to a timeshare.

The case records a list of corrected Closing Disclosures. Each entry records its delivery date, its delivery method, its receipt facts (see Scope) and the changes of 1026.19(f)(2)(ii) that it corrects. An entry with an empty list of changes corrects none. The rule judges each entry that corrects a change. It gives one result: the worst outcome of these entries, in this order: `not_satisfied`, `unable_to_determine`, `satisfied`, `does_not_apply`. The message names the entry.

The receipt date of an entry is the presumed receipt date, unless a recorded receipt date with recorded evidence is earlier (see Scope). An earlier receipt date with recorded evidence that is on or before the limit gives `satisfied`. A receipt date with no recorded evidence keeps the presumed date.

- `satisfied`: the entry was received on or before the limit. This is also the outcome when the changes of the entry are not recorded and the entry was received by the limit.
- `not_satisfied`: the entry corrects a change, it was received after the limit, and no waiver counts.
- `unable_to_determine`: a change is recorded and no entry corrects it; or the changes of an entry are not recorded and the entry was not received by the limit.
- `does_not_apply`: the entry corrects a change, a waiver is recorded, and the consumer received the entry on or before consummation.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(f)(2)(ii)"
    quote: "the creditor shall ensure that the consumer receives corrected disclosures containing all changed terms in accordance with the requirements of paragraph (f)(1)(ii)(A) of this section:"
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(f)(2)(ii)(A)"
    quote: "The annual percentage rate disclosed under § 1026.38(o)(4) becomes inaccurate, as defined in § 1026.22."
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(f)(2)(ii)(B)"
    quote: "The loan product is changed, causing the information disclosed under § 1026.38(a)(5)(iii) to become inaccurate."
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(f)(2)(ii)(C)"
    quote: "A prepayment penalty is added, causing the statement regarding a prepayment penalty required under § 1026.38(b) to become inaccurate."
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(f)(1)(iv)"
    quote: "the consumer may modify or waive the three-business-day waiting period under paragraph (f)(1)(ii)(A) or (f)(2)(ii) of this section, after receiving the disclosures required under paragraph (f)(1)(i) of this section."
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(f)(1)(ii)(A)"
    quote: "the creditor shall ensure that the consumer receives the disclosures required under paragraph (f)(1)(i) of this section no later than three business days before consummation."
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(f)(1)(iii)"
    quote: "If any disclosures required under paragraph (f)(1)(i) of this section are not provided to the consumer in person, the consumer is considered to have received the disclosures three business days after they are delivered or placed in the mail."
  - source: ecfr-12-cfr-1026-2-2026-10-07
    cite: "12 CFR 1026.2(a)(6)"
    quote: "the term means all calendar days except Sundays and the legal public holidays specified in 5 U.S.C. 6103(a)"
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 19(e)(1)(iv)-2"
    quote: "The creditor may, alternatively, rely on evidence that the consumer received the emailed disclosures earlier. For example, if the creditor emails the disclosures at 1 p.m. on Tuesday, the consumer emails the creditor with an acknowledgement of receipt of the disclosures at 5 p.m. on the same day, the creditor could demonstrate that the disclosures were received on the same day."
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 19(f)(1)(ii)-2"
    quote: "provided the requirements of § 1026.38(t)(3)(iii) relating to disclosures in electronic form are satisfied and assuming that each weekday is a business day, and provided that the creditor obtains evidence that the consumer received the emailed disclosures on Monday."
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 19(f)(1)(iii)-1"
    quote: "The creditor may, alternatively, rely on evidence that the consumer received the disclosures earlier than three business days after mailing."
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 19(f)(1)(iii)-2"
    quote: "The creditor may, alternatively, rely on evidence that the consumer received the emailed disclosures earlier after delivery."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### TRID-CD-CORRECTED

For a corrected Closing Disclosure that corrects no change that needs a new waiting period, did the consumer receive it at or before consummation? The case records a list of corrected Closing Disclosures (see TRID-CD-REVISED-3DAY). The rule judges each entry with an empty list of changes. It gives no result when the case records no such entry. It gives one result: the worst outcome of its entries, in this order: `not_satisfied`, `satisfied`. The message names the entry. A waiver does not change this limit.

The receipt date of an entry is the presumed receipt date, unless a recorded receipt date with recorded evidence is earlier (see Scope). An earlier receipt date with recorded evidence that is on or before the consummation date gives `satisfied`, also when the presumed date is after consummation. A receipt date with no recorded evidence keeps the presumed date: a disclosure that is sent by mail on the consummation date gives `not_satisfied`.

- `satisfied`: the receipt date of each entry is on or before the consummation date.
- `not_satisfied`: the receipt date of an entry is after the consummation date.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(f)(2)(i)"
    quote: "the creditor shall provide corrected disclosures reflecting any changed terms to the consumer so that the consumer receives the corrected disclosures at or before consummation."
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(f)(1)(iii)"
    quote: "If any disclosures required under paragraph (f)(1)(i) of this section are not provided to the consumer in person, the consumer is considered to have received the disclosures three business days after they are delivered or placed in the mail."
  - source: ecfr-12-cfr-1026-2-2026-10-07
    cite: "12 CFR 1026.2(a)(6)"
    quote: "the term means all calendar days except Sundays and the legal public holidays specified in 5 U.S.C. 6103(a)"
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 19(e)(1)(iv)-2"
    quote: "The creditor may, alternatively, rely on evidence that the consumer received the emailed disclosures earlier. For example, if the creditor emails the disclosures at 1 p.m. on Tuesday, the consumer emails the creditor with an acknowledgement of receipt of the disclosures at 5 p.m. on the same day, the creditor could demonstrate that the disclosures were received on the same day."
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 19(f)(1)(ii)-2"
    quote: "provided the requirements of § 1026.38(t)(3)(iii) relating to disclosures in electronic form are satisfied and assuming that each weekday is a business day, and provided that the creditor obtains evidence that the consumer received the emailed disclosures on Monday."
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 19(f)(1)(iii)-1"
    quote: "The creditor may, alternatively, rely on evidence that the consumer received the disclosures earlier than three business days after mailing."
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 19(f)(1)(iii)-2"
    quote: "The creditor may, alternatively, rely on evidence that the consumer received the emailed disclosures earlier after delivery."
outcomes: [satisfied, not_satisfied]
```

### TRID-TOLERANCE

Are the charges that the consumer paid within the good faith limits, or did the creditor cure the excess?

The evaluator tests the charges in these groups:

- Zero tolerance: a charge must not exceed the disclosed amount. A charge is in this group unless the case records that it belongs to another group.
- Ten percent: a recording fee; or a charge for a third-party service that is not paid to the creditor or an affiliate, for which the creditor permits the consumer to shop. The total of these charges must not exceed the total of their disclosed amounts by more than 10 percent.
- Not limited: a charge that the case records as a charge of 1026.19(e)(3)(iii) (the category `no_tolerance_bona_fide`). It has no limit on its amount. It needs facts, as the paragraph "Charges of 1026.19(e)(3)(iii)" states.

The disclosed total of the ten percent group holds only the estimates of services that were performed (comment 19(e)(3)(ii)-5). The case records the fact `service_performed` for a charge. A charge with `service_performed` false leaves the disclosed total, and its actual amount stays in the actual total. When the fact is not recorded and the actual amount of the charge is 0, the evaluator tests both cases: the service was performed, and the service was not performed. A changed outcome gives `unable_to_determine`, and the evaluator reports `service_performed` as a missing fact. Probe P3: the charges are `pest` (ten percent, disclosed 500, actual 0) and `title` (ten percent, disclosed 1000, actual 1500). With `service_performed` false for `pest`, the disclosed total is 1000, the limit is 1100, the actual total is 1500 and the excess is 400 (`not_satisfied`). With the fact not recorded, the first case gives no excess and the second gives an excess of 400, so the result is `unable_to_determine`.

Lender credits are negative charges to the consumer (comment 19(e)(3)(i)-5). The case records the total of the lender credits that were disclosed, and the total that the consumer received (`lender_credits`). The total received is the credit that appears as "lender credits" plus the amounts that the creditor pays for a specific cost (comment 19(e)(3)(i)-6). A total received that is less than the disclosed total is an excess of the zero tolerance group. The size of the excess is the shortfall. A documented revision of 1026.19(e)(3)(iv) can replace the disclosed total (see `revision_documented`). When the case records no lender credit total, the evaluator does not test lender credits, and the message says so. Probe P4: the disclosed total is 750 and the total received is 500. The shortfall is 250, and the result is `not_satisfied` when no cure is recorded.

A charge of the category `no_tolerance_bona_fide` is in good faith only if the estimate was consistent with the best information reasonably available to the creditor at the time of disclosure (`estimate_best_information`), and, when the creditor or an affiliate receives the charge, only if it is bona fide (`bona_fide`): lawful and for a service that was actually performed (comment 19(e)(3)(iii)-4). The case records both facts. The evaluator does not test them. A required fact that is not recorded gives `unable_to_determine`, and the evaluator reports it as a missing fact. A fact that is recorded false is an excess of the charge, equal to the actual amount minus the disclosed amount when that is positive. Probe P9: one charge of this category (disclosed 100, actual 900) with no recorded facts gives `unable_to_determine` and not `satisfied`. With both facts true, it gives `satisfied`.

When the group facts of a charge are not recorded and the excess differs by group, the result gives the range of the excess, from the smaller to the larger value, and does not state the larger excess as a fact.

A charge that the case records as a recording fee, with the category `zero_tolerance`, is conflicting evidence: the group of a recording fee is the ten percent group. The evaluator reports the conflict as a missing fact, and the charge gives `unable_to_determine` and not a firm outcome.

The creditor may use a revised estimate. It does not have to use it (comment 19(e)(3)(iv)-1; 82 FR 37656 at 37682). The baseline of a charge is the amount that the evaluator compares with the actual amount. The baseline rules are these:

- A higher revised amount is the baseline only if the case records a reason of 1026.19(e)(3)(iv) and records that the revision is documented (`revision_documented`, defined in the section "Compliance result and classification"). A higher revised amount with no recorded reason, or with no recorded documentation, is not used. The disclosed amount stays the baseline.
- Zero tolerance: for a documented revision, the baseline is the larger of the disclosed amount and the revised amount. A revised amount below the disclosed amount does not lower the baseline. Mark: V.
- Exception after a rate lock: for the reason `interest_rate_dependent`, the revised amount replaces the disclosed amount, also when it is lower, and with or without `revision_documented` (comment 19(e)(3)(iv)(D)-1). The comment names the points and the lender credits. This specification applies the exception to each charge of that reason. Mark: more restrictive. The preamble of 82 FR 37656 has no exception, and the comment does not name other charges. The issue file records the question for counsel.
- Ten percent group: the evaluator compares totals, not single charges. The baseline total is the larger of two totals: the total of the disclosed amounts, and the total of the amounts with each revision that counts. A revision counts when it meets the rules above. For a changed circumstance that affects settlement charges, the revised amounts of ten percent charges count only if they increase the total of that group by more than 10 percent. The limit is the baseline total plus 10 percent.
- Lender credits: the baseline total is the smaller of the disclosed total and a documented revised total, because a lower credit is a worse result for the consumer. A rate lock total (reason `interest_rate_dependent`) replaces the disclosed total, also when it is higher or lower. The creditor may increase the lender credits (CFPB TRID FAQ, lender credits).
- A revised amount below the disclosed amount with no recorded reason: the evaluator tests both baselines, the disclosed amount and the revised amount. When the outcome changes, the result is `unable_to_determine`, and the evaluator reports `revision_reason` as a missing fact.

The result names each revised amount that was not used, and gives the reason: the amount is not documented, has no recorded reason, or is below the disclosed amount.

Probe P15: one zero tolerance charge with a disclosed amount of 1000, a documented revised amount of 800 (reason `consumer_requested`) and an actual amount of 900. The baseline is 1000, the result is `satisfied`, and the message names the revised amount of 800 as not used. With the reason `interest_rate_dependent`, the revised amount replaces the disclosed amount, the baseline is 800, and the result is `not_satisfied` with an excess of 100.

An excess is cured only if both of these are on or before the 60th day after consummation: a refund of at least the excess, and the delivery or mailing of corrected disclosures that show the refund.

Outcomes:

- `satisfied`: one charge or more is recorded and there is no excess; or the excess is cured.
- `not_satisfied`: there is an excess, and the refund is not recorded, is too small or is late, or the corrected disclosures are late.
- `unable_to_determine`: no charge is recorded; or the case does not record the facts of the group of a ten percent charge, and the zero tolerance test of that charge changes the result; or a recording fee has the category `zero_tolerance`; or the service of a ten percent charge with an actual amount of 0 is not recorded, and the result changes with it; or a charge of the category `no_tolerance_bona_fide` lacks a required fact; or a sufficient refund is on time and the delivery of the corrected disclosures is not recorded.

A refund date, or a delivery date of the corrected disclosures, after day 60 gives `not_satisfied`, and the compliance result is "Non-Compliant" (see "Compliance result and classification").

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(e)(3)(i)"
    quote: "An estimated closing cost disclosed pursuant to paragraph (e) of this section is in good faith if the charge paid by or imposed on the consumer does not exceed the amount originally disclosed under paragraph (e)(1)(i) of this section"
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(e)(3)(ii)(A)"
    quote: "The aggregate amount of charges for third-party services and recording fees paid by or imposed on the consumer does not exceed the aggregate amount of such charges disclosed under paragraph (e)(1)(i) of this section by more than 10 percent;"
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(e)(3)(ii)(B)"
    quote: "The charge for the third-party service is not paid to the creditor or an affiliate of the creditor; and"
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(e)(3)(ii)(C)"
    quote: "The creditor permits the consumer to shop for the third-party service, consistent with paragraph (e)(1)(vi) of this section."
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(e)(3)(iii)"
    quote: "An estimate of any of the charges specified in this paragraph (e)(3)(iii) is in good faith if it is consistent with the best information reasonably available to the creditor at the time it is disclosed"
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 19(e)(3)(i)-5"
    quote: "The actual total amount of lender credits, whether specific or non-specific, provided by the creditor that is less than the estimated"
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 19(e)(3)(i)-6"
    quote: "the total amount of lender credits, whether specific or non-specific, actually provided to the consumer is compared to the amount of the"
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 19(e)(3)(ii)-5"
    quote: "the aggregate amount of estimated charges must reflect charges for services that are actually performed."
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 19(e)(3)(iii)-1"
    quote: "must be consistent with the best information reasonably available to the creditor at the time the disclosures are provided."
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 19(e)(3)(iii)-4"
    quote: "to be bona fide, charges must be lawful and for services that are actually performed."
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(e)(3)(iv)"
    quote: "a creditor may use a revised estimate of a charge instead of the estimate of the charge originally disclosed under paragraph (e)(1)(i) of this section if the revision is due to any of the following reasons:"
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(e)(3)(iv)(A)"
    quote: "Changed circumstances cause the estimated charges to increase or, in the case of estimated charges identified in paragraph (e)(3)(ii) of this section, cause the aggregate amount of such charges to increase by more than 10 percent."
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 19(e)(3)(iv)-3"
    quote: "the creditor must be able to show compliance with § 1026.19(e) by documenting the original estimate of the cost at issue, explaining the reason for revision and how it affected settlement costs, showing that the corrected disclosure increased the estimate only to the extent that the reason for revision actually increased the cost, and showing that the timing requirements of § 1026.19(e)(4) were satisfied."
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 19(e)(3)(iv)-1"
    quote: "the creditor may use a revised estimate of a charge instead of the amount originally disclosed under § 1026.19(e)(1)(i) if the revision is due to one of the reasons set forth in § 1026.19(e)(3)(iv)(A) through (F)."
  - source: ecfr-12-cfr-1026-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1026, comment 19(e)(3)(iv)(D)-1"
    quote: "the actual points and lender credits are compared to the revised points and lender credits for the purpose of determining good faith under § 1026.19(e)(3)(i)."
  - source: fr-82-37656
    cite: "82 FR 37656 (2017-08-11), final rule, amendments to the integrated mortgage disclosures, at 37682"
    quote: "the creditor is not required to use the decreased estimate for purposes of determining good faith"
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(e)(4)(i)"
    quote: "the creditor shall provide a revised version of the disclosures required under paragraph (e)(1)(i) of this section or the disclosures required under paragraph (f)(1)(i) of this section (including any corrected disclosures provided under paragraph (f)(2)(i) or (ii) of this section) reflecting the revised estimate within three business days of receiving information sufficient to establish that one of the reasons for revision provided under paragraphs (e)(3)(iv)(A) through (F) of this section applies."
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(e)(4)(ii)"
    quote: "The consumer must receive any revised version of the disclosures required under paragraph (e)(1)(i) of this section not later than four business days prior to consummation."
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(f)(2)(v)"
    quote: "the creditor complies with paragraph (e)(1)(i) of this section if the creditor refunds the excess to the consumer no later than 60 days after consummation, and the creditor complies with paragraph (f)(1)(i) of this section if the creditor delivers or places in the mail corrected disclosures that reflect such refund no later than 60 days after consummation."
  - source: ecfr-12-cfr-1026-19-2026-10-07
    cite: "12 CFR 1026.19(e)(3)(ii)"
    quote: "(ii) Limited increases permitted for certain charges. An estimate of a charge for a third-party service or a recording fee is in good faith if:"
outcomes: [satisfied, not_satisfied, unable_to_determine]
```
