---
gist: "Read me when: you change the ECOA evaluator, its tests, its response templates or its prompt."
regime: ecoa
prefix: ECOA
title: Equal Credit Opportunity Act (Regulation B)
revision: 5
---

# Equal Credit Opportunity Act (Regulation B) - regime specification

## Scope

The evaluator reviews one credit application or one action on an existing account. It decides:

- whether the recorded action is adverse action;
- whether the creditor notified the applicant in time;
- whether the notice has the required form and content;
- whether a statement of reasons is specific;
- whether the notice went to the primary applicant;
- whether a marital-status inquiry, a spouse signature, and the use of age or public-assistance income stayed in the limits;
- whether the case records that race, color, religion, national origin or sex was considered in an aspect of the credit transaction (1002.6(b)(9)).

The facts come from the case. The evaluator does not read documents. A fact that is not recorded is never compliance.

The separate local `compliance_mcp.ecoa.current.review_counteroffer_policy` check applies the D03 synthetic lender policy from 2027-03-03. It requires distinct requested and reduced amounts, a written combined notice, reviewed specific reasons and review rights, decision-day dispatch, documented delivery and separate response and expiry evidence. It does not infer that a combined notice satisfies an independent adverse-action duty. The 2027 legal clock uses the dated continuity selection and remains independent of this lender policy. The original evaluator remains separate.

The pinned sources are 12 CFR 1002.2, 1002.5, 1002.6, 1002.7 and 1002.9 in `compliance_mcp/ecoa/pack/sources/`. Section 1002.14 and its official interpretations are resolved from the verified offline release. Supplement I to 12 CFR part 1002 is also a pinned source; its historical pack excerpt covers section 1002.9.

The day counts (30 and 90) and the small-volume limit (150) are in the quoted regulation text. The pack file `thresholds.yaml` repeats them. They are not institution policy requirements.

## Out of scope

- Whether unlawful discrimination occurred.
- Collection of monitoring information under 12 CFR 1002.13 (the VMI evaluator).
- Funds pricing, loan servicing and the general ledger.
- The other sections of part 1002, among them 1002.4(d), 1002.12 and Appendix A, except for the local section 1002.14 path below.
- Duties of the pinned sections that the evaluator does not decide today. The issue file `specs/regimes/issues/ecoa.md` lists them.

## Requirements

### ECOA-VALUATION-SCOPE

The local current valuation review applies to an application for credit secured by a first lien on a one-to-four-unit dwelling. Business purpose does not remove coverage. Unknown lien or dwelling evidence remains undetermined. The verified Foundation snapshot takes precedence when applicable; the continuity overlay provides the standing source for later dates. The historical ECOA entry point is unchanged.

`compliance_mcp.ecoa.current.evaluate_valuation_copies` takes local typed evidence, not the contract 1.0 wire shape. It requires the actual application or later first-lien determination as the event date, a review date, coverage facts, a date-by-date creditor-open notice calendar and a separately reviewed specific-day copy calendar with source IDs, and a complete inventory of valuation identities and versions. Notice evidence records sending, writing and the primary or sole recipient. Copy evidence records development, completion, actual delivery, recipient, delivery method, applicable electronic-consent evidence and a documented promptness review. A late clerical-only waiver names the exact valuation and revision, the prior delivered version and independent review of unchanged value, calculation and method. A scheduled closing result is provisional. If an actual notice, valuation, waiver, delivery or closing event is outside the selected source window, the affected result remains undetermined. Dates or consumer answers are never inferred.

When no actual receipt is recorded, a mailing record and a separately reviewed copy calendar can support the three-business-day delivery presumption in comment 14(a)(1)-4.i. A recorded actual receipt date governs. Missing mailing or calendar evidence remains undetermined. A mailing before completion needs evidence that the final version was supplied.

The numeric notice and non-closing periods must agree with the pinned rule. A conflicting released value stops the local review for reconciliation; it cannot lengthen a regulatory deadline. The separate policy tests do not change the legal or HPML clocks.

```yaml
basis: regulatory
mark: V
authority:
  - source: reg-b-1002-14
    cite: "12 CFR 1002.14(a)(1)"
    quote: "an application for credit that is to be secured by a first lien on a dwelling"
outcomes: [applies, does_not_apply, unable_to_determine]
```

### ECOA-VALUATION-NOTICE

Send the written valuation-right notice within three applicable business days after the application or a later determination that the loan is secured by a first lien on a dwelling. Use an independently evidenced calendar. An open deadline is not a completed notice. Missing date or calendar evidence is not compliance.

```yaml
basis: regulatory
mark: V
authority:
  - source: reg-b-1002-14
    cite: "12 CFR 1002.14(a)(2)"
    quote: "not later than the third business day after the creditor determines that the loan is to be secured by a first lien on a dwelling."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### ECOA-VALUATION-COPY

Review each required written valuation by its identity and version. Prompt delivery and the three-business-day pre-closing or pre-opening deadline are separate. A valid timing waiver does not waive the copy, electronic consent, or any independent HPML duty. A non-closing waiver has a separate 30-calendar-day outer deadline. No waiver makes an unwaived non-closing copy due later than the prompt standard. Distinguish an open deadline, absent evidence and a recorded late delivery. Where promptness or a clerical-only revision is not established, require review. The local path does not infer protected demographic values.

```yaml
basis: regulatory
mark: V
authority:
  - source: reg-b-1002-14
    cite: "12 CFR 1002.14(a)(1)"
    quote: "promptly upon completion, or three business days prior to consummation"
  - source: reg-b-1002-14-interpretations
    cite: "Official interpretations of 12 CFR 1002.14, comment 14(a)(1)-4.i"
    quote: "For purposes of this timing requirement, “provide” means “deliver.”"
