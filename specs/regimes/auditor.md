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

An isolated finding is a domain agent that has a rule result with the outcome `not_satisfied`, `unable_to_determine`,
`review_required` or `not_eligible`. It is also a domain agent whose compliance result is not Compliant and not Not
Applicable, when no rule result of that agent is a finding. A null or unknown compliance result counts the same. The
summary of such a finding gives the compliance result and the missing facts of the agent. A cross-regime finding of the rate spread explains the HMDA rate spread result, and a
cross-regime finding of the demographic data explains the HMDA register fields result. The evaluator does not repeat an
explained result as an isolated finding.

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

The compliance result is Non-Compliant when a domain agent result is Non-Compliant. If not, it is Potential Issue when
there is a finding or a missing agent. If not, it is Compliant.

## Out of scope

- A new decision about a regime, or a change of a domain agent result.
- The text of a regulation and its interpretation. `AUD-AUTHORITY` does not judge if a quote supports a rule.
- Which of two different values is correct.
- Funds pricing, loan servicing and the general ledger.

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

### AUD-PRICING

The HPML case, the HMDA case and the ATR case must give the same pricing evidence. The evaluator compares the APR and the
APOR of `hpml_case`, `hmda_case` and `atr_case`. It also compares the table date and the product of the APOR reference of
`hpml_case` and `hmda_case`. The ATR case has no APOR reference. Each item has its own rule result. An item runs when two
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

### AUD-DATES

The dates of the same event must be the same in each case. The institution uses one application date, one consummation
date and one decision date for all regimes. This is a more restrictive reading of the institution than the separate
definitions of Regulations B, C and Z. Each event has one term:

- The application date is the date that a case gives for the application.
- The consummation date is the date that a case gives for the time that the borrower became obligated on the loan.
- The decision date is the date that a case gives for the credit decision.

The evaluator makes three comparisons, and each has its own rule result. The fields are:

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
    cite: "Institution audit policy"
    quote: "The application date, the consummation date and the decision date must each be the same in each case that gives them, and the table of shared facts names each field. The severity is Moderate."
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "The institution uses one application date, one consummation date and one decision date for all regimes. This is a more restrictive reading of the institution than the separate definitions in Regulations B, C and Z."
outcomes: [satisfied, not_satisfied]
```

### AUD-CASE-ID

One loan must have one case ID. The check runs when two or more cases give a case ID. The outcome is `satisfied` when all
the case IDs are equal and `not_satisfied` when one differs. The severity is Low.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "One loan must have one case ID in each case that gives it. The severity is Low."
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

### AUD-SHARED-GAP

A fact that is missing in two or more agent results is one shared gap. Two missing facts are the same fact when the last
part of their field names is the same. Each shared gap gives one rule result with the outcome `not_satisfied`. The rule
gives no result when no fact is shared. The severity is Moderate.

```yaml
basis: institution_policy
mark: S
authority:
  - source: pack-auditor-audit-policy
    cite: "Institution audit policy"
    quote: "A fact that is missing in two or more agent results is one shared gap. The severity is Moderate."
outcomes: [not_satisfied]
```

### AUD-AUTHORITY

Each domain record must stay inside its authorities. The check gives one rule result when one domain agent or more gave a
result. The outcome is `not_satisfied` when one of these conditions is true for one domain record or more:

- A regulatory rule result of the record has no authority in the record. This includes a rule result of a subject.
- An authority of the record names a source hash that the rule pack of that record does not list.
- A narrative of that agent cites a paragraph that its record lacks.

If no condition is true, the outcome is `satisfied`. The message names each agent and each condition that is true. A
`not_satisfied` outcome is one cross-regime finding. The severity is High.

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
    quote: "Each domain record must stay inside its authorities. The severity is High."
outcomes: [satisfied, not_satisfied]
```
