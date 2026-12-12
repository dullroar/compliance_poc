---
gist: "Read me when: you change the ECOA evaluator to follow its specification, or you review the gaps and open questions of the ECOA regime."
---

# ECOA regime specification issues

An entry with the status `open` is a change that the code step must make. An entry with the status `deferred` is a duty or a question that this plan does not add to the evaluator.

## ECOA-ADVERSE-ACTION catalog citation

Kind: error
Status: applied

- Text: 12 CFR 1002.2(c) defines adverse action. 12 CFR 1002.9(a)(1) sets the notification periods.
- Code: the evaluator messages cite 1002.2(c). The template catalog cites 12 CFR 1002.9(a)(1).
- Specification: the citations are the paragraphs of 1002.2(c) and 1002.9(a)(1)(iv). The catalog must use them.

## ECOA catalog citations

Kind: error
Status: applied

- Text: see each requirement.
- Code: the catalog entries cite fewer or wider paragraphs than the requirements. For example, ECOA-SPOUSE-SIGNATURE cites 12 CFR 1002.7(d).
- Specification: each catalog `cite` is the citations of its requirement, joined with "; ".

## ECOA-ADVERSE-ACTION incomplete application

Kind: error
Status: applied

- Text: a refusal to grant credit as requested is adverse action (1002.2(c)(1)(i)). The exclusions in 1002.2(c)(2) do not include an incomplete application.
- Code: a closed incomplete application is adverse action only if an action notice was sent. So a missing notice removes the duty.
- Specification: a closed incomplete application is adverse action. ECOA-NOTICE-CONTENT tests the notice of incompleteness if no action notice was sent. If the case records that neither notice was sent, the outcome is `not_satisfied`. If the notice facts are not recorded, the outcome is `unable_to_determine`.
- Open question: 1002.9(c)(2) ends the duty when the applicant does not respond. The text does not say whether that closing is adverse action.
Decision (orchestrator, owner direction 2026-12-10): the closing is adverse action. A notice of incompleteness with all the items of 1002.9(c)(2) is sufficient, and no second notice is due when the applicant does not respond.
- Question (plan `regaudit-ecoa`, question 3, ECOA-F16): is an application closed as incomplete adverse action?
- Decision: yes. The owner decision of 2026-12-10 is confirmed. A closed incomplete application is treated as adverse action. A notice of incompleteness that conforms to 1002.9(c)(2) and is in time ends the duty to notify when the applicant does not respond. The specification states this reading with its basis. The rule message does not say that 1002.2(c) defines it.
- Basis (1): https://www.ecfr.gov/api/versioner/v1/full/2026-10-07/title-12.xml?part=1002&section=1002.9 - pinned text. 1002.9(a)(1)(ii) names the case and the exception: "30 days after taking adverse action on an incomplete application, unless notice is provided in accordance with paragraph (c) of this section".
- Basis (2): https://www.ecfr.gov/api/versioner/v1/full/2026-12-09/title-12.xml?part=1002&appendix=Supplement%20I%20to%20Part%201002 - official interpretation, comment 9(a)(1)-3. The creditor may deny the application and give incompleteness as the reason, or may give a notice of incompleteness.
- Basis (3): https://files.consumerfinance.gov/f/documents/cfpb_ecoa-narrative-and-procedures_2026-07.pdf - CFPB, ECOA examination procedures, July 2026 (PDF, not pinned). A creditor may not have to notify of adverse action when the application was incomplete and the creditor sent a notice of incompleteness.
- Basis (4): https://www.ecfr.gov/api/versioner/v1/full/2026-12-09/title-12.xml?part=1003&appendix=Supplement%20I%20to%20Part%201003 - Regulation C, comment 4(a)(8)(i)-6. It gives the closing its own report name, "file closed for incompleteness".
- Confidence: medium. Counsel must confirm the name only. With the other reading, ECOA-ADVERSE-ACTION gives `does_not_apply` for a closing after a conforming notice of incompleteness, and no notice outcome changes.
- Decided by the plan author for the owner on 2026-12-11; counsel must confirm.
- Specification (revision 4, step s03): ECOA-ADVERSE-ACTION states the confirmed reading and quotes comment 9(a)(1)-3 of Supplement I. The text says that counsel must confirm the reading. The code message step removes the claim that 1002.2(c) defines the closing.

## ECOA-NOTICE-TIMING notice recorded as not sent

Kind: error
Status: applied

- Text: a creditor shall notify the applicant within the period (1002.9(a)(1)).
- Code: if no notice was sent, the timing rules give `unable_to_determine`, also after the period ended.
- Specification: if the case records that no notice was sent and the review date is after the last day, the outcome is `not_satisfied`. This applies to both timing rules. For a closed incomplete application, both notices must be recorded as not sent.

## ECOA-NOTICE-TIMING large business with no notification due

Kind: error
Status: applied

- Text: a withdrawal, a refusal that the law requires and a credit type that is not offered need no notification (1002.9(a)(1), 1002.2(c)(2)(iv) and (v)).
- Code: for business credit with more than $1 million revenue, the outcome is `review_required` for each decision type.
- Specification: these three decision types give `does_not_apply` first.

## ECOA-NOTICE-CONTENT small-volume creditor