outcomes: [satisfied, not_satisfied, unable_to_determine, review_required, does_not_apply]
```

### ECOA-ADVERSE-ACTION

Is the recorded action adverse action?

- `applies`: the application was denied, an existing account had adverse action, the application was closed as incomplete, or the applicant did not accept or use a counteroffer. A counteroffer with no recorded response is not accepted when the review date is more than 90 days after the counteroffer notice.
- `does_not_apply`: the credit was approved as requested, the applicant accepted or used the counteroffer, the applicant withdrew, the law prohibits the credit, or the creditor does not offer the credit type.
- `unable_to_determine`: a counteroffer has no recorded response, and the 90-day period has not ended or its dates are not recorded.

The 90 days of 1002.9(a)(1)(iv) are the last day on which the creditor can send the notice of adverse action. They are not a period in which the applicant must respond. The applicant can accept or use the credit offered at any time, and until then adverse action is not established.

Application closed as incomplete: the evaluator treats a closed incomplete application as adverse action. This is a refusal to grant credit as requested (1002.2(c)(1)(i)). Section 1002.9(a)(1)(ii) names "adverse action on an incomplete application" and gives the period for the notice. Comment 9(a)(1)-3 of Supplement I lets the creditor deny the application for incompleteness. A notice of incompleteness that conforms to 1002.9(c)(2) and is in time ends the duty to notify when the applicant does not respond. Counsel must confirm this reading. The regulation text does not define the closing as adverse action in so many words.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1002-9-2026-10-07
    cite: "12 CFR 1002.9(a)(1)(ii)"
    quote: "30 days after taking adverse action on an incomplete application, unless notice is provided in accordance with paragraph (c) of this section;"
  - source: ecfr-12-cfr-1002-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1002, comment 9(a)(1)-3"
    quote: "When an application is incomplete regarding information that the applicant can provide and the creditor lacks sufficient data for a credit decision, the creditor may deny the application giving as the reason for denial that the application is incomplete. The creditor has the option, alternatively, of providing a notice of incompleteness under § 1002.9(c)."
  - source: ecfr-12-cfr-1002-2-2026-10-07
    cite: "12 CFR 1002.2(c)(1)(i)"
    quote: "A refusal to grant credit in substantially the amount or on substantially the terms requested in an application unless the creditor makes a counteroffer (to grant credit in a different amount or on other terms) and the applicant uses or expressly accepts the credit offered;"
  - source: ecfr-12-cfr-1002-2-2026-10-07
    cite: "12 CFR 1002.2(c)(1)(ii)"
    quote: "A termination of an account or an unfavorable change in the terms of an account that does not affect all or substantially all of a class of the creditor's accounts; or"
  - source: ecfr-12-cfr-1002-2-2026-10-07
    cite: "12 CFR 1002.2(c)(2)(iv)"
    quote: "A refusal to extend credit because applicable law prohibits the creditor from extending the credit requested; or"
  - source: ecfr-12-cfr-1002-2-2026-10-07
    cite: "12 CFR 1002.2(c)(2)(v)"
    quote: "A refusal to extend credit because the creditor does not offer the type of credit or credit plan requested."
  - source: ecfr-12-cfr-1002-9-2026-10-07
    cite: "12 CFR 1002.9(a)(1)(iv)"
    quote: "90 days after notifying the applicant of a counteroffer if the applicant does not expressly accept or use the credit offered."
outcomes: [applies, does_not_apply, unable_to_determine]
```

### ECOA-NOTICE-TIMING

Did the creditor notify the applicant in time?

The period is 30 days. It starts on the date of the completed application for an approval, a counteroffer or a denial. It starts on the decision date for adverse action on an existing account. It starts on the date of receipt for an application closed as incomplete, and the action notice or the notice of incompleteness can meet it.

Application closed as incomplete: the evaluator tests each notice as a whole. A notice meets the rule only when it is in time and has its content. ECOA-NOTICE-CONTENT states the content of each notice. The outcome of timing is `satisfied` only when one notice is in time and has its content. A notice of incompleteness in time with each item of 1002.9(c)(2) gives `satisfied`, and a later notice is not tested. The evaluator never meets the period with one notice and the content with the other.

Application that never became complete: a completed application is one for which the creditor has received all the information that it regularly obtains and considers (1002.2(f)). For the decision type `closed_incomplete`, and for `denied` with no `application_complete_date`, the evaluator states two last days:

- The receipt last day is 30 days after `application_received_date` (1002.9(c)(1)). It holds when the fact `incomplete_matters_applicant_can_complete` is true.
- The decision last day is 30 days after the decision date (1002.9(a)(1)(ii)). It holds for an action notice.

Counteroffer: the notice of a counteroffer is a notification within 30 days after the completed application (1002.9(a)(1)(i)). The fact `counteroffer.notice_sent` states whether the creditor sent it. Recorded false uses the same not-sent outcomes as the notice of action taken: `not_satisfied` when the review date is after the last day, and `unable_to_determine` when the period is open or the review date is not recorded. Not recorded, with no `counteroffer.notice_date`, gives `unable_to_determine`. Probe P21: a counteroffer, `counteroffer.notice_sent` false, `application_complete_date` on day 0. A review date on day 20 gives `unable_to_determine`. A review date on day 40 gives `not_satisfied`.

A conforming notice is a notice that is in time and has its content (ECOA-NOTICE-CONTENT). The outcomes are:

