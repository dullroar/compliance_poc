---
gist: "Read me when: you change the CEV evaluator, its tests, its response templates or its prompt."
regime: cev
prefix: CEV
title: Collateral evaluation
revision: 4
---

# Collateral evaluation - regime specification

## Scope

The evaluator reviews one loan file at origination: one loan or lease, its collateral, the collateral evaluations in the file, and the persons who did the evaluations and made the credit decision. A subsequent transaction (a servicing action) is reviewed only for the need of an appraisal. It decides:

- whether the collateral evaluation rules apply to the loan;
- whether an appraisal by a State licensed or State certified real estate appraiser is required;
- whether a use of an exception from that appraisal is documented;
- whether each evaluation was written, used market value, had the required content and had the required certification;
- whether the person who did an evaluation was qualified and independent.

The facts come from the case. The evaluator does not read documents. A fact that is not recorded is never compliance.

The pinned sources are 12 CFR 614.4240, 614.4245, 614.4250, 614.4255, 614.4260, 614.4265, 614.4266 and 614.4267 in `compliance_mcp/cev/pack/sources/`.

The loan origination specification has this regime under AR-13. It is not a source.

Terms and order of the rules:

- The transaction value of a loan is the amount of the loan, loan commitment or other extension of credit (614.4240(u)(1)). For a lease of real property the transaction value is the market value of the property interest (614.4240(u)(2)). The case does not carry that market value. For a lease with real property collateral, CEV-APPRAISAL-REQUIRED is `unable_to_determine`.
- An exempt real property item is a real property item that meets exception 3 or exception 4 of CEV-APPRAISAL-REQUIRED. An exempt real property transaction is a transaction with real property collateral for which CEV-APPRAISAL-REQUIRED is `does_not_apply`.
- Exceptions 3 and 4 are read for each real property item. The two exceptions give `does_not_apply` only when each real property item is exempt. An exempt item needs a valuation (614.4260(a)).
- When another item makes the appraisal necessary, CEV-APPRAISER-LICENSED, CEV-APPRAISER-CERTIFIED, CEV-APPRAISER-INTERSTATE and CEV-APPRAISER-INDEPENDENCE read only the items that are not exempt. CEV-EXCEPTION-DOCUMENTED applies to an exempt item with no appraisal.
- When CEV-COVERAGE is `does_not_apply`, the evaluator gives no other rule. When it is `unable_to_determine`, the evaluator gives all other rules that the facts reach.
- The case holds one evaluation for each collateral item. The evaluator gives each rule one time for a loan. With more than one collateral item or evaluation, the outcome is `not_satisfied` when one fails. If none fails, it is `unable_to_determine` when one is not known.
- A rule that is about one kind of property is `does_not_apply` when the case records no collateral of that kind. It is `unable_to_determine` when the kind of an item is not recorded, also when another item of that kind meets the rule. The exception for a lien that is not statutorily required is not met when an item has no recorded kind.
- When a collateral item has no evaluation, the rules about a report or its content are `not_satisfied`, and CEV-EVALUATION-WRITTEN is `not_satisfied`. An evaluation that is not written is not a report. The rules about the person and the basis of value (CEV-EVALUATOR-QUALIFIED, CEV-MARKET-VALUE, CEV-EVALUATOR-INTEREST, CEV-DIRECTOR-ROLE, CEV-OFFICER-ROLE, CEV-FEE-APPRAISER-ENGAGEMENT) are `unable_to_determine`, because there is no recorded person or basis.
- When it is not known whether an appraisal is required, CEV-APPRAISER-LICENSED, CEV-APPRAISER-CERTIFIED and CEV-APPRAISER-INTERSTATE are `unable_to_determine`. CEV-APPRAISER-INTERSTATE is also `unable_to_determine` when the State of the property or of the credential is not recorded.
- CEV-APPRAISER-INDEPENDENCE also reads the need for the appraisal and `primary_security`. Paragraph (c) starts "Except as provided in § 614.4260(c)", and it is for the primary security only. When CEV-APPRAISAL-REQUIRED is `unable_to_determine`, or `primary_security` of an item is not recorded, it is not known that the rule applies. A recorded lending role, a recorded part in the credit decision and a missing qualification are then `unable_to_determine`. A recorded interest stays `not_satisfied` when the item is recorded as the primary security, because 614.4255(a)(1) or 614.4255(c) bars it in each case. When `primary_security` is not recorded, a recorded interest is `unable_to_determine` here, and CEV-EVALUATOR-INTEREST reports it.
- The independence rules read the property class of each collateral item. Class 1: personal property, intangible property and exempt real property (614.4255(a) and (b)). Class 2: real property that is the primary security and is not exempt (614.4255(c)). Class 3: other real property that is not exempt. CEV-EVALUATOR-INTEREST, CEV-DIRECTOR-ROLE and CEV-OFFICER-ROLE read the items of the classes that the rule names, and they are `does_not_apply` when the case has no item of those classes. When the class of an item is not recorded, the rule is `unable_to_determine`. For class 2, CEV-APPRAISER-INDEPENDENCE decides.
- The dollar thresholds of the pack apply from 1995-01-04. 59 FR 46725 set $250,000 and $1,000,000, and 60 FR 2683 gives its effective date. For a transaction date before 1995-01-04, the evaluator compares no value: a rule that needs one is `unable_to_determine`, and `transaction_date` is a missing fact. The earlier rule (57 FR 54683) had a level of $100,000 and is not pinned. The transaction date 1995-01-03 gives `unable_to_determine`. The transaction date 1995-01-04 is compared with $250,000 and $1,000,000.
- The separate internal `compliance_mcp.cev.current.select_valuation_limits` check selects the verified Foundation rows by the credit decision event date and compares only their numeric limits. The rows cover 2026-12-07 only. Outside that window the current check holds the affected thresholds. Coverage, repayment conditions, independent valuation, stricter HPML duties and D08 revision evidence require separate checks. The historical pack remains available for replay and does not extend the released source window.
- The local `compliance_mcp.cev.current.evaluate_revision` check applies the D08 policy rows from 2027-03-03 to supplied successor evidence. It tests lineage, assigned and independent issuer, value date, material value or method changes, reopened reviews, clerical classification, escalation and stricter-duty review. A one-cent value change is material. Missing or conflicting facts require review. It does not modify a valuation or prove board and bank approval. Native CEV input and the Foundation 1.0 transport do not carry the revision lineage; a joined adapter needs those fields or must report a limited result.
- `compliance_mcp.cev.current.review_cev_current` returns the historical native decision with the separate threshold and revision reviews. Its current outcome remains review required because the complete current legal scope and actual revision workflow are not established by this local check.

