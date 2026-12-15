---
gist: "Read me when: you change the FCRA evaluator, its tests, its response templates or its prompt."
regime: fcra
prefix: FCRA
title: "Fair Credit Reporting Act: adverse action and risk-based pricing notices"
revision: 5
---

# Fair Credit Reporting Act: adverse action and risk-based pricing notices - regime specification

## Current per-person evidence

For each person, record report access and its documented purpose separately
from score use. An inquiry, adverse action and risk-based pricing are distinct
events. D18 selects the documented residential score route only where its
qualification is recorded; otherwise use the supported ordinary route. A
score in a report does not prove that a decision used it. Record the recipient,
document version, actual written notice and receipt separately for each
consumer. Missing facts hold the lender review. The verified release archives
the 2024 U.S. Code edition of 15 U.S.C. 1681b. Its legal effective date is
unknown. A recorded purpose alone is not a legal permissible-purpose
determination. The 2027 lender policy does not extend the source to 2027.

## Scope

The evaluator reviews one loan file at origination. It decides:

- whether the adverse action duties of 15 U.S.C. 1681m apply, and whether the loan file shows that the lender met them;
- whether a consumer is due a notice because of information from a third party or an affiliate;
- whether the risk-based pricing rules apply, and whether a notice is due;
- whether the risk-based pricing notice, or the credit score disclosure that replaces it, has the required content, form, timing and recipients.

The facts come from the case. The evaluator does not read documents. A fact that is not recorded is never compliance.

For each rule, a recorded failure gives `not_satisfied` only when the coverage rule of the duty is `applies`. When the coverage rule, or a fact that it needs, is `unable_to_determine`, the rule gives `unable_to_determine`, also when a failure is recorded. The message names the missing coverage fact. The result is then Potential Issue with the status Unable To Determine (suite convention S-1), not Non-Compliant. With no recorded failure, a duty that is not decided gives `unable_to_determine`, also when each item is present.

Suite convention S-3 does not apply: each requirement has the mark V and the basis `regulatory`, and none has the mark P or S. A `not_satisfied` rule therefore always has the basis `regulatory`, and it can give Non-Compliant.

When the two coverage rules, FCRA-THIRD-PARTY-NOTICE and FCRA-AFFILIATE-NOTICE are all `does_not_apply`, the record holds only those four rules, the classification is "Not Covered" and the compliance result is `Not Applicable`. For a covered loan, the result is `Not Applicable` only when no rule is `satisfied`, `not_satisfied` or open. A covered loan on which no notice is due can have a rule that is `satisfied`, for example FCRA-RBP-CUTOFF-RECALCULATION. The result is then `Compliant`.

Two groups of duties have different limits:

- The risk-based pricing rules apply only to credit that is primarily for personal, family or household purposes. Credit for a business or agricultural purpose is outside them.
- The adverse action duties of 15 U.S.C. 1681m(a) and (b)(2) have no purpose limit in the pinned text. The evaluator applies them to a consumer applicant for each loan purpose, also a loan to a natural person for a business or agricultural purpose.

The case records the classifications of 12 CFR 1022.71: annual percentage rate, closed-end credit, consummation, firm offer of credit, material terms and open-end credit plan (paragraphs (b), (c), (e), (m), (n) and (p)). Paragraphs (n) and (o) give the meaning of the direct comparison fact, `pricing.terms_materially_less_favorable`: the material terms are compared, and a term is materially less favorable when the cost of credit to the first consumer is significantly greater than the cost to the other consumer. The pack does not pin the terms of Regulation Z (12 CFR part 1026). The institution of this demonstration makes the classifications of consumer and adverse action in this way:

- A natural person is a consumer, also a sole proprietor. A partnership, a corporation and another entity are not. Support: 15 U.S.C. 1681a(c), "The term "consumer" means an individual."
- A denial is adverse action. A counteroffer that the applicant does not accept is adverse action, and so is the denial of an incomplete application. Support: 15 U.S.C. 1681a(k)(1)(A) gives adverse action "the same meaning as in section 1691(d)(6) of this title". 15 U.S.C. 1691(d)(6) names "a refusal to grant credit in substantially the amount or on substantially the terms requested". 12 CFR 1002.2(c)(1)(i) names a refusal "unless the creditor makes a counteroffer (to grant credit in a different amount or on other terms) and the applicant uses or expressly accepts the credit offered".
- Credit on less favorable terms that the consumer accepts is not adverse action (12 CFR 1002.2(c)(1)(i)). The risk-based pricing rules cover it. The notice "was designed to be a substitute for adverse action notices when a consumer received less favorable credit terms" (75 FR 2724, at 2730).
- Policy of the institution: 15 U.S.C. 1681a(k)(1)(B)(iv) reads "an action taken or determination that is" made in connection with an application or a transaction that a consumer started, and adverse to the interests of the consumer. The institution reads it as the clause for transactions other than credit. For credit, it classifies adverse action by clause (k)(1)(A) only. This is a policy of the institution (decision 7, plan `regaudit-fcra`). The staff report of the Federal Trade Commission, "40 Years of Experience with the Fair Credit Reporting Act" (July 2011), comment 603(k)(1)(B)(iv)-1, supports the reading. Its URL is https://www.ftc.gov/sites/default/files/documents/reports/40-years-experience-fair-credit-reporting-act-ftc-staff-report-summary-interpretations/110720fcrareport.pdf. It is guidance, it is not law and it is not pinned. Counsel confirms the reading (issue file).

The pinned text sets no day count for a reasonable period or for "as soon as reasonably practicable". The institution sets none either. The lender judges each case and records the judgment.

The pack values apply from 2011-12-30. That is the effective date of the interim final rule that made 12 CFR part 1022 (76 FR 79308; decision 5). Sections 1022.70 to 1022.75 have no later amendment, and the pinned 15 U.S.C. 1681m has no amendment after 2010. When the review date or the decision date is before 2011-12-30, a rule that reads a pack value is `unable_to_determine`.

A lender has two ways to meet the risk-based pricing duty:

- give a risk-based pricing notice to each consumer who is due one; or
- give each consumer a credit score disclosure (12 CFR 1022.74(d), (e) or (f)).

The pinned sources are 12 CFR 1022.70, 1022.71, 1022.72, 1022.73, 1022.74, 1022.75 and 15 U.S.C. 1681m in `compliance_mcp/fcra/pack/sources/`.

## Out of scope

- How the lender sets a price.
- Identity theft red flags, fraud alerts and debt that results from identity theft (15 U.S.C. 1681m(e) to (g)).
- Duties of a furnisher of data.
- Account review of credit that the lender extended before (12 CFR 1022.72(d)).
- Credit card programs.
- Written solicitations that the consumer did not start (15 U.S.C. 1681m(d)).
- Funds pricing, loan servicing and the general ledger.
- Duties of the pinned sections that the issue file `specs/regimes/issues/fcra.md` lists.

## Requirements

### FCRA-COVERAGE-ADVERSE-ACTION

Do the adverse action duties for a consumer report apply?

The rule reads whether the applicant is a consumer, the recorded action, and whether a consumer report was a basis for the action. A denial is adverse action. For another action, the rule reads the recorded fact whether it is adverse action. The loan purpose does not change the result.