- A conforming notice on or before the receipt last day gives `satisfied`. The fact is not necessary.
- An action notice after the decision last day gives `not_satisfied`. The fact is not necessary.
- A notice of incompleteness can meet the receipt last day only. After that day it does not meet the period.
- An action notice after the receipt last day and on or before the decision last day: fact true gives `not_satisfied`, fact false gives `satisfied`, and fact not recorded gives `unable_to_determine`. The reason names the missing fact `incomplete_matters_applicant_can_complete`.
- A decision date that is not recorded gives `unable_to_determine`. The reason names the decision date.
- No case gives `review_required` for the start date.

An oral request for information does not move the receipt last day (1002.9(c)(3)). If the applicant does not provide the information, the creditor sends a written notice within the same 30 days. No fact is necessary for an oral request. Probes:

- P4: `denied`, no `application_complete_date`, `application_received_date` on day 0, decision date on day 40, an action notice with all content on day 50. The notice is after the receipt last day (day 30) and before the decision last day (day 70). The fact true gives `not_satisfied`. The fact false gives `satisfied`. The fact not recorded gives `unable_to_determine`, with the missing fact `incomplete_matters_applicant_can_complete`.
- P4b: the same case with the action notice on day 20. The outcome is `satisfied` for the fact true, false and not recorded.
- P4c: the same case with the action notice on day 75. The outcome is `not_satisfied` for the fact true, false and not recorded.
- P24: `closed_incomplete`, an oral request on day 5, no answer, decision date on day 40, and a written action notice with all content on day 50. The oral request does not move the receipt last day, so the notice is after day 30. The fact true gives `not_satisfied`. The fact false gives `satisfied`. The fact not recorded gives `unable_to_determine`, with the missing fact `incomplete_matters_applicant_can_complete`.

The fact `incompleteness_notice.applicant_responded` states whether the applicant responded in the designated period. Recorded true: the notice of incompleteness is not sufficient, and an action notice is due (the release in 1002.9(c)(2) applies only when the applicant fails to respond). The action notice is then tested as a whole. Not recorded: the outcome is `unable_to_determine` only where the answer changes the outcome. This is the case where a notice of incompleteness is in time with all items and no action notice is in time with its content. The reason names the missing fact. Probes:

- P20: `closed_incomplete`, a written notice of incompleteness in time with all three items, a later action notice that lacks the ECOA notice, the agency name and the reasons or the right to them, and `applicant_responded` false. ECOA-NOTICE-TIMING is `satisfied`, and ECOA-NOTICE-CONTENT is `satisfied`. The later notice is not tested.
- P20b: the same case with `applicant_responded` true. The later action notice is tested as a whole. It lacks content, so ECOA-NOTICE-TIMING and ECOA-NOTICE-CONTENT are `not_satisfied`.
- P20c: the same case with `applicant_responded` not recorded. Both outcomes are `unable_to_determine`, with the missing fact `incompleteness_notice.applicant_responded`.
- P23: `closed_incomplete`, a notice of incompleteness in time that is not written and has no warning, and an action notice with all content sent after the period. No notice is in time and has its content. ECOA-NOTICE-TIMING and ECOA-NOTICE-CONTENT are `not_satisfied`.

Withdrawal of an approved application (1002.9(e)): the creditor can treat an approved application as withdrawn when the parties contemplated that the applicant would inquire about its status and the applicant did not inquire within 30 days after applying. The evaluator reads the date of applying as `application_received_date`. It uses two facts: `status_inquiry.contemplated` and `status_inquiry.applicant_inquired`. The rule for these facts applies only to the decision type `approved_as_requested` with no notice in time. No notice in time means that a notice was sent after the last day of the period, or that the case records that no notice was sent and the review date is after the last day.

- `does_not_apply`: the applicant expressly withdrew (comment 9-2 of Supplement I: the creditor need not comply with the notification requirements of 1002.9; 1002.9(e) is not the authority for this outcome), or the refusal is not adverse action because the law prohibits the credit or the creditor does not offer it (1002.2(c)(2)(iv) and (v)). Also: the decision type is `approved_as_requested`, there is no notice in time, `status_inquiry.contemplated` is true, `status_inquiry.applicant_inquired` is false, and the 30 days after `application_received_date` ended before the review date.
- `review_required`: the credit is business credit to a business with gross revenues of more than $1 million, and a notification is due. The period is a reasonable time. A reviewer judges it.
- `satisfied`: the notice date is on or before the last day of the period. This outcome does not use the facts of 1002.9(e).
- `not_satisfied`: the notice date is after the last day, or the case records that no notice was sent and the review date is after the last day.
- `unable_to_determine`: the start date or the notice date is not recorded. Also: the case records that no notice was sent and the period is open or the review date is not recorded. Also: the decision type is `approved_as_requested` with no notice in time, and one of the two facts of 1002.9(e) is not recorded while the other does not rule out the exception. The reason names the missing fact. The evaluator never gives `satisfied` for this case.

For `approved_as_requested` with no notice in time, the two facts of 1002.9(e) give these outcomes (probe P8):

