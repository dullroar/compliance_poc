---
gist: "Read me when: you change the cross-regime auditor evaluator, its tests, its response templates or its prompt."
regime: auditor
prefix: AUD
title: Cross-regime audit
revision: 3
---

# Cross-regime audit - regime specification

## Scope

The evaluator audits the results of the domain agents for one loan. It decides if each expected agent gave a result, if
the regimes agree about the same facts and if each result stays inside the authorities of its record. It does not decide a
regime again.

The facts of the case are:

- `results`: for each domain agent, its classification, compliance result, rule results, missing facts and evaluation, and
  the authorities and the narrative of its decision record.
- `cases`: the canonical inputs of the domain agents.
- `failed_agents`: the agents whose call failed.
- `expected_agents`: optional. Agents that this case expects in addition to the pack list.

The pinned sources are two institution policy files of the pack. `pack-auditor-thresholds` holds the list of expected
agents. `pack-auditor-audit-policy` (`audit-policy.yaml`) holds the checks, the severities, the conclusion and the rounding
rule of the rate spread. The policy file was made up for the demonstration. The question "what is the real policy of the
institution" stays open (see the issue file). This regime has no regulatory source and cites no regulation. All
requirements are institution policy. The requirements with the mark S were made up for the demonstration. `AUD-AUTHORITY`
has the mark P: it is a method that the institution sets for its own records.

A consistency check compares only the values that the case gives. When the case gives fewer than two values to compare,
the check gives no rule result. No result does not mean that the values agree. A check that finds a difference is a
cross-regime finding, with a severity of High, Moderate or Low.

A cross-regime finding is a rule result of this audit with the outcome `not_satisfied`. This includes `AUD-AUTHORITY`,
which can name one agent, and each `AUD-SHARED-GAP` result, which names a fact that is missing in two or more results.
Such a finding need not be a difference between two regimes.

The recommended action of a finding is the `action` of its catalog entry. The root cause of a finding is a neutral
sentence. It does not say which value is correct and it does not name a legal basis.

A check on related facts reads recorded facts only. A related fact is a status that two cases record with different
fields, and the pack table of related facts holds it apart from the table of shared facts. When a fact that the check needs
is not recorded, the check gives no rule result, never `satisfied` and never `not_satisfied`. The record lists it as a
check that did not run, with that fact. `AUD-SHARED-GAP` and `AUD-DATES` do not read the table of related facts, so a
missing farmer fact in two cases is not one shared gap.

An isolated finding is a domain agent that has a rule result with the outcome `not_satisfied`, `unable_to_determine`,
`review_required` or `not_eligible`. It is also a domain agent whose compliance result is not Compliant and not Not
Applicable, when no rule result of that agent is a finding. A null or unknown compliance result counts the same. The
summary of such a finding gives the compliance result and the missing facts of the agent. The finding of `AUD-RATE-SPREAD` explains the HMDA results `HMDA-RATE-SPREAD` and `HMDA-LAR-12`. The finding of
`AUD-DEMOGRAPHICS` explains the HMDA result `HMDA-LAR-10`. The evaluator drops an explained result from the isolated
findings only when the explaining rule result is `not_satisfied`. With a `satisfied` result or no result, it drops
nothing. The roll-up `HMDA-LAR-ITEMS` explains nothing and is explained by nothing: it stays an isolated finding when it
has a finding outcome, because it covers register items that the two checks do not compare.

The conclusion of the audit is not a rule. The evaluator makes it as follows:

- No agent result: the classification, the determination status and the compliance result are Unable To Determine.
- Two or more cross-regime findings: Multiple Cross-Regime Deficiencies.
- One cross-regime finding: Cross-Regime Deficiency.
- No cross-regime finding and one or more isolated findings: Isolated Findings.
- No finding and all expected agents reported: Pass. Pass needs each domain result to be Compliant or Not Applicable.
- No finding and an expected agent is missing: Unable To Determine.

The determination status of each line is as follows. With no agent result, it is Unable To Determine. With a finding, it
is Determined, also when an expected agent is missing. With no finding and a missing agent, it is Unable To Determine.
With Pass, it is Determined.

The remediation priorities list the cross-regime findings first, by severity from High to Low, and then the isolated
findings.

The record lists each check that did not run, with the values that it lacked. The narrative states the count of these
checks. The specification sets no minimum number of checks that ran for Pass.