Kind: unclear
Status: applied

- Text: oral notifications satisfy the requirements of the section for a creditor with no more than 150 applications (1002.9(d)). The text does not say that the content items stop applying.
- Code: the outcome is `does_not_apply`, and ECOA-REASONS-SPECIFIC does not run.
- Specification: the more restrictive reading. Writing is not required. Each content item and the specific-reasons rule still apply.

## ECOA-NOTICE-CONTENT written notice of incompleteness

Kind: gap
Status: applied

- Text: the creditor shall send a written notice of incompleteness (1002.9(c)(2)).
- Code: the input has no fact for whether the notice of incompleteness was written.
- Specification: the notice must be in writing, except for a small-volume creditor. The code step adds the fact `incompleteness_notice.written`. Not recorded gives `unable_to_determine`.

## ECOA-NOTICE-CONTENT large business with no notice

Kind: error
Status: applied

- Text: a business with more than $1 million revenue gets a notification within a reasonable time, orally or in writing (1002.9(a)(3)(ii)(A)).
- Code: if no notice was sent, the outcome is `not_satisfied` before the code looks at the business revenue.
- Specification: the outcome is `review_required`.

## ECOA-NOTICE-CONTENT small business exceptions

Kind: gap
Status: open

- Text: for a business with $1 million revenue or less, the action statement can be oral, the right to reasons can be disclosed at application, and a telephone application permits oral statements (1002.9(a)(3)(i)(A) to (C)).
- Code: the full written content test applies. The input has no facts for these exceptions.
- Specification: the more restrictive reading, as the code does.
- Audit (2026-12-11, class 3): each wrong answer now. 1002.2(g) makes agricultural credit business credit, so the exceptions are the usual case of an ACA. An oral statement of action that (A) permits gives `not_satisfied` and Non-Compliant. A `business_revenue_over_1m` that is not recorded is read as "not over".
- Decision (plan `regaudit-ecoa`, question 2, accepted by the owner on 2026-12-11): the evaluator applies the small business rules of 1002.9(a)(3)(i)(A) to (C). Revenue that is not recorded gives `unable_to_determine`. With the answer "no", the small business items leave the specification and the scope note names the exception as not tested.
- Counsel must confirm.
- Specification (revision 4, step s07): ECOA-NOTICE-CONTENT applies 1002.9(a)(3)(i)(A) to (C) to business credit with revenue of $1 million or less, with the quote of 1002.2(g). The input gets the facts `notice.right_disclosed_at_application` and `application_by_telephone_only`. An oral statement of action is not a failure under (A). `business_revenue_over_1m` not recorded gives `unable_to_determine` (probes P5 and P5b). Trade credit, factoring and similar credit stay in the deferred entry below. The code, the schema and the tests are not changed yet.
- Evaluator (plan `regaudit-ecoa`, step e06, evaluator 0.2.6): the code, the schema and the tests apply (A) to (C) and the right-to-reasons disclosure items (probes P5, P5b, P22). Oral notice under (A) is permitted for the whole notice, the more permissive of the two readings of "the statement of the action taken"; the other items stay. The timing rule does not read `business_revenue_over_1m` that is not recorded; a later step can decide that.

## ECOA-NOTICE-CONTENT and ECOA-NOTICE-TIMING trade credit and factoring

Kind: gap
Status: deferred

- Text: trade credit, credit incident to a factoring agreement and similar business credit use the rules for large businesses (1002.9(a)(3)(ii)).
- Code: the input has no fact for these credit types.
- Specification: the evaluator applies the stricter rules unless the revenue is more than $1 million.
- Audit (2026-12-11, class 2): the text is clear. The change needs one fact, or an out-of-scope line if the institution confirms that it does not offer these credit types. The entry stays deferred in this plan.

## ECOA-REASONS-SPECIFIC reasons basis not recorded

Kind: error
Status: applied

- Text: the notice must contain specific reasons or a disclosure of the right to them (1002.9(a)(2)).
- Code: if `notice.reasons_basis` is not recorded, ECOA-REASONS-SPECIFIC does not run. Silence then looks like compliance.
- Specification: the outcome is `unable_to_determine`.

## ECOA-NOTICE-RECIPIENT only for adverse action

Kind: error
Status: applied

- Text: the rule for multiple applicants applies to a notification of an application, not only to adverse action (1002.9(f)).
- Code: the rule runs only for adverse action.
- Specification: the rule runs for each notification of action taken that was sent.

## ECOA-NOTICE-RECIPIENT facts

Kind: unclear
Status: open

- Text: the duty applies where a primary applicant is readily apparent (1002.9(f)).
- Code: the input has no fact for this. If `joint_application` is not recorded, the rule does not run.
- Specification: a primary applicant is assumed to be apparent. A missing `joint_application` means one applicant. A reviewer must confirm both.
- Audit (2026-12-11, class 3): a `joint_application` that is not recorded gives no rule result, and the record can be Compliant. That is compliance from silence. Not recorded must give `unable_to_determine`.
- Specification (revision 4, step s07): ECOA-NOTICE-RECIPIENT gives `unable_to_determine` when `joint_application` is not recorded and a notification was sent (probe P19). The reviewer note stays: a primary applicant is assumed to be readily apparent. The code and the tests are not changed yet.