| `status_inquiry.contemplated` | `status_inquiry.applicant_inquired` | Outcome |
| --- | --- | --- |
| true | false | `does_not_apply` |
| true | not recorded | `unable_to_determine`, missing fact `status_inquiry.applicant_inquired` |
| not recorded | false | `unable_to_determine`, missing fact `status_inquiry.contemplated` |
| not recorded | not recorded | `unable_to_determine`, both facts missing |
| false | any value | the usual outcome (`not_satisfied`) |
| any value | true | the usual outcome (`not_satisfied`) |

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1002-9-2026-10-07
    cite: "12 CFR 1002.9(a)(1)(i)"
    quote: "30 days after receiving a completed application concerning the creditor's approval of, counteroffer to, or adverse action on the application;"
  - source: ecfr-12-cfr-1002-9-2026-10-07
    cite: "12 CFR 1002.9(a)(1)(ii)"
    quote: "30 days after taking adverse action on an incomplete application, unless notice is provided in accordance with paragraph (c) of this section;"
  - source: ecfr-12-cfr-1002-9-2026-10-07
    cite: "12 CFR 1002.9(a)(1)(iii)"
    quote: "30 days after taking adverse action on an existing account; or"
  - source: ecfr-12-cfr-1002-9-2026-10-07
    cite: "12 CFR 1002.9(c)(1)"
    quote: "Within 30 days after receiving an application that is incomplete regarding matters that an applicant can complete, the creditor shall notify the applicant either:"
  - source: ecfr-12-cfr-1002-9-2026-10-07
    cite: "12 CFR 1002.9(a)(3)(ii)"
    quote: "With regard to a business that had gross revenues in excess of $1 million in its preceding fiscal year or an extension of trade credit, credit incident to a factoring agreement, or other similar types of business credit, a creditor shall:"
  - source: ecfr-12-cfr-1002-9-2026-10-07
    cite: "12 CFR 1002.9(a)(3)(ii)(A)"
    quote: "Notify the applicant, within a reasonable time, orally or in writing, of the action taken; and"
  - source: ecfr-12-cfr-1002-9-2026-10-07
    cite: "12 CFR 1002.9(e)"
    quote: "if the creditor approves the application and the applicant has not inquired within 30 days after applying, the creditor may treat the application as withdrawn and need not comply with paragraph (a)(1) of this section."
  - source: ecfr-12-cfr-1002-2-2026-10-07
    cite: "12 CFR 1002.2(f)"
    quote: "A completed application means an application in connection with which a creditor has received all the information that the creditor regularly obtains and considers in evaluating applications for the amount and type of credit requested"
  - source: ecfr-12-cfr-1002-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1002, comment 9(c)(3)-1"
    quote: "If an applicant fails to provide the information in response to an oral request, a creditor must send a written notice to the applicant within the 30-day period specified in §§ 1002.9(c)(1) and (2)."
  - source: ecfr-12-cfr-1002-supplement-i-2026-12-10
    cite: "Supplement I to 12 CFR part 1002, comment 9-2"
    quote: "When an applicant expressly withdraws a credit application, the creditor is not required to comply with the notification requirements under § 1002.9."
  - source: ecfr-12-cfr-1002-2-2026-10-07
    cite: "12 CFR 1002.2(c)(2)(iv)"
    quote: "A refusal to extend credit because applicable law prohibits the creditor from extending the credit requested; or"
  - source: ecfr-12-cfr-1002-2-2026-10-07
    cite: "12 CFR 1002.2(c)(2)(v)"
    quote: "A refusal to extend credit because the creditor does not offer the type of credit or credit plan requested."
