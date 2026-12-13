---
gist: "Read me when: you review the gaps and open questions of the lending and leasing limit regime."
---

# LLIM regime specification issues

An entry with the status `open` is a change that a later step must make. An entry with the status `applied` is in the specification, or is closed with an answer. An entry with the status `deferred` is a duty or a question that this plan does not add to the evaluator.

Each answer of the plan `regaudit-llim` below was decided by the plan author for the owner on 2026-12-11. Counsel must confirm each answer. No lawyer reviewed one.

## No consumer purpose exemption

Kind: unclear
Status: applied

- Text: the pinned sections have no exemption for an agricultural or business purpose. 12 CFR 614.4353 applies to each loan of a direct lender association to a borrower. 614.4350(c) has no purpose condition.
- Code: LLIM-COVERAGE does not read the loan purpose.
- Specification: LLIM-COVERAGE does not read the loan purpose.
- Closed: class 2 answer of the audit report. Counsel confirms.

## Plan violation for a transaction that makes no loan

Kind: gap
Status: applied

- Question (LLIM-F02): does the review give LLIM-VIOLATION-PLAN for a recorded violation when the present transaction makes no loan?
- Text: 12 CFR 614.4360(c): "For all lending and leasing limit violations except those exempted under § 614.4360(b)(3), within 90 days of the identification of the violation, the institution must develop a written plan". The duty does not depend on the kind of the present transaction.
- Code: LLIM-COVERAGE `does_not_apply` stops each other rule. A recorded violation with no plan then gives Not Covered and Not Applicable.
- Specification: LLIM-COVERAGE says "no other rule" and the Scope and Out of scope sections disagree on the plan.
- Decision: yes. LLIM-COVERAGE stops the other rules only for a lender that is not a direct lender association and for an excluded borrower. For a transaction that makes no loan, the evaluator still gives LLIM-VIOLATION-PLAN when the case records a violation. Step `s03-coverage-and-plan` writes it.
- Basis: (1) https://www.govinfo.gov/content/pkg/FR-1993-07-28/pdf/FR-1993-07-28.pdf: final rule 58 FR 40311 (1993-07-28), preamble at 40317, on the purpose of the plan under 614.4360(c). The file is a PDF and is not pinned. This entry does not quote it. Confidence: high.
- Status of the answer: decided by the plan author for the owner on 2026-12-11; counsel must confirm that the review of a transaction that makes no loan reports the plan duty for a violation that the file records.

## Definitions of loan and commitment

Kind: gap
Status: applied

- Question (LLIM-F10): does the total hold each obligation that 614.4350 calls a loan or a commitment?
- Text: 614.4350(c): "The term “loan” includes loans and leases outstanding, obligated but undisbursed commitments to lend or lease, contracts of sale, notes receivable, other similar obligations, guarantees, and all types of leases." 614.4350(b) defines a commitment as a legally binding obligation that includes the duty to "purchase or participate in loans or leases, or pay the obligation of another".
- Code: the schema describes the obligations in `borrower_loans` and the undisbursed commitment. The case uses one loan list for these obligations.
- Specification: the Scope defines both terms. LLIM-TOTAL-INCLUSIONS cites 614.4350(c) for the obligations that count as loans.
- Decision: the person who prepares the case records each obligation that the definition covers in the loan list. The evaluator checks each recorded amount.
- Status of the answer: decided by the plan author for the owner on 2026-12-11; counsel must confirm that one list of loans is enough for the other obligations of the definition.

## Authority of LLIM-RELATED-DESIGNATION

Kind: unclear
Status: applied

- Question (LLIM-F11): which text supports the test that an attributed loan is in the total?
- Text: 614.4358(a)(3): "Loans attributed to a borrower in accordance with § 614.4359." 614.4359(b) requires "provisions for appropriately designating" the loans of a related borrower. The paragraph is a duty of the institution to make provisions. It does not say that a loan file shows the duty.
- Code: LLIM-RELATED-DESIGNATION is `not_satisfied` when an attributed loan is not in the total.
- Specification: 614.4358(a)(3) and the lead-in of 614.4359(a) support including the attributed amount in the total.
- Decision: the specification reads the duty in 614.4359(b) to make provisions for designation as a file check for the designation of each attributed loan.
- Status of the answer: decided by the plan author for the owner on 2026-12-11; counsel must confirm the per-loan reading of 614.4359(b).

## Grandfathered loans

Kind: gap
Status: open