- `applies`: the applicant is a consumer, the lender took adverse action, and the action is based in whole or in part on a consumer report.
- `does_not_apply`: the applicant is not a consumer, the lender took no adverse action, or no consumer report was a basis for it.
- `unable_to_determine`: one of these facts is not recorded and no recorded fact excludes the duty.

```yaml
basis: regulatory
mark: V
authority:
  - source: usc-15-1681m-2024
    cite: "15 U.S.C. 1681m(a)"
    quote: "If any person takes any adverse action with respect to any consumer that is based in whole or in part on any information contained in a consumer report, the person shall—"
  - source: usc-15-1681a-2024
    cite: "15 U.S.C. 1681a(c)"
    quote: "The term \"consumer\" means an individual."
  - source: usc-15-1681a-2024
    cite: "15 U.S.C. 1681a(k)(1)(A)"
    quote: "has the same meaning as in section 1691(d)(6) of this title; and"
  - source: usc-15-1691-2024
    cite: "15 U.S.C. 1691(d)(6)"
    quote: "the term \"adverse action\" means a denial or revocation of credit, a change in the terms of an existing credit arrangement, or a refusal to grant credit in substantially the amount or on substantially the terms requested."
  - source: ecfr-12-cfr-1002-2-2026-12-10
    cite: "12 CFR 1002.2(c)(1)(i)"
    quote: "A refusal to grant credit in substantially the amount or on substantially the terms requested in an application unless the creditor makes a counteroffer (to grant credit in a different amount or on other terms) and the applicant uses or expressly accepts the credit offered;"
outcomes: [applies, does_not_apply, unable_to_determine]
```

### FCRA-COVERAGE-RISK-PRICING

Do the risk-based pricing rules apply to the credit?

The rule reads whether the applicant is a consumer, the primary purpose of the credit, whether the lender used a consumer report for the application or the credit, whether credit was granted, and whether the lender is the person to whom the obligation is first payable.

- `applies`: a consumer gets credit that is primarily for personal, family or household purposes, the lender used a consumer report, and the lender is the initial creditor. The lender stays the initial creditor when it assigns the credit immediately.
- `does_not_apply`: the applicant is not a consumer, the purpose is primarily business (agricultural production is a business purpose), no consumer report was used, no credit was granted, or the lender is a purchaser or an assignee.
- `unable_to_determine`: one of these facts is not recorded and no recorded fact excludes the credit.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1022-70-2026-12-07
    cite: "12 CFR 1022.70(a)(1)(i)"
    quote: "Uses a consumer report in connection with an application for, or a grant, extension, or other provision of, credit to a consumer that is primarily for personal, family, or household purposes; and"
  - source: ecfr-12-cfr-1022-70-2026-12-07
    cite: "12 CFR 1022.70(a)(2)"
    quote: "This subpart does not apply to an application for, or a grant, extension, or other provision of, credit to a consumer or to any other applicant primarily for a business purpose."
  - source: ecfr-12-cfr-1022-75-2026-12-07
    cite: "12 CFR 1022.75(b)(1)"
    quote: "The person to whom a credit obligation is initially payable must provide the risk-based pricing notice described in § 1022.72(a) or (c)"
  - source: ecfr-12-cfr-1022-75-2026-12-07
    cite: "12 CFR 1022.75(b)(2)"
    quote: "A purchaser or assignee of a credit contract with a consumer is not subject to the requirements of this subpart"
outcomes: [applies, does_not_apply, unable_to_determine]
```

### FCRA-RBP-REQUIRED

Is a risk-based pricing notice, or a disclosure that replaces it, due to the consumer?

The rule reads the method that the lender uses and the facts of that method:

- direct comparison: whether the terms are materially less favorable;
- credit score proxy: the consumer's credit score and the cutoff score. A score lower than the cutoff score makes a notice due. A consumer with no available score is due a notice;
- tiered pricing: the number of tiers and the tier of the consumer. Tier 1 is the lowest price. With four or fewer tiers, each consumer below tier 1 is due a notice. With five or more tiers, the top group has two tiers or more and 30 to 40 percent of the tiers, and the number of tiers sets the permitted groups (see below). The lender's top group is a recorded fact (`pricing.top_group_tiers`).

For five or more tiers, the permitted groups are the whole numbers of tiers from 2 up that are 30 to 40 percent of the tiers. When no whole number is in that range, the only permitted group is the two top tiers (decision 4; this holds for seven tiers). The rule decides in this order:

- A consumer in a tier of the smallest permitted group is due no notice.
- A consumer below the largest permitted group is due a notice.
- A consumer between them: the recorded top group decides. The consumer is due no notice when the tier is in the recorded top group, and is due a notice when it is not. When the top group is not recorded, the rule is `unable_to_determine` and names the fact.
- A recorded top group that is larger than the largest permitted group does not remove a notice. A recorded top group that is smaller than the smallest permitted group does not add a tier.

The outcomes for the usual numbers of tiers, where tier 1 is the lowest price:

| Tiers | Permitted groups | No notice | Notice | Decided by the recorded top group |
| --- | --- | --- | --- | --- |
| 7 | 2 | tier 1 to 2 | tier 3 and below, also with a recorded top group of 3 or more | none; with no recorded group the outcome is the same |
| 10 | 3 to 4 | tier 1 to 3 | tier 5 and below | tier 4 |
| 13 | 4 to 5 | tier 1 to 4 | tier 6 and below | tier 5 |
| 15 | 5 to 6 | tier 1 to 5 | tier 7 and below | tier 6 |
| 20 | 6 to 8 | tier 1 to 6 | tier 9 and below | tier 7 to 8 |

Without a recorded top group, a consumer in a tier of the last column gives `unable_to_determine`. With a recorded top group, that consumer gets no notice only when the tier is in the group.

Choice of the product: the text does not name the case of seven tiers. The product reads it as the two top tiers, because that reading gives more notices (issue file, "Tiered pricing with five or more tiers").

It also reads the exceptions: specific terms that the consumer applied for and got, an adverse action notice, and a prescreened firm offer.

- `applies`: the method makes a notice due and no exception applies.
- `does_not_apply`: the risk-based pricing rules do not apply, the method makes no notice due, or one exception applies. The specific terms exception does not apply when the lender set the terms from a consumer report after the application.
- `unable_to_determine`: the method or a fact of the method is not recorded, no exception is recorded, and the lender does not use a credit score disclosure.

The prescreened exception has two conditions in the text: the report is a prescreened list, and the person uses it to make a firm offer of credit. The preamble of the final rule adds that the exception covers only the use of the list at the pre-application stage. It does not remove the notice later in connection with the credit extension (decision 2). The exception applies only when the case records both facts:

- the credit is a prescreened firm offer (`prescreened_firm_offer` is true);
- the lender set no material term from a consumer report after the consumer responded to the offer.

For probe P5 (a score below the cutoff score, terms set from the score, a prescreened firm offer, no notice):

- The fact "no material term set from a consumer report after the response" is true: `does_not_apply`.
- The fact is false: the exception does not apply, and the method decides. Here the score is below the cutoff score, so the result is `applies`.
- The fact is not recorded: the exception does not apply, and the notice stays due by the method, so the result is `applies`. When the method itself is not recorded, the result is `unable_to_determine`.

An exception applies only when each of its facts is recorded. In all other cases the notice stays due. The adverse action exception also needs adverse action coverage that is `applies`, and a notice that is not only a risk-based pricing notice.

A lender that gives each consumer a credit score disclosure needs no pricing method. When the method or a fact of it is not recorded, the rule is `applies` for such a lender: the consumer is due the disclosure, and the disclosure rules test it.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1022-72-2026-12-07
    cite: "12 CFR 1022.72(a)(2)"
    quote: "Based in whole or in part on the consumer report, grants, extends, or otherwise provides credit to that consumer on material terms that are materially less favorable than the most favorable material terms available to a substantial proportion of consumers from or through that person."
  - source: ecfr-12-cfr-1022-72-2026-12-07
    cite: "12 CFR 1022.72(b)(1)(i)(B)"
    quote: "Providing a risk-based pricing notice to each consumer to whom it grants, extends, or provides credit whose credit score is lower than the cutoff score."
  - source: ecfr-12-cfr-1022-72-2026-12-07
    cite: "12 CFR 1022.72(b)(1)(iv)"
    quote: "a person using the credit score proxy method who grants, extends, or provides credit to a consumer for whom a credit score is not available must assume that the consumer receives credit on material terms that are materially less favorable"
  - source: ecfr-12-cfr-1022-72-2026-12-07
    cite: "12 CFR 1022.72(b)(2)(ii)"
    quote: "If a person using the tiered pricing method has four or fewer pricing tiers, the person complies with the requirements of paragraph (a) of this section by providing a risk-based pricing notice to each consumer to whom it grants, extends, or provides credit who does not qualify for the top tier (that is, the lowest-priced tier)."
  - source: ecfr-12-cfr-1022-72-2026-12-07
    cite: "12 CFR 1022.72(b)(2)(iii)"
    quote: "by providing a risk-based pricing notice to each consumer to whom it grants, extends, or provides credit who does not qualify for the top two tiers (that is, the two lowest-priced tiers) and any other tier that, together with the top tiers, comprise no less than the top 30 percent but no more than the top 40 percent of the total number of tiers."
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(a)(1)"
    quote: "A person is not required to provide a risk-based pricing notice to the consumer under § 1022.72(a) or (c) if the consumer applies for specific material terms and is granted those terms, unless those terms were specified by the person using a consumer report after the consumer applied for or requested credit and after the person obtained the consumer report."
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(b)"
    quote: "A person is not required to provide a risk-based pricing notice to the consumer under § 1022.72(a), (c), or (d) if the person provides an adverse action notice to the consumer under section 615(a) of the FCRA."
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(c)(1)(i)"
    quote: "Obtains a consumer report that is a prescreened list as described in section 604(c)(2) of the FCRA; and"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(c)(1)(ii)"
    quote: "Uses the consumer report for the purpose of making a firm offer of credit to the consumer."
  - source: fr-75-2724-2010-01-15
    cite: "75 FR 2724, at 2739"
    quote: "The Agencies noted that this exception applied only when a consumer report is used to set the terms offered in a prescreened solicitation to a consumer at the pre-application stage, and did not eliminate the requirement to provide a risk-based pricing notice later in connection with the credit extension"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(d)(1)(ii)"
    quote: "The person provides to each consumer described in paragraph (d)(1)(i) of this section a notice that contains the following:"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(e)(1)(ii)"
    quote: "The person provides to each consumer described in paragraph (e)(1)(i) of this section a notice that contains the following:"
outcomes: [applies, does_not_apply, unable_to_determine]
```

