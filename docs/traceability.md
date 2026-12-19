---
gist: "Read me when: you want to see which requirement of a regime specification has which basis, citation and tested outcomes."
---

# Traceability of the regime specifications

This file is generated. Run `python3 scripts/trace_spec.py --matrix`. Do not edit it.

Each row is one requirement of `specs/regimes/<regime>.md`. "Tested outcomes" are the outcomes that the evaluator tests produced.

What this file proves: for the mark V, a script found the quote of each citation in the pinned regulation text. What it does not
prove: that the rule reads the regulation correctly. No lawyer reviewed these specifications. The mark P is a policy value of the
institution. The mark S is a value that was made up for the demonstration.


## Ability to repay and qualified mortgages (`atr`, revision 5)

| Requirement | Basis | Mark | Citations | Tested outcomes | Loan origination IDs |
| --- | --- | --- | --- | --- | --- |
| `ATR-APPLIES-PURPOSE` | regulatory | V | 12 CFR 1026.3(a)(1); 12 CFR 1026.3(a)(2); 12 CFR 1026.3(a) | applies, does_not_apply, unable_to_determine |  |
| `ATR-APPLIES-SCOPE` | regulatory | V | 12 CFR 1026.43(a); 12 CFR 1026.43(a)(1); 12 CFR 1026.43(a)(2) | applies, does_not_apply, unable_to_determine |  |
| `ATR-APPLIES-REPAYMENT` | regulatory | V | 12 CFR 1026.43(a)(3)(i); 12 CFR 1026.43(a)(3)(ii); 12 CFR 1026.43(a)(3)(iii); 12 CFR 1026.43(a)(3)(iv); 12 CFR 1026.43(a)(3)(v)(A); 12 CFR 1026.43(a)(3)(v)(B); 12 CFR 1026.43(a)(3)(v)(C); 12 CFR 1026.43(a)(3)(vi); 12 CFR 1026.43(a)(3) | applies, does_not_apply, unable_to_determine |  |
| `ATR-APPLIES-REFINANCE` | regulatory | V | 12 CFR 1026.43(d)(2)(i); 12 CFR 1026.43(d)(2)(ii); 12 CFR 1026.43(d)(2)(iii); 12 CFR 1026.43(d)(2)(iv); 12 CFR 1026.43(d)(2)(v); 12 CFR 1026.43(d)(2)(vi); 12 CFR 1026.43(d)(3)(ii); 12 CFR 1026.43(d)(1)(i)(A); 12 CFR 1026.43(d)(1)(ii)(A); 12 CFR 1026.43(d)(1)(ii)(B); 12 CFR 1026.43(d)(1)(ii)(E); 12 CFR 1026.43(d)(1)(ii)(C); 12 CFR 1026.43(d)(1)(ii)(D); 12 CFR 1026.43(d); 12 CFR 1026.43(d)(3); Supplement I to 12 CFR part 1026, comment 43(d)(2)(ii)-1 | applies, does_not_apply, review_required, unable_to_determine |  |
| `ATR-DETERMINATION` | regulatory | V | 12 CFR 1026.43(c)(1) | not_satisfied, satisfied, unable_to_determine | 038, AR-22 |
| `ATR-CONSIDER-INCOME` | regulatory | V | 12 CFR 1026.43(c)(2)(i) | not_satisfied, satisfied, unable_to_determine |  |
| `ATR-CONSIDER-EMPLOYMENT` | regulatory | V | 12 CFR 1026.43(c)(2)(ii) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `ATR-PAYMENT-CALCULATION` | regulatory | V | 12 CFR 1026.43(c)(2)(iii); 12 CFR 1026.43(c)(5)(i)(A); 12 CFR 1026.43(c)(5)(i)(B); 12 CFR 1026.43(c)(5)(ii)(A)(1); 12 CFR 1026.43(c)(5)(ii)(A)(2); 12 CFR 1026.43(c)(5)(ii)(B)(2); 12 CFR 1026.43(c)(5)(ii)(C)(2); 12 CFR 1026.43(b)(4); 12 CFR 1026.43(c)(5) | not_satisfied, review_required, satisfied, unable_to_determine |  |
| `ATR-SIMULTANEOUS-LOAN` | regulatory | V | 12 CFR 1026.43(c)(2)(iv); 12 CFR 1026.43(c)(6)(ii); 12 CFR 1026.43(c)(6) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `ATR-MORTGAGE-OBLIGATIONS` | regulatory | V | 12 CFR 1026.43(c)(2)(v); 12 CFR 1026.43(b)(8) | not_satisfied, satisfied, unable_to_determine |  |
| `ATR-CONSIDER-DEBTS` | regulatory | V | 12 CFR 1026.43(c)(2)(vi); Supplement I to 12 CFR part 1026, comment 43(c)(2)(vi)-1; Supplement I to 12 CFR part 1026, comment 43(c)(3)-3, debt not listed; Supplement I to 12 CFR part 1026, comment 43(c)(3)-3, inaccurate report | not_satisfied, review_required, satisfied, unable_to_determine |  |
| `ATR-CONSIDER-DTI` | regulatory | V | 12 CFR 1026.43(c)(2)(vii); 12 CFR 1026.43(c)(7)(ii)(A); 12 CFR 1026.43(c)(7)(ii)(B); 12 CFR 1026.43(c)(7); 12 CFR 1026.43(c)(7)(i)(A); 12 CFR 1026.43(c)(7)(i)(B) | not_satisfied, satisfied, unable_to_determine |  |
| `ATR-DTI-AGREEMENT` | institution_policy | S | ATR pack: agreement tolerances of the debt-to-income value | review_required, satisfied, unable_to_determine |  |
| `ATR-CONSIDER-CREDIT-HISTORY` | regulatory | V | 12 CFR 1026.43(c)(2); 12 CFR 1026.43(c)(2)(viii) | not_satisfied, satisfied, unable_to_determine |  |
| `ATR-VERIFY-INCOME` | regulatory | V | 12 CFR 1026.43(c)(4); 12 CFR 1026.43(b)(13)(i); 12 CFR 1026.43(b)(13)(ii); 12 CFR 1026.43(b)(13)(iii); 12 CFR 1026.43(b)(13)(iv) | not_satisfied, satisfied, unable_to_determine |  |
| `ATR-VERIFY-EMPLOYMENT` | regulatory | V | 12 CFR 1026.43(c)(3); 12 CFR 1026.43(c)(3)(ii); 12 CFR 1026.43(b)(13)(iv); 12 CFR 1026.43(b)(13)(i) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `ATR-VERIFY-DEBTS` | regulatory | V | 12 CFR 1026.43(c)(3); 12 CFR 1026.43(c)(3)(iii); 12 CFR 1026.43(b)(13)(i); 12 CFR 1026.43(b)(13)(ii); 12 CFR 1026.43(b)(13)(iii) | not_satisfied, satisfied, unable_to_determine |  |
| `ATR-VERIFY-OBLIGATIONS` | regulatory | V | 12 CFR 1026.43(c)(3); 12 CFR 1026.43(b)(13)(i); Supplement I to 12 CFR part 1026, comment 43(c)(3)-5 | not_satisfied, satisfied, unable_to_determine |  |
| `ATR-VERIFY-SIMULTANEOUS-LOAN` | regulatory | V | 12 CFR 1026.43(c)(3); 12 CFR 1026.43(b)(13)(i); Supplement I to 12 CFR part 1026, comment 43(c)(3)-4 | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `ATR-VERIFY-CREDIT-HISTORY` | regulatory | V | 12 CFR 1026.43(c)(3); 12 CFR 1026.43(b)(13)(i); Supplement I to 12 CFR part 1026, comment 43(c)(3)-7 | not_satisfied, satisfied, unable_to_determine |  |
| `ATR-QM-PAYMENTS` | regulatory | V | 12 CFR 1026.43(e)(2)(i); 12 CFR 1026.43(e)(2)(i)(A); 12 CFR 1026.43(e)(2)(i)(B); 12 CFR 1026.43(e)(2)(i)(C) | does_not_apply, not_satisfied, review_required, satisfied, unable_to_determine |  |
| `ATR-QM-TERM` | regulatory | V | 12 CFR 1026.43(e)(2)(ii) | does_not_apply, not_satisfied, review_required, satisfied, unable_to_determine |  |
| `ATR-QM-POINTS-FEES` | regulatory | V | 12 CFR 1026.43(e)(3)(i)(A); 12 CFR 1026.43(e)(3)(i)(B); 12 CFR 1026.43(e)(3)(i)(C); 12 CFR 1026.43(e)(3)(i)(D); 12 CFR 1026.43(e)(3)(i)(E); 12 CFR 1026.43(e)(3)(ii); 91 FR 80837, comment 43(e)(3)(ii)-1.x (2024); 91 FR 80837, comment 43(e)(3)(ii)-1.xi.A and B (2025); 91 FR 80837, comment 43(e)(3)(ii)-1.xi.C to E (2025); 91 FR 80837, comment 43(e)(3)(ii)-1.xii (2026); 91 FR 80837, comment 43(e)(3)(ii)-1.xiii (2027); 12 CFR 1026.43(e)(3) | does_not_apply, not_satisfied, review_required, satisfied, unable_to_determine |  |
| `ATR-QM-UNDERWRITING` | regulatory | V | 12 CFR 1026.43(e)(2)(iv); 12 CFR 1026.43(e)(2)(iv)(A); 12 CFR 1026.43(e)(2)(iv)(B)(1); 12 CFR 1026.43(e)(2)(iv)(B)(2) | does_not_apply, not_satisfied, review_required, satisfied, unable_to_determine |  |
| `ATR-QM-PRICE` | regulatory | V | 12 CFR 1026.43(e)(2)(vi); 12 CFR 1026.43(e)(2)(vi)(A); 12 CFR 1026.43(e)(2)(vi)(B); 12 CFR 1026.43(e)(2)(vi)(C); 12 CFR 1026.43(e)(2)(vi)(D); 12 CFR 1026.43(e)(2)(vi)(E); 12 CFR 1026.43(e)(2)(vi)(F); 91 FR 80837, comment 43(e)(2)(vi)-3.iii (2024); 91 FR 80837, comment 43(e)(2)(vi)-3.iv.A and B (2025); 91 FR 80837, comment 43(e)(2)(vi)-3.v (2026); 91 FR 80837, comment 43(e)(2)(vi)-3.vi (2027) | does_not_apply, not_satisfied, review_required, satisfied, unable_to_determine |  |
| `ATR-QM-PACE` | regulatory | V | 12 CFR 1026.43(i)(2); 12 CFR 1026.43(b)(15) | does_not_apply, not_satisfied, review_required, satisfied, unable_to_determine |  |
| `ATR-PREPAY-PERMITTED` | regulatory | V | 12 CFR 1026.43(g)(1); 12 CFR 1026.43(g)(1)(i); 12 CFR 1026.43(g)(6); 12 CFR 1026.43(a)(3); 12 CFR 1026.43(b)(1); 12 CFR 1026.43(g)(1)(ii)(A); 12 CFR 1026.43(g)(1)(ii)(B); 12 CFR 1026.43(g)(1)(ii)(C) | does_not_apply, not_satisfied, review_required, satisfied, unable_to_determine |  |
| `ATR-PREPAY-LIMITS` | regulatory | V | 12 CFR 1026.43(g)(2)(i); 12 CFR 1026.43(g)(2)(ii); 12 CFR 1026.43(g)(2)(ii)(A); 12 CFR 1026.43(g)(2)(ii)(B); 12 CFR 1026.43(g)(2) | does_not_apply, not_satisfied, review_required, satisfied, unable_to_determine |  |
| `ATR-PREPAY-ALTERNATIVE` | regulatory | V | 12 CFR 1026.43(g)(3); 12 CFR 1026.43(g)(3)(i); 12 CFR 1026.43(g)(3)(ii); 12 CFR 1026.43(g)(3)(iii); 12 CFR 1026.43(g)(3)(iv); 12 CFR 1026.43(g)(3)(v) | does_not_apply, not_satisfied, review_required, satisfied, unable_to_determine |  |
| `ATR-PREPAY-BROKER` | regulatory | V | 12 CFR 1026.43(g)(4); 12 CFR 1026.43(g)(4)(i); 12 CFR 1026.43(g)(4)(ii); 12 CFR 1026.36(a)(2); Supplement I to 12 CFR part 1026, comment 43(g)(4)-1; 12 CFR 1026.43(g)(6) | does_not_apply, not_satisfied, review_required, satisfied, unable_to_determine |  |
| `ATR-PREPAY-ORIGINATOR` | regulatory | V | 12 CFR 1026.43(g)(5); 12 CFR 1026.36(a)(1)(i); Supplement I to 12 CFR part 1026, comment 43(g)(5)-1; 12 CFR 1026.43(g)(6) | does_not_apply, not_satisfied, review_required, satisfied, unable_to_determine |  |

## Cross-regime audit (`auditor`, revision 3)

