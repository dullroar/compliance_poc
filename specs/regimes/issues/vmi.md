---
gist: "Read me when: you change the VMI evaluator to follow its specification, or you review the gaps and open questions of the VMI regime."
---

# VMI regime specification issues

An entry with the status `open` is a change or a question that waits for a decision. An entry with the status `applied` is in the code. An entry with the status `deferred` is a duty or a question that this plan does not add to the evaluator.

## VMI-INQUIRY-LIMIT

Kind: gap
Status: applied

- Text: a creditor shall not inquire about race, color, religion, national origin or sex, except as permitted (12 CFR 1002.5(a) and (b)).
- Code: when collection is not required and the loan is not reportable, the record is "VMI Not Required", also when ethnicity, race or sex was requested.
- Specification: VMI-INQUIRY-LIMIT is a new requirement. The code has a case fact for each other permission (`inquiry_permissions.self_test`, `special_purpose_credit_program`, `court_or_agency_requirement` and `excluded_transaction_permission`) and a catalog entry.
- Reading: the text does not name ethnicity in 1002.5(b). The specification reads it as part of national origin.
- Open question: 1002.5(b)(2) permits an optional title on a form. The case has no fact for a title, and the rule does not test it.
Decision (orchestrator, owner direction 2026-12-10): an optional title is permitted. Whether the form says that it is optional is a review of the form, not of one loan file, so the evaluator makes no result for it.

## VMI-PERMITTED

Kind: error
Status: applied

- Text: 12 CFR 1002.5(a)(2) permits information that a regulation requires.
- Code: the message and the catalog cite 12 CFR 1003.4(a)(10), and the catalog also cites 12 CFR 1002.13(a)(1). The pack does not pin 12 CFR part 1003. 1002.13(a)(1) does not permit a collection that it does not require.
- Specification: the citation is 12 CFR 1002.5(a)(2). The text that Regulation C requires the items is not in the pinned files. The reportability is a case fact.

## VMI-PROHIBITED community property not recorded

Kind: error
Status: open

- Finding: VMI-F01.
- Question: does VMI-PROHIBITED give `unable_to_determine` when the case does not record the community property fact?
- Text: "a creditor shall not inquire about the applicant's marital status unless the applicant resides in a community property state or is relying on property located in such a state as a basis for repayment of the credit requested." (12 CFR 1002.5(d)(1)). The exception is part of the rule.
- Code: when the case is silent on the fact, the evaluator gives `not_satisfied` and "Non-Compliant", with no missing fact. The message states "outside a community property context", which the record does not show.
- Answer of the audit: `not_satisfied` only when the case records `community_property` as false. `unable_to_determine`, with the missing fact `community_property`, when it is not recorded. The owner accepted this default on 2026-12-11. The more restrictive reading is the present outcome. If counsel chooses it, only the message changes.
- Open for counsel: whether `specs/regimes/ecoa.md` follows. It has the same convention.
- Specification (revision 5): VMI-PROHIBITED states the outcome for `community_property` false, true and not recorded (probes P1, P1b and P1c). The evaluator follows in step e01 of plan `regaudit-vmi`.

## VMI result when a permitted collection has no other duty

Kind: error
Status: open

- Finding: VMI-F15.
- Question: what is the compliance result of a permitted collection with no other tested duty?
- Text: 12 CFR 1002.5(a)(2) permits the collection. It gives no duty that the evaluator tests.
- Code: the result is "Compliant" although no duty was tested.
- Decision: the result is "Not Applicable". Absence of a tested duty is not compliance. Revision 5 of the specification states this in the section "Scope". The evaluator follows in step e06 of plan `regaudit-vmi`.
- Decided by the plan author for the owner on 2026-12-12; counsel must confirm.

## VMI exceptions of Supplement I to the duty to request

Kind: gap
Status: open