- Text: 12 CFR 614.4360(a) and (d) except loans and leases under 614.4361. The pack now pins 614.4361 (`compliance_mcp/llim/pack/sources/12-cfr-614-4361.xml`). Paragraph (a): "A loan (not including a commitment) made or attributed to a borrower prior to the effective date of this subpart, which does not comply with the limits contained in this subpart, will not be considered a violation of the lending and leasing limits during the existing contract terms of such loans. A new loan must conform with the rules set forth in this subpart." Paragraph (b): "A commitment made prior to the effective date of these regulations which exceeds the lending and leasing limit may be funded to the full extent of the legal commitment. Any advances that exceed the lending and leasing limit are subject to the provisions prescribed in § 614.4360."
- Code: LLIM-TRANSITION-COMMITMENT checks the recorded advance and uses the effective date from the rule pack.
- Specification (step `s05-transition`, revision 3): the rule LLIM-TRANSITION-COMMITMENT tests an advance on a commitment made before 2012-07-01. When it is `satisfied`, LLIM-LIMIT is `review_required` for a total over the limit. When a fact is not recorded, it is `unable_to_determine`, and LLIM-LIMIT is `unable_to_determine`. With no recorded commitment date, a total over the limit stays `not_satisfied`. LLIM-VIOLATION-PLAN is `does_not_apply` when the rule is `satisfied` and the case records no violation. An old loan stays in the total of a new loan (614.4361(a)).
- Question (LLIM-F08): does the evaluator apply the transition exception of 614.4361(b) to an advance on a commitment made before the effective date, and which date applies?
- Decision (plan author for the owner, 2026-12-11): this decision reverses the owner decision of 2026-12-10, which gave `not_satisfied` for each advance because 614.4361 was not pinned. Yes, the exception applies. The date is 2012-07-01, the start of the 15 percent limit. The original subpart is effective from 1994-01-01. A new rule LLIM-TRANSITION-COMMITMENT tests a recorded commitment made before 2012-07-01. When the rule is `satisfied` and the total is over the limit, LLIM-LIMIT is `review_required`. With no recorded commitment date the outcome stays `not_satisfied`, and an old loan stays in the total of a new loan, as 614.4361(a) says. Steps `s05-transition` and `e06-transition` write it.
- Basis: (1) https://www.govinfo.gov/content/pkg/FR-2010-08-18/html/2010-20367.htm: proposed rule 75 FR 50936, part III.H, on how the FCA reads 614.4361: loans and commitments made before the effective date of the subpart or of the amendments, if they complied with the limit when made (pinned: `fr-2010-20367.htm`). (2) https://www.govinfo.gov/content/pkg/FR-2011-05-24/html/2011-12771.htm: final rule 76 FR 29992 at 29994, which grandfathers existing loans under the transition provisions unless changed terms make a new loan (pinned: `fr-2011-12771.htm`). (3) https://www.govinfo.gov/content/pkg/FR-2012-07-03/html/2012-16318.htm: notice 77 FR 39387, which gives 2012-07-01 as the effective date of the amendment (pinned: `fr-2012-16318.htm`). (4) https://www.govinfo.gov/content/pkg/FR-1993-07-28/pdf/FR-1993-07-28.pdf: final rule 58 FR 40311 (1993-07-28), effective 1994-01-01, preamble at 40320, which says that the plan of 614.4360(c) does not apply to a grandfathered loan. The file is a PDF and is not pinned. This entry does not quote it. Confidence: medium.
- Difference from the pinned text: 614.4361(b) names "the effective date of these regulations", which is the date of the subpart (1994-01-01). The specification uses 2012-07-01, as the decision above says, and reads the 15 percent limit as the limit of the transition. The condition "complied with the regulatory lending limit when made" comes from the preamble of 75 FR 50936, not from the text of 614.4361(b). The specification makes it a condition of `satisfied`, which is the more restrictive reading.
- Open question for counsel: the second sentence of 614.4361(b) says that an advance above the limit is "subject to the provisions prescribed in § 614.4360". Does this mean that no plan under 614.4360(c) is due for an advance within a transition commitment? Also, is compliance with the limit when the commitment was made a condition? The preamble of 75 FR 50936 says so, and the text of 614.4361(b) does not.
- Status of the answer: decided by the plan author for the owner on 2026-12-11; counsel must confirm.

## Exemptions from 12 CFR 615.5090

Kind: gap
Status: applied

