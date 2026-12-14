---
gist: "Read me when: you change the YBS evaluator, its tests, its response templates or its prompt."
regime: ybs
prefix: YBS
title: Young, beginning and small farmers and ranchers (12 CFR 614.4165)
revision: 3
---

# Young, beginning and small farmers and ranchers (12 CFR 614.4165) - regime specification

## Scope

The evaluator classifies each subject of one case as Young, Beginning and Small. A subject is a person or an entity. The evaluator takes the facts from the case. It does not read documents. A fact that is not recorded is never compliance.

12 CFR 614.4165 requires each direct lender association to have a program for young, beginning and small farmers, ranchers, and producers or harvesters of aquatic products. The pinned text does not define the words "young", "beginning" and "small". FCA Bookletter BL-040 (revised 2023-12-29) and the pinned FCA YBS FAQ define them. The institution adopts these definitions as its policy (mark P). The entity rules follow FCA FAQ question 4 as institution policy (mark P). The rules for conflict, trust and succession are institution policy that the FAQ does not hold (mark S). The institution records the facts `closely_held` and `material_ownership_interest` by its own criteria. The FAQ leaves these criteria to the policy of the institution.

The thresholds are in the threshold record of the pack that is effective on the measurement date. The record `ybs-fca-2024` is effective from 2024-01-01 with no end date. It holds: Young is 35 years old or younger, Beginning is 10 years of farming or less, and Small is normal annual gross cash farm income of less than 350000 USD.

The measurement date is the new fact `loan_origination_date` of the case. It is the date the loan is originally made, with the meaning of FCA FAQ question 10: the date the loan was first originated, or the date it is renewed, renegotiated, refinanced or assumed and commits additional funds, adds a different borrower, has substantially different terms, involves a new credit decision or changes the maturity date. The age and `years_farming` are as of that date. The threshold record is the one that is effective on that date.

When `loan_origination_date` is not recorded, YBS-PERSON-YOUNG-DOB, YBS-PERSON-BEGINNING-EXPERIENCE and YBS-PERSON-SMALL-INCOME give `unable_to_determine`. They never give a pass. When the date is before 2024-01-01, no threshold record is effective. The evaluator makes no rule result, and the classification is "Unable To Determine".

Results for a person:

- A person who is not a recorded agricultural producer gets only the producer rules. There is one rule for each of the three categories.
- A recorded producer gets the age, experience and income rules.

Results for an entity: at most one family of entity rules applies to an entity, with one rule for each of the three categories. The evaluator uses this order:

1. YBS-ENTITY-*-CLOSELY-HELD, when the entity is recorded as not closely held.
2. YBS-ENTITY-*-CONFLICT.
3. YBS-ENTITY-*-ATTRIBUTION, when the documentation is recorded as absent, no attributed person has a required role, or the entity kind is not recorded.
4. YBS-ENTITY-*-TRUST.
5. YBS-ENTITY-*-SUCCESSION.
6. YBS-ENTITY-*-ATTRIBUTION, when the documentation is not recorded.
7. YBS-ENTITY-*-CLOSELY-HELD, when the closely held fact is not recorded.
8. YBS-ENTITY-*-ATTRIBUTION, with the categories derived from the attributed persons for Young and Beginning, and from the income of the entity for Small.

The classification of a subject:

- "Review Required" when one category or more needs review.
- Else "Unable To Determine" when one category or more is not determined.
- Else the names of the eligible categories, or "Not Eligible".

The classification of the record comes from the primary obligors of the loan, as FCA FAQ questions 1, 3 and 7 say (institution policy, mark P). The fact `primary_obligor_ids` lists the subjects who signed the note as primary obligors. It has no default. A guarantor is not a primary obligor. The three outcomes of YBS-CASE-*-OBLIGORS (Young, Beginning and Small) give the classification of the record, by the same rules as for a subject. Each "Review Required" of the record has a rule ID. An ID in `primary_obligor_ids` that is not a subject of the case is a validation error.

The compliance result is a mapping from the classification:

- "Not Eligible" gives "Not Applicable".
- "Review Required" gives "Potential Issue".
- Each other determined classification gives "Compliant".

### Compliance result and classification

The suite convention S-1 does not apply to this regime. The regime has no coverage rule, and no rule gives `not_satisfied`. The evaluator classifies subjects. It does not test a duty of one loan file. So a recorded failure never meets a coverage fact that is not determined.

