---
gist: "Read me when: you change the ELIG evaluator, its tests, its response templates or its prompt."
regime: elig
prefix: ELIG
title: Eligibility of the borrower and scope of financing
revision: 3
---

# Eligibility of the borrower and scope of financing - regime specification

## Scope

The evaluator reviews one loan file at origination for a retail loan of a Farm Credit bank or association under title I or title II of the Act. It decides:

- whether the eligibility rules apply to the loan;
- whether the borrower is eligible for the financing that the lender recorded;
- whether the purpose of the loan is inside the scope of financing for that borrower;
- for a processing or marketing loan to a legal entity, whether the file documents the eligibility.

This is not a consumer protection regime. The pinned text has no exemption for a business or agricultural purpose.

The facts come from the case. The evaluator does not read documents. A fact that is not recorded is never compliance.

The case records the **eligibility basis**: the one category that the lender relies on for this loan. The categories are `farmer`, `aquatic`, `processing_marketing`, `farm_related_service` and `rural_home`. The value `none` records that the lender relies on no category.

The pinned sources are 12 CFR 613.3000, 613.3005, 613.3010, 613.3020 and 613.3030 in `compliance_mcp/elig/pack/sources/`.

The case carries one borrower. The pinned text has no rule for a second borrower, so the evaluator reviews one borrower for each case.

Order of the rules:

- When ELIG-COVERAGE is `does_not_apply`, the evaluator gives no other rule.
- When the transaction is a similar-entity participation, ELIG-COVERAGE is `unable_to_determine` and the evaluator gives no other rule. This is so also when the title is III.
- When ELIG-COVERAGE is `unable_to_determine` for another reason, the evaluator gives all other rules that the facts reach.
- ELIG-BORROWER-CATEGORY and ELIG-SPECULATION are given for each loan that the regime reaches.
- ELIG-PERSON-STATUS is given for the bases `farmer`, `aquatic` and `processing_marketing`. It is not given for a farm-related service business or a rural homeowner, because the rules of those two categories speak of an individual or a legal entity and not of a person as defined.
- ELIG-LEGAL-ENTITY is given for the bases `farmer`, `aquatic`, `processing_marketing` and `farm_related_service`.
- ELIG-FARMER is given for the basis `farmer`. ELIG-AQUATIC is given for the basis `aquatic`.
- ELIG-TOTAL-AGRICULTURAL and ELIG-NONFARM-PURPOSE are given for the bases `farmer` and `aquatic`.
- The ELIG-PM rules are given for the basis `processing_marketing`.
- ELIG-PM-BASIS is given for each basis except `processing_marketing`: `farmer`, `aquatic`, `farm_related_service` and `rural_home`.
- The ELIG-SERVICE rules are given for the basis `farm_related_service`.
- The ELIG-RURAL rules are given for the basis `rural_home`.
- When the basis is `none` or is not recorded, the evaluator gives no rule of one category.

## Out of scope

- Financing by a bank for cooperatives or an agricultural credit bank under title III, and similar-entity participations (subparts B and C).
- A participation of an association or a Farm Credit Bank in a loan under title III. Such a participation follows the eligibility rules of the originating institution (12 CFR 614.4050(b)(2)).
- The portfolio limits of processing and marketing loans and of rural home loans. They are limits on the total of an institution, not facts of one loan file.
- Institution reports and the duty of the board to adopt a policy.
- The creditworthiness of the borrower and the amount of credit.
- Funds pricing, loan servicing and the general ledger are always out of scope.

The issue file `specs/regimes/issues/elig.md` lists the duties that this specification leaves out.

## Result

Code sets the classification, the compliance result and the determination status from the outcomes of the rules. The model never sets them. The record is for one borrower.

| Case | Classification | Compliance result | Status |
| --- | --- | --- | --- |
| ELIG-COVERAGE is `does_not_apply` | Not Covered | Not Applicable | Determined |
| ELIG-COVERAGE is `unable_to_determine`, and no rule is `not_satisfied` | Unable To Determine | Unable To Determine | Unable To Determine |
| ELIG-COVERAGE is `unable_to_determine`, and one rule or more is `not_satisfied` | Unable To Determine | Potential Issue | Unable To Determine |
| ELIG-COVERAGE is `applies`, and one rule or more is `not_satisfied` | Covered | Non-Compliant | Determined |
| ELIG-COVERAGE is `applies`, no rule is `not_satisfied`, and one rule or more is `unable_to_determine` or `review_required` | Covered | Potential Issue | Determined |
| ELIG-COVERAGE is `applies`, and each rule is `satisfied` or `does_not_apply` | Covered | Compliant | Determined |
| ELIG-COVERAGE is `applies`, and one rule or more is `review_required` | Covered | as in the rows above | Review Required |

