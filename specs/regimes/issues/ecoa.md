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
Status: deferred

- Text: for a business with $1 million revenue or less, the action statement can be oral, the right to reasons can be disclosed at application, and a telephone application permits oral statements (1002.9(a)(3)(i)(A) to (C)).
- Code: the full written content test applies. The input has no facts for these exceptions.
- Specification: the more restrictive reading, as the code does.

## ECOA-NOTICE-CONTENT and ECOA-NOTICE-TIMING trade credit and factoring

Kind: gap
Status: deferred

- Text: trade credit, credit incident to a factoring agreement and similar business credit use the rules for large businesses (1002.9(a)(3)(ii)).
- Code: the input has no fact for these credit types.
- Specification: the evaluator applies the stricter rules unless the revenue is more than $1 million.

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
Status: deferred

- Text: the duty applies where a primary applicant is readily apparent (1002.9(f)).
- Code: the input has no fact for this. If `joint_application` is not recorded, the rule does not run.
- Specification: a primary applicant is assumed to be apparent. A missing `joint_application` means one applicant. A reviewer must confirm both.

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

## ECOA-SPOUSE-SIGNATURE required not recorded

Kind: error
Status: applied

- Text: see 1002.7(d)(1).
- Code: if `spouse_signature` has no `required` value, the outcome is `does_not_apply`.
- Specification: the outcome is `unable_to_determine`.

## ECOA-SPOUSE-SIGNATURE state law flag

Kind: unclear
Status: deferred

- Text: the signature for state law is for secured credit, and only on an instrument that is necessary to reach the security (1002.7(d)(4)). Unsecured credit has other conditions (1002.7(d)(2) and (3)).
- Code: the flag `signature_required_by_state_law_to_reach_collateral` gives `does_not_apply`. The input does not say which instrument was signed or which state law applies.
- Specification: the flag means that the case meets 1002.7(d)(4). A reviewer must confirm the law and the instrument.

## ECOA-SPOUSE-SIGNATURE additional party

Kind: gap
Status: deferred

- Text: a creditor can request an additional party, but must not require that the spouse be that party (1002.7(d)(5) and (6)).
- Code: if the applicant did not qualify alone, the outcome is `satisfied`.
- Specification: as the code. The case has no fact for whether the creditor required the spouse.

## ECOA-AGE-PUBLIC-ASSISTANCE use not recorded

Kind: error
Status: applied

- Text: see 1002.6(b)(2).
- Code: if one of `age_use` or `public_assistance_use` is not recorded, the outcome is `not_satisfied`.
- Specification: the outcome is `unable_to_determine`, unless the other use is not permitted.

## ECOA-NOTICE-TIMING withdrawal of an approved application

Kind: gap
Status: deferred

- Text: a creditor can treat an approved application as withdrawn if the applicant was expected to inquire and did not within 30 days (1002.9(e)).
- Code: no rule and no fact.
- Specification: the more restrictive reading. The notification period applies.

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

## ECOA oral request for information

Kind: gap
Status: deferred

- Text: after an oral request for information, if the application stays incomplete, the creditor shall send a notice (1002.9(c)(3)). Notice of incompleteness applies to matters that an applicant can complete (1002.9(c)(1)).
- Code: no fact for an oral request or for who can complete the matter. The timing rule uses the date of receipt.
- Specification: as the code, which is the earlier and stricter start date.

## ECOA account action exclusions

Kind: gap
Status: deferred

- Text: a change that the applicant expressly agreed to, action for inactivity, default or delinquency, and some point-of-sale refusals are not adverse action (1002.2(c)(2)(i) to (iii)). A refusal to increase credit is adverse action (1002.2(c)(1)(iii)).
- Code: the decision type `existing_account_adverse` is always adverse action. The input has no facts for the exclusions.
- Specification: as the code. The decision type records that the action is adverse action.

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
Status: deferred

- Text: a creditor shall notify the applicant of a counteroffer within 30 days (1002.9(a)(1)(i)).
- Code: the input cannot record that no counteroffer notice was sent.
- Specification: a missing `counteroffer.notice_date` gives `unable_to_determine`.

## ECOA loan origination pointers

Kind: unclear
Status: deferred

- The step names the loan origination IDs AR-06, AR-07, DL-08, N-01, N-02, N-03 and N-10. This repository does not hold the text of those IDs.
- Code: not applicable.
- Specification: no requirement has a `los` field, because the step could not confirm that a rule is the same.

## Citations in code-written wording with no authority

Kind: unclear
Status: applied

- Decision needed: for each citation, the owner of the specification must add the authority to the requirement, with a quote from a pinned source, or change the wording.
- Text: the record of a rule holds no authority for the paragraph that the wording cites. This entry makes no claim about the paragraph.
- Code: rule messages, missing-fact and validation reasons or scope notes cite: 1002.2(c) (adverse action rule); 1002.6(b)(2) (age and public assistance rule and its missing-fact reasons); 1002.9(a)(1) and section 701(a) (notice content rule); 1002.7(d) (spouse signature rule and its missing-fact reasons); 12 CFR 1002.13 (a scope note).
- Specification: no change.
- Decision (step r04): the requirement has each cited paragraph as an authority with a verified quote. The statute section 701(a) and the scope note now cite no paragraph.