The suite convention S-3 does not apply to this regime. Every rule has the basis `institution_policy` (mark P or S), and no rule gives `not_satisfied`. The compliance result is never "Non-Compliant". The regime has no `regulatory` rule that could make it so.

"Compliant" means that the evaluator determined the classification from recorded facts. It is not a finding that the association met 12 CFR 614.4165. That regulation puts duties on the bank and on the association, and no duty on one loan file.

"Not Eligible" means that the subject is in none of the three categories: Young, Beginning and Small. It is not a decision about the right to borrow. In 12 CFR 613.3000(b), "eligible" means eligible to borrow.

The review does not test these points:

- Whether the loan or the service is program credit under 12 CFR 614.4165(a).
- Whether the person is in the territory of the association.
- The program duties of the bank and of the association. A classification is not a finding on these duties.

The definitions of "young", "beginning" and "small" follow FCA Bookletter BL-040 (revised 2023-12-29) and the FCA YBS FAQ. The institution adopts them as its policy (mark P). Counsel must confirm each reading.

12 CFR 613.3000(a) says "For purposes of this subpart". FCA FAQ questions 5 and 9 link 12 CFR 613.3000 to the YBS definitions. The institution adopts this link as its policy. The outcome lines of this specification say "farmer, rancher, or producer or harvester of aquatic products", not "agricultural producer". A producer status that is not recorded stays `unable_to_determine`.

The pinned sources are 12 CFR 614.4165 and the two policy files of `compliance_mcp/ybs/pack/`.

## Out of scope

- The duties of the association and of the funding bank: the YBS program, its components, the business plan, the quantitative goals, the annual review and the annual report (12 CFR 614.4165(b), (c) and (d)).
- Whether the loan or the service is credit or a service of the program (12 CFR 614.4165(a)).
- Whether the person is in the territory of the association.
- Credit decisions and underwriting standards.
- Funds pricing, loan servicing and the general ledger.
- The issue file `specs/regimes/issues/ybs.md` lists the decisions and the deferred items.

## Requirements

### YBS-PERSON-*-PRODUCER

Is the person a farmer, rancher, or producer or harvester of aquatic products? The program is for these persons only. There is one rule for each of Young, Beginning and Small. The rule applies when the case does not record the person as a producer.

The fact `is_agricultural_producer` means a bona fide farmer or rancher, or a producer or harvester of aquatic products. A bona fide farmer or rancher is a person who owns agricultural land or who produces agricultural products (12 CFR 613.3000(a)(1)). A person who owns agricultural land and does not produce is a farmer. A producer or harvester of aquatic products is as 12 CFR 613.3000(a)(4) defines.

- `not_eligible`: the case records that the person is not a farmer, rancher, or producer or harvester of aquatic products.
- `unable_to_determine`: the producer status is not recorded, or the evidence for it conflicts.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4165-2026-12-07
    cite: "12 CFR 614.4165(b)(1)(i)"
    quote: "The board of each affiliated direct lender association to establish a program to provide sound and constructive credit and related services to young, beginning, and small farmers, ranchers, and producers or harvesters of aquatic products (YBS farmers and ranchers or YBS);"
  - source: ecfr-12-cfr-614-4165-2026-12-07
    cite: "12 CFR 614.4165(d)"
    quote: "The board of directors of each direct lender association must establish a program to provide sound and constructive credit and services to YBS farmers and ranchers in its territory."
  - source: ecfr-12-cfr-613-3000-2026-12-10
    cite: "12 CFR 613.3000(a)(1)"
    quote: "Bona fide farmer or rancher means a person owning agricultural land or engaged in the production of agricultural products, including aquatic products under controlled conditions."
  - source: ecfr-12-cfr-613-3000-2026-12-10
    cite: "12 CFR 613.3000(a)(4)"
    quote: "Producer or harvester of aquatic products means a person engaged in producing or harvesting aquatic products for economic gain in open waters under uncontrolled conditions."
outcomes: [not_eligible, unable_to_determine]
```

### YBS-PERSON-YOUNG-DOB

Can the age of a producer be calculated? This rule applies when it cannot.

- `unable_to_determine`: the date of birth is not recorded, the evidence for it conflicts, the date is after the loan origination date, or the loan origination date is not recorded.

```yaml
basis: institution_policy
mark: P
authority:
  - source: institution-ybs-pilot-thresholds
    cite: "FCA Bookletter BL-040 (revised 2023-12-29), young age limit, record ybs-fca-2024"
    quote: "young_age_limit: 35 young_operator: lte"
