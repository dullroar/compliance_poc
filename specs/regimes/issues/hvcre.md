---
gist: "Read me when: you change the HVCRE evaluator or its specification and you want the differences between the pinned text, the code and the template catalog."
---

# HVCRE - issues

The code step applies each entry with `Status: open`. An entry with `Status: deferred` needs a decision of a person or is out of scope. The code does not change for it.

## HVCRE-DEFINITION security by real property

Kind: gap
Status: open

The text (paragraph (1)) starts with "A credit facility secured by land or improved real property". The code tests only the three prongs. The specification also tests the security. The code step adds a fact for it (for example `secured_by_land_or_improved_real_property`). A recorded false gives `does_not_apply`. A fact that is not recorded gives `unable_to_determine`.

## HVCRE-RECLASSIFIED conditions

Kind: error
Status: open

The text (paragraph (6)) permits reclassification only upon substantial completion and sufficient cash flow. The code accepts the flag `reclassified_to_non_hvcre` alone and gives `applies`. The specification requires the two conditions. The code step adds a fact for substantial completion. It can use `property.cash_flow_sufficient_for_permanent` for the cash flow.

## HVCRE-RECLASSIFIED classification when a condition is not recorded

Kind: unclear
Status: open

The text does not say how to classify a facility that the institution reclassified when the file does not show a condition. The specification uses the more restrictive reading: the facility is not treated as reclassified, and without an exclusion it is not classified more favorably than Potential HVCRE. A reviewer must confirm the reading.

## HVCRE-EXCL-RESIDENTIAL land improvements not recorded

Kind: error
Status: open

The text (paragraph (2)(i)(A)) says that a facility that solely finances land improvements does not qualify. The code reads `property.finances_only_land_improvements` as false when it is not recorded, and can give `applies`. The specification gives `unable_to_determine`.

## HVCRE-EXCL-AGRICULTURAL farm construction not recorded

Kind: error
Status: open

The text (paragraph (2)(i)(C)) says that the exclusion does not apply to loans for farm property construction and land development. The code reads `property.farm_property_construction_or_land_development` as false when it is not recorded, and can give `applies`. The specification gives `unable_to_determine`.

## HVCRE-EXCL-AGRICULTURAL aquatic operations

Kind: gap
Status: open

The text also includes real estate used as an integral part of an aquatic operation, and producers and harvesters of aquatic products. The messages and the catalog entry of the code name only farmers, ranchers and producers. The code step names aquatic operations in the messages and the catalog entry. The fact `property.agricultural_land_bona_fide_farmer` covers the two cases.

## HVCRE-EXCL-AGRICULTURAL sections that are not pinned

Kind: gap
Status: deferred

The text refers to 12 CFR 619.9025 (agricultural land) and 613.3000 (eligible borrowers). The pack does not pin them. The case supplies the fact, and the evaluator does not test those definitions.

## HVCRE-EXCL-EXISTING-INCOME and HVCRE-EXCL-EXISTING-IMPROVEMENTS mortgage

Kind: gap
Status: open

The text (paragraphs (2)(ii) and (2)(iii)) requires that a mortgage on the property secures the property. The code has no fact for the mortgage. The code step adds one (for example `property.secured_by_mortgage_on_property`). A fact that is not recorded gives `unable_to_determine`.

## HVCRE-EXCL-CAPITAL commercial real property project

Kind: gap
Status: open

The text (paragraph (2)(iv)) applies to commercial real property projects. The code does not test this. The code step adds a fact (for example `property.commercial_real_property_project`). A fact that is not recorded gives `unable_to_determine`.

## HVCRE-EXCL-CAPITAL source of the loan-to-value limit

Kind: gap
Status: open

Appendix A is not pinned, so the case supplies the limit. The code accepts a limit without `capital.ltv_limit_source`. The specification requires the source, because a limit without a source cannot show that it is the Appendix A limit.

## HVCRE-EXCL-CAPITAL use of the as-is value

Kind: unclear
Status: open

The text permits the "as is" appraisal only where an "as completed" value appraisal is not available. The code uses the as-is value each time the as-completed value is not recorded. A value that is not recorded can be available. The specification uses the more restrictive reading: the case must record that the as-completed value is not available (for example `capital.as_completed_value_not_available`). If it does not, the outcome is `unable_to_determine`.

## HVCRE-EXCL-CAPITAL appraisal and evaluation rules

Kind: gap
Status: deferred

The text refers to 12 CFR 614.4260(c) (evaluations in lieu of appraisals) and subpart F of part 614 (appraisal standards). The pack does not pin them. The evaluator does not test how the value was made.

## HVCRE-EXCL-CAPITAL Appendix A limit

Kind: gap
Status: deferred

The pack does not pin Appendix A to part 628. The evaluator cannot check the value of the supplied limit. A person must pin the appendix to add that check.

## Template catalog and old specification

Kind: unclear
Status: open

The catalog entries give one citation for each rule. Several requirements have more than one authority. The code step sets each catalog `cite` to the citations of the requirement, and changes each catalog `requirement` text to agree with the specification. The file `specs/hvcre.md` names sources, such as an FCA decision tree, that the pack does not pin. This specification does not use them.
