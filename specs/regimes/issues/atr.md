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
Status: applied

- Decision needed: the institution (compliance) must give the current annual amounts from the official commentary, or the commentary must be pinned. A requirement with the mark S cannot hold them: each requirement has a rule ID, and a regulatory requirement cannot cite a policy file. The specification now states the demonstration values in "Pack values".
- Text: 12 CFR 1026.43(e)(3)(ii) and (e)(2)(vi) say that the dollar amounts change on January 1 and refer to the official commentary for the current amounts. The commentary is not pinned. The amounts that the pinned text prints are not shown to be the current amounts.
- Code: `pack/thresholds.yaml` holds demonstration values for consummation dates in 2026. They are the amounts that the pinned text prints, and the file says that they are not shown to be current. The manifest lists the file as an `institution_policy` source. The file also holds made-up tolerances for the agreement of the value of `ATR-CONSIDER-DTI` with the totals (0.05 points, 0.50 dollars).
- Specification: `ATR-QM-POINTS-FEES` and `ATR-QM-PRICE` read the amounts from pack values with an effective date. The evaluator step adds the values. When it makes values up for the demonstration, it states that in the pack file. A later specification step adds a requirement with the mark S that cites the pack file.
Decision (orchestrator, owner direction 2026-12-10): the demonstration amounts in the pack, an institution policy source, are the amounts for consummation dates in 2026. No separate requirement with the mark S is added, because a regulatory rule cannot cite a policy file and no new rule is needed to read a value.

## Safe harbor and presumption of compliance

Kind: gap
Status: deferred

- Text: 12 CFR 1026.43(e)(1) says that a qualified mortgage complies, or is presumed to comply, with paragraph (c). Paragraph (e)(1)(ii)(B) gives the way to rebut the presumption.
- Code: none.
- Specification: the evaluator checks paragraph (c) for each covered loan. It does not give the safe harbor, because it cannot decide each condition of a qualified mortgage from the pinned text. This is the more restrictive reading. A reviewer can find that a loan with a finding under paragraph (c) complies.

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

## Points and fees cure

Kind: gap
Status: deferred

- Text: 12 CFR 1026.43(e)(3)(iii) and (iv) allow a payment after consummation for loans that were consummated on or before 2021-01-10.
- Code: none.
- Specification: left out. It is a duty after consummation for old loans.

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
Status: deferred

- Text: 12 CFR 1026.43(d)(2)(ii) requires a "materially lower" monthly payment and gives no number. Paragraph (d)(5) gives the payment calculations.
- Code: none.
- Specification: `ATR-APPLIES-REFINANCE` never gives `does_not_apply`. It gives `review_required` when the other conditions are met, and the evaluator still runs the other requirements. It takes the two payments as facts and does not check paragraph (d)(5). The offer of paragraph (d)(4) is a permission, not a duty.

## ATR-CONSIDER-DTI limits

Kind: gap
Status: deferred

- Text: paragraph (c) sets no maximum debt-to-income ratio and no minimum residual income.
- Code: none.
- Specification: the rule checks only that the creditor considered a measure and that it agrees with the totals. A limit of the institution needs a policy source that the pack does not have.

## Prepayment penalty offers through a broker or an originator

Kind: gap
Status: deferred

- Text: 12 CFR 1026.43(g)(4) and (g)(5) give duties for an offer through a mortgage broker and for a creditor that is a loan originator. Paragraph (g)(1)(i) requires that other law permits the penalty.
- Code: none.
- Specification: left out. The broker and originator definitions are not pinned, and the pinned text does not contain the other law.

## ATR-PREPAY-PERMITTED for a loan that is exempt from repayment ability

Kind: unclear
Status: deferred

- Text: 12 CFR 1026.43(a)(3) exempts loans only for paragraphs (c) through (f). Paragraph (b)(1) says that a covered transaction is not a transaction that paragraph (a) exempts. Paragraph (g) applies to covered transactions and permits a penalty only for a qualified mortgage.
- Code: none.
- Specification: the prepayment rules run for an exempt loan, and a penalty on such a loan is `not_satisfied`. This is the more restrictive reading.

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