## Result mapping

- Non-Compliant: a rule is `not_satisfied` and the record shows that the duty exists.
- Potential Issue, status Unable To Determine (suite convention S-1): a rule is `not_satisfied`, and CEV-COVERAGE is `unable_to_determine`, or the fact that decides whether the rule applies is `unable_to_determine`. The fact is the result of CEV-APPRAISAL-REQUIRED for CEV-APPRAISER-LICENSED, CEV-APPRAISER-CERTIFIED, CEV-APPRAISER-INTERSTATE and CEV-APPRAISER-INDEPENDENCE, and `primary_security` for CEV-APPRAISER-INDEPENDENCE. The record still names the failure. It is not Non-Compliant.
- Suite convention S-3 does not apply. Each requirement has the mark V and the basis `regulatory`. No requirement has the mark P or S.

## Out of scope

- The value itself. The evaluator does not decide if a value is correct or reasonable.
- Collateral evaluation after the loan closes, and periodic collateral inspections. Funds pricing, loan servicing and the general ledger are always out of scope.
- The content of the institution's collateral evaluation policies. One loan file cannot show it.
- The selection of appraisers (614.4267(a)). A State certified or State licensed appraiser may not be excluded from an assignment solely by virtue of membership or lack of membership in an appraisal organization. One loan file cannot show how the institution selects appraisers.
- Pools of loans and of interests in real property. Their transaction value is the value of the individual loans or of the property interests (614.4240(u)(3)). One loan file does not hold a pool.
- The former 614.4265(c). From 1995-01-04 to 2007-01-31 it required USPAP for business loan evaluations above $250,000. 71 FR 65383 removed it, effective 2007-02-01. The evaluator checks no USPAP duty. Before 2007-02-01 the present 614.4265(c) was (d).
- The issue file `specs/regimes/issues/cev.md` lists the other duties that this specification leaves out.

## Requirements

### CEV-COVERAGE

Do the collateral evaluation rules apply to the loan? The rule reads the kind of lender and whether real, personal or intangible property is taken as security or is the subject of a lease.

The purpose of the loan does not remove it from the regime. An agricultural or business loan is covered.

- `applies`: the lender is a Farm Credit System institution, and property is taken as security or is leased.
- `does_not_apply`: the case records that the lender is not a System institution, or that no property is taken as security and none is leased.
- `unable_to_determine`: one of these facts is not recorded and no recorded fact removes the loan.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4250-2026-12-07
    cite: "12 CFR 614.4250(a)"
    quote: "When real, personal, or intangible property is taken as security for a loan or is the subject of a lease, an evaluation of such property shall be performed in accordance with § 614.4260 and the institutions' policies and procedures."
  - source: ecfr-12-cfr-614-4245-2026-12-07
    cite: "12 CFR 614.4245(a)"
    quote: "The board of directors of each Farm Credit System institution that engages in lending or leasing secured by collateral shall adopt well-defined and effective collateral evaluation policies and standards"
