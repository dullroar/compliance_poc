---
gist: "Read me when: you change the FZD (flood) evaluator or its specification and you want the differences between the pinned text, the code and the template catalog."
---

# FZD (flood) - issues

The code step applies each entry with `Status: open`. An entry with `Status: deferred` needs a decision of a person or is out of scope. The code does not change for it.

## FZD-APPLICABILITY and FZD-NOTICE when availability is unknown

Kind: error
Status: applied

The text (614.4955(a)) requires the notice in all cases, whether or not insurance is available. The code returns before the notice test when `sfha.flood_insurance_available` is not recorded. The specification says that FZD-NOTICE is decided for each loan with property in an SFHA.

## FZD-INSURANCE personal property

Kind: gap
Status: applied

The text (614.4930(a)) requires cover of the building or mobile home and of any personal property that secures the loan. The code has no fact for personal property. The specification requires the case to say whether personal property secures the loan, and to record its cover if it does. If the case does not say, the outcome is `unable_to_determine`. The old outcome `satisfied` for a case that does not say was wrong. The code step adds the facts to the input schema and to the test cases.

## FZD-INSURANCE exemptions of 614.4932

Kind: gap
Status: applied

Raised on 2026-12-12 (audit finding FZD-F01). 614.4932 (pinned on 2026-12-12 in compliance_mcp/fzd/pack/sources/12-cfr-614-4932.xml) says that the flood insurance requirement of 614.4930 does not apply to (a) State-owned property under a policy of self-insurance that satisfies the Administrator of FEMA, and (b) property that secures a loan with an original principal balance of $5,000 or less and a repayment term of one year or less. The specification had no exemption. A loan of 4,000 with a term of 12 months and no insurance gave `not_satisfied`.

Decision: FZD-INSURANCE has the outcome `does_not_apply` with the authorities 614.4932(a) and (b). The facts are `original_principal_balance` and `collateral.state_owned_self_insured`.

- Exemption (b) needs a term of 12 months or less and an original principal balance of 5,000 or less. A term of more than 12 months, or a balance of more than 5,000, is not exempt.
- When the term is 12 months or less and `original_principal_balance` is not recorded, the outcome is `unable_to_determine`.
- `collateral.state_owned_self_insured` is the conclusion of the institution that the exemption (a) conditions are met, including the list of States that FEMA publishes. An absent fact means no exemption (the more restrictive reading).
- FZD-DETERMINATION and FZD-NOTICE stay due. 614.4932 removes only the requirement of 614.4930. Escrow and force placement apply to "flood insurance required under 614.4930", so they do not apply to an exempt loan.
- Exemption (c), a detached structure, stays in Out of scope.

Later steps of the plan change the code, the catalog and the tests. Counsel must confirm that the exempt loan needs neither escrow nor force placement.

## FZD-INSURANCE amount for personal property

Kind: unclear
Status: open

Reopened on 2026-12-12 (audit finding FZD-F03). Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

The text (614.4930(a)) names one amount: "at least equal to the lesser of the outstanding principal balance of the designated loan or the maximum limit of coverage available for the particular type of property". The reading of 2026-12-10 gave the personal property its own amount and its own maximum. The code then tested the full balance two times, so the total could be two times the principal.

Decision: this replaces the reading of 2026-12-10.

- FZD-INSURANCE tests one required amount: the lesser of the outstanding principal balance and the sum of the two maximum limits.
- The building cover plus the personal property cover must reach the required amount.
- Each cover must be more than zero. The rule does not judge the division.
- Each supplied maximum limit is the lesser of the NFIP limit and the insurable value.

Basis (guidance, not regulation; the questions and answers of 2022 (87 FR 32826) are guidance that the FCA joined):