- Text: 12 CFR 614.4360(a) and (b) say that a violating loan complies with 615.5090, with exemptions for a decline in permanent capital (b)(1) and for advances on a commitment that was within the limit when it was made (b)(2). 615.5090 is not pinned.
- Code: no rule for 615.5090.
- Specification: Out of scope lists treatment under 615.5090 and the exemptions that 614.4360(b) provides for that treatment. LLIM-VIOLATION-PLAN still tests the separate duty in 614.4360(c).
- Closed: class 2 answer of the audit report. The scope exclusion rests on the cross-reference in pinned 614.4360(a) and (b).

## Advance on an earlier commitment

Kind: unclear
Status: applied

- Text: 614.4350(c) says that an advance of new funds makes a loan. 614.4353 prohibits a loan over the limit. 614.4360(b)(2) exempts an advance on a commitment that was within the limit only from 615.5090, not expressly from 614.4353. The lead-in of 614.4360(b) calls that loan "a loan that violates the lending and leasing limit", and 614.4360(c) requires a plan for each violation except (b)(3).
- Code: such an advance over the limit is `not_satisfied`.
- Specification: LLIM-LIMIT reads this strictly: such an advance over the limit is `not_satisfied`. The one exception is a commitment made before 2012-07-01 (issue "Grandfathered loans").
- Closed: class 2 answer of the audit report. The text supports `not_satisfied`. Counsel confirms.

## Extension after a merger

Kind: unclear
Status: open

- Text: 614.4360(b) names an exemption from 615.5090. Paragraph (b)(3) also permits an extension or renewal for 1 year. It does not say that 614.4353 does not apply. It does not say if the cap is for the total of the advances in the period.
- Code: the case gives all advances of the period, with this one, as one amount. The evaluator checks `extension_or_renewal_end_date` against the first anniversary of the merger or acquisition.
- Specification: LLIM-LIMIT is `review_required`, not `satisfied`. LLIM-MERGER-ADVANCE counts all advances of the period.
- Question (LLIM-F07): must the period of an extension or renewal end not later than 1 year after the merger or acquisition? 614.4360(b)(3): "Such a loan may be extended or renewed, for a period not to exceed 1 year from the date of such merger or acquisition". The specification tested only the date of the transaction.
- Decision (plan author for the owner, 2026-12-11): yes, as 614.4360(b)(3) reads. LLIM-MERGER-ADVANCE reads a new fact, the end date of the extension or renewal. `satisfied` needs an end date not later than 1 year after the merger or acquisition. `not_satisfied` when it is later. `unable_to_determine` when it is not recorded. Steps `s04-permission-rules`, `e05-new-facts` and `e04-permission-rules` write it. Step `s04-permission-rules` wrote the specification. LLIM-MERGER-ADVANCE is also `unable_to_determine` when the case records a merger excess and the total without the permission is not over the limit.
- Basis: (1) https://www.govinfo.gov/content/pkg/FR-1993-07-28/pdf/FR-1993-07-28.pdf: final rule 58 FR 40311 (1993-07-28), preamble at 40317, on the renewal or extension for not more than 1 year from the date of the merger, and on the balances that exceed the limit after that year. The file is a PDF and is not pinned. This entry does not quote it. Confidence: high.
- Open questions for counsel: (1) which year is "the prior calendar year" in the cap, (2) is the cap for all advances of the period, and (3) does (b)(3) displace 614.4353. Counsel must confirm the answer above.

## Market value decline of United States obligations

Kind: gap
Status: applied

- Text: 614.4358(b)(3) gives the institution 5 business days to bring a loan into conformance after the market value declines.
- Code: no rule for the 5 business days.
- Specification: no requirement. The duty occurs after the loan is made. The sentence starts with a decline after the loan is made, so it is in the Out of scope line on compliance after the date of the loan.
- Closed: class 2 answer of the audit report. Counsel confirms.

## Compliance at all times after the loan

Kind: gap
Status: applied

- Text: 614.4360(a) and (d) require compliance at all times after the loan or lease is made.
- Code: the date of the loan only.
- Specification: LLIM-LIMIT tests the date of the loan only. Later monitoring is loan servicing. One exception: the plan of 614.4360(c) for a recorded violation (issue "Plan violation for a transaction that makes no loan").
- Closed: class 2 answer of the audit report. Counsel confirms.

## Guaranty agreements

Kind: gap
Status: applied

