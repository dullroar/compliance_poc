---
gist: "Read me when: you change the ESIGN evaluator, its tests, its response templates or its prompt."
regime: esign
prefix: ESIGN
title: Consumer consent to electronic records (E-SIGN Act)
revision: 4
---

# Consumer consent to electronic records (E-SIGN Act) - regime specification

## Current lender delivery practice

D04 is a separate lender practice for each person and document class. Record
affirmative consent, its method and any electronic confirmation before an
electronic-only act. Record withdrawal receipt and effect independently.
Stop electronic-only delivery on receipt, cancel each scoped queued send and
switch the authorization to paper until fresh valid consent. A scheduled act,
send, delivery and receipt are separate events. An equal time without proof of
order is a hold. A document version or another person's consent is not proof
of this person's consent. This practice is not a legal grace-period finding.

## Scope

The evaluator reviews one loan file at origination. It decides:

- whether the consumer consent rules for electronic records apply to the loan;
- whether the consumer consented, in time, and did not withdraw the consent;
- whether the statement before consent was given and had each required content;
- whether the consumer showed access to the electronic form;
- whether the lender did its duties after a change of the hardware or software requirements;
- whether the electronic record met three limits: acknowledgment of receipt, no oral recording, and a form that can be kept.

A case holds the consent facts of each consumer to whom the lender gave a required record only in electronic form. The fact `electronic_recipient_count` records the number of these consumers. The consent of one consumer never serves for a second consumer.

The facts come from the case. The evaluator does not read documents. A fact that is not recorded is never compliance.

The pinned source is 15 U.S.C. 7001 (United States Code, 2024 edition) in `compliance_mcp/esign/pack/sources/`. The pack has no institution policy file, so this specification has no institution policy requirement.

The loan origination specification has this regime under N-R3. It is not a source.

Terms:

- A **required record** is information that a statute, regulation or other rule of law requires the lender to provide or make available to a consumer in writing.
- The **consent statement** is the clear and conspicuous statement that the consumer gets before consent (15 U.S.C. 7001(c)(1)(B)).
- The **requirements statement** is the statement of the hardware and software requirements for access to and retention of the electronic records that the consumer gets before consent (15 U.S.C. 7001(c)(1)(C)(i)). It is not part of the consent statement.
- The **revised statement** is the statement that the lender gives after a change of the hardware or software requirements with a material risk. It holds the revised requirements and the right to withdraw consent (15 U.S.C. 7001(c)(1)(D)(i)).
- An **exempt record** is a required record that the case records as exempt from the consumer consent provision by a regulation, for example the disclosures of 12 CFR 1002.4(d)(2) that accompany an application that the applicant accessed in electronic form (an appraisal notice is one). A fact that is not recorded means not exempt. ESIGN-CONSENT-AFFIRMATIVE, ESIGN-CONSENT-NOT-WITHDRAWN and ESIGN-ACCESS-DEMONSTRATION do not count an exempt record as a required record that the lender gave only electronically. Probe P14: a case that records the appraisal notice as exempt gives `satisfied` for ESIGN-CONSENT-AFFIRMATIVE when the consent came before each other required record that the lender gave only electronically.
- The list `consumers` has one entry for each consumer to whom the lender gave a required record only in electronic form. An entry has `id`, `consent`, `statement`, `hardware_statement`, `withdrawal` and `change`. The single objects `consent`, `statement`, `hardware_statement`, `withdrawal` and `change` of the case stay valid for a case with one consumer. A case does not hold both forms.
- The list `electronic_records` has an item for each required record. The field `recipients` of an item names the consumers (by `id`) who got that record. An item with no `recipients` counts for each consumer.
- The fact `electronic_recipient_count` is the number of consumers to whom the lender gave a required record only in electronic form.
- Each rule that reads `consent`, `statement`, `hardware_statement`, `withdrawal` or `change` is decided for each consumer. The outcome of the rule is the worst outcome of the consumers, in this order: `not_satisfied`, `review_required`, `unable_to_determine`, `satisfied`, `does_not_apply`. The rule result names each consumer with that outcome. A rule reads, for a consumer, only the records that the consumer got.
- When `electronic_recipient_count` is not recorded, or the case holds fewer consumers than the count, ESIGN-CONSENT-AFFIRMATIVE is `unable_to_determine`, unless a recorded consumer gives `not_satisfied`.
- The **manner** of a consent or of a confirmation is its form: electronic, paper or oral. Whether a consent is affirmative is a separate fact.