The evaluation date of the audit is `case_information.review_date` of the loan file. The adapter passes it as
`review_date`. A `review_date` that is absent, or that is not a calendar date in the form YYYY-MM-DD, is not used. The
record then names the value and gives no evaluation date. The evaluator never takes a date of a case in its place, never
gives 1970-01-01 and never raises an error for it. The pack policy file holds this rule.

The compliance result is Non-Compliant when a domain agent result is Non-Compliant. If not, it is Potential Issue when
there is a finding or a missing agent. If not, it is Compliant.

Suite convention S-1 does not apply: this regime has no coverage rule. Suite convention S-3 applies as follows. Each
requirement of this audit has the basis `institution_policy`, so a `not_satisfied` result of this audit never gives
Non-Compliant. It gives Potential Issue. Non-Compliant comes only from the compliance result of a domain agent.

## Out of scope

- A new decision about a regime, or a change of a domain agent result.
- The text of a regulation and its interpretation. `AUD-AUTHORITY` does not judge if a quote supports a rule.
- Which of two different values is correct.
- A comparison of `cev_case.business_loan` with the purpose of the credit, and of `mla_case.installments` with the loan
  term. Each names a different fact (see the issue file).
- Funds pricing, loan servicing and the general ledger.
- A comparison of the electronic appraisal copy of HPML with the E-Sign consent. The HPML case records no electronic copy
  (see the issue file, "Comparisons that are not built").
- A comparison of the electronic notice of BRR with the E-Sign consent. BRR has its own agreement fact for a borrower who
  can be a business (see the issue file, "Comparisons that are not built").
- A comparison of the program credit and the territory of YBS. The YBS case records neither fact (see the issue file,
  "Comparisons that are not built").
