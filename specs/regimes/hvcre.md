---
gist: "Read me when: you change the HVCRE evaluator, its tests, its response templates or its prompt."
regime: hvcre
prefix: HVCRE
title: High volatility commercial real estate (12 CFR 628.2)
revision: 3
---

# High volatility commercial real estate - regime specification

## Scope

The evaluator decides whether one credit facility of a System institution is a high volatility commercial real estate (HVCRE) exposure as 12 CFR 628.2 defines it. It uses the facts of the case.

The requirements are for these subjects: the date of the loan, reclassification as a non-HVCRE exposure, the three parts of the definition, and the exclusions for one- to four-family residential property, agricultural land, existing income-producing property, improvements to that property, commercial real property projects with enough borrower capital, and small loans.

The pinned regulatory sources are 12 CFR 628.2 (as issued on 2026-10-07), Appendix A to part 628 (loan-to-value limits) and 12 CFR 614.4260 (evaluations in lieu of appraisals). The definition of agricultural land (12 CFR 619.9025), the eligibility rule of 12 CFR 613.3000 and the appraisal standards of subpart F of part 614 are pinned or named, but the evaluator does not test them. A fact that depends on them is a supplied fact of the case.

The classification follows from the rules. A loan before the effective date, a reclassified facility, a facility that does not meet the definition and a facility with an exclusion that applies are Non-HVCRE. A facility that meets the definition, with each exclusion `does_not_apply`, is HVCRE. If no exclusion applies and one exclusion is `unable_to_determine`, the facility is Potential HVCRE and needs review. If the definition is `unable_to_determine`, the classification is Unable To Determine. When the definition and a recorded reclassification are both not decided, the exclusions still run, and without one that applies the classification is Potential HVCRE.

Paragraph (3) of the definition still names January 1, 2025. The FCA extended the implementation date to January 1, 2026. That later date is FCA guidance, which the institution adopts as policy (HVCRE-IMPLEMENTATION). `loan_date` is the day of closing. The FCA page says: "A loan is considered to be made when it closes." A refinancing by a new loan has its own date. A material change after closing makes the loan a new exposure, with the date of the change.

For a loan that closed in 2024, 2025 or 2026, the outcomes of the two date rules are:

| Case | HVCRE-EFFECTIVE | HVCRE-IMPLEMENTATION |
| --- | --- | --- |
| Closed in 2024, no material change | does_not_apply | does_not_apply |
| Closed in 2024, material change in 2026 | applies | applies |
| Closed in 2024, material change not recorded | unable_to_determine | unable_to_determine |
| Closed in 2025, no material change | applies | does_not_apply |
| Closed in 2025, material change in 2026 | applies | applies |
| Closed in 2025, material change not recorded | applies | unable_to_determine |
| Closed in 2026, no material change | applies | applies |
| Closed in 2026, material change in 2026 | applies | applies |
| Closed in 2026, material change not recorded | applies | applies |

A loan that closed on or after the date needs no material-change fact. `does_not_apply` of either rule gives Non-HVCRE and the result Not Applicable.

Only an HVCRE exposure can be reclassified (paragraph (6)). So a facility that does not meet the definition is Non-HVCRE, also when the file records a reclassification that is not decided.

The exclusions of paragraph (2) do not depend on the result of paragraph (1). The evaluator decides the exclusions when HVCRE-DEFINITION is `applies` or `unable_to_determine`. An exclusion that applies gives Non-HVCRE. Without one, a definition that is `unable_to_determine` stays Unable To Determine. This holds on each path, with or without a reclassification that is not decided. When a date rule is `unable_to_determine`, the other rules are still decided. A facility that none of them makes Non-HVCRE is not classified more favorably than Potential HVCRE.

A fact with the value `null` is a fact that is not recorded. This holds for numbers as for booleans. A fact that is not recorded never gives `applies`, `satisfied` or `does_not_apply`.

The compliance result follows from the classification:

| Classification | Compliance result |
| --- | --- |
| Non-HVCRE, because HVCRE-EFFECTIVE, HVCRE-IMPLEMENTATION or HVCRE-DEFINITION is `does_not_apply` | Not Applicable |
| Non-HVCRE, because an exclusion applies | Compliant |
| Non-HVCRE, because HVCRE-RECLASSIFIED is `applies` | Compliant |
| HVCRE, with each exclusion `does_not_apply` | Compliant |
| HVCRE, with a recorded reclassification and a failed condition (HVCRE-RECLASS-CONDITIONS) | Non-Compliant |
| Potential HVCRE | Needs review (a finding) |
| Unable To Determine | Needs review (a finding) |