Order of the rules:

- When ESIGN-COVERAGE is `does_not_apply`, the evaluator gives no other rule. When it is `applies` or `unable_to_determine`, the evaluator gives all other rules that the facts reach.
- When the case records that the lender gave no consent statement, each rule about the content, the time and the form of the consent statement is `not_satisfied`. This line does not reach ESIGN-HARDWARE-SOFTWARE-STATEMENT. That rule reads the requirements statement only.
- When the case records that the consumer gave no consent, ESIGN-CONSENT-AFFIRMATIVE is `not_satisfied`, and the evaluator does not give ESIGN-CONSENT-NOT-WITHDRAWN, ESIGN-ACCESS-DEMONSTRATION or the three rules about a change of the requirements. No rule asks for `consent.date` in this case. ESIGN-STATEMENT-TIMING and ESIGN-HARDWARE-SOFTWARE-STATEMENT stay (see the two rules).
- An empty `electronic_records` list with `electronic_record_used: true` is not recorded. Each rule that reads the list gives its `unable_to_determine` outcome for it.

## Result

The evaluator maps the outcomes of the rules to the classification, the status and the compliance result.

- When ESIGN-COVERAGE is `does_not_apply`, the classification is Not Covered, the status is Determined and the compliance result is Not Applicable.
- When ESIGN-COVERAGE is `applies`, the classification is Covered. The compliance result is Non-Compliant when one rule is `not_satisfied`. Else it is Potential Issue when one rule is `review_required` or `unable_to_determine`. Else it is Compliant.
- A `review_required` rule with no `not_satisfied` rule gives Potential Issue with the status Review Required. A record with a `not_satisfied` rule and a `review_required` rule is Non-Compliant. The `not_satisfied` rule decides. The status of a Covered record with no `review_required` rule is Determined.
- When ESIGN-COVERAGE is `unable_to_determine` (suite convention S-1), the classification and the status are Unable To Determine. The compliance result is Potential Issue when one rule is `not_satisfied`, and Unable To Determine in all other cases. A recorded failure is a violation only when the record shows that the duty exists. The record still names the failure. It is not Non-Compliant.
- Suite convention S-3 does not apply. Each requirement has the mark V and the basis `regulatory`. No requirement has the mark P or S.

## Out of scope

- The validity, legal effect or enforceability of a signature or a contract.
- Record retention after the loan closes (15 U.S.C. 7001(d)).
- The content and the time of each disclosure under other law. The regime of that law decides them.
- The agreement of a party that is not a consumer to electronic records (15 U.S.C. 7001(b)(2)). The regime has no rule for it. See the issue "ESIGN-COVERAGE: no exemption for an agricultural or business purpose" in `specs/regimes/issues/esign.md`.
- The notices that 15 U.S.C. 7003(b)(2)(B) names (default, acceleration, repossession, foreclosure, eviction, or the right to cure, under a credit agreement secured by a primary residence). They come after origination. 15 U.S.C. 7003 is not pinned. See the issue "Texts that the pack does not pin: 15 U.S.C. 7003 and 12 CFR part 609" in `specs/regimes/issues/esign.md`.
- The exemption of 15 U.S.C. 7004(d)(1) and the like sentence of 12 CFR 1026.17(a)(1) for records of Regulation Z. Neither text is pinned. See the issue "ESIGN-CONSENT-AFFIRMATIVE: an exempt record" in `specs/regimes/issues/esign.md`. Only 12 CFR 1002.4(d)(2) is a rule of this regime.
- Which consumer of a joint loan gets a required record. Other law decides it (for example 12 CFR 1026.17(d) and 12 CFR 1002.9(f); neither text is pinned). See the issue "ESIGN-CONSENT-AFFIRMATIVE: a loan with two or more consumers" in `specs/regimes/issues/esign.md`.
- Funds pricing, loan servicing and the general ledger.
- The other duties and provisions that the issue file `specs/regimes/issues/esign.md` lists.