outcomes: [unable_to_determine]
```

### YBS-PERSON-YOUNG-AGE

Is the producer young? The age is the number of full years from the date of birth to the loan origination date. The evaluator compares it with the young age limit and the operator of the threshold record that is effective on that date. This rule applies when the date of birth and the loan origination date are recorded and the date of birth is not after the loan origination date.

- `eligible`: the comparison is true.
- `not_eligible`: the comparison is false.

```yaml
basis: institution_policy
mark: P
authority:
  - source: institution-ybs-pilot-thresholds
    cite: "FCA Bookletter BL-040 (revised 2023-12-29), young age limit, record ybs-fca-2024"
    quote: "young_age_limit: 35 young_operator: lte"
outcomes: [eligible, not_eligible]
los: [AR-14]
```

### YBS-PERSON-BEGINNING-EXPERIENCE

Is the producer a beginning farmer? The evaluator compares the years of farming as of the loan origination date with the experience limit and the operator of the threshold record that is effective on that date.

- `eligible`: the comparison is true.
- `not_eligible`: the comparison is false.
- `unable_to_determine`: the years of farming are not recorded, the evidence for them conflicts, or the loan origination date is not recorded.
- `review_required`: under the current D06 path, a supported experience date range crosses the anniversary boundary.

```yaml
basis: institution_policy
mark: P
authority:
  - source: institution-ybs-pilot-thresholds
    cite: "FCA Bookletter BL-040 (revised 2023-12-29), beginning years limit, record ybs-fca-2024"
    quote: "beginning_years_limit: 10 beginning_operator: lte"
  - source: fca-ybs-faq
    cite: "FCA YBS FAQ, question 6"
    quote: "By definition, a beginning farmer has 10 years of farming experience or less."
outcomes: [eligible, not_eligible, unable_to_determine, review_required]
los: [AR-14]
```

### YBS-PERSON-SMALL-INCOME

Is the producer a small farmer? The evaluator compares the fact `annual_gross_cash_farm_income` with the income limit and the operator of the threshold record that is effective on the loan origination date. The fact is the normal annual total of crop and livestock sales, government payments, receipts from custom work, and other farm-related income (BL-040, footnote 2).

- `eligible`: the comparison is true.
- `not_eligible`: the comparison is false.
- `unable_to_determine`: the income is not recorded, the evidence for it conflicts, or the loan origination date is not recorded.

```yaml
basis: institution_policy
mark: P
authority:
  - source: institution-ybs-pilot-thresholds
    cite: "FCA Bookletter BL-040 (revised 2023-12-29), small farmer income limit, record ybs-fca-2024"
    quote: "small_farmer_income_limit: 350000 small_operator: lt"
  - source: fca-ybs-faq
    cite: "FCA YBS FAQ, question 8"
    quote: "A small farmer is defined as normally generating less than $350,000 in annual gross cash farm income (GCFI) from agricultural or aquatic products."
outcomes: [eligible, not_eligible, unable_to_determine]
los: [AR-14]
```

### YBS-ENTITY-*-CLOSELY-HELD

Is the entity closely held? A publicly held entity, or another entity that is not closely held, is in none of the three categories. There is one rule for each category. The institution records the fact `closely_held` by its own criteria.

- `not_eligible`: the case records that the entity is not closely held.
- `unable_to_determine`: the closely held fact is not recorded, or the evidence for it conflicts. The rule applies after the review rules and before the categories are derived.

```yaml
basis: institution_policy
mark: P
authority:
  - source: fca-ybs-faq
    cite: "FCA YBS FAQ, question 4, entity not closely held"
    quote: "A loan to a publicly held entity or other entity that is not closely held will not qualify for YBS coding."
  - source: fca-ybs-faq
    cite: "FCA YBS FAQ, question 4, criteria in policies and procedures"
    quote: "You should define and adequately support your criteria for closely held entities and material ownership in your policies and procedures."
  - source: institution-ybs-pilot-policy
    cite: "YBS pilot attribution policy v0.1, closely held entities"
    quote: "closely_held_rule: entity_that_is_not_closely_held_is_not_eligible"
