---
gist: "Read me when: you build the ATR evaluator, or you review the gaps and open questions of the ATR regime."
---

# ATR regime specification issues

An entry with the status `open` is a change that a later step must make. An entry with the status `deferred` is a duty or a question that this plan does not add to the evaluator. This regime has no earlier code.

## Definitions in sections that are not pinned

Kind: gap
Status: deferred

- Text: 12 CFR 1026.43 uses terms of 1026.2(a)(19) (dwelling), 1026.2(a)(20) (open-end credit), 1026.18(s) (balloon payment, interest-only, negative amortization, fixed-rate and step-rate mortgage), 1026.20(a) (refinancing), 1026.32 (points and fees, prepayment penalty, total loan amount), 1026.35(a) (higher-priced mortgage loan), 1026.35(b)(2)(iii) (small creditor conditions), 1026.36 (mortgage broker, loan originator) and the official commentary.
- Code: none.
- Specification: the case gives each result as a fact. No requirement tests a definition.

## Annual dollar amounts have no pinned source and no policy source

Kind: gap
Status: open

- Reopened (plan `regaudit-atr`, step s01-issues): audit finding ATR-F05 shows that the pack amounts for 2026 are the base amounts that the regulation prints. They are not the amounts of comments 43(e)(3)(ii)-1 and 43(e)(2)(vi)-3. `ATR-QM-POINTS-FEES` gives a false `not_satisfied` for most loans, and a false `satisfied` in two bands: a loan amount of $12,500 to less than $17,245 (pack limit $1,000; 2026 limit 8 percent of the total loan amount) and of $60,000 to less than $82,775 (pack limit $3,000; 2026 limit 5 percent of the total loan amount). `ATR-QM-PRICE` gives a false `not_satisfied`. The 2025 amount of tier D is $1,348, not $1,305.
- New decision (plan author for the owner, 2026-12-11; counsel must confirm): the pack uses the amounts of the official commentary. A new pack file `pack/annual_amounts.yaml` (source type `reference_data`) holds one dated record for each year from 2024 to 2027. `ATR-QM-POINTS-FEES` and `ATR-QM-PRICE` quote the comment for each year. A consummation date outside these years gives `unable_to_determine`. This reverses the owner decision of 2026-12-10 below.
- Basis: https://www.govinfo.gov/content/pkg/FR-2026-12-10/html/2026-25165.htm (91 FR 80837, the amounts to 2027 and the correction of 2025 to $1,348); https://www.ecfr.gov/api/versioner/v1/full/2026-12-08/title-12.xml?part=1026&appendix=Supplement%20I%20to%20Part%201026 (comment 43(e)(3)(ii)-1.xii for 2026); https://www.govinfo.gov/content/pkg/FR-2024-12-02/html/2024-27553.htm (89 FR 95080, 2025); https://www.govinfo.gov/content/pkg/FR-2023-09-21/html/2023-20476.htm (88 FR 65113, 2024). Confidence: high.
- Counsel confirms: the year of the consummation date selects the amounts, and the years before 2024 can stay out of the pack.
- Specification (revision 5, step s06-annual-amounts): "Pack values" holds the amounts for 2024 to 2027. Each amount is in a quote of the pinned source `fr-91-80837`. `ATR-QM-POINTS-FEES` and `ATR-QM-PRICE` have one authority for each year. The 2025 points and fees tiers have two authorities, because the page mark `[[Page 80844]]` falls between tier B and tier C.
- Difference with the pinned text: comment 43(e)(3)(ii)-1.xi.D of Supplement I (`12-cfr-1026-supplement-i.xml`) prints $1,305 for 2025. Source `fr-91-80837` prints $1,348 and corrects it. The specification does not quote Supplement I for an amount. Audit finding ATR-F05 asks for a check against the Federal Register: the pinned source confirms $1,348.
- Specification (ATR-F06, step s06-annual-amounts): a rule that needs a dated amount reports the missing fact `pack_amounts_for_consummation_date`, never `consummation_date`. `ATR-CONSIDER-DTI` and `ATR-DTI-AGREEMENT` need no dated amount.
- Earlier text of this entry:
- Decision needed: the institution (compliance) must give the current annual amounts from the official commentary, or the commentary must be pinned. A requirement with the mark S cannot hold them: each requirement has a rule ID, and a regulatory requirement cannot cite a policy file. The specification now states the demonstration values in "Pack values".
- Text: 12 CFR 1026.43(e)(3)(ii) and (e)(2)(vi) say that the dollar amounts change on January 1 and refer to the official commentary for the current amounts. The commentary is not pinned. The amounts that the pinned text prints are not shown to be the current amounts.
- Code: `pack/thresholds.yaml` holds demonstration values for consummation dates in 2026. They are the amounts that the pinned text prints, and the file says that they are not shown to be current. The manifest lists the file as an `institution_policy` source. The file also holds made-up tolerances for the agreement of the value of `ATR-CONSIDER-DTI` with the totals (0.05 points, 0.50 dollars).
- Specification: `ATR-QM-POINTS-FEES` and `ATR-QM-PRICE` read the amounts from pack values with an effective date. The evaluator step adds the values. When it makes values up for the demonstration, it states that in the pack file. A later specification step adds a requirement with the mark S that cites the pack file.
Decision (orchestrator, owner direction 2026-12-10): the demonstration amounts in the pack, an institution policy source, are the amounts for consummation dates in 2026. No separate requirement with the mark S is added, because a regulatory rule cannot cite a policy file and no new rule is needed to read a value. (Reversed by the new decision above.)