Suite convention S-1 applies. ELIG-COVERAGE is the coverage rule: it decides whether the regime covers the loan. A recorded failure is a violation only when the record shows that the duty exists. When a rule is `not_satisfied` and ELIG-COVERAGE is `unable_to_determine`, the compliance result is Potential Issue and the status is Unable To Determine, not Non-Compliant. The other rules run for information. Example: `act_title` is not recorded and speculation is recorded as a primary factor. The result is Potential Issue, not Non-Compliant. The old mapping gave the result Unable To Determine in this case; the issue entry "Coverage unable to determine with a recorded failure" names it.

Suite convention S-3 does not apply. Each requirement has the basis `regulatory` and the mark V. The specification has no requirement with the mark P or S.

## Requirements

### ELIG-COVERAGE

Do these eligibility rules apply to the loan? The rule reads the title of the Act under which the lender makes the loan, the kind of lender, and whether the transaction is a similar-entity participation.

Title III is the title of a bank for cooperatives (619.9060). An agricultural credit bank also lends under it (619.9020, 619.9140). An association (619.9050) or a Farm Credit Bank does not make a loan under title III. A record of title III with such a lender has one of two causes: the record is wrong, or the loan is a participation in a loan of another institution (614.4050(b)(2)). The evaluator cannot tell which, so the other rules run.

- `applies`: a Farm Credit bank or association makes the loan under title I or title II, and it is not a similar-entity participation.
- `does_not_apply`: the loan is made under title III by a bank for cooperatives or an agricultural credit bank, or the lender is a bank for cooperatives that makes the loan as such, or the case records that the lender is not a Farm Credit institution and not an other financing institution.
- `unable_to_determine`: the title or the kind of lender is not recorded, the lender is an other financing institution, the title is III and the lender is an association or a Farm Credit Bank (the record is wrong, or the loan is a participation), `similar_entity_participation` is not recorded, or the transaction is a similar-entity participation.

A similar-entity participation wins over title III: the outcome is `unable_to_determine` and no other rule runs. An unrecorded `similar_entity_participation` is `unable_to_determine`.

The 613.3005 quote is there because it excludes the banks for cooperatives from the objective of that section. It states which institutions that section reaches. It is not a credit rule of this requirement.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-613-3000-2026-12-07
    cite: "12 CFR 613.3000(b)"
    quote: "Farm Credit institutions that operate under titles I or II of the Act may provide financing to a bona fide farmer or rancher, or producer or harvester of aquatic products for any agricultural or aquatic purpose and for other credit needs."
  - source: ecfr-12-cfr-613-3005-2026-12-07
    cite: "12 CFR 613.3005"
    quote: "It is the objective of each bank and association, except for banks for cooperatives, to provide full credit"
  - source: ecfr-12-cfr-619-9060-2026-12-10
    cite: "12 CFR 619.9060"
    quote: "A bank for cooperatives is a bank that is operating under section 3.0 of the Act."
  - source: ecfr-12-cfr-619-9020-2026-12-10
    cite: "12 CFR 619.9020"
    quote: "Agricultural credit banks are those banks created by the merger of a Farm Credit Bank and a bank for cooperatives pursuant to section 7.0 of the Act."
  - source: ecfr-12-cfr-619-9140-2026-12-10
    cite: "12 CFR 619.9140"
    quote: "includes Farm Credit Banks, agricultural credit banks, and banks for cooperatives, but excludes bridge System banks chartered by the Farm Credit Administration Board pursuant to section 5.61C(h)(2) of the Act."
  - source: ecfr-12-cfr-614-4050-2026-12-10
    cite: "12 CFR 614.4050(b)(2)"
    quote: "Farm Credit banks and associations that are direct lenders on loans of the type it is not authorized to make, provided the borrower eligibility, membership, term, amount, loan security, and stock or participation certificate requirements of the originating institution are met; and"
