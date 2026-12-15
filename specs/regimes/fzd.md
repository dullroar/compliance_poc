---
gist: "Read me when: you change the FZD (flood) evaluator, its tests, its response templates or its prompt."
regime: fzd
prefix: FZD
title: Flood zone determination and flood insurance (12 CFR part 614, subpart S)
revision: 3
---

# Flood zone determination and flood insurance - regime specification

## Scope

The evaluator decides the flood duties of a System institution for one loan transaction that makes, increases, extends or renews a loan. A loan that the institution gets through table funding is a loan that it makes.

The evaluator uses facts of the case. It does not make a flood zone determination. The status of the special flood hazard area (SFHA), the availability of insurance, the type of structure and the type of policy are supplied facts. The structure value "building" means a building as 12 CFR 614.4925 defines it. The value "mobile home" means a mobile home on a permanent foundation, and it does not include a recreational vehicle.

The requirements are for these subjects: applicability, the standard flood hazard determination form, the amount and kind of insurance, the notice of special flood hazards, escrow, the escrow notice, force placement and the notice of the servicer identity to FEMA.

The pinned sources are 12 CFR 614.4925, 614.4930, 614.4935, 614.4940, 614.4945 and 614.4955, as issued on 2026-10-07, and 12 CFR 614.4920, 614.4932, 614.4950 and 614.4960, as issued on 2026-12-10. A source of a rule says what the rule tests. Where the text does not give a method, the requirement says which reading it uses, and the issue file records it.

The pinned text applies to a transaction date of 2019-07-01 or later. This is the effective date of the amendment of 2019 (84 FR 4953), which is not pinned. For an earlier transaction date, the evaluator gives Unable To Determine. Each other section of subpart S, and appendix A and appendix B, is not pinned.

## Out of scope

- Funds pricing, loan servicing and the general ledger. This includes the operation of an escrow account (614.4935(a)(4)), a later start of escrow when an exception ends (614.4935(a)(3)), the option to escrow for loans that were outstanding in 2016 (614.4935(d)), and the termination and refund of force-placed insurance (614.4945(b)).
- A flood zone determination, the reading of a flood map and map revisions.
- The wording of the notice forms. Appendix A and appendix B of the subpart are not pinned.
- The payment frequency of escrow: the escrow must be "payable with the same frequency as payments on the designated loan" (614.4935(a)(1)). The evaluator tests that escrow is required and set up, not how often it is paid.
- The compliance aid of 614.4930(c)(2): a statement in a private policy that lets the institution decide, without further review, that the policy meets the definition. The evaluator takes the type of policy as a supplied fact.
- Fees for a flood zone determination (614.4950).
- A loan that more than one building, mobile home or parcel secures. The evaluator reads the facts of one structure.
- Life-of-loan tracking. The evaluator tests that the policy is in force on the transaction date. FZD-FORCE-PLACEMENT tests a recorded lapse.
- A compliant private policy that the institution refused (614.4930(c)(1)). The evaluator cannot see a refused policy.
- A change of servicer (614.4960(b)). The duty to notify FEMA of a change within 60 days arises after the transaction.
- A detached structure that is part of a residential property and does not serve as a residence (614.4932(c)). The reviewer applies this exemption by hand, because it needs a judgement of use and of residence.
- FZD-FORCE-PLACEMENT stays in the requirements although loan servicing is out of scope. 614.4945(a) puts the duty on the institution, and the rule tests it from facts of the case (the notification date, the 45 days and the purchase). The termination and refund duty of 614.4945(b) stays out of scope.

## Mapping of the outcomes to the result

Suite convention S-1 applies. FZD-APPLICABILITY is the coverage rule: it decides whether the loan is a designated loan. A recorded failure is a violation only when the record shows that the duty exists. When a rule is `not_satisfied` and FZD-APPLICABILITY is `unable_to_determine`, or the fact that decides the coverage is not recorded, the compliance result is Potential Issue and the status is Unable To Determine. It is not Non-Compliant. The exception is FZD-NOTICE, which is due when `sfha.in_sfha` is true even if FZD-APPLICABILITY gives `does_not_apply` or `unable_to_determine` for the availability of insurance. When the SFHA status is recorded as true and FZD-NOTICE is `not_satisfied`, the result is Non-Compliant. The issue file names the old mapping.

Suite convention S-3 does not apply. No requirement of this regime has the mark P or S, so each `not_satisfied` rule has the basis `regulatory`.