| Requirement | Basis | Mark | Citations | Tested outcomes | Loan origination IDs |
| --- | --- | --- | --- | --- | --- |
| `AUD-AGENTS` | institution_policy | S | Auditor pack: expected agents; Institution audit policy | satisfied, unable_to_determine |  |
| `AUD-RATE-SPREAD` | institution_policy | S | Institution audit policy | not_satisfied, satisfied |  |
| `AUD-PRICING-*` | institution_policy | S | Institution audit policy | not_satisfied, satisfied |  |
| `AUD-AMOUNT` | institution_policy | S | Institution audit policy | not_satisfied, satisfied |  |
| `AUD-DATES-*` | institution_policy | S | Institution audit policy, dates of the same event; Institution audit policy, one date for all regimes | not_satisfied, satisfied |  |
| `AUD-HPML-FLAG` | institution_policy | S | Institution audit policy | not_satisfied, satisfied |  |
| `AUD-PURPOSE` | institution_policy | S | Institution audit policy | not_satisfied, satisfied |  |
| `AUD-LIEN` | institution_policy | S | Institution audit policy | not_satisfied, satisfied |  |
| `AUD-DWELLING-*` | institution_policy | S | Institution audit policy | not_satisfied, satisfied |  |
| `AUD-CREDIT-TYPE` | institution_policy | S | Institution audit policy | not_satisfied, satisfied |  |
| `AUD-TERM` | institution_policy | S | Institution audit policy | not_satisfied, satisfied |  |
| `AUD-BORROWERS` | institution_policy | S | Institution audit policy | not_satisfied, satisfied |  |
| `AUD-DECISION` | institution_policy | S | Institution audit policy | not_satisfied, satisfied |  |
| `AUD-COVERAGE-FLAGS-*` | institution_policy | S | Institution audit policy | not_satisfied, satisfied |  |
| `AUD-CASE-ID` | institution_policy | S | Institution audit policy | not_satisfied, satisfied |  |
| `AUD-DEMOGRAPHICS` | institution_policy | S | Institution audit policy | not_satisfied, satisfied |  |
| `AUD-OCCUPANCY` | institution_policy | S | Institution audit policy | not_satisfied, satisfied |  |
| `AUD-SCOPE` | institution_policy | S | Institution audit policy | not_satisfied, satisfied |  |
| `AUD-FARMER-HVCRE` | institution_policy | S | Institution audit policy | not_satisfied, satisfied |  |
| `AUD-FARMER-YBS` | institution_policy | S | Institution audit policy | not_satisfied, satisfied |  |
| `AUD-REGZ-COVERAGE` | institution_policy | S | Institution audit policy | not_satisfied, satisfied |  |
| `AUD-ESIGN-TRID` | institution_policy | S | Institution audit policy | not_satisfied, satisfied |  |
| `AUD-ESIGN-RESPA` | institution_policy | S | Institution audit policy | not_satisfied, satisfied |  |
| `AUD-MARITAL` | institution_policy | S | Institution audit policy | not_satisfied, satisfied |  |
| `AUD-ESCROW` | institution_policy | S | Institution audit policy | not_satisfied, satisfied |  |
| `AUD-NATURAL-PERSON` | institution_policy | S | Institution audit policy | not_satisfied, satisfied |  |
| `AUD-OPEN-DAYS` | institution_policy | S | Institution audit policy | not_satisfied, satisfied |  |
| `AUD-LENDER-KIND` | institution_policy | S | Institution audit policy | not_satisfied, satisfied |  |
| `AUD-SHARED-GAP-*` | institution_policy | S | Institution audit policy | not_satisfied |  |
| `AUD-AUTHORITY` | institution_policy | P | Institution audit policy | not_satisfied, satisfied |  |

## Farm Credit borrower rights at origination (`brr`, revision 4)

| Requirement | Basis | Mark | Citations | Tested outcomes | Loan origination IDs |
| --- | --- | --- | --- | --- | --- |
| `BRR-COVERAGE` | regulatory | V | 12 CFR 617.7000 (Loan); 12 CFR 617.7000 (Qualified lender)(1); 12 CFR 617.7000 (Qualified lender)(2) | applies, does_not_apply, unable_to_determine |  |
| `BRR-EIR-COVERAGE` | regulatory | V | 12 CFR 617.7100(a) | applies, does_not_apply, unable_to_determine |  |
| `BRR-EIR-TIMING` | regulatory | V | 12 CFR 617.7105(a); 12 U.S.C. 2199(a); 12 CFR 617.7105(b)(1); 12 CFR 617.7105(b)(2) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `BRR-EIR-RECIPIENT` | regulatory | V | 12 CFR 617.7100(b) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `BRR-EIR-FORM` | regulatory | V | 12 CFR 617.7120(a); 12 CFR 617.7120(b) | not_satisfied, satisfied, unable_to_determine |  |
| `BRR-EIR-CONTENT` | regulatory | V | 12 CFR 617.7130(a)(1); 12 CFR 617.7130(a)(2)-(4) | not_satisfied, satisfied, unable_to_determine |  |
| `BRR-EIR-STOCK-RISK` | regulatory | V | 12 CFR 617.7130(a)(5); 12 U.S.C. 2199(a)(5) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `BRR-EIR-LOAN-OPTIONS` | regulatory | V | 12 CFR 617.7130(a)(6) | not_satisfied, satisfied, unable_to_determine |  |
| `BRR-EIR-ADJUSTABLE` | regulatory | V | 12 CFR 617.7000 (Adjustable rate loan); 12 CFR 617.7130(b)(1)-(5); 12 CFR 617.7130(b)(6); 12 CFR 617.7130(b) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `BRR-EIR-CALCULATION` | regulatory | V | 12 CFR 617.7125(a); 12 CFR 617.7125(b); 12 CFR 617.7115; 12 CFR 617.7110 | not_satisfied, satisfied, unable_to_determine |  |
| `BRR-RATE-REVIEW-NOTICE` | regulatory | V | 12 CFR 617.7200; 12 CFR 617.7120(a); 12 CFR 617.7100(a); 12 CFR 617.7100(b) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `BRR-WAIVER-PERMITTED` | regulatory | V | 12 CFR 617.7010(a); 12 CFR 617.7010(b); 12 CFR 617.7010(c), syndication waiver; 12 CFR 617.7010(c), loan syndication; 12 CFR 617.7015(c)(1)(ii); 12 CFR 617.7015(c)(2); 12 CFR 617.7015(c)(2)(i); 12 CFR 617.7015(c)(2)(ii); 12 CFR 617.7015(c)(2)(iii); 12 CFR 617.7015(c)(2)(iv); 12 CFR 617.7015(c)(4) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `BRR-WAIVER-FORM` | regulatory | V | 12 CFR 617.7010(b); 12 CFR 617.7010(c), form; 12 CFR 617.7010(c), counsel statement | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `BRR-ELECTRONIC-DELIVERY` | regulatory | V | 12 CFR 617.7005 | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `BRR-ADVERSE-DECISION` | regulatory | V | 12 CFR 617.7000 (Adverse credit decision)(1)-(2) | applies, does_not_apply, unable_to_determine |  |
| `BRR-DECISION-NOTICE` | regulatory | V | 12 CFR 617.7300 | does_not_apply, not_satisfied, review_required, satisfied, unable_to_determine |  |
| `BRR-DECISION-RECIPIENT` | regulatory | V | 12 CFR 617.7300 | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `BRR-ADVERSE-REASONS` | regulatory | V | 12 CFR 617.7300(a) | not_satisfied, satisfied, unable_to_determine |  |
| `BRR-ADVERSE-REVIEW-RIGHT` | regulatory | V | 12 CFR 617.7300(b); 12 CFR 617.7300(c) | not_satisfied, satisfied, unable_to_determine |  |
| `BRR-ADVERSE-REVIEW-PROCESS` | regulatory | V | 12 CFR 617.7300(d) | not_satisfied, satisfied, unable_to_determine |  |
| `BRR-CRC-MEMBERS` | regulatory | V | 12 CFR 617.7305, farmer-elected board member; 12 CFR 617.7305, loan officer; 12 CFR 617.7015(b)(1); 12 CFR 617.7015(b)(2) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `BRR-CRC-MEETING-NOTICE` | regulatory | V | 12 CFR 617.7310(a); 12 CFR 617.7015(b)(1); 12 CFR 617.7015(b)(2) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `BRR-CRC-APPEARANCE` | regulatory | V | 12 CFR 617.7310(b), appearance in person; 12 CFR 617.7310(b), counsel or other representative; 12 CFR 617.7015(b)(1); 12 CFR 617.7015(b)(2) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `BRR-CRC-COPIES` | regulatory | V | 12 CFR 617.7310(c); 12 U.S.C. 2200; 12 CFR 617.7015(b)(1); 12 CFR 617.7015(b)(2) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `BRR-CRC-EVALUATION` | regulatory | V | 12 CFR 617.7310(d); 12 CFR 617.7310(d) (second sentence); 12 U.S.C. 2202(d)(1); 12 CFR 617.7310(d)(1), list of evaluators; 12 CFR 617.7310(d)(1), copy of part 614, subpart F; 12 CFR 617.7015(b)(1); 12 CFR 617.7015(b)(2) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `BRR-CRC-CONSIDERATION` | regulatory | V | 12 CFR 617.7310(d)(3), consideration of the evaluation; 12 CFR 617.7310(d)(3), evaluation that does not conform; 12 CFR 617.7310(d)(2); 12 CFR 617.7015(b)(1); 12 CFR 617.7015(b)(2) | does_not_apply, not_satisfied, review_required, satisfied, unable_to_determine |  |
| `BRR-CRC-DECISION` | regulatory | V | 12 CFR 617.7310(e), decision in 30 days; 12 CFR 617.7310(e), written notice; 12 CFR 617.7015(b)(1); 12 CFR 617.7015(b)(2) | does_not_apply, not_satisfied, review_required, satisfied, unable_to_determine |  |
| `BRR-CRC-RECORD` | regulatory | V | 12 CFR 617.7315; 12 CFR 617.7015(b)(1); 12 CFR 617.7015(b)(2) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |

## Collateral evaluation (`cev`, revision 4)

| Requirement | Basis | Mark | Citations | Tested outcomes | Loan origination IDs |
| --- | --- | --- | --- | --- | --- |
| `CEV-COVERAGE` | regulatory | V | 12 CFR 614.4250(a); 12 CFR 614.4245(a) | applies, does_not_apply, unable_to_determine | AR-13 |
| `CEV-APPRAISAL-REQUIRED` | regulatory | V | 12 CFR 614.4260(b)(1); 12 CFR 614.4260(c)(1)-(4); 12 CFR 614.4260(c)(5); 12 CFR 614.4260(c)(6)-(7); 12 CFR 614.4240(u)(1); 12 CFR 614.4240(u)(2)-(3); 12 CFR 614.4240(e); 59 FR 46725 (Sept. 12, 1994); 59 FR 46725 (Sept. 12, 1994), 614.4260(b); 60 FR 2683 (Jan. 11, 1995); 12 CFR 614.4240(a); 12 CFR 614.4260(a) | applies, does_not_apply, unable_to_determine | AR-13 |
| `CEV-EXCEPTION-DOCUMENTED` | regulatory | V | 12 CFR 614.4260(c) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `CEV-APPRAISER-LICENSED` | regulatory | V | 12 CFR 614.4260(b)(1) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `CEV-APPRAISER-CERTIFIED` | regulatory | V | 12 CFR 614.4260(b)(2) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `CEV-APPRAISER-INTERSTATE` | regulatory | V | 12 CFR 614.4260(e) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `CEV-EVALUATION-WRITTEN` | regulatory | V | 12 CFR 614.4250(a); 12 CFR 614.4250(a)(2) | not_satisfied, satisfied, unable_to_determine |  |
| `CEV-EVALUATOR-QUALIFIED` | regulatory | V | 12 CFR 614.4260(a); 12 CFR 614.4267(b); 12 CFR 614.4240(n); 12 CFR 614.4245(a)(3) | not_satisfied, satisfied, unable_to_determine |  |
| `CEV-MARKET-VALUE` | regulatory | V | 12 CFR 614.4250(a)(1); 12 CFR 614.4265(a); 12 CFR 614.4266(a) | not_satisfied, satisfied, unable_to_determine |  |
| `CEV-REPORT-DESCRIPTION` | regulatory | V | 12 CFR 614.4250(a)(3)-(5); 12 CFR 614.4240(b), appraisal; 12 CFR 614.4240(w), valuation | not_satisfied, satisfied, unable_to_determine |  |
| `CEV-REPORT-ANALYSIS` | regulatory | V | 12 CFR 614.4250(a)(6) | not_satisfied, satisfied, unable_to_determine |  |
| `CEV-CERTIFICATION` | regulatory | V | 12 CFR 614.4250(a)(7) | not_satisfied, satisfied, unable_to_determine |  |
| `CEV-REAL-APPROACHES` | regulatory | V | 12 CFR 614.4265(b)(1)-(3) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `CEV-REAL-INCOME-CAPACITY` | regulatory | V | 12 CFR 614.4265(c); 12 CFR 614.4265(d) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `CEV-REAL-INFLUENCES` | regulatory | V | 12 CFR 614.4265(f) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `CEV-PERSONAL-CONTENT` | regulatory | V | 12 CFR 614.4266(b); 12 CFR 614.4265(e) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `CEV-INTANGIBLE-CONTENT` | regulatory | V | 12 CFR 614.4266(c) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `CEV-PERSONAL-APPRAISAL` | regulatory | V | 12 CFR 614.4266(e) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `CEV-EVALUATOR-INTEREST` | regulatory | V | 12 CFR 614.4255(a)(1); 12 CFR 614.4255(c) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `CEV-DIRECTOR-ROLE` | regulatory | V | 12 CFR 614.4255(a)(2)-(3) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `CEV-OFFICER-ROLE` | regulatory | V | 12 CFR 614.4255(b) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `CEV-APPRAISER-INDEPENDENCE` | regulatory | V | 12 CFR 614.4255(c) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `CEV-FEE-APPRAISER-ENGAGEMENT` | regulatory | V | 12 CFR 614.4255(d) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `CEV-PURCHASE-APPRAISER-ROLE` | regulatory | V | 12 CFR 614.4255(e) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |

## Equal Credit Opportunity Act (Regulation B) (`ecoa`, revision 5)

| Requirement | Basis | Mark | Citations | Tested outcomes | Loan origination IDs |
| --- | --- | --- | --- | --- | --- |
| `ECOA-VALUATION-SCOPE` | regulatory | V | 12 CFR 1002.14(a)(1) | applies, does_not_apply, unable_to_determine |  |
| `ECOA-VALUATION-NOTICE` | regulatory | V | 12 CFR 1002.14(a)(2) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `ECOA-VALUATION-COPY` | regulatory | V | 12 CFR 1002.14(a)(1); Official interpretations of 12 CFR 1002.14, comment 14(a)(1)-4.i | does_not_apply, not_satisfied, review_required, satisfied, unable_to_determine |  |
| `ECOA-ADVERSE-ACTION` | regulatory | V | 12 CFR 1002.9(a)(1)(ii); Supplement I to 12 CFR part 1002, comment 9(a)(1)-3; 12 CFR 1002.2(c)(1)(i); 12 CFR 1002.2(c)(1)(ii); 12 CFR 1002.2(c)(2)(iv); 12 CFR 1002.2(c)(2)(v); 12 CFR 1002.9(a)(1)(iv) | applies, does_not_apply, unable_to_determine |  |
| `ECOA-NOTICE-TIMING` | regulatory | V | 12 CFR 1002.9(a)(1)(i); 12 CFR 1002.9(a)(1)(ii); 12 CFR 1002.9(a)(1)(iii); 12 CFR 1002.9(c)(1); 12 CFR 1002.9(a)(3)(ii); 12 CFR 1002.9(a)(3)(ii)(A); 12 CFR 1002.9(e); 12 CFR 1002.2(f); Supplement I to 12 CFR part 1002, comment 9(c)(3)-1; Supplement I to 12 CFR part 1002, comment 9-2; 12 CFR 1002.2(c)(2)(iv); 12 CFR 1002.2(c)(2)(v) | does_not_apply, not_satisfied, review_required, satisfied, unable_to_determine |  |
| `ECOA-NOTICE-TIMING-COUNTEROFFER` | regulatory | V | 12 CFR 1002.9(a)(1)(iv) | not_satisfied, satisfied, unable_to_determine |  |
| `ECOA-NOTICE-CONTENT` | regulatory | V | 12 CFR 1002.9(a)(2); 12 CFR 1002.9(a)(2)(ii); 12 CFR 1002.9(b)(1); 12 CFR 1002.9(c)(2); 12 CFR 1002.9(d); 12 CFR 1002.9(a)(3)(ii); 12 CFR 1002.9(c)(1); 12 CFR 1002.9(a)(3)(i); 12 CFR 1002.9(a)(3)(i)(A); 12 CFR 1002.9(a)(3)(i)(B); 12 CFR 1002.9(a)(3)(i)(C); 12 CFR 1002.2(g) | does_not_apply, not_satisfied, review_required, satisfied, unable_to_determine |  |
| `ECOA-REASONS-SPECIFIC` | regulatory | V | 12 CFR 1002.9(a)(2)(i); 12 CFR 1002.9(b)(2) | not_satisfied, satisfied, unable_to_determine |  |
| `ECOA-NOTICE-RECIPIENT` | regulatory | V | 12 CFR 1002.9(f) | not_satisfied, satisfied, unable_to_determine |  |
| `ECOA-MARITAL-INQUIRY` | regulatory | V | 12 CFR 1002.5(d)(1); 12 CFR 1002.2(u) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `ECOA-SPOUSE-SIGNATURE` | regulatory | V | 12 CFR 1002.7(d)(1); 12 CFR 1002.7(d)(4); 12 CFR 1002.7(d)(5); 12 CFR 1002.2(e) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `ECOA-AGE-PUBLIC-ASSISTANCE` | regulatory | V | 12 CFR 1002.6(b)(2)(i); 12 CFR 1002.6(b)(2)(ii); 12 CFR 1002.6(b)(2)(iii); 12 CFR 1002.6(b)(2)(iv); 12 CFR 1002.2(o); 12 CFR 1002.2(p)(1) | not_satisfied, satisfied, unable_to_determine |  |
| `ECOA-PROHIBITED-BASIS-USE` | regulatory | V | 12 CFR 1002.6(b)(9) | not_satisfied, review_required, satisfied, unable_to_determine |  |

## Eligibility of the borrower and scope of financing (`elig`, revision 3)

| Requirement | Basis | Mark | Citations | Tested outcomes | Loan origination IDs |
| --- | --- | --- | --- | --- | --- |
| `ELIG-COVERAGE` | regulatory | V | 12 CFR 613.3000(b); 12 CFR 613.3005; 12 CFR 619.9060; 12 CFR 619.9020; 12 CFR 619.9140; 12 CFR 614.4050(b)(2) | applies, does_not_apply, unable_to_determine |  |
| `ELIG-BORROWER-CATEGORY` | regulatory | V | 12 CFR 613.3000(b); 12 CFR 613.3010(a); 12 CFR 613.3020(a); 12 CFR 613.3030(b) | not_satisfied, satisfied, unable_to_determine |  |
| `ELIG-PERSON-STATUS` | regulatory | V | 12 CFR 613.3000(a)(3) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `ELIG-LEGAL-ENTITY` | regulatory | V | 12 CFR 613.3000(a)(2) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `ELIG-FARMER` | regulatory | V | 12 CFR 613.3000(a)(1); 12 CFR 619.9025 | not_satisfied, satisfied, unable_to_determine |  |
| `ELIG-AQUATIC` | regulatory | V | 12 CFR 613.3000(a)(4) | not_satisfied, satisfied, unable_to_determine |  |
| `ELIG-SPECULATION` | regulatory | V | 12 CFR 613.3005 | not_satisfied, satisfied, unable_to_determine |  |
| `ELIG-TOTAL-AGRICULTURAL` | regulatory | V | 12 CFR 613.3005; 62 FR 4429 (Jan. 30, 1997) at 4436 | not_satisfied, satisfied, unable_to_determine |  |
| `ELIG-NONFARM-PURPOSE` | regulatory | V | 12 CFR 613.3005; 62 FR 4429 (Jan. 30, 1997) at 4436 | not_satisfied, review_required, satisfied, unable_to_determine |  |
| `ELIG-PM-ELIGIBILITY` | regulatory | V | 12 CFR 613.3010(a)(1); 12 CFR 613.3010(a)(2); 12 CFR 613.3010(a)(3); 12 CFR 613.3010(a)(4); 12 CFR 613.3010(a)(5) | not_satisfied, satisfied, unable_to_determine |  |
| `ELIG-PM-BASIS` | regulatory | V | 12 CFR 613.3010(a) | not_satisfied, satisfied, unable_to_determine |  |
| `ELIG-PM-DOCUMENTATION` | regulatory | V | 12 CFR 613.3010(d); 12 CFR 613.3010(d)(1)(i); 12 CFR 613.3010(d)(1); 73 FR 30460 (May 28, 2008) at 30474 | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `ELIG-PM-INTENT` | regulatory | V | 12 CFR 613.3010(d); 12 CFR 613.3010(d)(1)(ii); 12 CFR 613.3010(d)(1) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `ELIG-PM-INTEGRATION` | regulatory | V | 12 CFR 613.3010(d); 12 CFR 613.3010(d)(3) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `ELIG-SERVICE-BORROWER` | regulatory | V | 12 CFR 613.3020(a) | not_satisfied, satisfied, unable_to_determine |  |
| `ELIG-SERVICE-PURPOSE` | regulatory | V | 12 CFR 613.3020(b)(1); 12 CFR 613.3020(b)(2) | not_satisfied, satisfied, unable_to_determine |  |
| `ELIG-SERVICE-LIMIT` | regulatory | V | 12 CFR 613.3020(c) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `ELIG-RURAL-HOMEOWNER` | regulatory | V | 12 CFR 613.3030(a)(1) | not_satisfied, review_required, satisfied, unable_to_determine |  |
| `ELIG-RURAL-AREA` | regulatory | V | 12 CFR 613.3030(a)(3); 12 CFR 613.3030(a)(2) | not_satisfied, satisfied, unable_to_determine |  |
| `ELIG-RURAL-DWELLING` | regulatory | V | 12 CFR 613.3030(a)(2) | not_satisfied, satisfied, unable_to_determine |  |
| `ELIG-RURAL-PRICE` | regulatory | V | 12 CFR 613.3030(a)(4)(i); 12 CFR 613.3030(a)(4)(ii); 62 FR 4429 (Jan. 30, 1997) at 4439 | not_satisfied, review_required, satisfied, unable_to_determine |  |
| `ELIG-RURAL-PURPOSE` | regulatory | V | 12 CFR 613.3030(c) | not_satisfied, satisfied, unable_to_determine |  |
| `ELIG-RURAL-ONE-HOME` | regulatory | V | 12 CFR 613.3030(b) | not_satisfied, satisfied, unable_to_determine |  |

## Consumer consent to electronic records (E-SIGN Act) (`esign`, revision 4)

| Requirement | Basis | Mark | Citations | Tested outcomes | Loan origination IDs |
| --- | --- | --- | --- | --- | --- |
| `ESIGN-COVERAGE` | regulatory | V | 15 U.S.C. 7001(c)(1); 15 U.S.C. 7001(c)(5); 15 U.S.C. 7001 note (Effective Date); 15 U.S.C. 7006(1) | applies, does_not_apply, unable_to_determine |  |
| `ESIGN-CONSENT-AFFIRMATIVE` | regulatory | V | 15 U.S.C. 7001(c)(1)(A); 12 CFR 1002.4(d)(2) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `ESIGN-CONSENT-NOT-WITHDRAWN` | regulatory | V | 15 U.S.C. 7001(c)(1)(A); 15 U.S.C. 7001(c)(4) | not_satisfied, review_required, satisfied, unable_to_determine |  |
| `ESIGN-STATEMENT-TIMING` | regulatory | V | 15 U.S.C. 7001(c)(1)(B) | not_satisfied, satisfied, unable_to_determine |  |
| `ESIGN-STATEMENT-CONSPICUOUS` | regulatory | V | 15 U.S.C. 7001(c)(1)(B) | not_satisfied, satisfied, unable_to_determine |  |
| `ESIGN-STATEMENT-PAPER-OPTION` | regulatory | V | 15 U.S.C. 7001(c)(1)(B)(i)(I) | not_satisfied, satisfied, unable_to_determine |  |
| `ESIGN-STATEMENT-WITHDRAWAL-RIGHT` | regulatory | V | 15 U.S.C. 7001(c)(1)(B)(i)(II) | not_satisfied, satisfied, unable_to_determine |  |
| `ESIGN-STATEMENT-CONSENT-SCOPE` | regulatory | V | 15 U.S.C. 7001(c)(1)(B)(ii) | not_satisfied, satisfied, unable_to_determine |  |
| `ESIGN-STATEMENT-WITHDRAWAL-PROCEDURE` | regulatory | V | 15 U.S.C. 7001(c)(1)(B)(iii) | not_satisfied, satisfied, unable_to_determine |  |
| `ESIGN-STATEMENT-CONTACT-UPDATE` | regulatory | V | 15 U.S.C. 7001(c)(1)(B)(iii) | not_satisfied, satisfied, unable_to_determine |  |
| `ESIGN-STATEMENT-PAPER-COPY` | regulatory | V | 15 U.S.C. 7001(c)(1)(B)(iv)(I) | not_satisfied, satisfied, unable_to_determine |  |
| `ESIGN-STATEMENT-PAPER-COPY-FEE` | regulatory | V | 15 U.S.C. 7001(c)(1)(B)(iv)(II) | not_satisfied, satisfied, unable_to_determine |  |
| `ESIGN-HARDWARE-SOFTWARE-STATEMENT` | regulatory | V | 15 U.S.C. 7001(c)(1)(C)(i) | not_satisfied, satisfied, unable_to_determine |  |
| `ESIGN-ACCESS-DEMONSTRATION` | regulatory | V | 15 U.S.C. 7001(c)(1)(C)(ii) | not_satisfied, review_required, satisfied, unable_to_determine |  |
| `ESIGN-CHANGE-REQUIREMENTS-STATEMENT` | regulatory | V | 15 U.S.C. 7001(c)(1)(D); 15 U.S.C. 7001(c)(1)(D)(i)(I) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `ESIGN-CHANGE-WITHDRAWAL-TERMS` | regulatory | V | 15 U.S.C. 7001(c)(1)(D)(i)(II) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `ESIGN-CHANGE-NEW-DEMONSTRATION` | regulatory | V | 15 U.S.C. 7001(c)(1)(D)(ii); 15 U.S.C. 7001(c)(1)(C)(i); 15 U.S.C. 7001(c)(1)(C)(ii) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `ESIGN-RECEIPT-ACKNOWLEDGMENT` | regulatory | V | 15 U.S.C. 7001(c)(2)(B) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `ESIGN-ORAL-COMMUNICATION` | regulatory | V | 15 U.S.C. 7001(c)(6) | not_satisfied, review_required, satisfied, unable_to_determine |  |
| `ESIGN-RECORD-RETAINABLE` | regulatory | V | 15 U.S.C. 7001(e) | review_required, satisfied, unable_to_determine |  |