## Safe harbor and presumption of compliance

Kind: gap
Status: open

- Text: 12 CFR 1026.43(e)(1) says that a qualified mortgage complies, or is presumed to comply, with paragraph (c). Paragraph (e)(1)(ii)(B) gives the way to rebut the presumption. Paragraph (c)(2) begins "Except as provided otherwise in paragraphs (d), (e), and (f)".
- Audit: the evaluator gives `Non-Compliant` for a loan that the file calls a general qualified mortgage, with each `ATR-QM-*` result `satisfied`, because of a paragraph (c) factor that paragraph (e)(1) does not require.
- Decision (plan author for the owner, 2026-12-11; counsel must confirm): when the file calls the loan a general qualified mortgage, each `ATR-QM-*` result and each of the five income and debt results is `satisfied`, and the loan is not a higher-priced covered transaction, a failed rule that only paragraph (c) requires gives `Potential Issue` and `Review Required`, not `Non-Compliant`. The evaluator still does not give the safe harbor or the presumption. Basis: the words of (c)(2) above. Confidence: medium.
- Question for counsel: may the evaluator give this result without the safe harbor?
- Note: the (b)(4) second sentence (the maximum rate in the first five years for the higher-priced test) becomes a defect if a safe harbor is added later.
- Specification (before this plan): the evaluator checks paragraph (c) for each covered loan. It does not give the safe harbor, because it cannot decide each condition of a qualified mortgage from the pinned text. This is the more restrictive reading. A reviewer can find that a loan with a finding under paragraph (c) complies.
- Specification (revision 5, step s04-applicability-and-results): "How the requirements work together" states the result mapping. The rules that only paragraph (c) requires are `ATR-DETERMINATION`, `ATR-CONSIDER-EMPLOYMENT`, `ATR-PAYMENT-CALCULATION`, `ATR-SIMULTANEOUS-LOAN`, `ATR-MORTGAGE-OBLIGATIONS`, `ATR-CONSIDER-CREDIT-HISTORY` and `ATR-VERIFY-EMPLOYMENT`. Probe cases Q2 (credit history not considered) and Q3 (simultaneous loan payment not considered) give `Potential Issue` and `Review Required`. The test "not a higher-priced covered transaction" uses the maximum rate of the first five years for a rate that can change (1026.43(b)(4), second sentence; audit finding ATR-F19). The five income and debt results that must be `satisfied` are `ATR-CONSIDER-INCOME`, `ATR-CONSIDER-DEBTS`, `ATR-CONSIDER-DTI`, `ATR-VERIFY-INCOME` and `ATR-VERIFY-DEBTS`.

## General qualified mortgage conditions that no requirement tests separately

Kind: gap
Status: deferred

- Text: 12 CFR 1026.43(e)(2)(v) tells the creditor to consider and verify income, assets, debts, alimony, child support and the debt-to-income ratio or residual income, with the payment of paragraph (e)(2)(iv).
- Code: none.
- Specification: the `ATR-CONSIDER-*` and `ATR-VERIFY-*` requirements test the consideration and the verification. No requirement tests the ratio again with the payment of paragraph (e)(2)(iv).

## Other qualified mortgage types

Kind: gap
Status: deferred

- Text: 12 CFR 1026.43(e)(4), (e)(5), (e)(6), (e)(7) and (f) define agency, small creditor, temporary balloon, seasoned and balloon-payment qualified mortgages, with transfer conditions.
- Code: none.
- Specification: the designation `other` gives `review_required`. The conditions refer to rules of other agencies and sections that are not pinned, or to events after origination (transfer, payment performance), which are loan servicing. Paragraph (e)(6) applies only to applications before 2016-04-01.
- Class 2 answer (plan author for the owner, 2026-12-11; counsel confirms): the pinned text answers two parts. Paragraph (e)(6)(ii) applies "only to covered transactions for which the application was received before April 1, 2016". Paragraph (e)(7) needs a seasoning period of 36 months after the first payment, and paragraph (g)(1)(ii)(B) does not list it. So neither can support a designation or a prepayment penalty at origination now. The specification splits `other` into `agency` and `seasoned`. `ATR-PREPAY-PERMITTED` gives `not_satisfied` for `seasoned`. Paragraphs (e)(4), (e)(5) and (f) stay open (`review_required`).

## Points and fees cure

