---
gist: "Read me when: you review the gaps and open questions of the collateral evaluation regime."
---

# CEV regime specification issues

An entry with the status `open` is a change that a later step must make. An entry with the status `deferred` is a duty or a question that this plan does not add to the evaluator.

## No consumer purpose exemption

Kind: unclear
Status: deferred

- Text: the pinned sections have no exemption for an agricultural or business purpose. 12 CFR 614.4250(a) applies when property is taken as security or leased. A "business loan" changes only the need for a State licensed or certified appraisal (614.4260(c)(2)).
- Code: no code yet.
- Specification: CEV-COVERAGE does not read the loan purpose.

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
Status: deferred

- Text: 614.4255(a) covers personal and intangible property and exempt real property. 614.4255(c) covers real property that is the primary security. The text does not state an interest ban for real property that needs an appraisal and is not the primary security, except for fee appraisers (614.4255(d)).
- Code: no code yet.
- Specification: the more restrictive reading. CEV-EVALUATOR-INTEREST applies to all collateral. The quote of 614.4255(a)(1) does not show this extension.

## CEV-DIRECTOR-ROLE

Kind: unclear
Status: deferred

- Text: the director bans of 614.4255(a)(2)-(3) are for personal, intangible and exempt real property.
- Code: no code yet.
- Specification: the more restrictive reading. The rule applies to all collateral. The quote does not show this extension. The same reading applies to CEV-OFFICER-ROLE: 614.4255(b) is an exception for officers and employees, and the specification gives it for each transaction. CEV-APPRAISER-INDEPENDENCE still applies to the primary security.

## CEV-OFFICER-ROLE

Kind: gap
Status: deferred

- Text: 614.4255(b) names the internal control procedures of 12 CFR 618.8430. That section is not pinned.
- Code: no code yet.
- Specification: the case gives, as a fact, whether the procedures require a prior approval or a post-review.

## USPAP and Appraisal Subcommittee facts

Kind: gap
Status: deferred

- Text: 614.4240(s) and (t) define State certified and State licensed appraiser with criteria of the Appraiser Qualification Board and findings of the Appraisal Subcommittee. USPAP is not pinned.
- Code: no code yet.
- Specification: the case gives the credential of the appraiser as a fact. The evaluator does not check these criteria. It does not check an appraisal against USPAP.

## CEV-APPRAISAL-REQUIRED thresholds before the pinned text

Kind: unclear
Status: applied

- Decision needed: counsel must say from which date the thresholds of the pinned text apply.
- Text: the latest amendment note in the pinned sections is 75 FR 35968 of June 24, 2010. The sections give no effective date.
- Code: the threshold record starts on 2010-06-24. For an earlier transaction date, no value is compared. A rule that needs a value is `unable_to_determine` and `transaction_date` is a missing fact.
- Specification: "Terms and order of the rules" states this reading.
Decision (orchestrator, owner direction 2026-12-10): the thresholds apply from 2010-06-24. For an earlier transaction date the evaluator compares no value.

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
- Specification: the more restrictive reading.
Decision (orchestrator, owner direction 2026-12-10): "where applicable" does not cover quality, condition and date. Each personal property evaluation states them.

## Collateral item with no evaluation

Kind: unclear
Status: applied

- Text: 614.4250(a) requires an evaluation. It does not say which other duties fail when there is none.
- Code: the rules about a report or its content are `not_satisfied`, as the specification says. An evaluation that is not written is not a report. The rules about the person and the basis of value are `unable_to_determine`, because there is no recorded person or basis. CEV-EVALUATION-WRITTEN is `not_satisfied`.
- Specification: now gives the outcome of each of these rules for this case.

## Appraiser rules when the need for the appraisal is not known

Kind: unclear
Status: applied

- Text: not a regulation question.
- Code: CEV-APPRAISER-LICENSED, CEV-APPRAISER-CERTIFIED and CEV-APPRAISER-INTERSTATE are `unable_to_determine`. CEV-APPRAISER-INDEPENDENCE keeps a recorded failure as `not_satisfied`. When the State of the property or of the credential is not recorded, CEV-APPRAISER-INTERSTATE is `unable_to_determine`.
- Specification: now states these outcomes.

## Staff evaluator of another institution as fee appraiser

Kind: gap
Status: deferred

- Text: 614.4240(h) lets a staff evaluator of another System institution be a fee appraiser only if that institution is not under joint management with the contracting institution.
- Code: no code yet.
- Specification: no requirement. The case records whether the evaluator is a fee appraiser.
