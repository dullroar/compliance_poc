---
gist: "Read me when: you change the MLA evaluator, its tests, its response templates or its prompt."
regime: mla
prefix: MLA
title: Military Lending Act (32 CFR 232)
revision: 5
---

# Military Lending Act (32 CFR 232) - regime specification

## Scope

The local `compliance_mcp.mla.current` checks use verified, dated release rows and the pinned 32 CFR part 232 sources. `review_status` requires a matching person, permitted documented source and timely retained record; a covered result does not invoke the non-covered safe harbor. The D24 policy is separate and does not rely on the institution's simulator. `review_mapr` compares a separately verified, version-matched calculation with the cap using decimal arithmetic; it does not calculate MAPR from an APR or a fee list. Required finance, credit insurance, debt-cancellation, debt-suspension and credit-related ancillary charges cannot be silently excluded. An unsupported fee exemption requires review. `review_purchase_exception` tests a reconciled acquisition-only record separately from covered status and fee treatment. A personal-property purchase plus cash out is not the acquisition exception under the restored 2016 interpretation. Ancillary financing and the withdrawn vehicle interpretation remain under review. These checks do not by themselves decide complete MLA compliance. Foundation snapshot rows retain precedence on their dated windows. The continuity overlay selects the standing MAPR, safe-harbor and compliance-date provisions together for supported 2027 events. Missing person, fee and transaction evidence remains a hold. For the supported same-lender violation outcome, the local rollover review requires person-matched current and original covered-status evidence, covered-credit evidence and an asserted same-lender refinance fact. A payday-type creditor violation is distinct from the broader statutory rollover issue, which remains in review. The local preemption review preserves state-law evidence gaps and greater state protection. The pinned preemption sources are 32 CFR 232.7 and 10 U.S.C. 987(d). Historical standalone behavior is unchanged.

The evaluator reviews one loan file at origination. It decides:

- whether the regime applies to the loan: the purpose of the credit, the exceptions and the status of the borrower;
- whether the lender can rely on its check of the status of the borrower, and did not look back at that status;
- whether the cost of the credit met the limit, counted the listed charges and was agreed;
- whether the covered borrower got the required information, in time and in the required manner;
- whether the credit has a term or a method that the regulation prohibits.

The facts come from the case. The evaluator does not read documents and does not query a database. A fact that is not recorded is never compliance.

The pinned sources are 32 CFR 232.1 to 232.8 and 10 U.S.C. 987 in `compliance_mcp/mla/pack/sources/`. The pack has no institution policy file, so this specification has no institution policy requirement.

Three more pinned sources are official interpretations of the Department of Defense. They are not regulation text: 81 FR 58840, 82 FR 58739 and 85 FR 11842. An authority cites one by its answer, for example "81 FR 58840, answer 19". Answer 2 of 82 FR 58739 is withdrawn, and this specification does not quote it.

The pack values (36 percent, four installments, 30 days and 60 days) start on 2016-10-03. This is the compliance date of 32 CFR 232.13(a), which the pack pins: a creditor must comply "with respect to a consumer credit transaction or account for consumer credit consummated or established on or after October 3, 2016". The obligation date selects the values. The review date does not select them. When the case has no obligation date, the application date selects them, and then the review date. A date before 2016-10-03 has no pack values, and the rules that need them are `unable_to_determine`. 32 CFR 232.13(c)(1) exempts a credit card account until October 3, 2017, and the Secretary can extend the date by order, to October 3, 2018 at most. The evaluator does not test this exemption. The issue file records it.

The loan origination specification reserves AR-21 for this regime. It is not a source.

Terms:

- The **lender** is the creditor of 32 CFR 232.3(i): a person engaged in the business of extending consumer credit, or an assignee of such a person. This specification uses "lender" for it. A reference to "creditor" in a quote has the same meaning, except in 232.8(a), (f) and (g), where the text gives its own meaning.
- The **obligation date** is the date on which the borrower becomes obligated on the transaction or establishes the account. This specification never uses "closing" for this event.
- The **database** is the database that the Department of Defense maintains for the status of a consumer (32 CFR 232.5(b)(2)(i)(A)). This specification uses "the database" for it.
- Each duty of 32 CFR 232.6 and 232.8 runs to the **covered borrower**. This specification uses "covered borrower" in each such duty. It uses "borrower" for the consumer before the coverage is decided.
- A **payday-type lender** is the person of 32 CFR 232.8(a): a person engaged in the business of extending consumer credit subject to applicable law to engage in deferred presentment transactions or similar payday loan transactions, and not chartered or licensed as a bank, savings association or credit union.
- **MAPR** is the military annual percentage rate. The case gives its value. The evaluator does not calculate it.
- A **safe harbor method** is a check of the database or of an indicator in a report of a nationwide consumer reporting agency.

Order of the rules:

- The three coverage rules are MLA-COVERAGE-PURPOSE, MLA-COVERAGE-EXCEPTION and MLA-COVERAGE-BORROWER.
- The evaluator always gives MLA-COVERAGE-PURPOSE.
- When MLA-COVERAGE-PURPOSE is `does_not_apply`, the evaluator gives no other rule.
- When MLA-COVERAGE-EXCEPTION is `does_not_apply`, the evaluator gives no other rule.
- The two status rules do not run for a credit that a coverage rule removes. 32 CFR 232.3(g)(1) defines a covered borrower only for a consumer credit transaction, so only a consumer credit transaction can have a covered borrower.
- In all other cases the evaluator gives MLA-COVERAGE-BORROWER, MLA-STATUS-SAFE-HARBOR and MLA-STATUS-NO-LOOKBACK.
- When MLA-COVERAGE-BORROWER is `does_not_apply`, the evaluator gives no rule about cost, information or terms.
- When MLA-COVERAGE-BORROWER is `applies` or `unable_to_determine`, the evaluator gives all those rules.
- When the loan has more than one borrower, one covered borrower is enough for `applies`.
- The two status rules run also for a borrower who is not covered. A `not_satisfied` status rule then gives the compliance result `Non-Compliant`, not `Not Applicable`. 32 CFR 232.2(a)(1) can be read the other way. The specification applies the ban of 232.5(b)(2)(i)(B) as written, because it names any consumer who entered into a credit transaction.

## Results

The evaluator maps the rule outcomes to the classification, the compliance result and the status as follows.

- With the classification `Unable To Determine`, a cost, information or term rule that is `not_satisfied` gives the result `Potential Issue`, not `Non-Compliant`. The status stays `Unable To Determine`. 32 CFR 232.2(a)(1) applies the part only to a covered borrower, and the evaluator cannot say that the borrower is covered.
- With the classification `Covered`, a `not_satisfied` rule gives `Non-Compliant`.
- A `not_satisfied` status rule gives `Non-Compliant` for each classification of a credit that has a status rule. See "Order of the rules".
- A status rule with `unable_to_determine` gives the result `Potential Issue` and the status `Unable To Determine`. This is also true when the classification is `Not Covered`. The result is not `Not Applicable` and the status is not `Determined`.
- Absence of a fact is never compliance.