- Text: 614.4358(b)(2) refers to the provisions of 614.4345. The pack now pins that section (`compliance_mcp/llim/pack/sources/12-cfr-614-4345.xml`). The section is one sentence on guaranty agreements under which a percentage of the risk of specific loans is assumed. It covers agreements by or among System banks and associations, not each System institution.
- Code: the description of `agreement_under_614_4345` gives the words of 614.4345.
- Specification: LLIM-EXCLUSION-SYSTEM-GUARANTY reads a recorded fact that the agreement is under 614.4345. It does not test the agreement.
- Closed: class 2 answer of the audit report. Counsel confirms.

## Excluded borrowers

Kind: gap
Status: deferred

- Text: the definition of borrower in 614.4350(a) refers to section 1.7(b) of the Act and to subpart P. Neither is pinned.
- Code: reads the fact `borrower_complies_with_system_borrower_criteria`.
- Specification: LLIM-COVERAGE reads a recorded fact that the association or institution complies with the criteria.

## Underwriting standards

Kind: gap
Status: deferred

- Text: 614.4359(a)(1)(ii) refers to the standards of 614.4150. That section is not pinned.
- Code: reads the facts of the recorded analysis.
- Specification: LLIM-ABUNDANCE-OF-CAUTION reads the recorded analysis. It does not test the standards.

## Look-through notes and bank limits

Kind: gap
Status: applied

- Text: 614.4359(a)(1)(iii) exempts look-through notes of banks for cooperatives and agricultural credit banks under 614.4357. That section is not pinned.
- Code: no rule for look-through notes.
- Specification: no requirement. The limits of a bank are out of scope. Open question: does an agricultural credit association with title III authority exist for which this exemption matters?
Decision (orchestrator, owner direction 2026-12-10): the limits of a bank, with the look-through note exemption, stay out of scope. The demonstration reviews an association loan against the association limit.

## Content of the limit base

Kind: gap
Status: deferred

- Text: 614.4351(a) builds the base from total capital under part 628, with adjustments.
- Code: reads the base as a fact.
- Specification: no requirement for the amount. The case gives the base. LLIM-LIMIT-BASE tests the date only.

## Attribution table and text differ

Kind: contradiction
Status: deferred

- Text: 614.4359(a)(2)(ii) says that operations are commingled when separation materially affects the economic survival of the operations and their ability to repay. Table 1 of 614.4359(c) says "repayment capacity" and does not name economic survival. The table also marks the abundance of caution case "No" and does not state the documentation condition of (a)(1)(ii).
- Code: follows paragraph (a).
- Specification: the requirements follow paragraph (a), not the table. Counsel must confirm this reading. Two notes:
- Note on LLIM-F09: paragraph (a)(1)(ii) says "a guarantee taken out of an abundance of caution". Table 1 says "Borrower's liability is taken out of an abundance of caution". The specification follows paragraph (a).
- Note on LLIM-F13: the definition of commingled in paragraph (a)(2)(ii) names economic survival and ability to repay. The table does not name economic survival.
- Question (LLIM-F09): is the abundance of caution exception only for a guarantee, as 614.4359(a)(1)(ii) says, or for each liability, as Table 1 says?
- Decision (plan author for the owner, 2026-12-11): only for a guarantee. LLIM-ABUNDANCE-OF-CAUTION is `satisfied` only when the case records that the liability is a guarantee. It is `not_satisfied` when the case records another kind. It is `unable_to_determine` when the kind of liability is not recorded. Steps `s04-permission-rules` and `e05-new-facts` write it.
- Basis: (1) https://www.govinfo.gov/content/pkg/FR-1993-07-28/pdf/FR-1993-07-28.pdf: final rule 58 FR 40311 (1993-07-28), preamble at 40314, which speaks of guarantees only and says what happens to the guaranteed portion with no documentation. The file is a PDF and is not pinned. This entry does not quote it. Confidence: high.
- Open question for counsel: does Table 1 of 614.4359(c) widen the exception to a liability that is not a guarantee? The plan author decided that it does not. Counsel must confirm.

## Indirect liability and joint obligations

Kind: unclear
Status: applied

- Text: 614.4359(a)(1)(i) limits the attributed amount to the liability of the borrower. It does not say how to count a loan that two of these rules attribute.
- Code: each loan ID occurs one time. A case that lists one ID two times is not valid.
- Specification: one amount is counted one time. When control or interdependence also applies, the full loan is attributed. Open question: is this the practice of the institution?
Decision (orchestrator, owner direction 2026-12-10): yes. One amount is counted one time, and control or interdependence attributes the full loan.

