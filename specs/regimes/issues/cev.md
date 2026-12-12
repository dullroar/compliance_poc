---
gist: "Read me when: you review the gaps and open questions of the collateral evaluation regime."
---

# CEV regime specification issues

An entry with the status `open` is a change that a later step must make. An entry with the status `deferred` is a duty or a question that this plan does not add to the evaluator.

## No consumer purpose exemption

Kind: unclear
Status: applied

- Text: the pinned sections have no exemption for an agricultural or business purpose. 12 CFR 614.4250(a) applies when property is taken as security or leased. A "business loan" changes only the need for a State licensed or certified appraisal (614.4260(c)(2)).
- Code: no code yet.
- Specification: CEV-COVERAGE does not read the loan purpose.
Answer (closed in plan `regaudit-cev`, step `s01-issues`, 2026-12-12): the pinned text answers the question. 614.4250(a) has no purpose condition, so each evaluation duty applies to a loan with an agricultural or business purpose. Counsel confirms this answer. The one question that remains is the purpose of a loan to an individual engaged in farming. See the entry "Business loan to an individual engaged in farming".

## Institution policies and standards

Kind: gap
Status: deferred

- Text: 12 CFR 614.4245(a), (b) and (d) require board policies: criteria for when an evaluation is required, when a USPAP appraisal replaces a valuation, market and credit factors, and rules for minimum information program loans. 614.4245(c) requires the bank's approval of the policies of a Federal land bank association.
- Code: no code yet.
- Specification: no requirement. One loan file cannot show these duties. The pack has no policy source, so there is no institution policy requirement. Open question: what are the institution's own criteria for an appraisal below the regulation thresholds, and how old can an evaluation be?
Decision (orchestrator, owner direction 2026-12-10): the demonstration institution adds no criterion below the regulation thresholds and no age limit to this pack. The board policies are institution duties that one loan file cannot show, so they stay out of scope.

## Periodic collateral inspections

Kind: gap
Status: deferred

- Text: 12 CFR 614.4265(g) and 614.4266(d) say that the institution's standards include periodic inspections, and for personal or intangible property also verification, when a fee appraiser did the evaluation.
- Code: no code yet.
- Specification: no requirement. The duty is a content of the standards, and the inspections occur after the loan closes.

## FCA-required appraisals

Kind: gap
Status: deferred

- Text: 12 CFR 614.4260(d) lets the FCA require an appraisal for safety and soundness.
- Code: no code yet.
- Specification: no requirement. A loan file at origination has no rule that makes this requirement.

## Appraisal value under section 1.10(a) of the Act

Kind: gap
Status: deferred

- Text: 12 CFR 614.4250(b) applies the market value definition and this subpart to appraisal value under section 1.10(a) of the Act. The Act is not pinned.
- Code: no code yet.
- Specification: no requirement. The loan-to-value limit is not part of this regime.

## CEV-APPRAISAL-REQUIRED

Kind: unclear
Status: applied

- Text: 614.4260(c) says that to qualify for an exception the institution must have documentation in the loan file. It also lists the conditions of each exception.
- Code: no code yet.
- Specification: CEV-APPRAISAL-REQUIRED reads only the conditions. CEV-EXCEPTION-DOCUMENTED fails when the documentation is absent. Open question: does an undocumented exception also make the appraisal required?
Decision (orchestrator, owner direction 2026-12-10): no second failure is added. The missing documentation fails CEV-EXCEPTION-DOCUMENTED, so the loan is `Non-Compliant`, and CEV-APPRAISAL-REQUIRED reads the conditions of the exception.

## CEV-EVALUATOR-INTEREST

Kind: unclear
Status: applied

