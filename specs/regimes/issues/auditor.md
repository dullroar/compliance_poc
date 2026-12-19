---
gist: "Read me when: you change the auditor regime specification or evaluator and need the known differences and open questions."
---

# Cross-regime audit - specification issues

## AUD-RATE-SPREAD catalog citation

Kind: error
Status: applied

The catalog cites `12 CFR 1003.4(a)(12)` for AUD-RATE-SPREAD. The auditor pack has no pinned regulation text, so no person
or script can verify this citation. The manifest says that the audit layer cites no regulation of its own. The code gives
the basis `institution_policy`. The specification cites only `Institution audit policy`. The code step removes the
regulation citation from the catalog entry.

## AUD-DEMOGRAPHICS catalog citation

Kind: error
Status: applied

The catalog cites `12 CFR 1002.13` and `12 CFR 1003.4(a)(10)` for AUD-DEMOGRAPHICS, and its mark of kind is `V`. The auditor
pack has no pinned text of these paragraphs. The specification cites only `Institution audit policy`. The code step removes
the regulation citations from the catalog entry. The regulatory duty belongs to the VMI and HMDA specifications.

## AUD-AGENTS case list of expected agents

Kind: unclear
Status: applied

The code replaces the pack list `expected_agents` with the list of the case when the case gives one. A case with a short
list can then get Pass while an agent of the pack list is missing. The adapter does not set the case list today. The
specification takes the more restrictive reading: a case can add agents and cannot remove one.

## AUD-AGENTS catalog citation

Kind: contradiction
Status: applied

The catalog cites `Institution audit policy` for AUD-AGENTS. The specification cites `Auditor pack: expected agents`,
which is the citation of the pack source that holds the value. The code step uses the citation of the specification.

## AUD-PRICING rate-set evidence

Kind: contradiction
Status: applied

The module text of the evaluator and the catalog entry say that the APR, the APOR and the rate-set evidence must be the
same. The code compares only the APR and the APOR. The specification takes the more restrictive reading: it also compares
the table date and the product of the APOR reference when both cases give them.

## AUD-DEMOGRAPHICS with no item to compare

Kind: error
Status: applied

When the VMI case records no item as provided or declined, the code gives `satisfied`. There is no data to compare, and
the absence of a fact is not compliance. The specification says that the check gives no rule result then.

## AUD-DATES decision date

Kind: gap
Status: applied

The catalog entry says that the application, decision and closing dates must be consistent. The code compares the
application date and the closing date. It does not compare a decision date. The audit report names these cases that give a
decision date: `ecoa_case.decision_date`, `fcra_case.decision_date` and `brr_case.decision_date`. It also names
`cev_case.transaction_date` and `elig_case.transaction_date`, which their schemas define as the date of the credit
decision. The pack had no text that defined such a group. The policy file now has the table of shared facts, and the
specification requires a comparison of the decision dates of these five fields (question 7 of plan `regaudit-auditor`, see
"Decision date of CEV and ELIG"). The code step `e02-same-event` builds it.

## Fields that AUD-AMOUNT, AUD-DATES and AUD-PRICING do not read (AUD-F02, AUD-F03, AUD-F04)

Kind: gap
Status: applied

The three requirements named only the cases of the time before the new regimes. Five more cases give the loan amount, four
more give an application date, nine more give the date of consummation, and the ATR case gives the APR and the APOR. A
difference in one of them gave Pass. The policy file now has a table of shared facts with the full field path of each case.
The specification names each field. Two fields have a condition: `brr_case.approved_amount` counts only when the decision
is approved, and `llim_case.new_amount` counts only when it is more than zero. The table does not hold
`atr_case.total_loan_amount`, which is a different amount. The ATR flag for a higher-priced mortgage loan is not part of
this entry: a later step adds its requirement. The code step `e02-same-event` reads the table.

## ATR flag and coverage facts that the regimes share (AUD-F04, AUD-F05)

Kind: gap
Status: applied

The audit read neither the ATR flag for a higher-priced mortgage loan nor the coverage facts that decide whether a regime
applies. A wrong value gave Not Covered and Not Applicable, which is a clean result, and the audit gave Pass. Question 2 of
plan `regaudit-auditor` decides that each fact gets a requirement. The specification adds nine requirements, all with the
mark S: `AUD-HPML-FLAG`, `AUD-PURPOSE`, `AUD-LIEN`, `AUD-DWELLING`, `AUD-CREDIT-TYPE`, `AUD-TERM`, `AUD-BORROWERS`,
`AUD-DECISION` and `AUD-COVERAGE-FLAGS`. Later steps add the requirements for the Regulation Z coverage, the farmer status
and the other shared facts. The policy file holds the field paths and the tables of values that agree.
These tables are institution policy that was made up for the demonstration. No pinned text of a regulation gives them, and
counsel confirms them.

Decisions of the specification:

- A value that is not one of the listed values gives no statement. Examples: `undetermined` in the HMDA business purpose,
  `other` in the MLA purpose, a null value. The check never reads the absence of a fact as agreement.
