---
gist: "Read me when: you change the YBS evaluator, its tests, its response templates or its prompt."
regime: ybs
prefix: YBS
title: Young, beginning and small farmers and ranchers (12 CFR 614.4165)
revision: 2
---

# Young, beginning and small farmers and ranchers (12 CFR 614.4165) - regime specification

## Scope

The evaluator classifies each subject of one case as Young, Beginning and Small. A subject is a person or an entity. The evaluator takes the facts from the case. It does not read documents. A fact that is not recorded is never compliance.

12 CFR 614.4165 requires each direct lender association to have a program for young, beginning and small farmers, ranchers, and producers or harvesters of aquatic products. The pinned text does not define the words "young", "beginning" and "small". It also does not say how to classify an entity. Those rules are institution policy of the demonstration (mark S).

The thresholds are in the threshold record of the pack that is effective on the evaluation date. When no record is effective on that date, the evaluator makes no rule result, and the classification is "Unable To Determine".

The institution sets the limits in the threshold record. They are demonstration values. No FCA guidance is pinned, and the evaluator does not rely on any. The measurement date is the evaluation date of the case. The age is calculated to that date, and the years of farming and the sales are the values that the case records.

Results for a person:

- A person who is not a recorded agricultural producer gets only the producer rules. There is one rule for each of the three categories.
- A recorded producer gets the age, experience and sales rules.

Results for an entity: at most one family of entity rules applies to an entity, with one rule for each of the three categories. The evaluator uses this order:

1. YBS-ENTITY-*-CONFLICT.
2. YBS-ENTITY-*-ATTRIBUTION, when the documentation is recorded as absent or no attributed person has a required role.
3. YBS-ENTITY-*-TRUST.
4. YBS-ENTITY-*-SUCCESSION.
5. YBS-ENTITY-*-ATTRIBUTION, when the documentation is not recorded.
6. YBS-ENTITY-*-ATTRIBUTION, with the categories derived from the attributed persons.

The classification of a subject:

- "Review Required" when one category or more needs review.
- Else "Unable To Determine" when one category or more is not determined.
- Else the names of the eligible categories, or "Not Eligible".

The record gives the classification of the requested subjects. When the requested subjects have different classifications, the record is "Review Required".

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

- `not_eligible`: the case records that the person is not an agricultural producer.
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
outcomes: [not_eligible, unable_to_determine]
```

### YBS-PERSON-YOUNG-DOB

Can the age of a producer be calculated? This rule applies when it cannot.

- `unable_to_determine`: the date of birth is not recorded, the evidence for it conflicts, or the date is after the evaluation date.

```yaml
basis: institution_policy
mark: S
authority:
  - source: institution-ybs-pilot-thresholds
    cite: "YBS pilot threshold schedule v0.1, young age limit"
    quote: "young_age_limit: 35 young_operator: lt"
outcomes: [unable_to_determine]
```

### YBS-PERSON-YOUNG-AGE

Is the producer young? The age is the number of full years from the date of birth to the evaluation date. The evaluator compares it with the young age limit and the operator of the effective threshold record. This rule applies when the date of birth is recorded and is not after the evaluation date.

- `eligible`: the comparison is true.
- `not_eligible`: the comparison is false.

```yaml
basis: institution_policy
mark: S
authority:
  - source: institution-ybs-pilot-thresholds
    cite: "YBS pilot threshold schedule v0.1, young age limit"
    quote: "young_age_limit: 35 young_operator: lt"
outcomes: [eligible, not_eligible]
los: [AR-14]
```

### YBS-PERSON-BEGINNING-EXPERIENCE

Is the producer a beginning farmer? The evaluator compares the years of farming with the experience limit and the operator of the effective threshold record.

- `eligible`: the comparison is true.
- `not_eligible`: the comparison is false.
- `unable_to_determine`: the years of farming are not recorded, or the evidence for them conflicts.

```yaml
basis: institution_policy
mark: S
authority:
  - source: institution-ybs-pilot-thresholds
    cite: "YBS pilot threshold schedule v0.1, beginning years limit"
    quote: "beginning_years_limit: 10 beginning_operator: lte"
outcomes: [eligible, not_eligible, unable_to_determine]
los: [AR-14]
```

### YBS-PERSON-SMALL-SALES

Is the producer a small farmer? The evaluator compares the annual gross agricultural sales with the sales limit and the operator of the effective threshold record.

- `eligible`: the comparison is true.
- `not_eligible`: the comparison is false.
- `unable_to_determine`: the sales are not recorded, or the evidence for them conflicts.

```yaml
basis: institution_policy
mark: S
authority:
  - source: institution-ybs-pilot-thresholds
    cite: "YBS pilot threshold schedule v0.1, small farmer sales limit"
    quote: "small_farmer_sales_limit: 400000 small_operator: lte"
  - source: institution-ybs-pilot-thresholds
    cite: "YBS pilot threshold schedule v0.1, earlier small farmer sales limit"
    quote: "small_farmer_sales_limit: 250000 small_operator: lte"
outcomes: [eligible, not_eligible, unable_to_determine]
los: [AR-14]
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
    quote: "trust_handling: trustee_and_beneficial_control_must_be_explicitly_represented"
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

Does the entity qualify for a category through the persons who own, control or operate it? There is one rule for each category. The required roles are owner, managing member, general partner, trustee, operator and controlling person. An entity qualifies through these persons only. The evaluator does not test a separate producer status of the entity.

- `eligible`: the documentation is recorded as sufficient, and all attributed persons are eligible for the category.
- `not_eligible`: the documentation is recorded as sufficient, all attributed persons are determined for the category, and one or more of them is not eligible.
- `unable_to_determine`: one attributed person or more is not determined for the category, and no attributed subject needs review.
- `review_required`: the documentation is not recorded as sufficient, no subject with a required role is attributed, an attributed subject is not a known person of the case, or an attributed person needs review.

```yaml
basis: institution_policy
mark: S
authority:
  - source: institution-ybs-pilot-policy
    cite: "YBS pilot attribution policy v0.1, required roles and category rule"
    quote: "required_roles: - owner - managing_member - general_partner - trustee - operator - controlling_person entity_category_rule: all_attributable_people_must_qualify"
  - source: institution-ybs-pilot-policy
    cite: "YBS pilot attribution policy v0.1, documentation"
    quote: "documentation_handling: review_required_when_attribution_documentation_is_absent_or_insufficient"
outcomes: [eligible, not_eligible, unable_to_determine, review_required]
```