outcomes: [satisfied, not_satisfied, unable_to_determine, review_required, does_not_apply]
```

### ECOA-NOTICE-TIMING-COUNTEROFFER

When the applicant did not accept or use a counteroffer, did the creditor send the adverse action notice within 90 days of the counteroffer notice?

- `satisfied`: the notice date is on or before the 90th day.
- `not_satisfied`: the notice date is after the 90th day, or the case records that no notice was sent and the review date is after the 90th day.
- `unable_to_determine`: the counteroffer notice date or the notice date is not recorded. Also: the case records that no notice was sent, and the 90 days are open or the review date is not recorded.

The 90 days of 1002.9(a)(1)(iv) are the last day on which the creditor can send the notice of adverse action. They are not a period in which the applicant must respond. The creditor has the full 90 days, and the missing notice is a failure only after the 90th day.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1002-9-2026-10-07
    cite: "12 CFR 1002.9(a)(1)(iv)"
    quote: "90 days after notifying the applicant of a counteroffer if the applicant does not expressly accept or use the credit offered."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ECOA-NOTICE-CONTENT

Does the notice have the required form and content?

The rule applies to adverse action. An adverse action notice must be in writing. It must state the action, the creditor's name and address, the ECOA notice, the agency's name and address, and either the specific reasons or the right to a statement of reasons. For an application closed as incomplete with no action notice, the rule tests the notice of incompleteness. That notice must be in writing, specify the information, designate a reasonable period and warn that no further consideration will be given. When the applicant does not respond in that period, the closing is still adverse action, and a notice of incompleteness in time with all the items is sufficient. The creditor has no further duty to notify, so the evaluator does not test a later notice. When the applicant responded (`incompleteness_notice.applicant_responded` true), the notice of incompleteness is not sufficient, and the action notice is tested as a whole. The outcome is `satisfied` only when one notice is in time and has its content (probes P20, P20b, P20c and P23 in ECOA-NOTICE-TIMING).

A creditor that received 150 applications or fewer in the preceding calendar year can notify orally. The rule then does not require writing. It still tests each content item. If the number of applications is not recorded, the rule requires writing.

- `does_not_apply`: the action is not established as adverse action.
- `review_required`: the credit is business credit to a business with gross revenues of more than $1 million. The text sets different content rules.
- `unable_to_determine` for business credit: `business_credit` is true and `business_revenue_over_1m` is not recorded. The reason names the missing fact. The evaluator never reads the revenue as "not over".
- `satisfied`: each required item is recorded as present.
- `not_satisfied`: one required item or more is recorded as absent, or the case records that no notice was sent and the review date is after the last day of the period of ECOA-NOTICE-TIMING. For a counteroffer that the applicant did not accept or use, the period is that of ECOA-NOTICE-TIMING-COUNTEROFFER. For an application closed as incomplete with neither notice sent, the period is the 30 days after receipt.
- `unable_to_determine`: no item is recorded as absent, and one item or more, or the notice itself, is not recorded. Also: the case records that no notice was sent, and the period is open or the review date is not recorded. A notice that is not sent is a failure only after its period ends.

Right to reasons disclosure (finding ECOA-F06): for `reasons_basis` `right_disclosure`, the notice has two items besides the existing five, each from 1002.9(a)(2)(ii). `notice.contents.right_disclosure_terms`: the disclosure names the 30-day and 60-day terms. `notice.contents.right_disclosure_contact`: the disclosure has the name, address and telephone number of the person or office. An item recorded false gives `not_satisfied`. An item not recorded, with no item false, gives `unable_to_determine`. The reason names the item. Oral reasons and their written confirmation stay out of this rule.

- P22: a denial, `reasons_basis` `right_disclosure`, all five content items true. With both new items true, ECOA-NOTICE-CONTENT is `satisfied`. With `right_disclosure_contact` false, it is `not_satisfied`. With `right_disclosure_terms` not recorded and `right_disclosure_contact` true, it is `unable_to_determine`.

Business credit with revenue of $1 million or less (1002.2(g) makes agricultural credit business credit): the rule applies 1002.9(a)(3)(i) and tests the notice with these changes. The case must have `business_credit` true and `business_revenue_over_1m` false.

- (A) The statement of the action taken can be oral or written. The notice needs no writing for this item. An oral statement of action is not a failure. The other content items stay.
- (B) The disclosure of the right to a statement of reasons can be given at application. `notice.right_disclosed_at_application` true, with the terms item, the contact item and the ECOA notice item true, meets the reasons item. It need not be in the notice of adverse action.
- (C) For an application made entirely by telephone (`application_by_telephone_only` true), an oral statement of the action taken and of the right to a statement of reasons meets the rule. The evaluator then tests only these two items.
- P5: a denial, business credit, `business_revenue_over_1m` false, the statement of action oral (`notice.written` false), all other content items true. ECOA-NOTICE-CONTENT is `satisfied`.
- P5b: the same case with `business_revenue_over_1m` not recorded. ECOA-NOTICE-CONTENT is `unable_to_determine`, with the missing fact `business_revenue_over_1m`.

Trade credit, factoring and similar business credit are not tested here. The issue file holds them.

Probes of a notice that is not sent (finding ECOA-F01). Each has `notice.sent` false:

- P1: a denial, review date on day 9 of 30. ECOA-NOTICE-CONTENT is `unable_to_determine`.
- P1b: the same denial with no review date. ECOA-NOTICE-CONTENT is `unable_to_determine`.
- P1c: a closed incomplete application, neither notice sent, review date on day 5 of 30 after receipt. ECOA-NOTICE-CONTENT is `unable_to_determine`. With a review date after day 30, it is `not_satisfied`.
- P1d: a counteroffer that is not accepted, review date on day 10 of 90. ECOA-NOTICE-CONTENT is `unable_to_determine`. With a review date after day 90, it is `not_satisfied`.
- P8: an approval with no notice. ECOA-NOTICE-CONTENT is `does_not_apply`, because an approval is not adverse action. The outcome of ECOA-NOTICE-TIMING for each value of the two facts of 1002.9(e) is in the table of that requirement.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1002-9-2026-10-07
    cite: "12 CFR 1002.9(a)(2)"
    quote: "A notification given to an applicant when adverse action is taken shall be in writing and shall contain a statement of the action taken; the name and address of the creditor; a statement of the provisions of section 701(a) of the Act; the name and address of the Federal agency that administers compliance with respect to the creditor; and either:"
  - source: ecfr-12-cfr-1002-9-2026-10-07
    cite: "12 CFR 1002.9(a)(2)(ii)"
    quote: "A disclosure of the applicant's right to a statement of specific reasons within 30 days, if the statement is requested within 60 days of the creditor's notification. The disclosure shall include the name, address, and telephone number of the person or office from which the statement of reasons can be obtained."
  - source: ecfr-12-cfr-1002-9-2026-10-07
    cite: "12 CFR 1002.9(b)(1)"
    quote: "To satisfy the disclosure requirements of paragraph (a)(2) of this section regarding section 701(a) of the Act, the creditor shall provide a notice that is substantially similar to the following:"
  - source: ecfr-12-cfr-1002-9-2026-10-07
    cite: "12 CFR 1002.9(c)(2)"
    quote: "If additional information is needed from an applicant, the creditor shall send a written notice to the applicant specifying the information needed, designating a reasonable period of time for the applicant to provide the information, and informing the applicant that failure to provide the information requested will result in no further consideration being given to the application. The creditor shall have no further obligation under this section if the applicant fails to respond within the designated time period."
  - source: ecfr-12-cfr-1002-9-2026-10-07
    cite: "12 CFR 1002.9(d)"
    quote: "In the case of a creditor that did not receive more than 150 applications during the preceding calendar year, the requirements of this section (including statements of specific reasons) are satisfied by oral notifications."
  - source: ecfr-12-cfr-1002-9-2026-10-07
    cite: "12 CFR 1002.9(a)(3)(ii)"
    quote: "With regard to a business that had gross revenues in excess of $1 million in its preceding fiscal year or an extension of trade credit, credit incident to a factoring agreement, or other similar types of business credit, a creditor shall:"
  - source: ecfr-12-cfr-1002-9-2026-10-07
    cite: "12 CFR 1002.9(c)(1)"
    quote: "Within 30 days after receiving an application that is incomplete regarding matters that an applicant can complete, the creditor shall notify the applicant either:"
  - source: ecfr-12-cfr-1002-9-2026-10-07
    cite: "12 CFR 1002.9(a)(3)(i)"
    quote: "With regard to a business that had gross revenues of $1 million or less in its preceding fiscal year (other than an extension of trade credit, credit incident to a factoring agreement, or other similar types of business credit), a creditor shall comply with paragraphs (a)(1) and (2) of this section, except that:"
  - source: ecfr-12-cfr-1002-9-2026-10-07
    cite: "12 CFR 1002.9(a)(3)(i)(A)"
    quote: "The statement of the action taken may be given orally or in writing, when adverse action is taken;"
  - source: ecfr-12-cfr-1002-9-2026-10-07
    cite: "12 CFR 1002.9(a)(3)(i)(B)"
    quote: "Disclosure of an applicant's right to a statement of reasons may be given at the time of application, instead of when adverse action is taken, provided the disclosure contains the information required by paragraph (a)(2)(ii) of this section and the ECOA notice specified in paragraph (b)(1) of this section;"
  - source: ecfr-12-cfr-1002-9-2026-10-07
    cite: "12 CFR 1002.9(a)(3)(i)(C)"
    quote: "For an application made entirely by telephone, a creditor satisfies the requirements of paragraph (a)(3)(i) of this section by an oral statement of the action taken and of the applicant's right to a statement of reasons for adverse action."
  - source: ecfr-12-cfr-1002-2-2026-10-07
    cite: "12 CFR 1002.2(g)"
    quote: "Business credit refers to extensions of credit primarily for business or commercial (including agricultural) purposes, but excluding extensions of credit of the types described in § 1002.3(a)-(d)."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply, review_required]
```