- `AUD-DWELLING` reads `hpml_case.secured_by_principal_dwelling` as a statement only when it is true. True agrees with
  secured by a dwelling. False gives no statement, because a dwelling that is not the principal dwelling is still a dwelling.
- `AUD-PURPOSE` reads `esign_case.primary_purpose` (plan `regaudit-esign` adds it). The value `personal_family_household`
  agrees with `consumer`.
- `AUD-LIEN` reads the HMDA value `first_lien` as `first`, and `subordinate_lien` as `subordinate`. The RESPA value `none`
  gives no statement.
- `AUD-DECISION` compares three groups: approved, denied, and withdrawn or closed as incomplete. A value that does not fit a
  group, such as a counteroffer, gives no statement.
- `AUD-COVERAGE-FLAGS` compares `hmda_case.lar_context.subject_to_1026_19f` with the TRID classification, and
  `subject_to_1026_43c` with the ATR classification. A classification of Covered or Not Covered gives a statement. Other
  classifications give none.
- The audit states the difference. It does not say which value is correct, and it does not decide a regime again.

Left out, with the reason:

- `cev_case.business_loan`. It follows the definition of a business loan in 12 CFR 614.4240(e), which names the kind of
  borrower. The other purpose facts name the purpose of the credit. The two can differ for one loan. A later plan can add the
  fact when the CEV case records the purpose.
- `hmda_case.lar.lien_status` codes other than the two above.
- The units of the dwelling are in `AUD-DWELLING` for the three cases that record them. Other unit facts are not compared.

Basis: the audit report of 2026-12-11, findings AUD-F04 and AUD-F05, and 12 CFR 1026.43(g)(1)(ii)(C) as the ATR
specification quotes it ("Is not a higher-priced mortgage loan, as defined in § 1026.35(a)."). No regulation of the audit
regime was read for the tables. Counsel confirms the tables of values.

## Policy text of the consistency checks

Kind: gap
Status: applied

The only policy source of the pack held the list of expected agents. No pinned file stated the consistency checks, the
severities, the rounding of the rate spread or the conclusion of the audit. These were in the code. The pack file
`audit-policy.yaml` (source `pack-auditor-audit-policy`) now holds the present checks, the severities, the conclusion and
the rounding rule. The file is policy that was made up for the demonstration, and the mark stays S. Each requirement with
the cite `Institution audit policy` quotes it. The file also holds the table of shared facts for the amount, the pricing evidence and the dates. Later steps add the other facts. The
question "what is the real policy of the institution" stays open: the institution decides, with counsel.

## Rounding of the rate spread (AUD-F17)

Kind: unclear
Status: applied

The specification said that both spread values are rounded to three decimal places, and did not name the rounding rule.
The code uses the default rounding of `Decimal.quantize` (half to even), so a value at x.xxx5 had an outcome that depended
on the digit before it. The HMDA rule compares the values with no rounding. The policy file now names the rule: round half
up, away from zero, on the decimal value as the case gives it. The code step changes `rules.py` and adds the boundary
tests. The difference from the HMDA rule stays: the audit rounds, and the HMDA rule does not.

## Checks that do not run

Kind: unclear
Status: applied

A consistency check with fewer than two values gives no rule result and no missing fact. The audit can then give Pass
although some checks did not run. The audit report (AUD-F01) shows Pass for a loan file with no case object: only
AUD-AGENTS and AUD-AUTHORITY ran. The specification now says that the record lists each check that did not run with the
values that it lacked, and that the narrative states the count. The policy sets no minimum number of checks for Pass
(decision 6 of plan `regaudit-auditor`). The institution decides if Pass needs a minimum. The code step
`e06-record-facts` builds the list.

## A domain result that is not clean (AUD-F01)

Kind: error
Status: applied

A domain agent with no case object gives Unable To Determine and no rule result. The audit read only the rule outcomes
and the value Non-Compliant, so it gave Pass and Compliant, also for a loan file with no case object. The specification
now says that a domain result is also an isolated finding when its compliance result is not Compliant and not Not
Applicable and no rule result of the agent is a finding. A null or unknown compliance result counts the same. Pass needs
each domain result to be Compliant or Not Applicable. The code step `e01-not-clean-result` changes `rules.py` and the
input schema.

## A failed agent that the pack does not list (AUD-F21)

Kind: gap
Status: applied

The code uses `failed_agents` only for the reason text of an expected agent. A failed agent that the pack does not list
gave no report. The specification now says that such an agent is also a missing result, and the policy file says it. The
code step `e01-not-clean-result` changes `rules.py`.

## AUD-SHARED-GAP field names

Kind: unclear
Status: applied