outcomes: [applies, does_not_apply, unable_to_determine]
los: [AR-13]
```

### CEV-APPRAISAL-REQUIRED

Is an appraisal by a State licensed or State certified real estate appraiser required? The rule reads the kinds of collateral, the transaction value, and the recorded facts of each exception.

An exception is met only when the case records each of its conditions as met. The documentation that 614.4260(c) requires "to qualify" is not one of these conditions here. CEV-EXCEPTION-DOCUMENTED tests it, so a missing document gives a `not_satisfied` result of its own and does not also fail each appraiser rule. The exceptions are:

1. The transaction value is $250,000 or less.
2. A business loan of $1,000,000 or less that does not depend on income from the sale or cash rental of real estate as the primary source of repayment. The case fact `business_loan` is true only when the borrower is named in 614.4240(e) and the credit finances a farming enterprise or another business activity. A consumer purpose (personal, family or household, also a rural home) is not a business loan. This is the more restrictive reading: 614.4240(e) names the borrower and not the purpose, and the purpose sentence of 59 FR 46725 supports the reading (see the issue file). A `business_loan` fact that is not recorded does not meet exception 2.
3. A lien taken in an abundance of caution, when the five basic credit factors support the decision without the real estate. The item must record `lien_taken_in_abundance_of_caution: true` and `lien_statutorily_required: false`. The case must record `five_credit_factors_support_without_real_estate: true`. The case fact is read without each item that is recorded as taken in an abundance of caution. A lien that statute requires is not taken in an abundance of caution (614.4240(a)(1)). The first lien of a long-term real estate loan is statutorily required (FCA reading, see the issue file). A fact that is not recorded does not meet the exception.
4. A lien that is not statutorily required and was taken for purposes other than the value of the real estate.
5. A subsequent loan transaction with no new funds other than for reasonable closing costs, or with no obvious and material change that threatens the collateral protection.
6. A purchase of a loan or interest whose appraisal met the standards at origination, with no obvious and material change that would threaten the collateral position.
7. A loan guaranteed by a United States agency and supported by an appraisal that conforms to the requirements of that agency.

Outcomes:

- `applies`: real property is collateral, the transaction value is more than $250,000, and no exception is met. It also applies when exceptions 3 and 4 exempt some real property items and not each item.
- `does_not_apply`: the case records no real property collateral, or one of exceptions 1, 2, 5, 6 and 7 is met, or each real property item is exempt under exception 3 or 4.
- `unable_to_determine`: the transaction value or the kind of collateral is not recorded, and no exception is met. Also, the transaction is a lease with real property collateral, because the case does not carry the market value of the property interest (614.4240(u)(2)).

Examples for a loan of $600,000 with real property collateral, a recorded repayment that does not depend on income from the sale or cash rental of real estate, and no other exception: with `business_loan` true the outcome is `does_not_apply` (exception 2). With `business_loan` false, or not recorded, it is `applies`. A lease of $200,000 with real property collateral (probe P4) is `unable_to_determine`, and the amount of the lease is not tested against the thresholds.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4260-2026-12-07
    cite: "12 CFR 614.4260(b)(1)"
    quote: "Appraisals for real estate-related financial transactions with transaction values of more than $250,000 shall be performed by a qualified appraiser who is a State licensed or a State certified real estate appraiser."
  - source: ecfr-12-cfr-614-4260-2026-12-07
    cite: "12 CFR 614.4260(c)(1)-(4)"
    quote: "An appraisal performed by a State certified or State licensed appraiser is not required for any real estate-related financial transaction in which any of the following conditions are met: (1) The transaction value is $250,000 or less; (2) The transaction is a “business loan” as defined in § 614.4240(e) that: (i) Has a transaction value of $1,000,000 or less; and (ii) Is not dependent on income derived from the sale or cash rental of real estate as the primary source of repayment; (3) A lien on real property has been taken as collateral in an abundance of caution, and the application, when evaluated on the five basic credit factors, without considering the subject real estate, would support the credit decision that was based on other sources of repayment or collateral; (4) A lien on real estate is not statutorily required and has been taken for purposes other than the real estate's value;"
  - source: ecfr-12-cfr-614-4260-2026-12-07
    cite: "12 CFR 614.4260(c)(5)"
    quote: "(5) Subsequent loan transactions (which include but are not limited to loan servicing actions, reamortizations, modifications of loan terms, and partial releases), provided that either: (i) The transaction does not involve the advancement of new loan funds other than funds necessary to cover reasonable closing costs; or (ii) There has been no obvious and material change in market conditions or physical aspects of the property that threatens the adequacy of the Farm Credit System institution's real estate collateral protection, even with the advancement of new loan funds;"
  - source: ecfr-12-cfr-614-4260-2026-12-07
    cite: "12 CFR 614.4260(c)(6)-(7)"
    quote: "(6) A Farm Credit System institution purchases a loan or an interest in a loan, pool of loans, or interests in real property, including mortgage-backed securities, provided that: (i) The appraisal prepared for each loan, pooled loan, or real property interest, when originated, met the standards of this subpart, other Federal regulations adopted pursuant to FIRREA, or the requirements of the government-sponsored secondary market intermediaries under whose auspices the interest is sold; and (ii) There has been no obvious and material change in market conditions or physical aspects of the property that would threaten the Farm Credit System institution's collateral position, or (7) A Farm Credit System institution makes or purchases a loan secured by real estate, which loan is guaranteed by an agency of the United States Government and is supported by an appraisal that conforms to the requirements of the guaranteeing agency."
  - source: ecfr-12-cfr-614-4240-2026-12-07
    cite: "12 CFR 614.4240(u)(1)"
    quote: "(1) For loans or other extensions of credit, the amount of the loan, loan commitment, or other extensions of credit;"
  - source: ecfr-12-cfr-614-4240-2026-12-07
    cite: "12 CFR 614.4240(u)(2)-(3)"
    quote: "(2) For sales, leases, purchases, investments in, or exchanges of real property, the market value of the property interest involved; and (3) For the pools of loans or interests in real property, the transaction value of the individual loans or the market value of the real property interests comprising the pool."
  - source: ecfr-12-cfr-614-4240-2026-12-07
    cite: "12 CFR 614.4240(e)"
    quote: "Business loan means a loan or other extension of credit to any corporation, general or limited partnership, business trust, joint venture, sole proprietorship, or other business entity (including entities and individuals engaged in farming enterprises)."
  - source: fr-59-46725
    cite: "59 FR 46725 (Sept. 12, 1994)"
    quote: "The exemption is not intended to ease credit requirements for real estate investors or passive landowners."
  - source: fr-59-46725
    cite: "59 FR 46725 (Sept. 12, 1994), 614.4260(b)"
    quote: "The regulations amend Sec. 614.4260(b) to increase the existing de minimis levels on the appraisal requirements of the System institutions to $250,000."
  - source: fr-60-2683
    cite: "60 FR 2683 (Jan. 11, 1995)"
    quote: "The regulations amending 12 CFR parts 614 and 618, published on September 12, 1994 (59 FR 46725) are effective January 4, 1995."
  - source: ecfr-12-cfr-614-4240-2026-12-07
    cite: "12 CFR 614.4240(a)"
    quote: "Abundance of caution, when used to describe decisions to require collateral, means that the collateral is taken in circumstances in which: (1) It is not required by statute, regulation, or the institution's policies; and (2) A prudent lender would extend credit based on a borrower's income and/or other collateral, absent the real estate, and the decision to extend credit was, in fact, based on other sources of revenue or collateral."
  - source: ecfr-12-cfr-614-4260-2026-12-07
    cite: "12 CFR 614.4260(a)"
    quote: "Valuations of personal and intangible property, as well as real property exempted under paragraph (c) of this section, shall be performed by qualified individuals who meet the established standards of this subpart and the Farm Credit System institution obtaining the collateral valuation."
outcomes: [applies, does_not_apply, unable_to_determine]
los: [AR-13]
```