## Requirements

### ESIGN-COVERAGE

Do the consumer consent rules apply to the loan? The rule reads whether the recipient is an individual (or the legal representative of one), the primary purpose of the loan, whether a law requires information about the transaction to be given in writing, whether the lender used an electronic record to give it, whether the case records that the transaction is not in or affecting interstate or foreign commerce, and the date of an earlier consent.

A consumer is an individual with a loan that is primarily for personal, family or household purposes (15 U.S.C. 7006(1)). The case records two facts in place of one: `recipient_is_individual` (an individual or the legal representative of one) and `primary_purpose` (`personal_family_household`, `agricultural` or `business`). A reviewer records the main purpose of the loan. The regime does not review a loan with an agricultural or business purpose. A natural person who borrows for such a purpose is not a consumer.

- `applies`: the recipient is an individual, the primary purpose is `personal_family_household`, and the lender used an electronic record to give a required record. A transaction counts as in commerce unless the case records that it is not.
- `does_not_apply`: the case records that no recipient is an individual, that the primary purpose is `agricultural` or `business`, that no law requires the information in writing, that the lender used no electronic record for a required record, that the transaction is not in commerce, or that the consumer consented before October 1, 2000 to receive these records in electronic form as a law permitted.
- `unable_to_determine`: the individual, the primary purpose, or one of the next two facts (the written requirement and the electronic record) is not recorded, and no recorded fact removes the loan.

```yaml
basis: regulatory
mark: V
authority:
  - source: usc-15-7001-2024
    cite: "15 U.S.C. 7001(c)(1)"
    quote: "Notwithstanding subsection (a), if a statute, regulation, or other rule of law requires that information relating to a transaction or transactions in or affecting interstate or foreign commerce be provided or made available to a consumer in writing, the use of an electronic record to provide or make available (whichever is required) such information satisfies the requirement that such information be in writing if—"
  - source: usc-15-7001-2024
    cite: "15 U.S.C. 7001(c)(5)"
    quote: "This subsection does not apply to any records that are provided or made available to a consumer who has consented prior to the effective date of this subchapter to receive such records in electronic form as permitted by any statute, regulation, or other rule of law."
  - source: usc-15-7001-2024
    cite: "15 U.S.C. 7001 note (Effective Date)"
    quote: "this title [enacting this subchapter] shall be effective on October 1, 2000."
  - source: usc-15-7006
    cite: "15 U.S.C. 7006(1)"
    quote: "means an individual who obtains, through a transaction, products or services which are used primarily for personal, family, or household purposes"
outcomes: [applies, does_not_apply, unable_to_determine]
```

### ESIGN-CONSENT-AFFIRMATIVE

Did the consumer consent affirmatively before the lender used the electronic record? The rule reads the consent, whether the consent is affirmative, the consent date and time, and the date and time of the first required record that the lender gave only electronically. An exempt record is not that record: the rule does not count it.

A date gives no order within one day. The case records the order with a `time` on each item of `electronic_records` and on the consent, or with an order flag. The same date with no recorded order is not compliance.

