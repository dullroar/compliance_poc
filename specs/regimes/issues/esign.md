---
gist: "Read me when: you review the gaps and open questions of the E-SIGN consumer consent regime."
---

# ESIGN regime specification issues

An entry with the status `open` is a change that a later step must make. An entry with the status `deferred` is a duty or a question that this plan does not add to the evaluator. An entry with the status `applied` records a reading that the code follows. An entry with the status `closed` records a provision that gives no duty to this regime, or an entry that another entry replaces.

Each decision that the plan author made for the owner on 2026-12-11 is not legal advice. Counsel must confirm it. The audit report is `plans/archive/regaudit/reference/audits/esign.md`. The plan is `plans/archive/regaudit-esign/plan.md`.

## ESIGN-COVERAGE: no exemption for an agricultural or business purpose

Kind: gap
Status: open

- Question (ESIGN-F01): does ESIGN-COVERAGE follow the definition of a consumer in 15 U.S.C. 7006(1), or does it treat each natural person who borrows as a consumer?
- Text: 15 U.S.C. 7001(c)(1) covers information that a law requires "to a consumer in writing". The pinned 15 U.S.C. 7006(1) says: "The term "consumer" means an individual who obtains, through a transaction, products or services which are used primarily for personal, family, or household purposes, and also means the legal representative of such an individual."
- Code: the evaluator does not read the loan purpose. A natural person on an agricultural loan, recorded as a consumer, gives Covered / Non-Compliant when no consent process exists (audit probe P13).
- Answer: ESIGN-COVERAGE follows 15 U.S.C. 7006(1). A consumer is an individual, or the legal representative of one, with a loan that is primarily for personal, family or household purposes. A loan to a natural person with a primary purpose that is agricultural or business gives `does_not_apply`. A purpose that is not recorded gives `unable_to_determine`. This reverses the owner decision of 2026-12-10 (yes, a natural person who borrows is a consumer). The owner decision was made without the text of 7006. Decided by the plan author for the owner on 2026-12-11; counsel must confirm.
- Basis:
  1. https://www.govinfo.gov/content/pkg/USCODE-2024-title15/html/USCODE-2024-title15-chap96-subchapI-sec7006.htm: 15 U.S.C. 7006(1), quoted above (pinned in `compliance_mcp/esign/pack/sources/15-usc-7006.htm`).
  2. https://www.govinfo.gov/content/pkg/FR-2002-04-08/html/02-8212.htm: FCA final rule, 67 FR 16627 (2002-04-08), preamble, quoted by the plan: "some System loans qualify as consumer transactions, while others are business transactions. System institutions will need to distinguish between the two types". The pack does not pin this text.
  3. https://www.ecfr.gov/api/versioner/v1/full/2026-12-09/title-12.xml?part=609&section=609.950: 12 CFR 609.950(c), quoted by the audit report: "The consumer disclosure requirements of E-SIGN and of Federal Reserve Board Regulation B (12 CFR part 202) do not apply to your communications with parties other than consumers." The pack does not pin this text.
  4. https://www.fdic.gov/consumer-compliance-examination-manual/x-3-electronic-signatures-global-and-national-commerce-act-e: FDIC examination manual, chapter X-3 (January 2014), Definitions: the words of 7006(1), "used primarily for personal, family, or household purposes". The pack does not pin this text.
- Confidence: high.
- Evidence: audit report finding ESIGN-F01, probe P13.
- Open for counsel: confirm the reading. Say if the institution wants the consent process for each natural person as an institution policy. That policy needs its own requirement with the mark P (see "No institution policy file"). The agreement of a party that is not a consumer (12 CFR 609.950(a)) has no rule in this regime.

## Definitions in 15 U.S.C. 7006 are not pinned

Kind: gap
Status: closed

- Text: the operator pinned 15 U.S.C. 7006 (`compliance_mcp/esign/pack/sources/15-usc-7006.htm`). 7006(1) defines "consumer".
- Code: no change in this step.
- Specification: closed. See "ESIGN-COVERAGE: no exemption for an agricultural or business purpose". Steps `s02-consumer-purpose` and `e02-consumer-purpose` of plan `regaudit-esign` make ESIGN-COVERAGE test the definition. The other terms of 7006 ("electronic record", "electronic signature", "transaction") give no rule that the case needs.

## ESIGN-COVERAGE: interstate or foreign commerce

Kind: unclear
Status: deferred