Kind: gap
Status: deferred

- Text: 12 CFR 1026.43(e)(3)(iii) and (iv) allow a payment after consummation for loans that were consummated on or before 2021-01-10.
- Code: none.
- Specification: left out. It is a duty after consummation for old loans. (Revision 5, step s08-citations-and-scope: the line "Out of scope" now names it, with the reason.)
- Class 2 answer (plan author for the owner, 2026-12-11; counsel confirms): the text answers the question. Paragraph (e)(3)(iii) is for "covered transactions consummated on or before January 10, 2021", so it cannot apply to a file at origination now. The specification moves it to "Out of scope".

## Nonprofit creditor exemption

Kind: gap
Status: deferred

- Text: 12 CFR 1026.43(a)(3)(v)(D) and (a)(3)(vii) exempt a creditor with a 501(c)(3) determination, with a loan count and an income limit that other law sets.
- Code: none.
- Specification: `ATR-APPLIES-REPAYMENT` gives `applies` when a file claims this exemption. The income limit is not in the pinned text.

## Other exemptions of 12 CFR 1026.3

Kind: gap
Status: deferred

- Text: 12 CFR 1026.3(b) to (h) exempt other credit, for example title IV student loans and loans from an employer-sponsored retirement plan.
- Code: none.
- Specification: only the purpose and borrower exemptions of paragraph (a) are requirements. Paragraph (b) does not exempt credit that real property or a principal dwelling secures. A loan that another exemption covers stays in the regime, which is the more restrictive reading.

## Refinancing of a non-standard mortgage

Kind: unclear
Status: open

- Text: 12 CFR 1026.43(d)(2)(ii) requires a "materially lower" monthly payment and gives no number. Paragraph (d)(5) gives the payment calculations. Paragraph (d)(3) says that the creditor "is not required to comply with the requirements of paragraph (c)" when the conditions are met.
- Code: since evaluator 0.1.7, `ATR-APPLIES-REFINANCE` gives `does_not_apply` for a new payment at least 10 percent lower with each other condition met. The paragraph (c) only requirements do not run. The five income and debt rules run when the designation is not `none`.
- Specification (before revision 5): `ATR-APPLIES-REFINANCE` never gives `does_not_apply`. It gives `review_required` when the other conditions are met, and the evaluator still runs the other requirements. It takes the two payments as facts and does not check paragraph (d)(5). The offer of paragraph (d)(4) is a permission, not a duty.
- Audit: with a claimed refinance exemption, a failed paragraph (c) rule gives `Non-Compliant` though the exemption waits for a reviewer.
- Decision (plan author for the owner, 2026-12-11; counsel must confirm): while `ATR-APPLIES-REFINANCE` gives `review_required`, a failed paragraph (c) rule gives `Potential Issue` and `Review Required`. Reading of "materially lower": comment 43(d)(2)(ii)-1 says that a payment reduction of 10 percent or more meets the standard in all cases, and that the payments are calculated under paragraph (d)(5). With each other condition met and a new payment that is at least 10 percent lower, `ATR-APPLIES-REFINANCE` gives `does_not_apply`, and the requirements that only paragraph (c) requires do not run. A smaller reduction keeps `review_required`.
- Basis: https://www.ecfr.gov/api/versioner/v1/full/2026-12-08/title-12.xml?part=1026&appendix=Supplement%20I%20to%20Part%201026 (comment 43(d)(2)(ii)-1). Pinned in `12-cfr-1026-supplement-i.xml`. Confidence: medium.
- Question for counsel: may the evaluator take the two payments as facts of paragraph (d)(5) and stop the paragraph (c) requirements on a reduction of 10 percent or more?
- Specification (revision 5, step s04-applicability-and-results): `ATR-APPLIES-REFINANCE` adds the outcome `does_not_apply` for a new payment that is at least 10 percent lower with each other condition met. "How the requirements work together" states that the requirements that only paragraph (c) requires then do not run. While the outcome is `review_required`, a `not_satisfied` result of such a requirement gives `Potential Issue` and `Review Required` (probe case P22c). `ATR-APPLIES-REFINANCE` does not run when `ATR-APPLIES-REPAYMENT` gives `does_not_apply` (audit finding ATR-F10, probe cases P4a and P4b).
- Specification (revision 5, step s07-interpretation-readings): `ATR-APPLIES-REFINANCE` states the outcome for a reduction of 10 percent or more, of less than 10 percent and of zero, and quotes comment 43(d)(2)(ii)-1 and 1026.43(d)(3). With `does_not_apply`, the five income and debt requirements run only when the designation is not `none`, the `ATR-QM-*` and `ATR-PREPAY-*` requirements run, and the classification stays `Covered`.

## Construction phase and permanent phase

Kind: unclear
Status: open