- https://www.govinfo.gov/content/pkg/FR-2022-05-31/html/2022-10414.htm (2022-05-31), Other Security Interests 7: cover is sufficient "so long as some reasonable amount of insurance is allocated to each category". Its example: a loan of 200,000 is met by 150,000 on the building and 50,000 on the contents.
- The same document, Amount 6: "The amount of total required flood insurance can be allocated among the secured buildings in varying amounts". The maximum available is the lesser of the limit for the type of structure and the insurable value.
- https://www.fca.gov/bank-oversight/guidance-faqs/flood-insurance: the FCA publishes the same questions and answers as examination guidance. "Flood insurance is required for the building located in the SFHA and any personal property securing the loan."
- compliance_mcp/fzd/pack/sources/12-cfr-614-4930.xml (pinned 614.4930(a)): one amount.

Confidence: high. Open question for counsel: a cover of more than zero for each of the building and the personal property is a sufficient test of "some reasonable amount".

## FZD-INSURANCE written conclusion or FCA determination not recorded

Kind: unclear
Status: open

Decided on 2026-12-12 (audit finding FZD-F09). Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

The specification gives `unable_to_determine` for a fact that is not recorded. The code gives `not_satisfied` when the written sufficiency conclusion or the FCA determination is not recorded. The status of the insurer and the loss payees give `unable_to_determine` when they are not recorded.

Decision: `not_satisfied` stays. The requirement states it. The written conclusion and the FCA determination are conditions of acceptance in the text. A file that does not show one does not meet the condition. The code does not change.

Basis:

- compliance_mcp/fzd/pack/sources/12-cfr-614-4930.xml (pinned 614.4930(c)(3)(iv) and (c)(4)): a policy can be accepted "if" each condition is met. One condition is that "the System institution documents its conclusion regarding sufficiency of the protection of the loan in writing".
- https://www.govinfo.gov/content/pkg/FR-2022-05-31/html/2022-10414.htm (2022-05-31, guidance), Discretionary 2: "The Regulation requires the lender to document its conclusion in writing that the policy provides sufficient protection of the loan".
- The same document, Private Flood Compliance 11: "If the policy does not meet the mandatory acceptance, discretionary acceptance, or mutual aid plan criteria, the lender may not accept the policy."
- https://www.govinfo.gov/content/pkg/FR-2019-02-20/html/2019-02650.htm (84 FR 4953, 2019-02-20): "the OCC and FCA will conduct their own evaluations of mutual aid societies", so a plan with no FCA determination cannot be accepted.

Confidence: high. Open question for counsel: a fact that is not recorded is the same as a document that does not exist.

## FZD-APPLICABILITY result when a notice duty is broken

Kind: unclear
Status: applied

The specification does not give the compliance result when the designation cannot be decided and FZD-NOTICE is `not_satisfied`. The code gives the classification "Unable To Determine" and the result "Non-Compliant".

## Repeated citations in the catalog

Kind: unclear
Status: deferred

The checker joins the citation of each authority. A requirement with two quotes from one paragraph repeats the citation in `cite`. The long `cite` text also made the examiner paragraph longer, so the code step raised `examiner_limit` of this regime from 90 to 115 words. A change of the join rule is a decision for the owner of the plan.

## FZD-INSURANCE private and mutual aid conditions

Kind: gap
Status: applied

For a policy that does not meet the definition of private flood insurance, 614.4930(c)(3) has four conditions. The code tests the amount and the written conclusion. It does not test the status of the insurer or the loss payees. For a mutual aid plan, 614.4930(c)(4) has four conditions. The code tests the amount and the FCA determination. It does not test the loss payees or the written conclusion. The specification requires all conditions. The code step adds the facts.

## FZD-INSURANCE mandatory acceptance of private insurance

Kind: gap
Status: deferred

614.4930(c)(1) requires the institution to accept a private policy that meets the definition and the coverage requirements. The code cannot see a policy that the institution refused. It accepts a policy of the type `private_compliant` and tests its amount. The specification keeps that.

## FZD-INSURANCE term of the loan

Kind: unclear
Status: deferred