Suite convention S-1 applies. MLA-COVERAGE-BORROWER is the coverage rule: it decides whether the regime covers the transaction. A recorded failure is a violation only when the record shows that the duty exists. When a cost, information or term rule is `not_satisfied` and MLA-COVERAGE-BORROWER or the fact that decides the coverage is `unable_to_determine`, the compliance result is `Potential Issue` and the status is `Unable To Determine`, not `Non-Compliant`. The first item of this list states this mapping. A `not_satisfied` status rule keeps the result `Non-Compliant`, by the owner direction of 2026-12-10 (see "Order of the rules").

Suite convention S-3 does not apply. Each requirement has the mark V and the basis `regulatory`. No requirement has the mark P or S.

The suite owner has not decided the shared convention that gives `Non-Compliant` for a `not_satisfied` rule when the coverage is not determined. This regime applies the mapping above. The issue file records the question.

## Out of scope

- The Servicemembers Civil Relief Act.
- A real query of the database. The case gives the result.
- The calculation of the MAPR and of the annual percentage rate. The case gives the values.
- The content of each disclosure under Regulation Z. MLA-DISCLOSURE-REGULATION-Z reads only whether the lender gave them and when. No other regime tests them for a loan that this regime covers: the `trid` regime reviews only mortgage transactions under 12 CFR 1026.19(e) and (f), and a loan secured by a dwelling is never consumer credit here (32 CFR 232.3(f)(2)(i)).
- The billing cycles of open-end credit that the case does not record. MLA-RATE-CAP tests each cycle that the case records.
- Funds pricing, loan servicing and the general ledger.
- 32 CFR 232.9 to 232.13: penalties and remedies, administrative enforcement, the Servicemembers Civil Relief Act protections that are unaffected, effective dates and compliance dates. The pack pins only 232.12 and 232.13. These sections give no duty that a loan file shows at origination.
- The other duties and provisions that the issue file `specs/regimes/issues/mla.md` lists.

## Requirements

### MLA-COVERAGE-PURPOSE

Is the credit for a personal, family or household purpose, with a finance charge or more than four installments? The rule reads whether the borrower is a natural person, the primary purpose of the credit, whether it has a finance charge and the number of installments of the written agreement.

A loan with a primary purpose that is agricultural or business is not consumer credit. The primary purpose decides when the loan has more than one purpose. The case records it. A loan to produce agricultural products on a family farm has an agricultural purpose.

Note (not a requirement, and no quote): Regulation Z decides the primary purpose (32 CFR 232.3(s) and 232.2(b)), in each case. Comment 3(a)-1 of Supplement I to 12 CFR part 1026 is not pinned. Comment 3(a)-3 lists these factors:

- the relation of the primary occupation of the borrower to the acquisition;
- how far the borrower manages the occupation;
- the income from the occupation against the total income of the borrower;
- the size of the transaction;
- the stated purpose of the credit.

The institution can use the use of the largest part of the proceeds as an aid. The aid is not a test, and it does not override the factors. The issue file records the decision.

- `applies`: the borrower is a natural person, the primary purpose is personal, family or household, and the credit has a finance charge or is payable in more than four installments.
- `does_not_apply`: the case records that the borrower is not a natural person, that the primary purpose is another purpose, or that the credit has no finance charge and is not payable in more than four installments.
- `unable_to_determine`: one of these facts is not recorded, and no recorded fact removes the loan.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-32-cfr-232-3-2026-12-07
    cite: "32 CFR 232.3(f)(1)"
    quote: "Consumer credit means credit offered or extended to a covered borrower primarily for personal, family, or household purposes, and that is: (i) Subject to a finance charge; or (ii) Payable by a written agreement in more than four installments."
  - source: ecfr-32-cfr-232-3-2026-12-07
    cite: "32 CFR 232.3(e)"
    quote: "Consumer means a natural person."
outcomes: [applies, does_not_apply, unable_to_determine]
```

### MLA-COVERAGE-EXCEPTION

Does an exception remove the credit from consumer credit? The rule reads whether the credit is secured by a dwelling, whether it is expressly intended to finance the purchase of a motor vehicle or of other personal property and is secured by that property, whether it also gives money for another purpose, and whether it is exempt from, or not subject to, the disclosures of Regulation Z. The case records the Regulation Z result, because the pinned files do not list those exemptions. A dwelling is a residential structure with one to four units. It includes an individual condominium unit, cooperative unit, mobile home and manufactured home.

The determination of the borrower status under 32 CFR 232.5(b) is also an exception. MLA-COVERAGE-BORROWER decides it.

A purchase credit that also finances an amount that is not the acquisition of the property is not expressly intended to finance the purchase. The exception does not apply to it, and it stays consumer credit. The Department gives this answer for personal property. For a motor vehicle, the Department takes no position after it withdrew the 2017 answer. This specification states the same outcome for a motor vehicle, as the more restrictive reading. Counsel must confirm it.

- `applies`: the case records that no exception is true. It is also `applies` when the case records that a purchase credit, secured by the property purchased, also finances an amount that is not the acquisition of the property, and no other exception is true.
- `does_not_apply`: the case records one exception that is true. For a purchase exception, the case records both the express purpose and the security, and that the credit finances no amount other than the acquisition of the property.
- `unable_to_determine`: one of these facts is not recorded and no recorded exception is true. A fact that is not recorded stays `unable_to_determine`, also for a purchase credit when the case does not record whether it finances another amount.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-32-cfr-232-3-2026-12-07
    cite: "32 CFR 232.3(f)(2)(i)"
    quote: "A residential mortgage, which is any credit transaction secured by an interest in a dwelling, including a transaction to finance the purchase or initial construction of the dwelling, any refinance transaction, home equity loan or line of credit, or reverse mortgage;"
  - source: ecfr-32-cfr-232-3-2026-12-07
    cite: "32 CFR 232.3(f)(2)(ii)"
    quote: "Any credit transaction that is expressly intended to finance the purchase of a motor vehicle when the credit is secured by the vehicle being purchased;"
  - source: ecfr-32-cfr-232-3-2026-12-07
    cite: "32 CFR 232.3(f)(2)(iii)"
    quote: "Any credit transaction that is expressly intended to finance the purchase of personal property when the credit is secured by the property being purchased;"
  - source: ecfr-32-cfr-232-3-2026-12-07
    cite: "32 CFR 232.3(f)(2)(iv)"
    quote: "Any credit transaction that is an exempt transaction for the purposes of Regulation Z (other than a transaction exempt under 12 CFR 1026.29) or otherwise is not subject to disclosure requirements under Regulation Z; and"
  - source: ecfr-32-cfr-232-3-2026-12-07
    cite: "32 CFR 232.3(k)"
    quote: "Dwelling means a residential structure that contains one to four units, whether or not the structure is attached to real property. The term includes an individual condominium unit, cooperative unit, mobile home, and manufactured home."
  - source: ecfr-32-cfr-232-3-2026-12-07
    cite: "32 CFR 232.3(f)(2)"
    quote: "(2) Exceptions. Notwithstanding paragraph (f)(1) of this section, consumer credit does not mean:"
  - source: fr-85-11842
    cite: "85 FR 11842, answer 2, purchase money only"
    quote: "To qualify for the purchase money exception from the definition of consumer credit, a loan must finance only the acquisition of personal property."
  - source: fr-85-11842
    cite: "85 FR 11842, answer 2, cash-out financing"
    quote: "Any credit transaction that provides purchase money secured financing of personal property along with additional ``cash-out'' financing is not eligible for the exception under Sec.  232.3(f)(2)(iii) and must comply with the provisions set forth in the MLA regulation."
  - source: fr-81-58840
    cite: "81 FR 58840, answer 19"
    quote: "For purposes of the MLA, the term ``vehicle'' means any self-propelled vehicle primarily used for personal, family, or household purposes for on-road transportation. The term does not include motor homes, recreational vehicles (RVs), golf carts, or motor scooters."
outcomes: [applies, does_not_apply, unable_to_determine]
```