- Text: 15 U.S.C. 7001(c)(1) covers a transaction "in or affecting interstate or foreign commerce". The pinned section does not say when a loan has this property.
- Code: a transaction is in commerce unless `in_interstate_commerce` is false.
- Specification: a transaction counts as in commerce unless the case records that it is not. This is the more restrictive reading.

## ESIGN-CONSENT-NOT-WITHDRAWN: no value for the reasonable period

Kind: gap
Status: deferred

- Text: 15 U.S.C. 7001(c)(4) says that a withdrawal "shall be effective within a reasonable period of time after receipt". It states no number of days. The pack has no institution policy file with a value.
- Code: the rule gives `review_required` between receipt and effect.
- Specification: no pack value. The rule gives `review_required` between receipt and effect. To add: a policy file with the number of days of the institution, and a requirement with the mark P or S.

## No institution policy file

Kind: gap
Status: deferred

- Text: the step permits institution policy requirements. The pack manifest lists no policy source.
- Code: all rules have the basis `regulatory`.
- Specification: all requirements are regulatory. Until this step, ESIGN-COVERAGE held an institution policy inside a requirement with the mark V: "The institution of this demonstration records each natural person who borrows as a consumer, also on an agricultural or business loan." A policy needs the mark P or S and its own source. A requirement with the mark V must not hold it.
- Decision: the decision of 2026-12-11 (see "ESIGN-COVERAGE: no exemption for an agricultural or business purpose") removes this policy from ESIGN-COVERAGE. The regime has no institution policy now, so it needs no policy source. If the institution wants the consent process for each natural person, it must write a policy source and a requirement with the mark P. Decided by the plan author for the owner on 2026-12-11; counsel must confirm.
- Audit class: 3 (the audit says that the issue gives a wrong answer now: the policy sat inside a V requirement).

## ESIGN-RECORD-RETAINABLE reaches more than consumer records

Kind: unclear
Status: applied

- Text: 15 U.S.C. 7001(e) covers a contract or record of a transaction that a law requires in writing. It does not say "consumer".
- Code: the evaluator gives the rule only when ESIGN-COVERAGE is not `does_not_apply`.
- Specification: this regime is about consumer consent, so the evaluator gives the rule only when ESIGN-COVERAGE is not `does_not_apply`. A loan to a person who is not a consumer gets no check of (e). Open question: must the evaluator check (e) for each loan with an electronic record?
Decision (orchestrator, owner direction 2026-12-10): no. This regime reviews consumer consent, so a check of (e) for other transactions is out of its scope.
- Note: the pinned (e) has no word "consumer", so by the text it reaches each record that a law requires in writing. The owner decision limits the regime to consumer records. Three facts remove the check of (e): (c)(5) (a consent before the effective date), a recipient that is not a consumer under 7006(1), and the other conditions of ESIGN-COVERAGE.

## Preservation of the content and time of disclosures

Kind: gap
Status: closed

- Closed (audit class 2): 15 U.S.C. 7001(c)(2)(A) gives no duty of its own. The "Out of scope" line already holds it.

- Text: 15 U.S.C. 7001(c)(2)(A) says that the subchapter does not affect "the content or timing of any disclosure or other record" under other law.
- Code: no rule.
- Specification: no requirement. The text gives no duty of its own. The regime of each other law tests its content and time.

## Effect of no electronic consent on a contract

Kind: gap
Status: closed

- Closed (audit class 2): 15 U.S.C. 7001(c)(3) is a rule of validity. Validity is out of scope.

- Text: 15 U.S.C. 7001(c)(3) says that a contract is not denied effect solely because of the failure under paragraph (1)(C)(ii).
- Code: no rule.
- Specification: no requirement. The validity of a contract is out of scope. ESIGN-ACCESS-DEMONSTRATION tests only the duty for the required record.

## Records retention

Kind: gap
Status: closed

- Closed (audit class 2): 15 U.S.C. 7001(d) says how an electronic record meets a retention requirement of other law. It gives no duty on one loan file at origination. For 12 CFR 609.945, see "Texts that the pack does not pin: 15 U.S.C. 7003 and 12 CFR part 609".

- Text: 15 U.S.C. 7001(d) permits electronic retention of contracts and records, with conditions of accuracy and access for the period that other law requires.
- Code: no rule.
- Specification: no requirement. Record retention after the loan closes is out of scope. A change of the hardware or software requirements after closing is also out of scope.

## Validity, signature and agency provisions

Kind: gap
Status: closed

- Closed (audit class 2): 15 U.S.C. 7001(a), (b), (g), (h), (i) and (j) give no duty that one loan file shows.