## Fair Credit Reporting Act: adverse action and risk-based pricing notices (`fcra`, revision 5)

| Requirement | Basis | Mark | Citations | Tested outcomes | Loan origination IDs |
| --- | --- | --- | --- | --- | --- |
| `FCRA-COVERAGE-ADVERSE-ACTION` | regulatory | V | 15 U.S.C. 1681m(a); 15 U.S.C. 1681a(c); 15 U.S.C. 1681a(k)(1)(A); 15 U.S.C. 1691(d)(6); 12 CFR 1002.2(c)(1)(i) | applies, does_not_apply, unable_to_determine |  |
| `FCRA-COVERAGE-RISK-PRICING` | regulatory | V | 12 CFR 1022.70(a)(1)(i); 12 CFR 1022.70(a)(2); 12 CFR 1022.75(b)(1); 12 CFR 1022.75(b)(2) | applies, does_not_apply, unable_to_determine |  |
| `FCRA-RBP-REQUIRED` | regulatory | V | 12 CFR 1022.72(a)(2); 12 CFR 1022.72(b)(1)(i)(B); 12 CFR 1022.72(b)(1)(iv); 12 CFR 1022.72(b)(2)(ii); 12 CFR 1022.72(b)(2)(iii); 12 CFR 1022.74(a)(1); 12 CFR 1022.74(b); 12 CFR 1022.74(c)(1)(i); 12 CFR 1022.74(c)(1)(ii); 75 FR 2724, at 2739; 12 CFR 1022.74(d)(1)(ii); 12 CFR 1022.74(e)(1)(ii) | applies, does_not_apply, unable_to_determine |  |
| `FCRA-RBP-CUTOFF-RECALCULATION` | regulatory | V | 12 CFR 1022.72(b)(1)(iii)(C), two years; 12 CFR 1022.72(b)(1)(iii)(C), one year; 12 CFR 1022.72(b)(1)(iii)(C), new consumers; 75 FR 2724, at 2740 | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `FCRA-RBP-NOTICE-TIMING` | regulatory | V | 12 CFR 1022.72(a); 12 CFR 1022.73(c)(1)(i); 12 CFR 1022.73(c)(1)(ii); 12 CFR 1022.73(c)(1) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `FCRA-RBP-NOTICE-CONTENT` | regulatory | V | 12 CFR 1022.73(a)(1)(i); 12 CFR 1022.73(a)(1)(ii); 12 CFR 1022.73(a)(1)(iii); 12 CFR 1022.73(a)(1)(iv); 12 CFR 1022.73(a)(1)(v); 12 CFR 1022.73(a)(1)(vi); 12 CFR 1022.73(a)(1)(vii); 12 CFR 1022.73(a)(1)(viii) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `FCRA-RBP-NOTICE-SCORE` | regulatory | V | 12 CFR 1022.73(a)(1)(ix); 12 CFR 1022.73(a)(1)(ix)(A); 12 CFR 1022.73(a)(1)(ix)(B); 12 CFR 1022.73(a)(1)(ix)(C); 12 CFR 1022.73(a)(1)(ix)(D); 12 CFR 1022.73(a)(1)(ix)(E); 12 CFR 1022.73(a)(1)(ix)(F); 12 CFR 1022.73(d)(1) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `FCRA-RBP-NOTICE-FORM` | regulatory | V | 12 CFR 1022.73(b)(1), notice form; 12 CFR 1022.73(b)(1), clear and conspicuous | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `FCRA-CSD-CONTENT-RESIDENTIAL` | regulatory | V | 12 CFR 1022.74(d)(1)(i); 12 CFR 1022.74(d)(1)(ii)(A); 12 CFR 1022.74(d)(1)(ii)(B); 12 CFR 1022.74(d)(1)(ii)(C); 12 CFR 1022.74(d)(1)(ii)(D); 12 CFR 1022.74(d)(1)(ii)(E); 12 CFR 1022.74(d)(1)(ii)(F); 12 CFR 1022.74(d)(1)(ii)(G); 12 CFR 1022.74(d)(1)(ii)(H); 12 CFR 1022.74(d)(1)(ii)(I); 12 CFR 1022.74(d)(4)(i) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `FCRA-CSD-CONTENT-OTHER` | regulatory | V | 12 CFR 1022.74(e)(1)(i); 12 CFR 1022.74(e)(1)(ii)(A); 12 CFR 1022.74(e)(1)(ii)(B); 12 CFR 1022.74(e)(1)(ii)(C); 12 CFR 1022.74(e)(1)(ii)(D); 12 CFR 1022.74(e)(1)(ii)(E); 12 CFR 1022.74(e)(1)(ii)(F); 12 CFR 1022.74(e)(1)(ii)(G); 12 CFR 1022.74(e)(1)(ii)(H); 12 CFR 1022.74(e)(1)(ii)(I); 12 CFR 1022.74(e)(1)(ii)(J); 12 CFR 1022.74(e)(1)(ii)(K); 12 CFR 1022.74(e)(1)(ii)(L); 12 CFR 1022.74(e)(4)(i) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `FCRA-CSD-NO-SCORE` | regulatory | V | 12 CFR 1022.74(f)(1)(i); 12 CFR 1022.74(f)(1)(ii); 12 CFR 1022.74(f)(1)(iii)(A); 12 CFR 1022.74(f)(1)(iii)(B); 12 CFR 1022.74(f)(1)(iii)(C); 12 CFR 1022.74(f)(1)(iii)(D); 12 CFR 1022.74(f)(1)(iii)(E); 12 CFR 1022.74(f)(1)(iii)(F); 12 CFR 1022.74(f)(1)(iii)(G); 12 CFR 1022.74(f)(1)(iii)(H); 12 CFR 1022.74(f)(1)(iii)(I); 12 CFR 1022.74(f)(1) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `FCRA-CSD-TIMING` | regulatory | V | 12 CFR 1022.74(d)(3); 12 CFR 1022.74(e)(3); 12 CFR 1022.74(f)(4) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `FCRA-CSD-FORM` | regulatory | V | 12 CFR 1022.74(d)(2); 12 CFR 1022.74(e)(2); 12 CFR 1022.74(f)(3) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `FCRA-NOTICE-EACH-CONSUMER` | regulatory | V | 12 CFR 1022.75(c)(1), notice with a score; 12 CFR 1022.75(c)(1), notice with no score; 12 CFR 1022.75(c)(2) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `FCRA-ADVERSE-NOTICE` | regulatory | V | 15 U.S.C. 1681m(a)(1); 15 U.S.C. 1681m(h)(4) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `FCRA-ADVERSE-SCORE` | regulatory | V | 15 U.S.C. 1681m(a)(2); 15 U.S.C. 1681m(a)(2)(A); 15 U.S.C. 1681m(a)(2)(B); 15 U.S.C. 1681g(f)(1)(B); 15 U.S.C. 1681g(f)(1)(C); 15 U.S.C. 1681g(f)(1)(D); 15 U.S.C. 1681g(f)(1)(E); 15 U.S.C. 1681g(f)(9) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `FCRA-ADVERSE-AGENCY` | regulatory | V | 15 U.S.C. 1681m(a)(3)(A); 15 U.S.C. 1681m(a)(3)(B) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `FCRA-ADVERSE-RIGHTS` | regulatory | V | 15 U.S.C. 1681m(a)(4)(A); 15 U.S.C. 1681m(a)(4)(B) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `FCRA-THIRD-PARTY-NOTICE` | regulatory | V | 15 U.S.C. 1681m(b)(1), condition; 15 U.S.C. 1681m(b)(1), right to request | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `FCRA-THIRD-PARTY-DISCLOSURE` | regulatory | V | 15 U.S.C. 1681m(b)(1), disclosure on request | does_not_apply, not_satisfied, review_required, satisfied, unable_to_determine |  |
| `FCRA-AFFILIATE-NOTICE` | regulatory | V | 15 U.S.C. 1681m(b)(2)(A)(i); 15 U.S.C. 1681m(b)(2)(B); 15 U.S.C. 1681m(b)(2)(C)(i)(I); 15 U.S.C. 1681m(b)(2)(C)(i)(II); 15 U.S.C. 1681m(b)(2)(C)(ii)(I); 15 U.S.C. 1681m(b)(2)(C)(ii)(II) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `FCRA-AFFILIATE-DISCLOSURE` | regulatory | V | 15 U.S.C. 1681m(b)(2)(A)(ii) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |

## Flood zone determination and flood insurance (12 CFR part 614, subpart S) (`fzd`, revision 3)

| Requirement | Basis | Mark | Citations | Tested outcomes | Loan origination IDs |
| --- | --- | --- | --- | --- | --- |
| `FZD-APPLICABILITY` | regulatory | V | 12 CFR 614.4925, designated loan; 12 CFR 614.4925, building; 12 CFR 614.4925, mobile home; 12 CFR 614.4940(a) | applies, does_not_apply, review_required, unable_to_determine |  |
| `FZD-DETERMINATION` | regulatory | V | 12 CFR 614.4940(a); 12 CFR 614.4940(b); 12 CFR 614.4930(a) | not_satisfied, satisfied, unable_to_determine |  |
| `FZD-INSURANCE` | regulatory | V | 12 CFR 614.4930(a), purchase requirement; 12 CFR 614.4930(a), amount; 12 CFR 614.4932(a); 12 CFR 614.4932(b); 12 CFR 614.4930(c)(1); 12 CFR 614.4930(c)(3)(ii); 12 CFR 614.4930(c)(3)(iii); 12 CFR 614.4930(c)(3)(iv); 12 CFR 614.4930(c)(4); 12 CFR 614.4930(c)(4)(i); 12 CFR 614.4930(c)(4)(iii); 12 CFR 614.4930(c)(4)(iv) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `FZD-NOTICE` | regulatory | V | 12 CFR 614.4955(a); 12 CFR 614.4955(b)(1); 12 CFR 614.4955(b)(2); 12 CFR 614.4955(b)(3); 12 CFR 614.4955(b)(4); 12 CFR 614.4955(b)(5); 12 CFR 614.4955(b)(6); 12 CFR 614.4955(c), timing; 12 CFR 614.4955(d); 12 CFR 614.4925; 12 CFR 614.4955(c), form of servicer notice; 12 CFR 614.4955(e) | not_satisfied, review_required, satisfied, unable_to_determine |  |
| `FZD-ESCROW` | regulatory | V | 12 CFR 614.4935(a)(1); 12 CFR 614.4935(a)(2)(i); 12 CFR 614.4935(a)(2)(ii); 12 CFR 614.4935(a)(2)(iii); 12 CFR 614.4935(a)(2)(iv); 12 CFR 614.4935(a)(2)(v); 12 CFR 614.4935(a)(2)(vi); 12 CFR 614.4935(c)(1) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `FZD-ESCROW-NOTICE` | regulatory | V | 12 CFR 614.4935(b); 12 CFR 614.4935(c)(1) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `FZD-FORCE-PLACEMENT` | regulatory | V | 12 CFR 614.4945(a), notification; 12 CFR 614.4945(a), purchase | does_not_apply, not_satisfied, review_required, satisfied, unable_to_determine |  |
| `FZD-SERVICER-IDENTITY` | regulatory | V | 12 CFR 614.4960(a) | not_satisfied, satisfied, unable_to_determine |  |

## Home Mortgage Disclosure Act (Regulation C) (`hmda`, revision 3)

