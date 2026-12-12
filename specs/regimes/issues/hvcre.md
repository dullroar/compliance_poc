---
gist: "Read me when: you change the HVCRE evaluator or its specification and you want the differences between the pinned text, the code and the template catalog."
---

# HVCRE - issues

The code step applies each entry with `Status: open`. An entry with `Status: deferred` needs a decision of a person or is out of scope. The code does not change for it.

## HVCRE-DEFINITION security by real property

Kind: gap
Status: applied

The text (paragraph (1)) starts with "A credit facility secured by land or improved real property". The code tests only the three prongs. The specification also tests the security. The code step adds a fact for it (`secured_by_land_or_improved_real_property`). A recorded false gives `does_not_apply`. A fact that is not recorded gives `unable_to_determine`.

## HVCRE-RECLASSIFIED conditions

Kind: error
Status: applied

The text (paragraph (6)) permits reclassification only upon substantial completion and sufficient cash flow. The code accepts the flag `reclassified_to_non_hvcre` alone and gives `applies`. The specification requires the two conditions. The code step adds a fact for substantial completion (`development_substantially_complete`). It uses `property.cash_flow_sufficient_for_permanent` for the cash flow.

## HVCRE-RECLASSIFIED classification when a condition is not recorded

Kind: unclear
Status: applied

The text does not say how to classify a facility that the institution reclassified when the file does not show a condition. The specification uses the more restrictive reading: the facility is not treated as reclassified, and without an exclusion it is not classified more favorably than Potential HVCRE. A reviewer must confirm the reading.

## HVCRE-RECLASSIFIED not recorded and the definition is not met

Kind: contradiction
Status: applied

Decision of step e02: the text decides it. Only an HVCRE exposure can be reclassified, and a facility that does not meet the definition is not one. The code now gives Non-HVCRE, and the specification says so in "Scope".

The question as it was recorded:

The specification says in `HVCRE-DEFINITION` and in the scope that a facility that does not meet the definition is Non-HVCRE. It says in `HVCRE-RECLASSIFIED` that a facility with an `unable_to_determine` reclassification and no exclusion is not classified more favorably than Potential HVCRE. Both sentences apply to a facility with a recorded false part of the definition. The code builds the more restrictive reading: the evaluator decides the exclusions, and without one that applies the facility is Potential HVCRE and needs review. A person must confirm the reading.

## HVCRE-EXCL-RESIDENTIAL land improvements not recorded

Kind: error
Status: applied

The text (paragraph (2)(i)(A)) says that a facility that solely finances land improvements does not qualify. The code reads `property.finances_only_land_improvements` as false when it is not recorded, and can give `applies`. The specification gives `unable_to_determine`.

## HVCRE-EXCL-AGRICULTURAL farm construction not recorded

Kind: error
Status: applied

The text (paragraph (2)(i)(C)) says that the exclusion does not apply to loans for farm property construction and land development. The code reads `property.farm_property_construction_or_land_development` as false when it is not recorded, and can give `applies`. The specification gives `unable_to_determine`.

## HVCRE-EXCL-AGRICULTURAL aquatic operations

Kind: gap
Status: applied

The text also includes real estate used as an integral part of an aquatic operation, and producers and harvesters of aquatic products. The messages and the catalog entry of the code name only farmers, ranchers and producers. The code step names aquatic operations in the messages and the catalog entry. The fact `property.agricultural_land_bona_fide_farmer` covers the two cases.

## HVCRE-EXCL-AGRICULTURAL sections that are not pinned

Kind: gap
Status: open

The text refers to 12 CFR 619.9025 (agricultural land) and 613.3000 (eligible borrowers). The pack did not pin them. The case supplies the one fact `property.agricultural_land_bona_fide_farmer`, and the evaluator does not test those definitions. That one fact holds three conditions of the text and goes to the customer.

Fix (audit "Known issues review"): split the fact into three supplied facts: the land (agricultural land or aquatic real estate), the agricultural or aquatic needs, and the bona fide farmer status under 12 CFR 613.3000. The pack now pins 12 CFR 619.9025 and 613.3000. The catalog routes the facts to `refer` (HVCRE-F05). Decided by the plan author for the owner on 2026-12-11 (plan decision 4); counsel must confirm.