### FCRA-RBP-CUTOFF-RECALCULATION

Is the cutoff score of the credit score proxy method current on the decision date?

The rule reads the date of the last calculation, the source of the cutoff score, the date of first use, and the recorded facts about new consumers and data.

For a cutoff score from the lender's own consumers, the calculation must not be more than two years old. For a cutoff score from market research, a third party or an acquired portfolio, the lender must calculate its own score within one year of first use. That period can become two years when the lender did not have sufficient data in the first year. It can be longer only when the lender records that it gave no credit to new consumers.

- `does_not_apply`: the lender does not use the credit score proxy method for this credit. This also holds in two further cases (decision 3, FCRA-F06):
  - The lender uses no method to find who is due a notice. This is the fact "the lender uses no method to find who is due a notice". The case records it, and no cutoff score is then in use.
  - The notice approach of the credit is the credit score disclosure, and the case records that the disclosure was provided. With the disclosure to each consumer, the lender applies no test to find who is due a notice, so the recalculation duty does not reach that credit. Probe P4b (a disclosure approach, the proxy method and an old cutoff score) gives `does_not_apply` when the disclosure is recorded as provided.
- When the disclosure is not recorded, or was not provided, the present outcomes stay. Probe P4 (a lender with no recorded method) stays `unable_to_determine`, unless the case records the fact that the lender uses no method.
- `satisfied`: the cutoff score is current.
- `not_satisfied`: the recalculation is late.
- `unable_to_determine`: the method, a date or the source is not recorded, or a fact that extends the period is not recorded.

Choice of the product: the text says "no less than every two years" and does not name the day of the test. The product tests the age of the calculation on the decision date of the loan.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1022-72-2026-12-07
    cite: "12 CFR 1022.72(b)(1)(iii)(C), two years"
    quote: "A person using the credit score proxy method must recalculate its cutoff score(s) no less than every two years in the manner described in paragraph (b)(1)(iii)(A) of this section."
  - source: ecfr-12-cfr-1022-72-2026-12-07
    cite: "12 CFR 1022.72(b)(1)(iii)(C), one year"
    quote: "within one year after it begins using a cutoff score derived from market research, third-party data, or information from a party which it acquired, with which it merged, or from which it acquired the portfolio."
  - source: ecfr-12-cfr-1022-72-2026-12-07
    cite: "12 CFR 1022.72(b)(1)(iii)(C), new consumers"
    quote: "However, the person must recalculate its cutoff score(s) in the manner described in paragraph (b)(1)(iii)(A) of this section within two years, if it has granted, extended, or provided credit to some new consumers during that two-year period."
  - source: fr-75-2724-2010-01-15
    cite: "75 FR 2724, at 2740"
    quote: "Thus, a creditor would not need to apply a test to determine which consumers likely were offered or received materially less favorable material terms."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### FCRA-RBP-NOTICE-TIMING

When a risk-based pricing notice is due, did the consumer get it in time?

The rule reads whether the credit is closed-end or open-end, the date of the notice, the date on which the lender told the consumer of the approval, and the date of consummation or of the first transaction.

- `does_not_apply`: no notice is due, or the lender relies on a credit score disclosure instead. The lender relies on the disclosure when the case records that the credit score disclosure was provided and no notice was provided.
- `satisfied`: the notice date is on or after the date of the approval message, and before consummation (closed-end) or before the first transaction (open-end).
- `not_satisfied`: the notice is early or late, or the case records that the consumer got no notice and also records that no credit score disclosure was provided, and the coverage rule shows that a notice is due. A recorded "no notice" alone does not fail the rule. A notice on the day of consummation or of the first transaction is in time only when the case records that it came before it.
- `unable_to_determine`: whether a notice is due, a date, or the type of credit is not recorded. This also holds when the case records that the consumer got no notice and the coverage rule is `unable_to_determine`. The message names the missing coverage fact, and the result is Potential Issue with the status Unable To Determine (S-1). It also holds when the case records no notice and does not record whether the credit score disclosure was provided: the message names that fact. It also holds when the recorded notice approach is the risk-based pricing notice, the case records no notice, and the file holds the disclosure: the recorded approach and the document differ, and the message names the difference. The text needs no election of an approach (12 CFR 1022.74(d)(1) and (e)(1)), so the document in the file decides, and the disclosure rules test the disclosure.