## Requirements

### FZD-APPLICABILITY

Decide whether the loan is a designated loan: a building or mobile home secures it, the property is or will be in an SFHA, and insurance is available under the 1968 Act. `applies` means that it is a designated loan. `does_not_apply` means that no building or mobile home secures the loan, or the property is not in an SFHA, or insurance is not available. `review_required` means that the SFHA status cannot be used because the standard determination is deficient: `completed` or `standard_form_used` is false (a method of this specification). `unable_to_determine` means that a necessary fact is not recorded. This includes `completed` and `standard_form_used`. A form that is not retained, or that has a late or absent date, does not change this rule. It fails FZD-DETERMINATION only, and the other rules run on the recorded SFHA facts. When the property is in an SFHA, the borrower and servicer notice (FZD-NOTICE) is due even if this rule gives `does_not_apply` or the availability of insurance is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4925-2026-10-07
    cite: "12 CFR 614.4925, designated loan"
    quote: "Designated loan means a loan secured by a building or mobile home that is located or to be located in a special flood hazard area in which flood insurance is available under the 1968 Act."
  - source: ecfr-12-cfr-614-4925-2026-10-07
    cite: "12 CFR 614.4925, building"
    quote: "Building means a walled and roofed structure, other than a gas or liquid storage tank, that is principally above ground and affixed to a permanent site, and a walled and roofed structure while in the course of construction, alteration, or repair."
  - source: ecfr-12-cfr-614-4925-2026-10-07
    cite: "12 CFR 614.4925, mobile home"
    quote: "For purposes of this subpart, the term mobile home means a mobile home on a permanent foundation."
  - source: ecfr-12-cfr-614-4940-2026-10-07
    cite: "12 CFR 614.4940(a)"
    quote: "A System institution shall use the standard flood hazard determination form developed by the Administrator of FEMA when determining whether the building or mobile home offered as collateral security for a loan is or will be located in a special flood hazard area"
outcomes: [applies, does_not_apply, review_required, unable_to_determine]
```

### FZD-DETERMINATION

When a building or mobile home secures the loan, the institution must use the standard flood hazard determination form and must keep a copy of the completed form while it owns the loan. `satisfied` means that a completed standard form is recorded, retained and dated on or before the transaction date. `not_satisfied` means that the determination is not completed, the standard form was not used, the form is not retained, or its date is after the transaction. `unable_to_determine` means that one of these facts is not recorded. The test of the date is a reading of this specification: 614.4940 gives no time, and 614.4930(a) does not let the institution make the loan without the necessary insurance.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4940-2026-10-07
    cite: "12 CFR 614.4940(a)"
    quote: "A System institution shall use the standard flood hazard determination form developed by the Administrator of FEMA when determining whether the building or mobile home offered as collateral security for a loan is or will be located in a special flood hazard area in which flood insurance is available under the 1968 Act."
  - source: ecfr-12-cfr-614-4940-2026-10-07
    cite: "12 CFR 614.4940(b)"
    quote: "A System institution shall retain a copy of the completed standard flood hazard determination form, in either hard copy or electronic form, for the period of time the System institution owns the loan."
  - source: ecfr-12-cfr-614-4930-2026-10-07
    cite: "12 CFR 614.4930(a)"
    quote: "A System institution shall not make, increase, extend, or renew any designated loan unless the building or mobile home and any personal property securing the loan is covered by flood insurance for the term of the loan."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```

### FZD-INSURANCE

For a designated loan, flood insurance must cover the building or mobile home and any personal property that secures the loan. The policy must be in force on the transaction date (a reading of "for the term of the loan").

The rule tests one required amount: the lesser of the outstanding principal balance and the sum of the maximum limits of the building and the personal property. The sum of the building cover and the personal property cover must reach it, and each cover must be more than zero. The rule does not judge the division between the two. Each supplied maximum limit is the lesser of the NFIP limit for the type of property and the insurable value. This is a reading of the third sentence of 614.4930(a), and the issue file names the guidance (Amount 6).

The requirement does not apply to State-owned property under a policy of self-insurance that satisfies the Administrator of FEMA (614.4932(a), fact `collateral.state_owned_self_insured`). It does not apply to property that secures a loan with an original principal balance of $5,000 or less and a term of 12 months or less (614.4932(b), fact `original_principal_balance`). FZD-DETERMINATION and FZD-NOTICE stay due for such a loan. Escrow and force placement do not apply, because they concern insurance "required under 614.4930". The exemption of 614.4932(c) is out of scope.