12 CFR 628.2 is a definition. It holds no duty that a facility can comply with. So Compliant means that the classification is determined and no recorded fact contradicts the text. It does not mean that the institution assigned a risk weight. Not Applicable means that the definition does not reach the facility.

Suite convention S-1 (coverage): the rules HVCRE-EFFECTIVE, HVCRE-IMPLEMENTATION and HVCRE-DEFINITION decide whether the regime covers the facility. A recorded failure of HVCRE-RECLASS-CONDITIONS is a violation only when the record shows that the facility is an HVCRE exposure: HVCRE-EFFECTIVE and HVCRE-IMPLEMENTATION are `applies` and HVCRE-DEFINITION is `applies`. When HVCRE-RECLASS-CONDITIONS is `not_satisfied` and one of those rules is `unable_to_determine`, the compliance result is Potential Issue and the status is Unable To Determine, not Non-Compliant.

Suite convention S-3 does not apply. Each requirement with a `not_satisfied` outcome (HVCRE-RECLASS-CONDITIONS) has the basis `regulatory`. HVCRE-IMPLEMENTATION has the mark P, but it has no `not_satisfied` outcome: it decides the classification only.

## Out of scope

- Funds pricing, loan servicing and the general ledger.
- The assignment of regulatory capital, a risk weight or a loan risk rating.
- The review of an appraisal or an evaluation.
- The review of whether the conditions of 12 CFR 614.4260(c)(1) to (7) are met. The case supplies the permission as a fact.
- The underwriting criteria of the institution for permanent financings. The case supplies the result: whether the cash flow is sufficient.

## Facts of the case

Each line defines one field of the input in the words of the text. A field with the value `null` is not recorded (see "Scope"). The field `facts_used` of the record lists each recorded fact that a rule read, not only the facts of the definition. The names are the names of the input. A name with a dot is a field of the object before the dot.

Facts of the loan:

- `case_id`: the identifier of the case. No rule reads it.
- `loan_date`: the day the loan closed. The FCA page says: "A loan is considered to be made when it closes." Required. HVCRE-EFFECTIVE and HVCRE-IMPLEMENTATION read it.
- `material_change_after_closing`: true when a modification of the loan or an alteration of the project materially changes the underwriting of the credit facility. The preamble gives these examples: an increase of the loan amount, a change of the size and scope of the project, the removal of all or part of the 15 percent minimum capital contribution.
- `material_change_date`: the day of that material change.
- `credit_facility_amount`: the amount, in US dollars, for which the loan was originated. Paragraph (2)(v) says "Loans originated for less than $500,000". Do not use the amount that is outstanding or committed later.
- `evidence`: a list of the documents that support the facts (`id` and `type`). No rule reads it.

Facts of the definition (paragraph (1)):

- `secured_by_land_or_improved_real_property`: true when land or improved real property secures the credit facility.
- `primarily_finances_adc`: true when the credit facility primarily finances, has financed, or refinances the acquisition, development, or construction of real property (paragraph (1)(i)).
- `purpose_income_producing`: true when the credit facility has the purpose of providing financing to acquire, develop, or improve such real property into income producing real property (paragraph (1)(ii)).
- `dependent_on_future_income_or_sales`: true when the credit facility is dependent upon future income or sales proceeds from, or refinancing of, such real property for the repayment of the credit facility (paragraph (1)(iii)). A repayment from the refinancing of the property also makes this fact true.

Facts of the reclassification (paragraph (6)):

- `reclassified_to_non_hvcre`: true when the institution reclassified the facility as a non-HVCRE exposure.
- `development_substantially_complete`: true when the development or construction of the real property that the credit facility finances is substantially complete (paragraph (6)(i)).
- `property.cash_flow_sufficient_for_permanent`: true when the cash flow that the real property generates is sufficient to support the debt service and expenses of the real property, in accordance with the institution's applicable loan underwriting criteria for permanent financings. Paragraph (6)(ii), (2)(ii) and (2)(iii) use it.

Facts of the exclusions (paragraph (2)):