## ECOA-MARITAL-INQUIRY facts not recorded

Kind: error
Status: applied

- Text: see 1002.5(d)(1).
- Code: if `marital_status_inquiry` has no `asked` value, the outcome is `does_not_apply`. If `terms_valid` is not recorded, the outcome is `satisfied`.
- Specification: both give `unable_to_determine`.

## ECOA-MARITAL-INQUIRY terms in a community property state

Kind: unclear
Status: applied

- Text: the three permitted terms are stated for applications other than individual unsecured credit. The text does not state them for the community property exception.
- Code: `terms_valid: false` gives `not_satisfied` for each credit type.
- Specification: the more restrictive reading. Each permitted inquiry must use only the three terms, and the case must record that.
- Question (plan `regaudit-ecoa`, question 5, shared with VMI-F18): which reading of 1002.5(d)(1) do ECOA and VMI share for individual unsecured credit in a community property state?
- Decision: the inquiry is permitted, and each permitted inquiry uses only the terms married, unmarried and separated. ECOA-MARITAL-INQUIRY keeps its outcomes and gets the quote of 1002.2(u), which defines marital status with these three terms for the whole part. The text of 1002.5(d)(1) states the three terms only for other credit, so this is the more restrictive reading.
- Basis (1): https://www.ecfr.gov/api/versioner/v1/full/2026-10-07/title-12.xml?part=1002&section=1002.2 - pinned text, 1002.2(u): "Marital status means the state of being unmarried, married, or separated, as defined by applicable state law."
- Basis (2): https://www.ecfr.gov/api/versioner/v1/full/2026-12-09/title-12.xml?part=1002&appendix=Supplement%20I%20to%20Part%201002 - official interpretation, comment 5(d)(1)-1. It is the only comment on the paragraph, and it is about indirect disclosure. It does not widen the terms.
- Basis (3): https://www.ecfr.gov/api/versioner/v1/full/2026-12-09/title-12.xml?part=1002&appendix=Appendix%20B%20to%20Part%201002 - Appendix B, paragraph 2. Each changed model form, also the form for community property States, must include the limitation on marital status inquiries.
- Basis (4): https://files.consumerfinance.gov/f/documents/cfpb_ecoa-narrative-and-procedures_2026-07.pdf - CFPB, ECOA examination procedures, July 2026 (PDF, not pinned). Items 11 and 12 test the three terms only for applications other than individual unsecured credit, so the examiner text does not state this reading.
- Confidence: medium. Counsel must confirm that the three terms bind a permitted inquiry for individual unsecured credit. With the other reading, ECOA-MARITAL-INQUIRY does not test the terms in that one case.
- Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

## ECOA-SPOUSE-SIGNATURE required not recorded

Kind: error
Status: applied

- Text: see 1002.7(d)(1).
- Code: if `spouse_signature` has no `required` value, the outcome is `does_not_apply`.
- Specification: the outcome is `unable_to_determine`.

## ECOA-SPOUSE-SIGNATURE state law flag

Kind: unclear
Status: open

- Text: the signature for state law is for secured credit, and only on an instrument that is necessary to reach the security (1002.7(d)(4)). Unsecured credit has other conditions (1002.7(d)(2) and (3)).
- Code: the flag `signature_required_by_state_law_to_reach_collateral` gives `does_not_apply`. The input does not say which instrument was signed or which state law applies.
- Specification: the flag means that the case meets 1002.7(d)(4). A reviewer must confirm the law and the instrument.
- Audit (2026-12-11, class 3): the flag alone gives `does_not_apply` and Compliant. The case has no fact that the credit is secured and no fact for the instrument. 1002.7(d)(4) permits the signature only for secured credit and only on the instrument that makes the security available.
- Specification (revision 4, step s05): ECOA-SPOUSE-SIGNATURE gets the facts `spouse_signature.credit_secured` and `spouse_signature.signed_only_instrument_to_reach_collateral`. The flag gives `does_not_apply` only when both facts are recorded true. Each fact not recorded, with the flag true, gives `unable_to_determine`. Recorded false in one fact removes the exception, and the other tests of the rule decide. The unsecured cases of 1002.7(d)(2) and (3) are not tested. Code and tests follow this (step e05).

## ECOA-SPOUSE-SIGNATURE additional party

Kind: gap
Status: open

- Text: a creditor can request an additional party, but must not require that the spouse be that party (1002.7(d)(5) and (6)).
- Code: if the applicant did not qualify alone, the outcome is `satisfied`.
- Specification: as the code. The case has no fact for whether the creditor required the spouse.
- Audit (2026-12-11, class 3): 1002.7(d)(5) says that the creditor shall not require that the spouse be the additional party. The fact is absent, so the outcome must be `unable_to_determine`, not `satisfied`.
- Specification (revision 4, step s05): ECOA-SPOUSE-SIGNATURE gets the fact `spouse_signature.spouse_required_as_additional_party`. When the applicant did not qualify alone and the signer is not a joint applicant: recorded true gives `not_satisfied`, recorded false gives `satisfied`, not recorded gives `unable_to_determine`. Code and tests follow this (step e05).

## ECOA-AGE-PUBLIC-ASSISTANCE use not recorded

Kind: error
Status: applied