614.4930(a) requires cover "for the term of the loan". A flood policy usually has a shorter term than a loan. The code tests that the policy is in force on the transaction date. The specification keeps that reading. Later lapses are the subject of FZD-FORCE-PLACEMENT. A reviewer must confirm the reading.

## FZD-INSURANCE with no insurance record

Kind: unclear
Status: deferred

When the case has no insurance type, the code gives `not_satisfied`. The institution must not make the loan without cover, so the specification keeps the more restrictive outcome ("no policy is recorded").

## FZD-DETERMINATION date of the form

Kind: unclear
Status: deferred

614.4940 does not say that the form must be dated before the transaction. The code and the catalog require it. 614.4930(a) does not let the institution make a designated loan without insurance, and the institution cannot know that without the determination. The specification keeps the test of the date as the more restrictive reading. The catalog sentence "before the transaction" rests on this reading.

## FZD-NOTICE seller or lessor assurance

Kind: gap
Status: applied

614.4955(e) lets the institution use a written assurance from a seller or lessor instead of its own notice to the borrower, if it keeps a record. The code does not have this method. The specification has it. It replaces only the notice to the borrower. The code step adds the facts. With no recorded notice and no retained assurance, the outcome stays `unable_to_determine`.

## FZD-NOTICE record of receipt

Kind: unclear
Status: applied

614.4955(d) requires a record of the receipt by the borrower and by the servicer. The code has one fact, `notice.record_retained`, and its messages and the catalog do not say whose receipt it is. The specification reads the fact as "both records are retained". The code step says that in the input schema, the message and the catalog.

## FZD-NOTICE time of the servicer notice

Kind: unclear
Status: deferred

614.4955(c) requires the servicer notice as soon as practicable, and no later than the other similar notices to the servicer. The code tests only that a servicer date is recorded. The case has no fact for the other notices. The specification does not add a number of days, because the text gives none.

Related entry: "FZD-NOTICE institution is its own servicer" (the case where no separate servicer notice date is necessary).

## FZD-NOTICE element (b)(3)

Kind: error
Status: applied

614.4955(b)(3) requires the statement "where applicable": that flood insurance is available from private insurers that issue NFIP policies, or directly from the NFIP. The statement has no use when insurance is not available. The code required it in each notice. This gave a wrong answer for a property in an SFHA where insurance is not available (audit finding FZD-F13 item 2 and the known issue).

Decision (2026-12-12, plan author for the owner): element (b)(3) is necessary only when `sfha.flood_insurance_available` is true. When that fact is false, the element is not necessary. When it is not recorded, the element is necessary and the outcome follows the missing fact. Counsel must confirm.

The specification also extends the quote of 614.4955(b)(5) to its second statement: the borrower should direct inquiries on availability, cost and comparison of flood insurance to an insurance agent. The element has two statements.

## FZD-NOTICE reasonable time

Kind: unclear
Status: applied

Decided on 2026-12-12 (audit finding FZD-F07 context and the known issue). Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

614.4955(c) gives no number of days for "a reasonable time". The code gave `satisfied` for a notice before the transaction date and `review_required` for a notice on that date. 614.4955(f) names the sample form of appendix A, which is not pinned.

Decision: a pack value of 10 calendar days with the mark P (an institution method; the number comes from interagency guidance and is not pinned). A notice at or above 10 days before the transaction gives `satisfied`. Fewer days give `review_required`.

Basis (guidance, not regulation; the questions and answers of 2022 (87 FR 32826) are guidance that the FCA joined): https://www.govinfo.gov/content/pkg/FR-2022-05-31/html/2022-10414.htm (2022-05-31), Notice 2: "The Agencies generally regard 10 calendar days as a ``reasonable'' time interval."

Confidence: high. With another number, the specification and the pack value change. With no number, this entry returns to deferred.