### CEV-EXCEPTION-DOCUMENTED

When the lender relies on an exception from the appraisal, does the loan file document why? The rule reads the exception, the justification in the loan file and, for the business loan exception, the record that repayment does not depend on income from the sale or cash rental of real estate.

- `does_not_apply`: there is no real property collateral, an appraisal is required for each real property item, or the file has an appraisal by a State licensed or State certified appraiser. An exempt item with no appraisal is tested even when another item makes the appraisal necessary.
- `satisfied`: the justification is in the loan file. For the business loan exception, the repayment record is there too.
- `not_satisfied`: one of these records is recorded as absent.
- `unable_to_determine`: CEV-APPRAISAL-REQUIRED is `unable_to_determine`, or a needed record fact is not recorded.

The case can name the exception that the lender relies on. With no name, or the name of an exception that is not met, each exception that is met counts. So the business loan repayment record is then necessary when the business loan exception is met. This is the more restrictive reading. The institution of this demonstration does not require the file to name the exception.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4260-2026-12-07
    cite: "12 CFR 614.4260(c)"
    quote: "To qualify for exceptions in paragraphs (c)(1) through (c)(7) of this section from the requirements of this subpart, the institution must have documentation justifying the use of such exceptions in the applicable loan file(s). In addition, the institution must document that the repayment of a “business loan” is not dependent on income derived from the sale or cash rental of real estate."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### CEV-APPRAISER-LICENSED

When an appraisal is required, did a State licensed or State certified real estate appraiser do it? The rule reads the kind of evaluation and the credential of the appraiser.

- `does_not_apply`: CEV-APPRAISAL-REQUIRED is `does_not_apply`. When it is `applies`, the rule reads only the real property items that are not exempt.
- `satisfied`: the evaluation is an appraisal, and the appraiser is State licensed or State certified.
- `not_satisfied`: the case records a valuation in place of the appraisal, an evaluation whose kind is `not_identified`, an appraiser with no such credential, or no evaluation.
- `unable_to_determine`: CEV-APPRAISAL-REQUIRED is `unable_to_determine`, or the kind of evaluation or the credential is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4260-2026-12-07
    cite: "12 CFR 614.4260(b)(1)"
    quote: "Appraisals for real estate-related financial transactions with transaction values of more than $250,000 shall be performed by a qualified appraiser who is a State licensed or a State certified real estate appraiser."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### CEV-APPRAISER-CERTIFIED

When an appraisal is required and the transaction value is more than $1,000,000, did a State certified real estate appraiser do it? The rule reads the transaction value and the credential of the appraiser.

- `does_not_apply`: CEV-APPRAISAL-REQUIRED is `does_not_apply`, or the transaction value is $1,000,000 or less. When it is `applies`, the rule reads only the real property items that are not exempt.
- `satisfied`: the appraiser is State certified.
- `not_satisfied`: the appraiser is not State certified, or there is no appraisal.
- `unable_to_determine`: the transaction value, the need for the appraisal or the credential is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4260-2026-12-07
    cite: "12 CFR 614.4260(b)(2)"
    quote: "Appraisals for real estate-related financial transactions with transaction values of more than $1,000,000 shall be performed by a qualified appraiser who is a State certified real estate appraiser."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### CEV-APPRAISER-INTERSTATE

When the appraiser of a required appraisal has the permanent certification or license of another State, are the conditions for that use met? The rule reads the State of the property, the State of the credential, the qualification of the appraiser, the institution's policy for interstate appraisals and the recognition by the State agency.