- Text: 614.4255(a) covers personal and intangible property and exempt real property. 614.4255(c) covers real property that is the primary security. The text does not state an interest ban for real property that needs an appraisal and is not the primary security, except for fee appraisers (614.4255(d)).
- Code: evaluator 0.1.4 reads the rule by property class (`_classes` and `_by_class` in `rules.py`). Class 3 gives `does_not_apply`. A recorded interest stays `not_satisfied` when the class is not recorded. Else an unrecorded class gives `unable_to_determine`.
- Specification: revision 4 reads the rule by property class. Class 1 (personal, intangible and exempt real property) cites 614.4255(a)(1). Class 2 (primary security that is not exempt) cites 614.4255(c). Class 3 (other real property that is not exempt) is `does_not_apply`. With no recorded class, the rule is `unable_to_determine`.
Decision (question 2 of plan `regaudit-cev`, owner accepted the default on 2026-12-11; counsel must confirm): `does_not_apply` for class 3, as the text says. A fee appraiser of class 3 property is still read by CEV-FEE-APPRAISER-ENGAGEMENT (614.4255(d)). Until a later step builds this, the evaluator keeps the more restrictive reading (all collateral).

## CEV-DIRECTOR-ROLE

Kind: unclear
Status: applied

- Text: the director bans of 614.4255(a)(2)-(3) are for personal, intangible and exempt real property.
- Code: evaluator 0.1.4 reads CEV-DIRECTOR-ROLE and CEV-OFFICER-ROLE for class 1 only. Probe Q4 gives `does_not_apply`. When the class is not recorded, a recorded failure stays `not_satisfied`, and else the rule is `unable_to_determine`.
- Specification: revision 4 reads CEV-DIRECTOR-ROLE and CEV-OFFICER-ROLE for class 1 only (personal, intangible and exempt real property). For the primary security that is not exempt, CEV-APPRAISER-INDEPENDENCE decides: 614.4255(b) is no exception to 614.4255(c), so the extension of (b) to all transactions was the less restrictive reading for that class. For other real property that is not exempt, both rules are `does_not_apply`.
Decision (question 2 of plan `regaudit-cev`, owner accepted the default on 2026-12-11; counsel must confirm): `does_not_apply` as the text says. Probe Q4 (a director who appraised class 3 property and voted) gives `does_not_apply`.

## CEV-OFFICER-ROLE

Kind: gap
Status: applied

- Text: 614.4255(b) names the internal control procedures of 12 CFR 618.8430. That section is now pinned (`12-cfr-618-8430.xml`). It requires an internal control policy with loan and appraisal review standards. It does not name a prior approval or a post-review.
- Code: no code yet.
- Specification: the case gives, as a fact, whether the procedures require a prior approval or a post-review.
Answer (closed in plan `regaudit-cev`, step `s01-issues`, 2026-12-12): the case fact is the right place for the procedure, because 618.8430 does not name it. The cite of CEV-OFFICER-ROLE now resolves to a pinned file. Counsel confirms this answer. For real property that is the primary security, 614.4255(c) decides and not (b). See the entry "CEV-APPRAISER-INDEPENDENCE and the credit decision role".

## USPAP and Appraisal Subcommittee facts

Kind: gap
Status: deferred

- Text: 614.4240(s) and (t) define State certified and State licensed appraiser with criteria of the Appraiser Qualification Board and findings of the Appraisal Subcommittee. USPAP is not pinned.
- Code: no code yet.
- Specification: the case gives the credential of the appraiser as a fact. The evaluator does not check these criteria. It does not check an appraisal against USPAP.

## CEV-APPRAISAL-REQUIRED thresholds before the pinned text

Kind: unclear
Status: open