The specification now states this reading in FZD-NOTICE. A notice dated at least the pack value of days (mark P, default 10) before the transaction gives `satisfied`. A notice dated fewer days before gives `review_required`. A notice dated after the transaction gives `not_satisfied`. The code step reads the pack value and does not use a number in code.

## FZD-APPLICABILITY form record gap

Kind: error
Status: open

Raised on 2026-12-12 (audit findings FZD-F02 and FZD-F04). 614.4930(a) and 614.4925 do not make the insurance duty depend on the retention or the date of the determination form (614.4940(b)). The code returned `review_required` or `unable_to_determine` from FZD-APPLICABILITY when `retained` or `date` was false or not recorded. This hid a recorded insurance failure.

Decision: FZD-APPLICABILITY gives `review_required` or `unable_to_determine` from the form only when `completed` or `standard_form_used` is false or not recorded. A form that is not retained, or has a late or absent date, fails FZD-DETERMINATION only. The other rules run on the recorded SFHA facts.

The specification also names two facts for the record of receipt: `notice.borrower_receipt_retained` and `notice.servicer_receipt_retained`. They replace the one fact `notice.record_retained` and the entry "FZD-NOTICE record of receipt". With a retained assurance of a seller or lessor and no notice of the institution, only the servicer record and the assurance are necessary. Counsel must confirm.

## FZD-ESCROW mobile home

Kind: error
Status: applied

614.4935(a)(1) applies to residential improved real estate or a mobile home. The code gives `does_not_apply` for a mobile home when `collateral.residential` is false or not recorded. The specification applies the rule to each mobile home.

## FZD-ESCROW residential status not recorded

Kind: error
Status: applied

When `collateral.residential` is not recorded, the code gives `does_not_apply`. Absence of a fact is not an exception. The specification gives `unable_to_determine` for a building.

## FZD-ESCROW association policy

Kind: error
Status: applied

614.4935(a)(2)(iii) has three conditions: the policy meets 614.4930, an association or other group provides it, and the group pays the premium as a common expense. The code applies the exception from the flag `insurance.condo_master_policy` only. The specification requires all three: the flag records the second and third, and the policy must also pass the test of FZD-INSURANCE.

## FZD-ESCROW small lender exception

Kind: unclear
Status: applied

614.4935(c) has conditions on total assets, on the practice on or before July 6, 2012 and on State law. A change in status (c)(2) ends the exception. The code takes one flag, `escrow.small_lender_exception`. The specification reads the flag as the conclusion of the institution that all conditions are met. The code step says that in the input schema.

## FZD-ESCROW-NOTICE

Kind: gap
Status: applied

614.4935(b) requires a written escrow notice with the notice of special flood hazards. The code has no rule for it, and the catalog has no entry. The specification adds the requirement. The words "may be required to escrow" do not say which loans with an exception can lose it. The specification takes the more restrictive reading: each residential or mobile home designated loan of 2016-01-01 or later, except with the small lender exception. The model clauses are in appendix A, which is not pinned, so the rule does not test the wording.

## FZD-FORCE-PLACEMENT time of the purchase and restored cover

Kind: unclear
Status: applied

614.4945(a) gives 45 days to the borrower. It gives no number of days for the purchase after that. The code accepts any recorded force placement date. The specification keeps that. The specification also says that restored cover must meet the amount of 614.4930. The code takes `monitoring.coverage_restored_date` as a fact. The code step says in the input schema that this date means restored cover of a sufficient amount.

## FZD-FORCE-PLACEMENT is a servicing duty

Kind: unclear
Status: deferred

This plan keeps loan servicing out of scope. The rule exists today and the catalog sends it to servicing. The specification keeps the notice and purchase duty of 614.4945(a). It does not add the termination and refund duty of 614.4945(b), which has a time limit of 30 days.

## Template catalog citations

Kind: error
Status: applied