### MLA-COVERAGE-BORROWER

Was a borrower a covered borrower on the obligation date? The rule reads the recorded status of each borrower on that date (active duty and the period of the call or order, Active Guard and Reserve duty, or dependent of such a member), the method and result of the status check, and the result of MLA-STATUS-SAFE-HARBOR.

A recorded fact that a borrower is a covered member or a dependent counts, unless a conclusive safe harbor determination says that the borrower is not covered. A safe harbor determination is conclusive in each direction.

- `applies`: a borrower was a covered member or a dependent of a covered member on the obligation date, or a conclusive determination says that the borrower is covered, also when the recorded facts say the opposite.
- `does_not_apply`: for each borrower, MLA-STATUS-SAFE-HARBOR is `satisfied` with the result not covered, or the case records that the borrower was not a covered member and not a dependent on the obligation date.
- `unable_to_determine`: the status of a borrower is not recorded, the only evidence is a check that is not conclusive, or a check that is not conclusive says covered against recorded facts that say not covered.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-32-cfr-232-5-2026-12-07
    cite: "32 CFR 232.5(b)(1)"
    quote: "A creditor may conclusively determine whether credit is offered or extended to a covered borrower"
  - source: ecfr-32-cfr-232-3-2026-12-07
    cite: "32 CFR 232.3(g)(1)"
    quote: "Covered borrower means a consumer who, at the time the consumer becomes obligated on a consumer credit transaction or establishes an account for consumer credit, is a covered member (as defined in paragraph (g)(2) of this section) or a dependent (as defined in paragraph (g)(3) of this section) of a covered member."
  - source: ecfr-32-cfr-232-3-2026-12-07
    cite: "32 CFR 232.3(g)(2)"
    quote: "(i) Active duty pursuant to title 10, title 14, or title 32, United States Code, under a call or order that does not specify a period of 30 days or fewer; or (ii) Active Guard and Reserve duty, as that term is defined in 10 U.S.C. 101(d)(6)."
  - source: ecfr-32-cfr-232-3-2026-12-07
    cite: "32 CFR 232.3(g)(3)"
    quote: "with respect to a covered member means a person described in subparagraph (A), (D), (E), or (I) of 10 U.S.C. 1072(2)."
  - source: ecfr-32-cfr-232-2-2026-12-07
    cite: "32 CFR 232.2(a)(1)"
    quote: "Nothing in this part applies to a credit transaction or account relating to a consumer who is not a covered borrower at the time he or she becomes obligated on a credit transaction or establishes an account for credit."
  - source: ecfr-32-cfr-232-3-2026-12-07
    cite: "32 CFR 232.3(f)(2)(v)"
    quote: "Any credit transaction or account for credit for which a creditor determines that a consumer is not a covered borrower by using a method and by complying with the recordkeeping requirement set forth in § 232.5(b)."
outcomes: [applies, does_not_apply, unable_to_determine]
```

### MLA-STATUS-SAFE-HARBOR

Is the determination that a borrower is not covered conclusive? The lender can use its own method. Only a safe harbor method, made in time and kept as a record, gives a conclusive result. The rule reads the method, the date of the check, the date on which the consumer initiated the transaction or applied, the date of a firm offer and of the response to it, and whether the lender created the record of the information at that time and keeps it.

The time limits are those of the quote: the time of the initiation or application, or 30 days before it, or a firm offer with a response not later than 60 days after the offer. The Department reads the first two limits to include a check during the creditor's processing of the application. A check is in time from 30 days before the initiation or application up to the obligation date, also on the obligation date. A check after the obligation date is late, and the outcome is `review_required`. When the case has no obligation date, a check on or before the application date is in time, and a check after the application date is `unable_to_determine`. For a firm offer, the check is in time only when its date is the date of the offer. The text gives no number of days between them, so this is the more restrictive reading. The institution of this demonstration checks the status on the date of the firm offer. When the case records a firm offer and a check that is not on the offer date, the check can still be in time under the limits of the application. If the case has no application date, the outcome is `unable_to_determine`, not `review_required`.

Each borrower has a separate determination. With more than one borrower, `review_required` comes before `unable_to_determine`, and `unable_to_determine` comes before `satisfied`.

- `does_not_apply`: the lender does not rely on a determination that a borrower is not covered. The lender does not rely on one when the result of the check is covered or inconclusive, or when the case records no check and no result. A borrower with no `status_check` object has no recorded check, so the rule is `does_not_apply` for that borrower. The case does not need the method `none`.
- `satisfied`: the lender used a safe harbor method in one of the permitted times and has the record.
- `review_required`: the lender used another method, a time outside the limits (including a check after the obligation date), or has no record. The determination is not conclusive.
- `unable_to_determine`: the method, a necessary date or the record is not recorded. This includes a check after the application date when the case has no obligation date.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-32-cfr-232-5-2026-12-07
    cite: "32 CFR 232.5(b)(2)(i)(A)"
    quote: "a creditor may verify the status of a consumer by using information relating to that consumer, if any, obtained directly or indirectly from the database maintained by the Department"
  - source: ecfr-32-cfr-232-5-2026-12-07
    cite: "32 CFR 232.5(b)(2)(ii)"
    quote: "a creditor may verify the status of a consumer by using a statement, code, or similar indicator describing that status, if any, contained in a consumer report obtained from a consumer reporting agency that compiles and maintains files on consumers on a nationwide basis"
  - source: ecfr-32-cfr-232-5-2026-12-07
    cite: "32 CFR 232.5(b)(3)"
    quote: "shall be deemed to be conclusive with respect to that transaction or account involving consumer credit between the creditor and that consumer, so long as that creditor timely creates and thereafter maintains a record of the information so obtained."
  - source: ecfr-32-cfr-232-5-2026-12-07
    cite: "32 CFR 232.5(b)(3)(i) and (ii)"
    quote: "(i) A consumer initiates the transaction or 30 days prior to that time; (ii) A consumer applies to establish the account or 30 days prior to that time; or"
  - source: ecfr-32-cfr-232-5-2026-12-07
    cite: "32 CFR 232.5(b)(3)(iii)"
    quote: "so long as the consumer responds to that offer not later than 60 days after the time that the creditor had provided that offer to the consumer."
  - source: fr-82-58739
    cite: "82 FR 58739, answer 20"
    quote: "the timing provisions in Sec.  232.5(b)(3)(i) and (ii) permit a creditor to qualify for the safe harbor when it conducts a qualified covered borrower check simultaneously with the initiation of the transaction or submission of an application by the consumer or during the course of the creditor's processing of that application for consumer credit."
  - source: fr-81-58840
    cite: "81 FR 58840, answer 10"
    quote: "To benefit from the safe harbor provision, a creditor must determine a consumer's covered borrower status at or before the time of the transaction or the time an account is established and make a record of the determination."
outcomes: [does_not_apply, satisfied, review_required, unable_to_determine]
```