- Decision needed: counsel must say from which date the thresholds of the pinned text apply.
- Text: the latest amendment note in the pinned sections is 75 FR 35968 of June 24, 2010. The sections give no effective date. The amendment note of 614.4260 ends at 60 FR 2687 (Jan. 11, 1995), so the values $250,000 and $1,000,000 are older than 2010.
- Code: the threshold record starts on 2010-06-24. For an earlier transaction date, no value is compared. A rule that needs a value is `unable_to_determine` and `transaction_date` is a missing fact. A later step changes the record to the start date below.
- Specification: revision 4 ("Terms and order of the rules") names the start date 1995-01-04 and cites 60 FR 2683 and 59 FR 46725 in CEV-APPRAISAL-REQUIRED. For the transaction date 1995-01-03 the outcome is `unable_to_determine`. For 1995-01-04 the evaluator compares the values. "Out of scope" names the former 614.4265(c) (USPAP for business loans above $250,000, removed by 71 FR 65383, effective 2007-02-01). The code and the threshold record follow in a later step (status stays `open` until then).
Decision (orchestrator, owner direction 2026-12-10): the thresholds apply from 2010-06-24. For an earlier transaction date the evaluator compares no value.
Decision (question 8 of plan `regaudit-cev`, decided by the plan author for the owner on 2026-12-11; counsel must confirm): the thresholds apply from 1995-01-04. This reverses the owner decision of 2026-12-10 (start date 2010-06-24). For an earlier transaction date the evaluator compares no value, and a rule that needs one is `unable_to_determine`.
- Question: from which date do the dollar thresholds of 12 CFR 614.4260 and 614.4265 apply?
- Basis: (1) https://www.govinfo.gov/content/pkg/FR-1995-01-11/html/95-678.htm - 60 FR 2683: the regulations "published on September 12, 1994 (59 FR 46725) are effective January 4, 1995". (2) https://www.govinfo.gov/content/pkg/FR-1994-09-12/html/94-22220.htm - 59 FR 46725: the rule increases "the existing de minimis levels" to $250,000. Before it, the level was $100,000 (57 FR 54683, effective 1993-03-01). (3) https://www.govinfo.gov/content/pkg/FR-2006-11-08/html/E6-18841.htm - 71 FR 65383 (effective 2007-02-01) removed the former 614.4265(c) and renumbered (d) to (c). No value of the pack changed. (4) https://www.govinfo.gov/content/pkg/FR-2010-06-24/html/2010-15327.htm - 75 FR 35966 changed a cross-reference only. Sources (1) and (2) are pinned in the pack (`fr-60-2683.htm`, `fr-59-46725.htm`). Sources (3) and (4) are not pinned.
- Confidence: high.
- Note: counsel confirms that a transaction dated from 1995-01-04 to 2007-01-31 is reviewed on the pinned text. The former 614.4265(c) (USPAP for business loans above $250,000) is out of scope.

## Subsequent transactions and the former USPAP duty

Kind: gap
Status: applied

- Text: 614.4260(c)(5) exempts a subsequent loan transaction, such as a servicing action, from the appraisal. 614.4265(c) is now the income capacity duty. From 1995-01-04 to 2007-01-31 the former 614.4265(c) required USPAP for business loan evaluations above $250,000. 71 FR 65383 removed it, effective 2007-02-01. Before that date the present 614.4265(c) was (d). The removal is not in the pinned text.
- Code: no code yet. The evaluator checks no USPAP duty. `transaction_type: subsequent_transaction` is a servicing action.
- Specification: revision 4 states in "Scope" that a subsequent transaction is reviewed only for the need of an appraisal. "Out of scope" names the former USPAP duty. (CEV-F14 items 9 and 10)
Answer (closed in plan `regaudit-cev`, step `s05-dates-and-scope`, 2026-12-12): the pinned text gives no basis for a check of the former duty, so it stays out of scope. Counsel confirms this answer.

## Collateral item with no recorded kind

Kind: unclear
Status: applied

- Text: the pinned sections do not say how to read a file that does not show the kind of an item. A fact that is not recorded is never compliance.
- Code: the more restrictive reading. A rule about one kind of property is `unable_to_determine` when an item has no recorded kind, also when another item of that kind meets the rule. The exception for a lien not statutorily required is not met when an item has no recorded kind.
- Specification: now states both.

## CEV-EXCEPTION-DOCUMENTED when the exception is not named

Kind: unclear
Status: applied

- Decision needed: the institution must say if each loan file names the exception that the lender relies on.
- Text: 614.4260(c) requires a justification for the exception that is used. A loan can meet more than one exception.
- Code: the more restrictive reading. The case can name the exception that the lender relies on. With no name, or a name of an exception that is not met, the business loan repayment record is necessary when the business loan exception is met.
- Specification: `CEV-EXCEPTION-DOCUMENTED` now states this reading.
Decision (orchestrator, owner direction 2026-12-10): the file need not name the exception. With no name, each exception that is met counts, and each of its records is necessary.

## CEV-PERSONAL-CONTENT items that are where applicable

Kind: unclear
Status: applied

