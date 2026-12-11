---
gist: "Read me when: you change the ECOA evaluator, its tests, its response templates or its prompt."
regime: ecoa
prefix: ECOA
title: Equal Credit Opportunity Act (Regulation B)
revision: 3
---

# Equal Credit Opportunity Act (Regulation B) - regime specification

## Scope

The evaluator reviews one credit application or one action on an existing account. It decides:

- whether the recorded action is adverse action;
- whether the creditor notified the applicant in time;
- whether the notice has the required form and content;
- whether a statement of reasons is specific;
- whether the notice went to the primary applicant;
- whether a marital-status inquiry, a spouse signature, and the use of age or public-assistance income stayed in the limits.

The facts come from the case. The evaluator does not read documents. A fact that is not recorded is never compliance.

The pinned sources are 12 CFR 1002.2, 1002.5, 1002.6, 1002.7 and 1002.9 in `compliance_mcp/ecoa/pack/sources/`.

The day counts (30 and 90) and the small-volume limit (150) are in the quoted regulation text. The pack file `thresholds.yaml` repeats them. They are not institution policy requirements.

## Out of scope

- Whether unlawful discrimination occurred.
- Collection of monitoring information under 12 CFR 1002.13 (the VMI evaluator).
- Funds pricing, loan servicing and the general ledger.
- Appendix A, the commentary and the other sections of part 1002. The pack does not pin them.
- Duties of the pinned sections that the evaluator does not decide today. The issue file `specs/regimes/issues/ecoa.md` lists them.

## Requirements

### ECOA-ADVERSE-ACTION

Is the recorded action adverse action?

- `applies`: the application was denied, an existing account had adverse action, the application was closed as incomplete, or the applicant did not accept or use a counteroffer. A counteroffer with no recorded response is not accepted when the review date is more than 90 days after the counteroffer notice.
- `does_not_apply`: the credit was approved as requested, the applicant accepted or used the counteroffer, the applicant withdrew, the law prohibits the credit, or the creditor does not offer the credit type.
- `unable_to_determine`: a counteroffer has no recorded response, and the 90-day period has not ended or its dates are not recorded.

```yaml
basis: regulatory
mark: V
authority:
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
  - source: ecfr-12-cfr-1002-2-2026-10-07
    cite: "12 CFR 1002.2(c)"
    quote: "(c) Adverse action. (1) The term means:"
outcomes: [applies, does_not_apply, unable_to_determine]
```

### ECOA-NOTICE-TIMING

Did the creditor notify the applicant in time?

The period is 30 days. It starts on the date of the completed application for an approval, a counteroffer or a denial. It starts on the decision date for adverse action on an existing account. It starts on the date of receipt for an application closed as incomplete, and the action notice or the notice of incompleteness can meet it.