The internal `compliance_mcp.fzd.current.evaluate_small_loan_exception` check selects the two verified Foundation rows by the actual origination date. It returns a hold when either row or required fact is unavailable. The local check requires an explicitly recorded original term because the shared setting uses that selector; section 614.4932(b) itself says repayment term. The native `term_months` field does not establish which term it records, and a renewal or extension date is not necessarily the origination date. The check is not a complete flood decision. The released snapshot covers 2026-12-10 only; it does not establish the later effective window. The historical evaluator remains available for replay.

The separate local `compliance_mcp.fzd.current.evaluate_current_evidence` check selects D11 and D12 at the event date and the OI-03b target at completion. It checks the borrower and outside-servicer dates, similar notices, content review, fresh determination linkage, separate property allocations and disputed or mandatory private-policy acceptance evidence. A shorter notice remains under review; meeting the target alone does not prove legal reasonableness. It does not decide the adequacy of coverage or replace the native legal decision. Native FZD input and Foundation 1.0 do not carry the fresh-order linkage and per-property allocations; the joined adapter must supply supported evidence or report the missing scope.

`compliance_mcp.fzd.current.review_fzd_current` returns the native historical decision with the separate exception and current evidence reviews. Its current outcome stays review required until the complete current coverage authority and evidence are supported.

The current path uses a seller or lessor assurance for its notice-target check only after `review_seller_assurance` verifies supplied evidence of a sale or lease, the matching transaction and provider role, a retained written document, and dates for the transaction, notice and assurance. A non-sale transaction cannot use the assurance. Missing, stale or inconsistent linkage requires review and does not create a borrower notice. The native historical evaluator does not record the sale or lease fact and remains unchanged. The new facts are not in Foundation contract 1.0. The verified source is 12 CFR 614.4955(e); its later effective window and whether the notice was legally reasonable remain unresolved.

A private policy that meets the definition and the coverage requirements must be accepted. A private policy that does not meet the definition can be accepted only if all of these are true: the amount is sufficient; the insurer has the necessary license, approval or surplus lines status; the mortgagor and the mortgagee are loss payees (not necessary for a policy of an association that pays the premium as a common expense); and the institution documents in writing that the protection is sufficient. A mutual aid society plan can be accepted only if all of these are true: the FCA determined that such plans qualify; the amount is sufficient; the mortgagor and the mortgagee are loss payees; and the institution documents in writing that the protection is sufficient.

`satisfied` means that all conditions are recorded and met. `does_not_apply` means that an exemption of 614.4932(a) or (b) applies. `not_satisfied` means that no policy is recorded or a condition is not met. With no recorded insurance type, the outcome is `not_satisfied` and the missing fact is `insurance.type`. `unable_to_determine` means that a necessary fact is not recorded. This includes the fact whether personal property also secures the loan, and the `original_principal_balance` when the term is 12 months or less.