Choice of the product: the text sets the earliest time as the moment the lender communicates the approval. The product treats a notice on the day of the approval message as in time, with no fact about the order. It does not treat a notice on the day of consummation or of the first transaction in that way.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1022-72-2026-12-07
    cite: "12 CFR 1022.72(a)"
    quote: "a person must provide to a consumer a notice (“risk-based pricing notice”) in the form and manner required by this subpart if the person both:"
  - source: ecfr-12-cfr-1022-73-2026-12-07
    cite: "12 CFR 1022.73(c)(1)(i)"
    quote: "In the case of a grant, extension, or other provision of closed-end credit, before consummation of the transaction, but not earlier than the time the decision to approve an application for, or a grant, extension, or other provision of, credit, is communicated to the consumer by the person required to provide the notice;"
  - source: ecfr-12-cfr-1022-73-2026-12-07
    cite: "12 CFR 1022.73(c)(1)(ii)"
    quote: "In the case of credit granted, extended, or provided under an open-end credit plan, before the first transaction is made under the plan, but not earlier than the time the decision to approve an application for, or a grant, extension, or other provision of, credit is communicated to the consumer by the person required to provide the notice; or"
  - source: ecfr-12-cfr-1022-73-2026-12-07
    cite: "12 CFR 1022.73(c)(1)"
    quote: "(c) Timing —(1) General. Except as provided in paragraph (c)(3) of this section, a risk-based pricing notice must be provided to the consumer:"
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### FCRA-RBP-NOTICE-CONTENT

Does the risk-based pricing notice have each general item?

The rule reads one fact for each of the eight items of 12 CFR 1022.73(a)(1)(i) to (viii). The credit score items have their own rule.

- `does_not_apply`: no notice is due, or the lender relies on a credit score disclosure instead.
- `satisfied`: each item is recorded as present.
- `not_satisfied`: one item or more is recorded as absent.
- `unable_to_determine`: no item is recorded as absent, and one item or more, or whether a notice is due, is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1022-73-2026-12-07
    cite: "12 CFR 1022.73(a)(1)(i)"
    quote: "A statement that a consumer report (or credit report) includes information about the consumer's credit history and the type of information included in that history;"
  - source: ecfr-12-cfr-1022-73-2026-12-07
    cite: "12 CFR 1022.73(a)(1)(ii)"
    quote: "A statement that the terms offered, such as the annual percentage rate, have been set based on information from a consumer report;"
  - source: ecfr-12-cfr-1022-73-2026-12-07
    cite: "12 CFR 1022.73(a)(1)(iii)"
    quote: "A statement that the terms offered may be less favorable than the terms offered to consumers with better credit histories;"
  - source: ecfr-12-cfr-1022-73-2026-12-07
    cite: "12 CFR 1022.73(a)(1)(iv)"
    quote: "A statement that the consumer is encouraged to verify the accuracy of the information contained in the consumer report and has the right to dispute any inaccurate information in the report;"
  - source: ecfr-12-cfr-1022-73-2026-12-07
    cite: "12 CFR 1022.73(a)(1)(v)"
    quote: "The identity of each consumer reporting agency that furnished a consumer report used in the credit decision;"
  - source: ecfr-12-cfr-1022-73-2026-12-07
    cite: "12 CFR 1022.73(a)(1)(vi)"
    quote: "A statement that Federal law gives the consumer the right to obtain a copy of a consumer report from the consumer reporting agency or agencies identified in the notice without charge for 60 days after receipt of the notice;"
  - source: ecfr-12-cfr-1022-73-2026-12-07
    cite: "12 CFR 1022.73(a)(1)(vii)"
    quote: "A statement informing the consumer how to obtain a consumer report from the consumer reporting agency or agencies identified in the notice and providing contact information (including a toll-free telephone number, where applicable) specified by the consumer reporting agency or agencies;"
  - source: ecfr-12-cfr-1022-73-2026-12-07
    cite: "12 CFR 1022.73(a)(1)(viii)"
    quote: "A statement directing consumers to the Web site of the Bureau to obtain more information about consumer reports; and"
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### FCRA-RBP-NOTICE-SCORE

When a credit score set the terms, does the risk-based pricing notice show the score and its information?

The rule reads whether a score was used, the six items of 12 CFR 1022.73(a)(1)(ix)(A) to (F), the number of key factors, whether the number of enquiries is one of them, and whether the score shown is a score that the lender used.

- `does_not_apply`: no notice is due, the lender relies on a credit score disclosure instead, or no score was used.
- `satisfied`: each item is present, the score is a score that the lender used, and the number of key factors is in the limit.
- `not_satisfied`: one item is recorded as absent, the score is not one that the lender used, or there are more than four key factors (five when one is the number of enquiries).
- `unable_to_determine`: no failure is recorded, and one fact or more is not recorded. This also holds when the method is the credit score proxy, the case records a credit score, and the case records that no score was used in the terms. The two facts conflict: the proxy method compares the score of each consumer with the cutoff score. The message names the conflict, and the rule does not choose one of the facts (issue file, "FCRA-RBP-NOTICE-SCORE: the proxy method and no score in the terms").

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1022-73-2026-12-07
    cite: "12 CFR 1022.73(a)(1)(ix)"
    quote: "If a credit score of the consumer to whom a person grants, extends, or otherwise provides credit is used in setting the material terms of credit:"
  - source: ecfr-12-cfr-1022-73-2026-12-07
    cite: "12 CFR 1022.73(a)(1)(ix)(A)"
    quote: "A statement that a credit score is a number that takes into account information in a consumer report, that the consumer's credit score was used to set the terms of credit offered, and that a credit score can change over time to reflect changes in the consumer's credit history;"
  - source: ecfr-12-cfr-1022-73-2026-12-07
    cite: "12 CFR 1022.73(a)(1)(ix)(B)"
    quote: "The credit score used by the person in making the credit decision;"
  - source: ecfr-12-cfr-1022-73-2026-12-07
    cite: "12 CFR 1022.73(a)(1)(ix)(C)"
    quote: "The range of possible credit scores under the model used to generate the credit score;"
  - source: ecfr-12-cfr-1022-73-2026-12-07
    cite: "12 CFR 1022.73(a)(1)(ix)(D)"
    quote: "All of the key factors that adversely affected the credit score, which shall not exceed four key factors, except that if one of the key factors is the number of enquiries made with respect to the consumer report, the number of key factors shall not exceed five;"
  - source: ecfr-12-cfr-1022-73-2026-12-07
    cite: "12 CFR 1022.73(a)(1)(ix)(E)"
    quote: "The date on which the credit score was created; and"
  - source: ecfr-12-cfr-1022-73-2026-12-07
    cite: "12 CFR 1022.73(a)(1)(ix)(F)"
    quote: "The name of the consumer reporting agency or other person that provided the credit score."
  - source: ecfr-12-cfr-1022-73-2026-12-07
    cite: "12 CFR 1022.73(d)(1)"
    quote: "When a person obtains or creates two or more credit scores and uses one of those credit scores in setting the material terms of credit, for example, by using the low, middle, high, or most recent score, the notices described in paragraphs (a)(1) and (2) of this section must include that credit score"
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### FCRA-RBP-NOTICE-FORM