- Finding: VMI-F02.
- Question: does the regime apply the exceptions of the official interpretation to the duty to request?
- Text: Supplement I to part 1002, pinned in this pack by step `a11-pin-sources`. Comment 13(a)-1: the section applies only to applications from natural persons. Comment 13(a)-3: temporary financing to construct a dwelling is not subject to the section. Comment 13(a)-5: an open-end home equity line is not subject to it unless the primary purpose is clear. Comment 13(a)-6: a refinancing by the same creditor needs no new request if the information came with the earlier transaction. Comment 13(b)-5: an application through an unaffiliated loan-shopping service needs no request.
- Code: VMI-COVERAGE has four facts only. For a non-natural person, a same-creditor refinancing or a loan-shopping service, the evaluator gives `not_satisfied` and "Non-Compliant" for an item that was not requested.
- Answer of the audit: yes. The official interpretation is part of the published regulation. A fact `applicant_natural_person` gives `does_not_apply` when false and `unable_to_determine` when not recorded. A new requirement for a claimed same-creditor refinancing or loan-shopping service gives `review_required`. The text states the construction-only and home equity limits in VMI-COVERAGE. The owner accepted this default on 2026-12-11.
- Specification (revision 5): VMI-COVERAGE has the fact `applicant_natural_person` (comment 13(a)-1) and states the limits of comments 13(a)-3 and 13(a)-5. The new rule VMI-REQUEST-EXCEPTION gives `review_required` for a claimed same-creditor refinancing (comment 13(a)-6) or loan-shopping service (comment 13(b)-5). VMI-COVERAGE also quotes the dwelling examples of 12 CFR 1002.13(a)(2) (VMI-F17). The evaluator follows in step e02 of plan `regaudit-vmi`.
- Reading: comment 13(a)-6 says the creditor "may request the monitoring information again but is not required to do so if it was obtained in the earlier transaction". The claim alone does not show that the earlier transaction held the information. A reviewer confirms it, so the outcome is `review_required` and not `does_not_apply`.

## VMI channels of Supplement I

Kind: gap
Status: open

- Finding: VMI-F03.
- Question: how does the channel decide the outcome of a blank item?
- Text: comment 13(b)-3.ii: a creditor that accepts an application by mail need not make a special request if the applicant did not provide the information on the form that came back. Comment 13(b)-4.i: an application through an electronic medium that lets the creditor see the applicant is treated as taken in person. Comment 13(b)-4.ii: an application through an electronic medium without video is treated as received by mail.
- Code: for a mail or online application with a blank item, the evaluator gives `unable_to_determine`, and the loan-officer sheet tells the officer to ask the customer. The channel list has no video value.
- Answer of the audit: VMI-REQUEST-* gives `satisfied` for a blank item when the channel is mail, or online without video, and the form asked for the item. A video application counts as face to face. The input gets a channel value for video. The related question of the observation is in the entry "VMI-OBSERVATION-* channel".
- Specification (revision 5): VMI-REQUEST-* gives `satisfied` for a blank item when the channel is `mail` or `online` and the form asked for the item (comments 13(b)-3.ii and 13(b)-4.ii). VMI-OBSERVATION-* treats the new channel value `online_video` as face to face (comment 13(b)-4.i). The evaluator, the schema and the loan-officer sheet follow in step e04 of plan `regaudit-vmi`.
- Reading: the comment 13(b)-3.ii covers a creditor that "accepts an application by mail". The text says nothing about a telephone application, so a blank item in a telephone application keeps `unable_to_determine`. Counsel confirms this reading.

## VMI written application

Kind: gap
Status: open

- Finding: VMI-F04.
- Question: which regime holds the written application duty for the credit of 12 CFR 1002.13(a)?
- Text: 12 CFR 1002.4(c), pinned in this pack by step `a11-pin-sources`, requires written applications for the dwelling-related credit that 1002.13(a) covers. Paragraph (d)(1) states how a written disclosure must look.
- Code: no regime holds the duty. The ECOA specification sends 1002.13 to the VMI evaluator and has no rule for 1002.4(c).
- Answer of the audit: VMI holds it, because VMI-COVERAGE decides the same applications. A new requirement VMI-WRITTEN-APPLICATION uses the fact `written_application` and gives `satisfied`, `not_satisfied` or `unable_to_determine`. The owner accepted this default on 2026-12-11.
- Specification (revision 5): VMI-WRITTEN-APPLICATION quotes 12 CFR 1002.4(c) and uses the fact `written_application`. It applies when collection is required. The evaluator follows in step e03 of plan `regaudit-vmi`.

## VMI classification of a prohibited inquiry and of a policy failure

Kind: error
Status: open