- Text: 15 U.S.C. 7001(a), (b), (g), (h), (i) and (j) cover legal effect of electronic form, no requirement to agree to electronic records, notarization, electronic agents and insurance.
- Code: no rule.
- Specification: no requirement. These are rules of validity or of insurance. A loan file at origination shows no duty of this regime from them. The right in (b)(2) not to agree shows in a loan file as a consent, which ESIGN-CONSENT-AFFIRMATIVE tests.

## Proximity of posted notices

Kind: gap
Status: closed

- Closed (audit class 2): 15 U.S.C. 7001(f) is about posted notices, not about a loan file.

- Text: 15 U.S.C. 7001(f) keeps the proximity that other law requires for a posted notice.
- Code: no rule.
- Specification: no requirement. It is not a duty about one loan file.

## Student loans and government guaranteed loans

Kind: gap
Status: closed

- Closed (audit class 2): each date of the Effective Date note (b) is before 2002. A loan at origination today is after each date.

- Text: the Effective Date note of 15 U.S.C. 7001 has later start dates for record retention, certain guaranteed loans and student loans. All of these dates are before 2002.
- Code: no rule.
- Specification: no requirement. A loan at origination today is after each date. ESIGN-COVERAGE reads only the date of an earlier consent.

## ESIGN-COVERAGE: facts of an earlier consent

Kind: unclear
Status: applied

- Text: 15 U.S.C. 7001(c)(5) removes records of a consumer who consented before the effective date "as permitted by any statute, regulation, or other rule of law".
- Code: the loan is removed only when the case records the date before October 1, 2000 and `permitted_by_law: true`.
- Specification: it names the date of the earlier consent and the condition of permission.

## ESIGN-STATEMENT-TIMING: no consent

Kind: unclear
Status: applied

- Text: 15 U.S.C. 7001(c)(1)(B) says that the statement comes "prior to consenting". With no consent there is no order of the two events.
- Code: when the case records no consent and a consent statement, ESIGN-STATEMENT-TIMING and ESIGN-HARDWARE-SOFTWARE-STATEMENT give `unable_to_determine`, unless a recorded failure applies.
- Specification: the rules read this way (audit finding ESIGN-F12). With no consent and a consent statement that was given, ESIGN-STATEMENT-TIMING gives `unable_to_determine`: no consent gives no order of the two events. With no consent and no consent statement, it gives `not_satisfied`. With no consent, ESIGN-HARDWARE-SOFTWARE-STATEMENT gives `not_satisfied` when the requirements statement was not given or lacks the requirements for access or for retention, and `unable_to_determine` in other cases. With no consent, no rule asks for `consent.date`: the missing fact is the consent itself.
- Decision: the more restrictive reading. A statement with no consent after it is not a pass, and a failure that does not depend on the order stays a failure. Decided by the plan author for the owner on 2026-12-12; counsel must confirm.

## ESIGN-HARDWARE-SOFTWARE-STATEMENT: no statement

Kind: unclear
Status: open

- Question (ESIGN-F04): is the requirements statement part of the consent statement?
- Text: the pinned 15 U.S.C. 7001(c)(1)(B) puts "a clear and conspicuous statement" before consent, with the clauses (i) to (iv). The pinned (c)(1)(C)(i) is a separate condition: the consumer "is provided with a statement of the hardware and software requirements for access to and retention of the electronic records". The two statements are two duties.
- Code: the rule has its own facts (`hardware_statement`). It also fails when the case records that the lender gave no consent statement. A later step removes that second condition.
- Specification: the requirements statement is a statement of its own. The line of "Order of the rules" about no consent statement does not reach ESIGN-HARDWARE-SOFTWARE-STATEMENT. When the case records no consent statement and a requirements statement with full content before consent, the rule gives `satisfied` (audit probe P2).
- Answer: the requirements statement is not part of the consent statement. The text has two conditions with two statements. Decided by the plan author for the owner on 2026-12-12; counsel must confirm.
- Evidence: audit report finding ESIGN-F04, probe P2.

## ESIGN-ACCESS-DEMONSTRATION: equal form names

Kind: unclear
Status: open