| Requirement | Basis | Mark | Citations | Tested outcomes | Loan origination IDs |
| --- | --- | --- | --- | --- | --- |
| `HMDA-INSTITUTION` | regulatory | V | 12 CFR 1003.2(g); 12 CFR 1003.3(a)(1) | applies, does_not_apply |  |
| `HMDA-DWELLING` | regulatory | V | 12 CFR 1003.2(d); 12 CFR 1003.2(o); 12 CFR 1003.2(f) | applies, does_not_apply |  |
| `HMDA-EXCL-FIDUCIARY-CAPACITY` | regulatory | V | 12 CFR 1003.3(c); 12 CFR 1003.3(c)(1); 12 CFR 1003.2(b)(1); 12 CFR 1003.2(e); Supplement I to 12 CFR part 1003, comment 3(c)(1)-1; Supplement I to 12 CFR part 1003, comment 3(c)(11)-1 | applies, review_required |  |
| `HMDA-EXCL-UNIMPROVED-LAND` | regulatory | V | 12 CFR 1003.3(c); 12 CFR 1003.3(c)(2); Supplement I to 12 CFR part 1003, comment 3(c)(2)-1 | applies |  |
| `HMDA-EXCL-TEMPORARY-FINANCING` | regulatory | V | 12 CFR 1003.3(c); Supplement I to 12 CFR part 1003, comment 3(c)(3)-1; Supplement I to 12 CFR part 1003, comment 3(c)(3)-1.iv; Supplement I to 12 CFR part 1003, comment 3(c)(3)-2 | applies |  |
| `HMDA-EXCL-POOL-INTEREST-PURCHASE` | regulatory | V | 12 CFR 1003.3(c); 12 CFR 1003.3(c)(4) | applies, does_not_apply |  |
| `HMDA-EXCL-SERVICING-RIGHTS-PURCHASE` | regulatory | V | 12 CFR 1003.3(c); 12 CFR 1003.3(c)(5) | applies, does_not_apply |  |
| `HMDA-EXCL-MERGER-ACQUISITION-PURCHASE` | regulatory | V | 12 CFR 1003.3(c); 12 CFR 1003.3(c)(6) | applies, does_not_apply |  |
| `HMDA-EXCL-AMOUNT` | regulatory | V | 12 CFR 1003.3(c); 12 CFR 1003.3(c)(7) | applies |  |
| `HMDA-EXCL-PARTIAL-INTEREST-PURCHASE` | regulatory | V | 12 CFR 1003.3(c); 12 CFR 1003.3(c)(8) | applies, does_not_apply |  |
| `HMDA-EXCL-AGRICULTURAL` | regulatory | V | 12 CFR 1003.3(c); 12 CFR 1003.3(c)(9); Supplement I to 12 CFR part 1003, comment 3(c)(9)-1 | applies |  |
| `HMDA-EXCL-BUSINESS` | regulatory | V | 12 CFR 1003.3(c)(10); 12 CFR 1003.2(p) | applies, does_not_apply |  |
| `HMDA-EXCL-VOLUME` | regulatory | V | 12 CFR 1003.3(c)(11); 12 CFR 1003.3(c)(12) | applies |  |
| `HMDA-EXCL-NY-SUPPLEMENTAL-CONSOLIDATION` | regulatory | V | 12 CFR 1003.3(c)(13) | applies, does_not_apply, unable_to_determine |  |
| `HMDA-COVERAGE` | regulatory | V | 12 CFR 1003.2(e); 12 CFR 1003.3(c); 12 CFR 1003.3(c)(1); 12 CFR 1003.3(c)(4); 12 CFR 1003.3(c)(5); 12 CFR 1003.3(c)(6); 12 CFR 1003.3(c)(8); 12 CFR 1003.3(c)(9); 12 CFR 1003.3(c)(10); 12 CFR 1003.3(c)(11); 12 CFR 1003.3(c)(13); 12 CFR 1003.3(c)(2); 12 CFR 1003.3(c)(7); 12 CFR 1003.3(c)(12) | applies, review_required, unable_to_determine |  |
| `HMDA-ACTION` | regulatory | V | 12 CFR 1003.4(a)(8)(i); 12 CFR 1003.4(a)(8)(ii); 12 CFR 1003.4(a)(1)(ii); 12 CFR 1003.4(a)(8) | not_satisfied, satisfied, unable_to_determine |  |
| `HMDA-RATE-SPREAD` | regulatory | V | 12 CFR 1003.4(a)(12)(i); 12 CFR 1003.2(b)(2); 12 CFR 1003.3(d)(1)(iii); 12 CFR 1003.4(a)(12); Supplement I to 12 CFR part 1003, comment 3(c)(10)-2 | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `HMDA-PARTIAL-EXEMPTION` | regulatory | V | 12 CFR 1003.3(d)(2); 12 CFR 1003.3(d)(3); 12 CFR 1003.3(d)(6); 12 CFR 1003.3(d)(1)(iii); 12 CFR 1003.3(d) | not_satisfied, satisfied, unable_to_determine |  |
| `HMDA-LAR-ITEMS` | regulatory | V | 12 CFR 1003.4(a), data to collect; 12 CFR 1003.4(a), items of data | not_satisfied, satisfied, unable_to_determine |  |
| `HMDA-LAR-01` | regulatory | V | 12 CFR 1003.4(a)(1)(i); 12 CFR 1003.4(a)(1)(i)(B); 12 CFR 1003.4(a)(1)(i)(C); 12 CFR part 1003 Appendix C, example; 12 CFR part 1003 Appendix C, check digit validation; 12 CFR 1003.3(d)(5); 12 CFR 1003.4(a)(1) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-02` | regulatory | V | 12 CFR 1003.4(a)(2) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-03` | regulatory | V | 12 CFR 1003.4(a)(3) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-04` | regulatory | V | 12 CFR 1003.4(a)(4); 12 CFR 1003.2(b)(2); 12 CFR 1003.4(a); Supplement I to 12 CFR part 1003, comment 4(a)(4)-2 | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-05` | regulatory | V | 12 CFR 1003.4(a)(5) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-06` | regulatory | V | 12 CFR 1003.4(a)(6) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-07` | regulatory | V | 12 CFR 1003.4(a)(7) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-08` | regulatory | V | 12 CFR 1003.4(a)(8)(i); 12 CFR 1003.4(a)(8)(ii); 12 CFR 1003.4(a)(8) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-09` | regulatory | V | Supplement I to 12 CFR part 1003, comment 4(a)(9)(i)-3; Supplement I to 12 CFR part 1003, comment 4(a)(9)(ii)(A)-1; Supplement I to 12 CFR part 1003, comment 4(a)(9)(ii)(B)-2; Supplement I to 12 CFR part 1003, comment 4(a)(9)(ii)(C)-2; Supplement I to 12 CFR part 1003, comment 4(a)(9)-5; 12 CFR 1003.2(c)(2); 12 CFR 1003.2(g)(2); 12 CFR 1003.4(a)(9)(i); 12 CFR 1003.4(a)(9)(ii)(B); 12 CFR 1003.4(a)(9)(ii); 12 CFR 1003.4(a)(9)(ii)(C); 12 CFR 1003.4(a)(9); 12 CFR 1003.4(e); 12 CFR 1003.4(a)(9)(ii)(A) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-10` | regulatory | V | Supplement I to 12 CFR part 1003, comment 4(a)(10)(ii)-2; Supplement I to 12 CFR part 1003, comment 4(a)(10)(ii)-4; Supplement I to 12 CFR part 1003, comment 4(a)(10)(iii)-3; Supplement I to 12 CFR part 1003, comment 4(a)(10)(iii)-6; Supplement I to 12 CFR part 1003, comment 4(a)(10)(iii)-7; Supplement I to 12 CFR part 1003, comment 4(a)(10)(iii)-8; Supplement I to 12 CFR part 1003, comment 4(a)(10)(iii)-9; Supplement I to 12 CFR part 1003, comment 4(a)(10)(iii)-10; 12 CFR 1003.4(a)(10)(i); 12 CFR 1003.4(a)(10)(iii); 12 CFR 1003.4(b)(1); 12 CFR part 1003 Appendix B, paragraph 3; 12 CFR 1003.4(b)(2); 12 CFR part 1003 Appendix B, paragraph 5; 12 CFR part 1003 Appendix B, paragraph 6; 12 CFR part 1003 Appendix B, paragraph 7; 12 CFR part 1003 Appendix B, paragraph 9.i; 12 CFR part 1003 Appendix B, paragraph 9.ii; 12 CFR part 1003 Appendix B, paragraph 9.iii; 12 CFR part 1003 Appendix B, paragraph 9.iv; 12 CFR part 1003 Appendix B, paragraph 9.v; 12 CFR part 1003 Appendix B, paragraph 10; 12 CFR part 1003 Appendix B, paragraph 11; 12 CFR 1003.4(a)(10)(ii); 12 CFR 1003.4(a)(10) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-11` | regulatory | V | 12 CFR 1003.4(a)(11) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-12` | regulatory | V | 12 CFR 1003.4(a)(12)(i); 12 CFR 1003.4(a)(12) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-13` | regulatory | V | 12 CFR 1003.4(a)(13) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-14` | regulatory | V | 12 CFR 1003.4(a)(14) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-15` | regulatory | V | 12 CFR 1003.4(a)(15)(i); 12 CFR 1003.4(a)(15) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-16` | regulatory | V | 12 CFR 1003.4(a)(16) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-DENIAL-REASON-LIMIT` | regulatory | V | Supplement I to 12 CFR part 1003, comment 4(a)(16)-1 | not_satisfied |  |
| `HMDA-LAR-17` | regulatory | V | 12 CFR 1003.4(a)(17); 12 CFR 1003.4(a)(17)(i); 12 CFR 1003.4(a)(17)(ii) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-18` | regulatory | V | 12 CFR 1003.4(a)(18) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-19` | regulatory | V | 12 CFR 1003.4(a)(19) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-20` | regulatory | V | 12 CFR 1003.4(a)(20) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-21` | regulatory | V | 12 CFR 1003.4(a)(21) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-22` | regulatory | V | Supplement I to 12 CFR part 1003, comment 4(a)(22)-2; 12 CFR 1003.4(a)(22); Supplement I to 12 CFR part 1003, comment 4(a)(22)-1 | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-23` | regulatory | V | 12 CFR 1003.4(a)(23) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-24` | regulatory | V | 12 CFR 1003.4(a)(24) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-25` | regulatory | V | Supplement I to 12 CFR part 1003, comment 4(a)(25)-5; 12 CFR 1003.4(a)(25) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-26` | regulatory | V | 12 CFR 1003.4(a)(26) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-27` | regulatory | V | 12 CFR 1003.4(a)(27); 12 CFR 1003.4(a)(27)(iv) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-28` | regulatory | V | 12 CFR 1003.4(a)(28) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-29` | regulatory | V | 12 CFR 1003.4(a)(29) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-30` | regulatory | V | 12 CFR 1003.4(a)(30)(i); 12 CFR 1003.4(a)(30)(ii); 12 CFR 1003.4(a)(30) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-31` | regulatory | V | 12 CFR 1003.4(a)(31); 12 CFR 1003.2(n) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-32` | regulatory | V | 12 CFR 1003.4(a)(32) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-33` | regulatory | V | Supplement I to 12 CFR part 1003, comment 4(a)(33)(ii)-2; 12 CFR 1003.4(a)(33)(i); 12 CFR 1003.4(a)(33)(ii); 12 CFR 1003.4(a)(33) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-34` | regulatory | V | Supplement I to 12 CFR part 1003, comment 4(a)(34)-2; Supplement I to 12 CFR part 1003, comment 4(a)(34)-4; 12 CFR 1003.4(a)(34) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-35` | regulatory | V | 12 CFR 1003.4(a)(35)(i); 12 CFR 1003.4(a)(35) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-36` | regulatory | V | 12 CFR 1003.4(a)(36) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-37` | regulatory | V | 12 CFR 1003.4(a)(37) | not_satisfied, unable_to_determine |  |
| `HMDA-LAR-38` | regulatory | V | 12 CFR 1003.4(a)(38) | not_satisfied, unable_to_determine |  |

## Higher-priced mortgage loans (Regulation Z) (`hpml`, revision 3)

| Requirement | Basis | Mark | Citations | Tested outcomes | Loan origination IDs |
| --- | --- | --- | --- | --- | --- |
| `HPML-RATE-WINDOW` | institution_policy | S | HPML pack thresholds.yaml, authority_note | unable_to_determine |  |
| `HPML-SCOPE` | regulatory | V | 12 CFR 1026.35(a)(1) | applies, does_not_apply |  |
| `HPML-SPREAD` | regulatory | V | 12 CFR 1026.35(a)(1)(i); 12 CFR 1026.35(a)(1)(ii); 12 CFR 1026.35(a)(1)(iii); 12 CFR 1026.35(a)(2); FHFA announces conforming loan limit values for 2026, one-unit limit; FHFA announces conforming loan limit values for 2026, high-cost areas; FHFA 2027 national limit release | applies, does_not_apply, unable_to_determine |  |
| `HPML-ESCROW` | regulatory | V | 12 CFR 1026.35(b)(1); 12 CFR 1026.35(b)(2)(i); 12 CFR 1026.35(b)(2)(iii); 12 CFR 1026.35(b)(2)(v) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `HPML-APPRAISAL` | regulatory | V | 12 CFR 1026.35(c)(3)(i); 12 CFR 1026.35(c)(2); 12 CFR 1026.35(c)(2)(vii); 12 CFR 1026.35(c)(2)(vii)(C); Supplement I to 12 CFR part 1026, comment 35(c)(2)(ii)-3; 2027 HPML appraisal exemption annual rule; Supplement I to 12 CFR part 1026, comment 35(c)(2)(ii)-4; Supplement I to 12 CFR part 1026, comment 35(c)(2)(iii)-1; 12 CFR 1026.35(c)(2)(viii)(A); 12 CFR 1026.35(c)(2)(viii)(B) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `HPML-APPRAISAL-SECOND` | regulatory | V | 12 CFR 1026.35(c)(4)(i); 12 CFR 1026.35(c)(4)(ii); 12 CFR 1026.35(c)(4)(iv); 12 CFR 1026.35(c)(4)(iii); 12 CFR 1026.35(c)(2); 12 CFR 1026.35(c)(4)(v); 12 CFR 1026.35(c)(4)(vi)(A); 12 CFR 1026.35(c)(4)(vi)(B); 12 CFR 1026.35(c)(4)(vii) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `HPML-APPRAISAL-DISCLOSURE` | regulatory | V | 12 CFR 1026.35(c)(2); 12 CFR 1026.35(c)(5)(i); 12 CFR 1026.35(c)(5)(ii); 12 CFR 1026.2(a)(6); 12 CFR 1026.35(c)(5) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `HPML-APPRAISAL-COPY` | regulatory | V | 12 CFR 1026.35(c)(6)(i); 12 CFR 1026.35(c)(6)(ii); 12 CFR 1026.2(a)(6); Supplement I to 12 CFR part 1026, comment 35(c)(6)(ii)-1; 12 CFR 1026.35(c)(6)(iv); 12 CFR 1026.35(c)(2) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |

## High volatility commercial real estate (12 CFR 628.2) (`hvcre`, revision 3)

| Requirement | Basis | Mark | Citations | Tested outcomes | Loan origination IDs |
| --- | --- | --- | --- | --- | --- |
| `HVCRE-EFFECTIVE` | regulatory | V | 12 CFR 628.2, HVCRE exposure paragraph (3); 89 FR 25117, 25128, preamble on a material change | applies, does_not_apply, unable_to_determine |  |
| `HVCRE-IMPLEMENTATION` | institution_policy | P | FCA examination guidance, questions and answers on risk-weighting HVCRE exposures | applies, does_not_apply, unable_to_determine |  |
| `HVCRE-RECLASSIFIED` | regulatory | V | 12 CFR 628.2, HVCRE exposure paragraph (4); 12 CFR 628.2, HVCRE exposure paragraph (6) | applies, does_not_apply, unable_to_determine |  |
| `HVCRE-RECLASS-CONDITIONS` | regulatory | V | 12 CFR 628.2, HVCRE exposure paragraph (6); 89 FR 25117, 25130, 12 CFR 628.32(j) as adopted | not_satisfied, satisfied, unable_to_determine |  |
| `HVCRE-DEFINITION` | regulatory | V | 12 CFR 628.2, HVCRE exposure paragraph (1) | applies, does_not_apply, unable_to_determine | AR-19 |
| `HVCRE-EXCL-RESIDENTIAL` | regulatory | V | 12 CFR 628.2, HVCRE exposure paragraph (2)(i)(A) | applies, does_not_apply, unable_to_determine |  |
| `HVCRE-EXCL-AGRICULTURAL` | regulatory | V | 12 CFR 628.2, HVCRE exposure paragraph (2)(i)(C); 12 CFR 619.9025, agricultural land; 12 CFR 613.3000(a)(1), bona fide farmer or rancher; 12 CFR 613.3000(a)(4), producer or harvester of aquatic products; 89 FR 25117, 25122, land development and farm property construction | applies, does_not_apply, unable_to_determine |  |
| `HVCRE-EXCL-EXISTING-INCOME` | regulatory | V | 12 CFR 628.2, HVCRE exposure paragraph (2)(ii) | applies, does_not_apply, unable_to_determine |  |
| `HVCRE-EXCL-EXISTING-IMPROVEMENTS` | regulatory | V | 12 CFR 628.2, HVCRE exposure paragraph (2)(iii) | applies, does_not_apply, unable_to_determine |  |
| `HVCRE-EXCL-CAPITAL` | regulatory | V | 12 CFR 628.2, HVCRE exposure paragraph (2)(iv)(A); Appendix A to 12 CFR part 628, Table A and the note on phases; Appendix A to 12 CFR part 628, loans that fund multiple phases; 12 CFR 614.4260(c), appraisals not required; 12 CFR 628.2, HVCRE exposure paragraph (2)(iv)(B); 12 CFR 628.2, HVCRE exposure paragraph (2)(iv)(C); 12 CFR 628.2, HVCRE exposure paragraph (5) | applies, does_not_apply, unable_to_determine |  |
| `HVCRE-EXCL-SMALL-LOAN` | regulatory | V | 12 CFR 628.2, HVCRE exposure paragraph (2)(v) | applies, does_not_apply, unable_to_determine |  |

## Lending and leasing limit of a direct lender association (`llim`, revision 3)

| Requirement | Basis | Mark | Citations | Tested outcomes | Loan origination IDs |
| --- | --- | --- | --- | --- | --- |
| `LLIM-COVERAGE` | regulatory | V | 12 CFR 614.4353; 12 CFR 614.4350(c), making a loan or lease; 12 CFR 614.4350(c), purchased credit; 12 CFR 614.4350(a) | applies, does_not_apply, unable_to_determine | AR-15, DL-34 |
| `LLIM-LIMIT-BASE` | regulatory | V | 12 CFR 614.4351(b) | not_satisfied, satisfied, unable_to_determine |  |
| `LLIM-TOTAL-INCLUSIONS` | regulatory | V | 12 CFR 614.4358(a)(1); 12 CFR 614.4350(c) | not_satisfied, satisfied, unable_to_determine |  |
| `LLIM-PURCHASED-INTERESTS` | regulatory | V | 12 CFR 614.4358(a)(2) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `LLIM-ATTRIBUTION-LIABILITY` | regulatory | V | 12 CFR 614.4359(a)(1)(i) | applies, does_not_apply, unable_to_determine |  |
| `LLIM-ABUNDANCE-OF-CAUTION` | regulatory | V | 12 CFR 614.4359(a)(1)(ii), guarantee exception; 12 CFR 614.4359(a)(1)(ii), loan file documentation | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `LLIM-ATTRIBUTION-INTERDEPENDENCE` | regulatory | V | 12 CFR 614.4359(a)(2)(i), primary source of repayment; 12 CFR 614.4359(a)(2)(i), gross receipts; 12 CFR 614.4359(a)(2)(ii) | applies, does_not_apply, unable_to_determine |  |
| `LLIM-ATTRIBUTION-CONTROL` | regulatory | V | 12 CFR 614.4359(a)(3)(i); 12 CFR 614.4359(a)(3)(ii); 12 CFR 614.4359(a)(3)(ii)(A); 12 CFR 614.4359(a)(3)(ii)(B); 12 CFR 614.4359(a)(3)(ii)(C) | applies, does_not_apply, unable_to_determine |  |
| `LLIM-RELATED-DESIGNATION` | regulatory | V | 12 CFR 614.4359(b); 12 CFR 614.4358(a)(3); 12 CFR 614.4359(a) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `LLIM-EXCLUSION-US-GUARANTY` | regulatory | V | 12 CFR 614.4358(b); 12 CFR 614.4358(b)(1) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `LLIM-EXCLUSION-SYSTEM-GUARANTY` | regulatory | V | 12 CFR 614.4358(b); 12 CFR 614.4358(b)(2) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `LLIM-EXCLUSION-US-OBLIGATIONS` | regulatory | V | 12 CFR 614.4358(b); 12 CFR 614.4358(b)(3) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `LLIM-EXCLUSION-LOAN-SALE` | regulatory | V | 12 CFR 614.4358(b); 12 CFR 614.4358(b)(4)(i); 12 CFR 614.4358(b)(4)(ii) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `LLIM-EXCLUSION-LEASE-SALE` | regulatory | V | 12 CFR 614.4358(b); 12 CFR 614.4358(b)(5)(i)(A); 12 CFR 614.4358(b)(5)(i)(B); 12 CFR 614.4358(b)(5)(ii); 12 CFR 614.4358(b)(5)(iii) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `LLIM-EXCLUSION-POOLER-SALE` | regulatory | V | 12 CFR 614.4358(b); 12 CFR 614.4358(b)(6) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `LLIM-LIMIT` | regulatory | V | 12 CFR 614.4353; 12 CFR 614.4361(a); 12 CFR 614.4360(a); 12 CFR 614.4360(d) | not_satisfied, review_required, satisfied, unable_to_determine | AR-15, DL-34 |
| `LLIM-MERGER-ADVANCE` | regulatory | V | 12 CFR 614.4360(b)(3); 12 CFR 614.4360(b)(3)(i); 12 CFR 614.4360(b)(3)(ii) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `LLIM-TRANSITION-COMMITMENT` | regulatory | V | 12 CFR 614.4361(b); 77 FR 39387 (2012-07-03), notice of the effective date of the final rule 76 FR 29992, DATES; 75 FR 50936 (2010-08-18), proposed rule, lending and leasing limits and risk management, part III.H | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `LLIM-VIOLATION-PLAN` | regulatory | V | 12 CFR 614.4360(c) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |

## Military Lending Act (32 CFR 232) (`mla`, revision 5)

| Requirement | Basis | Mark | Citations | Tested outcomes | Loan origination IDs |
| --- | --- | --- | --- | --- | --- |
| `MLA-COVERAGE-PURPOSE` | regulatory | V | 32 CFR 232.3(f)(1); 32 CFR 232.3(e) | applies, does_not_apply, unable_to_determine |  |
| `MLA-COVERAGE-EXCEPTION` | regulatory | V | 32 CFR 232.3(f)(2)(i); 32 CFR 232.3(f)(2)(ii); 32 CFR 232.3(f)(2)(iii); 32 CFR 232.3(f)(2)(iv); 32 CFR 232.3(k); 32 CFR 232.3(f)(2); 85 FR 11842, answer 2, purchase money only; 85 FR 11842, answer 2, cash-out financing; 81 FR 58840, answer 19 | applies, does_not_apply, unable_to_determine |  |
| `MLA-COVERAGE-BORROWER` | regulatory | V | 32 CFR 232.5(b)(1); 32 CFR 232.3(g)(1); 32 CFR 232.3(g)(2); 32 CFR 232.3(g)(3); 32 CFR 232.2(a)(1); 32 CFR 232.3(f)(2)(v) | applies, does_not_apply, unable_to_determine |  |
| `MLA-STATUS-SAFE-HARBOR` | regulatory | V | 32 CFR 232.5(b)(2)(i)(A); 32 CFR 232.5(b)(2)(ii); 32 CFR 232.5(b)(3); 32 CFR 232.5(b)(3)(i) and (ii); 32 CFR 232.5(b)(3)(iii); 82 FR 58739, answer 20; 81 FR 58840, answer 10 | does_not_apply, review_required, satisfied, unable_to_determine |  |
| `MLA-STATUS-NO-LOOKBACK` | regulatory | V | 32 CFR 232.5(b)(2)(i)(B); 81 FR 58840, answer 10 | not_satisfied, satisfied, unable_to_determine |  |
| `MLA-RATE-CAP` | regulatory | V | 32 CFR 232.4(b); 10 U.S.C. 987(b) | not_satisfied, satisfied, unable_to_determine |  |
| `MLA-MAPR-CHARGES` | regulatory | V | 32 CFR 232.4(c)(1)(i); 32 CFR 232.4(c)(1)(ii); 32 CFR 232.4(c)(1)(iii); 32 CFR 232.4(c)(1)(iii)(C); 32 CFR 232.4(c)(1)(iv); 32 CFR 232.4(d)(1) | not_satisfied, review_required, satisfied, unable_to_determine |  |
| `MLA-CHARGES-AGREED` | regulatory | V | 32 CFR 232.4(a); 10 U.S.C. 987(a); 10 U.S.C. 987(i)(3) | not_satisfied, satisfied, unable_to_determine |  |
| `MLA-DISCLOSURE-MAPR-STATEMENT` | regulatory | V | 32 CFR 232.6(a)(1); 32 CFR 232.6(c)(1); 32 CFR 232.6(b)(2); 32 CFR 232.6(e) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `MLA-DISCLOSURE-PAYMENT-OBLIGATION` | regulatory | V | 32 CFR 232.6(a)(3); 32 CFR 232.6(e) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `MLA-DISCLOSURE-TIMING` | regulatory | V | 32 CFR 232.6(a); 32 CFR 232.6(d)(2)(i); 81 FR 58840, answer 13; 81 FR 58840, answer 14; 32 CFR 232.6(e) | does_not_apply, not_satisfied, review_required, satisfied, unable_to_determine |  |
| `MLA-DISCLOSURE-WRITTEN` | regulatory | V | 32 CFR 232.6(d)(1); 32 CFR 232.6(e) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `MLA-DISCLOSURE-ORAL` | regulatory | V | 32 CFR 232.6(d)(2)(i); 32 CFR 232.6(d)(2)(ii); 10 U.S.C. 987(c)(1); 32 CFR 232.6(e) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `MLA-DISCLOSURE-TOLL-FREE-NUMBER` | regulatory | V | 32 CFR 232.6(d)(2)(iii); 81 FR 58840, answer 13; 32 CFR 232.6(e) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `MLA-DISCLOSURE-REGULATION-Z` | regulatory | V | 32 CFR 232.6(a)(2); 32 CFR 232.6(a); 81 FR 58840, answer 14; 32 CFR 232.6(e) | does_not_apply, not_satisfied, review_required, satisfied, unable_to_determine |  |
| `MLA-PROHIBIT-ROLLOVER` | regulatory | V | 32 CFR 232.8(a); 10 U.S.C. 987(i)(5)(A)(ii); 10 U.S.C. 987(h)(2)(D) | does_not_apply, not_satisfied, unable_to_determine |  |
| `MLA-PROHIBIT-WAIVER` | regulatory | V | 32 CFR 232.8(b); 81 FR 58840, answer 15 | not_satisfied, satisfied, unable_to_determine |  |
| `MLA-PROHIBIT-ARBITRATION` | regulatory | V | 32 CFR 232.8(c); 10 U.S.C. 987(e)(3); 10 U.S.C. 987(f)(4); 81 FR 58840, answer 15 | not_satisfied, satisfied, unable_to_determine |  |
| `MLA-PROHIBIT-NOTICE-PROVISIONS` | regulatory | V | 32 CFR 232.8(c); 32 CFR 232.8(d); 10 U.S.C. 987(e)(3); 81 FR 58840, answer 15 | not_satisfied, review_required, satisfied, unable_to_determine |  |
| `MLA-PROHIBIT-ACCOUNT-ACCESS` | regulatory | V | 32 CFR 232.8(e); 32 CFR 232.8(e)(1) to (3); 81 FR 58840, answer 16, payment that the borrower authorizes; 81 FR 58840, answer 16, remotely created check and post-dated check; 82 FR 58739, answer 17; 82 FR 58739, answer 18 | not_satisfied, review_required, satisfied, unable_to_determine |  |
| `MLA-PROHIBIT-VEHICLE-TITLE` | regulatory | V | 32 CFR 232.8(f); 81 FR 58840, answer 19 | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `MLA-PROHIBIT-ALLOTMENT` | regulatory | V | 32 CFR 232.8(g) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `MLA-PROHIBIT-PREPAYMENT` | regulatory | V | 32 CFR 232.8(h); 81 FR 58840, answer 15 | not_satisfied, satisfied, unable_to_determine |  |

