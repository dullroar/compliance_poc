---
gist: "Read me when: you work on a finding of the regulation audit of the regime `auditor` (2026-12-11), or you review what the audit found."
---

> Audit record of 2026-12-11, model Claude Fable 5.2 at high effort, read-only. It is the reading of a model, not a legal review. `<audit work folder>` is the work folder of the auditor: the probe scripts and the fetched regulation text are not kept in the repository. Each probe input and output that a finding needs is in the finding. The brief of the audit is [audit-brief.md](../audit-brief.md).

# Audit: auditor (Cross-regime audit), specification revision 2
Auditor: Claude Fable 5.2, effort high, 2026-12-11. Method: brief of 2026-12-11.

## Verdict

NEEDS WORK. 21 findings: S1 1, S2 7, S3 7, S4 6. Four of the five deferred issues are in class 3.

The three that matter most:

1. AUD-F01 (S1). When the loan file has no `<key>_case` object, the domain agent gives Unable To Determine with no rule result. The audit then says "All 18 expected agents reported", Pass and Compliant. A loan file with no case object at all gets Pass and Compliant.
2. AUD-F02 to AUD-F05 (S2). The consistency checks read 7 of the 18 case objects. They were not extended when the ten new regimes were added. A different APR, loan amount, closing date, purpose or lien position in the ATR, RESPA, MLA, FCRA, BRR, CEV, LLIM, TERR or ELIG case gives Pass and Compliant. A wrong coverage fact can move a regime to Not Covered, and the audit does not see it.
3. AUD-F06 and the deferred issue "AUD-SHARED-GAP field names" (class 3). The match on the last part of a field name gives a false shared gap (`date` in BRR and flood) and misses a true one (APOR missing in HPML and HMDA).

This regime has no regulation. Dimension B has no finding: each of the 11 requirements has the basis `institution_policy` (10 with mark S, 1 with mark P), no requirement has mark V, and no catalog entry cites a regulation. Where a finding names regulation text, the text is from the pinned sources of another regime.

## Checks run

- `.venv/bin/python scripts/check_regime_spec.py auditor`: `ok auditor: 11 requirements`.
- `.venv/bin/python scripts/trace_spec.py auditor` (the command of the brief): FAIL for each outcome, because the test module cannot import `evaluator_contract`. With `PYTHONPATH=tests` before it: `ok auditor: 11 requirements traced (stage code)`.
- `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_auditor_evaluator`: 33 tests, OK, 45 s.
- Probes `p1_baseline.py` to `p14_min.py` and `seal_scan.py` in `<audit work folder>/probe/auditor/`. Each probe builds the audit input with the real evaluators, `assemble` and the auditor adapter, as `tests/test_auditor_evaluator.py` does. `common.py` also follows `agents/runner.py:219-223` for a case object that is absent.
- `seal_scan.py`: ran the 18 domain evaluator test modules (754 tests, 0 failures) and recorded each sealed record (2654). Result: a record with a result that is not Compliant or Not Applicable always has a bad rule result, except the record with no rule result that `unavailable_record` makes.
- No fetch. The regime has no regulation.
- I changed no file in the repository. `git status` showed `memory/AGENTS.md`, `memory/claude-only-testing.md` and `plans/archive/regaudit/` as changed or new from 08:50 MST. These are not from this audit.

## Coverage table

The only pinned source is `compliance_mcp/auditor/pack/thresholds.yaml`. As the brief says for this regime, the other rows are the facts that two or more regimes share. "Sample" means that `sample_loan.json` holds the field. "Schema" means that only the input schema of the regime holds it. "Probed" means that a probe changed the value and the audit result did not change (see the findings).

| Pinned text or shared fact | Where it is | Requirement, issue or GAP |
| --- | --- | --- |
| `expected_agents` (18 keys) | `thresholds.yaml:6-24`. Equal to the registry and to `agents.yaml` today (probed). No test holds them equal. | AUD-AGENTS. Test gap in AUD-F18. |
| `authority_note` | `thresholds.yaml:1-3` | Not a requirement. See issue "Policy text of the consistency checks". |
| Case ID | `case_id` of each of the 18 cases; `case_information.case_id` of the loan file | AUD-CASE-ID for the cases. GAP for the loan file: AUD-F08. |
| APR | `hpml_case.apr`, `hmda_case.apr`, `atr_case.apr` (sample) | AUD-PRICING for HPML and HMDA. GAP for ATR: AUD-F04 (probed). |
| APOR | `hpml_case.apor`, `hmda_case.apor`, `atr_case.apor` (sample) | AUD-PRICING for HPML and HMDA. GAP for ATR: AUD-F04 (probed). |
| APOR reference (table date, product) | `hpml_case.apor_reference`, `hmda_case.apor_reference` | AUD-PRICING. |
| Rate spread | `hmda_case.reported_rate_spread`; HPML evaluation `spread` | AUD-RATE-SPREAD. |
| Higher-priced mortgage loan | HPML classification; `atr_case.higher_priced_mortgage_loan` (sample) | GAP: AUD-F04 (probed). |
| Loan amount | `hpml_case.principal_obligation`, `hmda_case.amount`, `fzd_case.loan_balance`, `hvcre_case.credit_facility_amount` | AUD-AMOUNT. |
| Loan amount | `atr_case.loan_amount`, `brr_case.requested_amount` and `approved_amount`, `cev_case.transaction_value`, `llim_case.new_amount` (sample) | GAP: AUD-F02 (probed). |
| Application date | `hmda_case.application_date`, `trid_case.application_received_date`, `ecoa_case.application_received_date` | AUD-DATES. Term question in AUD-F10. |
| Application date | `respa_case.application_date`, `brr_case.application_date` (sample); `hpml_case.application_date`, `mla_case.application_date` (schema) | GAP: AUD-F03 (probed for RESPA and BRR). |
| Closing date | `trid_case.consummation_date`, `fzd_case.transaction_date`, `hvcre_case.loan_date`, `hmda_case.action_taken_date` when originated | AUD-DATES. Term question in AUD-F10. |
| Closing date | `atr_case.consummation_date`, `fcra_case.consummation_date`, `respa_case.settlement_date`, `mla_case.obligation_date`, `brr_case.closing_date`, `terr_case.loan_date`, `llim_case.loan_date` (sample); `hpml_case.consummation_date`, `elig_case.closing_date` (schema) | GAP: AUD-F03 (probed for RESPA, MLA, FCRA, BRR, TERR, LLIM). |
| Decision date | `ecoa_case.decision_date`, `fcra_case.decision_date`, `brr_case.decision_date`; `cev_case.transaction_date` and `elig_case.transaction_date` ("Date of the credit decision") | Issue "AUD-DATES decision date" (deferred, class 3). |
| Decision or action | `ecoa_case.decision_type`, `brr_case.decision`, `fcra_case.action`, `hmda_case.action_taken` | GAP: AUD-F05 (probed for HMDA). |
| Demographic items | `vmi_case.monitoring.items`; `hmda_case.lar.applicant`, `lar.age` | AUD-DEMOGRAPHICS (presence only: AUD-F12). |
| Principal residence | `vmi_case.principal_residence`, `hpml_case.secured_by_principal_dwelling`, `hmda_case.lar.occupancy_type` | AUD-OCCUPANCY. `elig_case.borrower_will_occupy_as_principal_residence` (schema) is not read: AUD-F05. |
| HMDA reportable | `vmi_case.hmda_reportable`; HMDA classification | AUD-SCOPE. |
| Purpose of the credit | `hpml_case.consumer_purpose`, `trid_case.consumer_purpose`, `primary_purpose` of ATR, RESPA, MLA and FCRA, `fzd_case.credit_purpose`, `hmda_case.business_commercial_purpose`, `cev_case.business_loan` | GAP: AUD-F05 (probed for RESPA and flood). |
| Lien position | `lien_position` of HPML, flood and ATR, `respa_case.security.lien_position`, `hmda_case.lar.lien_status` | GAP: AUD-F05 (probed for ATR and flood). |
| Secured by a dwelling; units | `secured_by_dwelling` of HMDA, VMI, ATR and MLA; `hpml_case.units`, `vmi_case.dwelling_units`, `hmda_case.lar.total_units` | GAP: AUD-F05 (probed). |
| Closed-end credit | `hpml_case.closed_end`, `trid_case.closed_end`, `hmda_case.credit_structure`, `fcra_case.credit_type` | GAP: AUD-F05 (probed for TRID). |
| Term | `hmda_case.lar.loan_term_months`, `fzd_case.term_months`, `atr_case.loan_term_months`, `mla_case.installments` | GAP: AUD-F05 (probed for MLA and flood). |
| Number of borrowers | `ecoa_case.joint_application`, `hmda_case.lar_context.co_applicant_present`, `brr_case.borrower_count`, `fcra_case.consumers` | GAP: AUD-F05 (probed for ECOA). |
| Coverage flags in the HMDA case | `hmda_case.lar_context.subject_to_1026_19f` against the TRID result; `subject_to_1026_43c` against the ATR result | GAP: AUD-F05 (probed). |
| Missing facts | `missing_facts` of each result | AUD-SHARED-GAP. Issue "AUD-SHARED-GAP field names" and AUD-F06. |
| Authorities and narrative | each result | AUD-AUTHORITY. Issue "AUD-AUTHORITY examiner paragraphs". |