The catalog gives one citation for each rule, for example `12 CFR 614.4925` for FZD-APPLICABILITY and `12 CFR 614.4930(a)` for FZD-INSURANCE. Those citations are not wrong, but they are not complete. The code step sets each `cite` to the citations of the requirement.

## Loan origination IDs

Kind: gap
Status: deferred

The step names the IDs AR-16, DL-26, N-06 and N-07 of the loan origination specification for this regime. No file in this repository says which rule each ID is. The specification does not have a `los` field, because a guess can give a wrong pointer. A person with that specification can add the IDs.

## Citations in code-written wording with no authority

Kind: unclear
Status: applied

- Decision needed: for each citation, the owner of the specification must add the authority to the requirement, with a quote from a pinned source, or change the wording.
- Text: the record of a rule holds no authority for the paragraph that the wording cites. This entry makes no claim about the paragraph.
- Code: the code-written wording cites: 614.4935(c) (`FZD-ESCROW`); 614.4930(c)(4)(i), (iii) and (iv) (`FZD-INSURANCE`).
- Specification: no change.
- Decision (step r04): the requirement has each cited paragraph as an authority with a verified quote.

## FZD-NOTICE content facts of a notice that a seller or lessor wrote

Kind: unclear
Status: deferred

Raised on 2026-12-12 (audit finding FZD-F04). 614.4955(e) asks for a "satisfactory written assurance" from a seller or lessor. It does not say that the assurance must hold the six content elements of 614.4955(b). The code requires the content facts for the assurance path. The specification keeps the more restrictive reading until counsel decides. Counsel decides whether a satisfactory assurance needs the content facts of (b).

The receipt record is a separate point: with a retained assurance, no record of receipt by the borrower is necessary (see the requirement FZD-NOTICE).

## FZD-ESCROW absent heloc and nonperforming_90_days facts

Kind: unclear
Status: open

Decided on 2026-12-12 (audit finding FZD-F05). Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

614.4935(a)(2) lists exceptions that need the facts `heloc` and `nonperforming_90_days`. A case often does not record them.

Decision: an absent `heloc` or `nonperforming_90_days` fact means "no exception". The specification states this reading. An absent `term_months`, `lien_position`, or `senior_lien_flood_insured` for a subordinate lien gives `unable_to_determine`, not `not_satisfied`.

Basis: the owner accepted this default on 2026-12-11. compliance_mcp/fzd/pack/sources/12-cfr-614-4935.xml (pinned 614.4935(a)(2)). With the answer "no", the two facts join the necessary facts. Open question for counsel: absence of an exception fact is the same as no exception.

## FZD-APPLICABILITY start date of the pinned text

Kind: unclear
Status: open

Decided on 2026-12-12 (audit finding FZD-F07). Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

The pack said that it covers transactions from 2015-07-21. That is the date of the Federal Register of the first rule, not the effective date of the pinned text. Paragraphs 614.4930(c)(1) to (c)(4) and the definitions of private flood insurance and mutual aid society come from the amendment of 2019.

Decision: the pinned text applies from the transaction date 2019-07-01. This is the effective date of the amendment at 84 FR 4953 (the paragraphs are printed at 84 FR 4973; that text is not pinned). An earlier transaction date gives Unable To Determine.

Basis: https://www.govinfo.gov/content/pkg/FR-2019-02-20/html/2019-02650.htm (84 FR 4953, 2019-02-20), DATES: "This rule is effective on July 1, 2019." Confidence: high.

## FZD-NOTICE institution is its own servicer

Kind: unclear
Status: open

Decided on 2026-12-12 (audit finding FZD-F19 item 1). Decided by the plan author for the owner on 2026-12-11; counsel must confirm. Linked to "FZD-NOTICE time of the servicer notice".

614.4955(a) asks for notice "to the borrower and to the servicer in all cases". The text has no exception and no words for an institution that services its own loan, which is the usual case for an association.

Decision: no separate servicer notice, but the record stays.