### ECOA-REASONS-SPECIFIC

When the creditor gives a statement of reasons for adverse action, is it specific, and does it give the principal reasons?

The rule applies to an adverse action notice that was sent, also an oral notification of a small-volume creditor. It does not apply to a notice that discloses only the right to a statement of reasons. It does not apply to business credit to a business with gross revenues of more than $1 million, which ECOA-NOTICE-CONTENT sends to a reviewer.

- `satisfied`: the reasons are recorded as specific.
- `not_satisfied`: the reasons are recorded as not specific. Reasons that cite only internal standards, internal policies or a failed credit score are not specific.
- `unable_to_determine`: it is not recorded whether the reasons are specific, or whether the notice gave reasons or only the right to them.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1002-9-2026-10-07
    cite: "12 CFR 1002.9(a)(2)(i)"
    quote: "A statement of specific reasons for the action taken; or"
  - source: ecfr-12-cfr-1002-9-2026-10-07
    cite: "12 CFR 1002.9(b)(2)"
    quote: "The statement of reasons for adverse action required by paragraph (a)(2)(i) of this section must be specific and indicate the principal reason(s) for the adverse action. Statements that the adverse action was based on the creditor's internal standards or policies or that the applicant, joint applicant, or similar party failed to achieve a qualifying score on the creditor's credit scoring system are insufficient."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ECOA-NOTICE-RECIPIENT

When an application has more than one applicant and a notification of action taken was sent, did it go to the primary applicant?

The case has no fact for whether a primary applicant is readily apparent. The rule assumes that one is. A reviewer must confirm this assumption.

- `satisfied`: the notice went to the primary applicant.
- `not_satisfied`: the notice went to another person.
- `unable_to_determine`: the recipient is not recorded. Also: a notification was sent and `joint_application` is not recorded. The reason names the missing fact `joint_application`. The evaluator never reads an unrecorded `joint_application` as one applicant.

Probe P19: a denial with a notice sent and `joint_application` not recorded. ECOA-NOTICE-RECIPIENT is `unable_to_determine`, with the missing fact `joint_application`.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1002-9-2026-10-07
    cite: "12 CFR 1002.9(f)"
    quote: "When an application involves more than one applicant, notification need only be given to one of them but must be given to the primary applicant where one is readily apparent."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ECOA-MARITAL-INQUIRY

Was an inquiry about marital status in the permitted limits?

A creditor must not ask about marital status for individual unsecured credit, unless the applicant lives in a community property state or relies on property there. A permitted inquiry must use only the terms married, unmarried and separated. Asked means asked in the credit decision process. For individual unsecured credit, the fact `marital_status_inquiry.community_property` decides if the inquiry is permitted. The rule never reads a community property fact that is not recorded as "no".

The test of the three terms applies to each permitted inquiry, also for individual unsecured credit in a community property state. The text of 1002.5(d)(1) states the three terms only for other credit. This case rests on the definition of marital status in 1002.2(u), which holds for the whole part. It is the more restrictive reading (question 5 of the plan `regaudit-ecoa`), and counsel must confirm it.

- `does_not_apply`: the case records that marital status was not asked.
- `satisfied`: the inquiry is permitted for the credit type, and the case records that it used only the permitted terms.
- `not_satisfied`: the inquiry was not permitted (for individual unsecured credit, `community_property` is recorded false), or it used other terms.
- `unable_to_determine`: it is not recorded whether marital status was asked, the credit type, the terms, or (for individual unsecured credit) `community_property`. The missing fact is `marital_status_inquiry.community_property` in the last case.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1002-5-2026-10-07
    cite: "12 CFR 1002.5(d)(1)"
    quote: "If an applicant applies for individual unsecured credit, a creditor shall not inquire about the applicant's marital status unless the applicant resides in a community property state or is relying on property located in such a state as a basis for repayment of the credit requested. If an application is for other than individual unsecured credit, a creditor may inquire about the applicant's marital status, but shall use only the terms married, unmarried, and separated."
  - source: ecfr-12-cfr-1002-2-2026-10-07
    cite: "12 CFR 1002.2(u)"
    quote: "Marital status means the state of being unmarried, married, or separated, as defined by applicable state law."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### ECOA-SPOUSE-SIGNATURE

Was a required signature of a spouse or other person permitted?