- `does_not_apply`: no appraisal is required, or the case records that the credential is not from another State. When an appraisal is required, the rule reads only the real property items that are not exempt.
- `satisfied`: the appraiser is qualified, the policy provides for interstate appraisals, and the State agency recognizes the credential.
- `not_satisfied`: one of these three conditions is recorded as not met.
- `unable_to_determine`: none is recorded as not met, and a needed fact is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4260-2026-12-07
    cite: "12 CFR 614.4260(e)"
    quote: "The requirements of this subpart are satisfied by the use of State certified or State licensed appraisers from any State provided that: (1) The appraiser is qualified to perform such appraisals; (2) The applicable Farm Credit System institution has established policies providing for such interstate appraisals; and (3) The applicable State appraiser licensing and certification agency recognizes the certification or license of the appraiser's State of permanent certification or licensure."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### CEV-EVALUATION-WRITTEN

Is there a written evaluation of each collateral item, identified as a valuation or an appraisal? The rule reads the collateral items and, for each, the evaluation, its form and its kind.

- `satisfied`: each item has a written evaluation that is identified as a collateral valuation or a collateral appraisal.
- `not_satisfied`: an item has no evaluation, or an evaluation is not written or not identified.
- `unable_to_determine`: none is recorded as failed, and a needed fact is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4250-2026-12-07
    cite: "12 CFR 614.4250(a)"
    quote: "Such a collateral evaluation shall be identified as either a collateral valuation or a collateral appraisal."
  - source: ecfr-12-cfr-614-4250-2026-12-07
    cite: "12 CFR 614.4250(a)(2)"
    quote: "(2) Be presented in a written format;"
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### CEV-EVALUATOR-QUALIFIED

Did a qualified evaluator do each evaluation? The rule reads the recorded qualification of each evaluator for the type of property.

A State license, certificate or accreditation alone is not qualification (614.4267(b)). The recorded fact of qualification rests on the experience and the education of the evaluator for the assignment.

- `satisfied`: each evaluator is recorded as qualified for the type of property.
- `not_satisfied`: an evaluator is recorded as not qualified.
- `unable_to_determine`: none is recorded as not qualified, and a qualification is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4260-2026-12-07
    cite: "12 CFR 614.4260(a)"
    quote: "Valuations of personal and intangible property, as well as real property exempted under paragraph (c) of this section, shall be performed by qualified individuals who meet the established standards of this subpart and the Farm Credit System institution obtaining the collateral valuation."
  - source: ecfr-12-cfr-614-4267-2026-12-10
    cite: "12 CFR 614.4267(b)"
    quote: "However, an evaluator (as defined in § 614.4240(n)) may not be considered competent solely by virtue of being certified, licensed, or accredited. Any determination of competency shall be based on the individual's experience and educational background as they relate to the particular evaluation assignment for which such individual is being considered."
  - source: ecfr-12-cfr-614-4240-2026-12-07
    cite: "12 CFR 614.4240(n)"
    quote: "means an individual who is competent, reputable, impartial, and has demonstrated sufficient training and experience to properly evaluate property of the type that is the subject of the evaluation."
  - source: ecfr-12-cfr-614-4245-2026-12-07
    cite: "12 CFR 614.4245(a)(3)"
    quote: "(3) Completed by a qualified evaluator in an unbiased manner."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### CEV-MARKET-VALUE

Does each evaluation value the property on the basis of market value? The rule reads the basis of value of each evaluation.

- `satisfied`: each evaluation states market value as its basis.
- `not_satisfied`: an evaluation uses another basis.
- `unable_to_determine`: none uses another basis, and a basis is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4250-2026-12-07
    cite: "12 CFR 614.4250(a)(1)"
    quote: "(1) Value the subject property based upon market value as defined in § 614.4240(l);"
  - source: ecfr-12-cfr-614-4265-2026-12-07
    cite: "12 CFR 614.4265(a)"
    quote: "Real estate shall be valued on the basis of market value."
  - source: ecfr-12-cfr-614-4266-2026-12-07
    cite: "12 CFR 614.4266(a)"
    quote: "Personal property and intangibles shall be valued on the basis of market value in accordance with the institution's evaluation standards and policies."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### CEV-REPORT-DESCRIPTION

Does each report describe the property and support the value? The rule reads five items: the purpose of use, with the highest and best use if it differs; enough description to judge the estimate and its rationale; the identification and description of the property; the depth of analysis; and the date of value.

An appraisal gives an opinion of market value "as of a specific date(s)" (614.4240(b)). A valuation estimates a value "as of a given date" (614.4240(w)). So a report that states no date of value is incomplete. See the issue file.

- `satisfied`: each item is recorded as present.
- `not_satisfied`: one or more item is recorded as absent, or there is no report.
- `unable_to_determine`: none is recorded as absent, and one or more is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4250-2026-12-07
    cite: "12 CFR 614.4250(a)(3)-(5)"
    quote: "(3) Consider the purpose for which the property will be used and the property's highest and best use, if different from the intended use; (4) Be sufficiently descriptive to enable the reader to ascertain the reasonableness of the estimated market value and the rationale for the estimate; (5) Provide sufficient detail (including an identification and description of the property) and depth of analysis to reflect the relevant characteristics and complexity of the subject property;"
  - source: ecfr-12-cfr-614-4240-2026-12-07
    cite: "12 CFR 614.4240(b), appraisal"
    quote: "Appraisal means a written statement independently and impartially prepared by a qualified appraiser setting forth an opinion as to the market value of an adequately described property as of a specific date(s), supported by the presentation and analysis of relevant market information."
  - source: ecfr-12-cfr-614-4240-2026-12-07
    cite: "12 CFR 614.4240(w), valuation"
    quote: "Valuation means the process of estimating a defined value of an identified interest or interests in a specific asset or assets as of a given date."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### CEV-REPORT-ANALYSIS