Specification (step s06): the section "Facts of the case" defines three supplied facts: `property.agricultural_or_aquatic_land`, `property.agricultural_or_aquatic_needs` and `property.bona_fide_farmer`. The old fact `property.agricultural_land_bona_fide_farmer` is replaced. HVCRE-EXCL-AGRICULTURAL cites 12 CFR 619.9025 and 12 CFR 613.3000 with their quotes. The evaluator, the schema and the catalog change in steps e06, e07 and c01. Open for counsel: the evaluator does not test the three definitions. The case supplies each fact. The pinned 12 CFR 613.3000(a)(1) defines a bona fide farmer or rancher only. The aquatic producer or harvester is defined in paragraph (a)(4) of the same section.

## HVCRE-EXCL-AGRICULTURAL bona fide farmer and the eligibility result

Kind: gap
Status: open

The bona fide farmer fact of the case and the `elig` result can differ. Plan `regaudit-auditor` builds the comparison in stage 2 (rule `AUD-FARMER-HVCRE`). This regime does not compare them.

## HVCRE-EXCL-EXISTING-INCOME and HVCRE-EXCL-EXISTING-IMPROVEMENTS mortgage

Kind: gap
Status: applied

The text (paragraphs (2)(ii) and (2)(iii)) requires that a mortgage on the property secures the property. The code has no fact for the mortgage. The code step adds one (`property.secured_by_mortgage_on_property`). A fact that is not recorded gives `unable_to_determine`.

## HVCRE-EXCL-CAPITAL commercial real property project

Kind: gap
Status: applied

The text (paragraph (2)(iv)) applies to commercial real property projects. The code does not test this. The code step adds a fact (`property.commercial_real_property_project`). A fact that is not recorded gives `unable_to_determine`.

## HVCRE-EXCL-CAPITAL source of the loan-to-value limit

Kind: gap
Status: applied

Appendix A is not pinned, so the case supplies the limit. The code accepts a limit without `capital.ltv_limit_source`. The specification requires the source, because a limit without a source cannot show that it is the Appendix A limit. A ratio that is more than the supplied limit still fails the test when the source is not recorded. That is the more restrictive result.

## HVCRE-EXCL-CAPITAL use of the as-is value

Kind: unclear
Status: applied

The text permits the "as is" appraisal only where an "as completed" value appraisal is not available. The code uses the as-is value each time the as-completed value is not recorded. A value that is not recorded can be available. The specification uses the more restrictive reading: the case must record that the as-completed value is not available (`capital.as_completed_value_not_available`). If it does not, the outcome is `unable_to_determine`.

## HVCRE-EXCL-CAPITAL appraisal and evaluation rules

Kind: gap
Status: open

The text refers to 12 CFR 614.4260(c) (evaluations in lieu of appraisals) and subpart F of part 614 (appraisal standards). The pack did not pin them. The evaluator does not test how the value was made, so the exclusion can apply on a value from an evaluation that the text does not allow.

Fix (audit "Known issues review"): add supplied facts for the basis of the value (appraisal or evaluation) and for the 12 CFR 614.4260(c) permission. A fact that is not recorded gives `unable_to_determine`. The pack now pins 12 CFR 614.4260. Decided by the plan author for the owner on 2026-12-11 (plan decision 5); counsel must confirm.

Specification (step s05): HVCRE-EXCL-CAPITAL adds the facts `capital.value_basis` (`appraisal` or `evaluation`) and `capital.evaluation_permitted_by_614_4260c`. An evaluation with a permission recorded as false is `does_not_apply`. Applied in step e05 (evaluator 0.7.0): a value basis or a permission that is not recorded gives `unable_to_determine`, and the record shows the basis. Open for counsel: the permission is a supplied fact, because paragraph (c) lists seven conditions that the case does not hold. The evaluator does not test them.

## HVCRE-EXCL-CAPITAL Appendix A limit

Kind: gap
Status: applied