A creditor must not require the signature of a person who is not a joint applicant when the applicant qualifies alone. A joint applicant is an applicant under 1002.2(e). A joint financial statement or other evidence of jointly held assets is not an application for joint credit, so `joint_applicant` true is enough only with the fact `spouse_signature.joint_intent_evidenced` true. That fact means that joint intent is shown other than by a joint financial statement. For secured credit, a creditor can require a signature on an instrument that state law makes necessary to reach the property offered as security (1002.7(d)(4)). A creditor can request an additional party, but must not require that the spouse be that party (1002.7(d)(5)).

- `does_not_apply`: the case records that no such signature was required, or that all three facts hold: the flag `signature_required_by_state_law_to_reach_collateral` is true, `spouse_signature.credit_secured` is true, and `spouse_signature.signed_only_instrument_to_reach_collateral` is true.
- `not_satisfied`: the applicant qualified alone, and the signer is not a joint applicant; or `joint_applicant` is true and `joint_intent_evidenced` is recorded false; or the applicant did not qualify alone, the signer is not a joint applicant, and `spouse_signature.spouse_required_as_additional_party` is recorded true.
- `satisfied`: the applicant qualified alone, `joint_applicant` is true and `joint_intent_evidenced` is recorded true; or the applicant did not qualify alone and either the signer is a joint applicant with `joint_intent_evidenced` recorded true, or `spouse_required_as_additional_party` is recorded false.
- `unable_to_determine`: it is not recorded whether a signature was required, whether the applicant qualified alone, or whether the signer is a joint applicant. Also: `joint_applicant` is true and `joint_intent_evidenced` is not recorded; the flag is true and `credit_secured` or `signed_only_instrument_to_reach_collateral` is not recorded; the applicant did not qualify alone, the signer is not a joint applicant, and `spouse_required_as_additional_party` is not recorded.

A fact recorded false in the exception removes the exception, and the other tests decide. The unsecured cases of 1002.7(d)(2) and (3) are not tested.

| Fact | Recorded true | Recorded false | Not recorded |
| --- | --- | --- | --- |
| `spouse_signature.joint_intent_evidenced` | joint status holds | `not_satisfied` | `unable_to_determine` |
| `spouse_signature.credit_secured` | exception can apply | no exception | `unable_to_determine` when the flag is true |
| `spouse_signature.signed_only_instrument_to_reach_collateral` | exception can apply | no exception | `unable_to_determine` when the flag is true |
| `spouse_signature.spouse_required_as_additional_party` | `not_satisfied` | `satisfied` | `unable_to_determine` |

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1002-7-2026-10-07
    cite: "12 CFR 1002.7(d)(1)"
    quote: "Except as provided in this paragraph, a creditor shall not require the signature of an applicant's spouse or other person, other than a joint applicant, on any credit instrument if the applicant qualifies under the creditor's standards of creditworthiness for the amount and terms of the credit requested. A creditor shall not deem the submission of a joint financial statement or other evidence of jointly held assets as an application for joint credit."
  - source: ecfr-12-cfr-1002-7-2026-10-07
    cite: "12 CFR 1002.7(d)(4)"
    quote: "If an applicant requests secured credit, a creditor may require the signature of the applicant's spouse or other person on any instrument necessary, or reasonably believed by the creditor to be necessary, under applicable state law to make the property being offered as security available to satisfy the debt in the event of default"
  - source: ecfr-12-cfr-1002-7-2026-10-07
    cite: "12 CFR 1002.7(d)(5)"
    quote: "The applicant's spouse may serve as an additional party, but the creditor shall not require that the spouse be the additional party."
  - source: ecfr-12-cfr-1002-2-2026-10-07
    cite: "12 CFR 1002.2(e)"
    quote: "Applicant means any person who requests or who has received an extension of credit from a creditor, and includes any person who is or may become contractually liable regarding an extension of credit."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### ECOA-AGE-PUBLIC-ASSISTANCE

Were age and public-assistance income used only as the regulation permits?

Age can be a predictive variable in a qualified credit scoring system if an elderly applicant gets no negative factor or value. A judgmental system can use age or public-assistance income only to determine a pertinent element of creditworthiness. Each system can use the age of an elderly applicant to favor that applicant. A creditor can also use age to decide whether the applicant has the capacity to enter into a binding contract (the use `capacity_to_contract`), because the prohibition holds only where the applicant has that capacity (proviso of 1002.6(b)(2)(i)). Elderly means age 62 or older (1002.2(o)). The use `credit_scoring_non_negative` asserts that the system is an empirically derived, demonstrably and statistically sound credit scoring system under 1002.2(p)(1). The case does not prove it, and counsel must confirm that the evaluator accepts the assertion.

- `satisfied`: both uses are recorded, and each is a permitted use or no use.
- `not_satisfied`: one recorded use is not permitted.
- `unable_to_determine`: no recorded use is outside the limits, and one use or both are not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1002-6-2026-10-07
    cite: "12 CFR 1002.6(b)(2)(i)"
    quote: "Except as permitted in this paragraph, a creditor shall not take into account an applicant's age (provided that the applicant has the capacity to enter into a binding contract) or whether an applicant's income derives from any public assistance program."
  - source: ecfr-12-cfr-1002-6-2026-10-07
    cite: "12 CFR 1002.6(b)(2)(ii)"
    quote: "In an empirically derived, demonstrably and statistically sound, credit scoring system, a creditor may use an applicant's age as a predictive variable, provided that the age of an elderly applicant is not assigned a negative factor or value."
  - source: ecfr-12-cfr-1002-6-2026-10-07
    cite: "12 CFR 1002.6(b)(2)(iii)"
    quote: "In a judgmental system of evaluating creditworthiness, a creditor may consider an applicant's age or whether an applicant's income derives from any public assistance program only for the purpose of determining a pertinent element of creditworthiness."
  - source: ecfr-12-cfr-1002-6-2026-10-07
    cite: "12 CFR 1002.6(b)(2)(iv)"
    quote: "In any system of evaluating creditworthiness, a creditor may consider the age of an elderly applicant when such age is used to favor the elderly applicant in extending credit."
  - source: ecfr-12-cfr-1002-2-2026-10-07
    cite: "12 CFR 1002.2(o)"
    quote: "Elderly means age 62 or older."
  - source: ecfr-12-cfr-1002-2-2026-10-07
    cite: "12 CFR 1002.2(p)(1)"
    quote: "A credit scoring system is a system that evaluates an applicant's creditworthiness mechanically, based on key attributes of the applicant and aspects of the transaction, and that determines, alone or in conjunction with an evaluation of additional information about the applicant, whether an applicant is deemed creditworthy."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ECOA-PROHIBITED-BASIS-USE