- Question (ESIGN-F11): do two equal form names show that the consumer can access the electronic form?
- Text: the pinned 15 U.S.C. 7001(c)(1)(C)(ii) says "in a manner that reasonably demonstrates that the consumer can access information in the electronic form that will be used". "Reasonably demonstrates" is a judgment.
- Code: the rule gives `satisfied` when the form that the consumer used equals the form of the records, and reads `shows_access` only when it is false (audit probe P9).
- Specification: the rule gives `satisfied` only with the recorded result `shows_access: true`. Equal forms without that result give `unable_to_determine`. Different forms give `review_required`. A later step changes the code, the schema description and the tests.
- Answer: a person records the judgment. A comparison of two free-text names is not a demonstration. Decided by the plan author for the owner on 2026-12-12; counsel must confirm.
- Evidence: audit report finding ESIGN-F11, probe P9.

## ESIGN-CONSENT-AFFIRMATIVE: each required record also on paper

Kind: gap
Status: open

- Question (ESIGN-F12): what does ESIGN-CONSENT-AFFIRMATIVE give when no required record was given only electronically?
- Text: the pinned 15 U.S.C. 7001(c)(1) says that the electronic record satisfies the writing requirement "if" the conditions are met. A record that was also given on paper meets the writing requirement by the paper copy, so no record depends on the consent.
- Code: the rule gives `unable_to_determine` with the missing fact `electronic_records`. No fact can close the finding (audit probe P5). An empty `electronic_records` list is "not recorded" for three rules and "no record" for the others (probes P4 and P4b). With no consent, the missing fact is `consent.date` (probe P6).
- Specification: when each required record was also given on paper, ESIGN-CONSENT-AFFIRMATIVE gives `does_not_apply`. An empty `electronic_records` list with `electronic_record_used: true` is not recorded, for each rule. With no consent, no rule asks for `consent.date`.
- Answer: `does_not_apply`. The owner accepted this default on 2026-12-11 (plan decision 7).
- Evidence: audit report finding ESIGN-F12, probes P4, P4b, P5 and P6.

## ESIGN-CONSENT-NOT-WITHDRAWN and others: loose terms

Kind: unclear
Status: open

- Question (ESIGN-F14): do the words "manner" and "stops electronic delivery" follow the text?
- Text: the pinned 15 U.S.C. 7001(c)(1)(A) says that the electronic record meets the writing requirement when the consumer "has affirmatively consented to such use and has not withdrawn such consent". It gives the lender no duty to stop. The text of (c)(1)(C)(ii) uses "manner" for how the consumer consents or confirms.
- Code: the messages and the prompt say "The lender stops electronic delivery after a withdrawal". The code tests the records that were given only electronically, so it is right. The schema has one field `consent.manner` for electronic, paper or oral, and the consent rule does not read it.
- Specification: "manner" means one thing: the form of the consent or the confirmation (electronic, paper or oral). Whether a consent is affirmative is a separate fact. The condition of ESIGN-CONSENT-NOT-WITHDRAWN is "the consumer has not withdrawn such consent". A later step changes the messages, the catalog, the schema descriptions and the prompt.
- Evidence: audit report finding ESIGN-F14.

## ESIGN-CONSENT-NOT-WITHDRAWN: a record on the day of receipt or effect

Kind: unclear
Status: applied

- Text: 15 U.S.C. 7001(c)(4) states no order of events within one day.
- Code: a record of the day of receipt counts as after receipt. A record of the day of effect counts as after effect.
- Specification: it says "after".

## ESIGN-ACCESS-DEMONSTRATION: late electronic confirmation

Kind: unclear
Status: applied

- Text: 15 U.S.C. 7001(c)(1)(C) puts the conditions before the consent. A paper or oral consent can have a later electronic confirmation.
- Code: a confirmation after the first required record that was only electronic gives `review_required`. A confirmation with no date gives `unable_to_determine`.
- Specification: it states no time for the confirmation.

## ESIGN-CONSENT-AFFIRMATIVE: an event on the day of the first electronic record

Kind: unclear
Status: open