## Findings

### AUD-F01 A domain result with no rule result gives Pass and Compliant
- Severity / dimension / confidence: S1 / B and C (specification defect first) / confirmed.
- Policy text: `specs/regimes/auditor.md:33-34` "An isolated finding is a domain agent that has a rule result with the outcome `not_satisfied`, `unable_to_determine`, `review_required` or `not_eligible`." Lines 44 and 47-48: "No finding and all expected agents reported: Pass." "The compliance result is Non-Compliant when a domain agent result is Non-Compliant. If not, it is Potential Issue when there is a finding or a missing agent. If not, it is Compliant." Against these: `docs/regimes.md:35` "A fact that is not recorded is never compliance." and `prompts/auditor.md:48` "never conclude compliance from silence".
- Repository: `compliance_mcp/auditor/rules.py:248-254` (isolated findings read only rule outcomes), `rules.py:263-276` (conclusion), `rules.py:228` and `232-233` (AUD-AGENTS counts each key in `results`). `agents/runner.py:219-223`: when the case object is absent, the agent gives the record of `unavailable_record` (`compliance_common/decision.py:103-116`: `rule_results: []`, all three verdict fields Unable To Determine). `compliance_mcp/auditor/pack/input.schema.json:41-46`: `compliance_result` is any string or null.
- What is wrong: the audit reads the compliance result of a domain agent only to find Non-Compliant. A domain result of Unable To Determine or Potential Issue with no bad rule result is not a finding. The audit then gives Pass, Determined and Compliant. The specification says the same, so the specification is wrong first.
- Evidence:
  - `p2_unavailable.py` P2a. Input: the clean loan of `tests/test_auditor_evaluator.py:236-253` with `fzd_case` deleted. The auditor sees for flood: `{"classification": "Unable To Determine", "compliance_result": "Unable To Determine", "rules": [], "missing_facts": [{"field": "fzd_case", ...}]}`. Output: `classification Pass, status Determined, result Compliant, isolated {}, missing []`, AUD-AGENTS `All 18 expected agents reported.`
  - P2b. `fzd_case`, `atr_case` and `llim_case` deleted: Pass, Compliant.
  - `p3_more.py` P3a. Loan file `{"case_information": {"case_id": "X-1"}}` (no case object). Output: Pass, Determined, Compliant. Rules: `AUD-AGENTS satisfied`, `AUD-AUTHORITY satisfied`. Evaluation date `1970-01-01`.
  - P2c. One result with `compliance_result` Potential Issue and `rules: []`: Pass, Compliant. With Non-Compliant and `rules: []`: classification Pass, result Non-Compliant.
  - `p13_edges.py`. `compliance_result` of `null`, `"Non Compliant"` or `"Review Required"`: Pass, Compliant.
  - `seal_scan.py`: in 2654 records of the 18 evaluators, the only records that are not clean and have no bad rule result are the `unavailable_record` records. So the path of the defect is the absent case object.
- Fix:
  - Specification (`specs/regimes/auditor.md`, Scope; revision 3; issue entry in `specs/regimes/issues/auditor.md`): an isolated finding is also a domain result with a compliance result that is not Compliant and not Not Applicable, when no rule result of that agent is a finding. Its summary gives the compliance result and the missing facts of the agent. A compliance result that is null or not one of the five values of `compliance_common/decision.py:70` is treated the same. State that Pass needs each domain result to be Compliant or Not Applicable.
  - Schema (`pack/input.schema.json`): `compliance_result` with the enum of the five values and null.
  - Code (`rules.py:248-254`, `263-276`). Tests in `tests/test_auditor_evaluator.py`: an absent case object through `adapter.unavailable` and `assemble`; a loan file with no case object; a result with Potential Issue and no rule result.