An absent written sufficiency conclusion or FCA determination gives `not_satisfied`, not `unable_to_determine`. The text makes each a condition of acceptance ("if"), and a file that does not show one does not meet the condition. The status of the insurer and the loss payees, when they are not recorded, give `unable_to_determine`.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4930-2026-10-07
    cite: "12 CFR 614.4930(a), purchase requirement"
    quote: "A System institution shall not make, increase, extend, or renew any designated loan unless the building or mobile home and any personal property securing the loan is covered by flood insurance for the term of the loan."
  - source: ecfr-12-cfr-614-4930-2026-10-07
    cite: "12 CFR 614.4930(a), amount"
    quote: "The amount of insurance must be at least equal to the lesser of the outstanding principal balance of the designated loan or the maximum limit of coverage available for the particular type of property under the 1968 Act."
  - source: ecfr-12-cfr-614-4932-2026-12-10
    cite: "12 CFR 614.4932(a)"
    quote: "(a) Any State-owned property covered under a policy of self-insurance satisfactory to the Administrator of FEMA, who publishes and periodically revises the list of States falling within this exemption;"
  - source: ecfr-12-cfr-614-4932-2026-12-10
    cite: "12 CFR 614.4932(b)"
    quote: "(b) Property securing any loan with an original principal balance of $5,000 or less and a repayment term of one year or less; or"
  - source: ecfr-12-cfr-614-4930-2026-10-07
    cite: "12 CFR 614.4930(c)(1)"
    quote: "A System institution must accept private flood insurance, as defined in § 614.4925, in satisfaction of the flood insurance purchase requirement in paragraph (a) of this section if the policy meets the requirements for coverage in paragraph (a) of this section."
  - source: ecfr-12-cfr-614-4930-2026-10-07
    cite: "12 CFR 614.4930(c)(3)(ii)"
    quote: "Is issued by an insurer that is licensed, admitted, or otherwise approved to engage in the business of insurance by the insurance regulator of the State or jurisdiction in which the property to be insured is located; or in the case of a policy of difference in conditions, multiple peril, all risk, or other blanket coverage insuring nonresidential commercial property, is issued by a surplus lines insurer recognized, or not disapproved, by the insurance regulator of the State or jurisdiction where the property to be insured is located;"
  - source: ecfr-12-cfr-614-4930-2026-10-07
    cite: "12 CFR 614.4930(c)(3)(iii)"
    quote: "Covers both the mortgagor(s) and the mortgagee(s) as loss payees, except in the case of a policy that is provided by a condominium association, cooperative, homeowners association, or other applicable group and for which the premium is paid by the condominium association, cooperative, homeowners association, or other applicable group as a common expense; and"
  - source: ecfr-12-cfr-614-4930-2026-10-07
    cite: "12 CFR 614.4930(c)(3)(iv)"
    quote: "Provides sufficient protection of the designated loan, consistent with general safety and soundness principles, and the System institution documents its conclusion regarding sufficiency of the protection of the loan in writing."
  - source: ecfr-12-cfr-614-4930-2026-10-07
    cite: "12 CFR 614.4930(c)(4)"
    quote: "a System institution may accept a plan issued by a mutual aid society, as defined in § 614.4925, in satisfaction of the flood insurance purchase requirement of this section if: (i) The FCA has determined that such plans qualify as flood insurance for purposes of the Act; (ii) The plan provides coverage in the amount required by paragraph (a) of this section; (iii) The plan covers both the mortgagor(s) and the mortgagee(s) as loss payees; and (iv) The plan provides sufficient protection of the designated loan"
  - source: ecfr-12-cfr-614-4930-2026-10-07
    cite: "12 CFR 614.4930(c)(4)(i)"
    quote: "(i) The FCA has determined that such plans qualify as flood insurance for purposes of the Act;"
  - source: ecfr-12-cfr-614-4930-2026-10-07
    cite: "12 CFR 614.4930(c)(4)(iii)"
    quote: "(iii) The plan covers both the mortgagor(s) and the mortgagee(s) as loss payees; and"
  - source: ecfr-12-cfr-614-4930-2026-10-07
    cite: "12 CFR 614.4930(c)(4)(iv)"
    quote: "(iv) The plan provides sufficient protection of the designated loan, consistent with general safety and soundness principles, and the System institution documents its conclusion regarding sufficiency of the protection of the loan in writing."