- Finding: VMI-F05.
- Question: does a failed institution policy rule (mark S) alone give "Non-Compliant", or "Potential Issue"?
- Text: 12 CFR 1002.5(b) limits the asking: "A creditor shall not inquire about the race, color, religion, national origin, or sex of an applicant". The section holds no firewall duty. 12 CFR 1002.6(b)(9), pinned only in the ECOA pack, limits the use of race, color, religion, national origin and sex.
- Code: each `not_satisfied` rule gives "VMI Collection Deficiency". For VMI-PROHIBITED and VMI-INQUIRY-LIMIT the creditor collected what it must not collect. For VMI-USE and VMI-FIREWALL the collection can be complete.
- Decision: "Potential Issue" for a failed mark S rule alone, by suite convention S-3. A failed VMI-PROHIBITED, VMI-INQUIRY-LIMIT or VMI-SELF-TEST-DISCLOSURE gives "Prohibited Information Request". Another failed regulatory rule keeps "VMI Collection Deficiency". A record where only VMI-USE or VMI-FIREWALL fails gives "Policy Exception".
- Basis: https://www.ecfr.gov/api/versioner/v1/full/2026-12-09/title-12.xml?part=1002&section=1002.5 (1002.5(b) limits the asking and holds no firewall duty). Confidence: high.
- Decided by the plan author for the owner on 2026-12-11; counsel must confirm.
- Specification (revision 5): the section "Scope" names the three classifications. When VMI-COVERAGE is `unable_to_determine`, the classification and the status of suite convention S-1 have priority. VMI-SELF-TEST-DISCLOSURE (step s06) has the classification "Prohibited Information Request".
- Open for counsel: whether "Potential Issue" is enough when the case records a use in underwriting, because 12 CFR 1002.6(b)(9) forbids the use of race, color, religion, national origin and sex.

## VMI-INQUIRY-LIMIT self-test disclosure

Kind: gap
Status: open

- Finding: VMI-F08.
- Question: does the self-test disclosure of 12 CFR 1002.5(b)(1)(i) to (iv) get its own rule?
- Text: "A creditor that makes such an inquiry shall disclose orally or in writing, at the time the information is requested" four statements (12 CFR 1002.5(b)(1)). 12 CFR 1002.15, pinned in this pack by step `a11-pin-sources`, holds the conditions of a self-test in paragraph (b)(1).
- Code: VMI-INQUIRY-LIMIT sends a claimed permission to a reviewer. The disclosure has no requirement and no issue entry. The authorities cite the parents "1002.5(a) and (b)" and a title paragraph that the rule does not test.
- Decision: yes. The new rule VMI-SELF-TEST-DISCLOSURE tests the fact `inquiry_permissions.self_test_disclosure_given` when the case claims a self-test. False gives `not_satisfied` and "Prohibited Information Request". Not recorded gives `unable_to_determine`. VMI-INQUIRY-LIMIT still sends the conditions of 12 CFR 1002.15(b)(1) to a reviewer. The authorities of VMI-INQUIRY-LIMIT get a quote of (b)(1), (a)(3) and the stem of (a)(4).
- Basis: (1) https://www.consumerfinance.gov/rules-policy/regulations/1002/5/ - 1002.5(b)(1) is a duty with four statements. (2) https://www.govinfo.gov/content/pkg/FR-2003-03-18/html/03-5666.htm - 68 FR 13144: to qualify for the exception the creditor must provide the disclosures at the time the information is requested. (3) https://www.fdic.gov/consumer-compliance-examination-manual/v-7-equal-credit-opportunity-act-ecoa - the FDIC examination manual (December 2024) asks for each of the four statements. (4) https://www.ecfr.gov/api/versioner/v1/full/2026-12-09/title-12.xml?part=1002&appendix=Appendix%20C%20to%20Part%201002 - appendix C has a sample text. Confidence: high.
- Decided by the plan author for the owner on 2026-12-11; counsel must confirm.
- Open for counsel: whether the institution tests the disclosure for each loan file, as it does for the disclosure of 12 CFR 1002.13(c), and not one time for the form.
- Specification (revision 5, step s06): VMI-SELF-TEST-DISCLOSURE (basis regulatory, mark V) quotes 12 CFR 1002.5(b)(1) from "A creditor that makes such an inquiry shall disclose" to the end of (iv). It applies when VMI-INQUIRY-LIMIT applies and the case records `inquiry_permissions.self_test` as true. True for `inquiry_permissions.self_test_disclosure_given` gives `satisfied`, false gives `not_satisfied`, and not recorded gives `unable_to_determine`. VMI-INQUIRY-LIMIT keeps `review_required` for a claimed self-test. The evaluator follows in step e05 of plan `regaudit-vmi`.

## VMI-MARITAL-TERMS under the community property exception

Kind: contradiction
Status: open

