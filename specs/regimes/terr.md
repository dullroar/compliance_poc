---
gist: "Read me when: you change the TERR evaluator, its tests, its response templates or its prompt."
regime: terr
prefix: TERR
title: Loans and chartered territory
revision: 4
---

# Loans and chartered territory - regime specification

## Scope

The evaluator reviews one loan file at origination: one loan of a Farm Credit bank or association to finance the operations of a borrower. It decides:

- whether the territory rules apply to the loan;
- whether the operations that the loan finances are wholly within the chartered territory of the lender;
- whether a required notice to other Farm Credit institutions was given;
- whether a required concurrence of other Farm Credit institutions was obtained;
- whether a loan for operations wholly outside the territory is authorized by policy, is no significant shift in loan volume, is designated and is monitored.

The facts come from the case. The evaluator does not read documents. A fact that is not recorded is never compliance.

The pinned source is 12 CFR 614.4070 in `compliance_mcp/terr/pack/sources/`.

The loan origination specification has this regime under AR-12, DL-33 and N-11. It is not a source.

Terms and order of the rules:

- The location of the operations is one of three facts: wholly within the chartered territory of the lender, partly within and partly outside it, or wholly outside it. The rules read the location of the operations that the loan finances. They do not read the residence of the applicant.
- The headquarters of the borrower is a separate fact: within the territory of the lender or outside it. The rules read it only for operations that are partly outside the territory.
- The date of the loan is the date on which the lender makes the loan. The loan is made when the date of the loan is recorded and is not after the date of the review.
- A notice or a concurrence that the case records as "not given" is `not_satisfied` only when the loan is made. Before the loan is made, it is an open condition. When the date of the loan is after the date of the review, or is not recorded, the outcome is `unable_to_determine`.
- A notice or a concurrence is given only when its date is not after the date of the review. A date after the date of the review, but not after the date of the loan, is a planned notice or concurrence and gives `unable_to_determine`. A date after the date of the loan is `not_satisfied`.
- The case lists each Farm Credit institution that provides similar credit in the territories in which the financed operations are conducted. The lender is not in the list.
- The case can record a finding of the lender that no other Farm Credit institution provides similar credit there. With that finding and no listed institution, there is no institution to notify or to ask. A notice or concurrence rule that would apply is then `does_not_apply`. A listed institution is evaluated, also when the case records the finding.
- The lender decides what a significant shift in loan volume is and records the determination. The institution of this demonstration sets no numeric limit.
- The regulation gives no time for the notice of paragraph (b). The date of the loan as the limit of the notice is a reading of the institution. It is not a word of paragraph (b). It is the more restrictive reading, and counsel decides it. For concurrence the text supports the limit ("only if the concurrence ... is obtained"; "If a loan is made ... shall obtain"). The record states the limit of a late notice as this reading.
- When TERR-COVERAGE is `does_not_apply`, the evaluator gives no other rule. When it is `unable_to_determine`, the evaluator gives all other rules that the facts reach.
- A duty rule is `does_not_apply` when a recorded fact shows that its location or headquarters condition is not met. It is `unable_to_determine` when no recorded fact shows that, and a fact of the condition is not recorded.

### What the record names

- The record names an institution as a failure only for a rule that applies to the loan. An institution is not named for notice when TERR-PARTIAL-NOTICE is not `not_satisfied`. It is not named for concurrence when the concurrence rule that applies is not `not_satisfied`. Paragraph (b) sentence 1 and paragraph (c)(1) never need both notice and concurrence from one institution.
- The record names each institution with an unrecorded notice or concurrence, and each institution with a planned notice or concurrence (a date after the date of the review). Each name has its reason: "not recorded" or "dated after the date of the review". A planned date is not a missing date. Only the rule that applies gives these names.
- When a notice or concurrence rule is `does_not_apply` because of the finding of the lender that no institution provides similar credit, the record carries the finding. It states the finding as a statement of the lender that this review does not verify. This case is not the same as `does_not_apply` because of the location.

### Result mapping

- When TERR-COVERAGE is `does_not_apply`, the classification is Not Covered, the compliance result is Not Applicable and the status is Determined.
- When TERR-COVERAGE is `applies`, the classification is Covered and the status is Determined. The compliance result is Non-Compliant when one rule is `not_satisfied`. Else it is Potential Issue when one rule is `unable_to_determine`. Else it is Compliant.
- When TERR-COVERAGE is `unable_to_determine` (suite convention S-1), the classification and the status are Unable To Determine. The compliance result is Potential Issue when one rule is `not_satisfied`, and Unable To Determine in all other cases. A recorded failure is a violation only when the record shows that the duty exists. The record still names the failure. It is not Non-Compliant.
- Suite convention S-3 does not apply. Each requirement has the mark V and the basis `regulatory`. No requirement has the mark P or S.

## Out of scope