The code compares only the last part of each field name. Two different facts with the same last part, for example two
`amount` fields, show as one shared gap. This gives a false finding: `date` in BRR and flood is one example. It also
misses a true shared gap: HMDA names the missing APOR fact `apr/apor` and HPML names it `apor`, so the two results are
not one gap (finding AUD-F06). The specification now replaces the match on the last part of the name. A missing fact is
the field with the prefix of the case of its agent, and a name such as `apr/apor` gives each field. Two missing facts are
one fact when the table of shared facts lists both full field paths under one shared fact. A missing fact with no row in
the table is not shared with another agent result, so the audit gives no finding for it. This is the more restrictive
reading for a false finding and the less restrictive reading for a gap that the table does not list: a later pack
version adds each shared fact that is missing. Each shared gap has its own rule ID (see "Rule IDs of a check with more
than one result"). The code step `e04-shared-gap` builds it.

## Compliance result with a missing agent and no finding

Kind: unclear
Status: applied

The specification gives the conclusion Unable To Determine when there is no finding and an expected agent is missing. It
also says that the compliance result is Non-Compliant when a domain agent result is Non-Compliant, and Potential Issue
when an agent is missing. The old code gave the compliance result Unable To Determine in this case, also when a domain
agent result was Non-Compliant. The code now follows the compliance result text of the specification. The classification
and the determination status stay Unable To Determine. A specification step can make the text of the conclusion clear.

## AUD-AUTHORITY

Kind: gap
Status: applied

No regulation text applies. The rule is institution policy (plan requirement R4). The specification has the requirement
`AUD-AUTHORITY`, and the code has the rule.

The assembled result of a domain agent holds `authorities` and the narrative. The adapter now passes them to the evaluator.
The assembled result does not hold the authority IDs of each rule result or the source hashes of the rule pack. The
evaluator reads these from the current pack of the agent in the repository. It derives the authority IDs of a rule result
with the pack table, and the record must hold one of them or more. A rule result that does not have the basis
`institution_policy` is regulatory. An agent with no rule pack has no table and no listed hash.

The source `pack-auditor-thresholds` does not hold the words of this policy (see "Policy text of the consistency checks").

## AUD-AUTHORITY examiner paragraphs

Kind: unclear
Status: deferred

The plan requirement names the narrative of an agent. The specification does not apply the rule to the examiner paragraphs
of the response templates. The runner judges the citations of those paragraphs, and the auditor does not check them again.

## One term for each compared date (AUD-F10)

Kind: unclear
Status: open

The code uses three terms for one compared value: consummation, closing and action. Regulation Z defines consummation as
the time that the consumer becomes contractually obligated, and that is not closing. The three application dates have
three definitions in Regulations B, C and Z. Regulation C lets the institution report the date on the form. Two correct
inputs can differ, and the action text says to correct the inputs that differ.

Question: Which dates of the cases are the same event? Default of this plan: the institution uses one application date,
one consummation date and one decision date for all regimes. This is a more restrictive policy reading. A difference is a
finding that names the dates and does not say which one is correct. Who decides: the institution, with counsel.

The specification and the policy file now use the default. AUD-DATES has one defined term for each event: the application
date, the consummation date and the decision date. The term "closing date" and the term "action date" are gone. The policy
file records the reading as more restrictive than the definitions of Regulations B, C and Z. The entry stays open until
the institution and counsel confirm it. The labels and actions of the code and the catalog follow in later steps.
Alternative: compare only dates with the same definition. The comparisons then cover fewer dates, and AUD-DATES can lose
the application date comparison.

## Conclusion of the audit (AUD-F14)

Kind: gap
Status: applied

The specification gave the determination status only for "No agent result". It did not name the remediation priorities,
the root cause, the recommended action or the outcome of each agent. When the audit has findings and an expected agent is
missing, the code gives the status Determined. The specification now gives the determination status of each line of the
conclusion and the order of the remediation priorities. It keeps Determined for findings with a missing agent (decision 3
of plan `regaudit-auditor`). The root cause, the recommended action and the outcome of each agent stay out of the
specification. The owner of the audit policy confirms the status.

Question: Is the determination status Determined or Review Required in that case? Default of this plan: Determined, as
the code does today. The specification states it. Who decides: the owner of the audit policy. Alternative: Review
Required changes the status in `rules.py`.

## Rule IDs of a check with more than one result (AUD-F16)

Kind: unclear
Status: open

Two findings of one check have one rule ID, for example two AUD-PRICING results. The shared examiner check refuses a
second paragraph for one rule ID, so code writes the paragraphs. The AUD-AUTHORITY message lists each rule ID and can be
over the word limit of 110 words in the compact form.

Question: Does each comparison get its own rule ID, or does the examiner check match paragraphs by order? Default of this
plan: one rule ID for each comparison, in this regime only. The shared `check_paragraphs` does not change. The
AUD-AUTHORITY message gives the count of rule results and the first three IDs. Who decides: the owner. Alternative: match
by order, which changes `compliance_common/narrative.py` in plan `regaudit`.

The specification now uses the default. Five checks make more than one comparison, and their requirements have a rule ID
with a `*` part: `AUD-PRICING-*` (APR, APOR, TABLE-DATE, PRODUCT), `AUD-DATES-*` (APPLICATION, CONSUMMATION, DECISION),
`AUD-DWELLING-*` (SECURED, UNITS), `AUD-COVERAGE-FLAGS-*` (TRID, ATR) and `AUD-SHARED-GAP-*` (one for each shared fact).
The term "closing" is not part of an ID: AUD-DATES has one consummation date (see "One term for each compared date"). The
policy file lists the IDs. The entry stays open until the owner confirms it. The code step `e05-rule-ids` and the later
steps build the IDs, the catalog and the tests.

## AUD-AUTHORITY authority table of the pack (AUD-F19)

Kind: gap
Status: open

The three conditions of AUD-AUTHORITY do not compare the authority IDs or cites of the record with the authority table of
the pack. A record with an invented authority gives `satisfied`.

Question: Does AUD-AUTHORITY get a fourth condition: an authority of the record has an ID that the authority table of the
pack does not have? Default of this plan: yes. Who decides: the owner. Alternative: no new condition, and this entry stays
open.

The specification now has the fourth condition. The authority table of the pack is `pack/authorities.yaml` of the agent
of the record. The check compares the ID of each authority, and not its cite. The entry stays open until the owner
confirms it. The code step `e06-record-facts` builds it.

## Standard prompt block (AUD-F20)

Kind: unclear
Status: open

Two sentences of the standard prompt block are not true for the auditor. One says that the agent calls the tool with the
audit input of the user message, but the user message of the auditor has no audit input. The other says that each
authority has a quote, but the auditor authorities have no quote today. The standard block is outside this regime. It is
built by `builders/`. This regime does not change it. Plan `regaudit` changes the standard block for a regime with
`NARRATE_CASE = False` and for authorities with no quote. Step `s02-audit-policy` of this plan gives the auditor
authorities a quote. Who decides: the owner of plan `regaudit`.

## 2026-12-15 APOR shared-gap decision

The current evaluator treats APOR table date and product as separate shared facts.
Two agents missing the same table date produce `AUD-SHARED-GAP-APOR-TABLE-DATE`;
missing the same product produces `AUD-SHARED-GAP-APOR-PRODUCT`. Mixed missing
fields do not form a shared gap. The historical `apor_reference` pack entry is
a composite. Splitting that raw key requires a future Foundation release and
new pin. The historical issue text below records the prior design.

## APOR gap that AUD-SHARED-GAP misses (AUD-F06)

Kind: error
Status: applied

HPML names the missing fact `apor` and HMDA names it `apr/apor`. The match on the last part of the name misses this gap,
and the audit gives no cross-regime finding. Default of this plan: a pack table of shared facts gives the full field path
of each case, and two missing facts are one gap when the table gives both paths to one fact. The issue "AUD-SHARED-GAP
field names" holds the behavior of the code. Who decides: the owner. The specification now follows the default: `apor` of
the HPML result is `hpml_case.apor`, `apr/apor` of the HMDA result gives `hmda_case.apr` and `hmda_case.apor`, and the
table lists `hpml_case.apor` and `hmda_case.apor` under the shared fact `apor`. The two results are one shared gap with
the rule ID `AUD-SHARED-GAP-APOR`.

## Evaluation date of the audit (AUD-F07)

Kind: gap
Status: applied

The specification did not name the evaluation date. The code took the latest of seven date fields of the cases, so the
date of the record was a date of the loan and not the date of the review. With no date it gave 1970-01-01, and with a date
that is not ISO it raised an error that is not a validation error. The specification now says that the evaluation date is
`case_information.review_date` of the loan file, and that the adapter passes it as `review_date`. A value that is absent
or is not a calendar date in the form YYYY-MM-DD is not used: the record names the value and gives no evaluation date.
The evaluator never takes a date of a case, never gives 1970-01-01 and never raises an error for it. The pack policy file
holds the rule. The code step `e06-record-facts` changes `adapter.py`, `rules.py` and the input schema.

## A missing evaluation date and the conclusion (AUD-F07)

Kind: unclear
Status: open

The specification does not say if a missing or bad `review_date` stops Pass. It says only that the record names the value.
The more restrictive reading is that Pass needs a valid evaluation date. The specification does not take it, because
decision 6 of plan `regaudit-auditor` sets no minimum for Pass and the audit has no regulation that requires the date.

Question: Does a missing or bad `review_date` change the conclusion? Default of this plan: no. The record lists the value
in the checks that did not run. Who decides: the owner of the audit policy.

## Case ID of the loan file (AUD-F08)

Kind: gap
Status: applied

AUD-CASE-ID compared only the case IDs of the cases. The record has the case ID of the loan file, and it can differ from
each case ID while the check is satisfied. The specification now says that the case ID of the loan file,
`case_information.case_id`, is one of the compared values. The check runs when two or more values are present, with the
loan file ID as one of them. The code step `e06-record-facts` builds it.

## Decision date of CEV and ELIG (question 7)

Kind: gap
Status: open

The specification now holds this decision: AUD-DATES compares `cev_case.transaction_date` and
`elig_case.transaction_date` with the other decision dates. The entry stays open for counsel.

Question: Do `cev_case.transaction_date` and `elig_case.transaction_date` join the decision date comparison of AUD-DATES?
Decision: yes. This changes the default of question 1 ("AUD-DATES decision date" and "One term for each compared date"),
which left the two dates out because the sample loan held the closing date there. AUD-DATES compares both fields with the
decision dates of ECOA, FCRA and BRR.

Basis: (1) `compliance_mcp/cev/pack/input.schema.json` and `compliance_mcp/elig/pack/input.schema.json` (repository files,
no URL): each describes `transaction_date` as the "Date of the credit decision". (2) `plans/archive/regaudit/reference/shared-work.md`
(repository file, no URL): step `z01-join` sets `cev_case.transaction_date` of the shared loans to the date of the credit
decision. Confidence: medium. The institution confirms that one decision date serves the five regimes. No regulation text
was read for this answer.

Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

## Farmer status of ELIG and HVCRE (question 8)

Kind: gap
Status: open

Question: Does the audit compare the bona fide farmer fact of the HVCRE case with the farmer facts of the ELIG case?
Decision: yes. New requirement `AUD-FARMER-HVCRE` (institution policy, mark S, severity Moderate). It takes the farmer
status from the recorded ELIG facts of 12 CFR 613.3000(a)(1) and (a)(4) and compares it with the HVCRE fact. A fact that
is not recorded gives no result.

Basis: (1) https://www.law.cornell.edu/cfr/text/12/628.2 - the agricultural exclusion of an HVCRE exposure: "financing for
the agricultural and aquatic needs of bona fide farmers, ranchers, and producers and harvesters of aquatic products under
[section] 613.3000 of this chapter". (2) https://www.law.cornell.edu/cfr/text/12/613.3000 - (a)(1): "Bona fide farmer or
rancher means a person owning agricultural land or engaged in the production of agricultural products, including aquatic
products under controlled conditions." Confidence: high. Counsel confirms that the two cases record the same borrower when
a loan has two or more borrowers.

Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

The specification now has `AUD-FARMER-HVCRE`. The policy file holds a table of related facts, apart from the table of
shared facts. A related fact is a status that two cases record with different fields, so AUD-SHARED-GAP and AUD-DATES do
not read the table. A check on related facts reads recorded facts only. A fact that is not recorded gives no rule result,
never `satisfied` and never `not_satisfied`, and the record lists the check as a check that did not run, with that fact.
The ELIG farmer status is "yes" when `owns_agricultural_land` or `produces_agricultural_products` is true, or when
`produces_or_harvests_aquatic_products`, `aquatic_for_economic_gain` and `aquatic_in_open_waters_uncontrolled` are all
true. It is "no" when both farmer facts are false and one aquatic fact is false. If not, it is not recorded. The HVCRE fact
is `hvcre_case.property.bona_fide_farmer`, one of the three facts that replace
`property.agricultural_land_bona_fide_farmer`. Both cases record the same borrower only when the loan has one borrower:
counsel confirms the case of two or more borrowers. The code step `e07-farmer-rules` builds the check.

## Producer status of YBS and farmer status of ELIG (question 9)

Kind: gap
Status: open

Question: Does the audit compare the producer fact of the YBS case with the farmer facts of the ELIG case? Decision: yes.
New requirement `AUD-FARMER-YBS` (mark S, severity Moderate), only when the ELIG borrower is an individual. It compares
the ELIG farmer status with `is_agricultural_producer` of the persons in `primary_obligor_ids`. Plan `regaudit-ybs` gives
that fact the meaning of 12 CFR 613.3000(a)(1) and (a)(4), so the two cases record one status.

Basis: (1) https://www.fca.gov/template-fca/bank/YBS_FAQs_Final.pdf - FCA FAQ of 2025-08-21, question 9: "If a borrower is
eligible for Farm Credit System financing under [section] 613.3000 and meets the definitions of a young, beginning, and/or
small farmer". (2) The same FAQ, question 5: "If the minor is a bona fide farmer as defined in [section] 613.3000(a)(1) and
they are legally signed on the note as a primary obligor". (3) https://www.law.cornell.edu/cfr/text/12/614.4165 -
(a)(1)(i): "Loans made to farmers, ranchers, and producers or harvesters of aquatic products under title I or II of the
Act". Confidence: medium. Counsel confirms the link from 12 CFR 613.3000(a) to 12 CFR 614.4165. Only guidance makes it.

Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

The specification now has `AUD-FARMER-YBS`. It runs when `elig_case.borrower_type` is `individual`. It reads
`is_agricultural_producer` of each subject whose ID is in `primary_obligor_ids` of the YBS case. The YBS status is "yes"
when one person is true and "no" when each is false. If not, it is not recorded, and the check gives no rule result and is
listed as a check that did not run. A guarantor is not a primary obligor, so the check does not read a guarantor. The code
step `e07-farmer-rules` builds the check.

## Regulation Z coverage of MLA, HMDA, TRID, ATR and HPML (question 10)

Kind: gap
Status: open

Question: Does the audit compare the Regulation Z result of the MLA case with the coverage that TRID, ATR and HPML find?
Decision: yes. New requirement `AUD-REGZ-COVERAGE` (mark S, severity High). `mla_case.regulation_z_exempt_or_not_subject`
true and `hmda_case.subject_to_reg_z` false say "not subject". The opposite values and a covered classification of TRID,
ATR or HPML say "subject". Two statements that differ are a finding. AUD-DWELLING also reads the HPML principal dwelling
fact.

Basis: (1) https://www.law.cornell.edu/cfr/text/32/232.3 - (f)(2)(iv): "Any credit transaction that is an exempt
transaction for the purposes of Regulation Z (other than a transaction exempt under 12 CFR 1026.29)". (2) The same page,
(f)(2)(i): "A residential mortgage, which is any credit transaction secured by an interest in a dwelling". (3)
https://www.consumerfinance.gov/rules-policy/regulations/1026/3/ - 12 CFR 1026.3: "The following transactions are not
subject to this part"; 1026.19(e) and (f), 1026.35 and 1026.43 are sections of that part. Confidence: high. Counsel
confirms that a partial exemption, such as 12 CFR 1026.3(h), is not an exempt transaction of 32 CFR 232.3(f)(2)(iv).

Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

The specification now has `AUD-REGZ-COVERAGE`. The policy file holds the statements in its table of related facts, with the
list of covered classifications: `TRID Covered`, `Covered`, `Exempt From Repayment Ability`, `HPML` and `Not HPML`. Each
other classification gives no statement. One statement of subject and one of not subject give `not_satisfied`. A case fact
(MLA or HMDA) and one more statement that agree give `satisfied`. Two classifications alone, or fewer than two statements,
give no rule result, and the record lists the check as a check that did not run. The requirement has the mark S, not V. The
auditor regime has no regulation, and the pinned source of the pack is the policy file. The quotes of the basis above are
in the pinned sources of the MLA and TRID regimes. The code step builds the check.

## Electronic delivery and the E-Sign consent (question 11)

Kind: gap
Status: open

Question: Does the audit compare a disclosure that another case records as delivered by electronic means with the consent
facts of the E-Sign case? Decision: yes. New requirements `AUD-ESIGN-TRID` (mark S, severity High) and `AUD-ESIGN-RESPA`
(mark S, severity Moderate). An electronic Loan Estimate or Closing Disclosure differs from an E-Sign case that records no
electronic record, no consent, or no consent on or before the delivery date. The audit states the difference. It does not
decide 12 CFR 1026.19.

Basis: (1) https://www.consumerfinance.gov/rules-policy/regulations/1026/interp-19/ - comment 19(e)(1)(iv)-2: "the creditor
did not obtain the consumer's consent to receive disclosures via email prior to delivering the disclosures, then the
creditor does not comply". Comment 19(f)(1)(iii)-2 says the same for the Closing Disclosure. (2)
https://www.consumerfinance.gov/rules-policy/regulations/1026/37/ - 1026.37(o)(3)(iii): "subject to compliance with the
consumer consent and other applicable provisions of the Electronic Signatures in Global and National Commerce Act". (3)
https://www.consumerfinance.gov/rules-policy/regulations/1026/38/ - 1026.38(t)(3)(iii) has the same sentence. The
paragraphs 1026.19(e)(1)(iv) and (f)(1)(iii) do not name the E-Sign Act; their comments and these two paragraphs do. (4)
https://www.consumerfinance.gov/rules-policy/regulations/1024/20/ - 12 CFR 1024.20(a)(4): "The list may be provided in
electronic form, subject to compliance with the consumer consent and other applicable provisions" of the E-Sign Act.
Confidence: high. The `esign` regime judges a consent on the delivery date with no recorded order. The audit gives no
finding for it.

Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

The specification now has `AUD-ESIGN-TRID` and `AUD-ESIGN-RESPA`, both with the mark S. The auditor regime has no
regulation, so no requirement of this step has the mark V. Each requirement states the difference between two cases. Neither
requirement says that a disclosure rule of Regulation Z, RESPA or the E-Sign Act failed. The domain regimes decide that.
`AUD-ESIGN-TRID` runs when a Loan Estimate, a Closing Disclosure, or a revised or corrected one has the delivery method
`electronic`. The first electronic delivery date is the earliest of these dates. A withdrawal counts as before that date
when the withdrawal date (the effective date, or the received date when there is none) is earlier. `AUD-ESIGN-RESPA` runs
when the RESPA case records the affiliated business disclosure as electronic or the counseling list with the delivery
method `electronic`. The RESPA schema holds the consent as `electronic_consent_recorded` in each of these two objects.
A rule whose run condition is false gives no rule result and no entry in the list of checks that did not run. The code step
builds the checks.

## Community property and marital status facts of ECOA and VMI (question 12)

Kind: gap
Status: open

Question: Does the audit compare the community property fact and the marital status inquiry facts of the ECOA and VMI
cases? Decision: yes for the two facts that both cases record. New requirement `AUD-MARITAL` (mark S, severity Moderate)
compares `community_property` and the fact of individual unsecured credit. No for `asked`, `requested` and `terms_valid`:
ECOA records the inquiry of the credit decision, and VMI the request for monitoring. The plans of `ecoa` and `vmi` build
one reading of 12 CFR 1002.5(d)(1), so the audit does not compare their outcomes.

Basis: (1) https://www.consumerfinance.gov/rules-policy/regulations/1002/5/ - 12 CFR 1002.5(d)(1): "unless the applicant
resides in a community property state or is relying on property located in such a state". (2)
`plans/archive/regaudit/reference/audits/ecoa.md`, finding ECOA-F18 (repository file, no URL): the code and the catalog limit
`asked` to the credit decision process, and 12 CFR 1002.5(a)(2) keeps the request for monitoring apart. Confidence: high.
Nothing for counsel in this plan. The reading of 12 CFR 1002.5(d)(1) is a question of the plans of `ecoa` and `vmi`.

Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

The specification now has `AUD-MARITAL` (mark S, Moderate). It compares `community_property` of
`ecoa_case.marital_status_inquiry` and of the VMI case. It also compares the ECOA `credit_type` with
`vmi_case.individual_unsecured`: `individual_unsecured` agrees with true, and `other` agrees with false. One pair that
differs gives `not_satisfied`. Each recorded pair that is equal gives `satisfied`. A pair with a missing value is not
compared. The check does not say that a rule of 12 CFR 1002.5 failed. The code step builds the check.

## Escrow account, natural person, open days and lender kind (question 13)

Kind: gap
Status: open

Question: Which other facts that two regimes record does the audit compare? Decision: four new requirements with the mark
S: `AUD-ESCROW` (RESPA against FZD and HPML), `AUD-NATURAL-PERSON` (ATR, MLA, TRID), `AUD-OPEN-DAYS` (TRID, HPML) and
`AUD-LENDER-KIND` (BRR, ELIG, LLIM, TERR, CEV). AUD-PURPOSE also reads `esign_case.primary_purpose`. This follows the
decision of question 2: each shared coverage fact gets a requirement.

Basis: (1) https://www.consumerfinance.gov/rules-policy/regulations/1026/35/ - 1026.35(b)(1): "unless an escrow account is
established before consummation for payment of property taxes and premiums for mortgage-related insurance required by the
creditor". (2) https://www.consumerfinance.gov/rules-policy/regulations/1026/2/ - 1026.2(a)(6): "Business day means a day
on which the creditor's offices are open to the public for carrying on substantially all of its business functions." (3)
https://www.consumerfinance.gov/rules-policy/regulations/1026/3/ - 1026.3(a)(2): "An extension of credit to other than a
natural person, including credit to government agencies or instrumentalities." (4) `compliance_mcp/<key>/pack/input.schema.json`
of `brr`, `elig`, `llim` and `terr` (repository files, no URL): each case has a `lender_kind` with its own list of values.
Confidence: medium. The institution confirms the table of lender classes. No regulation gives one table for the five facts.

Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

The specification now has the four requirements, each with the mark S. Each states a difference between cases and does
not say that a rule of a regime failed.

- `AUD-ESCROW` (Moderate) is `not_satisfied` when `respa_case.escrow.account_established` is false and
  `fzd_case.escrow.escrowed` or `hpml_case.escrow_established_before_consummation` is true. It is `satisfied` when the
  RESPA fact is true and one of the two is true. Each other combination gives no result.
- `AUD-NATURAL-PERSON` (Moderate) compares `atr_case.borrower_is_natural_person`, `mla_case.borrower_is_natural_person`
  and `trid_case.consumer_natural_person`. `AUD-OPEN-DAYS` (Low) compares `creditor_open_days` of the TRID and HPML cases
  as sets of days, and `creditor_closed_dates` when both cases record it. At this time the HPML schema has no
  `creditor_closed_dates`, so the dates are not compared until a regime records them.
- `AUD-LENDER-KIND` (Moderate) uses a policy table of lender classes. The table is open for the institution to confirm.
  The value `system_institution` of BRR can mean an association, a Farm Credit Bank or an agricultural credit bank. The
  value `other` of LLIM and of TERR can mean an other financing institution or a lender that is not in the System. The
  TERR value `other` can also mean a bank for cooperatives. Two recorded values with no common class give
  `not_satisfied`.

The code step (e09-shared-fact-rules) builds the five rules. Each field path that they read is in the schema of its regime,
except `hpml_case.creditor_closed_dates`: the HPML schema has no such field. `AUD-OPEN-DAYS` compares the closed dates only
when both cases record them, so it compares the open days only until the HPML regime records the dates. On
`sample_loan.json` none of the ten rules on related facts gives `not_satisfied`.

## Comparisons that are not built (question 14)

Kind: gap
Status: open

Question: Which comparisons across regimes does this plan not build, and why? Decision: six, each with an "Out of scope"
line.

1. Electronic appraisal copy of HPML against the E-Sign consent. Reason: the HPML case records no electronic copy.
2. Electronic notice of BRR against the E-Sign consent. Reason: BRR has its own agreement fact for a borrower who can be a
   business.
3. YBS program credit and territory. Reason: the YBS case records neither fact.
4. RESPA business days. Reason: the case records a day, not the open days.
5. Reverse mortgage facts. Reason: RESPA splits its fact, and HMDA has its own definition.
6. `asked`, `requested` and `terms_valid` of ECOA and VMI (question 12). Reason: the two cases record different events.

Basis: (1) https://www.consumerfinance.gov/rules-policy/regulations/1026/35/ - 1026.35(c)(6)(iii): "may be provided to the
applicant in electronic form, subject to compliance with the consumer consent and other applicable provisions" of the
E-Sign Act. The HPML case has no fact for it. (2) https://www.law.cornell.edu/cfr/text/12/614.4165 - (a)(1)(i) limits
program credit to loans "under title I or II of the Act". The YBS case has no fact for the title or the territory. (3)
`plans/archive/regaudit/reference/shared-work.md`, part "For the auditor and for the documents" (repository file, no URL): an ECOA
application that is closed as incomplete does not alone make a notice duty of `fcra`, so the audit does not compare the
two. Confidence: medium. A later plan adds a check when a regime records the missing fact, for example an electronic
delivery value in the HPML case.

Decided by the plan author for the owner on 2026-12-11; counsel must confirm.

The specification now has one "Out of scope" line for each of the six comparisons. It has two more lines. First, the
natural-person facts of VMI, ELIG and E-Sign have other definitions, so `AUD-NATURAL-PERSON` does not read them. Second, an
ECOA application that is closed as incomplete is not compared with the notice duty of FCRA.

## Explained results of the HMDA case

Kind: gap
Status: applied

The code names an explained result `HMDA-LAR-FIELDS` that the HMDA regime does not have. The HMDA specification has the
rules `HMDA-RATE-SPREAD`, `HMDA-LAR-12` (the rate spread item), `HMDA-LAR-10` (the demographic item) and the roll-up
`HMDA-LAR-ITEMS`. The specification now names the real rule IDs. `AUD-RATE-SPREAD` explains `HMDA-RATE-SPREAD` and
`HMDA-LAR-12`. `AUD-DEMOGRAPHICS` explains `HMDA-LAR-10`.

Two questions stay open for the institution. First, `HMDA-RATE-SPREAD` can fail because the spread does not apply, and
`HMDA-LAR-10` can fail for another item such as income. The evaluator cannot read the reason, so it drops an explained
result whenever the explaining check is `not_satisfied`. Second, `HMDA-LAR-ITEMS` is a roll-up of all register items, so
the specification keeps it as an isolated finding. The code step makes the evaluator follow this text.

## Cross-regime finding term

Kind: unclear
Status: applied

The old text said that a cross-regime finding is a difference between regimes. `AUD-AUTHORITY` and `AUD-SHARED-GAP` give a
finding that does not compare two regimes: `AUD-AUTHORITY` can name one agent, and `AUD-SHARED-GAP` names a fact that is
missing. The specification now defines a cross-regime finding as a `not_satisfied` result of a rule of this audit. The two
rules are inside the term. The prompt body changes in a later step.

## Recommended action and root cause wording

Kind: contradiction
Status: applied

The code of three rules gave an action or a root cause that says which value is correct, or that names a legal basis. The
catalog action for the same rules is neutral, so one finding had two actions. The specification now says that the
recommended action of a finding is the catalog `action`, and that the root cause is a neutral sentence that does not say
which value is correct. The code step uses the catalog wording.

## Withdrawal not recorded in AUD-ESIGN-TRID

Kind: unclear
Status: open

The specification says that a consent counts when the consumer did not withdraw before the first electronic delivery
date. It does not say what an absent withdrawal fact means. The evaluator builds the more restrictive reading: a consumer
whose `withdrawal.withdrew` is not recorded does not count, and a consumer who withdrew with no valid effective date and no
valid received date does not count. If no other consumer counts, the check gives no rule result and the record lists it as
a check that did not run, with the fact. Counsel or the owner decides if an absent withdrawal object means no withdrawal.
The same reading applies to a date that is not a calendar date in the form YYYY-MM-DD: it is not recorded.
A disclosure with the delivery method `electronic` and no valid delivery date also gives no rule result, because the first
electronic delivery date is then unknown.

## Suite conventions S-1 and S-3

Kind: gap
Status: applied

The specification now states that S-1 does not apply (the regime has no coverage rule) and states how S-3 applies. The
mapping of the compliance result did not change.