outcomes: [applies, does_not_apply, unable_to_determine]
```

### ELIG-BORROWER-CATEGORY

Does the lender rely on a category of eligible borrower? The rule reads the eligibility basis.

- `satisfied`: the basis is one of the five categories.
- `not_satisfied`: the basis is `none`.
- `unable_to_determine`: the basis is not recorded or is another value.

This rule does not decide that the borrower meets the category. The rules of the category do that.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-613-3000-2026-12-07
    cite: "12 CFR 613.3000(b)"
    quote: "may provide financing to a bona fide farmer or rancher, or producer or harvester of aquatic products for any agricultural or aquatic purpose and for other credit needs."
  - source: ecfr-12-cfr-613-3010-2026-12-07
    cite: "12 CFR 613.3010(a)"
    quote: "A borrower is eligible for financing for a processing or marketing operation under titles I and II of the Act only if the borrower:"
  - source: ecfr-12-cfr-613-3020-2026-12-07
    cite: "12 CFR 613.3020(a)"
    quote: "An individual or legal entity that furnishes farm-related services to farmers and ranchers that are directly related to their agricultural production is eligible to borrow"
  - source: ecfr-12-cfr-613-3030-2026-12-07
    cite: "12 CFR 613.3030(b)"
    quote: "Any rural homeowner is eligible to obtain financing on a rural home."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ELIG-PERSON-STATUS

Is an individual borrower a "person" of the subpart? The rule reads whether the borrower is an individual or a legal entity, and the citizenship or immigration status of an individual.

- `satisfied`: the individual is a citizen of the United States, or a foreign national lawfully admitted for permanent residency or on a visa that authorizes the individual to own property or to operate or manage a business or a legal entity.
- `not_satisfied`: the case records that the individual is none of these.
- `unable_to_determine`: the kind of borrower or the status is not recorded.
- `does_not_apply`: the borrower is a legal entity.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-613-3000-2026-12-07
    cite: "12 CFR 613.3000(a)(3)"
    quote: "Person means a legal entity or an individual who is a citizen of the United States or a foreign national who has been lawfully admitted into the United States either for permanent residency pursuant to 8 U.S.C. 1101(a)(20) or on a visa pursuant to a provision in 8 U.S.C. 1101(a)(15) that authorizes such individual to own property or operate or manage a business or a legal entity."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### ELIG-LEGAL-ENTITY

Is a borrower that is not an individual a legal entity of the subpart? The rule reads the kind of borrower, the law under which the entity was established, and whether it is legally authorized to conduct a business.

- `satisfied`: the entity was established under the law of the United States, a State, Puerto Rico, the District of Columbia or a tribal authority, and it is authorized to conduct a business.
- `not_satisfied`: one of these two facts is recorded as not met.
- `unable_to_determine`: the kind of borrower or one of these facts is not recorded, and no fact is recorded as not met.
- `does_not_apply`: the borrower is an individual.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-613-3000-2026-12-07
    cite: "12 CFR 613.3000(a)(2)"
    quote: "Legal entity means any partnership, corporation, estate, trust, or other legal entity that is established pursuant to the laws of the United States, any State thereof, the Commonwealth of Puerto Rico, the District of Columbia, or any tribal authority and is legally authorized to conduct a business."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### ELIG-FARMER

Is the borrower a bona fide farmer or rancher? The rule reads whether the borrower owns agricultural land and whether the borrower is engaged in the production of agricultural products.

Agricultural land is defined in 12 CFR 619.9025: land "devoted to or available for the production of crops and other products such as but not limited to fruits and timber or for the raising of livestock". The case records the fact; the lender decides which land counts. See the issue file for the terms that stay open.

- `satisfied`: one of the two facts is recorded as true. Aquatic products under controlled conditions are agricultural products.
- `not_satisfied`: both facts are recorded as false.
- `unable_to_determine`: neither fact is true, and one or both are not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-613-3000-2026-12-07
    cite: "12 CFR 613.3000(a)(1)"
    quote: "Bona fide farmer or rancher means a person owning agricultural land or engaged in the production of agricultural products, including aquatic products under controlled conditions."
  - source: ecfr-12-cfr-619-9025-2026-12-10
    cite: "12 CFR 619.9025"
    quote: "Land improved or unimproved which is devoted to or available for the production of crops and other products such as but not limited to fruits and timber or for the raising of livestock."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ELIG-AQUATIC

Is the borrower a producer or harvester of aquatic products? The rule reads whether the borrower produces or harvests aquatic products, whether this is for economic gain, and whether it is in open waters under uncontrolled conditions.

- `satisfied`: the three facts are recorded as true.
- `not_satisfied`: one or more is recorded as false.
- `unable_to_determine`: none is false, and one or more is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-613-3000-2026-12-07
    cite: "12 CFR 613.3000(a)(4)"
    quote: "Producer or harvester of aquatic products means a person engaged in producing or harvesting aquatic products for economic gain in open waters under uncontrolled conditions."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ELIG-SPECULATION

Is investment in agricultural assets for speculative appreciation a primary factor of the credit? The rule reads the recorded finding of the lender.

- `satisfied`: the case records that speculative appreciation is not a primary factor.
- `not_satisfied`: the case records that it is a primary factor.
- `unable_to_determine`: it is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-613-3005-2026-12-07
    cite: "12 CFR 613.3005"
    quote: "Credit shall not be extended where investment in agricultural assets for speculative appreciation is a primary factor."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ELIG-TOTAL-AGRICULTURAL

When a less than full-time farmer gets credit for other requirements, is the total credit primarily agricultural? The rule reads whether the borrower is full-time (primary business and vocation is farming, ranching, or producing or harvesting aquatic products), whether the loan includes credit for other requirements, whether the total credit is primarily an agricultural loan, whether the borrower is a preferred part-time farmer, and the kinds of other credit.

Section 613.3005 is a limit on the scope of financing, not only an objective. The agency says that section 613.3005 continues to govern the scope of financing for both agricultural and non-agricultural purposes (62 FR 4429 at 4436, question 7 of the issue file). A lender that records that the total credit is not primarily agricultural therefore breaches the section.

For the bases `farmer` and `aquatic`, an aquatic purpose counts with the agricultural purposes. Other credit is credit for a need that is not agricultural and not aquatic (12 CFR 613.3000(b); 62 FR 4429 at 4436, question 6 of the issue file).

A preferred part-time farmer carries on a valid agricultural operation and either needs off-farm employment to supplement farm income or desires to supplement off-farm income by living in a rural area. The preferred position covers mortgages, other agricultural purposes and family needs only. The fact `other_credit_kinds` records the kinds of other credit: `mortgage`, `family_needs` or `other`.

- `satisfied`: the borrower is full-time, or the loan includes no credit for other requirements, or the total credit is primarily agricultural, or the borrower is a preferred part-time farmer and each recorded kind of other credit is `mortgage` or `family_needs`.
- `not_satisfied`: the borrower is not full-time, the loan includes credit for other requirements, the total credit is not primarily agricultural, and the borrower is not a preferred part-time farmer or one kind of other credit or more is `other`.
- `unable_to_determine`: no condition of `satisfied` is recorded as true, and a needed fact is not recorded. For a preferred part-time farmer, `other_credit_kinds` that is not recorded is a needed fact: the preferred position gives no pass.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-613-3005-2026-12-07
    cite: "12 CFR 613.3005"
    quote: "conservative credit to less than full-time farmers for agricultural enterprises, and more restricted credit for other credit requirements as needed to ensure a sound credit package or to accommodate a borrower's needs as long as the total credit results in being primarily an agricultural loan. However, the part-time farmer who needs to seek off-farm employment to supplement farm income or who desires to supplement off-farm income by living in a rural area and is carrying on a valid agricultural operation, shall have availability of credit for mortgages, other agricultural purposes, and family needs in the preferred position along with full-time farmers."
  - source: fr-62-4429
    cite: "62 FR 4429 (Jan. 30, 1997) at 4436"
    quote: "will continue to govern the scope of financing for both agricultural and non-agricultural purposes."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ELIG-NONFARM-PURPOSE

For an applicant whose business is essentially other than farming, is the credit for agricultural needs only? The rule reads that fact, whether the loan includes credit for a need that is not agricultural, whether the borrower is a preferred part-time farmer, and the kinds of other credit.

For the bases `farmer` and `aquatic`, an aquatic purpose counts with the agricultural purposes. Credit for a need that is not agricultural is credit for a need that is not agricultural and not aquatic (12 CFR 613.3000(b); 62 FR 4429 at 4436, question 6 of the issue file). This is the same fact that ELIG-TOTAL-AGRICULTURAL reads.

- `satisfied`: the business of the applicant is not essentially other than farming, or the loan finances agricultural needs only.
- `not_satisfied`: the business is essentially other than farming, the loan finances another need, and the borrower is not a preferred part-time farmer or one kind of other credit or more is `other`.
- `review_required`: the business is essentially other than farming, the loan finances another need, the borrower is a preferred part-time farmer, and each kind of other credit is `mortgage` or `family_needs`. A reviewer judges the case.
- `unable_to_determine`: no condition of `satisfied` is recorded as true, and one of the facts is not recorded. For a preferred part-time farmer, `other_credit_kinds` that is not recorded is such a fact.

The preferred position covers mortgages, other agricultural purposes and family needs only. It gives no pass for another kind of credit. See the issue file.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-613-3005-2026-12-07
    cite: "12 CFR 613.3005"
    quote: "Loans to farmers shall be on an increasingly conservative basis as the emphasis moves away from the full-time bona fide farmer to the point where agricultural needs only will be financed for the applicant whose business is essentially other than farming."
  - source: fr-62-4429
    cite: "62 FR 4429 (Jan. 30, 1997) at 4436"
    quote: "authorized to finance the agricultural, aquatic and other credit needs of bona fide farmers, ranchers and aquatic producers or harvesters."
outcomes: [satisfied, not_satisfied, unable_to_determine, review_required]
```