Does the risk-based pricing notice have the required form?

The rule reads the form of the notice and whether it is clear and conspicuous.

- `does_not_apply`: no notice is due, or the lender relies on a credit score disclosure instead.
- `satisfied`: the notice is clear and conspicuous, and oral, written or electronic.
- `not_satisfied`: the notice is recorded as not clear and conspicuous.
- `unable_to_determine`: the form, the clarity, or whether a notice is due is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1022-73-2026-12-07
    cite: "12 CFR 1022.73(b)(1), notice form"
    quote: "The risk-based pricing notice required by § 1022.72(a), (c), or (d) must be:"
  - source: ecfr-12-cfr-1022-73-2026-12-07
    cite: "12 CFR 1022.73(b)(1), clear and conspicuous"
    quote: "Clear and conspicuous; and (ii) Provided to the consumer in oral, written, or electronic form."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### FCRA-CSD-CONTENT-RESIDENTIAL

When the lender uses the credit score disclosure for a loan that one to four residential units secure, does the notice have each item?

The rule reads the collateral, one fact for each item of 12 CFR 1022.74(d)(1)(ii)(A) to (I), and whether the score shown is a score that the lender used.

- `does_not_apply`: no notice is due, the lender does not use this disclosure, or the credit is not secured by one to four units of residential real property.
- `satisfied`: each item is present.
- `not_satisfied`: one item is recorded as absent, or the score shown is not one that the lender used.
- `unable_to_determine`: no failure is recorded, and one fact or more is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(d)(1)(i)"
    quote: "The consumer requests from the person an extension of credit that is or will be secured by one to four units of residential real property; and"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(d)(1)(ii)(A)"
    quote: "A statement that a consumer report (or credit report) is a record of the consumer's credit history and includes information about whether the consumer pays his or her obligations on time and how much the consumer owes to creditors;"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(d)(1)(ii)(B)"
    quote: "A statement that a credit score is a number that takes into account information in a consumer report and that a credit score can change over time to reflect changes in the consumer's credit history;"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(d)(1)(ii)(C)"
    quote: "A statement that the consumer's credit score can affect whether the consumer can obtain credit and what the cost of that credit will be;"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(d)(1)(ii)(D)"
    quote: "The information required to be disclosed to the consumer pursuant to section 609(g) of the FCRA;"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(d)(1)(ii)(E)"
    quote: "The distribution of credit scores among consumers who are scored under the same scoring model that is used to generate the consumer's credit score using the same scale as that of the credit score that is provided to the consumer, presented in the form of a bar graph containing a minimum of six bars that illustrates the percentage of consumers with credit scores within the range of scores reflected in each bar or by other clear and readily understandable graphical means, or a clear and readily understandable statement informing the consumer how his or her credit score compares to the scores of other consumers."
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(d)(1)(ii)(F)"
    quote: "A statement that the consumer is encouraged to verify the accuracy of the information contained in the consumer report and has the right to dispute any inaccurate information in the report;"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(d)(1)(ii)(G)"
    quote: "A statement that Federal law gives the consumer the right to obtain copies of his or her consumer reports directly from the consumer reporting agencies, including a free report from each of the nationwide consumer reporting agencies once during any 12-month period;"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(d)(1)(ii)(H)"
    quote: "Contact information for the centralized source from which consumers may obtain their free annual consumer reports; and"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(d)(1)(ii)(I)"
    quote: "A statement directing consumers to the Web site of the Bureau to obtain more information about consumer reports."
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(d)(4)(i)"
    quote: "uses one of those credit scores in setting the material terms of credit granted, extended, or otherwise provided to a consumer, for example, by using the low, middle, high, or most recent score, the notice described in paragraph (d)(1)(ii) of this section must include that credit score"
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### FCRA-CSD-CONTENT-OTHER

When the lender uses the credit score disclosure for other credit, does the notice have each item?

The rule reads the collateral, one fact for each item of 12 CFR 1022.74(e)(1)(ii)(A) to (L), and whether the score shown is a score that the lender used.

- `does_not_apply`: no notice is due, the lender does not use this disclosure, or one to four units of residential real property secure the credit.
- `satisfied`: each item is present.
- `not_satisfied`: one item is recorded as absent, or the score shown is not one that the lender used.
- `unable_to_determine`: no failure is recorded, and one fact or more is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(e)(1)(i)"
    quote: "The consumer requests from the person an extension of credit other than credit that is or will be secured by one to four units of residential real property; and"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(e)(1)(ii)(A)"
    quote: "A statement that a consumer report (or credit report) is a record of the consumer's credit history and includes information about whether the consumer pays his or her obligations on time and how much the consumer owes to creditors;"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(e)(1)(ii)(B)"
    quote: "A statement that a credit score is a number that takes into account information in a consumer report and that a credit score can change over time to reflect changes in the consumer's credit history;"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(e)(1)(ii)(C)"
    quote: "A statement that the consumer's credit score can affect whether the consumer can obtain credit and what the cost of that credit will be;"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(e)(1)(ii)(D)"
    quote: "The current credit score of the consumer or the most recent credit score of the consumer that was previously calculated by the consumer reporting agency for a purpose related to the extension of credit;"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(e)(1)(ii)(E)"
    quote: "The range of possible credit scores under the model used to generate the credit score;"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(e)(1)(ii)(F)"
    quote: "The distribution of credit scores among consumers who are scored under the same scoring model that is used to generate the consumer's credit score using the same scale as that of the credit score that is provided to the consumer, presented in the form of a bar graph containing a minimum of six bars that illustrates the percentage of consumers with credit scores within the range of scores reflected in each bar, or by other clear and readily understandable graphical means, or a clear and readily understandable statement informing the consumer how his or her credit score compares to the scores of other consumers."
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(e)(1)(ii)(G)"
    quote: "The date on which the credit score was created;"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(e)(1)(ii)(H)"
    quote: "The name of the consumer reporting agency or other person that provided the credit score;"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(e)(1)(ii)(I)"
    quote: "A statement that the consumer is encouraged to verify the accuracy of the information contained in the consumer report and has the right to dispute any inaccurate information in the report;"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(e)(1)(ii)(J)"
    quote: "A statement that Federal law gives the consumer the right to obtain copies of his or her consumer reports directly from the consumer reporting agencies, including a free report from each of the nationwide consumer reporting agencies once during any 12-month period;"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(e)(1)(ii)(K)"
    quote: "Contact information for the centralized source from which consumers may obtain their free annual consumer reports; and"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(e)(1)(ii)(L)"
    quote: "A statement directing consumers to the Web site of the Bureau to obtain more information about consumer reports."
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(e)(4)(i)"
    quote: "uses one of those credit scores in setting the material terms of credit granted, extended, or otherwise provided to a consumer, for example, by using the low, middle, high, or most recent score, the notice described in paragraph (e)(1)(ii) of this section must include that credit score"
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### FCRA-CSD-NO-SCORE