### AUD-F02 AUD-AMOUNT reads four of the eight cases that hold the loan amount
- Severity / dimension / confidence: S2 / A / confirmed.
- Policy text: `specs/regimes/auditor.md:107-108` "The loan amount must be the same in each case. The evaluator compares the HPML principal obligation, the HMDA amount, the flood loan balance and the HVCRE credit facility amount."
- Repository: `rules.py:169-171`. Not read: `atr_case.loan_amount`, `brr_case.requested_amount` and `approved_amount`, `cev_case.transaction_value` (schema: "Amount of the loan, loan commitment or other extension of credit"), `llim_case.new_amount`. No issue entry and no out-of-scope line.
- What is wrong: the first sentence says "each case". The check has the four cases of the time before the ten new regimes.
- Evidence: `p4_unchecked.py`, base is the clean loan (Pass, Compliant). `atr_case.loan_amount=999999`: Pass / Compliant, no AUD rule not satisfied, no isolated finding. The same result for `brr_case.approved_amount=500000`, `cev_case.transaction_value=300000`, `llim_case.new_amount=100000`.
- Fix: specification AUD-AMOUNT: name each field. Give a condition where a field is not always the loan amount (`llim_case.new_amount` is "0 when it adds no amount"; `brr_case.approved_amount` only when the decision is approved; do not add `atr_case.total_loan_amount`, which is a different amount). Or write an out-of-scope line for each field that the owner leaves out. Then `rules.py:169-171`, tests, catalog line 31.

### AUD-F03 AUD-DATES reads three of seven application dates and four of thirteen closing dates
- Severity / dimension / confidence: S2 / A / confirmed.
- Policy text: `specs/regimes/auditor.md:122-125` "The dates of the same event must be the same in each case. ... The first compares the application date of the HMDA, TRID and ECOA cases. The second compares the closing date: the TRID consummation date, the flood transaction date, the HVCRE loan date, and the HMDA action date when the HMDA action is originated."
- Repository: `rules.py:172-178`. Not read: see the two GAP rows of the coverage table. No issue entry and no out-of-scope line. `tests/test_auditor_evaluator.py:252` sets `atr_case.consummation_date` to `2026-05-01` while `trid_case.consummation_date` and `fcra_case.consummation_date` are `2024-05-01`, and line 255 expects `("Pass", "Compliant")`.
- What is wrong: nine cases give the date on which the loan closed and the check does not read them. Four cases give an application date and the check does not read them.
- Evidence: `p4_unchecked.py`. Each of these gives Pass / Compliant with no AUD rule not satisfied: `respa_case.application_date=2024-01-02`, `brr_case.application_date=2024-01-02`, `respa_case.settlement_date=2024-07-01`, `mla_case.obligation_date=2024-07-01`, `fcra_case.consummation_date=2024-07-01`, `brr_case.closing_date=2024-07-01`, `terr_case.loan_date=2024-07-01`. `llim_case.loan_date=2024-07-01` gives only isolated LLIM findings (the limit base date), no AUD finding.
- Fix: specification AUD-DATES: name each field of the two comparisons, after the decision of AUD-F10 about which dates are the same event. Then `rules.py:172-178`, tests (change the ATR date of test line 252 to a date that agrees, and keep the ATR pack year by a different means), catalog line 39.

### AUD-F04 The ATR pricing facts and the ATR flag for a higher-priced mortgage loan are not compared
- Severity / dimension / confidence: S2 / A / confirmed.
- Policy text: `specs/regimes/auditor.md:92` "The HPML case and the HMDA case must give the same pricing evidence." Regulation text for the flag: `compliance_mcp/atr/pack/sources` 12 CFR 1026.43(g)(1)(ii)(C), quoted in `specs/regimes/atr.md:741`: "Is not a higher-priced mortgage loan, as defined in § 1026.35(a)." So the ATR flag is the HPML result by definition.
- Repository: `rules.py:165-168` reads `hpml_case` and `hmda_case` only. `atr_case.apr`, `atr_case.apor` and `atr_case.higher_priced_mortgage_loan` (`compliance_mcp/atr/rules.py:655`) are not read by the auditor.
- What is wrong: three cases give the APR and the APOR, and two are compared. The ATR case states the HPML status as a fact, the HPML agent decides it, and no rule compares them. AUD-SCOPE does this kind of comparison for VMI and HMDA.
- Evidence: `p4_unchecked.py`. `atr_case.apr=9.99` (HPML and HMDA 8.12): Pass / Compliant. `atr_case.apor=5.0`: Pass / Compliant. `atr_case.higher_priced_mortgage_loan=True` with the HPML classification `Not HPML`: Pass / Compliant.
- Fix: specification: AUD-PRICING also compares the ATR APR and APOR. New requirement (for example `AUD-HPML-FLAG`, mark S, severity High): the ATR flag must agree with the HPML classification when the classification is `HPML` or `Not HPML`. Then `rules.py`, tests, one catalog entry.

### AUD-F05 No rule compares the coverage facts that the regimes share
- Severity / dimension / confidence: S2 / A / confirmed.
- Policy text: `specs/regimes/auditor.md:13-14` "It decides ... if the regimes agree about the same facts".
- Repository: no requirement, no issue entry and no out-of-scope line for: purpose of the credit, lien position, secured by a dwelling, units, closed-end credit, term, number of borrowers, decision or action, and the flags `subject_to_1026_19f` and `subject_to_1026_43c` of the HMDA case. The fields are in the coverage table.
- What is wrong: these facts decide the coverage of a regime. A regime with a wrong value gives Not Covered and Not Applicable, which is a clean result. The audit is the only place that can see the difference, and it does not look.
- Evidence: `p12_flags.py` and `p4_unchecked.py`, base is the clean loan.
  - `respa_case.primary_purpose="business"` (TRID, HPML, ATR, MLA, FCRA say consumer): RESPA becomes `Not Covered`; audit Pass / Compliant.
  - `atr_case.secured_by_dwelling=False` (HMDA, VMI, MLA say true): ATR becomes `Not Covered`; audit Pass / Compliant.
  - `trid_case.closed_end=False` (HPML says true): TRID becomes `Not Covered`; audit Pass / Compliant.
  - `atr_case.lien_position="subordinate"`, `fzd_case.lien_position="subordinate"`, `vmi_case.dwelling_units=3`, `fzd_case.credit_purpose="business"`, `mla_case.installments=120`, `fzd_case.term_months=120`, `ecoa_case.joint_application=False`, `hmda_case.lar_context.subject_to_1026_43c=False`: each Pass / Compliant.
  - `hmda_case.action_taken="denied"` (ECOA and BRR say approved): no AUD finding.
- Fix: specification: one requirement for each fact, or an out-of-scope line. A small set that covers the probes: `AUD-PURPOSE`, `AUD-LIEN`, `AUD-DWELLING` (secured by a dwelling and units), `AUD-CREDIT-TYPE` (closed-end), `AUD-TERM`, `AUD-DECISION`. Each needs a table that says which values of two different enums agree (for example `consumer_purpose: true` and `primary_purpose: consumer`). Put the table in a pack file (see the issue "Policy text of the consistency checks"). Then `rules.py`, tests, catalog entries.