Does each report analyze the required subjects? The rule reads five subjects: current income producing capacity; a reasonable marketing period; current market conditions and trends that affect projected income; deductions and discounts; and potential liabilities, with environmental concerns.

The report must treat each subject as appropriate for the property. A subject that the report leaves out as not appropriate for the property counts as present, also with no reason. 614.4250(a)(6) says "as appropriate" and does not ask for a reason. See the issue file.

- `satisfied`: each subject is recorded as present.
- `not_satisfied`: one or more subject is recorded as absent, or there is no report.
- `unable_to_determine`: none is recorded as absent, and one or more is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4250-2026-12-07
    cite: "12 CFR 614.4250(a)(6)"
    quote: "(6) Analyze and report, as appropriate, for real, intangible, and/or personal property, on: (i) The current income producing capacity of the property; (ii) A reasonable marketing period for the property; (iii) The current market conditions and trends that will affect projected income, to the extent such conditions will affect the value of the property; (iv) The appropriate deductions and discounts as they would apply to the property, including but not limited to, those based on the condition of the property, as well as the specialization of the operation and property; and (v) Potential liabilities, including those associated with any hazardous waste or other environmental concerns; and"
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### CEV-CERTIFICATION

Does each report certify that the evaluation was not based on a requested value or on the approval of the loan? The rule reads the certification in each report.

- `satisfied`: each report has the certification.
- `not_satisfied`: a report does not have it, or there is no report.
- `unable_to_determine`: none is recorded as absent, and one is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4250-2026-12-07
    cite: "12 CFR 614.4250(a)(7)"
    quote: "(7) Include in the evaluation report a certification that the evaluation was not based on a requested minimum valuation or specific valuation or approval of a loan."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### CEV-REAL-APPROACHES

Does each real property evaluation use a reasonable valuation method? The rule reads whether it considers the income capitalization, sales comparison and cost approaches as appropriate, explains each approach that it does not use, and reconciles the values.

The text asks for a reconciliation of "the applicable approaches". When the report records that one approach is applicable, no reconciliation is necessary, and the third item counts as present. See the issue file.

- `does_not_apply`: there is no real property collateral.
- `satisfied`: each of the three items is recorded as present.
- `not_satisfied`: one or more item is recorded as absent, or there is no evaluation.
- `unable_to_determine`: none is recorded as absent, and one or more is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4265-2026-12-07
    cite: "12 CFR 614.4265(b)(1)-(3)"
    quote: "(1) Considers the income capitalization approach, the sales comparison approach, and/or the cost approach, as appropriate, to determine market value; (2) Explains and documents the elimination of any approach not used. (3) Reconciles the market values of the applicable approaches; and"
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### CEV-REAL-INCOME-CAPACITY

Is the income and debt servicing capacity of the property and operation documented where it is required? The rule reads the transaction value, whether the real estate supports the principal source of repayment, its rental market appeal, whether it is statutorily required, whether it is part of an agricultural or aquatic operation, and the credit analysis.

The duty exists when the transaction value is more than $250,000 and one of these is true: the real estate is an integral part of and supports the principal source of repayment; or it does not, but it has demonstrable rental market appeal, is statutorily required, and is fully or partly an integral part of an agricultural or aquatic operation.

- `does_not_apply`: there is no real property collateral, or the recorded facts show that the duty does not exist.
- `satisfied`: the capacity is developed and is documented in the credit analysis.
- `not_satisfied`: the case records that it is not developed or not in the credit analysis.
- `unable_to_determine`: a fact that decides the duty or the documentation is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4265-2026-12-07
    cite: "12 CFR 614.4265(c)"
    quote: "At a minimum, the institution shall develop and document the evaluation of the income and debt servicing capacity for the property and operation where the transaction value exceeds $250,000 and the real estate taken as collateral: (1) Is an integral part of and supports the principal source of loan repayment; or (2) Is not an integral part of and does not support the principal source of loan repayment, but has demonstrable rental market appeal, is statutorily required, and fully or partially constitutes an integral part of an agricultural or aquatic operation."
  - source: ecfr-12-cfr-614-4265-2026-12-07
    cite: "12 CFR 614.4265(d)"
    quote: "The income-earning and debt-servicing capacity established under paragraph (c) of this section on such properties shall be documented as part of the credit analysis for any related loan action"
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### CEV-REAL-INFLUENCES

Does each real property evaluation identify the nonagricultural influences and support the highest and best use? The rule reads these two items.

- `does_not_apply`: there is no real property collateral.
- `satisfied`: the influences are identified and the reasoning for the highest and best use is given. A report that records that there is no nonagricultural influence identifies them.
- `not_satisfied`: one of the two is recorded as absent, or there is no evaluation.
- `unable_to_determine`: none is recorded as absent, and one is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4265-2026-12-07
    cite: "12 CFR 614.4265(f)"
    quote: "The evaluation shall properly identify all nonagricultural influences, including, but not limited to, urban development, mineral deposits, and commercial building development value, and the reasoning supporting the evaluator's highest and best-use conclusion."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### CEV-PERSONAL-CONTENT

Does each personal property evaluation have the required content? The rule reads: a source of comparisons of value; the description and location of the property; where applicable, quantity, species or variety, measure or weight, value per unit and in total, and type of identification; and quality, condition and date.