When the lender uses the notice for a consumer with no available credit score, are the conditions and the content met?

The rule reads whether the lender regularly obtains scores from one agency and gives score disclosures, whether that agency had no score, whether the lender got a score from another agency, and one fact for each item of 12 CFR 1022.74(f)(1)(iii)(A) to (I).

- `does_not_apply`: no notice is due, or the lender does not use this notice.
- `satisfied`: each condition is met and each item is present.
- `not_satisfied`: a condition is recorded as not met, or one item is recorded as absent. A score from another agency makes this notice unavailable.
- `unable_to_determine`: no failure is recorded, and one fact or more is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(f)(1)(i)"
    quote: "Regularly obtains credit scores from a consumer reporting agency and provides credit score disclosures to consumers in accordance with paragraphs (d) or (e) of this section, but a credit score is not available from the consumer reporting agency from which the person regularly obtains credit scores"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(f)(1)(ii)"
    quote: "Does not obtain a credit score from another consumer reporting agency in connection with granting, extending, or providing credit to the consumer; and"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(f)(1)(iii)(A)"
    quote: "A statement that a consumer report (or credit report) includes information about the consumer's credit history and the type of information included in that history;"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(f)(1)(iii)(B)"
    quote: "A statement that a credit score is a number that takes into account information in a consumer report and that a credit score can change over time in response to changes in the consumer's credit history;"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(f)(1)(iii)(C)"
    quote: "A statement that credit scores are important because consumers with higher credit scores generally obtain more favorable credit terms;"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(f)(1)(iii)(D)"
    quote: "A statement that not having a credit score can affect whether the consumer can obtain credit and what the cost of that credit will be;"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(f)(1)(iii)(E)"
    quote: "A statement that a credit score about the consumer was not available from a consumer reporting agency, which must be identified by name, generally due to insufficient information regarding the consumer's credit history;"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(f)(1)(iii)(F)"
    quote: "A statement that the consumer is encouraged to verify the accuracy of the information contained in the consumer report and has the right to dispute any inaccurate information in the consumer report;"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(f)(1)(iii)(G)"
    quote: "A statement that Federal law gives the consumer the right to obtain copies of his or her consumer reports directly from the consumer reporting agencies, including a free consumer report from each of the nationwide consumer reporting agencies once during any 12-month period;"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(f)(1)(iii)(H)"
    quote: "The contact information for the centralized source from which consumers may obtain their free annual consumer reports; and"
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(f)(1)(iii)(I)"
    quote: "A statement directing consumers to the Web site of the Bureau to obtain more information about consumer reports."
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(f)(1)"
    quote: "(f) Credit score not available —(1) In general. A person is not required to provide a risk-based pricing notice to a consumer under § 1022.72(a) or (c) if the person:"
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### FCRA-CSD-TIMING

Did the consumer get the credit score disclosure in time?

The rule reads the kind of disclosure, the date of the notice, the date on which the lender got or requested the score, the date of the disclosure under section 609(g), the date of consummation or of the first transaction, and the recorded judgment whether the notice came as soon as reasonably practicable.

For a loan that residential property secures, the notice comes with the section 609(g) disclosure. For other credit and for a consumer with no score, it comes as soon as reasonably practicable. No notice can come after consummation or after the first transaction.

The last day differs by kind of notice. The (d) notice and the (e) notice on an open-end plan come before the first transaction. A (d) or (e) notice on the day of the first transaction is in time only when the case records that it came before the transaction. The (f) notice, the notice for closed-end credit and the notice for a consumer with no score are in time on the day of consummation or on the day of the first transaction.

Choice of the product: the text does not say when a notice is "as soon as reasonably practicable". The product treats a notice on the day of the score or of the score request as meeting that standard. The recorded judgment of the lender decides in each other case.

- `does_not_apply`: no notice is due, or the lender does not use a credit score disclosure.
- `satisfied`: the notice meets the time rule of its kind.
- `not_satisfied`: the notice is after consummation or after the first transaction, a (d) or (e) notice on an open-end plan is on the day of the first transaction and the case records that it did not come before the transaction, it did not come with the section 609(g) disclosure, or the recorded judgment is that it was not as soon as reasonably practicable. It is also not satisfied when the case records that the consumer got no notice and the coverage rule shows that a notice is due.
- `unable_to_determine`: a date or the judgment that the rule needs is not recorded. This also holds when the case records that the consumer got no notice and the coverage rule is `unable_to_determine`. The message names the missing coverage fact, and the result is Potential Issue with the status Unable To Determine (S-1). For a (d) or (e) notice on an open-end plan, the order of the notice and the first transaction is also needed when both fall on the same day.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(d)(3)"
    quote: "The notice described in paragraph (d)(1)(ii) of this section must be provided to the consumer at the time the disclosure required by section 609(g) of the FCRA is provided to the consumer, but in any event at or before consummation in the case of closed-end credit or before the first transaction is made under an open-end credit plan."
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(e)(3)"
    quote: "The notice described in paragraph (e)(1)(ii) of this section must be provided to the consumer as soon as reasonably practicable after the credit score has been obtained, but in any event at or before consummation in the case of closed-end credit or before the first transaction is made under an open-end credit plan."
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(f)(4)"
    quote: "The notice described in paragraph (f)(1)(iii) of this section must be provided to the consumer as soon as reasonably practicable after the person has requested the credit score, but in any event not later than consummation of a transaction in the case of closed-end credit or when the first transaction is made under an open-end credit plan."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### FCRA-CSD-FORM

Does the credit score disclosure have the required form?

The rule reads whether the notice is clear and conspicuous, in writing, in a form that the consumer can keep, and separate from other information. For a loan that residential property secures, it also reads whether the notice is on or with the section 609(g) notice. The section 609(g) notice is the only other information that can be with it.

- `does_not_apply`: no notice is due, or the lender does not use a credit score disclosure.
- `satisfied`: each condition of the kind of disclosure is met.
- `not_satisfied`: one condition is recorded as not met.
- `unable_to_determine`: no condition is recorded as not met, and one condition or more is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(d)(2)"
    quote: "Clear and conspicuous; (ii) Provided on or with the notice required by section 609(g) of the FCRA; (iii) Segregated from other information provided to the consumer, except for the notice required by section 609(g) of the FCRA; and (iv) Provided to the consumer in writing and in a form that the consumer may keep."
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(e)(2)"
    quote: "Clear and conspicuous; (ii) Segregated from other information provided to the consumer; and (iii) Provided to the consumer in writing and in a form that the consumer may keep."
  - source: ecfr-12-cfr-1022-74-2026-12-07
    cite: "12 CFR 1022.74(f)(3)"
    quote: "The notice described in paragraph (f)(1)(iii) of this section must be: (i) Clear and conspicuous; (ii) Segregated from other information provided to the consumer; and (iii) Provided to the consumer in writing and in a form that the consumer may keep."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### FCRA-NOTICE-EACH-CONSUMER

When two or more consumers get the credit, did each one get the notice that is due?

The rule reads the number of consumers, the kind of notice, who got a notice, whether the notice holds a credit score, whether the consumers have the same address, and whose score each notice holds.