- Text: see 1002.6(b)(2).
- Code: if one of `age_use` or `public_assistance_use` is not recorded, the outcome is `not_satisfied`.
- Specification: the outcome is `unable_to_determine`, unless the other use is not permitted.

## ECOA-NOTICE-TIMING withdrawal of an approved application

Kind: gap
Status: open

- Text: a creditor can treat an approved application as withdrawn if the applicant was expected to inquire and did not within 30 days (1002.9(e)).
- Code: no rule and no fact.
- Specification: the more restrictive reading. The notification period applies.
- Audit (2026-12-11, class 2): 1002.9(e) is clear. No notification is due when the parties expected an inquiry and the applicant did not inquire in 30 days. Today an approval with no notice gives `not_satisfied`.
- Question (plan `regaudit-ecoa`, question 4): does the evaluator apply 1002.9(e)?
- Decision: yes. ECOA-NOTICE-TIMING gets the facts `status_inquiry.contemplated` and `status_inquiry.applicant_inquired`. An approval with no notice in time gives `does_not_apply` when the parties contemplated an inquiry and the applicant did not inquire within 30 days after applying. A fact that is not recorded gives `unable_to_determine`.
- Basis (1): https://www.ecfr.gov/api/versioner/v1/full/2026-10-07/title-12.xml?part=1002&section=1002.9 - pinned text, 1002.9(e): "the creditor may treat the application as withdrawn and need not comply with paragraph (a)(1) of this section".
- Basis (2): https://files.consumerfinance.gov/f/documents/cfpb_ecoa-narrative-and-procedures_2026-07.pdf - CFPB, ECOA examination procedures, July 2026 (PDF, not pinned), item 40a. The exception holds when the parties contemplated that the applicant would inquire about the status, the application was approved, and the applicant failed to inquire within 30 days.
- Confidence: high. Counsel must confirm that the date of applying in 1002.9(e) is the date of receipt of the application.
- Decided by the plan author for the owner on 2026-12-11; counsel must confirm.
- Specification (revision 4, step s02): ECOA-NOTICE-TIMING quotes 1002.9(e) and holds the table of outcomes. Only `approved_as_requested` with no notice in time uses the two facts. `contemplated` true and `applicant_inquired` false, with the 30 days ended after `application_received_date`, give `does_not_apply`. One fact not recorded gives `unable_to_determine` and names the missing fact. `contemplated` false or `applicant_inquired` true keeps the usual outcome. A notice in time is `satisfied` with no use of the facts. The code and the tests are not changed yet.

## ECOA third-party applications

Kind: gap
Status: deferred

- Text: when an applicant accepts credit from one creditor through a third party, the other creditors need not notify. A notice by a third party must identify each creditor (1002.9(g)).
- Code: no rule and no fact.
- Specification: not decided.

## ECOA statement of reasons on request

Kind: gap
Status: deferred

- Text: a requested statement of reasons is due within 30 days if requested within 60 days. Oral reasons can need written confirmation (1002.9(a)(2)(ii)). Large business applicants can request written reasons (1002.9(a)(3)(ii)(B)).
- Code: no rule and no fact. The pack value `reasons_request_days` is not used.
- Specification: ECOA-NOTICE-CONTENT tests only the disclosure of the right.
- Audit (2026-12-11, class 2): 1002.9(a)(2)(ii) and (a)(3)(ii)(B) give the terms. The statement is due within 30 days of a request made within 60 days. A large business applicant makes a written request. The rule needs the request date and the statement date. The content of the disclosure is ECOA-F06 (see "ECOA-NOTICE-CONTENT right to reasons disclosure"). The entry stays deferred in this plan.

## ECOA oral request for information

Kind: gap
Status: open