### AUD-F06 AUD-SHARED-GAP does not find a gap that two regimes name differently
- Severity / dimension / confidence: S2 / B and C / confirmed.
- Policy text: `specs/regimes/auditor.md:200-201` "A fact that is missing in two or more agent results is one shared gap. Two missing facts are the same fact when the last part of their field names is the same."
- Repository: `rules.py:202-211`. HMDA names the missing fact `apr/apor` (`compliance_mcp/hmda/rules.py:178`). HPML names it `apor`.
- What is wrong: the second sentence does not do what the first says. The regimes do not use one name for one fact. The issue "AUD-SHARED-GAP field names" records the false finding. It says "it cannot hide a finding". That is not correct: the rule also misses a true shared gap.
- Evidence: `p7_missed_gap.py`. Input: clean loan with `apor` removed from `hpml_case`, `hmda_case` and `atr_case`. Missing facts: hpml `['apor']`, hmda `['apr/apor']`, atr `[]`. Output: `Isolated Findings / Potential Issue`, no cross-regime finding, no AUD-SHARED-GAP rule result. This is the fact for which AUD-PRICING says "Use one APOR lookup (apor_reference) for both regimes" (`rules.py:166`).
- Fix: specification: two missing facts are the same fact when a pack table of shared facts gives both field paths to one shared fact (the same table as AUD-F02 to AUD-F05). The full field path with the case is the key, not the last part. Then `rules.py:202-211`, tests for the APOR gap and for the false `date` gap of the issue.

### AUD-F07 The evaluation date of the audit record is not in the specification, and it can be 1970-01-01 or an error
- Severity / dimension / confidence: S2 / C / confirmed.
- Policy text: none. `specs/regimes/auditor.md` does not name the evaluation date or the fields that give it.
- Repository: `rules.py:41` (`DATE_KEYS`), `rules.py:224-225`: the latest string of seven field names in all cases, else `1970-01-01`. `date.fromisoformat` gets the string with no check. `pack/input.schema.json:102-107` does not check the cases.
- What is wrong: the code reads facts that the specification does not name. `review_date` is not in the list, so the date of the audit record is a date of the loan, not of the review. With no date the record says 1970-01-01. With one date that is not ISO the evaluator raises `ValueError`, which is not an `EvaluatorValidationError`. The domain agent of that case fails correctly, and then the audit fails too.
- Evidence: `p3_more.py` P3b. Input: sample loan with `hvcre_case.loan_date="TBD"`. The HVCRE evaluator gives `EvaluatorValidationError Invalid canonical HVCRE input at loan_date`. The auditor on that batch gives `ValueError Invalid isoformat string: 'TBD'`. P3a and P2c: `evaluation_date 1970-01-01`.
- Fix: specification: say which date is the evaluation date of the audit. The loan file has `case_information.review_date`; the adapter can pass it as `review_date`. Say what the evaluator does with no date and with a bad date (ignore the value and name it, never 1970-01-01). Then `adapter.py:49-52`, `input.schema.json`, `rules.py:224-225`, tests.

### AUD-F08 AUD-CASE-ID does not compare the case ID of the loan file
- Severity / dimension / confidence: S2 / A / confirmed.
- Policy text: `specs/regimes/auditor.md:139` "One loan must have one case ID."
- Repository: `adapter.py:50-52` passes `case_information.case_id` as `case_id`. `rules.py:179-180` compares only the IDs in `cases`. `compliance_common/decision.py:63` puts the top-level ID on the audit record.
- What is wrong: the audit record can have a case ID that no case has, and AUD-CASE-ID is satisfied.
- Evidence: `p3_more.py` P3c. Input: sample loan with `case_information.case_id="OTHER-LOAN-9"`. Output: record `case_id: OTHER-LOAN-9`; `AUD-CASE-ID satisfied, "Case id agrees across cases: hpml_case=TEST-2024-001, ..."`.
- Fix: specification AUD-CASE-ID: the case ID of the loan file is one of the compared values. Then `rules.py:179`, one test.

### AUD-F09 The explained results name a rule that no evaluator emits
- Severity / dimension / confidence: S3 / C / confirmed.
- Policy text: `specs/regimes/auditor.md:34-36` "a cross-regime finding of the demographic data explains the HMDA register fields result. The evaluator does not repeat an explained result as an isolated finding."
- Repository: `rules.py:40` `EXPLAINS = {"AUD-RATE-SPREAD": {"HMDA-RATE-SPREAD"}, "AUD-DEMOGRAPHICS": {"HMDA-LAR-FIELDS"}}`. HMDA has no rule `HMDA-LAR-FIELDS` (`specs/regimes/hmda.md`: `HMDA-LAR-01` to `HMDA-LAR-38` and `HMDA-LAR-ITEMS`). `tests/test_response_catalog.py:26-27` records this as `NEVER_EMITTED`. `tests/test_auditor_evaluator.py:62` `assertNotIn("HMDA-LAR-FIELDS", ...)` cannot fail. `compliance_mcp/hmda/lar.py:376-379`: `HMDA-LAR-12` is a copy of the `HMDA-RATE-SPREAD` result.
- What is wrong: the HMDA results that the two cross-regime findings explain are repeated as isolated findings and as remediation priorities. The specification names a result that does not exist. The issue file has no entry.
- Evidence: `p1_baseline.py`, sample loan. Cross-regime findings: `AUD-RATE-SPREAD`, `AUD-DEMOGRAPHICS`. Isolated HMDA summary: `HMDA-COVERAGE review_required; HMDA-LAR-01 unable_to_determine; HMDA-LAR-04 unable_to_determine; HMDA-LAR-10 unable_to_determine; HMDA-LAR-12 not_satisfied; HMDA-LAR-ITEMS not_satisfied`. `HMDA-LAR-10` is the demographic item and `HMDA-LAR-12` is the rate spread item.
- Fix: specification Scope: name the rule IDs: `AUD-RATE-SPREAD` explains `HMDA-RATE-SPREAD` and `HMDA-LAR-12`; `AUD-DEMOGRAPHICS` explains `HMDA-LAR-10`. Decide if an explained result is dropped only when its own message is about the same difference (`HMDA-RATE-SPREAD` can fail because the spread does not apply, and `HMDA-LAR-10` can fail for income). Decide about the roll-up `HMDA-LAR-ITEMS`. Then `rules.py:40`, test line 59-63 with real IDs, and remove the entry of `tests/test_response_catalog.py:27`.