- Finding: VMI-F18.
- Question: which reading of 12 CFR 1002.5(d)(1) do VMI and ECOA share for individual unsecured credit in a community property state?
- Text: the text states the terms for other credit only: "a creditor may inquire about the applicant's marital status, but shall use only the terms married, unmarried, and separated". 12 CFR 1002.2(u), pinned in this pack by step `a11-pin-sources`: "Marital status means the state of being unmarried, married, or separated, as defined by applicable state law."
- Code: for individual unsecured credit in a community property state, ECOA-MARITAL-INQUIRY tests the three terms. VMI-MARITAL-TERMS does not run. One loan file can get two answers.
- Decision: one reading for both regimes, the reading of ECOA-MARITAL-INQUIRY. Each permitted inquiry about marital status uses only the terms married, unmarried and separated, also under the community property exception. VMI-MARITAL-TERMS runs in that case. This is the more restrictive reading, and the specification says so.
- Basis: (1) https://www.consumerfinance.gov/rules-policy/regulations/1002/5/ - the text states the terms for other credit only. Comment 5(d)(1)-1 is about indirect disclosure, not about terms. (2) https://www.ecfr.gov/api/versioner/v1/full/2026-12-09/title-12.xml?part=1002&section=1002.2 - the definition of 1002.2(u). (3) https://www.ecfr.gov/api/versioner/v1/full/2026-12-09/title-12.xml?part=1002&appendix=Appendix%20B%20to%20Part%201002 - a creditor that uses a model form is deemed to comply with paragraphs (b), (c) and (d). The community property model form of appendix B to part 1002 is an image (https://img.federalregister.gov/ER21DE11.053/ER21DE11.053_original_size.png). The record quotes nothing from it. (4) https://www.fdic.gov/consumer-compliance-examination-manual/v-7-equal-credit-opportunity-act-ecoa - against this reading: the FDIC examination manual (December 2024) asks about the terms only for loans other than individual unsecured credit. Confidence: medium.
- Decided by the plan author for the owner on 2026-12-11; counsel must confirm.
- Open for counsel: whether the three terms bind an inquiry under the community property exception. The text and the examination manual state them for other credit only. A `not_satisfied` in that case rests on the more restrictive reading.
- Specification (revision 5, step s06): VMI-MARITAL-TERMS also applies to individual unsecured credit when the case records `community_property` as true. It states that this is the more restrictive reading, and it quotes sentence 1 of 12 CFR 1002.2(u). When `community_property` is false or not recorded for individual unsecured credit, VMI-MARITAL-TERMS does not run, and VMI-PROHIBITED gives `not_satisfied` or `unable_to_determine`, so the record is never a pass. The evaluator follows in step e05 of plan `regaudit-vmi`.

## VMI authorities cite the paragraph that they quote

Kind: error
Status: applied

- Findings: VMI-F06, VMI-F07, VMI-F08, VMI-F09, VMI-F17.
- Text: 12 CFR 1002.13(c) has two adjacent sentences. 12 CFR 1002.13(a)(1)(i) to (iv) lists ethnicity and race, sex, marital status and age. 12 CFR 1002.5(a)(1) is the sentence "Except as provided in paragraphs (b) through (d) of this section, a creditor may request any information".
- Specification (revision 5, step s05): VMI-DISCLOSURE has one authority for 12 CFR 1002.13(c). VMI-REQUEST-* has one authority for paragraphs (a)(1)(i) to (iv), and keeps (a)(1) and (b). VMI-COVERAGE has no parent authority "12 CFR 1002.13(a)". VMI-INQUIRY-LIMIT has authorities for 12 CFR 1002.5(b)(1), (a)(3), the stem of (a)(4) and 12 CFR 1002.15(b)(1). It cites the general rule as 12 CFR 1002.5(a)(1), and no longer cites (b)(2) or the parent "(a)". The outcome `review_required` names the conditions that the reviewer confirms for each permission. VMI-MARITAL-TERMS quotes the sentence about "unmarried". The section "Out of scope" has lines for color, religion and other persons, sex-neutral terms, the optional answer and the categories of the form.
- Reading: the title of 12 CFR 1002.5(b)(2) stays a property of the form. Only the prose of VMI-INQUIRY-LIMIT names it. The code, the tests, the catalog and the prompt follow in steps e05, m01, c01 and a01.
- No difference between the audit and the pinned text.

## VMI-PERMITTED excluded transactions

Kind: gap
Status: deferred