- Text: after an oral request for information, if the application stays incomplete, the creditor shall send a notice (1002.9(c)(3)). Notice of incompleteness applies to matters that an applicant can complete (1002.9(c)(1)).
- Code: no fact for an oral request or for who can complete the matter. The timing rule uses the date of receipt.
- Specification: as the code, which is the earlier and stricter start date.
- Audit (2026-12-11, class 3): the receipt date is not always the stricter reading. 1002.9(c)(1) applies only to "matters that an applicant can complete", and 1002.9(a)(1)(ii) starts at the adverse action. The evaluator contradicts itself on this path (ECOA-F03).
- Question (plan `regaudit-ecoa`, question 1, ECOA-F03, ECOA-F05): on an application that never became complete, when does the 30-day period start for an action notice: on receipt of the application (1002.9(c)(1)) or on the date of the adverse action (1002.9(a)(1)(ii))?
- Decision: both periods apply, and no case gives `review_required`. When the application is incomplete on matters that the applicant can complete, a conforming action notice or notice of incompleteness is due within 30 days after receipt (1002.9(c)(1)), and an oral request does not extend this period. An action notice is also due within 30 days after the adverse action (1002.9(a)(1)(ii)). The new fact `incomplete_matters_applicant_can_complete` selects the receipt period. Not recorded gives `unable_to_determine` when the notice is in time by one period only.
- Basis (1): https://www.ecfr.gov/api/versioner/v1/full/2026-10-07/title-12.xml?part=1002&section=1002.9 - pinned text. 1002.9(c)(1): "Within 30 days after receiving an application that is incomplete regarding matters that an applicant can complete, the creditor shall notify the applicant either". 1002.9(a)(1)(ii): "30 days after taking adverse action on an incomplete application, unless notice is provided in accordance with paragraph (c)".
- Basis (2): https://www.ecfr.gov/api/versioner/v1/full/2026-12-09/title-12.xml?part=1002&appendix=Supplement%20I%20to%20Part%201002 - official interpretation, comment 9(c)(3)-1. After an oral request with no answer, the creditor must send a written notice within the 30-day period of 1002.9(c)(1) and (2).
- Basis (3): https://files.consumerfinance.gov/f/documents/cfpb_ecoa-narrative-and-procedures_2026-07.pdf - CFPB, ECOA examination procedures, July 2026 (PDF, not pinned), items 40b and 46. The action notice is due unless a written notice of incompleteness is provided within 30 days of receipt. Item 46 tests one of the two notices within 30 days after receipt.
- Confidence: high. Counsel must confirm that an application that is incomplete only on matters that the applicant cannot complete has the period of 1002.9(a)(1)(ii) alone.
- Decided by the plan author for the owner on 2026-12-11; counsel must confirm.
- Specification (revision 4, step s04): ECOA-NOTICE-TIMING states the receipt last day and the decision last day for `closed_incomplete` and for `denied` with no completed-application date. It holds the outcome for the fact true, false and not recorded (probes P4, P4b, P4c and P24). An oral request does not move the receipt last day, with the quote of comment 9(c)(3)-1. The code, the input schema and the tests are not changed yet.

## ECOA account action exclusions

Kind: gap
Status: deferred

- Text: a change that the applicant expressly agreed to, action for inactivity, default or delinquency, and some point-of-sale refusals are not adverse action (1002.2(c)(2)(i) to (iii)). A refusal to increase credit is adverse action (1002.2(c)(1)(iii)).
- Code: the decision type `existing_account_adverse` is always adverse action. The input has no facts for the exclusions.
- Specification: as the code. The decision type records that the action is adverse action.
- Audit (2026-12-11, class 2): 1002.2(c)(2)(i) to (iii) and (c)(1)(iii) are clear. The change needs new decision types or facts. The priority is low at origination. The entry stays deferred in this plan.

## ECOA information requests not decided

Kind: gap
Status: deferred

- Text: limits on inquiries about race, color, religion, national origin and sex (1002.5(b)), about a spouse (1002.5(c)), about alimony income (1002.5(d)(2)) and about childbearing (1002.5(d)(3)).
- Code: no rule.
- Specification: not decided.

## ECOA evaluation duties not decided

Kind: gap
Status: deferred

- Text: rules on prohibited basis, childbearing assumptions, telephone listing, income, credit history, equal standards for married and unmarried applicants (1002.6(b)(1) and (3) to (9)).
- Code: no rule.
- Specification: not decided.
- Question (plan `regaudit-ecoa`, question 6): does ECOA get a regulatory requirement for 1002.6(b)(9), the use of race, color, religion, national origin or sex in a credit transaction? VMI-USE is institution policy only.
- Decision: yes, for 1002.6(b)(9) only. The new requirement ECOA-PROHIBITED-BASIS-USE reads the recorded fact `prohibited_basis_use.considered`. Recorded true gives `not_satisfied`, or `review_required` when the case records that a law permits the use. Not recorded gives `unable_to_determine`. The rule reads a record only, so "whether unlawful discrimination occurred" stays out of scope. The other duties of this entry stay deferred.
- Specification (step s06): 1002.6(b)(9) is now the requirement ECOA-PROHIBITED-BASIS-USE in `specs/regimes/ecoa.md`. The duties of 1002.6(b)(1) and (3) to (8) stay `deferred`. VMI-USE is the policy control, and this requirement is the duty of the regulation. The code, the tests, the catalog and the prompt follow in later steps.
- Basis (1): https://www.ecfr.gov/api/versioner/v1/full/2026-10-07/title-12.xml?part=1002&section=1002.6 - pinned text, 1002.6(b)(9): "Except as otherwise permitted or required by law, a creditor shall not consider race, color, religion, national origin, or sex" in any aspect of a credit transaction.
- Basis (2): https://www.ecfr.gov/api/versioner/v1/full/2026-12-09/title-12.xml?part=1002&appendix=Supplement%20I%20to%20Part%201002 - the official interpretation has no comment on paragraph 6(b)(9), so the words of the paragraph decide.
- Confidence: high. Counsel must confirm that a use that a law permits goes to a reviewer (`review_required`) and is not a pass.
- Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

## ECOA credit extension duties not decided

Kind: gap
Status: deferred

- Text: individual accounts, designation of name, action on open-end accounts and credit insurance (1002.7(a) to (c) and (e)).
- Code: no rule.
- Specification: not decided.

## ECOA-SPOUSE-SIGNATURE one fact of two recorded

Kind: unclear
Status: applied

- Text: see 1002.7(d)(1).
- Code: if one of `applicant_qualified_alone` and `joint_applicant` is not recorded, the outcome is `unable_to_determine`, also when the other fact is enough to permit the signature.
- Specification: the text of the requirement permits `satisfied` and `unable_to_determine` for this case. The code keeps the more restrictive reading, `unable_to_determine`.