- `does_not_apply`: the case records that the lender gave each required record also on paper, or that each required record that the lender gave only electronically is an exempt record. The paper copy meets the writing requirement, and an exempt record needs no consent, so no record depends on the consent.
- `satisfied`: the consumer gave an affirmative consent before the date of that record, or on that date when the case records that the consent came first.
- `not_satisfied`: the case records no consent, a consent that is not affirmative (for example, a consent from silence or from a preset choice), or a consent after that record (a later date, or the same date with a recorded order that puts the consent last).
- `unable_to_determine`: the consent, whether it is affirmative, or one of the dates is not recorded, or the list `electronic_records` is empty or not recorded, or the consent and that record have the same date with no recorded order. A consent time with no time on the record does not record the order (probes P1 and P1b). When the case records no consent, the missing fact is the consent, not `consent.date`.

The rule is decided for each consumer in `consumers`, and the worst outcome is the outcome of the rule. The result names each consumer with that outcome. The consent of one consumer never serves for a second consumer.

- Two consumers got a required record only electronically. One consumer consented in time. The other consumer did not consent. The rule is `not_satisfied`, and the result names the second consumer.
- The case records no `electronic_recipient_count`, or fewer consumers than the count, and no recorded consumer is `not_satisfied`. The rule is `unable_to_determine`. The missing fact is the count or the consumer.
- A recorded consumer that is `not_satisfied` gives `not_satisfied` also when the count is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: usc-15-7001-2024
    cite: "15 U.S.C. 7001(c)(1)(A)"
    quote: "the consumer has affirmatively consented to such use and has not withdrawn such consent;"
  - source: ecfr-12-cfr-1002-4-2026-12-10
    cite: "12 CFR 1002.4(d)(2)"
    quote: "Where the disclosures under §§ 1002.5(b)(1), 1002.5(b)(2), 1002.5(d)(1), 1002.5(d)(2), 1002.13, and 1002.14(a)(2) accompany an application accessed by the applicant in electronic form, these disclosures may be provided to the applicant in electronic form on or with the application form, without regard to the consumer consent or other provisions of the E-Sign Act."
outcomes: [does_not_apply, satisfied, not_satisfied, unable_to_determine]
```

### ESIGN-CONSENT-NOT-WITHDRAWN

Was each required record that the lender gave only electronically given while the consumer had not withdrawn consent? The rule reads whether the consumer withdrew, the date that the lender received the withdrawal, the date that the lender put it into effect, the election of the consumer after a failure under the change rules, and the dates of the electronic records.

The rule does not count an exempt record.

The text gives the lender a reasonable period of time and states no number of days. The pack has no institution value for it. A reviewer judges that period.

- `satisfied`: the case records that the consumer did not withdraw, or no required record was given only electronically after the lender received the withdrawal.
- `not_satisfied`: a required record was given only electronically after the lender put the withdrawal into effect.
- `review_required`: a required record was given only electronically after the lender received the withdrawal, and the case does not record that the withdrawal was in effect then. This includes an election of the consumer to treat a failure under the change rules as a withdrawal.
- `unable_to_determine`: it is not recorded whether the consumer withdrew, or one of the dates is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: usc-15-7001-2024
    cite: "15 U.S.C. 7001(c)(1)(A)"
    quote: "the consumer has affirmatively consented to such use and has not withdrawn such consent;"
  - source: usc-15-7001-2024
    cite: "15 U.S.C. 7001(c)(4)"
    quote: "A consumer's withdrawal of consent shall be effective within a reasonable period of time after receipt of the withdrawal by the provider of the record. Failure to comply with paragraph (1)(D) may, at the election of the consumer, be treated as a withdrawal of consent for purposes of this paragraph."
outcomes: [satisfied, not_satisfied, review_required, unable_to_determine]
```

### ESIGN-STATEMENT-TIMING

Did the consumer get the consent statement before consent? The rule reads the date and time of the consent statement and of the consent.

- `satisfied`: the consent statement was given before the consent.
- `not_satisfied`: the consent statement was given after the consent, or was not given.
- `unable_to_determine`: the order of the two events is not recorded. Two equal dates with no recorded order are this case. The case that records a consent statement and no consent is this case too, because no consent gives no order. The case that records no consent statement is `not_satisfied`, with or without a consent.