### MLA-STATUS-NO-LOOKBACK

Did the lender keep away from the database for the status on an earlier obligation date? The rule reads the date of each query of the database, the date for which the query asked the status and the obligation date.

- `satisfied`: no query after the obligation date asked the status as of that date or of an earlier account date.
- `not_satisfied`: a query after the obligation date asked for that status.
- `unable_to_determine`: the queries or a necessary date are not recorded.

Readings:

- A query on the obligation date is never a lookback. The ban reads "At any time after" the transaction, and the case has no time of day for a query, so the evaluator cannot test a query on that date more finely.
- A query after the obligation date that asks the status as of a date before the obligation date is `not_satisfied`. The text names the status "as of the date of that transaction". This is the more restrictive reading.
- A query for another purpose, such as the present status of a borrower, is not a lookback. The ban concerns a query to ascertain the status on the obligation date.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-32-cfr-232-5-2026-12-07
    cite: "32 CFR 232.5(b)(2)(i)(B)"
    quote: "a creditor (including an assignee) may not, directly or indirectly, obtain any information from any database maintained by the Department to ascertain whether a consumer had been a covered borrower as of the date of that transaction or as of the date that account was established."
  - source: fr-81-58840
    cite: "81 FR 58840, answer 10"
    quote: "the plain language of the regulation does not prohibit a creditor or assignee from accessing the DMDC database for other purposes, such as determining whether a previously covered borrower retains that status."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### MLA-RATE-CAP

Is the MAPR not greater than 36 percent? The rule reads whether the credit is closed-end or open-end and the MAPR that the case gives. The type decides which values are necessary:

- Closed-end credit needs `mapr`.
- Open-end credit needs `mapr` at the opening of the account. The rule also tests the MAPR of each billing cycle that the case records.

- `satisfied`: each necessary value is recorded, and each recorded MAPR is 36 percent or less.
- `not_satisfied`: a recorded MAPR is greater than 36 percent.
- `unable_to_determine`: a necessary value is not recorded and no recorded MAPR is greater than 36 percent. This includes closed-end credit with no `mapr`, also when the case records a billing cycle value; open-end credit with no `mapr`; and a type of credit that is not recorded. A Regulation Z annual percentage rate is not the MAPR.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-32-cfr-232-4-2026-12-07
    cite: "32 CFR 232.4(b)"
    quote: "A creditor may not impose an MAPR greater than 36 percent in connection with an extension of consumer credit that is closed-end credit or in any billing cycle for open-end credit."
  - source: usc-10-987-2024
    cite: "10 U.S.C. 987(b)"
    quote: "percentage rate of interest greater than 36 percent with respect to the consumer credit extended to a covered member or a dependent of a covered member."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### MLA-MAPR-CHARGES

Did the MAPR count each charge that it must count? The rule reads each charge of the loan, its type, and whether the MAPR of the case includes it. The types are credit insurance, debt cancellation and debt suspension, credit-related ancillary products, finance charges, application fees and participation fees. A charge counts even when Regulation Z excludes it from the finance charge.

- `satisfied`: each charge of a listed type is in the MAPR, or is an application fee that the text excludes: a fee of a Federal credit union or an insured depository institution for a short-term, small amount loan, charged not more than once in any rolling 12-month period.

Note (not a requirement): 32 CFR 232.3(m) and (o) define a Federal credit union and an insured depository institution by reference to other statutes (12 U.S.C. 1752(1) and 12 U.S.C. 1813(c), not pinned). The institution of this demonstration is a Farm Credit System institution. It is neither of the two, so the application fee exclusion cannot apply to it. The case records the fact `lender_is_federal_credit_union_or_insured_depository`. 32 CFR 232.3(t) defines a short-term, small amount loan by three tests: a Federal rate limit comparable to 36 percent, a maturity of not more than 9 months, and a fixed limit on the application fee. The evaluator does not test these. The case records one fact (`short_term_small_amount_loan`).
- `not_satisfied`: a charge of a listed type is not in the MAPR and no exclusion applies. An excluded insurance or ancillary product fee is always this case.
- `review_required`: the lender excludes a fee of a credit card account as a bona fide fee. A reviewer judges whether the fee is reasonable.
- `unable_to_determine`: the list of charges is not recorded, or the type of a charge or its treatment is not recorded. Also, the case records that the credit has a finance charge and the list has no charge of the type `finance_charge`. The two recorded facts do not agree (conflict), and the rule tests nothing.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-32-cfr-232-4-2026-12-07
    cite: "32 CFR 232.4(c)(1)(i)"
    quote: "Any credit insurance premium or fee, any charge for single premium credit insurance, any fee for a debt cancellation contract, or any fee for a debt suspension agreement;"
  - source: ecfr-32-cfr-232-4-2026-12-07
    cite: "32 CFR 232.4(c)(1)(ii)"
    quote: "Any fee for a credit-related ancillary product sold in connection with the credit transaction for closed-end credit or an account for open-end credit; and"
  - source: ecfr-32-cfr-232-4-2026-12-07
    cite: "32 CFR 232.4(c)(1)(iii)"
    quote: "(A) Finance charges associated with the consumer credit; (B) Any application fee charged to a covered borrower who applies for consumer credit, other than an application fee charged by a Federal credit union or an insured depository institution when making a short-term, small amount loan, provided that the application fee is charged to the covered borrower not more than once in any rolling 12-month period; and"
  - source: ecfr-32-cfr-232-4-2026-12-07
    cite: "32 CFR 232.4(c)(1)(iii)(C)"
    quote: "Any fee imposed for participation in any plan or arrangement for consumer credit"
  - source: ecfr-32-cfr-232-4-2026-12-07
    cite: "32 CFR 232.4(c)(1)(iv)"
    quote: "shall be included in the calculation of the MAPR even if that charge would be excluded from the finance charge under Regulation Z."
  - source: ecfr-32-cfr-232-4-2026-12-07
    cite: "32 CFR 232.4(d)(1)"
    quote: "For consumer credit extended in a credit card account under an open-end (not home-secured) consumer credit plan, a bona fide fee, other than a periodic rate, is not a charge required to be included in the MAPR"