- `property.one_to_four_family_residential`: true when the property is a one- to four-family residential property (paragraph (2)(i)(A)).
- `property.dwelling_percent_of_collateral_value`: the percent (0 to 100) that the dwelling, with attached components such as garages, porches and decks, is of the total appraised value of the collateral that the first or a subsequent lien secures.
- `property.finances_only_land_improvements`: true when the credit facility does not finance the construction of one- to four-family residential structures, but solely finances improvements such as the laying of sewers, water pipes, and similar improvements to land.
- `property.agricultural_or_aquatic_land`: true when the property is agricultural land, or real estate used as an integral part of an aquatic operation. Agricultural land is "Land improved or unimproved which is devoted to or available for the production of crops and other products such as but not limited to fruits and timber or for the raising of livestock" (12 CFR 619.9025). This fact replaces the first part of `property.agricultural_land_bona_fide_farmer`.
- `property.agricultural_or_aquatic_needs`: true when the financing is for the agricultural and aquatic needs of the borrower (paragraph (2)(i)(C)). This fact replaces the second part of `property.agricultural_land_bona_fide_farmer`.
- `property.bona_fide_farmer`: true when the borrower is a bona fide farmer, rancher, or producer or harvester of aquatic products under 12 CFR 613.3000. A bona fide farmer or rancher is "a person owning agricultural land or engaged in the production of agricultural products, including aquatic products under controlled conditions". A producer or harvester of aquatic products is "a person engaged in producing or harvesting aquatic products for economic gain in open waters under uncontrolled conditions". This fact replaces the third part of `property.agricultural_land_bona_fide_farmer`.
- `property.farm_property_construction_or_land_development`: true when the loan is for farm property construction, or for land development purposes, or for both. Each purpose alone defeats the exclusion. The definition is in the words of the preamble (89 FR 25117, 25122): "Loans made for land development purposes would include loans made to finance property improvements, such as laying sewers or water pipes preparatory to erecting new structures. Loans made for farm property construction would include loans made to finance the on-site construction of industrial, commercial, residential, or farm buildings." In this exclusion, "construction" includes additions, alterations and the demolition of existing structures to make way for new structures. Policy notes from the FCA page of questions and answers (guidance, not regulation text): center pivot irrigation that prepares land for crop production is not land development; new vines are crop production; a demolition with no new structure keeps the exclusion.
- `property.existing_income_producing`: true when the facility finances the acquisition or refinance of existing income-producing real property (paragraph (2)(ii)).
- `property.improvement_to_existing_income_producing`: true when the facility finances improvements to existing income producing improved real property (paragraph (2)(iii)).
- `property.secured_by_mortgage_on_property`: true when a mortgage on that property secures the credit facility (paragraphs (2)(ii) and (2)(iii)).
- `property.commercial_real_property_project`: true when the facility finances a commercial real property project (paragraph (2)(iv)).

Facts of the capital exclusion (paragraph (2)(iv)):

- `capital.loan_category`: the loan category of Table A of Appendix A to 12 CFR part 628: `raw_land`, `land_development`, `construction_commercial`, `construction_residential`, `improved_property` or `owner_occupied_residential`. For a loan that funds more than one phase of the same project, the category of the final phase.
- `capital.ltv_ratio`: the loan-to-value ratio, in percent (for example 80 means 80 percent). The limit is in percent too.
- `capital.ltv_limit`: no longer an input. The evaluator takes the limit, in percent, from Table A by `capital.loan_category`. The field leaves the schema in step e04.
- `capital.ltv_limit_source`: no longer an input. The record shows the source of the limit. The field leaves the schema in step e04.
- `capital.value_basis`: `appraisal` or `evaluation`. The basis of the real property value. Paragraph (2)(iv)(B) allows an evaluation "instead of an appraisal" only if 12 CFR 614.4260(c) permits it.
- `capital.evaluation_permitted_by_614_4260c`: true when 12 CFR 614.4260(c) permits an evaluation in lieu of an appraisal for the transaction. Needed only when the basis is `evaluation`.
- `capital.as_completed_value`: the appraised "as completed" value of the real property, in US dollars.
- `capital.as_is_value`: the appraised "as is" value, in US dollars. Used only when `capital.as_completed_value_not_available` is true.
- `capital.as_completed_value_not_available`: true when an "as completed" value appraisal is not available.
- `capital.contributions.cash`: cash that the borrower contributed, in US dollars.
- `capital.contributions.marketable_assets`: unencumbered readily marketable assets that the borrower contributed, in US dollars. An encumbered asset is not counted.
- `capital.contributions.paid_development_expenses`: development expenses that the borrower paid out-of-pocket, in US dollars.
- `capital.contributions.contributed_real_property_appraised`: the appraised value, in US dollars, of real property or improvements that the borrower contributed. It is "the appraised value of the property as determined under standards prescribed in accordance with FCA regulations at subpart F of part 614", made in connection with the extension of the credit facility or loan to this borrower. An old appraisal or a purchase price is not that value.
- `capital.contributed_before_advances`: true when the borrower contributed the required capital before the institution advanced funds, other than a nominal sum to secure the lien.
- `capital.contractually_retained_until_reclassified`: true when the contract requires that the minimum capital remain in the project until the exposure is reclassified as a non-HVCRE exposure under paragraph (6).