## FCA administrative action

Kind: gap
Status: applied

- Text: 614.4360(e) keeps the authority of the FCA to take administrative action.
- Code: no rule.
- Specification: Out of scope lists FCA administrative action under 614.4360(e).
- Closed: class 2 answer of the audit report. The paragraph preserves an authority of the FCA.

## Institution limits

Kind: gap
Status: applied

- Text: the pinned sections of the limit set no internal limit that is lower than 15 percent and no policy for approval near the limit. 12 CFR 614.4362 (pinned: `compliance_mcp/llim/pack/sources/12-cfr-614-4362.xml`) is a duty of the board: it must adopt a written policy to "measure, limit and monitor exposures to concentration risks". The quantitative methods of that policy must cover a single borrower. The pack has no source for the policy of an institution.
- Code: no institution policy rule. The evaluator does not test a limit of the policy of 614.4362.
- Specification: Out of scope lists the board policy under 614.4362, including any stricter single-borrower limit. Open question: what internal hold limit does the institution use? Counsel confirms the scope.
Decision (orchestrator, owner direction 2026-12-10): none below the regulation limit. The demonstration tests the 15 percent limit only.

## LLIM-COVERAGE

Kind: unclear
Status: applied

- Text: 614.4350(a) excludes some associations and institutions from the definition of borrower.
- Code: when the case does not record the kind of borrower, the outcome is `unable_to_determine`.
- Specification: the `unable_to_determine` line of LLIM-COVERAGE now names the kind of borrower ("of lender, of transaction or of borrower"). Step `s03-coverage-and-plan` wrote it.
- Purchase (LLIM-F12): the definition of a loan in 614.4350(c) includes credit purchased from another lender. LLIM-COVERAGE cites that sentence for the `purchase` transaction kind.
- Plan dates: in LLIM-VIOLATION-PLAN, a plan date before the identification date is `unable_to_determine` (LLIM-F18). The dates conflict, or the plan is for another violation.
- Scope: the Out of scope line on a violating loan is limited to 12 CFR 615.5090, so that it agrees with the Scope section (LLIM-F02).

## Unknown coverage with a recorded failure

Kind: gap
Status: open

- Code: when LLIM-COVERAGE is `unable_to_determine`, the evaluator gives Unable To Determine for the classification, status and compliance result, even when a rule is `not_satisfied`.
- Specification: suite convention S-1 gives Potential Issue for the compliance result when coverage is unknown and a rule is `not_satisfied`. The classification and status are Unable To Determine.
- Verification: step `e08-boundary-tests` changes the evaluator and tests this case.

## LLIM-TOTAL-INCLUSIONS

Kind: unclear
Status: applied

- Text: 614.4358(a) names the amounts of the total. It does not say how a loan file shows that its total holds them.
- Code: each item has the fact `in_total`. The total in the file must also be not less than the sum of the amounts up to the rule: own loans and the new amount, then purchased interests, then attributed loans. So one short total can fail more than one of these rules. The same applies to LLIM-PURCHASED-INTERESTS and LLIM-RELATED-DESIGNATION. An absent `in_total` is `unable_to_determine`.
- Specification (revision 3): the term "The total is the sum" and the three rules give the method. Each amount has the fact `in_total`. The rule compares the total in the file with the sum of the amounts up to the rule, minus each exclusion that is `satisfied` (the lower bound) or `satisfied` or `unable_to_determine` (the upper bound). A shortfall that holds against the lower bound only, and not against the upper bound, is `unable_to_determine` (audit LLIM-F03). A total in the file that is more than the gross recorded total is a conflict: LLIM-LIMIT is `unable_to_determine` and names `total_in_file`, unless the recorded amounts alone are over the limit (audit LLIM-F01). LLIM-TOTAL-INCLUSIONS gives `unable_to_determine` for the same conflict.
- Closed: answer of the audit report (class 3). The evaluator follows in step `e01-file-total`. Counsel confirms the method.

## Charged-off amount with no recorded collectibility

Kind: unclear
Status: applied

- Text: 614.4358(a)(1) leaves a charged-off amount out only to the extent that it is not legally collectible.
- Code: only a recorded `charged_off_not_legally_collectible` amount leaves the total.
- Specification (revision 3): the same rule. With no recorded uncollectible amount, the full charged-off amount stays in the total. LLIM-TOTAL-INCLUSIONS says so.
- Closed: class 2 answer of the audit report. Counsel confirms.

## Purchase with no purchased interest