A single risk-based pricing notice to both consumers is permitted only when they have the same address and the notice holds no credit score. Each credit score disclosure is a separate notice.

- `does_not_apply`: only one consumer gets the credit, or no notice is due.
- `satisfied`: each consumer got a permitted notice, and each notice holds only that consumer's score.
- `not_satisfied`: a consumer got no notice, a joint notice is not permitted, or a notice holds the score of another consumer.
- `unable_to_determine`: one of these facts is not recorded and no failure is recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-1022-75-2026-12-07
    cite: "12 CFR 1022.75(c)(1), notice with a score"
    quote: "Whether the consumers have the same address or not, the person must provide a separate notice to each consumer if a notice includes a credit score(s). Each separate notice that includes a credit score(s) must contain only the credit score(s) of the consumer to whom the notice is provided, and not the credit score(s) of the other consumer."
  - source: ecfr-12-cfr-1022-75-2026-12-07
    cite: "12 CFR 1022.75(c)(1), notice with no score"
    quote: "If the consumers have the same address, and the notice does not include a credit score(s), a person may satisfy the requirements by providing a single notice addressed to both consumers."
  - source: ecfr-12-cfr-1022-75-2026-12-07
    cite: "12 CFR 1022.75(c)(2)"
    quote: "a person must provide a separate notice to each consumer to satisfy the exceptions in § 1022.74(d), (e), or (f). Whether the consumers have the same address or not, the person must provide a separate notice to each consumer."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### FCRA-ADVERSE-NOTICE

Did the lender give the consumer a notice of the adverse action?

The rule reads whether a notice of the action went to the consumer, and its form. A risk-based pricing notice does not meet this duty. The pinned text sets no day count for this notice.

- `does_not_apply`: the adverse action duties do not apply.
- `satisfied`: an oral, written or electronic notice of the adverse action went to the consumer.
- `not_satisfied`: the coverage rule is `applies`, and the case records that no notice went to the consumer, or that the only notice was a risk-based pricing notice.
- `unable_to_determine`: it is not recorded whether a notice went, or whether the duties apply. This also holds when the case records that no notice went and the coverage rule FCRA-COVERAGE-ADVERSE-ACTION is `unable_to_determine`. The message names the missing coverage fact, and the result is Potential Issue with the status Unable To Determine (S-1).

```yaml
basis: regulatory
mark: V
authority:
  - source: usc-15-1681m-2024
    cite: "15 U.S.C. 1681m(a)(1)"
    quote: "provide oral, written, or electronic notice of the adverse action to the consumer;"
  - source: usc-15-1681m-2024
    cite: "15 U.S.C. 1681m(h)(4)"
    quote: "A person that is required to provide a notice under subsection (a) cannot meet that requirement by providing a notice under this subsection."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### FCRA-ADVERSE-SCORE

When a credit score was used for the adverse action, did the consumer get the score and its information?

The rule reads whether a score was used, whether the score was disclosed, and the form of the disclosure. It reads one recorded fact for each item of 15 U.S.C. 1681g(f)(1)(B) to (E): the range of possible scores (B), the key factors (C), the date on which the score was created (D), and the name of the person that provided the score or the file (E). It also reads the number of key factors and whether the number of enquiries is a key factor.

The maximum number of key factors is the pack value `key_factors_maximum` (4). When the number of enquiries is a key factor, the maximum is `key_factors_maximum_with_enquiries` (5), because that factor does not count against the limit (1681g(f)(9)).

- `does_not_apply`: the adverse action duties do not apply, or no score was used.
- `satisfied`: the score was disclosed in writing or electronically, each of the four items is recorded as given, and the number of key factors is not over the maximum.
- `not_satisfied`: the score was not disclosed, the disclosure was only oral, the case records that an item is absent, or the number of key factors is over the maximum.
- `unable_to_determine`: no failure is recorded, and one of these facts is not recorded: the score disclosure, an item, or the number of key factors. An item that is not recorded never gives `satisfied`.

```yaml
basis: regulatory
mark: V
authority:
  - source: usc-15-1681m-2024
    cite: "15 U.S.C. 1681m(a)(2)"
    quote: "provide to the consumer written or electronic disclosure—"
  - source: usc-15-1681m-2024
    cite: "15 U.S.C. 1681m(a)(2)(A)"
    quote: "of a numerical credit score as defined in section 1681g(f)(2)(A) of this title used by such person in taking any adverse action based in whole or in part on any information in a consumer report; and"
  - source: usc-15-1681m-2024
    cite: "15 U.S.C. 1681m(a)(2)(B)"
    quote: "of the information set forth in subparagraphs (B) through (E) of section 1681g(f)(1) of this title;"
  - source: usc-15-1681g-2024
    cite: "15 U.S.C. 1681g(f)(1)(B)"
    quote: "(B) the range of possible credit scores under the model used;"
  - source: usc-15-1681g-2024
    cite: "15 U.S.C. 1681g(f)(1)(C)"
    quote: "(C) all of the key factors that adversely affected the credit score of the consumer in the model used, the total number of which shall not exceed 4, subject to paragraph (9);"
  - source: usc-15-1681g-2024
    cite: "15 U.S.C. 1681g(f)(1)(D)"
    quote: "(D) the date on which the credit score was created; and"
  - source: usc-15-1681g-2024
    cite: "15 U.S.C. 1681g(f)(1)(E)"
    quote: "(E) the name of the person or entity that provided the credit score or credit file upon which the credit score was created."
  - source: usc-15-1681g-2024
    cite: "15 U.S.C. 1681g(f)(9)"
    quote: "If a key factor that adversely affects the credit score of a consumer consists of the number of enquiries made with respect to a consumer report, that factor shall be included in the disclosure pursuant to paragraph (1)(C) without regard to the numerical limitation in such paragraph."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### FCRA-ADVERSE-AGENCY

Did the consumer get the identity of the consumer reporting agency and the statement about its role?

The rule reads the name, the address and the telephone number of each agency that furnished a report, whether the agency is nationwide, whether the number is toll-free, and the statement. The statement has two halves: the agency did not make the decision to take the adverse action, and the agency is unable to provide the consumer the specific reasons why the adverse action was taken.

- `does_not_apply`: the adverse action duties do not apply.
- `satisfied`: each item is recorded as given. For a nationwide agency, the number is its toll-free number.
- `not_satisfied`: one item is recorded as not given, or the statement lacks one of its two halves.
- `unable_to_determine`: no item is recorded as not given, and one item or more is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: usc-15-1681m-2024
    cite: "15 U.S.C. 1681m(a)(3)(A)"
    quote: "the name, address, and telephone number of the consumer reporting agency (including a toll-free telephone number established by the agency if the agency compiles and maintains files on consumers on a nationwide basis) that furnished the report to the person; and"
  - source: usc-15-1681m-2024
    cite: "15 U.S.C. 1681m(a)(3)(B)"
    quote: "a statement that the consumer reporting agency did not make the decision to take the adverse action and is unable to provide the consumer the specific reasons why the adverse action was taken; and"
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### FCRA-ADVERSE-RIGHTS

Did the consumer get the notice of the rights to a free report and to dispute it?