- Loan participations, loan sales and loan purchases. A purchase of loans from the Federal Deposit Insurance Corporation has its own notice duty in 12 CFR 614.4070(d). This regime does not review that duty. Additional financing after the purchase is a loan, and the other rules apply to it.
- Leases. 12 CFR 616.6200 lets a System institution make leases outside its chartered territory and holds no notice or concurrence duty. TERR-COVERAGE is `does_not_apply` for a lease.
- The eligibility of the borrower. The regime `elig` decides it.
- Funds pricing, loan servicing and the general ledger.
- The issue file `specs/regimes/issues/terr.md` lists the other duties and questions that this specification leaves out.

## Requirements

### TERR-COVERAGE

Do the territory rules apply to the loan? The rule reads the kind of lender and the kind of transaction. The purpose of the loan does not remove it from the regime. An agricultural or business loan is covered.

- `applies`: the lender is a bank or association chartered under title I or II of the Act, and the transaction finances the operations of a borrower.
- `does_not_apply`: the case records that the lender is not such a bank or association, or that the transaction is a loan participation, a loan sale, a loan purchase or a lease.
- `unable_to_determine`: the kind of lender or of transaction is not recorded, and no recorded fact removes the transaction.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4070-2026-12-07
    cite: "12 CFR 614.4070"
    quote: "Loans and chartered territory—Farm Credit Banks, agricultural credit banks, Federal land bank associations, Federal land credit associations, production credit associations, and agricultural credit associations."
  - source: ecfr-12-cfr-614-4070-2026-12-07
    cite: "12 CFR 614.4070(a)"
    quote: "A bank or association chartered under title I or II of the Act may finance eligible borrower operations conducted wholly within its chartered territory regardless of the residence of the applicant."
  - source: ecfr-12-cfr-616-6200-2026-12-10
    cite: "12 CFR 616.6200"
    quote: "A System institution may make leases outside its chartered territory."
outcomes: [applies, does_not_apply, unable_to_determine]
los: [AR-12, DL-33]
```

### TERR-WITHIN-TERRITORY

Are the financed operations wholly within the chartered territory of the lender? Then the territory is no condition of the loan, and the residence of the applicant has no effect.

- `applies`: the operations are recorded as wholly within the territory.
- `does_not_apply`: the operations are recorded as partly or wholly outside the territory.
- `unable_to_determine`: the location of the operations is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4070-2026-12-07
    cite: "12 CFR 614.4070(a)"
    quote: "A bank or association chartered under title I or II of the Act may finance eligible borrower operations conducted wholly within its chartered territory regardless of the residence of the applicant."
outcomes: [applies, does_not_apply, unable_to_determine]
```

### TERR-PARTIAL-NOTICE

Was notice given for a borrower that is headquartered in the territory and has operations partly outside it? The rule reads the location of the operations, the headquarters, the list of institutions, the date of each notice and the date of the loan. The regulation gives no time for the notice. The limit of the date of the loan is a reading of the institution, not a word of paragraph (b).

- `does_not_apply`: the operations are not partly outside the territory, or the headquarters is outside the territory, or the case records that no institution provides similar credit and lists none.
- `satisfied`: each listed institution got notice on or before the date of the loan.
- `not_satisfied`: the loan is made, and a listed institution is recorded as not notified or its notice is after the date of the loan.
- `unable_to_determine`: the list is not recorded or is empty with no finding that there is none, or a notice or a date is not recorded, or a listed institution is recorded as not notified and the loan is not made (the date of the loan is after the date of the review or is not recorded), and no failure is recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4070-2026-12-07
    cite: "12 CFR 614.4070(b)"
    quote: "A bank or association operating under title I or II of the Act may finance the operations of a borrower headquartered and operating in its territory even though the operation financed is conducted partially outside its territory, provided notice is given to all Farm Credit institutions providing similar credit in the territory(ies) in which the operations being financed are conducted."
outcomes: [satisfied, not_satisfied, does_not_apply, unable_to_determine]
los: [N-11]
```

### TERR-PARTIAL-CONCURRENCE

Was concurrence obtained for a borrower that is headquartered outside the territory and has operations partly within and partly outside it? The rule reads the location of the operations, the headquarters, the list of institutions, the date of each concurrence and the date of the loan.

- `does_not_apply`: the operations are not partly outside the territory, or the headquarters is within the territory, or the case records that no institution provides similar credit and lists none.
- `satisfied`: each listed institution gave its concurrence on or before the date of the loan.
- `not_satisfied`: the loan is made, and a listed institution is recorded as not concurring or its concurrence is after the date of the loan.
- `unable_to_determine`: the list is not recorded or is empty with no finding that there is none, or a concurrence or a date is not recorded, or a listed institution is recorded as not concurring and the loan is not made (the date of the loan is after the date of the review or is not recorded), and no failure is recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4070-2026-12-07
    cite: "12 CFR 614.4070(b)"
    quote: "A bank or association operating under title I or II of the Act may lend to a borrower headquartered outside its territory to finance eligible borrower operations that are conducted partially within its territory and partially outside its territory only if the concurrence of Farm Credit institutions providing similar credit for the territories in which the operations are conducted is obtained."
outcomes: [satisfied, not_satisfied, does_not_apply, unable_to_determine]
```

