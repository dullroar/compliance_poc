---
gist: "Read me when: you review the gaps and open questions of the E-SIGN consumer consent regime."
---

# ESIGN regime specification issues

An entry with the status `open` is a change that a later step must make. An entry with the status `deferred` is a duty or a question that this plan does not add to the evaluator.

## ESIGN-COVERAGE: no exemption for an agricultural or business purpose

Kind: gap
Status: deferred

- Text: 15 U.S.C. 7001(c)(1) covers information that a law requires "to a consumer in writing". The pinned section has no exemption for a loan for an agricultural or business purpose.
- Code: no code yet.
- Specification: ESIGN-COVERAGE does not remove a loan because of its purpose. It reads whether the case records that a recipient is a consumer. When that is not recorded, the outcome is `unable_to_determine`. Open question: does the institution treat a borrower on an agricultural loan as a consumer?

## Definitions in 15 U.S.C. 7006 are not pinned

Kind: gap
Status: deferred

- Text: the pinned section uses "consumer", "electronic record", "electronic signature" and "transaction". It does not define them. 15 U.S.C. 7006 is not pinned.
- Code: no code yet.
- Specification: no requirement from 7006. The case states whether a recipient is a consumer and whether a record is electronic. To add: the text of 15 U.S.C. 7006, and then a definition of a consumer that ESIGN-COVERAGE can test.

## ESIGN-COVERAGE: interstate or foreign commerce

Kind: unclear
Status: deferred

- Text: 15 U.S.C. 7001(c)(1) covers a transaction "in or affecting interstate or foreign commerce". The pinned section does not say when a loan has this property.
- Code: no code yet.
- Specification: a transaction counts as in commerce unless the case records that it is not. This is the more restrictive reading.

## ESIGN-CONSENT-NOT-WITHDRAWN: no value for the reasonable period

Kind: gap
Status: deferred

- Text: 15 U.S.C. 7001(c)(4) says that a withdrawal "shall be effective within a reasonable period of time after receipt". It states no number of days. The pack has no institution policy file with a value.
- Code: no code yet.
- Specification: no pack value. The rule gives `review_required` between receipt and effect. To add: a policy file with the number of days of the institution, and a requirement with the mark P or S.

## No institution policy file

Kind: gap
Status: deferred

- Text: the step permits institution policy requirements. The pack manifest lists no policy source.
- Code: no code yet.
- Specification: all requirements are regulatory.

## ESIGN-RECORD-RETAINABLE reaches more than consumer records

Kind: unclear
Status: deferred

- Text: 15 U.S.C. 7001(e) covers a contract or record of a transaction that a law requires in writing. It does not say "consumer".
- Code: no code yet.
- Specification: this regime is about consumer consent, so the evaluator gives the rule only when ESIGN-COVERAGE is not `does_not_apply`. A loan to a person who is not a consumer gets no check of (e). Open question: must the evaluator check (e) for each loan with an electronic record?

## Preservation of the content and time of disclosures

Kind: gap
Status: deferred

- Text: 15 U.S.C. 7001(c)(2)(A) says that the subchapter does not affect "the content or timing of any disclosure or other record" under other law.
- Code: no code yet.
- Specification: no requirement. The text gives no duty of its own. The regime of each other law tests its content and time.

## Effect of no electronic consent on a contract

Kind: gap
Status: deferred

- Text: 15 U.S.C. 7001(c)(3) says that a contract is not denied effect solely because of the failure under paragraph (1)(C)(ii).
- Code: no code yet.
- Specification: no requirement. The validity of a contract is out of scope. ESIGN-ACCESS-DEMONSTRATION tests only the duty for the required record.

## Records retention

Kind: gap
Status: deferred

- Text: 15 U.S.C. 7001(d) permits electronic retention of contracts and records, with conditions of accuracy and access for the period that other law requires.
- Code: no code yet.
- Specification: no requirement. Record retention after the loan closes is out of scope. A change of the hardware or software requirements after closing is also out of scope.

## Validity, signature and agency provisions

Kind: gap
Status: deferred

- Text: 15 U.S.C. 7001(a), (b), (g), (h), (i) and (j) cover legal effect of electronic form, no requirement to agree to electronic records, notarization, electronic agents and insurance.
- Code: no code yet.
- Specification: no requirement. These are rules of validity or of insurance. A loan file at origination shows no duty of this regime from them. The right in (b)(2) not to agree shows in a loan file as a consent, which ESIGN-CONSENT-AFFIRMATIVE tests.

## Proximity of posted notices

Kind: gap
Status: deferred

- Text: 15 U.S.C. 7001(f) keeps the proximity that other law requires for a posted notice.
- Code: no code yet.
- Specification: no requirement. It is not a duty about one loan file.

## Student loans and government guaranteed loans

Kind: gap
Status: deferred

- Text: the Effective Date note of 15 U.S.C. 7001 has later start dates for record retention, certain guaranteed loans and student loans. All of these dates are before 2002.
- Code: no code yet.
- Specification: no requirement. A loan at origination today is after each date. ESIGN-COVERAGE reads only the date of an earlier consent.