- Decision needed: counsel must say if "where applicable" also covers quality, condition and date.
- Text: 614.4266(b) puts "where applicable" before a list that ends with quality, condition and date.
- Code: follows the specification. Quality, condition and date are always necessary. Only quantity, species or variety, measure or weight, value and identification can be `not_applicable`.
- Specification: the more restrictive reading. Revision 4 names it as such in CEV-PERSONAL-CONTENT. (CEV-F09 item 1)
Decision (orchestrator, owner direction 2026-12-10): "where applicable" does not cover quality, condition and date. Each personal property evaluation states them.

## Collateral item with no evaluation

Kind: unclear
Status: applied

- Text: 614.4250(a) requires an evaluation. It does not say which other duties fail when there is none.
- Code: the rules about a report or its content are `not_satisfied`, as the specification says. An evaluation that is not written is not a report. The rules about the person and the basis of value are `unable_to_determine`, because there is no recorded person or basis. CEV-EVALUATION-WRITTEN is `not_satisfied`.
- Specification: now gives the outcome of each of these rules for this case.

## Appraiser rules when the need for the appraisal is not known

Kind: unclear
Status: open

- Text: for CEV-APPRAISAL-REQUIRED, not a regulation question. For CEV-APPRAISER-INDEPENDENCE it is one: 614.4255(c) starts "Except as provided in § 614.4260(c)" and is for the primary security. Whether it applies depends on the need for the appraisal and on `primary_security`. (CEV-F03)
- Code: CEV-APPRAISER-LICENSED, CEV-APPRAISER-CERTIFIED and CEV-APPRAISER-INTERSTATE are `unable_to_determine`. CEV-APPRAISER-INDEPENDENCE keeps a recorded failure as `not_satisfied` also when it is not known that the rule applies (probes P3a and P3b). A later step changes this. When the State of the property or of the credential is not recorded, CEV-APPRAISER-INTERSTATE is `unable_to_determine`.
- Specification: revision 4 states that a recorded lending role, a recorded part in the credit decision and a missing qualification give `unable_to_determine` when CEV-APPRAISAL-REQUIRED is `unable_to_determine` or `primary_security` is not recorded. A recorded interest stays `not_satisfied` when the item is recorded as the primary security, because 614.4255(a)(1) or 614.4255(c) bars it in each case. CEV-EVALUATOR-INTEREST also reports it.
Decision (plan author, 2026-12-12; counsel must confirm): the rule leaves a recorded interest as `not_satisfied` only for an item that is recorded as the primary security. With `primary_security` not recorded, the interest is `unable_to_determine` in this rule.

## Staff evaluator of another institution as fee appraiser

Kind: gap
Status: applied

- Text: 614.4240(h) lets a staff evaluator of another System institution be a fee appraiser only if that institution is not under joint management with the contracting institution.
- Code: no code yet.
- Specification: no requirement. The case records whether the evaluator is a fee appraiser.
Answer (closed in plan `regaudit-cev`, step `s01-issues`, 2026-12-12): the text answers the question. Under joint management, the person is not a fee appraiser. The case records `fee_appraiser` as a fact, and a later step puts this sentence in the schema description of `fee_appraiser`. A fee appraiser is also not an employee of the contracting institution, so `fee_appraiser: true` with `is_officer_or_employee: true` is a contradiction. Counsel confirms this answer.

## Guidance that the pack does not pin

Kind: gap
Status: deferred

- Text: the entries below use three documents that the rule pack does not pin. The pinned text decides where it differs from them.
  1. The FCA proposed rule 86 FR 27308 (2021-05-20): https://www.govinfo.gov/content/pkg/FR-2021-05-20/html/2021-10200.htm. It is a proposed rule. No final rule was found.
  2. The FCA questions on collateral evaluations (page updated 2026-03-05): https://www.fca.gov/bank-oversight/guidance-faqs/collateral-evaluations.
  3. Attachment 2 to those questions: https://www.fca.gov/template-fca/download/BusinessLoanAppraisalExemption.pdf.
- Code: no code yet.
- Specification: no requirement. The agent has no web access, so it does not cite these documents. Counsel confirms each reading that rests on them.

## CEV-APPRAISER-INDEPENDENCE and the credit decision role

Kind: unclear
Status: open