## Requirements

### HVCRE-EFFECTIVE

The definition does not include a loan made before January 1, 2025. The evaluator tests the exposure date with the facts `loan_date`, `material_change_after_closing` and `material_change_date`. The exposure date is `loan_date` (the day of closing), or `material_change_date` when the case records a material change after closing. A material change makes the loan a new exposure that the institution reevaluates.

- `applies`: the exposure date is on or after 2025-01-01, and the review continues. The loan closed on or after that date, or a material change with a date on or after that date made it a new exposure.
- `does_not_apply`: the loan closed before 2025-01-01, and the case records `material_change_after_closing` as false. The facility is Non-HVCRE.
- `unable_to_determine`: the loan closed before 2025-01-01, and the case does not record `material_change_after_closing`, or records it as true with no `material_change_date`. A fact that is not recorded never gives `does_not_apply`.

If the case records a material change with a date before 2025-01-01, the loan is not a new exposure on or after that date, and the result is `does_not_apply`. The loan date is a required fact of the case. The two facts of the material change are:

- `material_change_after_closing`: true when a modification of the loan or an alteration of the project materially changes the underwriting. Examples: an increase of the loan amount, a change of the size and scope of the project, the removal of all or part of the 15 percent capital.
- `material_change_date`: the day of that change.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-628-2-2026-10-07
    cite: "12 CFR 628.2, HVCRE exposure paragraph (3)"
    quote: "An HVCRE exposure does not include any loan made prior to January 1, 2025."
  - source: fr-89-25117
    cite: "89 FR 25117, 25128, preamble on a material change"
    quote: "After January 1, 2025, when a System institution modifies a loan or if a project is altered in a manner that materially changes the underwriting of the credit facility (such as increases to the loan amount, changes to the size and scope of the project, or removing all or part of the 15 percent minimum capital contribution in a project), the institution must treat the loan as a new exposure and reevaluate the exposure to determine whether or not it is an HVCRE exposure."
outcomes: [applies, does_not_apply, unable_to_determine]
```

### HVCRE-IMPLEMENTATION

The FCA extended the implementation date of the final rule to January 1, 2026. This is FCA guidance, not regulation text. The institution adopts the later date as its policy. The evaluator tests the exposure date of HVCRE-EFFECTIVE against 2026-01-01 in the same way.

- `applies`: the exposure date is on or after 2026-01-01, and the review continues.
- `does_not_apply`: the loan closed before 2026-01-01, and the case records `material_change_after_closing` as false, or records a material change with a date before 2026-01-01. The facility is Non-HVCRE.
- `unable_to_determine`: the loan closed before 2026-01-01, and the case does not record `material_change_after_closing`, or records it as true with no `material_change_date`. A fact that is not recorded never gives `does_not_apply`.

```yaml
basis: institution_policy
mark: P
authority:
  - source: fca-hvcre-faq
    cite: "FCA examination guidance, questions and answers on risk-weighting HVCRE exposures"
    quote: "The final rule is effective Jan. 1, 2025, but we extended the implementation date until Jan. 1, 2026"