### ELIG-PM-ELIGIBILITY

Is the borrower eligible for financing of a processing or marketing operation? The rule reads five paths. The borrower must meet one path.

1. The borrower is a bona fide farmer, rancher, or producer or harvester of aquatic products who regularly produces some of the throughput.
2. The borrower is a legal entity. Eligible borrowers own more than 50 percent of the voting stock or equity and regularly produce some of the throughput.
3. The borrower is a legal entity. Eligible borrowers own 50 percent or less, regularly produce some of the throughput, and have majority voting control or are a majority of the persons who exercise control.
4. The borrower is a legal entity. Eligible borrowers own at least 25 percent, regularly produce 20 percent or more of the throughput, and keep representation on the board or in the management.
5. The borrower is a legal entity that is a direct extension or outgrowth of the operation of an eligible borrower. It was created primarily to process or market that throughput, it supports that operation, the two are functionally integrated, and the eligible borrower gives at least 20 percent of the throughput of the entity, or the entity receives at least 50 percent of the total output of the eligible borrower for that commodity.

- `satisfied`: the recorded facts meet each condition of one path or more, and no recorded facts conflict.
- `not_satisfied`: each path has a condition that is recorded as not met.
- `unable_to_determine`: no path is met, and one path or more has no failed condition and a fact that is not recorded. Or the recorded facts conflict.