- Question: is an appraiser who is recorded with a part in the credit decision engaged in the credit decision process under 12 CFR 614.4255(c), so that the internal controls of 614.4255(b) do not permit the dual role for the primary security? (CEV-F01)
- Text: 614.4255(c) says that an evaluation of real property that is the primary security shall be performed by a qualified real estate appraiser who "is not engaged in the marketing, lending, collection, or credit decision processes" of the institution. Its only exception is 614.4260(c). Paragraph (c) has no exception for paragraph (b).
- Code: the case has two facts for one thing. `part_in_credit_decision` feeds CEV-OFFICER-ROLE, and `in_marketing_lending_collection_or_credit` feeds CEV-APPRAISER-INDEPENDENCE. The evaluator does not connect them. For real property that is the primary security, a person with a part in the credit decision gets `Compliant`. A later step changes this.
- Specification: revision 4 states that an evaluator who is recorded with a part in the credit decision is engaged in the credit decision process, and the outcome of CEV-APPRAISER-INDEPENDENCE is `not_satisfied` (probe P1). CEV-OFFICER-ROLE and CEV-DIRECTOR-ROLE read class 1 only. The code follows in a later step (status stays `open` until then).
Decision (question 1 of plan `regaudit-cev`, decided by the plan author for the owner on 2026-12-11; counsel must confirm): yes. CEV-APPRAISER-INDEPENDENCE gives `not_satisfied` and the result is Non-Compliant. For real property that is the primary security and is not exempt, 614.4255(c) decides, and 614.4255(b) gives no exception to it.
- Basis: (1) https://www.govinfo.gov/content/pkg/FR-1994-09-12/html/94-22220.htm - 59 FR 46725 prints 614.4255(c), equal to the pinned text. Its only exception is 614.4260(c). (2) https://www.govinfo.gov/content/pkg/FR-1994-09-12/html/94-22220.htm - the preamble says that exempt business loan evaluations "will not necessitate the use of a State-sanctioned appraiser or compliance with the functional independence requirements". (3) https://www.fca.gov/bank-oversight/guidance-faqs/collateral-evaluations - FCA question 22 (page updated 2026-03-05): the rules apply to a person who "has loan approval authority, or participates in the institution's loan committee decisions or other credit decision process". (4) https://www.govinfo.gov/content/pkg/FR-2006-11-08/html/E6-18841.htm - 71 FR 65383, preamble: 614.4255 "prohibits persons performing a collateral evaluation from involvement in credit decisions". Sources (1) and (2) are pinned in the pack (`fr-59-46725.htm`). Sources (3) and (4) are not pinned.
- Confidence: high.
- Note: counsel confirms that 614.4255(b) gives no exception to 614.4255(c). FCA question 21 states the permission of (b) with no property class.

## Abundance of caution

Kind: unclear
Status: open