## ECOA-NOTICE-RECIPIENT counteroffer notice

Kind: gap
Status: applied

- Text: a counteroffer is a notification of action taken (1002.9(a)(1)(i), (f)).
- Code: the input had no fact for the recipient of a counteroffer notice.
- Specification: the rule runs for each notification that was sent. The code adds the fact `counteroffer.delivered_to`. Not recorded gives `unable_to_determine`.

## ECOA-NOTICE-TIMING counteroffer notice not sent

Kind: gap
Status: open

- Text: a creditor shall notify the applicant of a counteroffer within 30 days (1002.9(a)(1)(i)).
- Code: the input cannot record that no counteroffer notice was sent.
- Specification: a missing `counteroffer.notice_date` gives `unable_to_determine`.
- Audit (2026-12-11, class 3): the input cannot record that no counteroffer notice was sent. One year later the outcome is still `unable_to_determine`. The change adds `counteroffer.notice_sent` and uses the not-sent logic of the deadline rule.
- Specification (revision 4, step s07): ECOA-NOTICE-TIMING gets the fact `counteroffer.notice_sent`. Recorded false uses the same not-sent outcomes as the notice of action taken (probe P21). The code, the schema and the tests are not changed yet.

## ECOA-NOTICE-CONTENT notice not due yet

Kind: error
Status: open

- Finding: ECOA-F01.
- Text: a creditor shall notify an applicant of action taken within 30 days, or within 90 days after a counteroffer (1002.9(a)(1)). For an incomplete application, the notice is due within 30 days after receipt (1002.9(c)(1)). The creditor has the full period.
- Code: when `notice.sent` is false, ECOA-NOTICE-CONTENT gives `not_satisfied` at once, with no time condition. ECOA-NOTICE-TIMING gives `unable_to_determine` for the same record. The two rules disagree, and the result is Non-Compliant on a day when the creditor can still send the notice.
- Specification: `not_satisfied` only when the case records that no notice was sent and the review date is after the last day of the period. `unable_to_determine` when no notice was sent and the period is open, or the review date is not recorded.
- Change: step s02 of this plan changes the specification. The evaluator steps change the code and the tests.
- Specification (revision 4, step s02): ECOA-NOTICE-CONTENT states the outcome of the probes P1, P1b, P1c and P1d. The same condition holds for a closed incomplete application with neither notice sent. The last day is that of ECOA-NOTICE-TIMING, or of ECOA-NOTICE-TIMING-COUNTEROFFER for a counteroffer that is not accepted. The code and the tests are not changed yet.

## ECOA-NOTICE-TIMING-COUNTEROFFER 90 days are the last day of the creditor

Kind: error
Status: open

- Finding: ECOA-F10.
- Text: 1002.9(a)(1)(iv): "90 days after notifying the applicant of a counteroffer if the applicant does not expressly accept or use the credit offered." The 90 days limit the time in which the creditor sends the notice of adverse action.
- Code: messages and the catalog call the 90 days a response period of the applicant ("the response period passed"), and the pack key is `counteroffer_response_days`.
- Specification (revision 4, step s02): ECOA-ADVERSE-ACTION and ECOA-NOTICE-TIMING-COUNTEROFFER state that the 90 days are the last day of the notice of the creditor. They are not a response period of the applicant. The wording steps change the messages, the pack key and the catalog.

## ECOA-MARITAL-INQUIRY community property fact not recorded

Kind: error
Status: open

- Finding: ECOA-F02.
- Text: "a creditor shall not inquire about the applicant's marital status unless the applicant resides in a community property state or is relying on property located in such a state as a basis for repayment of the credit requested" (1002.5(d)(1)). The exception depends on a fact.
- Code: the specification reads an unrecorded community property fact as "no". The rule then gives `not_satisfied`. The message says that the credit is outside a community property context, and the record does not show this.
- Specification: `not_satisfied` only when `community_property` is recorded as false. Not recorded gives `unable_to_determine`, with the missing fact `marital_status_inquiry.community_property`.
- Specification (revision 4, step s05): ECOA-MARITAL-INQUIRY no longer reads an unrecorded fact as "no". The rule also defines `asked` as asked in the credit decision process (ECOA-F18), and keeps the test of the three terms for each permitted inquiry with the quote of 1002.2(u) (question 5). The code and the tests are not changed yet.

## ECOA-ADVERSE-ACTION start date of an application that never became complete

Kind: gap
Status: open