An item that is recorded as not applicable counts as present only for the items that the text gives "where applicable". The specification reads "where applicable" for quantity, species or variety, measure or weight, value and identification. Quality, condition and date are always necessary. This is the more restrictive reading of the owner decision: the words "where applicable" of 614.4266(b) may also cover them. See the issue file.

- `does_not_apply`: there is no personal property collateral. Fixtures that are valued with the real estate are not personal property.
- `satisfied`: each required item is recorded as present.
- `not_satisfied`: one or more item is recorded as absent, or there is no evaluation.
- `unable_to_determine`: none is recorded as absent, and one or more is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4266-2026-12-07
    cite: "12 CFR 614.4266(b)"
    quote: "Personal property evaluations shall include a source of comparisons of value (i.e., equipment dealer listings, Blue Book, market sales reports, etc.) and a description of the property being evaluated, including location of the property and, where applicable, quantity, species/variety, measure/weight, value per unit and in total, type of identification (such as brand, bill of lading, or warehouse receipt), quality, condition, and date."
  - source: ecfr-12-cfr-614-4265-2026-12-07
    cite: "12 CFR 614.4265(e)"
    quote: "All other collateral associated with the real estate, but designated as personal property, shall be evaluated as personal property in accordance with §§ 614.4250 and 614.4266."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### CEV-INTANGIBLE-CONTENT

Does each intangible property evaluation review the documents of the property interest? The rule reads: a review and description of the documents that support the interest, and of the marketability, with the terms, conditions and restrictions that affect the value.

- `does_not_apply`: there is no intangible property collateral.
- `satisfied`: both items are recorded as present.
- `not_satisfied`: one item is recorded as absent, or there is no evaluation.
- `unable_to_determine`: none is recorded as absent, and one is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4266-2026-12-07
    cite: "12 CFR 614.4266(c)"
    quote: "Evaluations of intangibles shall include a review and description of the documents supporting the property interests and the marketability of the intangible property, including applicable terms, conditions, and restrictions contained in the document that would affect the value of the property."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### CEV-PERSONAL-APPRAISAL

When the institution decides that personal or intangible property needs an appraisal, did a person whom the institution deems qualified do it under its procedures and the USPAP Competency and Ethics Provisions? The rule reads that decision, the qualification and the procedures.

- `does_not_apply`: there is no personal or intangible collateral, or the case records that no appraisal of it was deemed necessary.
- `satisfied`: an appraisal was done under the institution's procedures by a person deemed qualified under those provisions.
- `not_satisfied`: no appraisal was done, or the procedures or the qualification are recorded as not met.
- `unable_to_determine`: the decision or a needed fact is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4266-2026-12-07
    cite: "12 CFR 614.4266(e)"
    quote: "When a Farm Credit System institution deems an appraisal necessary, personal or intangible property shall be appraised in accordance with procedures and standards established by the institution by individuals deemed qualified by the institution to complete the work under the USPAP Competency and Ethics Provisions."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### CEV-EVALUATOR-INTEREST

Does a person who did an evaluation have no direct or indirect interest in the loan or the property? The rule reads the recorded interest of each evaluator.

The rule reads class 1 (614.4255(a)(1)) and class 2 (614.4255(c)). For an interest in the primary security the cite is 614.4255(c). CEV-APPRAISER-INDEPENDENCE also applies to class 2. For class 3 (other real property that is not exempt) the text states no interest ban, except for fee appraisers (614.4255(d)). The outcome for an item of class 3 is `does_not_apply`. See the issue file.

- `does_not_apply`: the case has no item of class 1 or class 2.
- `satisfied`: each evaluator of an item of class 1 or class 2 is recorded as having no interest.
- `not_satisfied`: an evaluator of an item of class 1 or class 2 has a direct or indirect interest.
- `unable_to_determine`: no evaluator has a recorded interest, and the interest fact of an evaluator, or the class of an item, is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4255-2026-12-07
    cite: "12 CFR 614.4255(a)(1)"
    quote: "For all personal and intangible property, and for all real property exempted under § 614.4260(c) of this subpart, no person may: (1) Perform evaluations in connection with transactions in which such person has a direct or indirect interest, financial or otherwise, in the loan or subject property;"
  - source: ecfr-12-cfr-614-4255-2026-12-07
    cite: "12 CFR 614.4255(c)"
    quote: "Except as provided in § 614.4260(c) of this subpart, all evaluations of real property that serve as the primary security for a loan shall be performed by a qualified real estate appraiser who has no direct or indirect interest, financial or otherwise, in the loan or subject property"
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### CEV-DIRECTOR-ROLE

Did a director both evaluate collateral and make the credit decision on the same transaction? The rule reads whether an evaluator is a director, and whether that director voted on, approved or made, or will make, the credit decision.

The rule is for class 1 only: personal property, intangible property and exempt real property (614.4255(a)). For real property that is the primary security and is not exempt, CEV-APPRAISER-INDEPENDENCE decides. For other real property that is not exempt, the text has no director ban.

- `does_not_apply`: the case has no item of class 1.
- `satisfied`: no evaluator of an item of class 1 is a director, or a director who evaluated has no part in the credit decision.
- `not_satisfied`: a director evaluated an item of class 1 and also has a part in the credit decision.
- `unable_to_determine`: no failure is recorded, and a needed fact, or the class of an item, is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4255-2026-12-07
    cite: "12 CFR 614.4255(a)(2)-(3)"
    quote: "(2) As a director, vote on or approve a loan decision on which such person performed a collateral evaluation; or (3) As a director, perform a collateral evaluation in connection with any transaction on which such person made or will be required to make a credit decision."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### CEV-OFFICER-ROLE