- Question: do the abundance of caution facts move from the case to each real property item, and does a statutorily required lien defeat the exception? (CEV-F02)
- Text: 614.4240(a) defines abundance of caution as collateral taken in circumstances in which "(1) It is not required by statute, regulation, or the institution's policies". 614.4260(c)(3) applies to "real property exempted under paragraph (c)".
- Code: the exception is met when the case facts `lien_taken_in_abundance_of_caution` and `five_credit_factors_support_without_real_estate` are true. The evaluator does not test them against `lien_statutorily_required` of the item. One case flag exempts all real property items. Evaluator 0.1.1 changes this: each real property item records `lien_taken_in_abundance_of_caution`, and a statutorily required lien does not meet the exception.
- Specification: revision 4 adds the quote of 614.4240(a) and the quote of 614.4260(a) to CEV-APPRAISAL-REQUIRED. Exception 3 is met only when the item records `lien_taken_in_abundance_of_caution: true` and `lien_statutorily_required: false`, and the case records `five_credit_factors_support_without_real_estate: true`. A fact that is not recorded does not meet it. An exempt real property item meets exception 3 or 4. The rule is `does_not_apply` only when each real property item is exempt. CEV-APPRAISER-LICENSED, CEV-APPRAISER-CERTIFIED, CEV-APPRAISER-INTERSTATE and CEV-APPRAISER-INDEPENDENCE read only the items that are not exempt. CEV-EXCEPTION-DOCUMENTED applies to an exempt item with no appraisal. The code and the schema follow in a later step (status stays `open` until then).
- FCA reading (86 FR 27308, not pinned): the first lien of a long-term real estate loan is statutorily required. A loan of that kind does not meet exception 3 for that lien. The specification does not cite this document. The item fact `lien_statutorily_required` carries the reading, and counsel confirms it.
Decision (question 3 of plan `regaudit-cev`, decided by the plan author for the owner on 2026-12-11; counsel must confirm): yes for the lien fact. Each real property item records `lien_taken_in_abundance_of_caution`. The credit factor fact stays on the case and is read without each such item. A statutorily required lien, or a fact that is not recorded, does not meet exception 3. When another item makes an appraisal necessary, an exempt item needs only a valuation.
- Basis: (1) https://www.govinfo.gov/content/pkg/FR-1994-09-12/html/94-22220.htm - 59 FR 46725 prints 614.4260(a) and (c)(3), equal to the pinned text: "real property exempted under paragraph (c)" and "without considering the subject real estate". The exception is about one property. (2) https://www.govinfo.gov/content/pkg/FR-2021-05-20/html/2021-10200.htm - 86 FR 27308, proposed rule: "some or all of the real estate is taken out of an abundance of caution"; "All other real estate security must be appraised". (3) https://www.govinfo.gov/content/pkg/FR-2021-05-20/html/2021-10200.htm - the same preamble: "The System cannot use this exception for loans made under the authorities of Title I of the Act because those loans require a first lien". (4) https://www.fca.gov/bank-oversight/guidance-faqs/collateral-evaluations - FCA question 12: would the same decision have been made "if the real property had not been offered as collateral? If so, the abundance of caution exemption can be applied". Source (1) is pinned in the pack. Sources (2), (3) and (4) are not pinned.
- Confidence: medium.
- Note: counsel confirms the reading for a loan with exempt and not exempt real property. It rests on the words "real property exempted" of 614.4260(a) and on a proposed rule (86 FR 27308, 2021-05-20) for which no final rule was found.

## Lease of real property and pool of loans

Kind: gap
Status: open

- Question: how does the regime read the transaction value of a lease of real property and of a pool of loans? (CEV-F05)
- Text: 614.4240(u)(2) gives, for sales, leases, purchases, investments in, or exchanges of real property, "the market value of the property interest involved". 614.4240(u)(3) gives, for pools of loans or interests in real property, the transaction value of the individual loans or the market value of the real property interests in the pool.
- Code: the case carries one `transaction_value`, the amount of the loan. For a lease with real property collateral the evaluator tests the lease amount against the thresholds. A later step changes this.
- Specification: revision 4 quotes 614.4240(u)(1), (u)(2) and (u)(3) in CEV-APPRAISAL-REQUIRED. "Terms and order of the rules" defines the transaction value of a loan as (u)(1). For a lease with real property collateral CEV-APPRAISAL-REQUIRED is `unable_to_determine`, because the case does not carry the market value of the property interest. "Out of scope" lists pools of loans. The code and the schema follow in a later step (status stays `open` until then).
Decision (question 4 of plan `regaudit-cev`, owner accepted the default on 2026-12-11; counsel must confirm): CEV-APPRAISAL-REQUIRED gives `unable_to_determine` for a lease with real property collateral, because the case does not carry the market value of the property interest. Pools of loans go under "Out of scope" of the specification.

## Cites of CEV-APPRAISAL-REQUIRED, CEV-EXCEPTION-DOCUMENTED and CEV-FEE-APPRAISER-ENGAGEMENT

Kind: unclear
Status: applied

- Text: 614.4260(c)(5) holds the subsequent loan exception. 614.4260(c)(6)-(7) hold the purchase and guarantee exceptions. 614.4260(c) and 614.4255(d) each state two duties in two sentences.
- Code: the catalog prints the cites that the specification gives. A later step changes the catalog.
- Specification: revision 4 gives the cite "12 CFR 614.4260(c)(5)" to the quote of (c)(5). CEV-EXCEPTION-DOCUMENTED and CEV-FEE-APPRAISER-ENGAGEMENT each have one authority with one cite and one quote that holds both sentences of the pair. (CEV-F07 items 1 and 2)
Answer (closed in plan `regaudit-cev`, step `s04-transaction-terms`, 2026-12-12): a cite names the paragraph that its quote holds, and one cite has one authority.