- Text: 12 CFR 1026.43(a)(3)(iii) exempts "A construction phase of 12 months or less of a construction-to-permanent loan;". Comment 43(a)(3)-2 says that the two phases may be treated as separate transactions. Comment 43(a)(3)-1 says that the term of a renewable bridge loan does not include a renewal of one year or less. Audit finding ATR-F08. Both comments are in `12-cfr-1026-supplement-i.xml`.
- Code: with `repayment_exemption` `construction_phase` and a term of 12 months or less, no repayment ability rule runs (probe P10). Since evaluator 0.1.6 the fact `permanent_phase_in_this_case` (true) gives `applies`.
- Decision (plan author, from the pinned text): the value `construction_phase` is for a case that holds only the construction phase. The permanent phase is a case of its own. A new fact `permanent_phase_in_this_case` (true) gives `applies`. `exemption_term_months` is the initial term, without a renewal of one year or less.
- Specification (revision 5, step s04-applicability-and-results): `ATR-APPLIES-REPAYMENT` states the three points.

## Downpayment assistance provider designation

Kind: unclear
Status: open

- Text: 12 CFR 1026.43(a)(3)(v)(B) has two conditions: the designation under 24 CFR 200.194(a), and operation "in accordance with regulations prescribed by the U.S. Department of Housing and Urban Development applicable to such persons". Audit finding ATR-F12.
- Code: the designation alone gives `does_not_apply` (probe P18).
- Decision (plan author, from the pinned text): the value `downpayment_assistance_provider` means that the file records both the designation and the operation under the HUD regulations. The case adds no second fact, because this institution is unlikely to use the exemption.
- Specification (revision 5, step s04-applicability-and-results): `ATR-APPLIES-REPAYMENT` quotes the whole paragraph and states the meaning of the value.

## ATR-CONSIDER-DTI limits

Kind: gap
Status: deferred

- Text: paragraph (c) sets no maximum debt-to-income ratio and no minimum residual income.
- Code: none.
- Specification: the rule checks only that the creditor considered a measure and that it agrees with the totals. A limit of the institution needs a policy source that the pack does not have.

## Prepayment penalty offers through a broker or an originator

Kind: gap
Status: open

- Text: 12 CFR 1026.43(g)(4) and (g)(5) give duties for an offer through a mortgage broker and for a creditor that is a loan originator. Paragraph (g)(1)(i) requires that other law permits the penalty.
- Code: none.
- Specification (before this plan): left out. The broker and originator definitions were not pinned, and the pinned text does not contain the other law.
- Audit: `ATR-PREPAY-PERMITTED` gives `satisfied`, and the file can be `Compliant`, though the condition "The prepayment penalty is otherwise permitted by law" is never tested.
- Decision (plan author for the owner, 2026-12-11; counsel must confirm): the evaluator reads a new fact `prepayment_penalty.permitted_by_other_law` for paragraph (g)(1)(i). A recorded false gives `not_satisfied`. A fact that is not recorded gives `unable_to_determine`. The evaluator reads the fact and does not decide the other law.
- Decision: the plan adds requirements for paragraphs (g)(4) and (g)(5): `ATR-PREPAY-BROKER` and `ATR-PREPAY-ORIGINATOR`. The duties are in the pinned text. Supplement I and 12 CFR 1026.36 are now pinned (`12-cfr-1026-supplement-i.xml`, `12-cfr-1026-36.xml`) for what a file shows and for the two definitions.
- Basis: comments 43(g)(4)-1 and 43(g)(5)-1 of Supplement I (a rate sheet to the mortgage broker; a creditor that uses table funding is a loan originator); 1026.36(a)(2) (a mortgage broker is a loan originator that is not an employee of the creditor); comment 25(c)(3)-2 (retain evidence of the alternative offer). URL: https://www.ecfr.gov/api/versioner/v1/full/2026-12-08/title-12.xml?part=1026&appendix=Supplement%20I%20to%20Part%201026 and https://www.ecfr.gov/api/versioner/v1/full/2026-12-08/title-12.xml?part=1026&section=1026.36. Confidence: medium. Comment 25(c)(3)-2 is not in a pinned file, so no requirement quotes it.
- Question for counsel: which facts of a file of this institution show an offer through a mortgage broker, and a table-funded loan?
- Specification (step s05-payment-and-penalties): `ATR-PREPAY-PERMITTED` has the authority (g)(1)(i) and reads the fact `prepayment_penalty.permitted_by_other_law`. It also has the authority (g)(6), which says that paragraph (g) applies only to a loan that is consummated with a prepayment penalty. The three `ATR-PREPAY-*` requirements give `review_required` for a failed condition when the file has no consummation date. The requirements for paragraphs (g)(4) and (g)(5) stay open for a later step. (Audit findings ATR-F09 and ATR-F19, probes P9 and P16.)
- Specification (revision 5, step s07-interpretation-readings): `ATR-PREPAY-BROKER` (paragraphs (g)(4)(i) and (ii), 1026.36(a)(2), comment 43(g)(4)-1) reads the facts `prepayment_penalty.offered_through_mortgage_broker`, `broker_given_alternative` and `broker_agreement_to_present_alternative`. `ATR-PREPAY-ORIGINATOR` (paragraph (g)(5), 1026.36(a)(1), comment 43(g)(5)-1) reads `prepayment_penalty.table_funded_for_assignee` and `assignee_alternative_presented`. A fact that is not recorded gives `unable_to_determine`. A failed condition with no consummation date gives `review_required` (paragraph (g)(6)).
- Difference with the pinned text: the audit and the basis above cite comment 25(c)(3)-2 for the retention of the evidence of the alternative offer. That comment is not in a pinned file, so no requirement quotes it. Comment 43(g)(4)-1 (a rate sheet) is in the pinned file.

