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

## VMI-PERMITTED excluded transactions

Kind: gap
Status: deferred

- Text: 12 CFR 1002.5(a)(4) permits a collection for some transactions that are not reportable, with conditions.
- Code: no rule. The case fact `inquiry_permissions.excluded_transaction_permission` records the claim.
- Specification: VMI-INQUIRY-LIMIT gives `review_required` when the case records such a permission. The evaluator does not test the conditions.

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

## VMI-OBSERVATION-* appendix B restrictions

Kind: gap
Status: deferred

- Text: with the categories of appendix B to 12 CFR part 1003, the restrictions of that appendix on observation and surname apply (1002.13(b)).
- Code: no rule. The case does not record which categories the creditor used.
- Specification: no requirement. The pack does not pin the appendix.

## VMI co-applicants

Kind: gap
Status: deferred

- Text: the request covers the "applicant(s)". The creditor may, but need not, collect from a second or additional co-applicant (1002.13(b)). So the first co-applicant is in the duty.
- Code: the case holds the items of one applicant only.
- Specification: the evaluator decides one applicant. A record does not show that the duty is met for a first co-applicant.

## VMI answer is optional

Kind: gap
Status: deferred

- Text: the applicant shall be asked but not required to supply the information (1002.13(b)).
- Code: no fact and no rule for a creditor that requires an answer.
- Specification: no requirement.

## VMI categories for ethnicity and race

Kind: gap
Status: deferred

- Text: the creditor uses the aggregate categories or the categories of appendix B (1002.13(a)(1)(i)).
- Code: no fact and no rule for the categories on the form.
- Specification: no requirement. VMI-REQUEST-* tests the request only.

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