## CEV-REPORT-ANALYSIS and a subject that is not appropriate

Kind: unclear
Status: open

- Question: does a report need a reason when it leaves out a subject of 614.4250(a)(6) as not appropriate? (CEV-F09 item 2)
- Text: 614.4250(a)(6) says "Analyze and report, as appropriate". The text does not ask the report to give a reason.
- Code: the schema value is `not_appropriate_with_reason`. A report that leaves out a subject with no reason can only be recorded as `absent`, which is `not_satisfied`. A later step changes this.
- Specification: revision 4 says that a subject that the report leaves out as not appropriate counts as present, also with no reason. The code and the schema follow in a later step (status stays `open` until then).
Decision (question 6 of plan `regaudit-cev`, owner accepted the default on 2026-12-11; counsel must confirm): no reason is needed. The schema gets a value `not_appropriate` with no reason, and it gives `satisfied`.

## CEV-MARKET-VALUE and one applicable approach

Kind: unclear
Status: open

- Question: does a report with one applicable approach need a reconciliation? (CEV-F09 item 3)
- Text: 614.4265(b)(3) says that the appraisal "Reconciles the market values of the applicable approaches". With one applicable approach there is nothing to reconcile.
- Code: `values_reconciled` is a boolean with no value for "not applicable". A value `false` gives `not_satisfied`. A later step changes this.
- Specification: revision 4 says that with one applicable approach no reconciliation is necessary. The code and the schema follow in a later step (status stays `open` until then).
Decision (question 6 of plan `regaudit-cev`, owner accepted the default on 2026-12-11; counsel must confirm): no reconciliation is needed. The schema records a case of one applicable approach, and it gives `satisfied`.

## Date of value of an evaluation report

Kind: gap
Status: open

- Question: is a date of value a required item of each evaluation report? (CEV-F06)
- Text: 614.4240(b) says that an appraisal sets forth "an opinion as to the market value of an adequately described property as of a specific date(s)". 614.4240(w) says that a valuation estimates a value "as of a given date". 614.4250(a) requires an evaluation that is identified as one of the two.
- Code: the evaluator reads a date only in a personal property evaluation (614.4266(b)). A real property appraisal with no date of value can be `Compliant`. A later step adds the fact `value_date_stated`.
- Specification: revision 4 reads a fifth item in CEV-REPORT-DESCRIPTION, the date of value, with quotes of 614.4240(b) and (w). A report with no date of value is `not_satisfied`. The age of an evaluation stays out of scope (see "Institution policies and standards"). The code, the schema, the sample loan and the fixture follow in a later step (status stays `open` until then).
Decision (question 5 of plan `regaudit-cev`, owner accepted the default on 2026-12-11; counsel must confirm): yes. The date of value is part of what an appraisal and a valuation are.

## Result mapping and suite convention S-1

Kind: gap
Status: open

- Question: how do the rule outcomes map to the classification, the status and the compliance result when the coverage or a deciding fact is not known?
- Text: no regulation text. This is suite convention S-1 (`plans/regaudit/reference/owner-decisions.md`).
- Code: not checked in this step. A later step must make the evaluator follow the mapping.
- Specification: revision 4 adds the section "Result mapping". It states S-1, and it states that S-3 does not apply, because no requirement has the mark P or S. The specification had no mapping before, so no old mapping changes.

## Business loan to an individual engaged in farming

Kind: unclear
Status: open