- A new fact `notice.institution_is_servicer`. When it is true, no `notice.servicer_date` is necessary.
- `notice.servicer_receipt_retained` then means that the loan file holds the copy of the notice or the assurance.
- When the fact is false or not recorded, an absent servicer date gives `unable_to_determine`.

Basis:

- compliance_mcp/fzd/pack/sources/12-cfr-614-4925.xml and 12-cfr-614-4955.xml (pinned): "Servicer means the person responsible for" the receipt of the payments; "Notice to the servicer may ... take the form of a copy of the notice to the borrower."
- https://www.govinfo.gov/content/pkg/FR-2022-05-31/html/2022-10414.htm (2022-05-31, guidance), Notice 3 and 4: the notice goes with the loan data that "the lender transmits" to the servicer; "Neither the Act nor the Regulation contains an exception for affiliates." No answer names a lender that services its own loan. The questions and answers of 2022 (87 FR 32826) are guidance.
- https://www.govinfo.gov/content/pkg/FR-1996-08-29/html/96-21860.htm (61 FR 45684, 1996-08-29): the affiliate needs the notice because "the lender would ordinarily transmit a file to the servicer". The reason assumes a servicer that is another person.
- https://www.govinfo.gov/content/pkg/USCODE-2023-title42/html/USCODE-2023-title42-chap50-subchapIII-sec4104a.htm: 42 U.S.C. 4104a(a)(1) asks for written notice to the purchaser or lessee "and the servicer of the loan".

Confidence: medium. No agency text decides this case. Counsel must confirm that the retained copy in the loan file meets 614.4955(a) and (d) for the servicer.

The specification states this as a reading of this specification, not as text of the regulation. It adds two authority quotes to FZD-NOTICE: the definition of Servicer in 614.4925 (to the end of item (1)), and the last sentence of 614.4955(c) ("Notice to the servicer may be made electronically or may take the form of a copy of the notice to the borrower."). The outcomes are:

- `notice.institution_is_servicer` true: `notice.servicer_date` is not necessary. `notice.servicer_receipt_retained` stays necessary. False gives `not_satisfied`. Not recorded gives `unable_to_determine`.
- `notice.institution_is_servicer` false or not recorded, and `notice.servicer_date` absent: `unable_to_determine`. The missing facts name both facts. An absent fact never gives `satisfied`.

## FZD-NOTICE use of the sample form of appendix A

Kind: gap
Status: deferred

Raised on 2026-12-12 (audit finding FZD-F19 item 2). 614.4955(f) says that written notice with the language of appendix A is considered compliant. Appendix A is not pinned. No fact records the use of the sample form. The specification does not add one and keeps the test of the six content elements. Counsel or the operator decides whether to pin appendix A and add the fact `notice.sample_form_used`.

## FZD-NOTICE seller or lessor assurance only in a sale or lease

Kind: unclear
Status: open

Decided on 2026-12-12 (audit finding FZD-F19 item 3). Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

614.4955(e) applies to a "sale or lease transaction". The code accepts an assurance for each transaction. An assurance that is recorded as not retained gave `unable_to_determine` with the message "No borrower notice date is recorded".

Decision: an assurance replaces the notice to the borrower only in a sale or lease transaction. The requirement states this. A retained assurance in another transaction does not replace the notice. An assurance recorded as not retained is a fact of the record, and the message names it.

Basis: compliance_mcp/fzd/pack/sources/12-cfr-614-4955.xml (pinned 614.4955(e)): "within a reasonable time before the completion of the sale or lease transaction". Confidence: high.

## FZD-SERVICER-IDENTITY notice to FEMA of the servicer identity

Kind: gap
Status: open

Raised on 2026-12-12 (audit finding FZD-F06). 614.4960(a) (pinned) requires the institution to notify the Administrator of FEMA, or the designee, in writing of the identity of the servicer when it makes, increases, extends, renews, sells or transfers a loan that a building or mobile home in an SFHA secures. The specification had no requirement and no Out of scope line for it.