outcomes: [applies, does_not_apply, unable_to_determine]
```

### HVCRE-RECLASSIFIED

Decide this rule only when the case says that the institution reclassified the facility as a non-HVCRE exposure. `applies` means that the development or construction is substantially complete and that the cash flow of the property is sufficient to support the debt service and expenses under the criteria for permanent financings. The facility is then Non-HVCRE. `does_not_apply` means that one of the two conditions is not met. `unable_to_determine` means that one of the two conditions is not recorded and no recorded condition fails. In the last two cases the facility is not treated as reclassified, and the evaluator decides the other rules. The requirement HVCRE-RECLASS-CONDITIONS states the result when a recorded condition fails. The facts are `reclassified_to_non_hvcre`, `development_substantially_complete` and `property.cash_flow_sufficient_for_permanent`. If the outcome is `unable_to_determine`, no exclusion applies and the definition is not `does_not_apply`, the facility is not classified more favorably than Potential HVCRE, and it needs review.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-628-2-2026-10-07
    cite: "12 CFR 628.2, HVCRE exposure paragraph (4)"
    quote: "An HVCRE exposure does not include a credit facility reclassified as a non-HVCRE exposure under paragraph (6) of this definition."
  - source: ecfr-12-cfr-628-2-2026-10-07
    cite: "12 CFR 628.2, HVCRE exposure paragraph (6)"
    quote: "a System institution may reclassify an HVCRE exposure as a non-HVCRE exposure upon: (i) The substantial completion of the development or construction of the real property being financed by the credit facility; and (ii) Cash flow being generated by the real property being sufficient to support the debt service and expenses of the real property, in accordance with the System institution's applicable loan underwriting criteria for permanent financings."
outcomes: [applies, does_not_apply, unable_to_determine]
```

### HVCRE-RECLASS-CONDITIONS

Decide this rule only when the case records that the institution reclassified the facility as a non-HVCRE exposure. Paragraph (6) permits the reclassification only upon both conditions: the development or construction is substantially complete (condition 1), and the cash flow of the property is sufficient to support the debt service and expenses under the criteria for permanent financings (condition 2). An HVCRE exposure has the 150-percent risk weight. The facts are the same as for HVCRE-RECLASSIFIED.

The four cases of the two conditions:

- (true, true): `satisfied`. The reclassification is supported. The facility is Non-HVCRE and the result is Compliant.
- (true, false): `not_satisfied`. Condition 2 failed. The classification is HVCRE, the result is Non-Compliant and the status is Determined. The outcome names condition 2.
- (false, true): `not_satisfied`. Condition 1 failed. The classification is HVCRE, the result is Non-Compliant and the status is Determined. The outcome names condition 1.
- (false, false): `not_satisfied`. Both conditions failed. The classification is HVCRE, the result is Non-Compliant and the status is Determined. The outcome names both conditions.

`unable_to_determine` means that no recorded condition is false and one or more is not recorded. The classification stays as HVCRE-RECLASSIFIED states, with Potential HVCRE as the result when no exclusion applies. A condition that is not recorded never gives `satisfied`. A recorded false condition decides `not_satisfied`, also when the other condition is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-628-2-2026-10-07
    cite: "12 CFR 628.2, HVCRE exposure paragraph (6)"
    quote: "a System institution may reclassify an HVCRE exposure as a non-HVCRE exposure upon: (i) The substantial completion of the development or construction of the real property being financed by the credit facility; and (ii) Cash flow being generated by the real property being sufficient to support the debt service and expenses of the real property, in accordance with the System institution's applicable loan underwriting criteria for permanent financings."
  - source: fr-89-25117
    cite: "89 FR 25117, 25130, 12 CFR 628.32(j) as adopted"
    quote: "A System institution must assign a 150-percent risk weight to an HVCRE exposure."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### HVCRE-DEFINITION

The facility meets the definition when all of these are true: land or improved real property secures it; it primarily finances, has financed or refinances the acquisition, development or construction of real property; its purpose is to provide financing to acquire, develop or improve that property into income-producing real property; and its repayment depends on future income or sales proceeds from the property, or on refinancing of it. `applies` means that all are true. `does_not_apply` means that one or more is recorded as false, and the facility is Non-HVCRE. `unable_to_determine` means that none is false and one or more is not recorded. The facts are `secured_by_land_or_improved_real_property`, `primarily_finances_adc`, `purpose_income_producing` and `dependent_on_future_income_or_sales`.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-628-2-2026-10-07
    cite: "12 CFR 628.2, HVCRE exposure paragraph (1)"
    quote: "A credit facility secured by land or improved real property that, prior to being reclassified by the System institution as a non-HVCRE exposure pursuant to paragraph (6) of this definition: (i) Primarily finances, has financed, or refinances the acquisition, development, or construction of real property; (ii) Has the purpose of providing financing to acquire, develop, or improve such real property into income producing real property; and (iii) Is dependent upon future income or sales proceeds from, or refinancing of, such real property for the repayment of such credit facility."