- Question: is a loan to an individual engaged in a farming enterprise a business loan under 12 CFR 614.4240(e), also when its purpose is a consumer purpose? (CEV-F11)
- Text: 614.4240(e) says that a business loan is a loan "to any corporation, ... sole proprietorship, or other business entity (including entities and individuals engaged in farming enterprises)". The words name the borrower and not the purpose. 614.4260(c)(2) is the exception for a business loan.
- Code: the case records `business_loan` as a fact. The sample loan records `false` for borrowers who are individuals engaged in farming. With `true`, exception 2 is met and CEV-APPRAISAL-REQUIRED changes from `applies` to `does_not_apply`.
- Specification: revision 4 quotes 614.4240(e) and the purpose sentence of 59 FR 46725 in CEV-APPRAISAL-REQUIRED. `business_loan` is true only when the borrower is named in 614.4240(e) and the credit finances a farming enterprise or another business activity. A consumer purpose (personal, family or household, also a rural home) is not a business loan. The specification names this as the more restrictive reading. A `business_loan` fact that is not recorded does not meet exception 2. The schema description and the sample loan follow in a later step (status stays `open` until then).
Decision (question 7 of plan `regaudit-cev`, decided by the plan author for the owner on 2026-12-11; counsel must confirm): yes when the credit finances the farming enterprise or another business activity of the borrower. No when the credit has a consumer purpose (personal, family or household, also a rural home): exception 2 is then not met. The specification names this as the more restrictive reading. A `business_loan` fact that is not recorded does not meet exception 2.
- Basis: (1) https://www.govinfo.gov/content/pkg/FR-1994-09-12/html/94-22220.htm - 59 FR 46725, preamble IV.B: the exemption is for businesses with operational risk. It "is not intended to ease credit requirements for real estate investors or passive landowners". (2) https://www.govinfo.gov/content/pkg/FR-2021-05-20/html/2021-10200.htm - 86 FR 27308, proposed rule, on rural home loans: "a loan made to finance one of these homes would not be a business loan or a commercial transaction". (3) https://www.govinfo.gov/content/pkg/FR-2006-11-08/html/E6-18841.htm - 71 FR 65383, preamble: 614.4260(b)(1) requires "appraisals by a state-certified or licensed appraiser for non-business loan transactions over $250,000". (4) https://www.fca.gov/template-fca/download/BusinessLoanAppraisalExemption.pdf - FCA attachment 2 to the questions on collateral evaluations: a loan qualifies because "a bona fide farming enterprise subject to operational risk will be conducted on the property". Source (1) is pinned in the pack. Sources (2), (3) and (4) are not pinned.
- Confidence: medium.
- Note: counsel confirms that the purpose of the credit decides, and not only the kind of borrower. The words of 614.4240(e) name only the borrower.

## Qualification of an evaluator and 12 CFR 614.4267

Kind: gap
Status: open

- Question: what does 12 CFR 614.4267 add to the rules for one loan file? (CEV-F04, CEV-F07 item 6)
- Text: 614.4267(b) says that an evaluator "may not be considered competent solely by virtue of being certified, licensed, or accredited". The decision on competency rests on "experience and educational background as they relate to the particular evaluation assignment". 614.4267(a) says that a State certified or State licensed appraiser may not be excluded from an assignment solely because of membership or lack of membership in an appraisal organization.
- Code: CEV-EVALUATOR-QUALIFIED reads the case fact `qualified_for_property_type` and does not take a credential as qualification. The schema description, the catalog cite and the prompt follow in a later step.
- Specification: revision 4 lists 614.4267 as a pinned source. CEV-EVALUATOR-QUALIFIED cites 614.4260(a) first and quotes 614.4267(b). It states that a State license or certificate alone is not qualification. No requirement cites 614.4245(a)(3) first, because that paragraph is a duty of the board to adopt policies. 614.4267(a), the selection of appraisers, is under "Out of scope", because one loan file cannot show it.
- Status stays `open` until the schema, the catalog and the prompt follow.

## Evaluation kind not identified

Kind: gap
Status: open

- Question: what does CEV-APPRAISER-LICENSED give when the kind of an evaluation is `not_identified`, and how many evaluations does the case hold? (CEV-F14 items 1 and 6)
- Code: `evaluation.kind: "not_identified"` gives CEV-APPRAISER-LICENSED `not_satisfied`. The schema holds one evaluation for each collateral item.
- Specification: revision 4 adds the case `not_identified` to `not_satisfied` of CEV-APPRAISER-LICENSED. "Terms and order of the rules" states that the case holds one evaluation for each collateral item. The code already agrees, so no code change is needed.
- Status stays `open` until a later step checks the catalog text.