Applied in step e04 (evaluator 0.6.0): the evaluator takes the limit from Table A in `thresholds.yaml` by `capital.loan_category`, and the record shows the category, the limit used and its source. The fields `ltv_limit` and `ltv_limit_source` left the input schema.

The pack did not pin Appendix A to part 628. The evaluator cannot check the value of the supplied limit. Any supplied limit is accepted: `ltv_ratio: 99` with `ltv_limit: 100` and a source gives `HVCRE-EXCL-CAPITAL applies`, but the appendix has six categories (65, 75, 80, 85, 85, 85 percent) and no such limit.

Fix (audit "Known issues review"): pin the appendix (source note "as amended at 91 FR 3029, Jan. 26, 2026"; the pack now pins it). Add a fact for the loan category. Take the limit from the pinned table, or check the supplied limit against it. For a loan that funds more than one phase, use "the limit applicable to the final phase". Decided by the plan author for the owner on 2026-12-11 (plan decision 3); counsel must confirm.

Specification (step s05): HVCRE-EXCL-CAPITAL takes the limit from Table A by the fact `capital.loan_category` (six categories), with the category of the final phase for a multi-phase loan. A category that is not recorded gives `unable_to_determine`. A ratio above the table limit gives `does_not_apply`. The record carries the category, the limit used and its source. The supplied limit is no longer an input, and the line about it is removed from "Out of scope". The evaluator change stays open for step e04. Open for counsel: footnote 2 of Table A (private mortgage insurance above 85 percent, and the 97 percent limit for a government guarantee) is not modeled. The evaluator uses 85 percent for the owner-occupied category, which is the more restrictive reading.

## Template catalog and old specification

Kind: unclear
Status: applied

The catalog entries give one citation for each rule. Several requirements have more than one authority. The code step sets each catalog `cite` to the citations of the requirement, and changes each catalog `requirement` text to agree with the specification. The file `specs/hvcre.md` names sources, such as an FCA decision tree, that the pack does not pin. This specification does not use them.

## HVCRE-RECLASSIFIED recorded reclassification with a failed condition (HVCRE-F01)

Kind: error
Status: open

Question: what is the result when the case records a reclassification and a failed condition of paragraph (6)? Today the result is HVCRE / Determined / Compliant with no finding. A condition that is not recorded gives a finding, so a recorded failure is treated better than a missing fact.

Decision: Non-Compliant, classification HVCRE, status Determined. The message names the failed condition. Paragraph (6) permits the reclassification only upon both conditions, and 12 CFR 628.32(j) gives an HVCRE exposure the 150 percent risk weight.

Basis:
1. https://www.ecfr.gov/api/versioner/v1/full/2026-10-07/title-12.xml?part=628&section=628.2 - the pinned text, paragraph (6): "a System institution may reclassify an HVCRE exposure as a non-HVCRE exposure upon" substantial completion and sufficient cash flow.
2. https://www.govinfo.gov/content/pkg/FR-2024-04-10/html/2024-07060.htm - 89 FR 25117, 25130, 12 CFR 628.32(j) as adopted: "A System institution must assign a 150-percent risk weight to an HVCRE exposure."
3. https://www.govinfo.gov/content/pkg/FR-2024-04-10/html/2024-07060.htm - preamble II.C.3: the institution "would be allowed to reclassify" when completion "has occurred" and the cash flow "covered the debt service and expenses".
4. https://www.fca.gov/bank-oversight/guidance-faqs/risk-weighting-hvcre-exposures - FCA page of questions and answers: "You should ensure that your decisions are well-supported and that you can provide appropriate documentation if requested during supervisory review."

Confidence: medium. Counsel confirms that a recorded reclassification with a failed condition is a violation and not only an error of the record, because the case does not hold the risk weight that the institution assigned.

Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

Specification (step s02): the new requirement HVCRE-RECLASS-CONDITIONS (mark V) states the four cases of the two conditions. The second authority is 12 CFR 628.32(j) as adopted, page 25130 of the pinned 89 FR 25117. HVCRE-RECLASSIFIED keeps the classification. The evaluator change stays open for step e01.