```yaml
basis: regulatory
mark: V
authority:
  - source: usc-15-7001-2024
    cite: "15 U.S.C. 7001(c)(1)(B)"
    quote: "the consumer, prior to consenting, is provided with a clear and conspicuous statement—"
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ESIGN-STATEMENT-CONSPICUOUS

Was the consent statement clear and conspicuous? The rule reads the recorded result of that check. The evaluator does not judge a document.

- `satisfied`: the case records that the consent statement was clear and conspicuous.
- `not_satisfied`: the case records that it was not, or that no statement was given.
- `unable_to_determine`: the result is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: usc-15-7001-2024
    cite: "15 U.S.C. 7001(c)(1)(B)"
    quote: "the consumer, prior to consenting, is provided with a clear and conspicuous statement—"
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ESIGN-STATEMENT-PAPER-OPTION

Did the consent statement tell the consumer of each right or option to get the record on paper or in nonelectronic form? The rule reads the recorded content of the consent statement.

- `satisfied`: the consent statement has the content.
- `not_satisfied`: the consent statement does not have it, or was not given.
- `unable_to_determine`: the content is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: usc-15-7001-2024
    cite: "15 U.S.C. 7001(c)(1)(B)(i)(I)"
    quote: "informing the consumer of (I) any right or option of the consumer to have the record provided or made available on paper or in nonelectronic form"
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ESIGN-STATEMENT-WITHDRAWAL-RIGHT

Did the consent statement tell the consumer of the right to withdraw consent, and of the conditions, consequences or fees of a withdrawal? The rule reads the recorded content of the consent statement. When the case records that a withdrawal has no condition, consequence or fee, the right alone is enough.

- `satisfied`: the consent statement has the right and each condition, consequence and fee that the case records.
- `not_satisfied`: the consent statement does not have one of them, or was not given.
- `unable_to_determine`: the content, or whether a withdrawal has a condition, consequence or fee, is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: usc-15-7001-2024
    cite: "15 U.S.C. 7001(c)(1)(B)(i)(II)"
    quote: "the right of the consumer to withdraw the consent to have the record provided or made available in an electronic form and of any conditions, consequences (which may include termination of the parties' relationship), or fees in the event of such withdrawal;"
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ESIGN-STATEMENT-CONSENT-SCOPE

Did the consent statement say whether the consent is for one transaction only or for identified categories of records? The rule reads the recorded content of the consent statement.

- `satisfied`: the consent statement says which of the two applies, and for categories it identifies them.
- `not_satisfied`: it does not, or the categories are not identified, or no statement was given.
- `unable_to_determine`: the content is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: usc-15-7001-2024
    cite: "15 U.S.C. 7001(c)(1)(B)(ii)"
    quote: "informing the consumer of whether the consent applies (I) only to the particular transaction which gave rise to the obligation to provide the record, or (II) to identified categories of records that may be provided or made available during the course of the parties' relationship;"
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ESIGN-STATEMENT-WITHDRAWAL-PROCEDURE

Did the consent statement describe the procedure to withdraw consent? The rule reads the recorded content of the consent statement.

- `satisfied`: the consent statement describes the procedure.
- `not_satisfied`: it does not, or no statement was given.
- `unable_to_determine`: the content is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: usc-15-7001-2024
    cite: "15 U.S.C. 7001(c)(1)(B)(iii)"
    quote: "describing the procedures the consumer must use to withdraw consent as provided in clause (i) and to update information needed to contact the consumer electronically; and"
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ESIGN-STATEMENT-CONTACT-UPDATE

Did the consent statement describe the procedure to update the electronic contact information? The rule reads the recorded content of the consent statement.

- `satisfied`: the consent statement describes the procedure.
- `not_satisfied`: it does not, or no statement was given.
- `unable_to_determine`: the content is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: usc-15-7001-2024
    cite: "15 U.S.C. 7001(c)(1)(B)(iii)"
    quote: "describing the procedures the consumer must use to withdraw consent as provided in clause (i) and to update information needed to contact the consumer electronically; and"
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ESIGN-STATEMENT-PAPER-COPY

Did the consent statement say how the consumer can get a paper copy of an electronic record after consent? The rule reads the recorded content of the consent statement.

- `satisfied`: the consent statement says how to get a paper copy.
- `not_satisfied`: it does not, or no statement was given.
- `unable_to_determine`: the content is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: usc-15-7001-2024
    cite: "15 U.S.C. 7001(c)(1)(B)(iv)(I)"
    quote: "informing the consumer (I) how, after the consent, the consumer may, upon request, obtain a paper copy of an electronic record"
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ESIGN-STATEMENT-PAPER-COPY-FEE

Did the consent statement say whether the lender charges a fee for a paper copy? A consent statement that says that no fee applies meets the rule. The rule reads the recorded content of the consent statement.

- `satisfied`: the consent statement says whether a fee applies.
- `not_satisfied`: it does not, or no statement was given.
- `unable_to_determine`: the content is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: usc-15-7001-2024
    cite: "15 U.S.C. 7001(c)(1)(B)(iv)(II)"
    quote: "(II) whether any fee will be charged for such copy;"
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ESIGN-HARDWARE-SOFTWARE-STATEMENT

Did the consumer get the requirements statement before consent? The rule reads the date of the requirements statement, the consent date and the recorded content. It does not read the consent statement. A case that records no consent statement and a requirements statement with full content before consent gives `satisfied` (probe P2).

- `satisfied`: the requirements statement was given before the consent and has the requirements for access and for retention.
- `not_satisfied`: it was not given, was given after the consent, or lacks the requirements for access or for retention. A lack of content or a missing statement is `not_satisfied` also when the case records no consent.
- `unable_to_determine`: the order of the events or the content is not recorded. The case that records a requirements statement with full content and no consent is this case, because no consent gives no order.

```yaml
basis: regulatory
mark: V
authority:
  - source: usc-15-7001-2024
    cite: "15 U.S.C. 7001(c)(1)(C)(i)"
    quote: "prior to consenting, is provided with a statement of the hardware and software requirements for access to and retention of the electronic records; and"
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ESIGN-ACCESS-DEMONSTRATION