### TERR-OUTSIDE-CONCURRENCE

Was concurrence obtained for a loan for operations that are wholly outside the territory? The rule reads the location of the operations, the list of institutions, the date of each concurrence and the date of the loan. The headquarters has no effect.

- `does_not_apply`: the operations are wholly or partly within the territory, or the case records that no institution provides similar credit and lists none.
- `satisfied`: each listed institution gave its concurrence on or before the date of the loan.
- `not_satisfied`: the loan is made, and a listed institution is recorded as not concurring or its concurrence is after the date of the loan.
- `unable_to_determine`: the list is not recorded or is empty with no finding that there is none, or a concurrence or a date is not recorded, or a listed institution is recorded as not concurring and the loan is not made (the date of the loan is after the date of the review or is not recorded), and no failure is recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4070-2026-12-07
    cite: "12 CFR 614.4070(c)(1)"
    quote: "If a loan is made to an eligible borrower whose operations are conducted wholly outside the chartered territory of the lending bank or association, the lending institution shall obtain concurrence of all Farm Credit institutions providing similar credit in the territory(ies) in which the operation being financed is conducted."
outcomes: [satisfied, not_satisfied, does_not_apply, unable_to_determine]
```

### TERR-OUTSIDE-POLICY

Do the policies of the lender authorize a loan for operations wholly outside the territory? The rule reads the location of the operations and the recorded policy authorization.

- `does_not_apply`: the operations are wholly or partly within the territory.
- `satisfied`: the case records that the policies of the bank or association involved authorize the loan.
- `not_satisfied`: the case records that the policies do not authorize it.
- `unable_to_determine`: the authorization is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4070-2026-12-07
    cite: "12 CFR 614.4070(c)"
    quote: "A bank or association chartered under title I or II of the Act may finance eligible borrower operations conducted wholly outside its chartered territory, provided such loans are authorized by the policies of the bank and/or association involved, do not constitute a significant shift in loan volume away from the bank or association's assigned territory"
outcomes: [satisfied, not_satisfied, does_not_apply, unable_to_determine]
```

### TERR-OUTSIDE-VOLUME-SHIFT

Do the loans for operations wholly outside the territory stay below a significant shift in loan volume away from the assigned territory? The rule reads the location of the operations and the recorded determination of the lender. The regulation gives no number, and the evaluator sets none.

- `does_not_apply`: the operations are wholly or partly within the territory.
- `satisfied`: the case records a determination that, with this loan, there is no significant shift.
- `not_satisfied`: the case records a determination that there is a significant shift.
- `unable_to_determine`: no determination is recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4070-2026-12-07
    cite: "12 CFR 614.4070(c)"
    quote: "provided such loans are authorized by the policies of the bank and/or association involved, do not constitute a significant shift in loan volume away from the bank or association's assigned territory"
outcomes: [satisfied, not_satisfied, does_not_apply, unable_to_determine]
```

### TERR-OUTSIDE-DESIGNATION

Is a loan for operations wholly outside the territory designated as such a loan? The rule reads the location of the operations and the designation of the loan.

- `does_not_apply`: the operations are wholly or partly within the territory.
- `satisfied`: the loan is recorded with a designation that identifies it as an out-of-territory loan.
- `not_satisfied`: the case records that the loan has no such designation.
- `unable_to_determine`: the designation is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4070-2026-12-07
    cite: "12 CFR 614.4070(c)(2)"
    quote: "Loans to finance eligible borrower operations conducted wholly outside a bank's or association's territory shall be appropriately designated by the bank or association to provide adequate identification of the number and volume of such loans, which shall be monitored by the bank or association."
outcomes: [satisfied, not_satisfied, does_not_apply, unable_to_determine]
```

### TERR-OUTSIDE-MONITORING

Is a loan for operations wholly outside the territory in the monitoring of the number and volume of such loans? The rule reads the location of the operations and the recorded fact that the lender includes the loan in that monitoring.

- `does_not_apply`: the operations are wholly or partly within the territory.
- `satisfied`: the case records that the loan is included in the monitored number and volume.
- `not_satisfied`: the case records that it is not included, or that the lender does not monitor these loans.
- `unable_to_determine`: the fact is not recorded.

```yaml
basis: regulatory
mark: V
authority:
  - source: ecfr-12-cfr-614-4070-2026-12-07
    cite: "12 CFR 614.4070(c)(2)"
    quote: "to provide adequate identification of the number and volume of such loans, which shall be monitored by the bank or association."
outcomes: [satisfied, not_satisfied, does_not_apply, unable_to_determine]
```