- Finding: ECOA-F03 and ECOA-F05.
- Text: 1002.9(a)(1)(ii) gives "30 days after taking adverse action on an incomplete application, unless notice is provided in accordance with paragraph (c) of this section". 1002.2(f) defines a completed application.
- Code: for the decision type `denied`, the only start date is `application_complete_date`. A denial of an application that never became complete has no such date. The outcome is `unable_to_determine` for ever, and the missing fact asks for a date that cannot exist. The combined fact name `notice.date / application_complete_date` does not name the one absent fact.
- Specification: the period of an application that never became complete starts on the decision date (1002.9(a)(1)(ii)), and the period of 1002.9(c)(1) starts on receipt. The decision of question 1 is in "ECOA oral request for information". The quote of 1002.2(f) becomes an authority.
- Also (ECOA-F03): the timing rule takes the earlier date of two notices, and the content rule tests the action notice. One notice can meet the period and the other can meet the content. For a closed incomplete application, each notice is tested as a whole. The outcome is `satisfied` only when one notice is in time and has its content.
- Also (ECOA-F04): a notice of incompleteness that is in time and has all items of 1002.9(c)(2) ends the duty when the applicant does not respond. A later closing letter is not tested as an action notice. The input gets the fact `incompleteness_notice.applicant_responded`.
- Specification (revision 4, step s03): ECOA-NOTICE-TIMING and ECOA-NOTICE-CONTENT test each notice of a closed incomplete application as a whole, and state the probes P20, P20b, P20c and P23. Recorded `applicant_responded` true makes the notice of incompleteness not sufficient. Not recorded gives `unable_to_determine` only where it changes the outcome. ECOA-ADVERSE-ACTION states the reading of the closing with the quote of comment 9(a)(1)-3 of Supplement I. The start date of an action notice on an application that never became complete is for step s04. The code and the tests are not changed yet.
- Specification (revision 4, step s04): ECOA-NOTICE-TIMING adds the quote of 1002.2(f) as an authority and states the two last days of an application that never became complete. The 1002.2 excerpt of the pack has no `end` marker, so the agent text holds 1002.2(e) to the end of the section. The code and the tests are not changed yet.
- Code (step e02): the evaluator tests each notice of a closed incomplete application as a whole, with the receipt last day and the decision last day (probes P20, P20b, P20c, P23, P24). The input has `incompleteness_notice.applicant_responded` and `incomplete_matters_applicant_can_complete`. A notice of incompleteness in time with each item and no recorded response gives `unable_to_determine`, so the tests that expected `satisfied` now record `applicant_responded` false. The step e03 does the denial with no completed-application date (P4).
- Pack (step s03): the Supplement I source has an `excerpt` of the comments on section 1002.9 only. The Scope names it as a pinned source.

## ECOA-NOTICE-CONTENT right to reasons disclosure

Kind: gap
Status: open

- Finding: ECOA-F06.
- Text: 1002.9(a)(2)(ii): "A disclosure of the applicant's right to a statement of specific reasons within 30 days, if the statement is requested within 60 days of the creditor's notification. The disclosure shall include the name, address, and telephone number of the person or office from which the statement of reasons can be obtained."
- Code: one true or false fact `reasons_or_right_disclosure`. A notice with `reasons_basis: right_disclosure` gives `satisfied` with no fact on the 30-day and 60-day terms or on the contact data.
- Specification: for `reasons_basis: right_disclosure`, the disclosure must name the 30-day and 60-day terms and the name, address and telephone number of the person or office. The input gets the facts `notice.contents.right_disclosure_terms` and `notice.contents.right_disclosure_contact`. A fact that is not recorded gives `unable_to_determine`.
- Oral reasons: the third sentence of 1002.9(a)(2)(ii) says that a creditor who gives the reasons orally shall also disclose the right to written confirmation within 30 days of the written request. Oral reasons and their written confirmation stay with the deferred entry "ECOA statement of reasons on request". This plan does not add them.
- Specification (revision 4, step s07): ECOA-NOTICE-CONTENT tests the two items for `reasons_basis: right_disclosure` (probe P22). The code, the schema and the tests are not changed yet.

## ECOA-SPOUSE-SIGNATURE joint intent not recorded

Kind: gap
Status: open

- Finding: ECOA-F07.
- Text: "A creditor shall not deem the submission of a joint financial statement or other evidence of jointly held assets as an application for joint credit" (1002.7(d)(1)).
- Code: `spouse_signature.joint_applicant: true` gives `satisfied`. The case has no fact for how joint status was established. The prohibition has no fact, no outcome and no earlier entry.
- Specification: the input gets a fact that joint intent is evidenced at application, and not only by a joint financial statement. `joint_applicant: true` with this fact not recorded gives `unable_to_determine`. Recorded false gives `not_satisfied`.
- Specification (revision 4, step s05): the fact is `spouse_signature.joint_intent_evidenced`. ECOA-SPOUSE-SIGNATURE gets the quote of 1002.2(e), which defines an applicant. Code and tests follow this (step e05).

## ECOA-AGE-PUBLIC-ASSISTANCE capacity proviso and scoring system

Kind: gap
Status: open

- Finding: ECOA-F08.
- Text: "a creditor shall not take into account an applicant's age (provided that the applicant has the capacity to enter into a binding contract)" (1002.6(b)(2)(i)). 1002.2(p)(1) lists the conditions of an empirically derived, demonstrably and statistically sound credit scoring system. 1002.2(o) defines elderly as age 62 or older.
- Code: the `age_use` enum has no value for age considered to decide the capacity to contract. The only value left is `other`, which gives `not_satisfied`, but the proviso permits that use. The value `credit_scoring_non_negative` asserts that the system meets 1002.2(p), and the specification has no fact and no quote for that.
- Specification: add the permitted use `capacity_to_contract` with the quote of 1002.6(b)(2)(i). Add the quotes of 1002.2(o) and 1002.2(p)(1) as authorities, or record that the case asserts the qualification of the system. Counsel must confirm the second choice.
- Specification (revision 4, step s05): ECOA-AGE-PUBLIC-ASSISTANCE permits the use `capacity_to_contract` (proviso of 1002.6(b)(2)(i)). It gets the quotes of 1002.2(o) and 1002.2(p)(1). The value `credit_scoring_non_negative` asserts that the system qualifies under 1002.2(p). The case does not prove it, and counsel must confirm that choice. The code and the tests are not changed yet.