Recorded facts conflict when the case records that eligible owners regularly produce 20 percent or more of the throughput (path 4) and also records that eligible owners do not regularly produce some of the throughput. The share is more than none, so the two facts cannot both be true. The conflict is `unable_to_determine`, with the two facts as the open facts, also when path 4 is otherwise met. A reviewer settles which fact is wrong.

The case also records the path that the lender relies on. ELIG-PM-INTEGRATION reads that recorded path, and the paths that the facts meet. ELIG-PM-DOCUMENTATION and ELIG-PM-INTENT do not read the path.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-613-3010-2026-12-07
    cite: "12 CFR 613.3010(a)(1)"
    quote: "Is a bona fide farmer, rancher, or producer or harvester of aquatic products who regularly produces some portion of the throughput used in the processing or marketing operation; or"
  - source: ecfr-12-cfr-613-3010-2026-12-07
    cite: "12 CFR 613.3010(a)(2)"
    quote: "in which eligible borrowers under § 613.3000(b) own more than 50 percent of the voting stock or equity and regularly produce some portion of the throughput used in the processing or marketing operation; or"
  - source: ecfr-12-cfr-613-3010-2026-12-07
    cite: "12 CFR 613.3010(a)(3)"
    quote: "in which eligible borrowers under § 613.3000(b) own 50 percent or less of the voting stock or equity, regularly produce some portion of the throughput used in the processing or marketing operation and: (i) Exercise majority voting control over the legal entity; or (ii) Constitute a majority of the directors of a corporation, general partners of a limited partnership, or managing members of a limited liability company who exercise control over the legal entity"
  - source: ecfr-12-cfr-613-3010-2026-12-07
    cite: "12 CFR 613.3010(a)(4)"
    quote: "(i) Own at least 25 percent of the voting stock or equity in the processing or marketing operation; (ii) Regularly produce 20 percent or more of the throughput used in the processing or marketing operation; (iii) Maintain representation on the board of directors or in the applicable management structure of the entity."
  - source: ecfr-12-cfr-613-3010-2026-12-07
    cite: "12 CFR 613.3010(a)(5)"
    quote: "Is a legal entity not eligible under paragraph (a)(1) of this section that is a direct extension or outgrowth of an eligible borrower's operation and meets all of the following criteria: (i) The legal entity was created for the primary purpose of processing or marketing the eligible borrower's throughput and would not exist but for the eligible borrower's involvement, (ii) The legal entity fulfills a business need and supports the operation of the eligible borrower through product branding or other value-added business activity directly related to the operations of the eligible borrower, (iii) The legal entity and the eligible borrower coordinate to operate in a functionally integrated manner, and (iv) The legal entity regularly receives throughput produced by the eligible borrower representing either: (A) At least 20 percent of the throughput used by the legal entity in the processing or marketing operation; or (B) At least 50 percent of the eligible borrower's total output of the commodity processed or marketed."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ELIG-PM-BASIS

Does the loan finance a processing or marketing operation under another basis? The rule applies the "only if" of 12 CFR 613.3010(a) to a loan that the lender records with a basis other than `processing_marketing`. It reads the eligibility basis and a fact that records whether the loan finances a processing or marketing operation.

A borrower is eligible for such financing only if it meets one of the paths of ELIG-PM-ELIGIBILITY. A lender that relies on another basis for such a loan does not show a path, so the loan fails the rule. The lender records the basis `processing_marketing` to have the paths tested. A farm-related service business has no such guard: 12 CFR 613.3020(a) has no "only if".

- `satisfied`: the case records that the loan does not finance a processing or marketing operation.
- `not_satisfied`: the case records that the loan finances a processing or marketing operation.
- `unable_to_determine`: the fact is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-613-3010-2026-12-07
    cite: "12 CFR 613.3010(a)"
    quote: "A borrower is eligible for financing for a processing or marketing operation under titles I and II of the Act only if the borrower:"
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ELIG-PM-DOCUMENTATION

For a legal entity, does the file hold the documentation that the procedures of the institution require, at or before the time of the loan? The board must adopt a policy that makes the institution develop and implement procedures to document the facts that make the entity eligible. The rule checks the file for the record that these procedures produce. It reads the kind of borrower, the date of the documentation and the loan closing date. With no closing, it reads only whether the documentation exists.