Did the consumer consent, or confirm the consent, electronically in a manner that reasonably shows access to the information in the electronic form that the lender uses? The rule reads the manner of the consent or the confirmation, the electronic form that the consumer used, the electronic form of the records, and the recorded result `shows_access`. A person records that result. The evaluator does not decide it from two names of forms. The rule does not count an exempt record.

The date of an electronic confirmation of a paper or oral consent follows the same order rule as the consent date in ESIGN-CONSENT-AFFIRMATIVE: a date before the first electronic-only required record, or the same date with a recorded order that puts the confirmation first, is in time. A confirmation that is after that record is late.

- `satisfied`: the consumer consented or confirmed electronically, in time, the form that the consumer used is the form of the records, and the case records `shows_access: true`.
- `not_satisfied`: the consent is only on paper or only oral with no electronic confirmation, or the case records that the manner did not show access (`shows_access: false`).
- `review_required`: the consumer consented electronically, but in a form that differs from the form of the records, or the confirmation is late. A reviewer judges whether it reasonably shows access.
- `unable_to_determine`: the manner or one of the forms is not recorded, or the form that the consumer used equals the form of the records and `shows_access` is not recorded (probe P9), or the confirmation has the same date as that record with no recorded order (probe P12).

```yaml
basis: regulatory
mark: V
authority:
  - source: usc-15-7001-2024
    cite: "15 U.S.C. 7001(c)(1)(C)(ii)"
    quote: "consents electronically, or confirms his or her consent electronically, in a manner that reasonably demonstrates that the consumer can access information in the electronic form that will be used to provide the information that is the subject of the consent; and"
outcomes: [satisfied, not_satisfied, review_required, unable_to_determine]
```

### ESIGN-CHANGE-REQUIREMENTS-STATEMENT