outcomes: [satisfied, not_satisfied, review_required, unable_to_determine]
```

### MLA-CHARGES-AGREED

Does the covered borrower pay only a cost that the credit agreement or the promissory note states and that law authorizes? The rule reads, for each charge, whether the agreement states it, and the recorded result of the check that law authorizes it.

The rule tests each charge of the credit, also a charge that is not in the MAPR. 232.4(a) names "an MAPR", but it follows 10 U.S.C. 987(a), and 987(i)(3) gives "interest" the meaning of each cost element of the credit. For a charge that is not in the MAPR, the rule follows the statute. The issue file records the question for counsel.

- `satisfied`: each charge is in the agreement or note and the case records that law authorizes it.
- `not_satisfied`: a charge is not in the agreement or note, or the case records that law does not authorize it.
- `unable_to_determine`: one of these facts is not recorded. Also, the case records that the credit has a finance charge and the list has no charge of the type `finance_charge` (conflict), as in MLA-MAPR-CHARGES.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-32-cfr-232-4-2026-12-07
    cite: "32 CFR 232.4(a)"
    quote: "may not require the covered borrower to pay an MAPR for the credit with respect to such extension of credit, except as: (1) Agreed to under the terms of the credit agreement or promissory note; (2) Authorized by applicable State or Federal law; and (3) Not specifically prohibited by this part."
  - source: usc-10-987-2024
    cite: "10 U.S.C. 987(a)"
    quote: "shall not require the member or dependent to pay interest with respect to the extension of such credit, except as— (1) agreed to under the terms of the credit agreement or promissory note; (2) authorized by applicable State or Federal law; and (3) not specifically prohibited by this section."
  - source: usc-10-987-2024
    cite: "10 U.S.C. 987(i)(3)"
    quote: "The term \"interest\" includes all cost elements associated with the extension of credit, including fees, service charges, renewal charges, credit insurance premiums, any ancillary product sold with any extension of credit to a servicemember or the servicemember's dependent, as applicable, and any other charge or premium with respect to the extension of consumer credit."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### MLA-DISCLOSURE-MAPR-STATEMENT

Did the covered borrower get a statement of the MAPR? A description of the charges, as in the model statement, meets the duty. A number is not necessary. The rule reads only the recorded fact that a lender gave the statement. The case does not record the content of the statement, and the rule does not test it. When the transaction has more than one lender, a statement from one of them is enough.

- `does_not_apply`: the case records that the transaction is a refinance or renewal that is not a new transaction under Regulation Z (32 CFR 232.6(e)). With that fact not recorded, the other outcomes stand.
- `satisfied`: the case records a statement of the MAPR.
- `not_satisfied`: the case records that no lender gave one.
- `unable_to_determine`: it is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-32-cfr-232-6-2026-12-07
    cite: "32 CFR 232.6(a)(1)"
    quote: "A statement of the MAPR applicable to the extension of consumer credit;"
  - source: ecfr-32-cfr-232-6-2026-12-07
    cite: "32 CFR 232.6(c)(1)"
    quote: "A creditor may satisfy the requirement of paragraph (a)(1) of this section by describing the charges the creditor may impose, in accordance with this part and subject to the terms and conditions of the agreement, relating to the consumer credit to calculate the MAPR."
  - source: ecfr-32-cfr-232-6-2026-12-07
    cite: "32 CFR 232.6(b)(2)"
    quote: "If a transaction involves more than one creditor, then only one of those creditors must provide the disclosures in accordance with this section."
  - source: ecfr-32-cfr-232-6-2026-12-07
    cite: "32 CFR 232.6(e)"
    quote: "The refinancing or renewal of consumer credit requires new disclosures under this section only when the transaction for that credit would be considered a new transaction that requires disclosures under Regulation Z."
outcomes: [does_not_apply, satisfied, not_satisfied, unable_to_determine]
```

### MLA-DISCLOSURE-PAYMENT-OBLIGATION

Did the covered borrower get a clear description of the payment obligation? A payment schedule (closed-end) or an account-opening disclosure (open-end) under Regulation Z meets the duty. The rule reads the recorded content.

- `does_not_apply`: the refinance fact of MLA-DISCLOSURE-MAPR-STATEMENT is recorded as "not a new transaction".
- `satisfied`: the case records such a description, schedule or disclosure.
- `not_satisfied`: the case records that none was given.
- `unable_to_determine`: it is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-32-cfr-232-6-2026-12-07
    cite: "32 CFR 232.6(a)(3)"
    quote: "A clear description of the payment obligation of the covered borrower, as applicable. A payment schedule (in the case of closed-end credit) or account-opening disclosure (in the case of open-end credit) provided pursuant to paragraph (a)(2) of this section satisfies this requirement."
  - source: ecfr-32-cfr-232-6-2026-12-07
    cite: "32 CFR 232.6(e)"
    quote: "The refinancing or renewal of consumer credit requires new disclosures under this section only when the transaction for that credit would be considered a new transaction that requires disclosures under Regulation Z."
outcomes: [does_not_apply, satisfied, not_satisfied, unable_to_determine]
```

### MLA-DISCLOSURE-TIMING

Did the covered borrower get the statement of the MAPR and the payment description before or when the covered borrower became obligated? The rule reads the date and time of each written item, the date and time of the oral information given in person (or the record that the lender gave it at the obligation), and the obligation date and time. A toll-free number is in time when the document that shows it was in time. The oral information that the lender gave in person has the same outcomes as a written item.

- `does_not_apply`: the refinance fact of MLA-DISCLOSURE-MAPR-STATEMENT is recorded as "not a new transaction".
- `satisfied`: each was given before or at the obligation.
- `not_satisfied`: one was given after the obligation, or was not given.
- `review_required`: one was given after the obligation, and the case records that Regulation Z permits the later time (for example a request for credit by mail, telephone or fax under 12 CFR 1026.17(g)). The reviewer decides if that time applies. With no such record, `not_satisfied` stays.
- `unable_to_determine`: a date is not recorded, or two equal dates have no recorded order and the case does not record that the item was given at the obligation.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-32-cfr-232-6-2026-12-07
    cite: "32 CFR 232.6(a)"
    quote: "a creditor shall provide to the covered borrower the following information before or at the time the borrower becomes obligated on the transaction or establishes an account for the consumer credit:"
  - source: ecfr-32-cfr-232-6-2026-12-07
    cite: "32 CFR 232.6(d)(2)(i)"
    quote: "The creditor also shall orally provide the information required by paragraphs (a)(1) and (3) of this section."
  - source: fr-81-58840
    cite: "81 FR 58840, answer 13"
    quote: "Since Sec.  232.6(d)(2) permits creditors to provide oral disclosures by providing a toll-free telephone number, such information must be available from the time the creditor provides the toll-free telephone number."
  - source: fr-81-58840
    cite: "81 FR 58840, answer 14"
    quote: "Thus, the disclosures required in Sec.  232.6(a) may be provided at the time prescribed in Regulation Z."
  - source: ecfr-32-cfr-232-6-2026-12-07
    cite: "32 CFR 232.6(e)"
    quote: "The refinancing or renewal of consumer credit requires new disclosures under this section only when the transaction for that credit would be considered a new transaction that requires disclosures under Regulation Z."
outcomes: [does_not_apply, satisfied, not_satisfied, review_required, unable_to_determine]
```