- Question (ESIGN-F03): is a consent, a confirmation or a change duty on the same day as the electronic record, with no recorded order, a pass?
- Text: the pinned 15 U.S.C. 7001(c)(1) says that the electronic record meets the writing requirement "if— (A) the consumer has affirmatively consented to such use". The pinned (c)(1)(B) puts the statement "prior to consenting". A date gives no order within one day.
- Code: the consent rule, the late confirmation of ESIGN-ACCESS-DEMONSTRATION and the two dated change rules count the same day as `satisfied` (audit probes P1, P1b, P12, P16). ESIGN-STATEMENT-TIMING gives `unable_to_determine` for two equal dates. A later step of this plan changes the code.
- Specification: ESIGN-CONSENT-AFFIRMATIVE, ESIGN-ACCESS-DEMONSTRATION (the confirmation date) and the two dated change rules give `satisfied` for a date before the first electronic-only required record, or for the same date when the case records that the consent or the confirmation came first. The same date with no recorded order gives `unable_to_determine`. The specification states the outcome of probes P1, P1b, P12 and P16.
- Answer: no. An event on the same day with no recorded order gives `unable_to_determine`, because a fact that is not recorded is never compliance. A consent time of 23:30 on the record date does not change this, because a record carries no time. Decided by the plan author for the owner on 2026-12-11; counsel must confirm.
- Basis:
  1. https://www.govinfo.gov/content/pkg/USCODE-2024-title15/html/USCODE-2024-title15-chap96-subchapI-sec7001.htm: 15 U.S.C. 7001(c)(1)(A) and (B), quoted above (pinned).
  2. https://www.fdic.gov/consumer-compliance-examination-manual/x-3-electronic-signatures-global-and-national-commerce-act-e: FDIC examination manual, chapter X-3 (January 2014): "Prior to consenting to the use of an electronic record, a consumer must be provided with a statement". The pack does not pin this text.
- Confidence: medium.
- Evidence: audit report finding ESIGN-F03.
- Open for counsel: confirm that a consent on the day of the first electronic record needs a recorded order. No agency text that was read speaks of the same day.

## ESIGN-CHANGE-NEW-DEMONSTRATION: the order of the change, the revised statement and the confirmation

Kind: unclear
Status: open

- Question (ESIGN-F02, with ESIGN-F03): what order of events does 15 U.S.C. 7001(c)(1)(D)(ii) need?
- Text: the pinned (D)(ii) says that the person "again complies with subparagraph (C)". The pinned (C)(i) puts the statement of hardware and software requirements "prior to consenting". The pinned text states no time for the new confirmation in relation to the next electronic record.
- Code: the rules test only that each of the two dates is on or before the next electronic record.
- Specification: the requirement needs a new confirmation on or after the date of the change and after the revised statement. The requirement now has the authority 15 U.S.C. 7001(c)(1)(C)(i). A confirmation before the change or before the revised statement gives `not_satisfied`. The same day with no recorded order gives `unable_to_determine`.
- Reading for counsel: the rule "on or before the date of the next electronic record" is a reading of the institution. The pinned text states no time for the revised statement or for the new confirmation. The specification keeps the reading for ESIGN-CHANGE-REQUIREMENTS-STATEMENT and ESIGN-CHANGE-NEW-DEMONSTRATION. A date that is the same as the date of the next electronic record, with no recorded order, gives `unable_to_determine`.
- Facts that record the order: a `time` on each item of `electronic_records`, on the consent, on each confirmation and on the revised statement, or one order flag, for example `statement.given_before_consent`. A date alone records no order within a day.
- Decision: the same-day answer of ESIGN-F03 applies to these rules.

## ESIGN-CONSENT-AFFIRMATIVE: an exempt record

Kind: gap
Status: open

- Question (ESIGN-F05): does a case record that a regulation exempts a required record from the consent provision?
- Text: 12 CFR 1002.4(d)(2) is now pinned (`compliance_mcp/esign/pack/sources/12-cfr-1002-4.xml`): "Where the disclosures under §§ 1002.5(b)(1), 1002.5(b)(2), 1002.5(d)(1), 1002.5(d)(2), 1002.13, and 1002.14(a)(2) accompany an application accessed by the applicant in electronic form, these disclosures may be provided to the applicant in electronic form on or with the application form, without regard to the consumer consent or other provisions of the E-Sign Act."
- Not pinned: 15 U.S.C. 7004(d)(1). The audit report quotes it: "A Federal regulatory agency may, ... by regulation or order ..., exempt without condition a specified category or type of record from the requirements relating to consent in section 7001(c) of this title". The plan gives no URL for 7004. Not pinned: 12 CFR 1026.17(a)(1). The statement of the report about Regulation Z is from knowledge, and the auditor did not fetch the text (HTTP 429). It stays an open question.
- Code: the schema has no exemption fact on a record. An appraisal notice with an online application, recorded as `required_record: true` and `electronic_only: true`, gives ESIGN-CONSENT-AFFIRMATIVE `not_satisfied` and Covered / Non-Compliant (audit probe P14).
- Answer: yes, for 12 CFR 1002.4(d)(2). The specification and the evaluator add an exemption fact on a record, and a rule does not count a record that the case records as exempt. A fact that is not recorded means not exempt. 15 U.S.C. 7004(d)(1) and 12 CFR 1026.17(a)(1) stay in this entry as gaps. The owner accepted this default on 2026-12-11.
- Evidence: audit report finding ESIGN-F05.
- Specification: the term "exempt record", the authority 12 CFR 1002.4(d)(2) of ESIGN-CONSENT-AFFIRMATIVE, and two "Out of scope" lines (7004(d)(1) with 1026.17(a)(1), and the notices of 7003(b)(2)(B)) point to this entry. Probe P14 gives `satisfied` when the case records the appraisal notice as exempt.
- Receipt facts (ESIGN-F18): the specification reads the receipt facts of each record, and `consent.given` means a consent to the use of that record. The schema has one `receipt_acknowledgment` for the loan, so the evaluator step `e04-record-facts` moves the two facts to the record items. Whether a record is inside the scope of the consent stays a fact that a person judges. The sample case of `sample_loan.json` reaches ESIGN-COVERAGE only (`electronic_record_used: false`). A sample case that reaches the consent rules is a change of that shared file, and plan `regaudit` decides it.
- Open for counsel: confirm that the list of exempt disclosures of 1002.4(d)(2) is complete for this regime, and say whether 7004(d)(1) and 1026.17(a)(1) need a pin.