outcomes: [applies, does_not_apply, unable_to_determine]
los: [AR-19]
```

### HVCRE-EXCL-RESIDENTIAL

The exclusion applies to the financing of one- to four-family residential property when the dwelling is at least 50 percent of the total appraised value of the collateral, and the facility does not solely finance improvements to land. `applies` means that all of these are recorded and true. `does_not_apply` means that the property is not one- to four-family residential, or the dwelling is less than 50 percent, or the facility solely finances land improvements. `unable_to_determine` means that no recorded fact defeats the exclusion and one necessary fact is not recorded. This includes the fact whether the facility solely finances land improvements. The facts are `property.one_to_four_family_residential`, `property.dwelling_percent_of_collateral_value` and `property.finances_only_land_improvements`.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-628-2-2026-10-07
    cite: "12 CFR 628.2, HVCRE exposure paragraph (2)(i)(A)"
    quote: "One- to four-family residential properties, provided that the dwelling (including attached components such as garages, porches, and decks) represents at least 50 percent of the total appraised value of the collateral secured by the first or subsequent lien. Credit facilities that do not finance the construction of one- to four-family residential structures, but instead solely finance improvements such as the laying of sewers, water pipes, and similar improvements to land, do not qualify for the one- to four-family residential properties exclusion;"
outcomes: [applies, does_not_apply, unable_to_determine]
```

### HVCRE-EXCL-AGRICULTURAL

The exclusion applies to agricultural land, or real estate used as an integral part of an aquatic operation, when the financing is for the agricultural or aquatic needs of a bona fide farmer, rancher, or producer or harvester of aquatic products. It does not apply to a loan for farm property construction or land development. Each of these two purposes alone defeats the exclusion: the text says "and", and the FCA restates the sentence with "or".

The facts are `property.agricultural_or_aquatic_land` (12 CFR 619.9025), `property.agricultural_or_aquatic_needs`, `property.bona_fide_farmer` (12 CFR 613.3000) and `property.farm_property_construction_or_land_development`. `applies` means that the case records the first three as true and records the fourth as false. `does_not_apply` means that one of the first three is false, or the fourth is true. `unable_to_determine` means that no recorded fact defeats the exclusion and one of the four facts is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-628-2-2026-10-07
    cite: "12 CFR 628.2, HVCRE exposure paragraph (2)(i)(C)"
    quote: "Agricultural land, as defined in § 619.9025 of this chapter, or real estate used as an integral part of an aquatic operation. This provision applies only to financing for the agricultural and aquatic needs of bona fide farmers, ranchers, and producers and harvesters of aquatic products under § 613.3000 of this chapter. This provision does not apply to loans for farm property construction and land development purposes;"
  - source: ecfr-12-cfr-619-9025-2026-12-10
    cite: "12 CFR 619.9025, agricultural land"
    quote: "Land improved or unimproved which is devoted to or available for the production of crops and other products such as but not limited to fruits and timber or for the raising of livestock."
  - source: ecfr-12-cfr-613-3000-2026-12-10
    cite: "12 CFR 613.3000(a)(1), bona fide farmer or rancher"
    quote: "Bona fide farmer or rancher means a person owning agricultural land or engaged in the production of agricultural products, including aquatic products under controlled conditions."
  - source: ecfr-12-cfr-613-3000-2026-12-10
    cite: "12 CFR 613.3000(a)(4), producer or harvester of aquatic products"
    quote: "Producer or harvester of aquatic products means a person engaged in producing or harvesting aquatic products for economic gain in open waters under uncontrolled conditions."
  - source: fr-89-25117
    cite: "89 FR 25117, 25122, land development and farm property construction"
    quote: "Loans made for land development purposes would include loans made to finance property improvements, such as laying sewers or water pipes preparatory to erecting new structures. Loans made for farm property construction would include loans made to finance the on-site construction of industrial, commercial, residential, or farm buildings."
outcomes: [applies, does_not_apply, unable_to_determine]
```

### HVCRE-EXCL-EXISTING-INCOME

The exclusion applies to the acquisition or refinance of existing income-producing real property when a mortgage on that property secures the facility and the cash flow of the property is sufficient to support the debt service and expenses under the criteria for permanent financings. `applies` means that all of these are recorded and true. `does_not_apply` means that one is recorded as false. `unable_to_determine` means that none is false and one or more is not recorded. The facts are `property.existing_income_producing`, `property.secured_by_mortgage_on_property` and `property.cash_flow_sufficient_for_permanent`.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-628-2-2026-10-07
    cite: "12 CFR 628.2, HVCRE exposure paragraph (2)(ii)"
    quote: "The acquisition or refinance of existing income-producing real property secured by a mortgage on such property, if the cash flow being generated by the real property is sufficient to support the debt service and expenses of the real property, in accordance with the System institution's applicable loan underwriting criteria for permanent financings;"
outcomes: [applies, does_not_apply, unable_to_determine]
```