### MLA-DISCLOSURE-WRITTEN

Did the covered borrower get the statement of the MAPR and the payment description in writing, in a form that the covered borrower can keep? The rule reads the recorded form of each.

- `does_not_apply`: the refinance fact of MLA-DISCLOSURE-MAPR-STATEMENT is recorded as "not a new transaction".
- `satisfied`: each was in writing in a form that the covered borrower can keep.
- `not_satisfied`: one was not in writing, was in a form that the covered borrower cannot keep, or was not given.
- `unable_to_determine`: the form is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-32-cfr-232-6-2026-12-07
    cite: "32 CFR 232.6(d)(1)"
    quote: "The creditor shall provide the information required by paragraphs (a)(1) and (3) of this section in writing in a form the covered borrower can keep."
  - source: ecfr-32-cfr-232-6-2026-12-07
    cite: "32 CFR 232.6(e)"
    quote: "The refinancing or renewal of consumer credit requires new disclosures under this section only when the transaction for that credit would be considered a new transaction that requires disclosures under Regulation Z."
outcomes: [does_not_apply, satisfied, not_satisfied, unable_to_determine]
```

### MLA-DISCLOSURE-ORAL

Did the covered borrower also get the statement of the MAPR and the payment description orally? The rule reads whether the lender gave them in person or gave a toll-free telephone number for them.

- `does_not_apply`: the refinance fact of MLA-DISCLOSURE-MAPR-STATEMENT is recorded as "not a new transaction".
- `satisfied`: the lender gave the information in person, or gave a toll-free number that delivers it.
- `not_satisfied`: the case records that the lender did neither.
- `unable_to_determine`: it is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-32-cfr-232-6-2026-12-07
    cite: "32 CFR 232.6(d)(2)(i)"
    quote: "The creditor also shall orally provide the information required by paragraphs (a)(1) and (3) of this section."
  - source: ecfr-32-cfr-232-6-2026-12-07
    cite: "32 CFR 232.6(d)(2)(ii)"
    quote: "(A) The information to the covered borrower in person; or (B) A toll-free telephone number in order to deliver the oral disclosures to a covered borrower when the covered borrower contacts the creditor for this purpose."
  - source: usc-10-987-2024
    cite: "10 U.S.C. 987(c)(1)"
    quote: "a creditor shall provide to the member or dependent the following information orally and in writing before the issuance of the credit:"
  - source: ecfr-32-cfr-232-6-2026-12-07
    cite: "32 CFR 232.6(e)"
    quote: "The refinancing or renewal of consumer credit requires new disclosures under this section only when the transaction for that credit would be considered a new transaction that requires disclosures under Regulation Z."
outcomes: [does_not_apply, satisfied, not_satisfied, unable_to_determine]
```

### MLA-DISCLOSURE-TOLL-FREE-NUMBER

When the lender uses a toll-free number for the oral information, is the number on the application form or on a written disclosure? The rule reads the manner of the oral information and the documents that show the number.

"If applicable" means "if the lender relies on the toll-free number" as its means to give the oral information.

- `does_not_apply`: the case records that the lender gave the information in person, also when a number exists. Or the lender uses no toll-free number, and the case records whether the lender gave the information in person; the condition "if applicable" is then not met. When the lender gave nothing in person, MLA-DISCLOSURE-ORAL is `not_satisfied`.
- `does_not_apply`: also when the refinance fact of MLA-DISCLOSURE-MAPR-STATEMENT is recorded as "not a new transaction".
- `satisfied`: the number is on the application form or on a written disclosure.
- `not_satisfied`: the case records that the lender did not give the information in person, and the number is on neither.
- `unable_to_determine`: the manner or the documents are not recorded, or the in-person fact is not recorded and the number is on neither document.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-32-cfr-232-6-2026-12-07
    cite: "32 CFR 232.6(d)(2)(iii)"
    quote: "If applicable, the toll-free telephone number must be included on— (A) A form the creditor directs the consumer to use to apply for the transaction or account involving consumer credit; or (B) A written disclosure the creditor provides to the covered borrower, pursuant to paragraph (d)(1) of this section."
  - source: fr-81-58840
    cite: "81 FR 58840, answer 13"
    quote: "If the creditor decides to provide the borrower with a toll-free telephone number, the toll- free telephone number must be provided on i) a form the creditor directs the consumer to use to apply for the transaction or account, or ii) the written disclosure of the information that is required under Sec.  232.6(d)(1)."
  - source: ecfr-32-cfr-232-6-2026-12-07
    cite: "32 CFR 232.6(e)"
    quote: "The refinancing or renewal of consumer credit requires new disclosures under this section only when the transaction for that credit would be considered a new transaction that requires disclosures under Regulation Z."
outcomes: [does_not_apply, satisfied, not_satisfied, unable_to_determine]
```

### MLA-DISCLOSURE-REGULATION-Z

Did the covered borrower get the disclosures of Regulation Z, before or at the obligation? The rule reads two recorded facts: the lender gave the Regulation Z disclosures, and the lender gave them before or at the obligation. It does not test their content. The Regulation Z rules decide the content and the form of each disclosure. When Regulation Z permits a later time, 232.6(a)(2) applies that time.

- `satisfied`: the case records that the lender gave the disclosures, before or at the obligation.
- `not_satisfied`: the case records that the lender did not give them, or gave them after the obligation.
- `review_required`: the lender gave them after the obligation, and the case records that Regulation Z permits the later time (12 CFR 1026.17(g)). With no such record, `not_satisfied` stays.
- `does_not_apply`: the case records that the transaction is a refinance or renewal that is not a new transaction under Regulation Z (32 CFR 232.6(e)). With that fact not recorded, the other outcomes stand.
- `unable_to_determine`: a fact or a date is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-32-cfr-232-6-2026-12-07
    cite: "32 CFR 232.6(a)(2)"
    quote: "Any disclosure required by Regulation Z, which shall be provided only in accordance with the requirements of Regulation Z that apply to that disclosure; and"
  - source: ecfr-32-cfr-232-6-2026-12-07
    cite: "32 CFR 232.6(a)"
    quote: "a creditor shall provide to the covered borrower the following information before or at the time the borrower becomes obligated on the transaction or establishes an account for the consumer credit:"
  - source: fr-81-58840
    cite: "81 FR 58840, answer 14"
    quote: "Thus, the disclosures required in Sec.  232.6(a) may be provided at the time prescribed in Regulation Z."
  - source: ecfr-32-cfr-232-6-2026-12-07
    cite: "32 CFR 232.6(e)"
    quote: "The refinancing or renewal of consumer credit requires new disclosures under this section only when the transaction for that credit would be considered a new transaction that requires disclosures under Regulation Z."
outcomes: [does_not_apply, satisfied, not_satisfied, review_required, unable_to_determine]
```

### MLA-PROHIBIT-ROLLOVER