outcomes: [not_eligible, unable_to_determine]
```

### YBS-ENTITY-*-CONFLICT

Does the evidence about ownership, control or operating responsibility conflict? There is one rule for each category.

- `review_required`: the case records an attribution conflict.

```yaml
basis: institution_policy
mark: S
authority:
  - source: institution-ybs-pilot-policy
    cite: "YBS pilot attribution policy v0.1, conflicts"
    quote: "conflict_handling: review_required"
outcomes: [review_required]
```

### YBS-ENTITY-*-TRUST

Is the control of a trust shown? A trust needs an attributed trustee and an attributed controlling person. There is one rule for each category.

- `review_required`: the entity is a trust, and the case does not attribute both roles.

```yaml
basis: institution_policy
mark: S
authority:
  - source: institution-ybs-pilot-policy
    cite: "YBS pilot attribution policy v0.1, trusts"
    quote: "trust_handling: trustee_and_controlling_person_must_be_explicitly_represented"
outcomes: [review_required]
```

### YBS-ENTITY-*-SUCCESSION

Is the attribution of a successor or reorganized entity documented? There is one rule for each category.

- `review_required`: the entity is a successor or a reorganization, and the case does not record whether the attribution is documented.

```yaml
basis: institution_policy
mark: S
authority:
  - source: institution-ybs-pilot-policy
    cite: "YBS pilot attribution policy v0.1, successors"
    quote: "successor_and_reorganization_handling: review_required_unless_documented_attribution_is_supplied"
outcomes: [review_required]
```

### YBS-ENTITY-*-ATTRIBUTION

Does the entity qualify for a category? There is one rule for each category. The required roles are owner, managing member, general partner, trustee, operator and controlling person. The institution records the fact `material_ownership_interest` of each attributed person by its own criteria.

Young and Beginning: the entity qualifies through its attributed persons. The evaluator does not test a separate producer status of the entity. One attributed person with `material_ownership_interest: true` who is eligible for the category is enough. A person who is not determined, or whose interest is not recorded, can decide the category when no other person qualifies. A person with `material_ownership_interest: false` never decides it.

Small: the entity qualifies by its own `annual_gross_cash_farm_income`. The evaluator compares it with the income limit and the operator of the threshold record that is effective on the loan origination date. The income of an attributed person is not used.

- `eligible`, Young and Beginning: the documentation is recorded as sufficient, and one attributed person or more with `material_ownership_interest: true` is eligible for the category.
- `unable_to_determine`, Young and Beginning: no such person is eligible, and an attributed person who is not determined for the category, or whose interest is not recorded, can decide it.
- `not_eligible`, Young and Beginning: no such person is eligible, and no attributed person can decide the category.
- `eligible`, Small: the income of the entity is recorded and the comparison is true.
- `not_eligible`, Small: the income of the entity is recorded and the comparison is false.
- `unable_to_determine`, Small: the income of the entity is not recorded or the evidence for it conflicts.
- `review_required`: the documentation is not recorded as sufficient, no subject with a required role is attributed, the entity kind is not recorded, or an attributed subject is not a known person of the case.

```yaml
basis: institution_policy
mark: P
authority:
  - source: fca-ybs-faq
    cite: "FCA YBS FAQ, question 4, owner with a material ownership interest"
    quote: "If at least one of the entity owners has a material ownership interest and meets the definition for young or beginning, you should code the loan as such."
  - source: fca-ybs-faq
    cite: "FCA YBS FAQ, question 4, entity alone on the note"
    quote: "If only the entity is signed on the note, use only the entity's GCFI."
  - source: institution-ybs-pilot-policy
    cite: "YBS pilot attribution policy v0.1, required roles and category rule"
    quote: "required_roles: - owner - managing_member - general_partner - trustee - operator - controlling_person entity_category_rule: one_owner_with_material_interest_qualifies"
  - source: institution-ybs-pilot-policy
    cite: "YBS pilot attribution policy v0.1, entity income"
    quote: "entity_income_rule: small_uses_the_gross_cash_farm_income_of_the_entity"
  - source: institution-ybs-pilot-policy
    cite: "YBS pilot attribution policy v0.1, documentation"
    quote: "documentation_handling: review_required_when_attribution_documentation_is_absent_or_insufficient"