### AUD-F10 One name for dates that the regulations define differently
- Severity / dimension / confidence: S3 / D and B / confirmed for the terms; question for the policy.
- Regulation text (pinned in other packs): `compliance_mcp/trid/pack/sources/12-cfr-1026-2.xml` 1026.2(a)(13): "Consummation means the time that a consumer becomes contractually obligated on a credit transaction." 1026.2(a)(3)(ii): "an application consists of the submission of the consumer's name, the consumer's income, the consumer's social security number to obtain a credit report, the property address, an estimate of the value of the property, and the mortgage loan amount sought." `compliance_mcp/hmda/pack/sources/12-cfr-1003-4.xml` 1003.4(a)(1)(ii): "the date the application was received or the date shown on the application form." `compliance_mcp/ecoa/pack/sources/12-cfr-1002-2.xml` 1002.2(f): "Application means an oral or written request for an extension of credit that is made in accordance with procedures used by a creditor for the type of credit requested."
- Repository: `rules.py:172-178`: labels `Application date` and `Closing/action date`; actions "Confirm the application received date and correct the inputs that differ." and "Confirm the consummation date and correct the inputs that differ." `specs/regimes/auditor.md:123-125` calls the TRID consummation date a closing date. `catalog/auditor.yaml:39` "closing dates".
- What is wrong: three terms (consummation, closing, action) are used for one compared value, and consummation has a definition in Regulation Z that is not "closing". The three application dates have three definitions. Regulation C lets the institution report the date on the form. So two correct inputs can differ, and the action text tells the user to "correct the inputs that differ".
- Evidence: comparison of the texts above with the code lines. No probe is needed: the behavior is as the specification says.
- Fix: specification AUD-DATES: use one term for each compared event and define it ("the date on which the borrower became obligated on the note" or the term the institution chooses). Record as a more restrictive policy reading that the institution uses one application date for Regulation B, Regulation C and Regulation Z, or compare only dates with the same definition. Add an issue entry with the question for the institution. Then the labels and actions of `rules.py:172-178` and catalog line 39.

### AUD-F11 Two recommended actions and three root causes say which value is correct
- Severity / dimension / confidence: S3 / D / confirmed.
- Policy text: `specs/regimes/auditor.md:54` Out of scope: "Which of two different values is correct." `prompts/auditor.md:46` "do not say which of two different values is correct".
- Repository:
  - `rules.py:163-164` AUD-RATE-SPREAD: root cause "The HMDA reported rate spread was not derived from the same APR and APOR evidence HPML used"; action "Recompute the HMDA rate spread as APR minus the APOR for the rate-set date and correct the LAR entry."
  - `rules.py:200` AUD-SCOPE: action "Align the VMI hmda_reportable flag with the HMDA coverage determination."
  - `rules.py:189` AUD-DEMOGRAPHICS: root cause "Monitoring information collected under Regulation B did not reach the HMDA loan/application register".
  - `rules.py:101`: root cause "... is recorded differently in different regimes' inputs" (this one is neutral).
- What is wrong: the first two say that the HMDA register entry and the VMI flag are the wrong values. The evaluator cannot know that. The third states the legal basis of the collection. The evaluator cannot know it: when the VMI case says the loan is reportable, the VMI evaluator treats the collection as permitted by Regulation C (`compliance_mcp/vmi/rules.py:118-119`). It also names a regulation in an audit that "cites no regulation of its own" (`thresholds.yaml:1-3`). The catalog actions for the same rules are neutral (`catalog/auditor.yaml:16`, `72`), so the record has two different actions for one finding.
- Evidence: `p13_edges.py`: AUD-SCOPE with VMI true and HMDA `Not Covered` gives the action "Align the VMI hmda_reportable flag with the HMDA coverage determination."
- Fix: specification: say that the recommended action and the root cause of a finding are the catalog `action` and a neutral sentence. Then `rules.py:163-164`, `189`, `200`: use the catalog wording.

### AUD-F12 Wording that says more than the evaluator compares
- Severity / dimension / confidence: S3 / D / confirmed.
- Policy text: the requirement texts of `specs/regimes/auditor.md` for AUD-AMOUNT, AUD-DATES, AUD-PRICING and AUD-DEMOGRAPHICS.
- Repository:
  - `catalog/auditor.yaml:31` "The loan amount must be the same in every case." The evaluator compares four cases (AUD-F02). `catalog/auditor.yaml:39` "across the cases": the evaluator compares three and four cases (AUD-F03).
  - `catalog/auditor.yaml:23` "The APR, APOR and rate-set evidence must be the same". The specification (line 92-93) compares the table date and the product of the APOR reference. `hpml_case.rate_set_date` is not compared. "Rate-set evidence" is not a term of the specification.
  - `rules.py:188` satisfied message "VMI's monitoring data and HMDA's LAR demographics are consistent." The check tests only that the register has a value for each item (`rules.py:63-68`). It does not compare values, the declined mark or the co-applicant.
  - `compliance_mcp/auditor/regime.yaml:5` `scope_note`: "explicit consistency checks across the regimes' inputs and results". It does not say that a check with fewer than two values does not run, or that the checks read 7 of the 18 cases. Code adds this note to each examiner narrative that code writes (`compliance_common/narrative.py:47`).
- Evidence: `p13_edges.py`: VMI `race: declined`, register `race: ["White"]`: `satisfied`, "VMI's monitoring data and HMDA's LAR demographics are consistent."
- Fix: after AUD-F02 to AUD-F05, make the catalog sentences equal to the specification sentences. Message of `rules.py:188`: "The HMDA register has each item that the VMI case records as provided or declined." `regime.yaml` `scope_note`: add that a check runs only when two or more cases give the value.

### AUD-F13 "Cross-regime finding" includes findings that are not a difference between regimes
- Severity / dimension / confidence: S3 / D / confirmed.
- Policy text: `specs/regimes/auditor.md:30-31` "A check that finds a difference is a cross-regime finding". `prompts/auditor.md:38` "'Cross-regime finding' means a difference that a check of the audit found between the results or the inputs of the agents." Against these, `specs/regimes/auditor.md:222-223` for AUD-AUTHORITY: "A `not_satisfied` outcome is one cross-regime finding."
- Repository: `rules.py:150-152` (AUD-AUTHORITY, `affected_agents` can be one agent), `rules.py:210-211` (AUD-SHARED-GAP), `rules.py:265-268` (classification).
- What is wrong: a problem in the record of one agent gives the classification `Cross-Regime Deficiency`. The narrator must use the term as the prompt defines it, and the definition does not fit.
- Evidence: `tests/test_auditor_evaluator.py:181-187` expects `affected_agents == [agent]` (one agent) for a cross-regime finding of AUD-AUTHORITY.
- Fix: specification Scope: define the term so that it includes the two rules ("a `not_satisfied` result of a rule of this audit"), or give AUD-AUTHORITY its own kind of finding. Then the prompt body (through `builders.build body`).

### AUD-F14 The specification does not hold parts of the conclusion that the code makes
- Severity / dimension / confidence: S3 / C / confirmed.
- Policy text: `specs/regimes/auditor.md:38-48` gives the determination status only for "No agent result". It does not name the remediation priorities, the root cause, the recommended action or `agent_outcomes`.
- Repository: `rules.py:275-276`: status `Determined` for each classification except Pass with a missing agent. `rules.py:256-262`: priorities by severity, then isolated findings. `prompts/auditor.md:31` promises "which findings share a root cause, and what to fix first".
- What is wrong: the specification leads, and these outputs have no specification. One case needs a decision: findings and a missing agent give the status `Determined`.
- Evidence: `p13_edges.py`: one cross-regime finding and one missing agent: `Cross-Regime Deficiency | status: Determined | result: Potential Issue | missing: ['added']`.
- Fix: specification Scope: add the determination status for each line of the conclusion (a missing agent with findings: the owner decides between Determined and Review Required), and the order of the remediation priorities. No code change if the owner keeps the behavior.