Does a payday-type lender refinance its own consumer credit to the same covered borrower? The rule reads whether the new credit rolls over, renews, repays, refinances or consolidates credit of the same lender, whether the borrower was covered at the original transaction, whether the lender is subject to law on deferred presentment or similar payday loans, and whether the lender is chartered or licensed as a bank, savings association or credit union.

- `does_not_apply`: the case records that the credit does not refinance credit of the same lender, that the lender is not such a payday-type lender, that the lender is a bank, savings association or credit union, or that the borrower was not covered at the original transaction.
- `not_satisfied`: none of those is true and each fact is recorded.
- `unable_to_determine`: one of these facts is not recorded and no recorded fact gives `does_not_apply`.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-32-cfr-232-8-2026-12-07
    cite: "32 CFR 232.8(a)"
    quote: "The creditor rolls over, renews, repays, refinances, or consolidates any consumer credit extended to the covered borrower by the same creditor with the proceeds of other consumer credit extended by that creditor to the same covered borrower. This paragraph shall not apply to a transaction when the same creditor extends consumer credit to a covered borrower to refinance or renew an extension of credit that was not covered by this paragraph because the consumer was not a covered borrower at the time of the original transaction. For the purposes of this paragraph, the term “creditor” means a person engaged in the business of extending consumer credit subject to applicable law to engage in deferred presentment transactions or similar payday loan transactions (as described in the relevant law), provided however, that the term does not include a person that is chartered or licensed under Federal or State law as a bank, savings association, or credit union."
  - source: usc-10-987-2024
    cite: "10 U.S.C. 987(i)(5)(A)(ii)"
    quote: "meets such additional criteria as are specified for such purpose in regulations prescribed under this section"
  - source: usc-10-987-2024
    cite: "10 U.S.C. 987(h)(2)(D)"
    quote: "Definitions of \"creditor\" under paragraph (5) and \"consumer credit\" under paragraph (6) of subsection (i), consistent with the provisions of this section."
outcomes: [does_not_apply, not_satisfied, unable_to_determine]
```

### MLA-PROHIBIT-WAIVER

Is the covered borrower free of a required waiver of legal rights? The rule reads the recorded terms of the credit agreement.

- `satisfied`: the case records that the terms require no waiver of a right to legal recourse under State or Federal law, or records a savings clause that limits the waiver to borrowers who are not covered. A savings clause is a term of the credit agreement that limits the prohibited term to borrowers who are not covered (81 FR 58840, answer 15).
- `not_satisfied`: a term requires such a waiver.
- `unable_to_determine`: the terms are not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-32-cfr-232-8-2026-12-07
    cite: "32 CFR 232.8(b)"
    quote: "The covered borrower is required to waive the covered borrower's right to legal recourse under any otherwise applicable provision of State or Federal law, including any provision of the Servicemembers Civil Relief Act"
  - source: fr-81-58840
    cite: "81 FR 58840, answer 15"
    quote: "a creditor may include a proscribed term under Sec. 232.8, such as a mandatory arbitration clause, within a standard written credit agreement with a covered borrower, provided that the agreement includes a contractual ``savings'' clause limiting the application of the proscribed term to only non-covered borrowers, consistent with any other applicable law."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### MLA-PROHIBIT-ARBITRATION

Is the covered borrower free of required arbitration? The rule reads the recorded terms of the credit agreement.

- `satisfied`: the case records that no term requires arbitration of a dispute, or records a savings clause that limits the arbitration term to borrowers who are not covered. A savings clause is a term of the credit agreement that limits the prohibited term to borrowers who are not covered (81 FR 58840, answer 15).
- `not_satisfied`: a term requires the covered borrower to submit to arbitration.
- `unable_to_determine`: the terms are not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-32-cfr-232-8-2026-12-07
    cite: "32 CFR 232.8(c)"
    quote: "The creditor requires the covered borrower to submit to arbitration or imposes other onerous legal notice provisions in the case of a dispute."
  - source: usc-10-987-2024
    cite: "10 U.S.C. 987(e)(3)"
    quote: "the creditor requires the borrower to submit to arbitration or imposes onerous legal notice provisions in the case of a dispute"
  - source: usc-10-987-2024
    cite: "10 U.S.C. 987(f)(4)"
    quote: "no agreement to arbitrate any dispute involving the extension of consumer credit shall be enforceable against any covered member or dependent of such a member"
  - source: fr-81-58840
    cite: "81 FR 58840, answer 15"
    quote: "a creditor may include a proscribed term under Sec. 232.8, such as a mandatory arbitration clause, within a standard written credit agreement with a covered borrower, provided that the agreement includes a contractual ``savings'' clause limiting the application of the proscribed term to only non-covered borrowers, consistent with any other applicable law."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### MLA-PROHIBIT-NOTICE-PROVISIONS

Is the covered borrower free of an onerous legal notice provision and of a demand for unreasonable notice before legal action? The rule reads the recorded result of the review of the terms. The evaluator does not judge a term.

- `satisfied`: the case records that the terms have neither, or records a savings clause that limits each such term to borrowers who are not covered. A savings clause is a term of the credit agreement that limits the prohibited term to borrowers who are not covered (81 FR 58840, answer 15).
- `not_satisfied`: the case records that a term is onerous or demands unreasonable notice.
- `review_required`: the case records a notice term for disputes with no judgment of it.
- `unable_to_determine`: the terms are not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-32-cfr-232-8-2026-12-07
    cite: "32 CFR 232.8(c)"
    quote: "The creditor requires the covered borrower to submit to arbitration or imposes other onerous legal notice provisions in the case of a dispute."
  - source: ecfr-32-cfr-232-8-2026-12-07
    cite: "32 CFR 232.8(d)"
    quote: "The creditor demands unreasonable notice from the covered borrower as a condition for legal action."
  - source: usc-10-987-2024
    cite: "10 U.S.C. 987(e)(3)"
    quote: "the creditor requires the borrower to submit to arbitration or imposes onerous legal notice provisions in the case of a dispute"
  - source: fr-81-58840
    cite: "81 FR 58840, answer 15"
    quote: "a creditor may include a proscribed term under Sec. 232.8, such as a mandatory arbitration clause, within a standard written credit agreement with a covered borrower, provided that the agreement includes a contractual ``savings'' clause limiting the application of the proscribed term to only non-covered borrowers, consistent with any other applicable law."
outcomes: [satisfied, not_satisfied, review_required, unable_to_determine]
```

### MLA-PROHIBIT-ACCOUNT-ACCESS

Does the lender use a check or another method of access to an account of the covered borrower in a way that the text prohibits? The rule reads each method of access, the record of other law, and the MAPR. It follows the interpretive rules of the Department (81 FR 58840, answer 16; 82 FR 58739, answers 17 and 18). It does not test the time of the deposit or the purpose of the account.

The Department reads 232.8(e) as a ban on the lender's own use of an account. A payment that the covered borrower tenders or authorizes is not prohibited. A security interest or a statutory lien in an account is not prohibited. Each of these uses needs a MAPR of 36 percent or less and a record that other law does not prohibit it.