The duty is for each legal entity with a loan under 12 CFR 613.3010, on each path, also path 1. The pinned text does not limit it by path.

"The time a loan is made" is the time before the lender disburses money to a borrower with a legal obligation to repay (73 FR 30460 at 30474). The closing date is the recorded date for it. `loan_closed: false` records that the loan did not close.

- `satisfied`: the documentation is dated on or before the closing date, or it exists and the loan did not close.
- `not_satisfied`: the loan closed (the case records `loan_closed: true`, or a closing date and no `loan_closed`), and the case records no documentation or a date after the closing date.
- `unable_to_determine`: the kind of borrower, the documentation or a needed date is not recorded. Or the loan did not close and the case records no documentation: the time limit has not passed, and the documentation is the open fact. Or `loan_closed` and the closing date are both not recorded. Or the case records `loan_closed: false` with a closing date.
- `does_not_apply`: the borrower is an individual.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-613-3010-2026-12-07
    cite: "12 CFR 613.3010(d)"
    quote: "board of directors of each System institution making processing and marketing loans to legal entities under authority of this section must adopt a policy that addresses eligibility requirements for such entities and ensures that the institution, at a minimum, develops and implements:"
  - source: ecfr-12-cfr-613-3010-2026-12-07
    cite: "12 CFR 613.3010(d)(1)(i)"
    quote: "Eligible borrower ownership, control, throughput, integration of operations and other factors, as applicable, sufficient to establish eligibility of legal entities at the time a loan is made under this section; and"
  - source: ecfr-12-cfr-613-3010-2026-12-07
    cite: "12 CFR 613.3010(d)(1)"
    quote: "Procedures on how, at or before the time a loan is made, the institution will document:"
  - source: fr-73-30460
    cite: "73 FR 30460 (May 28, 2008) at 30474"
    quote: "eligibility for a System loan is always determined at or before the time the loan is"
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### ELIG-PM-INTENT

For a legal entity, does the file hold the record of its plan and intent to keep the facts of eligibility during the loan, as the procedures of the institution require? The rule checks the file for the record that these procedures produce. It reads the kind of borrower, the date of the plan and the loan closing date, as ELIG-PM-DOCUMENTATION does. It applies to each legal entity on each path, and "the time a loan is made" has the reading given there.

- `satisfied`: the plan is dated on or before the closing date, or it exists and the loan did not close.
- `not_satisfied`: the loan closed (the case records `loan_closed: true`, or a closing date and no `loan_closed`), and the case records no plan or a date after the closing date.
- `unable_to_determine`: the kind of borrower, the plan or a needed date is not recorded. Or the loan did not close and the case records no plan. Or `loan_closed` and the closing date are both not recorded. Or the case records `loan_closed: false` with a closing date.
- `does_not_apply`: the borrower is an individual.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-613-3010-2026-12-07
    cite: "12 CFR 613.3010(d)"
    quote: "board of directors of each System institution making processing and marketing loans to legal entities under authority of this section must adopt a policy that addresses eligibility requirements for such entities and ensures that the institution, at a minimum, develops and implements:"
  - source: ecfr-12-cfr-613-3010-2026-12-07
    cite: "12 CFR 613.3010(d)(1)(ii)"
    quote: "Each legal entity's plan and intent for maintaining eligible borrower ownership, control, throughput, and integration of operations, as applicable, during the duration of the loan;"
  - source: ecfr-12-cfr-613-3010-2026-12-07
    cite: "12 CFR 613.3010(d)(1)"
    quote: "Procedures on how, at or before the time a loan is made, the institution will document:"
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### ELIG-PM-INTEGRATION

For a loan made under paragraph (a)(5), does the file show that the procedures for functional integration were applied? The procedures must require consideration of all relevant facts and circumstances. The three factors of (d)(3) are examples ("which include"), not a closed list. The rule checks the file for the record that these procedures produce. It reads whether the file shows that the lender considered shared resources, coordination or reliance, and economic dependence.

The rule applies when the lender relies on path 5, or when path 5 is the only path that the recorded facts meet. A loan to such a borrower is made under paragraph (a)(5), and the duty of (d)(3) stays whatever path the lender records.

- `satisfied`: each of the three factors is recorded as considered.
- `not_satisfied`: one or more is recorded as not considered.
- `unable_to_determine`: the path that the lender relies on is not recorded, or none is recorded as not considered and one or more is not recorded. Or the lender records path 1 to 4 and the recorded facts meet path 5 only, and a factor is not recorded.
- `does_not_apply`: the lender records path 1 to 4, and path 5 is not the only path that the recorded facts meet.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-613-3010-2026-12-07
    cite: "12 CFR 613.3010(d)"
    quote: "board of directors of each System institution making processing and marketing loans to legal entities under authority of this section must adopt a policy that addresses eligibility requirements for such entities and ensures that the institution, at a minimum, develops and implements:"
  - source: ecfr-12-cfr-613-3010-2026-12-07
    cite: "12 CFR 613.3010(d)(3)"
    quote: "Procedures for determining functional integration for loans made under paragraph (a)(5) of this section that require consideration of all relevant facts and circumstances, which include the extent to which: (i) The operations share resources such as management, employees, facilities, and equipment; (ii) The operations are conducted in coordination with or reliance upon each other; and (iii) The eligible borrower and legal entity are dependent upon each other for economic success."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### ELIG-SERVICE-BORROWER