## Texts that the pack does not pin: 15 U.S.C. 7003 and 12 CFR part 609

Kind: gap
Status: deferred

- Question (ESIGN-F06): does the regime pin 15 U.S.C. 7003, 12 CFR 609.945 and 12 CFR 609.950?
- Answer: no. This entry records them as gaps. The specification gets an "Out of scope" line for the notices of 7003(b)(2)(B) (step `s05-scope-and-exemptions`). The owner accepted this default on 2026-12-11.
- Not pinned, quotes of the audit report:
  - 15 U.S.C. 7003(a)(3): "The provisions of section 7001 of this title shall not apply to a contract or other record to the extent it is governed by— ... (3) the Uniform Commercial Code, as in effect in any State, other than sections 1–107 and 1–206 and Articles 2 and 2A." A security agreement under Article 9 is an example. ESIGN-RECORD-RETAINABLE has no fact for it.
  - 15 U.S.C. 7003(b)(2)(B): notices of "default, acceleration, repossession, foreclosure, or eviction, or the right to cure, under a credit agreement secured by ... a primary residence of an individual". These notices come after origination.
  - 12 CFR 609.945: "Records stored electronically must be accurate, accessible, and reproducible for later reference."
  - 12 CFR 609.950(a): "E-commerce transactions require the agreement of all parties when you do business."
  - 12 CFR 609.950(b) and (c): see "ESIGN-COVERAGE: no exemption for an agricultural or business purpose".
- Source of 12 CFR 609.950: the eCFR of 2026-12-09 holds it. The text of 88 FR 85825 (the FCA final rule of 2023-12-11) prints part 609 with 609.905 to 609.945 only.
- Open for counsel: confirm that 12 CFR 609.945 gives the duty that ESIGN-RECORD-RETAINABLE takes from 7001(e) (see "ESIGN-RECORD-RETAINABLE: the word must and the result"). With a pin of the two sections, 609.945 becomes a second authority of that rule.

## ESIGN-CONSENT-AFFIRMATIVE: a loan with two or more consumers

Kind: gap
Status: open