## ATR-PREPAY-PERMITTED for a loan that is exempt from repayment ability

Kind: unclear
Status: deferred

- Text: 12 CFR 1026.43(a)(3) exempts loans only for paragraphs (c) through (f). Paragraph (b)(1) says that a covered transaction is not a transaction that paragraph (a) exempts. Paragraph (g) applies to covered transactions and permits a penalty only for a qualified mortgage.
- Code: none.
- Specification: the prepayment rules run for an exempt loan, and a penalty on such a loan is `not_satisfied`. This is the more restrictive reading.
- Class 2 answer (plan author for the owner, 2026-12-11; counsel confirms): the pinned text supports the rule as written. Paragraph (a)(3) takes these loans out "For purposes of paragraphs (c) through (f)" only, so paragraph (g) applies. Paragraph (g)(1)(ii)(B) needs a qualified mortgage "under paragraph (e)(2), (e)(4), (e)(5), (e)(6), or (f)", and these paragraphs do not reach these loans. The specification records this chain.
- Specification (step s05-payment-and-penalties): `ATR-PREPAY-PERMITTED` records the chain of (a)(3), (b)(1) and (g)(1)(ii)(B). The question stays on the list for counsel.

## Evasion with open-end credit

Kind: gap
Status: deferred

- Text: 12 CFR 1026.43(h) prohibits a structure as an open-end plan to evade the section.
- Code: none.
- Specification: left out. A loan file cannot show the intent. `ATR-APPLIES-SCOPE` gives `does_not_apply` for a home equity line of credit, so a reviewer must watch for this.

## PACE escrow and PACE company duties

Kind: gap
Status: deferred

- Text: 12 CFR 1026.43(i)(1) adds escrow payments to the determination. Paragraph (i)(3) makes the duties apply to a PACE company.
- Code: none.
- Specification: only the qualified mortgage rule of paragraph (i)(2) is a requirement. The escrow calculation depends on 12 CFR 1024.17 and on servicing.

## ATR-APPLIES-REPAYMENT condition of paragraph (a)(3)(v)(C)

Kind: unclear
Status: applied

- Text: paragraph (a)(3)(v)(C) names a Community Housing Development Organization "provided that" it has a commitment with a participating jurisdiction and does a HOME project.
- Code: this exemption type gives `does_not_apply` only when the case records the commitment and the project. A recorded "no" gives `applies`. A missing fact gives `unable_to_determine`.
- Specification: `ATR-APPLIES-REPAYMENT` now states the two conditions, and its quote holds both.

## Third-party records of the creditor

Kind: error
Status: applied

- Text: 12 CFR 1026.43(b)(13)(ii) to (iv) also count a filed tax return, a record of an account of the consumer that the creditor holds, and an employee record of a consumer who works for the creditor or the broker.
- Code: before, the three `ATR-VERIFY-*` rules accepted only a record that a third party prepared or reviewed. Now they accept the record types `filed_tax_return`, `creditor_account_record` and, for employment status and income, `creditor_employee_record`.
- Specification: the three `ATR-VERIFY-*` requirements now state these records and cite their paragraphs.

## Empty lists

Kind: unclear
Status: applied

- Decision needed: the institution must say how a file records that there is no mortgage-related obligation.
- Text: paragraphs (c)(2)(v) and (c)(4) do not say what an empty list means.
- Code: an empty list of mortgage-related obligations or of income items gives `unable_to_determine`. An empty list of debts is a record that the consumer has no debts.
- Specification: now states this reading for the three lists.
Decision (orchestrator, owner direction 2026-12-10): a file with no mortgage-related obligation records one item with a monthly amount and an included amount of zero. An empty list stays `unable_to_determine`.

## Overall result when coverage is not known

Kind: unclear
Status: applied

- Text: not a question of the regulation text.
- Code: when `ATR-APPLIES-PURPOSE` or `ATR-APPLIES-SCOPE` gives `unable_to_determine`, the classification is `Unable To Determine`. The compliance result is `Non-Compliant` when a rule is `not_satisfied`, and `Unable To Determine` otherwise. A covered loan that is exempt from repayment ability and has no prepayment penalty gives `Not Applicable`.
- Specification: "How the requirements work together" now states these results.

## ATR-PAYMENT-CALCULATION with more than one feature