Did the creditor consider race, color, religion, national origin or sex in an aspect of the credit transaction?

The rule reads recorded facts only. Whether unlawful discrimination occurred is out of scope. VMI-USE is the institution policy control. This requirement is the duty of the regulation (1002.6(b)(9)). Section 1002.6(b)(1) and (3) to (8) stay deferred (see the issue file).

Two facts decide the outcome:

- `prohibited_basis_use.considered` records that race, color, religion, national origin or sex, or a decision not to provide that information, was considered in an aspect of the credit transaction.
- `prohibited_basis_use.permitted_by_law` records that a law permits or requires the use.

The official interpretation has no comment on paragraph 6(b)(9), so the words of the paragraph decide.

- `satisfied`: `considered` is recorded false.
- `not_satisfied`: `considered` is recorded true, and `permitted_by_law` is not recorded true (recorded false or not recorded).
- `review_required`: `considered` is recorded true and `permitted_by_law` is recorded true. A reviewer confirms the law. Counsel must confirm that a use that a law permits is not a pass.
- `unable_to_determine`: `considered` is not recorded. The reason names the missing fact `prohibited_basis_use.considered`.

| `considered` | `permitted_by_law` | Outcome |
| --- | --- | --- |
| false | any value | `satisfied` |
| true | true | `review_required` |
| true | false | `not_satisfied` |
| true | not recorded | `not_satisfied` |
| not recorded | any value | `unable_to_determine` |

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1002-6-2026-10-07
    cite: "12 CFR 1002.6(b)(9)"
    quote: "Except as otherwise permitted or required by law, a creditor shall not consider race, color, religion, national origin, or sex (or an applicant's or other person's decision not to provide the information) in any aspect of a credit transaction."
outcomes: [satisfied, not_satisfied, unable_to_determine, review_required]
```

## Classification and result

The record has three values that the requirements do not state: `final_classification`, `determination_status` and `compliance_result`. Code sets them from the decision type and the outcomes of the rules. The model never sets them.

### Classification

`final_classification` comes from the decision type and from ECOA-ADVERSE-ACTION:

| Decision type | ECOA-ADVERSE-ACTION | `final_classification` |
| --- | --- | --- |
| `approved_as_requested`, `not_adverse_law_prohibits`, `not_adverse_product_not_offered` | `does_not_apply` | No Adverse Action |
| `denied`, `existing_account_adverse` | `applies` | Adverse Action Notice Required |
| `counteroffer` | `applies` | Adverse Action Notice Required |
| `counteroffer` | `does_not_apply` | Counteroffer |
| `counteroffer` | `unable_to_determine` | Counteroffer |
| `withdrawn_by_applicant` | `does_not_apply` | Withdrawal |
| `closed_incomplete` | `applies` | Incomplete Application Procedure |

A counteroffer that the applicant did not accept or use is adverse action (1002.2(c)(1)(i)), so it is not classified "Counteroffer". An open counteroffer stays "Counteroffer", and the status shows that the result is open. The value "Unable To Determine" of `final_classification` is not used, because the decision type always names a class.

Probe P3: a counteroffer that the applicant declined, with the notice in time. ECOA-ADVERSE-ACTION is `applies`. The classification is Adverse Action Notice Required, the status is Determined and the result is Compliant.

Probe P17: a counteroffer with no response, review date on day 85. ECOA-ADVERSE-ACTION is `unable_to_determine`. The classification is Counteroffer and the status is Unable To Determine.

### Determination status

- Unable To Determine: ECOA-ADVERSE-ACTION is `unable_to_determine`. Also: no rule is `not_satisfied`, and one rule or more is `unable_to_determine`.
- Review Required: no rule is `not_satisfied` or `unable_to_determine`, and one rule or more is `review_required`.
- Determined: in each other case. A recorded failure with a known duty is determined.

### Compliance result

- Non-Compliant: a rule is `not_satisfied`, and the record shows that the duty exists. ECOA-ADVERSE-ACTION decides if the duty of a notice rule exists. The notice rules are ECOA-NOTICE-TIMING, ECOA-NOTICE-TIMING-COUNTEROFFER, ECOA-NOTICE-CONTENT, ECOA-REASONS-SPECIFIC and ECOA-NOTICE-RECIPIENT.
- Potential Issue: no rule gives Non-Compliant, and one rule or more is `unable_to_determine` or `review_required`. Also, by suite convention S-1: each `not_satisfied` rule is a notice rule, and ECOA-ADVERSE-ACTION is `unable_to_determine`. The status is then Unable To Determine, not Determined.
- Compliant: each rule is `satisfied` or `does_not_apply`.
- Not Applicable and Unable To Determine are values of the schema that this evaluator does not set.

Suite convention S-3 does not apply. Each requirement has the basis `regulatory` and the mark V. The pack has no requirement with the mark P or S.