After a change of the hardware or software requirements that creates a material risk, did the lender give the revised statement with the revised requirements? The rule reads whether such a change occurred after the consent and before the loan closed, and the content and date of the revised statement.

- `does_not_apply`: the case records that no such change occurred.
The text states no time for the revised statement. The rule reads "before the next electronic record" as the reading of the institution. The issue file records it for counsel.

- `satisfied`: the lender gave the revised requirements for access and retention before the date of the next electronic record, or on that date when the case records that the statement came first.
- `not_satisfied`: the lender did not give them, or gave them after a later electronic record.
- `unable_to_determine`: it is not recorded whether such a change occurred, or the content or date of the statement is not recorded, or the statement has the same date as the next electronic record with no recorded order.

```yaml
basis: regulatory
mark: V
authority:
  - source: usc-15-7001-2024
    cite: "15 U.S.C. 7001(c)(1)(D)"
    quote: "if a change in the hardware or software requirements needed to access or retain electronic records creates a material risk that the consumer will not be able to access or retain a subsequent electronic record that was the subject of the consent, the person providing the electronic record—"
  - source: usc-15-7001-2024
    cite: "15 U.S.C. 7001(c)(1)(D)(i)(I)"
    quote: "provides the consumer with a statement of (I) the revised hardware and software requirements for access to and retention of the electronic records"
outcomes: [does_not_apply, satisfied, not_satisfied, unable_to_determine]
```

### ESIGN-CHANGE-WITHDRAWAL-TERMS

After a change of the hardware or software requirements with a material risk, did the revised statement give the right to withdraw consent with no fee and with no condition or consequence that the consent statement did not disclose? The rule reads the content of the revised statement and the fees, conditions and consequences that the lender applies to a withdrawal.

- `does_not_apply`: the case records that no such change occurred.
- `satisfied`: the revised statement gives the right, and the lender applies no withdrawal fee and no condition or consequence that was not in the consent statement.
- `not_satisfied`: the revised statement does not give the right, or the lender applies a withdrawal fee, or applies a condition or consequence that the consent statement did not disclose.
- `unable_to_determine`: it is not recorded whether such a change occurred, or one of these facts is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: usc-15-7001-2024
    cite: "15 U.S.C. 7001(c)(1)(D)(i)(II)"
    quote: "the right to withdraw consent without the imposition of any fees for such withdrawal and without the imposition of any condition or consequence that was not disclosed under subparagraph (B)(i); and"
outcomes: [does_not_apply, satisfied, not_satisfied, unable_to_determine]
```

### ESIGN-CHANGE-NEW-DEMONSTRATION

After such a change, did the lender again meet the consent conditions about hardware and software: the requirements statement before the consent and an electronic consent or confirmation that shows access? The rule reads whether the change occurred, the date of the change, the date of the revised statement and the new confirmation of the consumer.

The text states no time for the new confirmation in relation to the next electronic record. The rule reads "before the next electronic record" as the reading of the institution. The issue file records it for counsel.

- `does_not_apply`: the case records that no such change occurred.
- `satisfied`: the consumer consented or confirmed again electronically, in a manner that shows access under the revised requirements, on or after the date of the change and after the revised statement, and before the date of the next electronic record (or on that date when the case records that the confirmation came first).
- `not_satisfied`: there is no new electronic confirmation, or it is before the change, or it is before the revised statement, or it is after a later electronic record.
- `unable_to_determine`: it is not recorded whether such a change occurred, or the confirmation or its date is not recorded, or the confirmation has the same date as the revised statement or the next electronic record with no recorded order (probe P16).

Probe outcomes: a confirmation two days before the revised statement (P3) and a confirmation before the change (P3b) give `not_satisfied`.

```yaml
basis: regulatory
mark: V
authority:
  - source: usc-15-7001-2024
    cite: "15 U.S.C. 7001(c)(1)(D)(ii)"
    quote: "(ii) again complies with subparagraph (C)."
  - source: usc-15-7001-2024
    cite: "15 U.S.C. 7001(c)(1)(C)(i)"
    quote: "prior to consenting, is provided with a statement of the hardware and software requirements for access to and retention of the electronic records; and"
  - source: usc-15-7001-2024
    cite: "15 U.S.C. 7001(c)(1)(C)(ii)"
    quote: "consents electronically, or confirms his or her consent electronically, in a manner that reasonably demonstrates that the consumer can access information in the electronic form that will be used to provide the information that is the subject of the consent; and"