- `not_satisfied`: the case records a remotely created check or payment order, or a post-dated check taken at or near the time of the credit, or a use that other law prohibits, or a required electronic fund transfer, a required direct deposit or a security interest with a MAPR greater than 36 percent.
- `satisfied`: the case records no method of access, or only these uses: a payment that the covered borrower tenders or authorizes, a required electronic fund transfer, a required direct deposit, a security interest or a statutory lien in an account. Each use has a record that other law does not prohibit it, and the MAPR is 36 percent or less where a limit applies.
- `review_required`: the case records that other law may prohibit a use, or the method of access is none of the named ones.
- `unable_to_determine`: the methods of access, the fact about other law, or a necessary MAPR are not recorded. A fact that is not recorded is never compliance.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-32-cfr-232-8-2026-12-07
    cite: "32 CFR 232.8(e)"
    quote: "The creditor uses a check or other method of access to a deposit, savings, or other financial account maintained by the covered borrower, except that, in connection with a consumer credit transaction with an MAPR consistent with § 232.4(b), the creditor may:"
  - source: ecfr-32-cfr-232-8-2026-12-07
    cite: "32 CFR 232.8(e)(1) to (3)"
    quote: "(1) Require an electronic fund transfer to repay a consumer credit transaction, unless otherwise prohibited by law; (2) Require direct deposit of the consumer's salary as a condition of eligibility for consumer credit, unless otherwise prohibited by law; or (3) If not otherwise prohibited by applicable law, take a security interest in funds deposited after the extension of credit in an account established in connection with the consumer credit transaction."
  - source: fr-81-58840
    cite: "81 FR 58840, answer 16, payment that the borrower authorizes"
    quote: "In no case does paragraph (e) prevent covered borrowers from tendering a check or authorizing access to a deposit, savings, or other financial account to repay a creditor. Section 232.8(e) also does not prohibit a covered borrower from authorizing automatically recurring payments, provided that such recurring payments comply with other laws"
  - source: fr-81-58840
    cite: "81 FR 58840, answer 16, remotely created check and post-dated check"
    quote: "Sec. 232.8(e) prohibits a creditor from using the borrower's account information to create a remotely created check or remotely created payment order in order to collect payments on consumer credit from a covered borrower. Similarly, a creditor may not use a post-dated check provided at or around the time credit is extended that deprives the borrower of control over payment decisions"
  - source: fr-82-58739
    cite: "82 FR 58739, answer 17"
    quote: "The prohibition in Sec. 232.8(e) does not prohibit covered borrowers from granting a security interest to a creditor in the covered borrower's checking, savings, or other financial account, provided that it is not otherwise prohibited by other applicable law and the creditor complies with all other provisions of the MLA regulation, including the limitation on the MAPR to 36 percent."
  - source: fr-82-58739
    cite: "82 FR 58739, answer 18"
    quote: "Section 232.8(e) does not prohibit a creditor from exercising rights to take a security interest in funds deposited into a covered borrower's account at any time, including enforcing statutory liens, provided that it is not otherwise prohibited by other applicable law and the creditor complies with all other provisions of the MLA regulation, including the limitation on the MAPR to 36 percent."
outcomes: [satisfied, not_satisfied, review_required, unable_to_determine]
```

### MLA-PROHIBIT-VEHICLE-TITLE

Does the lender use the title of a vehicle as security? The rule reads the security of the credit and whether the lender is chartered or licensed as a bank, savings association or credit union. A purchase credit that the vehicle secures is an exception under MLA-COVERAGE-EXCEPTION. The quoted text names a bank, savings association or credit union. A charter as a Farm Credit System institution is none of these three, so it is not recorded as one. The case records a vehicle with the meaning of the Department: a self-propelled vehicle for on-road personal use. A motor home, recreational vehicle, golf cart or motor scooter is not a vehicle.

- `does_not_apply`: the case records that the lender is chartered or licensed as a bank, savings association or credit union.
- `satisfied`: the case records that no title of a vehicle secures the credit.
- `not_satisfied`: a title of a vehicle secures the credit and the lender is not such an institution.
- `unable_to_determine`: the security is not recorded, or a title secures the credit and the charter of the lender is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-32-cfr-232-8-2026-12-07
    cite: "32 CFR 232.8(f)"
    quote: "The creditor uses the title of a vehicle as security for the obligation involving the consumer credit, provided however, that for the purposes of this paragraph, the term “creditor” does not include a person that is chartered or licensed under Federal or State law as a bank, savings association, or credit union."
  - source: fr-81-58840
    cite: "81 FR 58840, answer 19"
    quote: "For purposes of the MLA, the term ``vehicle'' means any self-propelled vehicle primarily used for personal, family, or household purposes for on-road transportation. The term does not include motor homes, recreational vehicles (RVs), golf carts, or motor scooters."
outcomes: [does_not_apply, satisfied, not_satisfied, unable_to_determine]
```

### MLA-PROHIBIT-ALLOTMENT

Is the covered borrower free of a required military allotment to repay? The rule reads the conditions of the credit and whether the lender is a military welfare society or a service relief society.

- `does_not_apply`: the case records that the lender is such a society.
- `satisfied`: the case records that an allotment is not a condition of the credit.
- `not_satisfied`: an allotment is a condition of the credit, and the case records that the lender is not such a society.
- `unable_to_determine`: the condition is not recorded, or an allotment is a condition and the society fact is not recorded. The society fact is treated as the charter fact of MLA-PROHIBIT-VEHICLE-TITLE is: a fact that is not recorded is never compliance.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-32-cfr-232-8-2026-12-07
    cite: "32 CFR 232.8(g)"
    quote: "The creditor requires as a condition for the extension of consumer credit that the covered borrower establish an allotment to repay the obligation. For the purposes of this paragraph only, the term “creditor” shall not include a “military welfare society,” as defined in 10 U.S.C. 1033(b)(2), or a “service relief society,” as defined in 37 U.S.C. 1007(h)(4)."
outcomes: [does_not_apply, satisfied, not_satisfied, unable_to_determine]
```

### MLA-PROHIBIT-PREPAYMENT

Can the covered borrower prepay all or part of the credit with no penalty fee? The rule reads the recorded prepayment terms.

- `satisfied`: the case records that prepayment is permitted and has no penalty fee, or records a savings clause that limits the prohibition or the fee to borrowers who are not covered. A savings clause is a term of the credit agreement that limits the prohibited term to borrowers who are not covered (81 FR 58840, answer 15).
- `not_satisfied`: a term prohibits prepayment, or charges a fee for prepayment of all or part of the credit.
- `unable_to_determine`: the terms are not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-32-cfr-232-8-2026-12-07
    cite: "32 CFR 232.8(h)"
    quote: "The covered borrower is prohibited from prepaying the consumer credit or is charged a penalty fee for prepaying all or part of the consumer credit."
  - source: fr-81-58840
    cite: "81 FR 58840, answer 15"
    quote: "a creditor may include a proscribed term under Sec. 232.8, such as a mandatory arbitration clause, within a standard written credit agreement with a covered borrower, provided that the agreement includes a contractual ``savings'' clause limiting the application of the proscribed term to only non-covered borrowers, consistent with any other applicable law."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```