The rule reads two facts: the notice of the right to a free copy with the 60-day period, and the notice of the right to dispute.

- `does_not_apply`: the adverse action duties do not apply.
- `satisfied`: both notices are recorded as given.
- `not_satisfied`: one notice is recorded as not given, or the free copy notice does not show the 60-day period.
- `unable_to_determine`: no failure is recorded, and one fact or more is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: usc-15-1681m-2024
    cite: "15 U.S.C. 1681m(a)(4)(A)"
    quote: "to obtain, under section 1681j of this title, a free copy of a consumer report on the consumer from the consumer reporting agency referred to in paragraph (3), which notice shall include an indication of the 60-day period under that section for obtaining such a copy; and"
  - source: usc-15-1681m-2024
    cite: "15 U.S.C. 1681m(a)(4)(B)"
    quote: "to dispute, under section 1681i of this title, with a consumer reporting agency the accuracy or completeness of any information in a consumer report furnished by the agency."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### FCRA-THIRD-PARTY-NOTICE

When information from a third party that is not a consumer reporting agency caused a denial or a higher charge, did the lender tell the consumer of the right to ask for the reasons?

The rule reads the loan purpose, the action, the source of the information, whether that information bears upon the consumer's credit worthiness, credit standing, credit capacity, character, general reputation, personal characteristics, or mode of living, and the disclosure of the right to make a written request within sixty days.

- `does_not_apply`: the applicant is not a consumer, the credit is not for personal, family or household purposes, there is no denial and no higher charge, no third party information caused it, or the information does not bear upon the consumer in the way that 1681m(b)(1) names.
- `satisfied`: the lender disclosed the right at the time it told the consumer of the action.
- `not_satisfied`: the lender did not disclose the right, or disclosed it at another time, before or after. The text says "at the time".
- `unable_to_determine`: one of these facts is not recorded and no recorded fact excludes the duty.

```yaml
basis: regulatory
mark: V
authority:
  - source: usc-15-1681m-2024
    cite: "15 U.S.C. 1681m(b)(1), condition"
    quote: "Whenever credit for personal, family, or household purposes involving a consumer is denied or the charge for such credit is increased either wholly or partly because of information obtained from a person other than a consumer reporting agency"
  - source: usc-15-1681m-2024
    cite: "15 U.S.C. 1681m(b)(1), right to request"
    quote: "The user of such information shall clearly and accurately disclose to the consumer his right to make such written request at the time such adverse action is communicated to the consumer."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### FCRA-THIRD-PARTY-DISCLOSURE

When the consumer asked in writing for the reasons, did the lender disclose the nature of the third party information?

The rule reads the date the consumer learned of the action, the date the lender received the written request, whether and when the lender disclosed, and the recorded judgment whether the period was reasonable. The pinned text sets no day count for the disclosure.

- `does_not_apply`: the duty of FCRA-THIRD-PARTY-NOTICE does not apply, no written request came, or it came more than sixty days after the consumer learned of the action.
- `satisfied`: the lender disclosed, and the recorded judgment is that the period was reasonable.
- `not_satisfied`: the case records that the lender will not disclose, or the recorded judgment is that the period was not reasonable.
- `review_required`: a request is in time, and no person recorded a judgment about the period.
- `unable_to_determine`: it is not recorded whether a request came, or its date, or the date the consumer learned of the action.

```yaml
basis: regulatory
mark: V
authority:
  - source: usc-15-1681m-2024
    cite: "15 U.S.C. 1681m(b)(1), disclosure on request"
    quote: "the user of such information shall, within a reasonable period of time, upon the consumer's written request for the reasons for such adverse action received within sixty days after learning of such adverse action, disclose the nature of the information to the consumer."
outcomes: [satisfied, not_satisfied, unable_to_determine, review_required, does_not_apply]
```

### FCRA-AFFILIATE-NOTICE

When information from an affiliate caused adverse action, did the lender notify the consumer?

The rule reads whether the action was taken in a transaction that the consumer started, whether the information came from a person under common ownership or control, whether it bears on the credit worthiness, credit standing, credit capacity, character, general reputation, personal characteristics, or mode of living of the consumer, whether it is only about that person's own transactions with the consumer, whether it is in a consumer report, and the content of the notice.

- `does_not_apply`: the applicant is not a consumer, there is no adverse action, the transaction was not started by the consumer, or no affiliate information of this kind was a basis for it. Information of this kind does not bear on the consumer in the way that (C)(i)(II) names, is only about the transactions or experiences between the consumer and the furnisher, or is in a consumer report.
- `satisfied`: the notice of the action went to the consumer with the statement that the consumer can get the information.
- `not_satisfied`: no notice went, or it lacks the statement.
- `unable_to_determine`: one of these facts is not recorded and no recorded fact excludes the duty.

```yaml
basis: regulatory
mark: V
authority:
  - source: usc-15-1681m-2024
    cite: "15 U.S.C. 1681m(b)(2)(A)(i)"
    quote: "notify the consumer of the action, including a statement that the consumer may obtain the information in accordance with clause (ii); and"
  - source: usc-15-1681m-2024
    cite: "15 U.S.C. 1681m(b)(2)(B)"
    quote: "An action referred to in subparagraph (A) is an adverse action described in section 1681a(k)(1)(A) of this title, taken in connection with a transaction initiated by the consumer, or any adverse action described in clause (i) or (ii) of section 1681a(k)(1)(B) of this title."
  - source: usc-15-1681m-2024
    cite: "15 U.S.C. 1681m(b)(2)(C)(i)(I)"
    quote: "is furnished to the person taking the action by a person related by common ownership or affiliated by common corporate control to the person taking the action; and"
  - source: usc-15-1681m-2024
    cite: "15 U.S.C. 1681m(b)(2)(C)(i)(II)"
    quote: "bears on the credit worthiness, credit standing, credit capacity, character, general reputation, personal characteristics, or mode of living of the consumer; and"
  - source: usc-15-1681m-2024
    cite: "15 U.S.C. 1681m(b)(2)(C)(ii)(I)"
    quote: "information solely as to transactions or experiences between the consumer and the person furnishing the information; or"
  - source: usc-15-1681m-2024
    cite: "15 U.S.C. 1681m(b)(2)(C)(ii)(II)"
    quote: "information in a consumer report."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### FCRA-AFFILIATE-DISCLOSURE

When the consumer asked in writing for the affiliate information, did the lender disclose its nature in time?

The rule reads the date of the notice, the date of receipt of the request, the date of the disclosure and the review date.

- `does_not_apply`: the duty of FCRA-AFFILIATE-NOTICE does not apply, no written request came, or it came more than 60 days after the notice.
- `satisfied`: the disclosure date is not later than 30 days after receipt of the request.
- `not_satisfied`: the disclosure date is later, or there is no disclosure and the 30 days have ended on the review date.
- `unable_to_determine`: a date or the request is not recorded, or the 30 days have not ended and there is no disclosure.

```yaml
basis: regulatory
mark: V
authority:
  - source: usc-15-1681m-2024
    cite: "15 U.S.C. 1681m(b)(2)(A)(ii)"
    quote: "upon a written request from the consumer received within 60 days after transmittal of the notice required by clause (i), disclose to the consumer the nature of the information upon which the action is based by not later than 30 days after receipt of the request."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```