- A comparison of the RESPA business days. The case records a day, not the open days (see the issue file, "Comparisons
  that are not built").
- A comparison of the reverse mortgage facts. RESPA splits its fact, and HMDA has its own definition (see the issue file,
  "Comparisons that are not built").
- A comparison of `asked`, `requested` and `terms_valid` of ECOA and VMI. The two cases record different events (see the
  issue file, "Comparisons that are not built").
- A comparison of the natural-person facts of VMI, ELIG and E-Sign. Each has another definition (see the issue file,
  "Comparisons that are not built").
- A comparison of an ECOA application that is closed as incomplete with the notice duty of FCRA (see the issue file,
  "Comparisons that are not built").

## Requirements

### AUD-AGENTS

Each expected agent must give a result. The expected agents are the agents that the pack value `expected_agents` lists. A
case can add agents to that list. A case cannot remove an agent. The outcome is `satisfied` when each expected agent gave a
result. The outcome is `unable_to_determine` when a result is missing, and each missing agent is a missing fact. A call
that failed or a result that cannot be read is a missing result. A failed agent that the pack does not list is also a
missing result.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-thresholds
    cite: "Auditor pack: expected agents"
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "A call that failed or a result that cannot be read is a missing result. A failed agent that the pack does not list is also a missing result."
outcomes: [satisfied, unable_to_determine]
```

### AUD-RATE-SPREAD

The rate spread that the HMDA case reports must be equal to the spread that the HPML evaluation computed from the APR
minus the APOR. Both values are rounded to three decimal places. The rounding rule is round half up on the decimal value
as the case gives it: a value at x.xxx5 is rounded up, away from zero, so that it has one outcome. The check runs when
both values are present. The outcome is `satisfied` when they are equal and `not_satisfied` when they differ. The severity
is High.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "The rate spread values are rounded to three decimal places, and a value at x.xxx5 is rounded up, away from zero (round half up on the decimal value as it is given)."
outcomes: [satisfied, not_satisfied]
```

### AUD-PRICING-*

The HPML case, the HMDA case and the ATR case must give the same pricing evidence. The evaluator compares the APR and the
APOR of `hpml_case`, `hmda_case` and `atr_case`. It also compares the table date and the product of the APOR reference of
`hpml_case` and `hmda_case`. The ATR case has no APOR reference. Each item has its own rule result and its own rule ID:
`AUD-PRICING-APR`, `AUD-PRICING-APOR`, `AUD-PRICING-TABLE-DATE` and `AUD-PRICING-PRODUCT`. An item runs when two
or more of its values are present. The outcome is `satisfied` when the values are equal and `not_satisfied` when one
differs. The severity is High. The pack table of shared facts gives the field paths.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "The HPML case, the HMDA case and the ATR case must give the same APR and APOR. The HPML case and the HMDA case must give the same APOR table date and APOR product. The table of shared facts names each field. The severity is High."
outcomes: [satisfied, not_satisfied]
```

### AUD-AMOUNT

The loan amount must be the same in each case that gives it. The evaluator compares these fields:

- `hpml_case.principal_obligation`
- `hmda_case.amount`
- `fzd_case.loan_balance`
- `hvcre_case.credit_facility_amount`
- `atr_case.loan_amount`
- `brr_case.requested_amount`
- `brr_case.approved_amount`, only when `brr_case.decision` is `approved`
- `cev_case.transaction_value`
- `llim_case.new_amount`, only when it is more than zero

The evaluator does not compare `atr_case.total_loan_amount`, which is a different amount. The check runs when two or more
of these values are present. The outcome is `satisfied` when they are equal and `not_satisfied` when one differs. The
severity is Moderate. The pack table of shared facts gives the field paths.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "The loan amount must be the same in each case that gives it, and the table of shared facts names each field. The severity is Moderate."
outcomes: [satisfied, not_satisfied]
```

### AUD-DATES-*

The dates of the same event must be the same in each case. The institution uses one application date, one consummation
date and one decision date for all regimes. This is a more restrictive reading of the institution than the separate
definitions of Regulations B, C and Z.

The preceding historical policy describes the standalone audit. For a review with `comparison_evidence`, the dated
D20 decision applies only when the verified release establishes it on the review date. Amount, date, and rate-spread
comparisons require matching request, subject, source, version, times, event, purpose, meaning, and unit. Missing or
different scope is listed as not run. Other joined comparisons are not yet implemented with identity and are listed as
not run. The release does not establish current severity, rounding, or exclusions. The historical source and its
authorities remain unchanged. A joined review with incomplete comparisons cannot pass.
Joined findings have unassessed severity and are ordered by rule ID. No remediation priority is assigned without a
current priority policy.
In particular, the release request evidence `meaning` enum has no monitoring-item presence or decline measure.
The review cannot establish that the VMI item and HMDA register item describe the same subject and measure without
an authorized derived fact. The joined audit lists `AUD-DEMOGRAPHICS` as not run. It does not transfer monitoring answers.

Each historical event has one term:

- The application date is the date that a case gives for the application.
- The consummation date is the date that a case gives for the time that the borrower became obligated on the loan.
- The decision date is the date that a case gives for the credit decision.

The evaluator makes three comparisons. Each has its own rule result and its own rule ID: `AUD-DATES-APPLICATION`,
`AUD-DATES-CONSUMMATION` and `AUD-DATES-DECISION`. The fields are:

- Application date: `hmda_case.application_date`, `trid_case.application_received_date`,
  `ecoa_case.application_received_date`, `respa_case.application_date`, `brr_case.application_date`,
  `hpml_case.application_date` and `mla_case.application_date`.
- Consummation date: `trid_case.consummation_date`, `fzd_case.transaction_date`, `hvcre_case.loan_date`,
  `atr_case.consummation_date`, `fcra_case.consummation_date`, `respa_case.settlement_date`, `mla_case.obligation_date`,
  `brr_case.closing_date`, `terr_case.loan_date`, `llim_case.loan_date`, `hpml_case.consummation_date`,
  `elig_case.closing_date`, and `hmda_case.action_taken_date` only when `hmda_case.action_taken` is `originated`.
- Decision date: `ecoa_case.decision_date`, `fcra_case.decision_date`, `brr_case.decision_date`,
  `cev_case.transaction_date` and `elig_case.transaction_date`.

A comparison runs when two or more of its dates are present. The outcome is `satisfied` when the dates are equal and
`not_satisfied` when one differs. A difference names the dates and does not say which one is correct. The severity is
Moderate. The pack table of shared facts gives the field paths.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy, dates of the same event"
    quote: "The application date, the consummation date and the decision date must each be the same in each case that gives them, and the table of shared facts names each field. The severity is Moderate."
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy, one date for all regimes"
    quote: "The institution uses one application date, one consummation date and one decision date for all regimes. This is a more restrictive reading of the institution than the separate definitions in Regulations B, C and Z."
outcomes: [satisfied, not_satisfied]
```

### AUD-HPML-FLAG

The ATR flag for a higher-priced mortgage loan must agree with the HPML classification. The evaluator compares
`atr_case.higher_priced_mortgage_loan` with the classification of the HPML result. The classification `HPML` states true.
The classification `Not HPML` states false. Any other classification gives no statement. The check runs when the ATR case
gives the flag and the HPML classification is `HPML` or `Not HPML`. The outcome is `satisfied` when they agree and
`not_satisfied` when they differ. A difference does not say which value is correct. The severity is High.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "The ATR flag for a higher-priced mortgage loan must agree with the HPML classification when the classification is HPML or Not HPML. The severity is High."
outcomes: [satisfied, not_satisfied]
```

### AUD-PURPOSE

The purpose of the credit must be the same in each case that gives it. The evaluator reads `hpml_case.consumer_purpose`,
`trid_case.consumer_purpose`, `primary_purpose` of the ATR, RESPA, MLA and FCRA cases, `fzd_case.credit_purpose`,
`hmda_case.business_commercial_purpose` and `esign_case.primary_purpose`. The pack table of values that agree says which
values state a consumer purpose and which do not (for example `consumer_purpose` true and `primary_purpose` `consumer`).
A value that is in no row, such as `undetermined` or `other`, gives no statement. The evaluator does not read
`cev_case.business_loan`, which names the kind of borrower. The check runs when two or more cases give a statement. The
outcome is `satisfied` when the statements agree and `not_satisfied` when one differs. The severity is High.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "The purpose of the credit must be the same in each case that gives it, and the table of shared facts and the table of values that agree name each field and each value. The severity is High."
outcomes: [satisfied, not_satisfied]
```

### AUD-LIEN

The lien position must be the same in each case that gives it. The evaluator reads `hpml_case.lien_position`,
`fzd_case.lien_position`, `atr_case.lien_position`, `respa_case.security.lien_position` and `hmda_case.lar.lien_status`.
The pack table of values that agree maps the HMDA values `first_lien` and `subordinate_lien` to `first` and `subordinate`.
The RESPA value `none` and any other value give no statement. The check runs when two or more cases give a statement. The
outcome is `satisfied` when the statements agree and `not_satisfied` when one differs. The severity is High.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "The lien position must be the same in each case that gives it, and the table of shared facts and the table of values that agree name each field and each value. The severity is High."
outcomes: [satisfied, not_satisfied]
```

### AUD-DWELLING-*

The fact that the credit is secured by a dwelling, and the number of dwelling units, must be the same in each case that
gives them. The evaluator makes two comparisons. Each has its own rule result and its own rule ID, `AUD-DWELLING-SECURED`
and `AUD-DWELLING-UNITS`:

- Secured by a dwelling: `hmda_case.secured_by_dwelling`, `vmi_case.secured_by_dwelling`, `atr_case.secured_by_dwelling`,
  `mla_case.secured_by_dwelling` and `hpml_case.secured_by_principal_dwelling`. The HPML value counts only when it is true,
  and true agrees with secured by a dwelling. A value of false gives no statement, because a dwelling that is not the
  principal dwelling is still a dwelling.
- Dwelling units: `hpml_case.units`, `vmi_case.dwelling_units` and `hmda_case.lar.total_units`.

A comparison runs when two or more of its values are present. The outcome is `satisfied` when the values agree and
`not_satisfied` when one differs. The severity is High.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "The fact that the credit is secured by a dwelling, and the number of dwelling units, must be the same in each case that gives them, and the table of shared facts and the table of values that agree name each field and each value. The severity is High."
outcomes: [satisfied, not_satisfied]
```

### AUD-CREDIT-TYPE

The fact that the credit is closed-end must be the same in each case that gives it. The evaluator reads
`hpml_case.closed_end`, `trid_case.closed_end`, `hmda_case.credit_structure`, `fcra_case.credit_type` and
`mla_case.credit_type`. The pack table of values that agree maps `true` to `closed_end` and `false` to `open_end`. The
check runs when two or more cases give a value. The outcome is `satisfied` when the values agree and `not_satisfied` when
one differs. The severity is High.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "The fact that the credit is closed-end must be the same in each case that gives it, and the table of shared facts and the table of values that agree name each field and each value. The severity is High."
outcomes: [satisfied, not_satisfied]
```

### AUD-TERM

The loan term in months must be the same in each case that gives it. The evaluator compares
`hmda_case.lar.loan_term_months`, `fzd_case.term_months` and `atr_case.loan_term_months`. The evaluator does not read
`mla_case.installments`, which is a number of installments and not a number of months. The check runs when two or more of
these values are present. The outcome is `satisfied` when they are equal and `not_satisfied` when one differs. The severity
is Moderate.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "The loan term in months must be the same in each case that gives it, and the table of shared facts names each field. The severity is Moderate."
outcomes: [satisfied, not_satisfied]
```

### AUD-BORROWERS

The number of borrowers must be the same in each case that gives it. The evaluator reduces each value to one borrower or
two or more borrowers. It reads `ecoa_case.joint_application`, `hmda_case.lar_context.co_applicant_present`,
`brr_case.borrower_count` and the number of entries of `fcra_case.consumers`. The pack table of values that agree gives
the reduction. The check runs when two or more cases give a statement. The outcome is `satisfied` when the statements agree
and `not_satisfied` when one differs. The severity is Moderate.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "The number of borrowers, one or two or more, must be the same in each case that gives it, and the table of shared facts and the table of values that agree name each field and each value. The severity is Moderate."
outcomes: [satisfied, not_satisfied]
```

### AUD-DECISION

The credit decision must be the same in each case that gives it. The evaluator reads `ecoa_case.decision_type`,
`brr_case.decision`, `fcra_case.action` and `hmda_case.action_taken`. The pack table of values that agree sorts the values
into three groups: approved, denied, and not decided (withdrawn or closed as incomplete). A value that is in no group, such
as a counteroffer, gives no statement. The check runs when two or more cases give a statement. The outcome is `satisfied`
when the groups are the same and `not_satisfied` when one differs. The severity is High.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "The credit decision must be the same in each case that gives it, and the table of shared facts and the table of values that agree name each field and each value. The severity is High."
outcomes: [satisfied, not_satisfied]
```

### AUD-COVERAGE-FLAGS-*

The coverage flags of the HMDA case must agree with the results of the TRID and ATR agents. The evaluator makes two
comparisons. Each has its own rule result and its own rule ID, `AUD-COVERAGE-FLAGS-TRID` and `AUD-COVERAGE-FLAGS-ATR`.
`hmda_case.lar_context.subject_to_1026_19f` is compared with the TRID
classification. `hmda_case.lar_context.subject_to_1026_43c` is compared with the ATR classification. The classification
`Covered` states true and `Not Covered` states false. Any other classification gives no statement. A comparison runs when
the flag is a boolean and the classification is `Covered` or `Not Covered`. The outcome is `satisfied` when they agree and
`not_satisfied` when they differ. A difference does not say which value is correct. The severity is High.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "The coverage flags of the HMDA case must agree with the TRID result and the ATR result, and the table of shared facts names each field. The severity is High."
outcomes: [satisfied, not_satisfied]
```

### AUD-CASE-ID

One loan must have one case ID. The evaluator compares `case_id` of each case and the case ID of the loan file,
`case_information.case_id`, which the adapter passes as `case_id`. The check runs when two or more of these values are
present. The loan file ID is one of them, so a loan file ID that no case has is a difference. The outcome is `satisfied`
when all the case IDs are equal and `not_satisfied` when one differs. The severity is Low.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "One loan must have one case ID in each case that gives it, and in the loan file. The severity is Low."
outcomes: [satisfied, not_satisfied]
```

### AUD-DEMOGRAPHICS

Monitoring data that the VMI case records as provided or declined must also be in the HMDA register. The items are
ethnicity, race, sex and age. The check runs when the VMI case records one item or more as provided or declined, the HMDA
case has a register, and the HMDA classification is Covered or Potentially Covered. The outcome is `satisfied` when the
register has each of these items and `not_satisfied` when one is absent. The severity is High.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "Monitoring data that the VMI case records as provided or declined must also be in the HMDA register. The severity is High."
outcomes: [satisfied, not_satisfied]
```

### AUD-OCCUPANCY

The principal residence fact must be the same in the VMI, HPML and HMDA cases. The evaluator compares the VMI principal
residence flag, the HPML principal dwelling flag and the occupancy type of the HMDA register. The check runs when two or
more of these facts are present. The outcome is `satisfied` when they agree and `not_satisfied` when one differs. The
severity is Moderate.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "The principal residence fact must be the same in the VMI, HPML and HMDA cases. The severity is Moderate."
outcomes: [satisfied, not_satisfied]
```

### AUD-SCOPE

The VMI flag for a loan that HMDA reports must agree with the HMDA coverage result. The check runs when the VMI case gives
the flag and the HMDA classification is Covered or Not Covered. The outcome is `satisfied` when they agree and
`not_satisfied` when they differ. The severity is Moderate.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "The VMI flag for a loan that HMDA reports must agree with the HMDA coverage result. The severity is Moderate."
outcomes: [satisfied, not_satisfied]
```

### AUD-FARMER-HVCRE

The farmer status that the ELIG case records must be the same as the bona fide farmer fact of the HVCRE case. The pack
table of related facts gives the fields. The ELIG farmer status is "yes" when `elig_case.owns_agricultural_land` or
`elig_case.produces_agricultural_products` is true, or when `elig_case.produces_or_harvests_aquatic_products`,
`elig_case.aquatic_for_economic_gain` and `elig_case.aquatic_in_open_waters_uncontrolled` are all true. It is "no" when
both farmer facts are false and one aquatic fact is false. If not, it is not recorded. The HVCRE fact is
`hvcre_case.property.bona_fide_farmer`, one of the three facts that replace `property.agricultural_land_bona_fide_farmer`.
The HVCRE fact is "yes" when true and "no" when false. The check runs when both statuses are recorded. The outcome is
`satisfied` when the statuses are equal and `not_satisfied` when they differ. A difference names both regimes and does not
say which status is correct. When a status is not recorded, the check gives no rule result. The outcome is never
`satisfied` and never `not_satisfied` then. The record lists the check as a check that did not run, with the fact that is
not recorded. The severity is Moderate.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "The farmer status that the ELIG case records must be the same as the bona fide farmer fact of the HVCRE case, and the table of related facts names each field. A check on related facts reads recorded facts only. The severity is Moderate."
outcomes: [satisfied, not_satisfied]
```

### AUD-FARMER-YBS

The farmer status that the ELIG case records must be the same as the producer status of the persons who signed the note
in the YBS case. The check runs only when `elig_case.borrower_type` is `individual`. The ELIG farmer status is the one of
`AUD-FARMER-HVCRE`. The evaluator reads `is_agricultural_producer` of each subject of `ybs_case.subjects` whose ID is in
`ybs_case.primary_obligor_ids`. The YBS status is "yes" when one of these persons is true and "no" when each of them is
false. If not, it is not recorded. The check runs when both statuses are recorded. The outcome is `satisfied` when the
statuses are equal and `not_satisfied` when they differ. A difference names both regimes and does not say which status is
correct. When a status is not recorded, the check gives no rule result. The outcome is never `satisfied` and never
`not_satisfied` then. The record lists the check as a check that did not run, with the fact that is not recorded. The
severity is Moderate.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "When the ELIG borrower is an individual, the farmer status that the ELIG case records must be the same as the producer fact of each primary obligor of the YBS case, and the table of related facts names each field. A check on related facts reads recorded facts only. The severity is Moderate."
outcomes: [satisfied, not_satisfied]
```

### AUD-REGZ-COVERAGE

The statements of the cases about Regulation Z must agree. The pack table of related facts gives the fields and the
classifications. A statement says "subject" when `mla_case.regulation_z_exempt_or_not_subject` is false, when
`hmda_case.subject_to_reg_z` is true, or when the classification of the TRID, ATR or HPML result is a covered
classification. The covered classifications are `TRID Covered`, `Covered`, `Exempt From Repayment Ability`, `HPML` and
`Not HPML`. A statement says "not subject" when the MLA fact is true or the HMDA fact is false. Each other classification,
a null value and a missing field give no statement. The outcome is `not_satisfied` when one statement says subject and one
says not subject. The outcome is `satisfied` when a case fact (MLA or HMDA) and one more statement agree. Two classifications
alone give no rule result, and so do fewer than two statements. The record lists the check as a check that did not run,
with the facts that are not recorded. A difference names both statements and does not say which one is correct. The check
does not say that a disclosure rule of Regulation Z failed. The domain regimes decide that. The severity is High.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "The statements of the cases about Regulation Z must agree, and the table of related facts names each field and each classification. A check on related facts reads recorded facts only. The severity is High."
outcomes: [satisfied, not_satisfied]
```

### AUD-ESIGN-TRID

The check runs when the TRID case records a Loan Estimate or a Closing Disclosure, also a revised or corrected one, with the
delivery method `electronic`. If not, the run condition is false: the check gives no rule result and the record does not list
it as a check that did not run. The first electronic delivery date is the earliest delivery date of these disclosures. The
evaluator reads `esign_case.electronic_record_used` and, for each consumer of the E-Sign case, `consent.given`,
`consent.date` and the withdrawal. A consent counts when `consent.given` is true, the consent date is on or before the first
electronic delivery date, and the consumer did not withdraw before that date. The outcome is `not_satisfied` when
`electronic_record_used` is false, or each consumer has `consent.given` false, or each consent is dated after the first
electronic delivery date or was withdrawn before it. The outcome is `satisfied` when the record is used and one consumer has
a consent that counts. When a fact that the outcome needs is not recorded, the check gives no rule result and the record
lists it as a check that did not run, with that fact. The check states a difference between two cases. It does not say that
a disclosure rule of Regulation Z or of the E-Sign Act failed. The domain regimes decide that. The severity is High.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "When the TRID case records a Loan Estimate or a Closing Disclosure with the delivery method electronic, the E-Sign case must record an electronic record and a consent that is dated on or before the first electronic delivery date and was not withdrawn before it, and the table of related facts names each field. A check on related facts reads recorded facts only. The severity is High."
outcomes: [satisfied, not_satisfied]
```

### AUD-ESIGN-RESPA

The check runs when the RESPA case records a disclosure as electronic: the affiliated business disclosure with
`electronic` true, or the counseling list with the delivery method `electronic`. If not, the run condition is false: the
check gives no rule result and the record does not list it as a check that did not run. The evaluator reads
`esign_case.electronic_record_used`, `consent.given` of each consumer of the E-Sign case, and the RESPA consent fact
`electronic_consent_recorded`. The outcome is `not_satisfied` when `electronic_record_used` is false, or when the RESPA
consent fact is true and each consumer has `consent.given` false, or the reverse. The outcome is `satisfied` when the
record is used and the consent facts agree. When a fact that the outcome needs is not recorded, the check gives no rule
result and the record lists it as a check that did not run, with that fact. The check does not say that a disclosure rule
of RESPA or of the E-Sign Act failed. The domain regimes decide that. The severity is Moderate.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "When the RESPA case records a disclosure as electronic, the E-Sign case must record an electronic record, and the consent facts of the RESPA case and of the E-Sign case must agree, and the table of related facts names each field. A check on related facts reads recorded facts only. The severity is Moderate."
outcomes: [satisfied, not_satisfied]
```

### AUD-MARITAL

The check compares the community property fact of `ecoa_case.marital_status_inquiry` with `community_property` of the VMI
case. It also compares the ECOA `credit_type` with `vmi_case.individual_unsecured`: `individual_unsecured` agrees with true
and `other` agrees with false. A pair that has a value that is not recorded is not compared. The outcome is `not_satisfied`
when one pair differs. The outcome is `satisfied` when each recorded pair is equal. With no recorded pair, the check gives
no rule result and the record lists it as a check that did not run, with the facts. The check does not say that a rule of
12 CFR 1002.5 failed. The domain regimes decide that. The severity is Moderate.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "The community property state and the fact of individual unsecured credit must be the same in the ECOA case and in the VMI case, and the table of related facts names each field and each value. A check on related facts reads recorded facts only. The severity is Moderate."
outcomes: [satisfied, not_satisfied]
```

### AUD-ESCROW

The outcome is `not_satisfied` when `respa_case.escrow.account_established` is false and `fzd_case.escrow.escrowed` or
`hpml_case.escrow_established_before_consummation` is true. The outcome is `satisfied` when the RESPA fact is true and one
of the other two facts is true. Each other combination, and a fact that is not recorded, gives no rule result. The record
lists the check as a check that did not run, with the facts that are not recorded. The check does not say that a rule of
RESPA, of the Flood Disaster Protection Act or of Regulation Z failed. The severity is Moderate.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "The escrow account of the RESPA case must agree with the escrow facts of the FZD case and of the HPML case, and the table of related facts names each field. A check on related facts reads recorded facts only. The severity is Moderate."
outcomes: [satisfied, not_satisfied]
```

### AUD-NATURAL-PERSON

The check compares `atr_case.borrower_is_natural_person`, `mla_case.borrower_is_natural_person` and
`trid_case.consumer_natural_person`. A fact that is not recorded is not compared. The outcome is `not_satisfied` when the
recorded facts are not all equal. The outcome is `satisfied` when two or more recorded facts are equal. With fewer than two
recorded facts, the check gives no rule result and the record lists it as a check that did not run, with the facts. The
check does not say which value is correct. The severity is Moderate.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "The natural-person facts of the ATR case, the MLA case and the TRID case must be the same, and the table of related facts names each field. A check on related facts reads recorded facts only. The severity is Moderate."
outcomes: [satisfied, not_satisfied]
```

### AUD-OPEN-DAYS

The check compares `creditor_open_days` of the TRID case with `creditor_open_days` of the HPML case, as sets of days. When
both cases record `creditor_closed_dates`, it also compares these two sets of dates. A fact that is not recorded in one
of the cases is not compared. The outcome is `satisfied` when each compared pair is equal. The outcome is `not_satisfied`
when one compared pair differs. With no compared pair, the check gives no rule result and the record lists it as a check
that did not run. The check does not say which value is correct. The severity is Low.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "The days on which the creditor is open, and the dates on which it was closed, must be the same in the TRID case and in the HPML case, and the table of related facts names each field. A check on related facts reads recorded facts only. The severity is Low."
outcomes: [satisfied, not_satisfied]
```

### AUD-LENDER-KIND

A policy table of the pack gives, for each value of `lender_kind` of the BRR, ELIG, LLIM and TERR cases and for
`cev_case.lender_is_system_institution`, the lender classes that the value can mean. The classes are association, Farm
Credit Bank, agricultural credit bank, bank for cooperatives, other financing institution and not a System lender. A value
that is not recorded, or that is in no row of the table, gives no statement. The outcome is `not_satisfied` when two
recorded values have no common class. The outcome is `satisfied` when each two recorded values have a common class. With
fewer than two recorded values, the check gives no rule result and the record lists it as a check that did not run. The
check does not say which value is correct. The institution confirms the table (see the issue file). The severity is
Moderate.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "The lender values of the BRR, ELIG, LLIM, TERR and CEV cases must have one lender class in common, and the table of lender classes names each value. A check on related facts reads recorded facts only. The severity is Moderate."
outcomes: [satisfied, not_satisfied]
```

### AUD-SHARED-GAP-*

A fact that is missing in two or more agent results is one shared gap. A missing fact of an agent result is the field that
the result names, with the prefix of the case of that agent. For example, the missing fact `apor` of the HPML result is
`hpml_case.apor`. A missing fact that names more than one field, such as `apr/apor` of the HMDA result, gives each field.
Two missing facts are the same fact when the pack table of shared facts lists both full field paths under one shared fact.
Within the historical pack composite `apor_reference` entry, `apor_table_date` and `apor_product` are separate shared
facts. Their findings are `AUD-SHARED-GAP-APOR-TABLE-DATE` and `AUD-SHARED-GAP-APOR-PRODUCT`; a table date missing in
one agent and a product missing in another produces no shared-gap finding.
The last part of a field name does not decide. A missing fact that has no row in the table is not shared with another agent
result. Each shared gap gives one rule result with the outcome `not_satisfied` and its own rule ID: `AUD-SHARED-GAP`, a
hyphen and the name of the shared fact in capital letters, with a hyphen for each underscore (for example
`AUD-SHARED-GAP-APOR`). The rule gives no result when no fact is shared. The severity is Moderate.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "A fact that is missing in two or more agent results is one shared gap. Two missing facts are one fact when the table of shared facts gives both field paths to one shared fact. The severity is Moderate."
outcomes: [not_satisfied]
```

### AUD-AUTHORITY

Each domain record must stay inside its authorities. The check gives one rule result when one domain agent or more gave a
result. The outcome is `not_satisfied` when one of these conditions is true for one domain record or more:

- A regulatory rule result of the record has no authority in the record. This includes a rule result of a subject.
- An authority of the record names a source hash that the rule pack of that record does not list.
- A narrative of that agent cites a paragraph that its record lacks.
- An authority of the record has an ID that the authority table of the pack of that record does not have. The check
  compares the ID and not the cite.

If no condition is true, the outcome is `satisfied`. The message names each agent and each condition that is true. A
`not_satisfied` outcome is one cross-regime finding as the Scope defines the term. The severity is High.

The narrative of an agent is its reasoning, its examiner narrative, its status change narrative and its follow-ups. The
record lacks a cited paragraph when the `cite` of no authority of that record names it. A shorter form that names the same
paragraph is accepted. A parent paragraph or a whole section is a different paragraph.

A verbatim copy of wording that code wrote is not judged for citations. This wording is the rule messages of the record,
the missing-fact reasons, the validation reasons and the scope notes. Some of this wording cites a paragraph that no
authority of the record has. A citation outside such a copy follows the strict rule.

```yaml
basis: institution_policy
mark: P
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "Each domain record must stay inside its authorities. A record also stays inside its authorities when each authority ID of the record is in the authority table of its pack. The severity is High."
outcomes: [satisfied, not_satisfied]
```