- Question (ESIGN-F07): does a case hold one consumer, or one entry for each consumer of a joint loan?
- Text: the pinned 15 U.S.C. 7001(c)(1)(A) puts the condition on the consumer who gets the record: "the consumer has affirmatively consented to such use and has not withdrawn such consent".
- Code: The evaluator decides each consent rule for each listed consumer. The rule result gives the IDs of the consumers with the worst outcome. A missing consumer fact gives its list index.
- Specification: Scope and Terms say that a case holds the consent facts of each consumer to whom the lender gave a required record only in electronic form. The fact `electronic_recipient_count` records the number. The list `consumers` has one entry for each consumer (`id`, `consent`, `statement`, `hardware_statement`, `withdrawal`, `change`), and a record has `recipients`. A record with no `recipients` counts for each consumer. The single objects stay valid for one consumer. Each rule that reads them is decided for each consumer, and the worst outcome is the outcome of the rule (order: `not_satisfied`, `review_required`, `unable_to_determine`, `satisfied`, `does_not_apply`). ESIGN-CONSENT-AFFIRMATIVE states the outcome for two consumers of whom one did not consent (`not_satisfied`) and for a case with no recorded count (`unable_to_determine`). An "Out of scope" line points here for the choice of the consumer who gets a record.
- Input consistency: Duplicate consumer IDs, a count that disagrees with the list, or a required electronic-only record that names a consumer absent from the list leave the recipient count unresolved. A recorded consent failure still decides the rule.
- Answer: a list. A case holds the consent facts of each consumer to whom the lender gave a required record only in electronic form. The worst outcome of a consumer is the outcome of the rule. When the number of these consumers is not recorded, ESIGN-CONSENT-AFFIRMATIVE gives `unable_to_determine`. Other law decides which consumer of a joint loan gets a record. Decided by the plan author for the owner on 2026-12-11; counsel must confirm.
- Basis:
  1. https://www.govinfo.gov/content/pkg/USCODE-2024-title15/html/USCODE-2024-title15-chap96-subchapI-sec7001.htm: 15 U.S.C. 7001(c)(1)(A), quoted above (pinned).
  2. https://www.govinfo.gov/content/pkg/CFR-2025-title12-vol9/xml/CFR-2025-title12-vol9-sec1026-17.xml: 12 CFR 1026.17(d), quoted by the plan: for a rescindable loan "the disclosures shall be made to each consumer who has the right to rescind". The pack does not pin this text.
  3. https://www.govinfo.gov/content/pkg/CFR-2025-title12-vol8/xml/CFR-2025-title12-vol8-sec1002-9.xml: 12 CFR 1002.9(f), quoted by the plan: "notification need only be given to one of them but must be given to the primary applicant where one is readily apparent". The pack does not pin this text.
  4. https://www.fdic.gov/consumer-compliance-examination-manual/x-3-electronic-signatures-global-and-national-commerce-act-e: FDIC examination manual, chapter X-3: silent on a joint loan. Each procedure tests "the consumer", for example "Determine that the consumer provides affirmative consent electronically". The pack does not pin this text.
- Confidence: medium.
- Evidence: audit report finding ESIGN-F07.
- Open for counsel: confirm that the consent of one consumer does not serve for a second consumer who gets a required record only in electronic form. No agency text that was read decides it, so the plan builds the more restrictive reading.

## ESIGN-RECORD-RETAINABLE: the word must and the result

Kind: unclear
Status: open

- Question (ESIGN-F10): does a `not_satisfied` ESIGN-RECORD-RETAINABLE give Non-Compliant or Potential Issue?
- Text: the pinned 15 U.S.C. 7001(e) says: "the legal effect, validity, or enforceability of an electronic record of such contract or other record may be denied if such electronic record is not in a form that is capable of being retained and accurately reproduced". It states a consequence ("may be denied") and no duty. The catalog says "must".
- Specification: ESIGN-RECORD-RETAINABLE has the outcomes `satisfied`, `review_required` and `unable_to_determine`. It has no outcome `not_satisfied`. A required record that the case records as not retainable gives `review_required`, and a reviewer judges if the lender gives the record again in a form that the party can keep. The old specification gave `not_satisfied` for this record. The section "Result" of the specification maps `review_required` to Potential Issue with the status Review Required. A later step changes the code, the catalog and the tests.
- Answer: Potential Issue. A required record that the case records as not retainable gives `review_required` in place of `not_satisfied`. The result is Potential Issue with the status Review Required. A result that is not recorded stays `unable_to_determine`. Decided by the plan author for the owner on 2026-12-11; counsel must confirm.
- Basis:
  1. https://www.govinfo.gov/content/pkg/USCODE-2024-title15/html/USCODE-2024-title15-chap96-subchapI-sec7001.htm: 15 U.S.C. 7001(e), quoted above (pinned).
  2. https://www.fdic.gov/consumer-compliance-examination-manual/x-3-electronic-signatures-global-and-national-commerce-act-e: FDIC examination manual, chapter X-3 (January 2014): its record procedure tests section 101(d), the records that the institution "maintains". No procedure tests 101(e). The pack does not pin this text.
  3. https://www.govinfo.gov/content/pkg/FR-2023-12-11/html/2023-27102.htm: FCA final rule, 88 FR 85825, preamble on 12 CFR 609.945: it holds "institutions accountable for records retention in general". It is a rule for stored records, not for the form that a borrower gets. The pack does not pin this text.
  4. https://www.govinfo.gov/content/pkg/CFR-2025-title12-vol9/xml/CFR-2025-title12-vol9-sec1026-17.xml: the duty to give a form that a person can keep is in other law, for example 12 CFR 1026.17(a)(1): "in writing, in a form that the consumer may keep". The pack does not pin this text.