### HVCRE-EXCL-EXISTING-IMPROVEMENTS

The exclusion applies to improvements to existing income-producing improved real property when a mortgage on that property secures the facility and the cash flow of the property is sufficient to support the debt service and expenses under the criteria for permanent financings. `applies` means that all of these are recorded and true. `does_not_apply` means that one is recorded as false. `unable_to_determine` means that none is false and one or more is not recorded. The facts are `property.improvement_to_existing_income_producing`, `property.secured_by_mortgage_on_property` and `property.cash_flow_sufficient_for_permanent`.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-628-2-2026-10-07
    cite: "12 CFR 628.2, HVCRE exposure paragraph (2)(iii)"
    quote: "Improvements to existing income producing improved real property secured by a mortgage on such property, if the cash flow being generated by the real property is sufficient to support the debt service and expenses of the real property, in accordance with the System institution's applicable loan underwriting criteria for permanent financings;"
outcomes: [applies, does_not_apply, unable_to_determine]
```

### HVCRE-EXCL-CAPITAL

The exclusion applies to a commercial real property project when all of these are true:

- The loan-to-value ratio is not more than the applicable Appendix A limit. The case records the loan category (`capital.loan_category`) and the ratio (`capital.ltv_ratio`, in percent). The evaluator takes the limit from Table A of Appendix A. The case does not supply the limit.
- The capital that the borrower contributed is at least 15 percent of the appraised "as completed" value of the property. The "as is" value is used only when the case records that an "as completed" value is not available.
- The value comes from an appraisal. An evaluation is allowed only when 12 CFR 614.4260(c) permits evaluations in lieu of appraisals. The case records the basis of the value (`capital.value_basis`: `appraisal` or `evaluation`) and, for an evaluation, the permission (`capital.evaluation_permitted_by_614_4260c`).
- The contribution is cash, unencumbered readily marketable assets, development expenses paid out-of-pocket, or contributed real property or improvements. Contributed real property has its appraised value, as determined under the standards of subpart F of part 614, in connection with the extension of the credit facility or loan to this borrower (`capital.contributions.contributed_real_property_appraised`). The case supplies the value.
- The borrower contributed that capital before the institution advanced funds, other than a nominal sum to secure the lien.
- The contract requires that minimum capital to remain in the project until the facility is reclassified.

`applies` means that all are recorded and true. `does_not_apply` means that one is recorded as false or one test fails. `unable_to_determine` means that no test fails and a necessary fact is not recorded. This includes the fact whether the facility finances a commercial real property project, the loan category, and the basis of the value.

The Appendix A limits (percent) by loan category are: `raw_land` 65, `land_development` 75, `construction_commercial` (commercial, multifamily and other non-residential construction) 80, `construction_residential` (1- to 4-family residential construction) 85, `improved_property` 85, `owner_occupied_residential` (owner-occupied 1- to 4-family and home equity) 85. For a loan that funds more than one phase of the same project, the case records the category of the final phase, and the evaluator uses that limit.

The internal `compliance_mcp.hvcre.current.select_ltv_limit` check selects the verified Foundation Table A row by the origination date and the recorded category. The released row covers 2026-02-25 through 2026-12-10. A date outside that window requires review; the historical pack's undated table is not proof of a later value. An owner-occupied or home-equity LTV above 85 percent requires separate review of the credit enhancement footnote. This check does not itself classify HVCRE or decide credit eligibility. D25's institution adoption and unresolved exact-day and material-change questions are separate from the source window.

The separate local `compliance_mcp.hvcre.current.review_transition` check selects the regulatory boundary by its rule event date and the lender adoption by the loan origination date. It records both readings independently. The definition row proves only the 2026-10-07 snapshot. A missing row, exact boundary day or material-change uncertainty remains under review. The absence of a selected lender row is not proof of a contrary adoption. This local check does not alter the historical evaluator or decide HVCRE classification.

`compliance_mcp.hvcre.current.review_hvcre_current` keeps the native historical decision alongside the dated LTV and transition reviews. Its current outcome stays review required until the source scope and transition are independently supported.

The outcomes of the limit test and of the basis of the value:

- The loan category is not recorded, or is not one of the six categories: `unable_to_determine`. The ratio is not compared with a limit that the evaluator cannot take from the table.
- The loan-to-value ratio is more than the table limit: `does_not_apply`.
- The basis of the value is not recorded: `unable_to_determine`.
- The basis is `evaluation` and the permission of 12 CFR 614.4260(c) is recorded as false: `does_not_apply`. The permission is not recorded: `unable_to_determine`. The basis `appraisal` needs no permission fact.

The record carries the loan category, the limit that the evaluator used and its source (Appendix A to 12 CFR part 628, Table A), the basis of the value and the permission. The evaluator does not review how the appraisal or the evaluation was made.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-628-2-2026-10-07
    cite: "12 CFR 628.2, HVCRE exposure paragraph (2)(iv)(A)"
    quote: "Commercial real property projects in which: (A) The loan-to-value ratio is less than or equal to the applicable loan-to-value limit set forth in Appendix A to this part;"
  - source: ecfr-12-cfr-628-appendix-a-2026-12-10
    cite: "Appendix A to 12 CFR part 628, Table A and the note on phases"
    quote: "Table A sets forth the loan-to-value limits specified in paragraph (2)(iv)(A) of the definition of high volatility commercial real estate exposure in § 628.2."
  - source: ecfr-12-cfr-628-appendix-a-2026-12-10
    cite: "Appendix A to 12 CFR part 628, loans that fund multiple phases"
    quote: "For loans that fund multiple phases of the same real estate project ( e.g., a loan for both land development and construction of an office building), the appropriate loan-to-value limit is the limit applicable to the final phase of the project funded by the loan"
  - source: ecfr-12-cfr-614-4260-2026-12-10
    cite: "12 CFR 614.4260(c), appraisals not required"
    quote: "An appraisal performed by a State certified or State licensed appraiser is not required for any real estate-related financial transaction in which any of the following conditions are met:"
  - source: ecfr-12-cfr-628-2-2026-10-07
    cite: "12 CFR 628.2, HVCRE exposure paragraph (2)(iv)(B)"
    quote: "The borrower has contributed capital of at least 15 percent of the real property's appraised, “as completed” value to the project. The use of an “as is” appraisal is allowed in instances where an “as completed” value appraisal is not available. The use of an evaluation of the real property instead of an appraisal to determine the “as completed” appraised value is allowed if § 614.4260(c) of this chapter permits evaluations to be used in lieu of appraisals. The contribution may be in the form of: ( 1 ) Cash; ( 2 ) Unencumbered readily marketable assets; ( 3 ) Paid development expenses out-of-pocket; or ( 4 ) Contributed real property or improvements; and"
  - source: ecfr-12-cfr-628-2-2026-10-07
    cite: "12 CFR 628.2, HVCRE exposure paragraph (2)(iv)(C)"
    quote: "The borrower contributed the amount of capital required by paragraph (2)(iv)(B) of this definition before the System institution advances funds (other than the advance of a nominal sum made in order to secure the System institution's lien against the real property) under the credit facility, and such minimum amount of capital contributed by the borrower is contractually required to remain in the project until the HVCRE exposure has been reclassified by the System institution as a non-HVCRE exposure under paragraph (6) of this definition."
  - source: ecfr-12-cfr-628-2-2026-10-07
    cite: "12 CFR 628.2, HVCRE exposure paragraph (5)"
    quote: "the value of any real property contributed by a borrower as a capital contribution is the appraised value of the property as determined under standards prescribed in accordance with FCA regulations at subpart F of part 614 of this chapter, in connection with the extension of the credit facility or loan to such borrower."
outcomes: [applies, does_not_apply, unable_to_determine]
```

### HVCRE-EXCL-SMALL-LOAN

The exclusion applies to a loan originated for less than $500,000. `applies` means that the originated amount is less than $500,000. `does_not_apply` means that it is $500,000 or more. `unable_to_determine` means that the amount is not recorded. The fact is `credit_facility_amount`, the amount for which the loan was originated.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-628-2-2026-10-07
    cite: "12 CFR 628.2, HVCRE exposure paragraph (2)(v)"
    quote: "Loans originated for less than $500,000."
outcomes: [applies, does_not_apply, unable_to_determine]
```