outcomes: [eligible, not_eligible, unable_to_determine, review_required]
```

### YBS-CASE-*-OBLIGORS

Which category does the loan have, from its primary obligors? There is one rule for each of Young, Beginning and Small. The rule uses the results of the subjects that `primary_obligor_ids` lists, in this order:

1. `unable_to_determine`: `primary_obligor_ids` is not recorded, or it is empty.
2. `not_eligible`, each category: a primary obligor is an entity that is recorded as not closely held.

Young and Beginning, then:

- `eligible`: one primary obligor or more is eligible for the category.
- `review_required`: no primary obligor is eligible, and one or more needs review.
- `unable_to_determine`: no primary obligor is eligible, none needs review, and one or more is not determined.
- `not_eligible`: each primary obligor is not eligible for the category.

Small: the evaluator adds the `annual_gross_cash_farm_income` of all primary obligors and compares the sum with the income limit of the threshold record that is effective on the loan origination date.
The sum and comparison use decimal arithmetic. The message shows cents and the actual relation to the limit. The numeric decision fields retain their existing types.

The internal `compliance_mcp.ybs.current.evaluate_ybs_current` entry point verifies the installed offline release before it selects P-5 and the D06 and D07 rows by origination date. It preserves the legacy entry point and record ID `ybs-fca-2024`. The 2024 guidance row has its own bounded scope; the P-5 lender adoption continues from 2024. D06 and D07 apply from 2027-03-03. Their local evidence is separate from the legacy case. Income source IDs prevent duplicate counting. Missing normal-year evidence holds Small. A date range crossing the experience boundary requires review. A complete owner inventory supplies documented beneficial ownership, active producer status and votes. At most the configured number of natural persons must control strictly more than the configured vote threshold. A qualifying owner must meet the configured material percentage. Trusts, successors, mixed structures, overlap and ambiguous control require specialist review. This is a synthetic classification screen, not a Part 613 credit eligibility decision. Contract 1.0 cannot carry the required age, income and ownership evidence; the future joined adapter must return an explicit limited result rather than infer those facts.

The entry point takes the native case and an evidence object. Its optional `income`, `experience` and `entities` maps use subject IDs. Each income record supplies `signed`, `records_available`, `assessment_date`, `records_through`, `operation`, `projection_documented`, `independent_approval` and a nonempty `sources` list of `{id, amount}`. Amounts are decimal strings. Assessment and completed-year records must be available by origination. Each experience record supplies `earliest_start` and `latest_start` dates. Each entity record supplies `complete`, `ambiguous_control`, `overlap`, `mixed_structure` and an `owners` list. Each owner supplies a known person `subject_id`, decimal-string `votes` and `beneficial_ownership` percentages, and boolean `active_producer`. Complete voting and beneficial ownership totals must each equal 100 percent. The returned envelope holds the decision, verified bundle ID and limitations; for current cases it also holds selected policy row IDs and supplied local evidence. The current decision ID binds the bundle, row IDs and evidence digest. A policy text that the evaluator does not implement fails closed. Historical originations use the native path.

- `not_eligible`: the recorded sum is at or above the limit, or no primary obligor is a farmer. A sum at the limit is not Small.
- `review_required`: else, an entity primary obligor needs review for Small.
- `unable_to_determine`: else, an income is not recorded, or a primary obligor is not determined for Small.
- `eligible`: else.

```yaml
basis: institution_policy
mark: P
authority:
  - source: fca-ybs-faq
    cite: "FCA YBS FAQ, question 1"
    quote: "Only the person(s) or entity(s) primarily obligated by signature on the promissory note should be considered for YBS coding."
  - source: fca-ybs-faq
    cite: "FCA YBS FAQ, question 3"
    quote: "Gross cash farm income (GCFI) should be aggregated for all borrowers who are primarily obligated (i.e., signed) on the note."
  - source: fca-ybs-faq
    cite: "FCA YBS FAQ, question 7"
    quote: "A loan in which any of the primary obligors are bona fide farmers who meet the definition of young or beginning should be coded as such."
  - source: institution-ybs-pilot-policy
    cite: "YBS pilot attribution policy v0.1, primary obligors"
    quote: "primary_obligor_rule: loan_is_classified_from_its_primary_obligors"
outcomes: [eligible, not_eligible, unable_to_determine, review_required]
```