- Text: 12 CFR 1002.5(a)(4) permits a collection for some transactions that are not reportable, with conditions.
- Code: no rule. The case fact `inquiry_permissions.excluded_transaction_permission` records the claim.
- Specification: VMI-INQUIRY-LIMIT gives `review_required` when the case records such a permission. The evaluator does not test the conditions.
- Missing authority (class 1): the conditions of 1002.5(a)(4) are facts of the institution, such as its Regulation C status in the five years before. The pack pins no text that lets the evaluator test them. `review_required` is the safe result. The issue stays deferred.

## VMI-MARITAL-TERMS

Kind: error
Status: applied

- Text: a creditor shall use only the terms married, unmarried and separated (1002.13(a)(1)(iii) and 1002.5(d)(1)).
- Code: the rule gives only `not_satisfied`, only when the applicant provided an answer, and only when collection is required. Unrecorded terms count as compliance.
- Specification: the rule also gives `satisfied` and `unable_to_determine`. It applies to each recorded request for other than individual unsecured credit.

## VMI-PROHIBITED

Kind: error
Status: applied

- Text: the limit applies to individual unsecured credit (1002.5(d)(1)).
- Code: if the case does not record whether the credit is individual unsecured, no rule fires. When the rule fires, the evaluator returns early, so a record cannot also hold another rule.
- Specification: an unrecorded fact gives `unable_to_determine`. The other rules still apply.

## VMI-PROHIBITED facts that contradict each other

Kind: contradiction
Status: applied

Decision (orchestrator, owner direction 2026-12-10): the recorded fact `individual_unsecured` wins, because that is the more restrictive reading. The outcome is definite and no review is necessary.

- Question as recorded: the institution must correct a file that holds both facts, or say which fact wins.
- Text: the limit applies to individual unsecured credit (1002.5(d)(1)). The text does not say which record of a file is correct.
- Specification: `VMI-PROHIBITED` now states the reading of the code.
- Code: the more restrictive reading. The recorded fact `individual_unsecured` has priority. The dwelling answers the question only when that fact is not recorded.

## VMI-REQUEST-* answer and declination

Kind: unclear
Status: applied

- Text: the applicant is asked but not required to supply the information (1002.13(b)).
- Code: an item with both an answer and a declination is `satisfied`.
- Specification: the two facts contradict each other. The outcome is `unable_to_determine`.

## VMI-OBSERVATION-* channel

Kind: unclear
Status: deferred

- Text: the creditor notes the items "to the extent possible" on the basis of visual observation or surname (1002.13(b)). The text does not name an application channel. A surname can be known for each channel.
- Code: a missing note is `not_satisfied` for a face-to-face application, and `review_required` for all other cases.
- Specification: the same as the code. A reviewer judges the other cases.
- Answer of the audit (class 2): Supplement I answers the video and electronic cases. Comment 13(b)-4.i: an application taken through an electronic medium that lets the creditor see the applicant is treated as taken in person. Comment 13(b)-4.ii: an application through an electronic medium without video is treated as received by mail. The text gives no bright line for a surname by mail or telephone, so `review_required` stays for those channels. Steps s03 and s04 of plan `regaudit-vmi` apply this answer (VMI-F03, VMI-F11).
- Specification (revision 5, step s04): a video application counts as face to face (channel value `online_video`). A recorded channel that is not face to face gives `review_required`. A channel that is not recorded gives `unable_to_determine` with the missing fact `application_channel`, because the record does not show that the application was not face to face (VMI-F11). The evaluator follows in step e04.
- Counsel confirms this answer.

## VMI-OBSERVATION-* appendix B restrictions

Kind: gap
Status: deferred

- Text: with the categories of appendix B to 12 CFR part 1003, the restrictions of that appendix on observation and surname apply (1002.13(b)).
- Code: no rule. The case does not record which categories the creditor used.
- Specification: no requirement. The pack does not pin the appendix.
- Answer of the audit (class 2): the text is pinned in the HMDA pack (`compliance_mcp/hmda/pack/sources/12-cfr-1003-appendix-b.xml`, paragraphs 10 and 11). It allows observation or surname only for an application taken in person, and only with the aggregate categories. To apply it, the regime must pin the same file, add a fact "categories used" and limit `not_satisfied` as the appendix says. This plan does not do this, because the step `a11-pin-sources` pinned no appendix B text for this regime.
- Counsel confirms this answer.

## VMI co-applicants

Kind: gap
Status: open