Kind: unclear
Status: applied

- Text: 614.4358(a)(2) puts purchased interests in the total.
- Code: a transaction of the kind `purchase` with an empty list of interests is `unable_to_determine` for LLIM-PURCHASED-INTERESTS, while LLIM-LIMIT is `satisfied` on the same facts.
- Specification (revision 3): for a transaction of the kind `purchase`, the new amount holds the purchased amount. An empty recorded list of purchased interests is then `does_not_apply`, and the interest is not counted two times.
- Closed: answer of the audit report (class 3). The evaluator follows in step `e01-file-total`. Counsel confirms.

## More than one exclusion claim on one loan

Kind: unclear
Status: applied

- Text: 614.4358(b) excludes "Any loan or portion of a loan" under each paragraph. It does not say if two portions can overlap.
- Code: only the largest claim on one loan counts. So the total can be too high, never too low (probe P50). Step `e04-permission-rules` changes the code.
- Specification (step `s04-permission-rules`): two exclusion claims on one loan count as separate portions only when the case records it. Otherwise, when the sum of the claims changes the outcome of LLIM-LIMIT, LLIM-LIMIT is `unable_to_determine`. One amount is counted one time.
- Status of the answer: decided by the plan author for the owner on 2026-12-11; counsel must confirm.

## Exclusion and liability on one loan

Kind: unclear
Status: applied

- Text: 614.4359(a)(1)(i) limits the attributed amount to the liability. It does not say how an excluded portion of that loan changes the liability.
- Code: the attributed amount is the smaller of the liability and the loan amount minus the excluded portion.
- Specification: silent. Open question: must the excluded portion reduce the liability amount?
Decision (orchestrator, owner direction 2026-12-10): it reduces the loan amount, not the liability. The attributed amount is the smaller of the liability and the loan amount minus the excluded portion.

## Failed exception or exclusion claim

Kind: unclear
Status: applied

- Text: 614.4358(b) says that the listed loans "may be excluded". 614.4359(a)(1)(ii) and 614.4360(b)(3) also permit and do not require. A failed permission breaks no duty by itself.
- Code: a `not_satisfied` claim rule gives the compliance result `Non-Compliant`, also when the total keeps the amount and is within the limit (probes P7, P8, P21). Step `e04-permission-rules` changes the code.
- Specification (step `s04-permission-rules`): the permission rules are the six exclusion rules, LLIM-ABUNDANCE-OF-CAUTION and LLIM-MERGER-ADVANCE. When a failed permission rule is the only finding, the compliance result is Potential Issue. LLIM-TOTAL-INCLUSIONS and LLIM-LIMIT carry a violation. When the case records a merger excess and the total without the permission is not over the limit, LLIM-MERGER-ADVANCE is `unable_to_determine`, because the facts conflict.
- Basis: the audit findings LLIM-F04 and the probes P7, P8 and P21. The pinned text of 614.4358(b) says "may be excluded". Confidence: medium.
- Status of the answer: decided by the plan author for the owner on 2026-12-11; counsel must confirm that a failed permission alone is not a violation.

## Abundance of caution and guarantee

Kind: unclear
Status: applied

- Text: 614.4359(a)(1)(ii) first sentence: "This section does not require attribution of a guarantee taken out of an abundance of caution." The exception is for a guarantee.
- Specification (step `s04-permission-rules`): LLIM-ABUNDANCE-OF-CAUTION is `satisfied` only when the case records that the liability is a guarantee. It is `not_satisfied` for another kind, and `unable_to_determine` when the kind is not recorded. The note under "Attribution table and text differ" has the open question for counsel. The probe P5 gives no `satisfied` now.

## Date of the pack values

Kind: unclear
Status: applied

- Text: the last amendment note in the pinned sections is of 2021-10-01 (614.4351). That amendment changed none of the values. The 15 percent limit of 614.4353 is from the amendment that 77 FR 39387 dates 2012-07-01 (pinned: `fr-2012-16318.htm`). 614.4359 and 614.4360 are from 1999.
- Applied in `e07-missing-reasons`. The pack uses `reference_data` under suite convention S-4. Its values start on 2012-07-01, the effective date of the 15 percent limit in pinned source `fr-77-39387`. The other percentages and periods were already in effect.
- For a loan before 2012-07-01, the evaluator reports that the pack has no values for the recorded date. LLIM-TRANSITION-COMMITMENT uses the same effective date.
- Closed: class 2 answer of the audit report. Counsel confirms.