### AUD-F15 Rule messages: one sentence for both outcomes, a derived value, three names for the register
- Severity / dimension / confidence: S3 / D / confirmed.
- Policy text: `compliance_mcp/hmda/pack/sources/12-cfr-1003-4.xml` uses the term "loan/application register".
- Repository:
  - `rules.py:162` AUD-RATE-SPREAD and `rules.py:199` AUD-SCOPE: the message is the same sentence for `satisfied` and `not_satisfied`. It has no word that says if the values agree.
  - `rules.py:194-195` AUD-OCCUPANCY: the message shows `hmda_case=False`, a value that code derived, not the recorded `occupancy_type`.
  - Three names for one thing: "LAR" (`rules.py:164`, `188`), "HMDA loan/application register" (`rules.py:189`), "HMDA register" (`catalog/auditor.yaml:55-58`, specification).
  - `rules.py:100`: Python values in the message (`vmi_case=True`), and the internal case names (`hpml_case=...`).
- Evidence: `p13_edges.py`: `satisfied`: "HMDA reported rate spread 1.26; HPML computed APR minus APOR = 1.26; HMDA recomputed 1.260." `not_satisfied`: "Principal-residence status DIFFERS across cases: vmi_case=True, hmda_case=False." for `occupancy_type: second_residence`.
- Fix: `rules.py`: add "agrees" or "differs" to the two messages, show the recorded occupancy type, use "HMDA register" in each message. The examiner check requires the message words in the Condition (`compliance_common/templates/examiner.py:200-202` (`check_paragraph`)), so change the tests that quote a message.

### AUD-F16 Two findings with one rule ID, and a paragraph over the word limit
- Severity / dimension / confidence: S4 / D / confirmed.
- Repository: `specs/regimes/auditor.md:93` "Each item that both cases give has its own rule result" (AUD-PRICING up to four results, AUD-DATES two, AUD-SHARED-GAP one for each gap). `compliance_common/narrative.py:221-222`: more than one paragraph for one rule ID is a violation. `compliance_mcp/auditor/regime.yaml:6` `examiner_limit: 110`.
- What is wrong: when two findings have one rule ID, each paragraph that the model writes for them is refused and code writes them. The helper `outcomes()` of the tests keeps only the last result of a rule ID. The AUD-AUTHORITY message lists each rule ID, so its paragraph can be over the limit in the compact form.
- Evidence: `p11_paragraphs.py`. APR and APOR differ: two AUD-PRICING paragraphs; the model reply that returns both drafts unchanged gets `"AUD-PRICING": ["more than one paragraph was written for this finding"]`. Four agents with no authorities: AUD-AUTHORITY paragraph 129 words, compact, `over_limit True`; strict render: `LimitError AUD-AUTHORITY needs 129 words in the compact form; the auditor limit is 110`.
- Fix: the owner decides: one rule ID for each comparison (`AUD-PRICING-APR`, `AUD-DATES-CLOSING`, ...) in the specification, or a match by order in `check_paragraphs`. For AUD-AUTHORITY: the message gives the count of rule results and the first three IDs.

### AUD-F17 The rate spread comparison accepts a difference that the HMDA rule refuses
- Severity / dimension / confidence: S4 / C and E / confirmed.
- Repository: `specs/regimes/auditor.md:78` "Both values are rounded to three decimal places." `rules.py:161` uses `quantize` with the default rounding (half to even). `compliance_mcp/hmda/rules.py:190` compares with no rounding.
- Evidence: `p3_more.py` P3d. HPML spread 1.26. Reported 1.2605, 1.2595, 1.2604: `AUD-RATE-SPREAD satisfied`, `HMDA-RATE-SPREAD not_satisfied`. Reported 1.2615: both `not_satisfied`.
- Fix: specification: name the rounding rule. Add boundary tests (x.xxx5 up and down). No test has a value with more than three decimal places today.

### AUD-F18 Test gaps
- Severity / dimension / confidence: S4 / E / confirmed by reading and by `grep`.
- Repository, `tests/test_auditor_evaluator.py`:
  - Line 62: asserts the absence of an ID that does not exist (AUD-F09).
  - Lines 103-111: the mutation deletes `ecoa_case.application_complete_date` and sets `trid_case.application_received_date` back to its value. The assertion `all(len(...) >= 2 for c in shared)` is true when `shared` is empty.
  - Line 252-255: expects Pass with ATR and TRID consummation dates two years apart (AUD-F03).
  - No test asserts the classification `Cross-Regime Deficiency` (one finding), the severities Moderate and Low, or the order of the priorities.
  - No test for: AUD-DEMOGRAPHICS with a declined item; AUD-SCOPE with VMI true and HMDA `Not Covered`; AUD-SCOPE with `Potentially Covered` (no result); AUD-DATES with an HMDA action that is not originated; AUD-OCCUPANCY with `second_residence`; a check with one value (no result) for AUD-RATE-SPREAD, AUD-AMOUNT, AUD-OCCUPANCY.
  - No test holds `expected_agents` of the pack equal to the registry (`docs/regimes.md:37` makes it a manual step).
- Fix: one test step after the evaluator steps. Each item above is one small test.

### AUD-F19 AUD-AUTHORITY accepts an authority that the pack of the record does not have
- Severity / dimension / confidence: S4 / C / confirmed.
- Policy text: `specs/regimes/auditor.md:215-220` gives three conditions. None compares the authority IDs or cites of the record with the authority table of the pack.
- Repository: `rules.py:117-139`. The code reads the pack table (`rules.py:122`) but uses it only for the rule results.
- Evidence: `p8_authority.py` A1. ECOA record with one more authority `{"id": "invented:00000000", "cite": "12 CFR 1002.999(z)", "source_sha256": <a hash of the pack>}` and a narrative that says "See 12 CFR 1002.999(z).": `AUD-AUTHORITY satisfied`.
- Fix: the owner decides if the rule needs a fourth condition: "An authority of the record has an ID that the authority table of the pack does not have."

### AUD-F20 Two sentences of the standard prompt block are not true for the auditor
- Severity / dimension / confidence: S4 / D / confirmed. These lines are outside the regime body, so the fix is in the builder.
- Repository: `prompts/auditor.md:7` "Call it with the audit input found in the user message". `agents/runner.py:100-101`: the user message of the auditor has no audit input. `prompts/auditor.md:15` "each has a citation and a quote of the regulation or policy". The authorities of the audit record have no quote (`pack/authorities.yaml:9-12`; `p13_edges.py` prints them).
- Fix: `builders/` standard block for a regime with `NARRATE_CASE = False` and for authorities with no quote. The quote comes with the pack policy file of the issue "Policy text of the consistency checks".