outcomes: [satisfied, does_not_apply, not_satisfied, unable_to_determine]
```

### FZD-NOTICE

When a building or mobile home in an SFHA secures the loan, the institution must give a written notice to the borrower and to the servicer, whether or not insurance is available. The notice has six elements. The borrower must get it within a reasonable time before the completion of the transaction. The servicer must get it as soon as practicable after the borrower, and no later than the other similar notices. The institution must keep a record of the receipt by the borrower and by the servicer. Two facts hold them: `notice.borrower_receipt_retained` and `notice.servicer_receipt_retained`. Instead of its own notice to the borrower, the institution can get and keep a written assurance from the seller or lessor that the seller or lessor gave the notice in a reasonable time before the sale or lease. With a retained assurance and no notice of the institution, only the servicer record and the assurance are necessary. A record of receipt by the borrower is not necessary.

When the institution services the loan itself, the fact `notice.institution_is_servicer` is true. Then `notice.servicer_date` is not necessary, because the institution holds the notice that it gives. This is a reading of this specification: the text has no words for this case, and the issue file records it. `notice.servicer_receipt_retained` stays necessary. It then means that the loan file holds the copy of the notice, or the assurance. False gives `not_satisfied`. Not recorded gives `unable_to_determine`. When `notice.institution_is_servicer` is false or not recorded, an absent `notice.servicer_date` gives `unable_to_determine`, and the missing facts name both facts. An absent fact never gives `satisfied`.

Element (b)(3) is necessary only when `sfha.flood_insurance_available` is true, because the text asks for it "where applicable". When that fact is not recorded, the element is necessary and the outcome is `unable_to_determine`. The other five elements are necessary in each notice. Element (b)(5) has two statements: the comparison of policies, and the direction of inquiries to an insurance agent.

"A reasonable time" is a number of days: the pack value of calendar days (mark P, default 10, from interagency guidance that is not pinned; the issue file records it). The text gives no number.

`satisfied` means that the borrower notice (or the retained assurance) is dated at least that number of days before the transaction date, the necessary elements are there, the servicer got the notice and the necessary records are retained. `not_satisfied` means that an element is missing, the borrower notice is after the transaction, or a necessary record is not retained. `review_required` means that the borrower notice is dated fewer days before the transaction than the pack value, and not after it: a reviewer decides if the time was reasonable. `unable_to_determine` means that a necessary fact is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4955-2026-10-07
    cite: "12 CFR 614.4955(a)"
    quote: "the System institution shall mail or deliver a written notice to the borrower and to the servicer in all cases whether or not flood insurance is available under the 1968 Act for the collateral securing the loan."
  - source: ecfr-12-cfr-614-4955-2026-10-07
    cite: "12 CFR 614.4955(b)(1)"
    quote: "A warning, in a form approved by the Administrator of FEMA, that the building or the mobile home is or will be located in a special flood hazard area;"
  - source: ecfr-12-cfr-614-4955-2026-10-07
    cite: "12 CFR 614.4955(b)(2)"
    quote: "A description of the flood insurance purchase requirements set forth in section 102(b) of the Flood Disaster Protection Act of 1973, as amended (42 U.S.C. 4012a(b));"
  - source: ecfr-12-cfr-614-4955-2026-10-07
    cite: "12 CFR 614.4955(b)(3)"
    quote: "A statement, where applicable, that flood insurance coverage is available from private insurance companies that issue standard flood insurance policies on behalf of the NFIP or directly from the NFIP;"
  - source: ecfr-12-cfr-614-4955-2026-10-07
    cite: "12 CFR 614.4955(b)(4)"
    quote: "A statement that flood insurance that provides the same level of coverage as a standard flood insurance policy under the NFIP also may be available from a private insurance company that issues policies on behalf of the company;"
  - source: ecfr-12-cfr-614-4955-2026-10-07
    cite: "12 CFR 614.4955(b)(5)"
    quote: "A statement that the borrower is encouraged to compare the flood insurance coverage, deductibles, exclusions, conditions, and premiums associated with flood insurance policies issued on behalf of the NFIP and policies issued on behalf of private insurance companies and that the borrower should direct inquiries regarding the availability, cost, and comparisons of flood insurance coverage to an insurance agent"
  - source: ecfr-12-cfr-614-4955-2026-10-07
    cite: "12 CFR 614.4955(b)(6)"
    quote: "A statement whether Federal disaster relief assistance may be available in the event of damage to the building or mobile home caused by flooding in a Federally declared disaster."
  - source: ecfr-12-cfr-614-4955-2026-10-07
    cite: "12 CFR 614.4955(c), timing"
    quote: "The System institution shall provide the notice required by paragraph (a) of this section to the borrower within a reasonable time before the completion of the transaction, and to the servicer as promptly as practicable after the System institution provides notice to the borrower and in any event no later than the time the System institution provides other similar notices to the servicer concerning hazard insurance and taxes."
  - source: ecfr-12-cfr-614-4955-2026-10-07
    cite: "12 CFR 614.4955(d)"
    quote: "The System institution shall retain a record of the receipt of the notices by the borrower and the servicer for the period of time it owns the loan."
  - source: ecfr-12-cfr-614-4925-2026-10-07
    cite: "12 CFR 614.4925"
    quote: "Servicer means the person responsible for: (1) Receiving any scheduled, periodic payments from a borrower under the terms of a loan, including amounts for taxes, insurance premiums, and other charges with respect to the property securing the loan; and"
  - source: ecfr-12-cfr-614-4955-2026-10-07
    cite: "12 CFR 614.4955(c), form of servicer notice"
    quote: "Notice to the servicer may be made electronically or may take the form of a copy of the notice to the borrower."
  - source: ecfr-12-cfr-614-4955-2026-10-07
    cite: "12 CFR 614.4955(e)"
    quote: "a System institution may obtain satisfactory written assurance from a seller or lessor that, within a reasonable time before the completion of the sale or lease transaction, the seller or lessor has provided such notice to the purchaser or lessee. The System institution shall retain a record of the written assurance from the seller or lessor for the period of time it owns the loan."
outcomes: [satisfied, not_satisfied, review_required, unable_to_determine]
```