- Confidence: medium.
- Evidence: audit report finding ESIGN-F10.
- Open for counsel: confirm that 7001(e) gives no duty of its own. A record that a consumer cannot keep can break a rule of other law (12 CFR 1026.17(a)(1), 12 CFR 1002.4(d)(1)). The regime of that law decides it.

## ESIGN-STATEMENT-PAPER-OPTION: a lender with no paper option

Kind: unclear
Status: open

- Question (ESIGN-F15): does a lender with no paper or nonelectronic option have to say so in the consent statement?
- Text: the pinned 15 U.S.C. 7001(c)(1)(B)(i)(I) says that the statement tells of "any right or option of the consumer to have the record provided or made available on paper or in nonelectronic form". The text does not say what a lender with no option states.
- Code: the rule has two values. A reviewer who records `states_paper_option: false` for a lender with no option gets `not_satisfied`. The schema field has no description.
- Answer: yes, the more restrictive reading. The rule keeps two values. The description of `states_paper_option` says that a lender with no paper option records `true` only when the consent statement says that no such option exists. Decided by the plan author for the owner on 2026-12-11; counsel must confirm.
- Basis:
  1. https://www.govinfo.gov/content/pkg/USCODE-2024-title15/html/USCODE-2024-title15-chap96-subchapI-sec7001.htm: 15 U.S.C. 7001(c)(1)(B)(i)(I), quoted above (pinned).
  2. https://www.govinfo.gov/content/pkg/FR-2001-10-22/html/01-26305.htm: FCA proposed rule, 66 FR 53348 (2001-10-22), preamble, on the customers of a System institution: "A customer may always choose to receive paper copies." The pack does not pin this text.
- Confidence: medium.
- Evidence: audit report finding ESIGN-F15.
- Open for counsel: confirm what a lender with no paper option states. The FCA text of 2001 is the preamble of a proposed rule, and the FCA removed its E-SIGN summary sections from part 609 in 2025.

## Result: an unknown coverage with a recorded failure

Kind: unclear
Status: open

- Question (ESIGN-F16, probe P7): what is the result when ESIGN-COVERAGE is `unable_to_determine` and a rule is `not_satisfied`?
- Text: no regulation text. The specification does not state how the outcomes of the rules give the classification, the status and the compliance result. The code decides it, and it gives Unable To Determine. The FCRA evaluator of this repository gives Non-Compliant in the same position.
- Answer: Potential Issue with the status Unable To Determine (suite convention S-1 of plan `regaudit`). A recorded failure is a violation only when the record shows that the regime covers the transaction. The owner accepted this default on 2026-12-11.
- Specification: the section "Result" states the mapping. It replaces the old mapping, which the code held and the specification did not state: "Unable To Determine for the classification, the status and the result when ESIGN-COVERAGE is `unable_to_determine`, also when a rule is `not_satisfied`". The new mapping follows suite convention S-1: a recorded failure with unknown coverage is Potential Issue with the status Unable To Determine. A `review_required` rule with no `not_satisfied` rule gives Potential Issue with the status Review Required. Suite convention S-3 does not apply, because each requirement has the mark V and the basis `regulatory`. A later step changes the code.
- Evidence: audit report finding ESIGN-F16, probe P7.
- Open for counsel: none.

## Cites that name a parent clause

Kind: gap
Status: applied

- Question (ESIGN-F13): do six requirements cite the subclause that holds the duty?
- Text: the pinned 15 U.S.C. 7001(c)(1)(B)(i) has "(I) any right or option ..." and "(II) the right of the consumer to withdraw ...". (B)(iv) has "(I) how, after the consent ..." and "(II) whether any fee will be charged". (D)(i) has "(I) the revised hardware and software requirements ..." and "(II) the right to withdraw consent without the imposition of any fees ...".
- Specification: ESIGN-STATEMENT-PAPER-OPTION cites (B)(i)(I). ESIGN-STATEMENT-WITHDRAWAL-RIGHT cites (B)(i)(II). ESIGN-STATEMENT-PAPER-COPY cites (B)(iv)(I). ESIGN-STATEMENT-PAPER-COPY-FEE cites (B)(iv)(II). ESIGN-CHANGE-REQUIREMENTS-STATEMENT cites (D)(i)(I). ESIGN-CHANGE-WITHDRAWAL-TERMS cites (D)(i)(II). Each quote is the text of its subclause.
- Evidence: audit report finding ESIGN-F13.