### AUD-F21 Adapter: an agent that is not expected can fail with no report
- Severity / dimension / confidence: S4 / C / confirmed.
- Repository: `adapter.py:29-31` puts each bad result in `failed_agents`. `rules.py:229-231` uses `failed_agents` only for the reason text of an expected agent. `adapter.py:34` calls `.get` on `domain_determination` and fails when it is not an object.
- Evidence: `p13_edges.py`: `failed_agents in input: ['extra_role'] -> missing: [] Pass Compliant`.
- Fix: specification AUD-AGENTS: say if a failed agent that the pack does not list is a missing result. One line in `rules.py:227`.

## Known issues review

- AUD-DATES decision date | class 3 | The entry says "no other case gives a date that is defined as the same event". This is not true now: `ecoa_case.decision_date`, `fcra_case.decision_date` and `brr_case.decision_date` are all 2024-04-10 in the sample, and `cev_case.transaction_date` and `elig_case.transaction_date` have the schema text "Date of the credit decision" and the value 2024-05-01 in the sample. `p4_unchecked.py`: `fcra_case.decision_date=2024-03-20` gives Pass / Compliant. Add a decision date comparison of ECOA, FCRA and BRR; the CEV and ELIG field needs a decision (the sample uses the closing date there).
- Policy text of the consistency checks | class 3 | Ten rules cite "Institution audit policy" and the pinned source holds only the agent list. An examiner cannot read the policy. Put the made-up policy in a pack file (the checks, the shared-fact table of AUD-F02 to AUD-F06, the severities, the rounding, the conclusion), add it to the manifest, and quote it in each requirement. The mark stays S. The question "what is the real policy" stays open for the institution.
- Checks that do not run | class 3 | AUD-F01 shows Pass for a loan file with no case object: only AUD-AGENTS and AUD-AUTHORITY ran. Record each check that did not run, with the values it lacked, in `auditor_evaluation`, and let the narrative state the count. If Pass needs a minimum of checks is a question for the institution.
- AUD-SHARED-GAP field names | class 3 | `p6_sharedgap2.py`: `brr_case.decision_notice.date` and `fzd_case.determination.date` deleted gives the finding "The fact 'date' is missing in brr, fzd." with the action "Obtain 'date' once and supply it to every regime." and the classification `Multiple Cross-Regime Deficiencies`. `llim_case.transaction_kind` and `terr_case.transaction_kind` (two different enums) give the same kind of false finding. `p5_sharedgap.py`: of the missing-fact field names in the 18 catalogs, 35 last parts are in two or more regimes, and 22 of them are from different paths. Some of the 22 are one fact under two paths (`lien_position`, `loan_amount`). Others are different facts with one last part (`date`, `kind`, `method`, `provided`, `sent`, `written`, `form`, `given`). The entry also says "it cannot hide a finding", which AUD-F06 contradicts. Fix with AUD-F06.
- AUD-AUTHORITY examiner paragraphs | class 1 | `p8_authority.py` A2 confirms that the auditor does not read the paragraphs (the adapter does not pass `response_templates`). The runner checks them with the same citation function. A second check is a decision of the institution.

## Narrative facts

Messages (dimension D, count 1):
- The evaluator has 10 message templates for 11 rules. One template (`rules.py:100`) serves AUD-PRICING, AUD-AMOUNT, AUD-DATES, AUD-CASE-ID and AUD-OCCUPANCY.
- For a finding outcome (`not_satisfied`, `unable_to_determine`): 0 of 11 rules have a fixed sentence. Each message gives the values, the cases or the agents that the record showed.
- Two messages are fixed sentences, both for `satisfied`: AUD-DEMOGRAPHICS (`rules.py:188`) and AUD-AUTHORITY (`rules.py:149`). The AUD-AGENTS satisfied message has only the count.
- Two rules use one sentence for both outcomes with no outcome word: AUD-RATE-SPREAD, AUD-SCOPE (AUD-F15).
- So the Condition of an examiner paragraph does not repeat its Requirement in this regime. The weak points are: Python values and case names in the Condition (`hpml_case=425000`, `vmi_case=True`); two action texts for one finding (`recommended_action` of `rules.py` in the remediation priorities, catalog `action` in the examiner paragraph); and the model paragraphs that are always refused when two findings have one rule ID (AUD-F16).

Cite lists (count 2): each of the 11 catalog entries has one cite. AUD-AGENTS: "Auditor pack: expected agents". The other ten: "Institution audit policy". There is no longest list.

Requirement sentences (count 3): none explains at length. The longest are AUD-RATE-SPREAD (18 words), AUD-PRICING (16) and AUD-DEMOGRAPHICS (16).

The audit input (`adapter.py`), measured with `p9_size.py` and `p14_min.py`, compact JSON, narrative written by code:

| Part | Sample loan | Every-regime fixture |
| --- | --- | --- |
| Whole tool argument | 123,343 bytes (177,066 with indent 2) | 190,484 bytes (265,804 with indent 2) |
| `results.*.authorities` (id and cite; 519 and 679 entries) | 42,696 (34%) | 55,064 (28%) |
| `results.*.rules` (184 and 252 rule results) | 33,425 (27%) | 47,086 (24%) |
| `results.*.narrative` | 18,393 (14%) | 44,211 (23%) |
| `cases` (18 objects) | 16,504 (13%) | 26,434 (13%) |
| `results.*.source_hashes` | 4,239 | 5,445 |
| `missing_facts`, `validation_reasons` | 2,750 | 6,877 |
| `decision_id`, `agent_version` | 1,314 | 1,314 |

What no rule of the auditor reads:
- `results.*.decision_id` and `results.*.agent_version` (`adapter.py:36-37`). No rule and no output uses them.
- `failed_agents`. It changes only the reason text of a missing fact (`rules.py:231`). A failed agent that is not expected is not reported (AUD-F21).
- The top-level `case_id`. It goes on the record and is not compared (AUD-F08).
- Of `cases`: about 1,450 bytes are values that a rule reads. About 15,000 bytes (sample) and 25,000 bytes (fixture) are not read by any rule. Eleven case objects are passed whole and a rule reads only their `case_id`: `ybs_case`, `atr_case`, `respa_case`, `mla_case`, `fcra_case`, `esign_case`, `brr_case`, `elig_case`, `terr_case`, `cev_case`, `llim_case` (10,255 bytes in the sample, 20,204 in the fixture). In the seven cases that a rule reads, most fields are not read: all of `hmda_case.lar` except `applicant`, `age` and `occupancy_type`; `lar_context`; the five other fields of `apor_reference`; `trid_case.loan_estimate`, `closing_disclosure` and `charges`. Code that is not a rule reads seven top-level date fields of each case for the evaluation date (AUD-F07).
- `results.*.rules` with a good outcome (30,487 of 33,425 bytes in the sample): the conclusion and the isolated findings do not read them. Only AUD-AUTHORITY reads them (rule ID and basis for the first condition, message to remove code wording from the narrative).
- `results.*.classification` of the 17 agents that are not HMDA: no rule reads it. It is copied to `agent_outcomes` and to the isolated findings.
- `results.*.evaluation`: two values for all agents (`hpml.spread`, `hmda.rate_spread_computed`). The second is only in the message.