When an officer or employee both evaluated collateral and had a part in the credit decision, do the internal controls permit it? The rule reads the roles of that person and whether the internal control procedures require a prior approval or a post-review of credit decisions.

The rule is for class 1 only: personal property, intangible property and exempt real property (614.4255(a) and (b)). 614.4255(b) is no exception to 614.4255(c). For real property that is the primary security and is not exempt, CEV-APPRAISER-INDEPENDENCE decides, and a part in the credit decision fails it. For other real property that is not exempt, the text has no officer ban, so the rule does not apply.

- `does_not_apply`: the case has no item of class 1, or it records that no officer or employee had both roles for an item of class 1.
- `satisfied`: the procedures require a prior approval or a post-review.
- `not_satisfied`: the procedures require neither.
- `unable_to_determine`: the roles or the procedures are not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4255-2026-12-07
    cite: "12 CFR 614.4255(b)"
    quote: "If the institution's internal control procedures required by § 618.8430 of this chapter include requirements for either a prior approval or post-review of credit decisions, officers and employees may: (1) Participate in a vote or approval involving assets on which they performed a collateral evaluation; or (2) Perform a collateral evaluation in connection with a transaction on which they have made or will be required to make a credit decision."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### CEV-APPRAISER-INDEPENDENCE

Is the appraiser of the real property that is the primary security independent? The rule reads the interest of the appraiser and whether the appraiser is engaged in marketing, lending, collection or credit decisions of the originating institution, of an institution under common management with it, or of an institution that buys an interest in the loan.

An evaluator who is recorded with a part in the credit decision (`part_in_credit_decision`) is engaged in the credit decision process of the originating institution. This holds for a director, an officer and an employee. 614.4255(b) is no exception to 614.4255(c).

- `does_not_apply`: there is no real property that is the primary security, or the transaction is an exempt real property transaction. When another item makes the appraisal necessary, the rule reads only the primary security items that are not exempt.
- `satisfied`: a qualified real estate appraiser has no interest, no such role and no part in the credit decision.
- `not_satisfied`: the appraiser has an interest, such a role or a part in the credit decision, is not a qualified real estate appraiser, or there is no evaluation. This holds when it is known that the rule applies.
- `unable_to_determine`: no failure is recorded, and a needed fact is not recorded. Also, a recorded lending role, a recorded part in the credit decision or a missing qualification is `unable_to_determine` when CEV-APPRAISAL-REQUIRED is `unable_to_determine` or `primary_security` is not recorded. A recorded interest is read as the entry in "Terms and order of the rules" says.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4255-2026-12-07
    cite: "12 CFR 614.4255(c)"
    quote: "Except as provided in § 614.4260(c) of this subpart, all evaluations of real property that serve as the primary security for a loan shall be performed by a qualified real estate appraiser who has no direct or indirect interest, financial or otherwise, in the loan or subject property and is not engaged in the marketing, lending, collection, or credit decision processes of any of the following: (1) A Farm Credit System institution making or originating the loan; (2) A Farm Credit System institution operating under common management with the institution making or originating the loan; or (3) A Farm Credit System institution purchasing an interest in the loan."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### CEV-FEE-APPRAISER-ENGAGEMENT

Was a fee appraiser engaged in a permitted way and free of interest? The rule reads who engaged the fee appraiser and the interest of the appraiser in the property or transaction.

The engaging party must be the institution or its agent. For a real estate appraisal, it can also be another System institution, a United States Government agency, a Government-Sponsored Enterprise or a financial institution subject to title XI of FIRREA.

- `does_not_apply`: the case records that no fee appraiser was used.
- `satisfied`: the engaging party is permitted and the appraiser has no interest.
- `not_satisfied`: another party, for example the borrower, engaged the appraiser, or the appraiser has an interest.
- `unable_to_determine`: no failure is recorded, and the use of a fee appraiser, the engaging party or the interest is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4255-2026-12-07
    cite: "12 CFR 614.4255(d)"
    quote: "Fee appraisers shall be engaged directly by the Farm Credit System institution or its agent, and shall have no direct or indirect interest, financial or otherwise, in the property or transaction. A Farm Credit System institution may accept a real estate appraisal that was prepared by an appraiser engaged directly by another Farm Credit System institution, by a United States Government agency, a Government-Sponsored Enterprise or by a financial institution subject to title XI of FIRREA."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### CEV-PURCHASE-APPRAISER-ROLE

For a loan purchase, did an employee who appraised collateral of the loan stay out of the purchase decision? The rule reads whether the transaction is a loan purchase, and the roles of each employee who did a real estate appraisal as a State licensed or State certified appraiser.

- `does_not_apply`: the case records that the transaction is not a loan purchase.
- `satisfied`: no such employee had a part in the purchase decision.
- `not_satisfied`: such an employee had a part in it.
- `unable_to_determine`: the transaction type or a role is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4255-2026-12-07
    cite: "12 CFR 614.4255(e)"
    quote: "No employee who, acting as a State licensed or State certified appraiser, performed a real estate appraisal on any collateral supporting a loan shall subsequently participate in any decision related to the loan purchase."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```