## Real Estate Settlement Procedures Act (Regulation X), origination (`respa`, revision 6)

| Requirement | Basis | Mark | Citations | Tested outcomes | Loan origination IDs |
| --- | --- | --- | --- | --- | --- |
| `RESPA-COVERAGE-SECURITY` | regulatory | V | 12 CFR 1024.2(b) (Federally related mortgage loan)(1)(i); 12 CFR 1024.2(b) (Federally related mortgage loan)(1)(i)(A); 12 CFR 1024.2(b) (Federally related mortgage loan)(1)(i)(B); 12 CFR 1024.2(b) (Federally related mortgage loan)(2) | applies, does_not_apply, unable_to_determine |  |
| `RESPA-COVERAGE-LENDER` | regulatory | V | 12 CFR 1024.2(b)(1)(ii)(A); 12 CFR 1024.2(b)(1)(ii)(B); 12 CFR 1024.2(b)(1)(ii)(C); 12 CFR 1024.2(b)(1)(ii)(D); 12 CFR 1024.2(b)(1)(ii)(E); 12 CFR 1024.2(b)(1)(ii)(F) | applies, does_not_apply, unable_to_determine |  |
| `RESPA-COVERAGE-STATE` | regulatory | V | 12 CFR 1024.2(b) (Federally related mortgage loan)(3); 12 CFR 1024.2(b) (State) | applies, does_not_apply, unable_to_determine |  |
| `RESPA-EXEMPT-BUSINESS-PURPOSE` | regulatory | V | 12 CFR 1024.5(b)(2); 12 CFR 1024.5(a); 12 CFR 1026.3(a)(1) | applies, does_not_apply, unable_to_determine |  |
| `RESPA-EXEMPT-TEMPORARY-FINANCING` | regulatory | V | 12 CFR 1024.5(b)(3), construction loan used as permanent financing; 12 CFR 1024.5(b)(3), commitment for permanent financing; 12 CFR 1024.5(b)(3), term of two years or more; 12 CFR 1024.5(b)(3), security interest | applies, does_not_apply, unable_to_determine |  |
| `RESPA-EXEMPT-VACANT-LAND` | regulatory | V | 12 CFR 1024.5(b)(4), two years; 12 CFR 1024.5(b)(4), lien on that property | applies, does_not_apply, unable_to_determine |  |
| `RESPA-EXEMPT-TRANSACTION` | regulatory | V | 12 CFR 1024.5(b)(5); 12 CFR 1024.5(b)(6); 12 CFR 1024.5(b)(7), secondary market transfer; 12 CFR 1024.5(b)(7), table funding; 12 CFR 1024.5(b)(7), dealer loan; 12 CFR 1024.2(b) (Refinancing); 12 CFR 1026.20(a); 59 FR 6506 (1994-02-10), final rule, Regulation X, refinancings and subordinate liens, preamble, 2. Refinancing Transactions | applies, does_not_apply, unable_to_determine |  |
| `RESPA-REFERRAL-FEE` | regulatory | V | 12 CFR 1024.14(b); 12 CFR 1024.14(g)(1); 12 CFR 1024.14(g)(1)(i); 12 CFR 1024.14(g)(1)(ii); 12 CFR 1024.14(g)(1)(iii); 12 CFR 1024.14(g)(1)(iv); 12 CFR 1024.14(g)(1)(v); 12 CFR 1024.14(g)(1)(vi); 12 CFR 1024.14(g)(1)(vii); 12 CFR 1024.14(e); 12 CFR 1024.14(g)(2) | not_satisfied, review_required, satisfied, unable_to_determine |  |
| `RESPA-UNEARNED-FEE` | regulatory | V | 12 CFR 1024.14(c), split of a charge; 12 CFR 1024.14(c), unearned fee; 12 CFR 1024.14(g)(3) | not_satisfied, satisfied, unable_to_determine |  |
| `RESPA-AFBA-DISCLOSURE` | regulatory | V | 12 CFR 1024.15(b), first sentence; 12 U.S.C. 2607(c)(4), so long as; 12 CFR 1024.15(b)(1), written disclosure; 12 CFR 1024.15(b)(1), separate piece of paper; 12 CFR 1024.3; 12 CFR 1024.15(b)(1)(iii) | does_not_apply, not_satisfied, review_required, satisfied, unable_to_determine |  |
| `RESPA-AFBA-DISCLOSURE-CONTENT` | regulatory | V | 12 CFR 1024.15(b), first sentence; 12 CFR 1024.15(b)(1); 12 CFR 1024.15(b)(1)(iii) | does_not_apply, not_satisfied, review_required, satisfied, unable_to_determine |  |
| `RESPA-AFBA-DISCLOSURE-TIMING` | regulatory | V | 12 CFR 1024.15(b), first sentence; 12 CFR 1024.15(b)(1); 12 CFR 1024.15(b)(1)(i); 12 CFR 1024.15(b)(1)(ii); 12 CFR 1024.15(b)(1)(iii); 12 CFR 1024.15(b), inconsistency with the statute; 12 U.S.C. 2607(c)(4)(A)(ii), three business days; 12 U.S.C. 2607(c)(4)(A)(ii), abbreviated verbal disclosure; 12 U.S.C. 2607(c)(4)(A)(iii); 12 U.S.C. 2604(c); 12 CFR 1024.5(d); 78 FR 79730 (2013-12-31), final rule, integrated mortgage disclosures, comment 29(a)-4.ii of Regulation Z | does_not_apply, not_satisfied, review_required, satisfied, unable_to_determine |  |
| `RESPA-AFBA-REQUIRED-USE` | regulatory | V | 12 CFR 1024.15(b), first sentence; 12 CFR 1024.15(b)(2); 12 CFR 1024.2(b) (Required use) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `RESPA-AFBA-RETURN` | regulatory | V | 12 CFR 1024.15(b), first sentence; 12 CFR 1024.15(b)(3); 12 CFR 1024.15(b)(3)(ii)(B); 12 CFR 1024.15(b)(3)(i)(B); 12 CFR 1024.15(b)(3)(ii)(A); 12 CFR 1024.15(b)(3)(ii)(C); 12 CFR 1024.15(b)(3)(iv) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `RESPA-RECORD-RETENTION` | regulatory | V | 12 CFR 1024.14(h); 12 CFR 1024.15(d) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `RESPA-ESCROW-ANALYSIS` | regulatory | V | 12 CFR 1024.17(c)(2); 12 CFR 1024.17(c)(4) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `RESPA-ESCROW-CUSHION` | regulatory | V | 12 CFR 1024.17(c)(5), cushion limit; 12 CFR 1024.17(c)(5), annual disbursements; 12 CFR 1024.17(c)(8); 12 CFR 1024.17(d)(2)(ii); 12 CFR 1024.17(f)(2)(iii) | does_not_apply, not_satisfied, review_required, satisfied, unable_to_determine |  |
| `RESPA-ESCROW-SETTLEMENT-DEPOSIT` | regulatory | V | 12 CFR 1024.17(c)(1)(i), initial deposit; 12 CFR 1024.17(c)(1)(i), cushion; 12 CFR 1024.17(c)(1)(i), annual payments; 12 CFR 1024.17(f)(2)(iii) | does_not_apply, not_satisfied, review_required, satisfied, unable_to_determine |  |
| `RESPA-ESCROW-MONTHLY-PAYMENT` | regulatory | V | 12 CFR 1024.17(c)(1)(ii), monthly sum; 12 CFR 1024.17(c)(1)(ii), annual escrow payments; 12 CFR 1024.17(c)(1)(ii), cushion; 12 CFR 1024.17(c)(1)(ii), annual payments; 12 CFR 1024.17(a); 12 CFR 1024.17(f)(2)(iii) | does_not_apply, not_satisfied, review_required, satisfied, unable_to_determine |  |
| `RESPA-ESCROW-PREACCRUAL` | regulatory | V | 12 CFR 1024.17(c)(6); 12 CFR 1024.17(b) (Pre-accrual) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `RESPA-ESCROW-STATEMENT-TIMING` | regulatory | V | 12 CFR 1024.17(b) (Delivery); 12 CFR 1024.17(b) (Submission); 12 CFR 1024.17(g)(1); 12 CFR 1024.17(c)(2); 12 CFR 1024.17(g)(2); 12 U.S.C. 2609(c)(1)(A); 12 U.S.C. 2609(c)(1)(B) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `RESPA-ESCROW-STATEMENT-CONTENT` | regulatory | V | 12 CFR 1024.17(g)(1)(i), payment and charges; 12 CFR 1024.17(g)(1)(i), cushion and trial balance; 12 CFR 1024.17(l); 12 CFR 1024.17(g)(1)(ii); 12 CFR 1024.17(h)(3), several payments; 12 CFR 1024.17(h)(3), several payees | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `RESPA-ESCROW-DISBURSEMENT-BASIS` | regulatory | V | 12 CFR 1024.17(k)(4) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `RESPA-COUNSELING-LIST-TIMING` | regulatory | V | 12 CFR 1024.20(a)(1); 12 CFR 1024.20(a)(5); 12 CFR 1024.20(b); 12 CFR 1026.40(b), time of application; 12 CFR 1026.40(b), three business days; 12 CFR 1026.2(a)(6); 12 CFR 1024.20(a)(6); 12 CFR 1024.2(b) (Federally related mortgage loan)(1)(ii)(F); 12 CFR 1024.20(c)(1); 12 CFR 1024.20(c)(2); 12 CFR 1024.20(a)(3); 12 CFR 1024.2(b) (Business day); 12 CFR 1024.2(b) (Application) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `RESPA-COUNSELING-LIST-SOURCE` | regulatory | V | 12 CFR 1024.20(a)(1); 12 CFR 1024.20(a)(1)(i); 12 CFR 1024.20(a)(1)(ii) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `RESPA-COUNSELING-LIST-FORM` | regulatory | V | 12 CFR 1024.20(a)(1); 12 CFR 1024.20(a)(4) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |

## Loans and chartered territory (`terr`, revision 4)

| Requirement | Basis | Mark | Citations | Tested outcomes | Loan origination IDs |
| --- | --- | --- | --- | --- | --- |
| `TERR-COVERAGE` | regulatory | V | 12 CFR 614.4070; 12 CFR 614.4070(a); 12 CFR 616.6200 | applies, does_not_apply, unable_to_determine | AR-12, DL-33 |
| `TERR-WITHIN-TERRITORY` | regulatory | V | 12 CFR 614.4070(a) | applies, does_not_apply, unable_to_determine |  |
| `TERR-PARTIAL-NOTICE` | regulatory | V | 12 CFR 614.4070(b) | does_not_apply, not_satisfied, satisfied, unable_to_determine | N-11 |
| `TERR-PARTIAL-CONCURRENCE` | regulatory | V | 12 CFR 614.4070(b) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `TERR-OUTSIDE-CONCURRENCE` | regulatory | V | 12 CFR 614.4070(c)(1) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `TERR-OUTSIDE-POLICY` | regulatory | V | 12 CFR 614.4070(c) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `TERR-OUTSIDE-VOLUME-SHIFT` | regulatory | V | 12 CFR 614.4070(c) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `TERR-OUTSIDE-DESIGNATION` | regulatory | V | 12 CFR 614.4070(c)(2) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `TERR-OUTSIDE-MONITORING` | regulatory | V | 12 CFR 614.4070(c)(2) | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |

## Coverage and timing of the integrated disclosures (12 CFR 1026.19(e) and (f)) (`trid`, revision 4)

| Requirement | Basis | Mark | Citations | Tested outcomes | Loan origination IDs |
| --- | --- | --- | --- | --- | --- |
| `TRID-APPLICATION-WINDOW` | regulatory | V | Supplement I to 12 CFR part 1026, comment 1(d)(5)-1.i; Supplement I to 12 CFR part 1026, comment 1(d)(5)-2.i | unable_to_determine |  |
| `TRID-CREDITOR-OPEN-DAYS` | institution_policy | S | TRID pack thresholds.yaml, authority_note | applies, does_not_apply |  |
| `TRID-HOLIDAY-CALENDAR` | institution_policy | S | TRID pack calendar.yaml, authority_note | applies |  |
| `TRID-SCOPE` | regulatory | V | 12 CFR 1026.3(a)(1); 12 CFR 1026.3(a)(2); 12 CFR 1026.3(h); 12 CFR 1026.2(a)(11); Supplement I to 12 CFR part 1026, comment 2(a)(11)-3; 12 CFR 1026.19(e)(1)(i); 12 CFR 1026.19(f)(1)(i); 12 CFR 1026.2(a)(12) | applies, does_not_apply, unable_to_determine |  |
| `TRID-LE-3DAY` | regulatory | V | Supplement I to 12 CFR part 1026, comment 2(a)(6)-1; Supplement I to 12 CFR part 1026, comment 2(a)(6)-2; 12 CFR 1026.19(e)(1)(iii)(A); 12 CFR 1026.2(a)(3)(ii); 12 CFR 1026.2(a)(6) | not_satisfied, satisfied, unable_to_determine |  |
| `TRID-LE-7DAY` | regulatory | V | 12 CFR 1026.19(e)(1)(iii)(B); 12 CFR 1026.19(e)(1)(iii)(C); 12 CFR 1026.19(e)(1)(iv); 12 CFR 1026.19(e)(1)(v); 12 CFR 1026.2(a)(6); Supplement I to 12 CFR part 1026, comment 19(e)(1)(iv)-2; Supplement I to 12 CFR part 1026, comment 19(f)(1)(ii)-2; Supplement I to 12 CFR part 1026, comment 19(f)(1)(iii)-1; Supplement I to 12 CFR part 1026, comment 19(f)(1)(iii)-2 | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `TRID-CD-3DAY` | regulatory | V | 12 CFR 1026.19(f)(1)(ii)(A); 12 CFR 1026.19(f)(1)(ii)(B); 12 CFR 1026.19(f)(1)(iii); 12 CFR 1026.19(f)(1)(iv); 12 CFR 1026.2(a)(6); Supplement I to 12 CFR part 1026, comment 19(e)(1)(iv)-2; Supplement I to 12 CFR part 1026, comment 19(f)(1)(ii)-2; Supplement I to 12 CFR part 1026, comment 19(f)(1)(iii)-1; Supplement I to 12 CFR part 1026, comment 19(f)(1)(iii)-2 | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `TRID-CD-REVISED-3DAY` | regulatory | V | 12 CFR 1026.19(f)(2)(ii); 12 CFR 1026.19(f)(2)(ii)(A); 12 CFR 1026.19(f)(2)(ii)(B); 12 CFR 1026.19(f)(2)(ii)(C); 12 CFR 1026.19(f)(1)(iv); 12 CFR 1026.19(f)(1)(ii)(A); 12 CFR 1026.19(f)(1)(iii); 12 CFR 1026.2(a)(6); Supplement I to 12 CFR part 1026, comment 19(e)(1)(iv)-2; Supplement I to 12 CFR part 1026, comment 19(f)(1)(ii)-2; Supplement I to 12 CFR part 1026, comment 19(f)(1)(iii)-1; Supplement I to 12 CFR part 1026, comment 19(f)(1)(iii)-2 | does_not_apply, not_satisfied, satisfied, unable_to_determine |  |
| `TRID-CD-CORRECTED` | regulatory | V | 12 CFR 1026.19(f)(2)(i); 12 CFR 1026.19(f)(1)(iii); 12 CFR 1026.2(a)(6); Supplement I to 12 CFR part 1026, comment 19(e)(1)(iv)-2; Supplement I to 12 CFR part 1026, comment 19(f)(1)(ii)-2; Supplement I to 12 CFR part 1026, comment 19(f)(1)(iii)-1; Supplement I to 12 CFR part 1026, comment 19(f)(1)(iii)-2 | not_satisfied, satisfied |  |
| `TRID-TOLERANCE` | regulatory | V | 12 CFR 1026.19(e)(3)(i); 12 CFR 1026.19(e)(3)(ii)(A); 12 CFR 1026.19(e)(3)(ii)(B); 12 CFR 1026.19(e)(3)(ii)(C); 12 CFR 1026.19(e)(3)(iii); Supplement I to 12 CFR part 1026, comment 19(e)(3)(i)-5; Supplement I to 12 CFR part 1026, comment 19(e)(3)(i)-6; Supplement I to 12 CFR part 1026, comment 19(e)(3)(ii)-5; Supplement I to 12 CFR part 1026, comment 19(e)(3)(iii)-1; Supplement I to 12 CFR part 1026, comment 19(e)(3)(iii)-4; 12 CFR 1026.19(e)(3)(iv); 12 CFR 1026.19(e)(3)(iv)(A); Supplement I to 12 CFR part 1026, comment 19(e)(3)(iv)-3; Supplement I to 12 CFR part 1026, comment 19(e)(3)(iv)-1; Supplement I to 12 CFR part 1026, comment 19(e)(3)(iv)(D)-1; 82 FR 37656 (2017-08-11), final rule, amendments to the integrated mortgage disclosures, at 37682; 12 CFR 1026.19(e)(4)(i); 12 CFR 1026.19(e)(4)(ii); 12 CFR 1026.19(f)(2)(v); 12 CFR 1026.19(e)(3)(ii) | not_satisfied, satisfied, unable_to_determine |  |

## Voluntary monitoring information (Regulation B) (`vmi`, revision 5)

| Requirement | Basis | Mark | Citations | Tested outcomes | Loan origination IDs |
| --- | --- | --- | --- | --- | --- |
| `VMI-COVERAGE` | regulatory | V | 12 CFR 1002.13(a)(1); 12 CFR 1002.13(a)(2), dwelling; 12 CFR 1002.13(a)(2), included units; Supplement I to 12 CFR part 1002, comment 13(a)-1; Supplement I to 12 CFR part 1002, comment 13(a)-3; Supplement I to 12 CFR part 1002, comment 13(a)-5 | applies, does_not_apply, unable_to_determine | MI-1 |
| `VMI-REQUEST` | regulatory | V | 12 CFR 1002.13(a)(1) | unable_to_determine |  |
| `VMI-REQUEST-*` | regulatory | V | 12 CFR 1002.13(a)(1); Supplement I to 12 CFR part 1002, comment 13(b)-3.ii; Supplement I to 12 CFR part 1002, comment 13(b)-4.ii; 12 CFR 1002.13(a)(1)(i) to (iv); 12 CFR 1002.13(b) | not_satisfied, satisfied, unable_to_determine |  |
| `VMI-OBSERVATION-*` | regulatory | V | 12 CFR 1002.13(b); Supplement I to 12 CFR part 1002, comment 13(b)-4.i | not_satisfied, review_required, satisfied, unable_to_determine |  |
| `VMI-MARITAL-TERMS` | regulatory | V | 12 CFR 1002.13(a)(1)(iii); 12 CFR 1002.5(d)(1), terms; 12 CFR 1002.5(d)(1), unmarried; 12 CFR 1002.2(u) | not_satisfied, satisfied, unable_to_determine |  |
| `VMI-DISCLOSURE` | regulatory | V | 12 CFR 1002.13(c) | not_satisfied, satisfied, unable_to_determine |  |
| `VMI-SUBSTITUTE` | regulatory | V | 12 CFR 1002.13(d) | review_required |  |
| `VMI-REQUEST-EXCEPTION` | regulatory | V | Supplement I to 12 CFR part 1002, comment 13(a)-6; Supplement I to 12 CFR part 1002, comment 13(b)-5 | review_required |  |
| `VMI-WRITTEN-APPLICATION` | regulatory | V | 12 CFR 1002.4(c); Supplement I to 12 CFR part 1002, comment 13(b)-2 | not_satisfied, satisfied, unable_to_determine |  |
| `VMI-CO-APPLICANT` | regulatory | V | 12 CFR 1002.13(b); 12 CFR 1002.13(a)(1) | unable_to_determine |  |
| `VMI-PERMITTED` | regulatory | V | 12 CFR 1002.5(a)(2) | applies |  |
| `VMI-PROHIBITED` | regulatory | V | 12 CFR 1002.5(d)(1) | not_satisfied, unable_to_determine |  |
| `VMI-INQUIRY-LIMIT` | regulatory | V | 12 CFR 1002.5(b); 12 CFR 1002.5(a)(2); 12 CFR 1002.5(b)(1); 12 CFR 1002.5(a)(3); 12 CFR 1002.5(a)(4); 12 CFR 1002.15(b)(1); 12 CFR 1002.5(a)(1) | not_satisfied, review_required, unable_to_determine |  |
| `VMI-SELF-TEST-DISCLOSURE` | regulatory | V | 12 CFR 1002.5(b)(1) | not_satisfied, satisfied, unable_to_determine |  |
| `VMI-USE` | institution_policy | S | VMI pack policy: non-use of monitoring information | not_satisfied, satisfied, unable_to_determine | MI-2 |
| `VMI-FIREWALL` | institution_policy | S | VMI pack policy: firewall for monitoring information | not_satisfied, satisfied, unable_to_determine | MI-2 |

## Young, beginning and small farmers and ranchers (12 CFR 614.4165) (`ybs`, revision 3)

| Requirement | Basis | Mark | Citations | Tested outcomes | Loan origination IDs |
| --- | --- | --- | --- | --- | --- |
| `YBS-PERSON-*-PRODUCER` | regulatory | V | 12 CFR 614.4165(b)(1)(i); 12 CFR 614.4165(d); 12 CFR 613.3000(a)(1); 12 CFR 613.3000(a)(4) | not_eligible, unable_to_determine |  |
| `YBS-PERSON-YOUNG-DOB` | institution_policy | P | FCA Bookletter BL-040 (revised 2023-12-29), young age limit, record ybs-fca-2024 | unable_to_determine |  |
| `YBS-PERSON-YOUNG-AGE` | institution_policy | P | FCA Bookletter BL-040 (revised 2023-12-29), young age limit, record ybs-fca-2024 | eligible, not_eligible | AR-14 |
| `YBS-PERSON-BEGINNING-EXPERIENCE` | institution_policy | P | FCA Bookletter BL-040 (revised 2023-12-29), beginning years limit, record ybs-fca-2024; FCA YBS FAQ, question 6 | eligible, not_eligible, review_required, unable_to_determine | AR-14 |
| `YBS-PERSON-SMALL-INCOME` | institution_policy | P | FCA Bookletter BL-040 (revised 2023-12-29), small farmer income limit, record ybs-fca-2024; FCA YBS FAQ, question 8 | eligible, not_eligible, unable_to_determine | AR-14 |
| `YBS-ENTITY-*-CLOSELY-HELD` | institution_policy | P | FCA YBS FAQ, question 4, entity not closely held; FCA YBS FAQ, question 4, criteria in policies and procedures; YBS pilot attribution policy v0.1, closely held entities | not_eligible, unable_to_determine |  |
| `YBS-ENTITY-*-CONFLICT` | institution_policy | S | YBS pilot attribution policy v0.1, conflicts | review_required |  |
| `YBS-ENTITY-*-TRUST` | institution_policy | S | YBS pilot attribution policy v0.1, trusts | review_required |  |
| `YBS-ENTITY-*-SUCCESSION` | institution_policy | S | YBS pilot attribution policy v0.1, successors | review_required |  |
| `YBS-ENTITY-*-ATTRIBUTION` | institution_policy | P | FCA YBS FAQ, question 4, owner with a material ownership interest; FCA YBS FAQ, question 4, entity alone on the note; YBS pilot attribution policy v0.1, required roles and category rule; YBS pilot attribution policy v0.1, entity income; YBS pilot attribution policy v0.1, documentation | eligible, not_eligible, review_required, unable_to_determine |  |
| `YBS-CASE-*-OBLIGORS` | institution_policy | P | FCA YBS FAQ, question 1; FCA YBS FAQ, question 3; FCA YBS FAQ, question 7; YBS pilot attribution policy v0.1, primary obligors | eligible, not_eligible, review_required, unable_to_determine |  |