Does the borrower furnish farm-related services to farmers and ranchers? The rule reads whether the borrower furnishes services to farmers and ranchers and whether the services are directly related to their agricultural production.

- `satisfied`: both facts are recorded as true.
- `not_satisfied`: one of them is recorded as false.
- `unable_to_determine`: none is false, and one or both are not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-613-3020-2026-12-07
    cite: "12 CFR 613.3020(a)"
    quote: "An individual or legal entity that furnishes farm-related services to farmers and ranchers that are directly related to their agricultural production is eligible to borrow from a Farm Credit bank or association that operates under titles I or II of the Act."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ELIG-SERVICE-PURPOSE

May the lender finance the activity of this loan? The rule reads the share of annual income from farm-related services (on a gross sales or net sales basis) and the activity that the loan finances: a farm-related service, another farm-related business activity, or another activity.

- `satisfied`: the activity is a farm-related service. Or the share is more than 50 percent and the activity is another farm-related business activity.
- `not_satisfied`: the activity is not farm-related. Or the share is 50 percent or less and the activity is not a farm-related service.
- `unable_to_determine`: the activity is not recorded, or the share is not recorded and the result depends on it.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-613-3020-2026-12-07
    cite: "12 CFR 613.3020(b)(1)"
    quote: "All of the farm-related business activities of an eligible borrower who derives more than 50 percent of its annual income (as consistently measured on either a gross sales or net sales basis) from furnishing farm-related services"
  - source: ecfr-12-cfr-613-3020-2026-12-07
    cite: "12 CFR 613.3020(b)(2)"
    quote: "Only the farm-related services activities of an eligible borrower who derives 50 percent or less of its annual income (as consistently measured on either a gross sales or net sales basis)"
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ELIG-SERVICE-LIMIT

For a lender under section 1.7(a) of the Act, is the loan limited to the permitted uses? The rule reads whether the lender operates under section 1.7(a) and each use of the loan proceeds: necessary capital structures, equipment, initial working capital, or another use.

- `satisfied`: each use is one of the three permitted uses.
- `not_satisfied`: one use or more is another use.
- `unable_to_determine`: it is not recorded whether the lender operates under section 1.7(a) and the result depends on it, or the uses are not recorded.
- `does_not_apply`: the lender does not operate under section 1.7(a).

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-613-3020-2026-12-07
    cite: "12 CFR 613.3020(c)"
    quote: "The authority of Farm Credit banks and associations operating under section 1.7(a) of the Act to finance eligible farm-related service businesses under paragraphs (b)(1) and (b)(2) of this section is limited to necessary capital structures, equipment, and initial working capital."
outcomes: [satisfied, not_satisfied, unable_to_determine, does_not_apply]
```

### ELIG-RURAL-HOMEOWNER

Is the borrower a rural homeowner? The rule reads whether the borrower is an individual, whether the borrower resides in a rural area when the loan is made, and whether the borrower is a bona fide farmer, rancher, or producer or harvester of aquatic products. The text says "resides". The direct final rule 66 FR 28641 at 28642 says that the definition "explicitly requires an eligible rural homeowner to reside in a rural area". Section 1.11 of the Act (12 U.S.C. 2019(b)(1)) allows loans to "rural residents" for rural housing financing. These two sources explain the text; they are not authorities of this rule.

- `satisfied`: an individual who resides in a rural area and is not a farmer, rancher or aquatic producer.
- `not_satisfied`: the borrower is recorded as not an individual, or as a farmer, rancher or aquatic producer. Or the borrower is recorded as not residing in a rural area, and the borrower will not occupy the financed home as principal residence.
- `review_required`: the borrower is recorded as not residing in a rural area, no other condition is recorded as not met, and the borrower will occupy the financed home as principal residence (`borrower_will_occupy_as_principal_residence` is true). A buyer who moves to the home is not a pass and not a failure; a reviewer decides.
- `unable_to_determine`: none is recorded as not met, and one or more is not recorded. Or the borrower is recorded as not residing in a rural area, and `borrower_will_occupy_as_principal_residence` is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-613-3030-2026-12-07
    cite: "12 CFR 613.3030(a)(1)"
    quote: "Rural homeowner means an individual who resides in a rural area and is not a bona fide farmer, rancher, or producer or harvester of aquatic products."
outcomes: [satisfied, not_satisfied, unable_to_determine, review_required]
```