One rule uses 79% of the input. The parts that only AUD-AUTHORITY reads (authorities, source hashes, narrative, validation reasons, all rule messages, missing-fact reasons) are 98,382 bytes of 123,343 (sample) and 152,240 of 190,484 (fixture). The other ten rules and the conclusion read 3,281 bytes (sample) and 15,929 bytes (fixture) of the results, and about 1,450 bytes of the cases. The third condition of AUD-AUTHORITY repeats the citation check that the runner already made on the same narrative with the same function (`agents/runner.py:129`, `compliance_common/narrative.py:133`). The adapter drops the 20 top-level sections of the loan file that are not case objects.

## Proposed plan steps

Order: specification, then evaluator and tests, then catalog, then prompt. Each specification step increases the revision once per pull request, adds the issue entries, and ends with `python3 scripts/check_regime_spec.py --export auditor`, `check_regime_spec.py auditor` and `PYTHONPATH=tests python3 scripts/trace_spec.py auditor`.

1. Specification: a domain result that is not clean is a finding (AUD-F01, AUD-F14). Files: `specs/regimes/auditor.md` (Scope), `specs/regimes/issues/auditor.md`. Check: `check_regime_spec.py auditor`.
2. Pack: the audit policy file and the shared-fact table (issue "Policy text of the consistency checks"; base of AUD-F02 to AUD-F06). Files: new `compliance_mcp/auditor/pack/audit-policy.yaml`, `pack/manifest.yaml`, `builders/sources.yaml`, `specs/regimes/auditor.md` (authorities with quotes). Check: `check_regime_spec.py auditor`; `tests.test_auditor_evaluator` contract test of the pack hashes.
3. Specification: AUD-AMOUNT, AUD-DATES (application, closing, decision) and AUD-PRICING name each field; one term for each event (AUD-F02, AUD-F03, AUD-F04 pricing part, AUD-F10; issue "AUD-DATES decision date"). Files: specification, issue file. Check: `check_regime_spec.py auditor`.
4. Specification: new requirements for the HPML flag and the coverage facts, or out-of-scope lines (AUD-F04 flag part, AUD-F05). Files: specification, issue file. Check: `check_regime_spec.py auditor`.
5. Specification: AUD-SHARED-GAP by the shared-fact table; AUD-CASE-ID with the loan file ID; the evaluation date; the explained rule IDs; the term "cross-regime finding"; the rounding rule; the rule IDs of results that share an ID (AUD-F06, AUD-F07, AUD-F08, AUD-F09, AUD-F13, AUD-F16, AUD-F17; issue "AUD-SHARED-GAP field names"). Files: specification, issue file. Check: `check_regime_spec.py auditor`.
6. Evaluator: the not-clean result (AUD-F01). Files: `compliance_mcp/auditor/rules.py`, `pack/input.schema.json`, `pack/manifest.yaml` (version), `tests/test_auditor_evaluator.py`. Check: new tests `test_an_absent_case_object_is_not_a_pass`, `test_a_loan_file_with_no_case_object_is_not_a_pass`.
7. Evaluator: the amount, date and pricing comparisons from the table (AUD-F02, AUD-F03, AUD-F04). Files: `rules.py`, `tests/test_auditor_evaluator.py` (also line 252), `tests/fixtures/loan_every_regime_fails.json` only if a test needs it. Check: one test for each new field, for example `test_the_atr_loan_amount_is_compared`.
8. Evaluator: the HPML flag and the coverage-fact rules (AUD-F04, AUD-F05). Files: `rules.py`, tests. Check: one test for each outcome of each new rule; `trace_spec.py auditor`.
9. Evaluator: AUD-SHARED-GAP (AUD-F06 and the issue). Files: `rules.py`, tests. Check: `test_the_apor_gap_of_hpml_and_hmda_is_one_shared_gap`, `test_two_different_dates_are_not_a_shared_gap`; replace the test of lines 103-111.
10. Evaluator and adapter: evaluation date, loan file case ID, failed agent that is not expected (AUD-F07, AUD-F08, AUD-F21). Files: `adapter.py`, `rules.py`, `pack/input.schema.json`, tests. Check: `test_a_bad_date_in_a_case_does_not_stop_the_audit`, `test_the_loan_file_case_id_is_compared`.
11. Evaluator: the explained results (AUD-F09). Files: `rules.py:40`, `tests/test_auditor_evaluator.py:59-63`, `tests/test_response_catalog.py:26-27`. Check: the changed test asserts that `HMDA-LAR-12` and `HMDA-LAR-10` are absent from the isolated summary of the sample.
12. Evaluator: the record of checks that did not run (issue "Checks that do not run"). Files: `rules.py`, `pack/decision-record.schema.json`, `adapter.py` (`extras`), tests. Check: `test_a_check_with_one_value_is_recorded_as_not_run`.
13. Evaluator wording: messages, actions and root causes (AUD-F11, AUD-F15, AUD-F16 message of AUD-AUTHORITY, AUD-F12 message). Files: `rules.py`, tests that quote a message. Check: `tests.test_auditor_evaluator`, `tests.test_response_catalog`.
14. Tests: the gaps of AUD-F17 and AUD-F18. Files: `tests/test_auditor_evaluator.py`. Check: the new tests pass; `trace_spec.py auditor`.
15. Catalog and scope note: sentences equal to the specification; entries for the new rules (AUD-F10, AUD-F12). Files: `compliance_common/templates/catalog/auditor.yaml`, `compliance_mcp/auditor/regime.yaml`. Check: `trace_spec.py auditor`, `tests.test_response_catalog`.
16. Prompt: the terminology of the body (AUD-F13) and the two standard sentences (AUD-F20). Files: the body file, `prompts/auditor.md` through `python3 -m builders.build body --domain auditor --file <body file>`, `builders/` for the standard block. Check: `python3 -m builders.build verify-prompts`.
17. Owner decisions before steps 3 to 5 (no file): which dates are one event (AUD-F10); the determination status with findings and a missing agent (AUD-F14); a fourth condition of AUD-AUTHORITY (AUD-F19); one rule ID for each comparison (AUD-F16).