## ECOA-NOTICE-RECIPIENT notice of incompleteness

Kind: unclear
Status: deferred

- Finding: ECOA-F18 (question for counsel).
- Text: 1002.9(f) says that a notification "must be given to the primary applicant where one is readily apparent". The pinned text does not say whether a notice of incompleteness is such a notification.
- Code: a joint application that got only a notice of incompleteness has no ECOA-NOTICE-RECIPIENT result.
- Specification: as the code. Counsel must decide whether 1002.9(f) applies to a notice of incompleteness. The entry stays deferred, and no step of this plan changes the rule for it.

## ECOA loan origination pointers

Kind: unclear
Status: deferred

- The step names the loan origination IDs AR-06, AR-07, DL-08, N-01, N-02, N-03 and N-10. This repository does not hold the text of those IDs.
- Code: not applicable.
- Specification: no requirement has a `los` field, because the step could not confirm that a rule is the same.

## ECOA classification, status and result not specified

Kind: gap
Status: open

- Finding: ECOA-F09. The specification had no text on `final_classification`, `determination_status` or `compliance_result`.
- Code: `CLASSIFICATION` in `rules.py` maps the decision type only. A counteroffer that the applicant did not accept keeps "Counteroffer". `determination_status` is always "Determined". `compliance_result` is Non-Compliant for any `not_satisfied` rule, also when ECOA-ADVERSE-ACTION is `unable_to_determine`.
- Specification (revision 4, step s08): the new section "Classification and result" states the mapping. A counteroffer with ECOA-ADVERSE-ACTION `applies` gets "Adverse Action Notice Required". The status is "Unable To Determine" when ECOA-ADVERSE-ACTION is `unable_to_determine`. Suite convention S-1 applies: ECOA-ADVERSE-ACTION is the coverage rule, and a `not_satisfied` notice rule with an open coverage rule gives Potential Issue. Suite convention S-3 does not apply, because each requirement has the basis `regulatory`. The old mapping was Non-Compliant for any `not_satisfied` rule, with status "Determined" in each record.
- Open: the code and the tests (probes P3 and P17) do not follow this mapping yet. A later step changes them.

## ECOA authority cites made distinct

Kind: error
Status: open

- Finding: ECOA-F13. Some requirements cite the same paragraph twice, cite a parent paragraph with the quote of its child, or lack a cite that the rule messages use.
- Specification (revision 4, step s08): ECOA-MARITAL-INQUIRY has one authority for 1002.5(d)(1), with the two sentences joined in one quote. The parent cites 1002.2(c), 1002.6(b)(2), 1002.7(d) and 1002.9(a)(1) are gone. The second sentence of the parent quote of 1002.7(d) now joins the quote of the child cite 1002.7(d)(1). ECOA-REASONS-SPECIFIC has 1002.9(a)(2)(i). ECOA-NOTICE-CONTENT has 1002.9(c)(1). ECOA-NOTICE-TIMING has 1002.2(c)(2)(iv) and (v).
- Withdrawal: the `does_not_apply` outcome of ECOA-NOTICE-TIMING for an express withdrawal has the quote of comment 9-2 of Supplement I. Section 1002.9(e) is not the authority for that outcome, because it is about an approved application.
- Open: the rule messages that cite 1002.2(c)(2)(iv)/(v), 1002.9(c)(1) and 1002.9(a)(2) are wording. A later step changes them.

## ECOA scope of other sections of part 1002

Kind: unclear
Status: deferred

- Finding: ECOA-F15.
- Text: the pack pins 1002.2, 1002.5, 1002.6, 1002.7, 1002.9 and the comments on 1002.9 of Supplement I. It does not pin 1002.4(d), 1002.12, 1002.14 or Appendix A.
- Specification (revision 4, step s08): "Out of scope" names these sections and states that the pack pins no other comment of Supplement I. The audit knows their duties from general knowledge, not from a pinned text. Counsel must confirm which of them need a regime.

## Citations in code-written wording with no authority

Kind: unclear
Status: applied

- Decision needed: for each citation, the owner of the specification must add the authority to the requirement, with a quote from a pinned source, or change the wording.
- Text: the record of a rule holds no authority for the paragraph that the wording cites. This entry makes no claim about the paragraph.
- Code: rule messages, missing-fact and validation reasons or scope notes cite: 1002.2(c) (adverse action rule); 1002.6(b)(2) (age and public assistance rule and its missing-fact reasons); 1002.9(a)(1) and section 701(a) (notice content rule); 1002.7(d) (spouse signature rule and its missing-fact reasons); 12 CFR 1002.13 (a scope note).
- Specification: no change.
- Decision (step r04): the requirement has each cited paragraph as an authority with a verified quote. The statute section 701(a) and the scope note now cite no paragraph.