### ELIG-RURAL-AREA

Is the home in a rural area? Paragraph (a)(2) requires a home "located in a rural area", and paragraph (a)(3) defines a rural area. The rule reads whether the home is in a State or Puerto Rico, whether it is in open country or in a town or village, and the population of the town or village.

- `satisfied`: the home is in a State or Puerto Rico, in open country or in a town or village of not more than 2,500 persons.
- `not_satisfied`: the home is outside these places, or the town or village has more than 2,500 persons.
- `unable_to_determine`: the location or a needed population is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-613-3030-2026-12-07
    cite: "12 CFR 613.3030(a)(3)"
    quote: "Rural area means open country within a State or the Commonwealth of Puerto Rico, which may include a town or village that has a population of not more than 2,500 persons."
  - source: ecfr-12-cfr-613-3030-2026-12-07
    cite: "12 CFR 613.3030(a)(2)"
    quote: "Rural home means a single-family moderately priced dwelling located in a rural area that will be owned and occupied as the rural homeowner's principal residence."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ELIG-RURAL-DWELLING

Is the dwelling a single-family dwelling that the borrower will own and occupy as the principal residence? The rule reads these three facts.

- `satisfied`: the three facts are recorded as true.
- `not_satisfied`: one or more is recorded as false.
- `unable_to_determine`: none is false, and one or more is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-613-3030-2026-12-07
    cite: "12 CFR 613.3030(a)(2)"
    quote: "Rural home means a single-family moderately priced dwelling located in a rural area that will be owned and occupied as the rural homeowner's principal residence."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ELIG-RURAL-PRICE

Is the home moderately priced? The rule reads the basis of the determination, the value of the home, the 75th percentile value of the housing data for the rural area, and whether the data come from a credible, independent and recognized source.

- `satisfied`: the data come from such a source, and the value is at or below the 75th percentile.
- `review_required`: the lender relies on the criteria of section 8.0 of the Act. Or the data come from such a source, the value is above the 75th percentile, and `lender_determined_moderately_priced` is recorded as true.
- `not_satisfied`: the case records that the data do not come from such a source. Or the value is above the 75th percentile and `lender_determined_moderately_priced` is recorded as false.
- `unable_to_determine`: the basis, the value, the percentile value or the source fact is not recorded. Or the value is above the 75th percentile and `lender_determined_moderately_priced` is not recorded.

The 75th percentile is a line of deemed compliance, not a cap. The lender can determine that a home above the line is moderately priced, if the lender documents the determination (62 FR 4429 at 4439, question 9). A reviewer judges if the documentation justifies the determination. A determination that is not recorded is not a failure.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-613-3030-2026-12-07
    cite: "12 CFR 613.3030(a)(4)(i)"
    quote: "Satisfies the criteria in section 8.0 of the Act pertaining to rural home loans that collateralize securities that are guaranteed by the Federal Agricultural Mortgage Corporation; or"
  - source: ecfr-12-cfr-613-3030-2026-12-07
    cite: "12 CFR 613.3030(a)(4)(ii)"
    quote: "Is otherwise determined to be moderately priced for housing values for the rural area where it is located, as documented by data from a credible, independent, and recognized national or regional source, such as a Federal, State, or local government agency, or an industry source. Housing values at or below the 75th percentile of values reflected in such data will be deemed moderately priced."
  - source: fr-62-4429
    cite: "62 FR 4429 (Jan. 30, 1997) at 4439"
    quote: "FCS institutions will be permitted to finance rural housing that exceeds the 75th percentile of housing values in a rural area only if they determine that the housing in question is moderately priced for the rural community where it is located"
outcomes: [satisfied, not_satisfied, unable_to_determine, review_required]
```

### ELIG-RURAL-PURPOSE

Is the purpose of the loan permitted for a rural homeowner? The rule reads the purpose.

- `satisfied`: the purpose is to buy, build, remodel, improve or repair a rural home, or to refinance existing indebtedness on it.
- `not_satisfied`: the case records another purpose.
- `unable_to_determine`: the purpose is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-613-3030-2026-12-07
    cite: "12 CFR 613.3030(c)"
    quote: "Loans may be made to rural homeowners for the purpose of buying, building, remodeling, improving, repairing rural homes, and refinancing existing indebtedness thereon."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### ELIG-RURAL-ONE-HOME

Does the borrower have System loans on only one rural home? The rule reads the number of rural homes with a Farm Credit System loan after this loan.

- `satisfied`: the number is one.
- `not_satisfied`: the number is more than one.
- `unable_to_determine`: it is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-613-3030-2026-12-07
    cite: "12 CFR 613.3030(b)"
    quote: "No borrower shall have a loan from the Farm Credit System on more than one rural home at any one time."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```