### FZD-ESCROW

For a designated loan on residential improved real estate or a mobile home that is made, increased, extended or renewed on or after January 1, 2016, the institution or its servicer must require the escrow of all flood insurance premiums and fees. A mobile home is in this rule even if the collateral is not residential. The rule has these exceptions: a primary business, commercial or agricultural purpose; a subordinate lien when the senior lien has flood insurance that meets 614.4930; a policy of an association or other group that meets 614.4930 and that the group pays as a common expense; a home equity line of credit; a nonperforming loan (90 days or more past due); a term of 12 months or less; and a small lender that meets all conditions of 614.4935(c) and that no State law requires to escrow.

`satisfied` means that escrow is recorded. `not_satisfied` means that escrow is necessary and is recorded as not set up. `does_not_apply` means that an exception applies, the collateral is not residential improved real estate or a mobile home, or the transaction is before January 1, 2016. `unable_to_determine` means that a necessary fact is not recorded. This includes the residential status of a building.

The necessary facts are `credit_purpose`, `collateral.residential` (for a building), `term_months`, `lien_position`, and `senior_lien_flood_insured` when the lien is subordinate. When escrow is recorded as not set up and one of these facts is not recorded, the outcome is `unable_to_determine` and the missing facts name it. It is never `not_satisfied`. An absent `heloc` or `nonperforming_90_days` means false: no exception applies (a reading of this specification, and the issue file records it).

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4935-2026-10-07
    cite: "12 CFR 614.4935(a)(1)"
    quote: "a System institution, or a servicer acting on its behalf, shall require the escrow of all premiums and fees for any flood insurance required under § 614.4930 for any designated loan secured by residential improved real estate or a mobile home that is made, increased, extended, or renewed on or after January 1, 2016"
  - source: ecfr-12-cfr-614-4935-2026-10-07
    cite: "12 CFR 614.4935(a)(2)(i)"
    quote: "The loan is an extension of credit primarily for business, commercial, or agricultural purposes;"
  - source: ecfr-12-cfr-614-4935-2026-10-07
    cite: "12 CFR 614.4935(a)(2)(ii)"
    quote: "The loan is in a subordinate position to a senior lien secured by the same residential improved real estate or mobile home for which the borrower has obtained flood insurance coverage that meets the requirements of § 614.4930;"
  - source: ecfr-12-cfr-614-4935-2026-10-07
    cite: "12 CFR 614.4935(a)(2)(iii)"
    quote: "Flood insurance coverage for the residential improved real estate or mobile home is provided by a policy that: (A) Meets the requirements of § 614.4930; (B) Is provided by a condominium association, cooperative, homeowners association, or other applicable group; and (C) The premium for which is paid by the condominium association, cooperative, homeowners association, or other applicable group as a common expense;"
  - source: ecfr-12-cfr-614-4935-2026-10-07
    cite: "12 CFR 614.4935(a)(2)(iv)"
    quote: "The loan is a home equity line of credit;"
  - source: ecfr-12-cfr-614-4935-2026-10-07
    cite: "12 CFR 614.4935(a)(2)(v)"
    quote: "The loan is a nonperforming loan, which is a loan that is 90 or more days past due and remains nonperforming until it is permanently modified"
  - source: ecfr-12-cfr-614-4935-2026-10-07
    cite: "12 CFR 614.4935(a)(2)(vi)"
    quote: "The loan has a term of no longer than 12 months."
  - source: ecfr-12-cfr-614-4935-2026-10-07
    cite: "12 CFR 614.4935(c)(1)"
    quote: "Except as may be required under applicable State law, paragraphs (a), (b), and (d) of this section do not apply to a System institution: (i) That has total assets of less than $1 billion as of December 31 of either of the two prior calendar years; and (ii) On or before July 6, 2012: (A) Was not required under Federal or State law to deposit taxes, insurance premiums, fees, or any other charges in an escrow account for the entire term of any loan secured by residential improved real estate or a mobile home; and (B) Did not have a policy of consistently and uniformly requiring the deposit of taxes, insurance premiums, fees, or any other charges in an escrow account for any loans secured by residential improved real estate or a mobile home."