outcomes: [does_not_apply, satisfied, not_satisfied, unable_to_determine]
```

### ESIGN-RECEIPT-ACKNOWLEDGMENT

If an older law requires a delivery method with verification or acknowledgment of receipt, did the electronic method give it? The rule reads the receipt facts of each record, because 15 U.S.C. 7001(c)(2)(B) is a rule for each record. For each record, the case records whether a law enacted before the E-SIGN Act expressly requires such a method for that record, and what the electronic method gave for that record. Two records can have different results. The fact `consent.given` means a consent to the use of that record. A record that is inside the scope of the consent is a fact that a person judges and records.

- `does_not_apply`: the case records that no record of the loan has such a requirement.
- `satisfied`: for each record with such a requirement, the electronic method gave the verification or acknowledgment that the law requires.
- `not_satisfied`: for one record with such a requirement, it did not.
- `unable_to_determine`: for a record, the requirement or what the method gave is not recorded, and no other record is `not_satisfied`.

```yaml
basis: regulatory
mark: V
authority:
  - source: usc-15-7001-2024
    cite: "15 U.S.C. 7001(c)(2)(B)"
    quote: "If a law that was enacted prior to this chapter expressly requires a record to be provided or made available by a specified method that requires verification or acknowledgment of receipt, the record may be provided or made available electronically only if the method used provides verification or acknowledgment of receipt (whichever is required)."
outcomes: [does_not_apply, satisfied, not_satisfied, unable_to_determine]
```

### ESIGN-ORAL-COMMUNICATION

Did the lender use an oral communication, or a recording of one, as the electronic record of a required record? The rule reads the form of each electronic record and whether another law permits an oral form.

- `satisfied`: no required record was given as an oral communication or a recording.
- `not_satisfied`: a required record was given only in that way, and the case records that no other law permits it.
- `review_required`: a required record was given in that way, and the case records that another law permits it. A reviewer checks that law.
- `unable_to_determine`: the form of a record is not recorded, or it is not recorded whether another law permits the oral form.

```yaml
basis: regulatory
mark: V
authority:
  - source: usc-15-7001-2024
    cite: "15 U.S.C. 7001(c)(6)"
    quote: "An oral communication or a recording of an oral communication shall not qualify as an electronic record for purposes of this subsection except as otherwise provided under applicable law."
outcomes: [satisfied, not_satisfied, review_required, unable_to_determine]
```

### ESIGN-RECORD-RETAINABLE

Was each electronic contract or record that a law requires in writing in a form that all entitled parties can keep and reproduce accurately? The rule reads the recorded result for the form in which the lender delivered each record. It does not decide retention after the loan closes.

15 U.S.C. 7001(e) states a consequence ("may be denied") and no duty. A record that a party cannot keep gives `review_required`, not `not_satisfied`. A reviewer judges if the lender gives the record again in a form that the party can keep. The rule has no outcome `not_satisfied`.

- `satisfied`: the case records that each entitled party could keep and accurately reproduce each record.
- `review_required`: the case records a record that a party could not keep or reproduce, for example a screen that cannot be saved or printed.
- `unable_to_determine`: the result is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: usc-15-7001-2024
    cite: "15 U.S.C. 7001(e)"
    quote: "the legal effect, validity, or enforceability of an electronic record of such contract or other record may be denied if such electronic record is not in a form that is capable of being retained and accurately reproduced for later reference by all parties or persons who are entitled to retain the contract or other record."
outcomes: [satisfied, review_required, unable_to_determine]
```