Kind: unclear
Status: applied

- Decision needed: counsel must say how the methods combine for a loan with two or more features.
- Text: paragraph (c)(5)(ii) gives one method for each of the balloon, interest-only and negative amortization features. It does not say how two features combine.
- Code: the case lists each feature, and the payment must meet each applicable method.
- Specification: `ATR-PAYMENT-CALCULATION` now states this reading.
Decision (orchestrator, owner direction 2026-12-10): the payment must meet the method of each feature that the loan has. This reading cannot give a false pass.

## Record retention

Kind: gap
Status: deferred

- Text: the pinned sections give no duty to keep records of the determination.
- Code: none.
- Specification: no requirement. The pack would need the text of the record retention section of Regulation Z.

## Citations in code-written wording with no authority

Kind: unclear
Status: applied

- Decision needed: for each citation, the owner of the specification must add the authority to the requirement, with a quote from a pinned source, or change the wording.
- Text: the record of a rule holds no authority for the paragraph that the wording cites. This entry makes no claim about the paragraph.
- Code: rule messages, missing-fact and validation reasons or scope notes cite: 1026.3(a) (`ATR-APPLIES-PURPOSE`); 1026.43(d) (`ATR-APPLIES-REFINANCE`); 1026.43(a)(3) (`ATR-APPLIES-REPAYMENT`); 1026.43(c)(7) (`ATR-CONSIDER-DTI`); 1026.43(c)(5) (`ATR-PAYMENT-CALCULATION`); 1026.43(g)(2) (`ATR-PREPAY-LIMITS`); 1026.43(e)(3) (`ATR-QM-POINTS-FEES`); 1026.43(c)(2)(iv) and (c)(6) (`ATR-SIMULTANEOUS-LOAN`).
- Specification: no change.
- Decision (step r04): the requirement has each cited paragraph as an authority with a verified quote.

## Agreement of the recorded debt-to-income value with the totals

Kind: unclear
Status: open

- Text: 12 CFR 1026.43(c)(7)(ii)(A) says that the creditor "must consider the ratio of the consumer's total monthly debt obligations to the consumer's total monthly income." The text sets no precision for a recorded ratio. Audit finding ATR-F04.
- Code: `ATR-CONSIDER-DTI` gives `not_satisfied` when the recorded value differs from the totals by more than a made-up tolerance (0.05 points, 0.50 dollars). A rounding difference gives `Non-Compliant`.
- Decision (owner accepted the default of the plan author, 2026-12-11; counsel must confirm): the agreement of the recorded value with the two totals is a requirement of institution policy, `ATR-DTI-AGREEMENT` (mark S, source `pack-atr-thresholds`, outcome `review_required`). `ATR-CONSIDER-DTI` keeps the mark V for "a measure was considered and recorded". The two tolerances stay in "Pack values", outside the dated annual records. The ratio does not depend on the year of the consummation date (ATR-F06).
- Alternative: with the answer no, `ATR-CONSIDER-DTI` keeps the agreement test with the outcome `not_satisfied`.
- Specification (revision 5, step s02-consideration): `ATR-DTI-AGREEMENT` is added, and "Pack values" names the two tolerances.

## A debt that the credit report shows and the total leaves out

Kind: unclear
Status: open

- Text: 12 CFR 1026.43(c)(2)(vi) requires "The consumer's current debt obligations, alimony, and child support;". Comment 43(c)(2)(vi)-1 gives the creditor "significant flexibility to consider current debt obligations in light of attendant facts and circumstances, including that an obligation is likely to be paid off soon after consummation". Comment 43(c)(3)-3 says that a creditor complies "by disregarding an inaccurate or disputed item, items, or credit report, but does not have to obtain additional third-party records". Audit finding ATR-F01. The three comments are in `12-cfr-1026-supplement-i.xml`.
- Code: `ATR-CONSIDER-DEBTS` tests only a debt that the application states. A debt on the credit report that is not in the total gives `satisfied`.
- Decision (plan author for the owner, 2026-12-11; counsel must confirm): `ATR-CONSIDER-DEBTS` tests each recorded debt, alimony and child support item. An item with `included_in_total` false and no `exclusion_reason` gives `not_satisfied`. With a reason of the closed list (paid off at or before consummation, likely paid off soon after consummation, credit report item inaccurate or disputed) it gives `review_required`, never `satisfied`. The evaluator does not read the payoff record, because the standard is facts and circumstances. Confidence: medium.
- Question for counsel: does a debt that is paid off at or before consummation stay a question for a reviewer?
- Related: no requirement holds what "total monthly debt obligations" contains (ATR-F02). The specification adds the authorities (c)(7)(i)(A) and (B) to `ATR-CONSIDER-DTI`. A total that is less than the sum of its recorded parts gives `not_satisfied`.
- Specification (revision 5, step s02-consideration): `ATR-CONSIDER-DEBTS` states the outcomes for an item that is left out, with each value of `exclusion_reason` and with none, and quotes comments 43(c)(2)(vi)-1 and 43(c)(3)-3. `ATR-CONSIDER-DTI` states the parts of the total. The evaluator, schema and catalog follow in a later step.