- Text: the request covers the "applicant(s)". The creditor may, but need not, collect from a second or additional co-applicant (1002.13(b)). So the first co-applicant is in the duty.
- Code: the case holds the items of one applicant only.
- Specification: the evaluator decides one applicant. A record does not show that the duty is met for a first co-applicant.
- Answer of the audit: a joint application with no record for the first co-applicant gives `unable_to_determine`. A new fact `co_applicant_present` holds this until the case holds the items of the co-applicant. The text puts the first co-applicant in the duty: only a second or additional co-applicant is optional. The schema rejects a co-applicant fact today, so the evaluator can give Compliant for such a file. Steps s03 and e03 of plan `regaudit-vmi` apply this answer. The owner accepted this default on 2026-12-11.
- Specification (revision 5): the section "Scope" and the rule VMI-CO-APPLICANT state the fact `co_applicant_present`. True gives `unable_to_determine` until the case holds the items of the co-applicant. The rule quotes the last sentence of 12 CFR 1002.13(b). The evaluator follows in step e03 of plan `regaudit-vmi`.

## VMI answer is optional

Kind: gap
Status: deferred

- Text: the applicant shall be asked but not required to supply the information (1002.13(b)).
- Code: no fact and no rule for a creditor that requires an answer.
- Specification: no requirement.
- Answer of the audit (class 2): the duty is in the pinned text. It is a property of the form, like the optional title of VMI-INQUIRY-LIMIT. A review of the form decides it, not one loan file. The specification gets an out-of-scope line that sends it to the form review, and the evaluator makes no result for it.
- Counsel confirms this answer.

## VMI categories for ethnicity and race

Kind: gap
Status: deferred

- Text: the creditor uses the aggregate categories or the categories of appendix B (1002.13(a)(1)(i)).
- Code: no fact and no rule for the categories on the form.
- Specification: no requirement. VMI-REQUEST-* tests the request only.
- Answer of the audit (class 2): comments 13(a)-7, 13(a)-8 and 13(b)-1 of Supplement I allow either set of categories for each application, and the applicant must be able to select more than one. This is a property of the form, so an out-of-scope line with the same reasoning as the title is enough. The cite is corrected under VMI-F07.
- Counsel confirms this answer.

## VMI-USE

Kind: error
Status: applied

- Text: the pinned files hold no text that limits the use of the information in a credit decision.
- Code: the message and the catalog say "see also 1002.4 and 1002.6". The pack does not pin these sections.
- Specification: institution policy, mark S, with no regulation citation.

## VMI-FIREWALL

Kind: error
Status: applied

- Text: the pinned files hold no text that requires a firewall.
- Code: the catalog cites "see 12 CFR 1002.4 and 1002.6". The pack does not pin these sections.
- Specification: institution policy, mark S, with no regulation citation. The policy file holds only one sentence about the controls. It does not list them.

## VMI policy rules and other cases

Kind: error
Status: applied

- Text: institution policy. A substitute program replaces only paragraphs (a), (b) and (c) of 1002.13 (1002.13(d)).
- Code: VMI-USE and VMI-FIREWALL fire only when collection is required, a monitoring record exists and no substitute program is claimed.
- Specification: they apply when collection is required or permitted, or when an item was requested.

## VMI results when collection is not required

Kind: error
Status: applied

- Text: the limits of 12 CFR 1002.5 apply when 1002.13 does not require a collection.
- Code: the classification is "VMI Permitted" or "VMI Not Required" for each case that has no marital status violation.
- Specification: a `not_satisfied`, `unable_to_determine` or `review_required` rule changes the result, as in the section "Scope".

## VMI catalog citations

Kind: error
Status: applied

- Text: see each requirement.
- Code: the catalog entries cite fewer, wider or other paragraphs than the requirements.
- Specification: each catalog `cite` is the citations of its requirement, joined with "; ".

## Citations in code-written wording with no authority

Kind: unclear
Status: applied

- Decision needed: for each citation, the owner of the specification must add the authority to the requirement, with a quote from a pinned source, or change the wording.
- Text: the record of a rule holds no authority for the paragraph that the wording cites. This entry makes no claim about the paragraph.
- Code: the code-written wording cites: 1002.5(a) and (b) (`VMI-INQUIRY-LIMIT`); 1002.13(a) (missing-fact reasons).
- Specification: no change.
- Decision (step r04): the requirement has each cited paragraph as an authority with a verified quote. The template of VMI-SUBSTITUTE no longer cites section 704 or 1002.13(a).