outcomes: [satisfied, not_satisfied, does_not_apply, unable_to_determine]
```

### FZD-ESCROW-NOTICE

For a designated loan on residential improved real estate or a mobile home, the borrower must get a written notice that the institution is required to escrow flood insurance premiums and fees. The institution gives it with the notice of special flood hazards. The text applies it to a loan with required escrow and to a loan that "may be required" to escrow during its term. This specification reads that as each such loan of 2016-01-01 or later, also a loan with an exception under 614.4935(a)(2). The small lender exception removes this duty.

`satisfied` means that the escrow notice is recorded as given with the flood hazard notice. `not_satisfied` means that it is recorded as not given. `does_not_apply` means that the collateral is not residential improved real estate or a mobile home, the transaction is before January 1, 2016, or the small lender exception applies. `unable_to_determine` means that a necessary fact is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4935-2026-10-07
    cite: "12 CFR 614.4935(b)"
    quote: "For any loan for which a System institution is required to escrow under paragraph (a)(1) or paragraph (c)(2) of this section or may be required to escrow under paragraph (a)(3) of this section during the term of the loan, the System institution, or a servicer acting on its behalf, shall mail or deliver a written notice with the notice provided under § 614.4955"
  - source: ecfr-12-cfr-614-4935-2026-10-07
    cite: "12 CFR 614.4935(c)(1)"
    quote: "Except as may be required under applicable State law, paragraphs (a), (b), and (d) of this section do not apply to a System institution:"
outcomes: [satisfied, not_satisfied, does_not_apply, unable_to_determine]
```

### FZD-FORCE-PLACEMENT

If the institution or its servicer determines during the term of a designated loan that there is no flood insurance, or not enough, it must notify the borrower to get it. If the borrower does not get it within 45 days after the notification, the institution or its servicer must buy it for the borrower. `does_not_apply` means that no lapse or shortfall is recorded. `satisfied` means that the borrower was notified and one of these is true: sufficient coverage was restored within the 45 days, the 45 days did not end at the review date, or insurance was force-placed. `not_satisfied` means that the 45 days ended with no restored coverage and no force-placed insurance. `review_required` means that the force placement date is before the notification date: a purchase cannot follow a notification that came later, and a reviewer decides if the record is wrong (a reading of this specification). `unable_to_determine` means that the notification date or the review date is not recorded. A restored policy counts only if its amount meets 614.4930.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4945-2026-10-07
    cite: "12 CFR 614.4945(a), notification"
    quote: "shall notify the borrower that the borrower should obtain flood insurance, at the borrower's expense, in an amount at least equal to the amount required under § 614.4930, for the remaining term of the loan."
  - source: ecfr-12-cfr-614-4945-2026-10-07
    cite: "12 CFR 614.4945(a), purchase"
    quote: "If the borrower fails to obtain flood insurance within 45 days after notification, then the System institution, or its servicer, shall purchase insurance on the borrower's behalf."
outcomes: [satisfied, not_satisfied, does_not_apply, review_required, unable_to_determine]
```

### FZD-SERVICER-IDENTITY

When the institution makes, increases, extends or renews a loan that a building or mobile home in an SFHA secures, it must notify the Administrator of FEMA, or the designee, in writing of the identity of the servicer. The designee is the insurance provider. The rule is due when `sfha.in_sfha` is true, whether or not insurance is available. When `notice.institution_is_servicer` is true and an NFIP policy is in force, the purchase of the policy is the notice, and the outcome is `satisfied` with no `fema_servicer_notice.given` necessary. This is a reading of 614.4960(a) from guidance (question and answer Servicing 2, not pinned), and the issue file records it. Each other case needs the fact `fema_servicer_notice.given`. A private policy in force is not the notice to FEMA. A change of servicer (614.4960(b)) is out of scope.

`satisfied` means that the notice to FEMA or its designee is recorded as given. `not_satisfied` means that it is recorded as not given. `unable_to_determine` means that a necessary fact is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4960-2026-12-10
    cite: "12 CFR 614.4960(a)"
    quote: "it shall notify the Administrator of FEMA (or the Administrator's designee) in writing of the identity of the servicer of the loan."
outcomes: [satisfied, not_satisfied, unable_to_determine]
```