## Verification of mortgage-related obligations, simultaneous loans and credit history

Kind: gap
Status: open

- Text: 12 CFR 1026.43(c)(3): "A creditor must verify the information that the creditor relies on in determining a consumer's repayment ability under § 1026.43(c)(2) using reasonably reliable third-party records". The duty covers each factor of (c)(2). Audit finding ATR-F07.
- Code: none. A file with a property tax that the consumer stated and no record gives `satisfied` for `ATR-MORTGAGE-OBLIGATIONS`.
- Decision (owner accepted the default of the plan author, 2026-12-11; counsel must confirm): the specification adds `ATR-VERIFY-OBLIGATIONS`, `ATR-VERIFY-SIMULTANEOUS-LOAN` and `ATR-VERIFY-CREDIT-HISTORY`. A record that a third party prepared or reviewed is a third-party record (ATR-F03).
- Alternative: with the answer defer, the plan removes the step `e05-other-verification` and writes one line under "Out of scope".
- Specification (revision 5, step s03-verification): the three requirements are added. Each quotes 1026.43(c)(3), (b)(13)(i) and the comment that names its record: 43(c)(3)-4 (simultaneous loan), 43(c)(3)-5 (mortgage-related obligations, a record of a governmental organization for property tax) and 43(c)(3)-7 (credit history, a credit report or a record of a nontraditional credit reference). A file with no record of an obligation gives `not_satisfied`. A record that is not recorded gives `unable_to_determine`. Probe case Q5 (a property tax with no record) therefore gives `not_satisfied` for `ATR-VERIFY-OBLIGATIONS`.

## A record that a third party reviewed

Kind: error
Status: open

- Text: 12 CFR 1026.43(b)(13)(i): "A document or other record prepared or reviewed by an appropriate person other than the consumer, the creditor, or the mortgage broker, as defined in § 1026.36(a)(2), or an agent of the creditor or mortgage broker;". Comment 43(b)(13)(i)-1 of Supplement I: "a profit-and-loss statement prepared by a self-employed consumer and reviewed by a third-party accountant is a third-party record". Audit finding ATR-F03. Both texts are in pinned files.
- Code: the three `ATR-VERIFY-*` rules read only who prepared the record. A profit-and-loss statement that the consumer prepared and an accountant reviewed gives `not_satisfied` and `Non-Compliant` (probe P6).
- Decision (plan author, from the pinned text): the three requirements read the facts `record_prepared_by` and `record_reviewed_by`. The party list adds `mortgage_broker_agent`. A record that a person other than the consumer, the creditor, the mortgage broker or their agents prepared or reviewed is a third-party record. A reviewer from that group, or no reviewer, does not make a record a third-party record. The evaluator reads the party that the file records. It does not decide whether the reviewer is "appropriate". Confidence: high for the rule, medium for "appropriate".
- Specification (revision 5, step s03-verification): the three `ATR-VERIFY-*` requirements and the new verification requirements state the rule.

## The words of record_type

Kind: gap
Status: open

- Text: 12 CFR 1026.43(b)(13)(i) to (iv) name the kinds of third-party records. The text names no word for a field of a case. Audit finding ATR-F19, first note.
- Code: `record_type` is a free string. The code reads five words. A filed tax return that the file records as `tax_return` and that the consumer prepared gives `not_satisfied` (probe Q4), though (b)(13)(ii) counts a filed tax return.
- Decision (plan author, from the pinned text): the specification lists the words that the rules read, as a closed list: `none`, `stated`, `filed_tax_return`, `creditor_account_record`, `creditor_employee_record` and `other_record`. A word outside the list is not a failure. It gives `unable_to_determine`, so a spelling difference never gives `not_satisfied`. The schema becomes an enum in the evaluator step.
- Question for counsel: none. The list is a rule of the case format and not a reading of the regulation.

## Dwelling value as an asset

Kind: unclear
Status: open

- Text: 12 CFR 1026.43(c)(2)(i) lists "income or assets, other than the value of the dwelling, including any real property attached to the dwelling, that secures the loan". The text says which income or assets count. It does not say that a creditor that considered income fails when it also looked at the value of the dwelling. Audit finding ATR-F15.
- Code: `ATR-CONSIDER-INCOME` gives `not_satisfied` when the fact `relied_on_dwelling_value` is true.
- Decision (owner accepted the default of the plan author, 2026-12-11; counsel must confirm): the fact has the narrow reading "the income or assets that the determination counts include the value of the dwelling that secures the loan". The specification renames it `dwelling_value_counted_as_asset`. The rule does not fail when the creditor also took the loan-to-value ratio into account.
- Question for counsel: is the narrow reading right?
- Specification (revision 5, step s02-consideration): `ATR-CONSIDER-INCOME` defines the fact `dwelling_value_counted_as_asset`.