Decision (plan decision 3): a new requirement FZD-SERVICER-IDENTITY with the mark V, the fact `fema_servicer_notice.given`, and the outcomes `satisfied`, `not_satisfied` and `unable_to_determine`. It is due when `sfha.in_sfha` is true. The code, the catalog and the tests come in later steps of the plan. Until then the evaluator does not test it.

Paragraph (b), a change of servicer (60 days), is out of scope. Counsel must confirm that the sale or transfer of a loan is outside the one-transaction scope of this regime.

## FZD-F15 limits of the regime in one list

Kind: unclear
Status: applied

Raised on 2026-12-12 (audit findings FZD-F06, FZD-F07, FZD-F08, FZD-F15). The `scope_note` and the Out of scope section gave different limits, and neither gave all of them. The specification now has one Out of scope list. A later step takes the `scope_note` from it. The list names: escrow payment frequency (614.4935(a)(1)), the compliance aid (614.4930(c)(2)), determination fees (614.4950), more than one building or parcel, map revisions, life-of-loan tracking, a refused compliant private policy, a change of servicer (614.4960(b)) and detached structures (614.4932(c)).

The pinned text of 614.4932(c) is supported by the pinned file. The exemptions (a) and (b) of 614.4932 are a requirement change for a later step (FZD-F01). Detached structures need a judgement of use and of "serve as a residence"; the reviewer applies it by hand.

Scope also says that the pinned text applies from the transaction date 2019-07-01 (see "FZD-APPLICABILITY start date of the pinned text"), and that the pinned sections are 614.4920, 614.4925, 614.4930, 614.4932, 614.4935, 614.4940, 614.4945, 614.4950, 614.4955 and 614.4960. Each other section of subpart S, and appendix A and appendix B, is not pinned.

## FZD-FORCE-PLACEMENT stays although loan servicing is out of scope

Kind: unclear
Status: applied

Raised on 2026-12-12 (audit finding FZD-F15). The Out of scope list excludes loan servicing. 614.4945(a) is a duty that starts during the term of the loan. The requirement FZD-FORCE-PLACEMENT stays because the text puts the duty on the institution and tests it with facts of the case (the notification date, the 45 days and the purchase), not with a servicing system. The termination and refund duty of 614.4945(b) stays out of scope. See also "FZD-FORCE-PLACEMENT is a servicing duty".

## FZD-SERVICER-IDENTITY NFIP policy as the notice to FEMA

Kind: unclear
Status: open

Decided on 2026-12-12 (audit finding FZD-F06 and FZD-F19). Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

614.4960(a) (pinned on 2026-12-12 in compliance_mcp/fzd/pack/sources/12-cfr-614-4960.xml) asks the institution to notify the Administrator of FEMA in writing of the identity of the servicer. The new requirement FZD-SERVICER-IDENTITY is due when the property is in an SFHA. Paragraph (b), a change of servicer, is out of scope.

Decision: when the institution services the loan itself and an NFIP policy is in force, the purchase of the policy is the notice to FEMA, and the outcome is `satisfied`. For a private policy, the institution gives notice to the flood insurance provider.

Basis: https://www.govinfo.gov/content/pkg/FR-2022-05-31/html/2022-10414.htm (2022-05-31, guidance), Servicing 2: the purchase of an NFIP policy "will constitute notice to the Administrator of FEMA when the lender is servicing that loan". For a private policy "the lender should provide notice to the flood insurance provider". The questions and answers of 2022 (87 FR 32826) are guidance. Confidence: high. Counsel must confirm the reading for a loan that the institution services.

The specification states this as a reading of 614.4960(a) from guidance (Servicing 2). The guidance is not pinned, so the requirement keeps the basis `regulatory` and the mark V, and quotes only the pinned paragraph. The outcomes are:

- `notice.institution_is_servicer` true and an NFIP policy in force: `satisfied`, with no `fema_servicer_notice.given` necessary.
- Each other case: the fact `fema_servicer_notice.given` is necessary. Given gives `satisfied`, not given gives `not_satisfied`, not recorded gives `unable_to_determine`.
- A private policy in force does not make the notice. The institution gives notice to the provider, and the case must record `fema_servicer_notice.given`.

## FZD-ESCROW necessary facts and duplicate authority

Kind: error
Status: applied

Raised on 2026-12-12 (audit findings FZD-F05 and FZD-F11). The code reads an absent `term_months`, `lien_position` or `senior_lien_flood_insured` as "no exception" and gives `not_satisfied`. The specification now names these facts as necessary: `term_months`, `lien_position`, and `senior_lien_flood_insured` when the lien is subordinate. An absent necessary fact gives `unable_to_determine`. An absent `heloc` or `nonperforming_90_days` means false (see "FZD-ESCROW absent heloc and nonperforming_90_days facts").

The requirement had a second authority with the cite "12 CFR 614.4935(c)" and a quote from the first line of (c)(1). That authority is a duplicate of 614.4935(c)(1). The specification removes it and keeps the authority of 614.4935(c)(1). The old code message that cites the parent 614.4935(c) must cite 614.4935(c)(1). A later step changes the code.

## FZD-FORCE-PLACEMENT force placement date before the notification date

Kind: gap
Status: applied

Raised on 2026-12-12 (audit finding FZD-F12). 614.4945(a) says that the institution buys insurance if the borrower fails to obtain it "within 45 days after notification". A force placement date before the notification date cannot be a purchase that follows the notification. The code accepts each recorded date, and its message says that the purchase came after the 45-day period. The specification now gives `review_required` for a force placement date before the notification date. A reviewer decides if the record is wrong or if an earlier purchase was a different event. This is a reading of this specification: the text gives no outcome for this case.

## Mapping of the outcomes to the result (S-1 and S-3)

Kind: error
Status: applied

Raised on 2026-12-12 (suite conventions S-1 and S-3). The old mapping (see "FZD-APPLICABILITY result when a notice duty is broken") gave the classification Unable To Determine and the result Non-Compliant when the designation could not be decided and FZD-NOTICE was `not_satisfied`. The specification now states the mapping: when a rule is `not_satisfied` and the coverage rule FZD-APPLICABILITY is `unable_to_determine`, the result is Potential Issue and the status is Unable To Determine. FZD-NOTICE stays a violation when `sfha.in_sfha` is true. S-3 does not apply, because no requirement has the mark P or S. A later step changes the code to follow this mapping.

## Quotes that stop before a condition

Kind: error
Status: applied

Raised on 2026-12-12 (audit finding FZD-F16). Four quotes ended before a condition that the rule tests or states. The specification extends each one with pinned text, and each stays under 1500 characters: 614.4935(c)(1) (conditions (ii)(A) and (B)), 614.4930(c)(3)(ii) (the surplus lines clause), 614.4930(c)(3)(iii) (the common expense condition) and 614.4955(c) (the servicer time limit "no later than the time the System institution provides other similar notices to the servicer"). The specification also gives each authority of a requirement its own cite, where two authorities had the same cite. Only the cite changed for those.

## FZD-SERVICER-IDENTITY with the S-1 mapping

Kind: unclear
Status: open

Raised on 2026-12-12 (step e08-own-servicer). The Mapping section names FZD-NOTICE as the only rule that stays a violation when FZD-APPLICABILITY is `unable_to_determine`. FZD-SERVICER-IDENTITY is also due when `sfha.in_sfha` is true, whether or not insurance is available. The evaluator builds the more restrictive reading: a `not_satisfied` FZD-SERVICER-IDENTITY gives Non-Compliant like FZD-NOTICE. Each other failed rule gives Potential Issue with the status Unable To Determine. The specification must name FZD-SERVICER-IDENTITY in the exception, or the evaluator changes.