## HVCRE-SCOPE compliance result of each classification (HVCRE-F03)

Kind: unclear
Status: open

Question: which compliance result does each classification of a definition get? The regulation is a definition and holds no duty that a facility can comply with. The case holds no fact for the risk weight that the institution assigned.

Accepted answer: Not Applicable when HVCRE-EFFECTIVE or HVCRE-DEFINITION is `does_not_apply`. A determined HVCRE, and a Non-HVCRE by exclusion or by reclassification, stay Compliant. The specification states that Compliant means "the classification is determined and no recorded fact contradicts the text". The owner accepted this default on 2026-12-11. Counsel must confirm.

## HVCRE-SCOPE exclusions when the definition is not recorded (HVCRE-F02)

Kind: error
Status: open

The exclusions of paragraph (2) do not depend on the result of paragraph (1). For example, a loan of less than $500,000 is not an HVCRE exposure, whatever the definition facts are. The evaluator stops before the exclusions when a part of the definition is not recorded, and gives Unable To Determine. On the path with an undecided reclassification the exclusions do run, so the paths differ.

Fix: the specification says in "Scope" that the exclusions are decided when the definition is `applies` or `unable_to_determine`. An exclusion that applies gives Non-HVCRE. Without one, an unknown definition stays Unable To Determine. This is the pinned text, not a decision of a person.

## HVCRE-EXCL-AGRICULTURAL "and" read as "or" (HVCRE-F13)

Kind: unclear
Status: open

Question: paragraph (2)(i)(C) says that the exclusion "does not apply to loans for farm property construction and land development purposes". Does each purpose alone defeat the exclusion?

Decision: "and" means "or". Each of the two purposes alone defeats the agricultural exclusion. The specification defines each in the words of the preamble. This is the more restrictive reading.

Basis:
1. https://www.govinfo.gov/content/pkg/FR-2024-04-10/html/2024-07060.htm - 89 FR 25117, 25122, the FCA restates the sentence with "or" and defines both purposes: "It did not apply to loans for farm property construction or land development purposes."
2. https://www.govinfo.gov/content/pkg/FR-2019-12-13/html/2019-26544.htm - 84 FR 68019, the banking agencies (secondary): farmland "excludes loans for farm property construction and land development purposes".

Confidence: high. Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

Specification (step s06): HVCRE-EXCL-AGRICULTURAL adds an authority from the pinned 89 FR 25117 (page 25122) with the two sentences that define the two purposes. The fact `property.farm_property_construction_or_land_development` is defined in those words. The preamble also says that "construction" includes additions, alterations and the demolition of existing structures to make way for new structures. Three examples of the pinned FCA page are policy notes of that fact: center pivot irrigation is not land development; new vines are crop production; a demolition with no new structure keeps the exclusion. The examples are FCA guidance, not regulation text.

## HVCRE-EXCL-CAPITAL paragraph (5) quote and the appraisal "in connection with" the credit (HVCRE-F10)

Kind: error
Status: applied

The quote of paragraph (5) stopped before the last condition of the sentence. The text ties the appraised value of contributed real property to the standards of subpart F of part 614 "in connection with the extension of the credit facility or loan to such borrower". Step s06 extends the quote to the end of the sentence and adds the condition to the definition of `capital.contributions.contributed_real_property_appraised`. The evaluator does not test it. The case supplies the value. An old appraisal or a purchase price is not that value.

## HVCRE-EFFECTIVE day a loan is made and material change (HVCRE-F13)

Kind: unclear
Status: open

Question: paragraph (3) says "any loan made prior to January 1, 2025". What does "made" mean for a loan that was renewed or refinanced after that date?

Decision: a loan is made on the day it closes, so a refinancing by a new loan has its own date. A loan that closed before the date is a new exposure when a later modification or project alteration materially changes the underwriting. When the case does not record that fact (`material_change_after_closing`), the date rule is `unable_to_determine`.