## PACE transaction with the designation agency or seasoned

Kind: unclear
Status: open

- Text: 12 CFR 1026.43(i)(2): "Notwithstanding paragraphs (e)(2), (e)(5), (e)(7), or (f) of this section, a PACE transaction is not a qualified mortgage as defined in this section." The list has no (e)(4) and no (e)(6). Audit finding ATR-F17.
- Code: `ATR-QM-PACE` gives `not_satisfied` for each designation other than `none`.
- Decision (owner accepted the default of the plan author, 2026-12-11; counsel must confirm): the designation `agency` ((e)(4)) gives `review_required`. The designation `seasoned` ((e)(7)) gives `not_satisfied`.
- Question for counsel: does paragraph (i)(2) reach a PACE transaction that is an agency qualified mortgage of (e)(4)?
- Alternative: with the answer yes, `agency` also gives `not_satisfied`.
- Specification (step s05-payment-and-penalties): the designation `other` is split into `agency` and `seasoned`. `ATR-QM-PACE` gives `review_required` for `agency` and `not_satisfied` for `seasoned`. (Probe P8.)

## ATR-PAYMENT-CALCULATION with the designation small_creditor

Kind: unclear
Status: open

- Text: 12 CFR 1026.43(b)(4) sets the limit of 3.5 points "for a first-lien covered transaction that is a qualified mortgage under paragraph (e)(5), (e)(6), or (f) of this section". The limit is for a loan that is such a qualified mortgage, not for a loan that the file calls one. Audit finding ATR-F16.
- Code: for a first-lien balloon loan with a spread from 1.5 to less than 3.5 and the designation `small_creditor`, `ATR-PAYMENT-CALCULATION` gives `satisfied` on the payment of the first five years. `ATR-QM-PAYMENTS` gives `review_required` for the same designation, because the evaluator does not test it.
- Decision (plan author, more restrictive reading; counsel must confirm): in that band, when the payment does not meet the schedule maximum, `ATR-PAYMENT-CALCULATION` gives `review_required`. The evaluator does not test the designation.
- Question for counsel: may the evaluator take the designation `small_creditor` as the fact of (b)(4)?
- Specification (step s05-payment-and-penalties): `ATR-PAYMENT-CALCULATION` has the outcome `review_required`. (Probe P21.)

## Citations that name a parent paragraph

Kind: unclear
Status: applied

- Text: 12 CFR 1026.43(c)(5)(ii)(A)(1) and (2), (c)(5)(ii)(B)(2), (c)(5)(ii)(C)(2) and (e)(2)(iv)(B)(1) and (2) hold the quoted words. (g)(3)(iii) and (g)(3)(iv) state two conditions that `ATR-PREPAY-ALTERNATIVE` tests. Audit finding ATR-F13.
- Code: the catalog shows the cite "12 CFR 1026.43(c)(5)(ii)(A)" twice, and the rule message of `ATR-VERIFY-EMPLOYMENT` cites (c)(3)(ii), which is the permission to verify orally. A later step changes them.
- Specification (revision 5, step s08-citations-and-scope): each cite names the lowest paragraph that holds its quote. `ATR-QM-UNDERWRITING` has an authority for (e)(2)(iv)(B)(2). `ATR-PREPAY-ALTERNATIVE` has authorities for (g)(3)(iii) and (g)(3)(iv).

## Definitions and commentary of the pinned text

Kind: gap
Status: deferred

- Text: 12 CFR 1026.43(b)(3) (fully indexed rate), (b)(7) (maximum loan amount) and (b)(12) (simultaneous loan) define terms whose values are facts of the case. Audit finding ATR-F19.
- Code: none. The case gives each result as a fact.
- Specification: "Out of scope" names the definitions of (b)(3), (b)(7) and (b)(12). The pack pins Supplement I (91 FR 80837 and 1026.36 also). The evaluator uses only the comments that a requirement quotes. It does not apply other comments.

## One simultaneous loan and the fact higher_priced_mortgage_loan

Kind: gap
Status: open

- Text: 12 CFR 1026.43(c)(2)(iv) requires "any simultaneous loan". Paragraph (g)(1)(ii)(C) says "Is not a higher-priced mortgage loan, as defined in § 1026.35(a)." Audit finding ATR-F19.
- Code: the schema carries one simultaneous loan. The fact `higher_priced_mortgage_loan` is a fact of the case, and no rule compares it with `apr` and `apor`: a spread of 1.6 on a first lien with the fact `false` gives `ATR-PREPAY-PERMITTED` `satisfied`.
- Specification: the case records one simultaneous loan. A file with more than one simultaneous loan needs a reviewer. The limits of 12 CFR 1026.35(a) are not pinned, so the comparison of `higher_priced_mortgage_loan` with `apr` and `apor` is not made in this regime. It belongs to the regime `hpml` or `auditor`. Counsel confirms the reading.