- `does_not_apply`: the applicant withdrew, or the refusal is not adverse action because the law prohibits the credit or the creditor does not offer it.
- `review_required`: the credit is business credit to a business with gross revenues of more than $1 million, and a notification is due. The period is a reasonable time. A reviewer judges it.
- `satisfied`: the notice date is on or before the last day of the period.
- `not_satisfied`: the notice date is after the last day, or the case records that no notice was sent and the review date is after the last day.
- `unable_to_determine`: the start date or the notice date is not recorded.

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
outcomes: [satisfied, not_satisfied, unable_to_determine, review_required, does_not_apply]
```

### ECOA-NOTICE-TIMING-COUNTEROFFER

When the applicant did not accept or use a counteroffer, did the creditor send the adverse action notice within 90 days of the counteroffer notice?

- `satisfied`: the notice date is on or before the 90th day.
- `not_satisfied`: the notice date is after the 90th day, or the case records that no notice was sent and the review date is after the 90th day.
- `unable_to_determine`: the counteroffer notice date or the notice date is not recorded.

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

The rule applies to adverse action. An adverse action notice must be in writing. It must state the action, the creditor's name and address, the ECOA notice, the agency's name and address, and either the specific reasons or the right to a statement of reasons. For an application closed as incomplete with no action notice, the rule tests the notice of incompleteness. That notice must be in writing, specify the information, designate a reasonable period and warn that no further consideration will be given. When the applicant does not respond in that period, the closing is still adverse action, and a notice of incompleteness with all the items is sufficient. The creditor has no further duty to notify, so the evaluator does not ask for a second notice.

A creditor that received 150 applications or fewer in the preceding calendar year can notify orally. The rule then does not require writing. It still tests each content item. If the number of applications is not recorded, the rule requires writing.

- `does_not_apply`: the action is not established as adverse action.
- `review_required`: the credit is business credit to a business with gross revenues of more than $1 million. The text sets different content rules.
- `satisfied`: each required item is recorded as present.
- `not_satisfied`: one required item or more is recorded as absent, or the case records that no notice was sent.
- `unable_to_determine`: no item is recorded as absent, and one item or more, or the notice itself, is not recorded.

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
    cite: "12 CFR 1002.9(a)(1)"
    quote: "(a) Notification of action taken, ECOA notice, and statement of specific reasons —(1) When notification is required. A creditor shall notify an applicant of action taken within:"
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
    cite: "12 CFR 1002.9(b)(2)"
    quote: "The statement of reasons for adverse action required by paragraph (a)(2)(i) of this section must be specific and indicate the principal reason(s) for the adverse action. Statements that the adverse action was based on the creditor's internal standards or policies or that the applicant, joint applicant, or similar party failed to achieve a qualifying score on the creditor's credit scoring system are insufficient."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ECOA-NOTICE-RECIPIENT

When an application has more than one applicant and a notification of action taken was sent, did it go to the primary applicant?

The case has no fact for whether a primary applicant is readily apparent. The rule assumes that one is.

- `satisfied`: the notice went to the primary applicant.
- `not_satisfied`: the notice went to another person.
- `unable_to_determine`: the recipient is not recorded.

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

A creditor must not ask about marital status for individual unsecured credit, unless the applicant lives in a community property state or relies on property there. A permitted inquiry must use only the terms married, unmarried and separated. If community property is not recorded for individual unsecured credit, the rule reads it as no.

- `does_not_apply`: the case records that marital status was not asked.
- `satisfied`: the inquiry is permitted for the credit type, and the case records that it used only the permitted terms.
- `not_satisfied`: the inquiry was not permitted, or it used other terms.
- `unable_to_determine`: it is not recorded whether marital status was asked, the credit type, or the terms.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1002-5-2026-10-07
    cite: "12 CFR 1002.5(d)(1)"
    quote: "If an applicant applies for individual unsecured credit, a creditor shall not inquire about the applicant's marital status unless the applicant resides in a community property state or is relying on property located in such a state as a basis for repayment of the credit requested."
  - source: ecfr-12-cfr-1002-5-2026-10-07
    cite: "12 CFR 1002.5(d)(1)"
    quote: "If an application is for other than individual unsecured credit, a creditor may inquire about the applicant's marital status, but shall use only the terms married, unmarried, and separated."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### ECOA-SPOUSE-SIGNATURE

Was a required signature of a spouse or other person permitted?

A creditor must not require the signature of a person who is not a joint applicant when the applicant qualifies alone. For secured credit, a creditor can require a signature that state law makes necessary to reach the property offered as security.

- `does_not_apply`: the case records that no such signature was required, or that the signature was required by state law to reach the collateral.
- `not_satisfied`: the applicant qualified alone, and the signer is not a joint applicant.
- `satisfied`: the applicant did not qualify alone, or the signer is a joint applicant.
- `unable_to_determine`: it is not recorded whether a signature was required, whether the applicant qualified alone, or whether the signer is a joint applicant.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1002-7-2026-10-07
    cite: "12 CFR 1002.7(d)(1)"
    quote: "Except as provided in this paragraph, a creditor shall not require the signature of an applicant's spouse or other person, other than a joint applicant, on any credit instrument if the applicant qualifies under the creditor's standards of creditworthiness for the amount and terms of the credit requested."
  - source: ecfr-12-cfr-1002-7-2026-10-07
    cite: "12 CFR 1002.7(d)(4)"
    quote: "If an applicant requests secured credit, a creditor may require the signature of the applicant's spouse or other person on any instrument necessary, or reasonably believed by the creditor to be necessary, under applicable state law to make the property being offered as security available to satisfy the debt in the event of default"
  - source: ecfr-12-cfr-1002-7-2026-10-07
    cite: "12 CFR 1002.7(d)"
    quote: "(d) Signature of spouse or other person —(1) Rule for qualified applicant. Except as provided in this paragraph, a creditor shall not require the signature of an applicant's spouse or other person, other than a joint applicant, on any credit instrument if the applicant qualifies under the creditor's standards of creditworthiness for the amount and terms of the credit requested. A creditor shall not deem the submission of a joint financial statement or other evidence of jointly held assets as an application for joint credit."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### ECOA-AGE-PUBLIC-ASSISTANCE

Were age and public-assistance income used only as the regulation permits?

Age can be a predictive variable in a qualified credit scoring system if an elderly applicant gets no negative factor or value. A judgmental system can use age or public-assistance income only to determine a pertinent element of creditworthiness. Each system can use the age of an elderly applicant to favor that applicant.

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
  - source: ecfr-12-cfr-1002-6-2026-10-07
    cite: "12 CFR 1002.6(b)(2)"
    quote: "(2) Age, receipt of public assistance. (i) Except as permitted in this paragraph, a creditor shall not take into account an applicant's age (provided that the applicant has the capacity to enter into a binding contract) or whether an applicant's income derives from any public assistance program."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```