Basis:
1. https://www.govinfo.gov/content/pkg/FR-2024-04-10/html/2024-07060.htm - 89 FR 25117, 25128, after a material change "the institution must treat the loan as a new exposure and reevaluate the exposure to determine whether or not it is an HVCRE exposure".
2. https://www.fca.gov/bank-oversight/guidance-faqs/risk-weighting-hvcre-exposures - FCA page of questions and answers (updated 2026-03-05): "A loan is considered to be made when it closes."

Confidence: high. Counsel confirms that a renewal or an extension with no other change is not a material change of the underwriting. The plan leaves that judgment to the recorded fact.

Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

## HVCRE-IMPLEMENTATION implementation date 2026-01-01 (HVCRE-F13)

Kind: unclear
Status: open

Question: which date starts the HVCRE treatment: January 1, 2025 of paragraph (3), or the implementation date January 1, 2026 that the FCA announced?

Decision: both are tested. HVCRE-EFFECTIVE keeps 2025-01-01 from the text (mark V). A new requirement HVCRE-IMPLEMENTATION (basis `institution_policy`, mark P) adopts the FCA informational memorandum of 2024-10-16. An exposure made before 2026-01-01 is Non-HVCRE with the result Not Applicable, and the record shows that the basis is FCA guidance. The FCA date is a policy value, not regulation text.

The FCA informational memorandum of 2024-10-16 is a PDF that was not fetched: https://ww3.fca.gov/readingrm/infomemo/Lists/InformationMemorandums/Attachments/303/ImplementationDateHVCREFinalRuleInfoMemo.pdf The FCA page of questions and answers reports it.

Basis:
1. https://www.fca.gov/bank-oversight/guidance-faqs/risk-weighting-hvcre-exposures - FCA page (updated 2026-03-05): "The final rule is effective Jan. 1, 2025, but we extended the implementation date until Jan. 1, 2026".
2. The same page, on paragraph (3): "Only loans made after the implementation date of this rule are subject to the HVCRE risk-weighting requirements."
3. https://www.ecfr.gov/api/versioner/v1/full/2026-10-07/title-12.xml?part=628&section=628.2 - the pinned text was not amended: "An HVCRE exposure does not include any loan made prior to January 1, 2025."
4. https://www.govinfo.gov/content/pkg/FR-2026-01-26/html/2026-01368.htm - 91 FR 3027, the only later FCA rule that names HVCRE, changes Appendix A only: "FCA is correcting a mistake in the printing of part 628, Appendix A, Table A."

Confidence: medium. Counsel confirms that the memorandum defers paragraph (3) for a loan made in 2025. With the answer "text only" the requirement HVCRE-IMPLEMENTATION is removed.

Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

## HVCRE pack value files and their type (HVCRE-F15)

Kind: unclear
Status: open

Question: do the pack value files that hold regulatory numbers keep the type `institution_policy`?

Decision: no. Suite convention S-4 decides the type. `thresholds.yaml` holds only values that 12 CFR 628.2 and Appendix A print, so its type is `reference_data` and its citation names the paragraphs. The FCA implementation date is guidance, so it goes into a separate pack file with the type `institution_policy`.

Basis: https://www.ecfr.gov/api/versioner/v1/full/2026-10-07/title-12.xml?part=628&section=628.2 - the pinned text prints each of the four values: "at least 50 percent", "at least 15 percent", "less than $500,000", "prior to January 1, 2025".

Confidence: high. Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

## HVCRE-SCOPE a number fact with the value null (HVCRE-F17)

Kind: gap
Status: open

Question: the schema accepts `null` for each boolean fact, but not for `dwelling_percent_of_collateral_value` or a number of `capital`. A caller that sends `null` for an unknown number gets a validation error and no record.

Decision: the specification says in "Scope" that a fact with the value `null` is a fact that is not recorded, for numbers as for booleans. The evaluator and the schema follow it in step e07. This is a rule of the record, not a decision of a person.

## Examiner word limit

Kind: error
Status: applied

A catalog `cite` holds all citations of its requirement, so some examiner paragraphs are longer. The full paragraph of `HVCRE-EXCL-CAPITAL` has up to 108 words. `examiner_limit` in `compliance_mcp/hvcre/regime.yaml` is now 110 words (was 90).
