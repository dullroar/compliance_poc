---
gist: "Read me when: you work on a finding of the regulation audit of the regime `mla` (2026-12-11), or you review what the audit found."
---

> Audit record of 2026-12-11, model Claude Fable 5.2 at high effort, read-only. It is the reading of a model, not a legal review. `<audit work folder>` is the work folder of the auditor: the probe scripts and the fetched regulation text are not kept in the repository. Each probe input and output that a finding needs is in the finding. The brief of the audit is [audit-brief.md](../audit-brief.md).

# Audit: mla (Military Lending Act (32 CFR 232)), specification revision 4
Auditor: Claude Fable 5.2, effort high, 2026-12-11. Method: brief of 2026-12-11.

Paths are relative to `<repository root>`. "Pinned" means a file in `compliance_mcp/mla/pack/sources/`.
Probe scripts and their fetched inputs are in `<audit work folder>/probe/mla/` (`probe1.py`, `probe2.py`, `probe3.py`, `fetched/`).
Probe cases start from `good_case()` of `tests/test_mla_evaluator.py` (a covered borrower on active duty, closed-end, MAPR 18.5, application 2026-11-01, obligation 2026-11-10) unless the text says otherwise.

## Verdict

NEEDS WORK. 5 findings S1, 2 findings S2, 8 findings S3, 6 findings S4. 5 of the 16 deferred issues are in class 3.

The three that matter most:

1. MLA-F01. A status check with the result `inconclusive` counts as a conclusive "not covered" determination. A borrower who is recorded on active duty gets `Not Covered`, `Not Applicable`, `Determined`, with no missing fact. This is a code defect. The specification is right.
2. MLA-F02 and MLA-F06. The interpretive rules of the Department of Defense (81 FR 58840, 82 FR 58739, 85 FR 11842) are not pinned. Three rules give results that those interpretations contradict: account access (a `Non-Compliant` result for a security interest that the Department says is not prohibited), the time of the safe harbor check (a check during the processing of the application is treated as late), and purchase credit with cash out (the Department says it is consumer credit; the evaluator says `unable_to_determine`).
3. MLA-F08. Each of the 22 rule messages is one fixed sentence that states the compliant condition. The examiner paragraph of a loan with a MAPR of 48 reads "Condition: The MAPR is not greater than 36 percent".

## Checks run

- `.venv/bin/python scripts/check_regime_spec.py mla`: `ok mla: 22 requirements`, exit 0.
- `.venv/bin/python scripts/check_regime_spec.py --current mla`: ok, exit 0. `authorities.yaml` is equal to a new export.
- `.venv/bin/python scripts/trace_spec.py mla` (as the brief gives it): exit 1, 73 FAIL lines. Cause: `ModuleNotFoundError: No module named 'evaluator_contract'`. The command needs `PYTHONPATH=tests`. This is a fault of the command in the brief, not of the regime.
- `PYTHONPATH=tests .venv/bin/python scripts/trace_spec.py mla`: `ok mla: 22 requirements traced (stage code)`, exit 0.
- `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_mla_evaluator`: 33 tests, OK.
- Probes: 3 scripts, about 45 cases. Each result that a finding uses is quoted in the finding.
- Fetches: eCFR versions list of 32 CFR part 232 (ok); govinfo 81 FR 58840 (FR Doc. 2016-20486), 82 FR 58739 (FR Doc. 2017-26974), 85 FR 11842 (FR Doc. 2020-04041) (ok, text read); uscode.house.gov for 10 U.S.C. 987 (HTTP 404, not repeated).
- Currency of the pins: the eCFR versions list shows 13 sections (232.1 to 232.13), `latest_amendment_date` 2016-12-05, and one later issue date (2023-04-04) that is marked not substantive. The pins of 2026-12-07 are current. The statute pin is the 2024 edition: not verified against current text. From knowledge, Pub. L. 114-328 (2016) is the last amendment of section 987.
- Numbers adjusted each year: the pinned text has none that a rule uses (36 percent, four installments, 30 days and 60 days are fixed). The Regulation Z exemption threshold of 12 CFR 1026.3(b) changes each year and bears on `regulation_z_exempt_or_not_subject`, but the case records that result (issue "Regulation Z meanings and exemptions are not pinned").
- No file of the repository was changed.

## Coverage table

| Paragraph of the pinned text | Requirement, issue heading, out of scope or GAP |
| --- | --- |
| 232.1 | No duty for one loan file. |
| 232.2(a)(1), first and second sentence | MLA-COVERAGE-BORROWER |
| 232.2(a)(1), third sentence; 232.3(g)(4) | Issue "MLA-COVERAGE-BORROWER: paragraph reference in 232.3(g)(4)" (after origination) |
| 232.2(b); 232.3(b), (d), (n), (q), (s) | Issue "Regulation Z meanings and exemptions are not pinned" |
| 232.3(e), (f)(1) | MLA-COVERAGE-PURPOSE |
| 232.3(f)(2)(i) to (iv), (k) first sentence | MLA-COVERAGE-EXCEPTION |
| 232.3(k) second sentence (condominium unit, cooperative unit, mobile home, manufactured home) | Not quoted and not in the schema text. Note MLA-F21. |
| 232.3(f)(2)(v), (g)(1) to (3) | MLA-COVERAGE-BORROWER; issue "MLA-COVERAGE-BORROWER: dependent" |
| 232.3(h), (a), (i) | Issue "MLA-COVERAGE: creditor" |
| 232.3(l), (m), (o), (t) | The case records the result (`lender_is_federal_credit_union_or_insured_depository`, `short_term_small_amount_loan`). No issue entry for (t). Note MLA-F21. |
| 232.3(p); 232.4(c)(2)(i), (ii)(A) | Out of scope "The calculation of the MAPR"; issue "MAPR calculation and bona fide fee tests" |
| 232.4(a) | MLA-CHARGES-AGREED (see MLA-F11) |
| 232.4(b) | MLA-RATE-CAP (see MLA-F05) |
| 232.4(c)(1)(i) to (iv), (d)(1), (d)(2) | MLA-MAPR-CHARGES |
| 232.4(c)(2)(ii)(B) | Issue "Open-end fee in a billing cycle with no balance" |
| 232.4(d)(3), (d)(4) | Issue "MAPR calculation and bona fide fee tests" |
| 232.4(d)(5) | No duty (rule of construction). |
| 232.5(a) | Issue "MLA-STATUS-SAFE-HARBOR: own method" |
| 232.5(b)(1), (b)(2)(i)(A), (b)(2)(ii), (b)(3) | MLA-STATUS-SAFE-HARBOR, MLA-COVERAGE-BORROWER (see MLA-F01, MLA-F06) |
| 232.5(b)(2)(i)(B) | MLA-STATUS-NO-LOOKBACK |
| 232.6(a) lead-in | MLA-DISCLOSURE-TIMING. GAP for the time of the oral information: MLA-F07. |
| 232.6(a)(1), (b)(2), (c)(1), (c)(3) | MLA-DISCLOSURE-MAPR-STATEMENT |
| 232.6(a)(2) | Issue "Regulation Z disclosures under 232.6(a)(2)" (class 3, see the review) |
| 232.6(a)(3) | MLA-DISCLOSURE-PAYMENT-OBLIGATION |
| 232.6(b)(1), (e) | Issue "New disclosures on a refinance or renewal" |
| 232.6(c)(2) | No duty (permission). |
| 232.6(d)(1) | MLA-DISCLOSURE-WRITTEN |
| 232.6(d)(2)(i), (ii) | MLA-DISCLOSURE-ORAL |
| 232.6(d)(2)(iii) | MLA-DISCLOSURE-TOLL-FREE-NUMBER (see MLA-F14) |
| 232.7 | Issue "Preemption and State law" |
| 232.8(a) | MLA-PROHIBIT-ROLLOVER |
| 232.8(b) | MLA-PROHIBIT-WAIVER |
| 232.8(c) | MLA-PROHIBIT-ARBITRATION, MLA-PROHIBIT-NOTICE-PROVISIONS |
| 232.8(d) | MLA-PROHIBIT-NOTICE-PROVISIONS |
| 232.8(e) | MLA-PROHIBIT-ACCOUNT-ACCESS (see MLA-F02) |
| 232.8(f) | MLA-PROHIBIT-VEHICLE-TITLE |
| 232.8(g) | MLA-PROHIBIT-ALLOTMENT |
| 232.8(h) | MLA-PROHIBIT-PREPAYMENT |
| 10 U.S.C. 987(a), (i)(3) | MLA-CHARGES-AGREED uses 232.4(a) only. The statute is not cited. MLA-F11. |
| 10 U.S.C. 987(b) | MLA-RATE-CAP |
| 10 U.S.C. 987(c) | MLA-DISCLOSURE-ORAL cites (c)(1). The words "before the issuance of the credit" are not tested for the oral information. MLA-F07. |
| 10 U.S.C. 987(d) | Issue "Preemption and State law" |
| 10 U.S.C. 987(e)(1), (e)(5) | Issues "MLA-PROHIBIT-ROLLOVER: the statute has no limit to payday-type lenders", "MLA-PROHIBIT-ACCOUNT-ACCESS: exceptions that the statute does not have" |
| 10 U.S.C. 987(e)(7) "a penalty or fee" | MLA-PROHIBIT-PREPAYMENT follows 232.8(h) "penalty fee". The difference is not recorded. Note MLA-F21. |
| 10 U.S.C. 987(f), (g) | Issue "Penalties and remedies"; out of scope "The Servicemembers Civil Relief Act" |
| Not pinned: 32 CFR 232.9 to 232.13 (existence verified in the eCFR versions list) | No out-of-scope line. Note MLA-F21. |
| Not pinned: interpretive rules of the Department (81 FR 58840, 82 FR 58739, 85 FR 11842) | Issue "Interpretations of the Department of Defense" (class 3) |

## Findings

### MLA-F01 An inconclusive status check counts as a conclusive "not covered" determination

- Severity / dimension / confidence: S1 / C / confirmed.
- Regulation: 32 CFR 232.3(g)(1), `32-cfr-232-3.xml`: "Covered borrower means a consumer who, at the time the consumer becomes obligated on a consumer credit transaction ... is a covered member ... or a dependent ... of a covered member." 32 CFR 232.3(f)(2)(v): "for which a creditor determines that a consumer is not a covered borrower by using a method and by complying with the recordkeeping requirement set forth in § 232.5(b)." An inconclusive result is not a determination that the consumer is not a covered borrower.
- Repository: `compliance_mcp/mla/rules.py:252-254`. `specs/regimes/mla.md:121-123` and `:161` are correct: `does_not_apply` needs "the result not covered", and the lender "does not rely on one when the result of the check is covered or inconclusive".
- What is wrong: `_borrower_status` calls `_determination` for each result that is recorded. `_determination` looks only at the method, the time and the record. So a safe harbor check in time with the result `inconclusive` is "conclusive", and line 254 gives `does_not_apply` for each result that is not `covered`. The recorded status of the borrower is not read.
- Evidence (probe1.py P1, P1b, P1c):
  - P1: `good_case()` with `status_check.result = "inconclusive"` (active duty true, order not short). Output: `MLA-COVERAGE-BORROWER: does_not_apply`, `MLA-STATUS-SAFE-HARBOR: does_not_apply`, classification `Not Covered`, result `Not Applicable`, status `Determined`, 5 rules, no missing fact.
  - P1b: one borrower with no recorded status facts and `status_check {method: dod_database, result: inconclusive, date: 2026-11-01, record_kept: true}`. Same output.
  - P1c: borrower recorded as a dependent, result `inconclusive`. Same output.
- Fix: no specification change. Code: in `_borrower_status`, a determination is conclusive only when `result` is `covered` or `not_covered`. An `inconclusive` result goes to the recorded facts (then `applies`, `does_not_apply` or `unable_to_determine` as the specification says). Tests in `tests/test_mla_evaluator.py` `test_borrower`: P1 expects `applies`; P1b expects `unable_to_determine`; P1c expects `applies`. The row at line 161 keeps its answer (`does_not_apply`, from the recorded order of 30 days or fewer).

### MLA-F02 MLA-PROHIBIT-ACCOUNT-ACCESS fails uses that the Department says 232.8(e) does not prohibit

- Severity / dimension / confidence: S1 / B / likely. The literal pinned text agrees with the evaluator. The contradiction is with the interpretive rule, which is fetched and read but not pinned.
- Regulation: 32 CFR 232.8(e), `32-cfr-232-8.xml`: "The creditor uses a check or other method of access to a deposit, savings, or other financial account maintained by the covered borrower, except that ... the creditor may: ... (3) ... take a security interest in funds deposited after the extension of credit in an account established in connection with the consumer credit transaction."
  Interpretive rule, 82 FR 58739, 58740 (2017-12-14), Q&A 17 (fetched from govinfo): "No. The prohibition in Sec. 232.8(e) does not prohibit covered borrowers from granting a security interest to a creditor in the covered borrower's checking, savings, or other financial account, provided that it is not otherwise prohibited by other applicable law and the creditor complies with all other provisions of the MLA regulation, including the limitation on the MAPR to 36 percent." Q&A 18: "the fact that Sec. 232.8(e)(3) specifies a particular time when a creditor may take a security interest in funds deposited in an account does not change the general effect of the prohibition in Sec. 232.8(e)."
  Interpretive rule, 81 FR 58840, 58844 (2016-08-26), Q&A 16 (fetched): "In no case does paragraph (e) prevent covered borrowers from tendering a check or authorizing access to a deposit, savings, or other financial account to repay a creditor. Section 232.8(e) also does not prohibit a covered borrower from authorizing automatically recurring payments ... In contrast, Sec. 232.8(e) prohibits a creditor from using the borrower's account information to create a remotely created check or remotely created payment order ... Similarly, a creditor may not use a post-dated check provided at or around the time credit is extended".
- Repository: `specs/regimes/mla.md:500-501`; `compliance_mcp/mla/rules.py:586-594`; `compliance_mcp/mla/pack/input.schema.json:137` (enum of `account_access.type`); `tests/test_mla_evaluator.py:373` and `:375`.
- What is wrong: (1) a security interest in an account that was not established for the credit, or in funds that were deposited before the credit, is `not_satisfied`. The Department says the paragraph does not prohibit a security interest that the borrower grants. (2) The type `check_or_other` is always `not_satisfied`. The schema has no value for a payment that the borrower authorizes (a check that the borrower tenders, an automatic payment that the borrower chooses). The Department says these are not prohibited. The prohibited uses are a remotely created check or payment order and a post-dated check taken at the time of the credit.
- Evidence (probe1.py P14): `account_access = [{type: security_interest_in_deposits, funds_deposited_after_credit: true, account_established_for_credit: false, other_law_prohibits: false}]`, MAPR 18.5. Output: `MLA-PROHIBIT-ACCOUNT-ACCESS: not_satisfied`, result `Non-Compliant`. The test at line 375 expects this answer.
- Fix: first pin the three interpretive rules (see the review of "Interpretations of the Department of Defense"). Specification: change MLA-PROHIBIT-ACCOUNT-ACCESS. `not_satisfied` only for a remotely created check or payment order, a post-dated check taken at or near the time of the credit, or a permitted use with a MAPR greater than the limit. A security interest that the borrower grants and a payment that the borrower authorizes are `satisfied` when the case records that other law does not prohibit them and the MAPR is within the limit. Add the quotes of Q&A 16, 17 and 18 as authorities. Counsel must confirm the weight of an interpretive rule against the words of 232.8(e)(3). Then: `input.schema.json` (new enum values, for example `remotely_created_check`, `post_dated_check`, `borrower_authorized_payment`, `security_interest_granted`), `rules.py` `_account_access`, the test rows at lines 373 and 375, the catalog entry, `sample` fixture `tests/fixtures/regimes/mla.json` (`check_or_other`).

### MLA-F03 The compliance result is `Non-Compliant` when the coverage is not determined

- Severity / dimension / confidence: S1 / C / confirmed for the behaviour, likely for the reading.
- Regulation: 32 CFR 232.2(a)(1), `32-cfr-232-2.xml`: "This part applies to consumer credit extended by a creditor to a covered borrower ... Nothing in this part applies to a credit transaction or account relating to a consumer who is not a covered borrower at the time he or she becomes obligated".
- Repository: `compliance_mcp/mla/rules.py:666-676`. `specs/regimes/mla.md:33-43` gives the order of the rules but does not give the mapping from outcomes to the compliance result (only the lookback case at line 43).
- What is wrong: `_compliance_result` returns `Non-Compliant` for each `not_satisfied`, before it reads the classification. When the status of the borrower or the purpose of the credit is not recorded, a cost or term rule that fails gives `Non-Compliant`. The record then says classification `Unable To Determine` and result `Non-Compliant` together. If the borrower is not covered, the regulation permits the term. The evaluator cannot make that conclusion. The same order is in other evaluators (for example `compliance_mcp/fcra/rules.py:698-709`), so the owner must decide this for the suite. For this regime the effect is larger, because the whole part applies only to a covered borrower.
- Evidence (probe3.py G1, G2):
  - G1: `borrowers = [{"id": "b1"}]`, `mapr = 48`. Output: `MLA-COVERAGE-BORROWER: unable_to_determine`, `MLA-RATE-CAP: not_satisfied`, classification `Unable To Determine`, result `Non-Compliant`, status `Unable To Determine`.
  - G2: `primary_purpose` removed, `mapr = 48`. Same classification, result and status.
- Fix: specification first. Add a section "Results" to `specs/regimes/mla.md` that states the mapping. Proposed: with the classification `Unable To Determine`, a `not_satisfied` cost, information or term rule gives the result `Potential Issue` (or `Unable To Determine`), not `Non-Compliant`. Keep `Non-Compliant` for a covered loan and for MLA-STATUS-NO-LOOKBACK as line 43 says. Then `rules.py` `_compliance_result`, and new tests for G1 and G2. If the owner keeps the shared convention, record it in the specification as a more restrictive reading.

### MLA-F04 `Not Applicable` and `Determined` when the lookback rule is `unable_to_determine` for a borrower who is not covered

- Severity / dimension / confidence: S1 / C / confirmed for the behaviour. The severity holds under the reading that the specification already applies (line 43). Under the other reading of 232.2(a)(1) the result is right and line 43 is wrong.
- Regulation: 32 CFR 232.5(b)(2)(i)(B), `32-cfr-232-5.xml`: "At any time after a consumer has entered into a transaction or established an account involving an extension of credit, a creditor (including an assignee) may not, directly or indirectly, obtain any information from any database maintained by the Department to ascertain whether a consumer had been a covered borrower as of the date of that transaction".
- Repository: `specs/regimes/mla.md:43`; `compliance_mcp/mla/rules.py:666-676` and `:694-699`.
- What is wrong: the specification says that the ban binds also for a borrower who is not covered, and that a recorded lookback is `Non-Compliant`. But when the rule cannot be decided for such a borrower, the result is `Not Applicable` and the status is `Determined`. A duty that the specification holds open is reported as not applicable. The specification does not say what the result is in this case.
- Evidence (probe1.py P2, P2b):
  - P2: `civilian()` with `database_queries` removed. Output: `MLA-COVERAGE-BORROWER: does_not_apply`, `MLA-STATUS-NO-LOOKBACK: unable_to_determine`, classification `Not Covered`, result `Not Applicable`, status `Determined`, missing fact `database_queries`.
  - P2b: `civilian()` with `database_queries = [{"query_date": "2026-11-20"}]` (a query 10 days after the obligation, no status date). Same result and status.
- Fix: specification: in the "Results" section of MLA-F03, state that a status rule with `unable_to_determine` gives `Potential Issue` and a status that is not `Determined`, also when the classification is `Not Covered`. Then `rules.py` `_compliance_result` and the status code at lines 694-699, and tests for P2 and P2b. Counsel must still decide the question of the issue "MLA-STATUS-NO-LOOKBACK: a failure on a loan that the regime does not cover".

### MLA-F05 MLA-RATE-CAP passes a closed-end loan with no closed-end MAPR; the open-end reading is not consistent

- Severity / dimension / confidence: S1 / C / confirmed (the closed-end case is a schema-valid input that is not usual). The open-end part alone is S3.
- Regulation: 32 CFR 232.4(b), `32-cfr-232-4.xml`: "A creditor may not impose an MAPR greater than 36 percent in connection with an extension of consumer credit that is closed-end credit or in any billing cycle for open-end credit."
- Repository: `specs/regimes/mla.md:51` (out of scope: "Billing cycles of open-end credit after the loan closes"), `:211` ("For open-end credit it reads the MAPR of each billing cycle that the case records"), `:215` ("the type decides which values are necessary"); `compliance_mcp/mla/rules.py:339-358`.
- What is wrong: `_maprs` puts `mapr` and `billing_cycle_maprs` in one list. `_rate_cap` needs `credit_type` only to be present. It never uses the type to decide which value is necessary. So (1) a closed-end loan with no `mapr` and one stray billing cycle value is `satisfied`; (2) an open-end account with `mapr` only, or with an empty list of cycles, is `satisfied`. The specification has three statements that do not agree: billing cycles are out of scope, the rule reads them, and the type decides the necessary values.
- Evidence (probe1.py P4, P4b, P4c):
  - P4b: `credit_type = closed_end`, `mapr` removed, `billing_cycle_maprs = [20]`. Output: `MLA-RATE-CAP: satisfied`, result `Compliant`.
  - P4: `credit_type = open_end`, `mapr = 18.5`, no cycles. Output: `satisfied`, `Compliant`.
  - P4c: `credit_type = open_end`, `billing_cycle_maprs = []`. Output: `satisfied`, `Compliant`.
- Fix: specification: decide what the rule tests for open-end credit at origination and write it in MLA-RATE-CAP. Proposed: closed-end credit needs `mapr`; open-end credit at origination needs the MAPR at the opening of the account (`mapr`), and each recorded billing cycle is also tested; a missing necessary value is `unable_to_determine`. Remove or correct the out-of-scope line 51. Then `rules.py` `_rate_cap` (use `credit_type`), and tests for P4, P4b and P4c.

### MLA-F06 A status check during the processing of the application is treated as late

- Severity / dimension / confidence: S2 / B / likely (interpretive rule fetched and read, not pinned).
- Regulation: 32 CFR 232.5(b)(3), `32-cfr-232-5.xml`: "solely at the time— (i) A consumer initiates the transaction or 30 days prior to that time; (ii) A consumer applies to establish the account or 30 days prior to that time".
  Interpretive rule, 82 FR 58739, 58741, Q&A 20 (fetched): "the timing provisions in Sec. 232.5(b)(3)(i) and (ii) permit a creditor to qualify for the safe harbor when it conducts a qualified covered borrower check simultaneously with the initiation of the transaction or submission of an application by the consumer or during the course of the creditor's processing of that application for consumer credit."
- Repository: `specs/regimes/mla.md:157`; `compliance_mcp/mla/rules.py:201-203`; `tests/test_mla_evaluator.py:207`.
- What is wrong: the code accepts a check only from 30 days before the application date to the application date. A check one day after the application and before the obligation is out of time. The specification does not record this as a more restrictive reading. For a file that holds only the database result (the usual file), the effect is that the coverage is `unable_to_determine` and the 17 cost and term rules run for a borrower whom the database reported as not covered.
- Evidence (probe1.py P12, P12b; probe3.py G9):
  - P12: one borrower with no recorded status facts, `status_check {method: dod_database, result: not_covered, date: 2026-11-05, record_kept: true}`, application 2026-11-01, obligation 2026-11-10. Output: `MLA-STATUS-SAFE-HARBOR: review_required`, `MLA-COVERAGE-BORROWER: unable_to_determine`, classification `Unable To Determine`, 22 rules.
  - P12b: the same with the check on 2026-11-01. Output: `satisfied`, `does_not_apply`, `Not Covered`, 5 rules.
  - G9: `civilian({"date": "2026-11-02"})`. Output: `MLA-STATUS-SAFE-HARBOR: review_required`. The test at line 207 expects this.
- Fix: after the pin of 82 FR 58739. Specification: MLA-STATUS-SAFE-HARBOR accepts a check from 30 days before the initiation or application up to the obligation date, with the quote of Q&A 20 as an authority; or it keeps the present limit and records it as a more restrictive reading. Then `rules.py` `_conclusive_timing` (the upper limit becomes the obligation date; a check after the obligation is out of time), the test row at line 207, and new rows for a check on the obligation date and one day after it.

### MLA-F07 No requirement tests when the oral information was given

- Severity / dimension / confidence: S2 / A / likely.
- Regulation: 32 CFR 232.6(a), `32-cfr-232-6.xml`: "a creditor shall provide to the covered borrower the following information before or at the time the borrower becomes obligated". 232.6(d)(2)(i): "The creditor also shall orally provide the information required by paragraphs (a)(1) and (3) of this section." 10 U.S.C. 987(c)(1), `10-usc-987.htm`: "a creditor shall provide to the member or dependent the following information orally and in writing before the issuance of the credit". The specification quotes this sentence of the statute at `specs/regimes/mla.md:384-386`.
- Repository: `specs/regimes/mla.md:330-336` (MLA-DISCLOSURE-TIMING reads only the two written items) and `:366-372`; `compliance_mcp/mla/pack/input.schema.json:96-105` (`disclosures.oral` has no date); `compliance_mcp/mla/rules.py:490-498`.
- What is wrong: the scope says that the evaluator decides if the covered borrower got the information "in time and in the required manner". The oral information in person has no date in the schema. An oral statement after the obligation gives `satisfied`. The issue file and the out-of-scope list have no line for this.
- Evidence (probe3.py G6): `disclosures.oral = {in_person: true, toll_free_number_provided: false}`. Output: `MLA-DISCLOSURE-ORAL: satisfied`, `MLA-DISCLOSURE-TIMING: satisfied`, result `Compliant`. No field can say when the oral information was given.
- Fix: specification: extend MLA-DISCLOSURE-TIMING (or MLA-DISCLOSURE-ORAL) to the oral information given in person: date, and time or "given at the obligation", with the same outcomes as the written items. For the toll-free number, the number is in time when the document that shows it was given in time (81 FR 58840 Q&A 13 says that the information must be available from the time the creditor provides the number; not pinned). Then `input.schema.json` (`disclosures.oral.date`, `time`, `given_at_obligation`), `rules.py`, catalog field entries, tests.

### MLA-F08 Each rule message states the compliant condition, also when the rule fails

- Severity / dimension / confidence: S3 / D / confirmed.
- Regulation: for the example, 32 CFR 232.4(b): "A creditor may not impose an MAPR greater than 36 percent".
- Repository: the 22 `message` strings of `compliance_mcp/mla/rules.py` (lines 132, 164, 272, 287, 315, 352, 376, 416, 443, 448, 453, 477, 492, 503, 527, 548, 553, 565, 573, 613, 630, 638); used as the "Condition" by `compliance_common/templates/examiner.py:71-72`.
- What is wrong: each rule has one message for all outcomes, and the message is written as a fact of compliance. In a finding, the "Condition" then states the opposite of what the record shows, gives no figure, and repeats the "Requirement". An examiner reads a statement that the evaluator did not make.
- Evidence (probe2.py, the fixture case `fails` of `tests/fixtures/regimes/mla.json`, MAPR 48.0): "Requirement: MLA-RATE-CAP, 32 CFR 232.4(b); 10 U.S.C. 987(b): The MAPR may not be greater than 36 percent, closed-end or in any open-end billing cycle. Condition: The MAPR is not greater than 36 percent (32 CFR 232.4(b); 10 U.S.C. 987(b)). Basis: Not satisfied: the facts break the rule. Effect: classification Covered, result Non-Compliant." Also: "Condition: The lender uses access to an account of the borrower only as 32 CFR 232.8(e) permits." for a `not_satisfied` account access rule, and "Condition: The MAPR counts each charge that it must count" for an excluded credit insurance premium. The messages of the good case and of the failing case are equal for 22 of 22 rules.
- Fix: `rules.py`: one message for each outcome, with the facts of the record (for example: "The recorded MAPR of 48.0 percent is greater than the limit of 36 percent." / "The MAPR is not recorded." / "A recorded charge of type credit_insurance (id insurance) is not in the MAPR."). Take the numbers from the pack values, not from the string. `rule()` accepts `value` and `threshold`, and `examiner._condition` already prints them. Then check `examiner.render` word limits (`examiner_limit: 130`) with `tests.test_mla_evaluator.SampleCaseTests`.

### MLA-F09 Citations: duplicates, and parent paragraphs cited for the text of a child paragraph

- Severity / dimension / confidence: S3 / B and D / confirmed.
- Regulation: the paragraph structure of the pinned files. Example: the words "The creditor also shall orally provide the information" are 232.6(d)(2)(i).
- Repository:
  - Duplicate cites: `specs/regimes/mla.md:177` and `:180` (232.5(b)(3) twice; the second quote is (b)(3)(i) and (ii)); `:425` and `:428` (232.8(a) twice); `:510` and `:513` (232.8(e) twice; the second quote is (e)(1) to (3)). They show in `compliance_common/templates/catalog/mla.yaml:30`, `:118`, `:150` and in the examiner text: "MLA-STATUS-SAFE-HARBOR, 32 CFR 232.5(b)(2)(i)(A); 32 CFR 232.5(b)(2)(ii); 32 CFR 232.5(b)(3); 32 CFR 232.5(b)(3); 32 CFR 232.5(b)(3)(iii); 32 CFR 232.5(b)" and "MLA-PROHIBIT-ACCOUNT-ACCESS, 32 CFR 232.8(e); 32 CFR 232.8(e)" (probe2.py).
  - Parent cite for child text, added by the decision of the issue "Citations in code-written wording with no authority": `specs/regimes/mla.md:148-149` (cite 232.3(g), the quote is (g)(1) and repeats lines 133-134); `:186-187` (cite 232.5(b), the quote is (b)(1)); `:262-263` (cite 232.4(c), the quote is (c)(1)); `:265-266` (cite 232.4(d), the quote is (d)(1) and repeats lines 259-260); `:388-389` (cite 232.6(d)(2), the quote is (d)(2)(i) and repeats lines 379-380). `prompts/mla.md:74-75` tells the narrator: "Do not cite a whole section, a parent paragraph".
  - `specs/regimes/mla.md:466-468`: 10 U.S.C. 987(f)(4) makes an arbitration agreement not enforceable. The prohibition of the statute that matches 232.8(c) is 987(e)(3) ("the creditor requires the borrower to submit to arbitration or imposes onerous legal notice provisions"). (f)(4) can stay as a second authority; (e)(3) is the one for "may not be required".
- What is wrong: the cite lists grow and repeat without more text. A cite names a parent paragraph where the quote is from one child.
- Evidence: the comparison above; probe2.py prints the duplicate cites.
- Fix: specification: give each quote its own paragraph (232.5(b)(3)(i) and (ii); 232.8(a) once with both quotes or with sentence numbers; 232.8(e) and 232.8(e)(1) to (3)); remove the five parent authorities; add 10 U.S.C. 987(e)(3) to MLA-PROHIBIT-ARBITRATION and MLA-PROHIBIT-NOTICE-PROVISIONS. Code: change the cites in the messages of `rules.py` (lines 272, 287, 376, 492) to the child paragraphs. Then `scripts/check_regime_spec.py --export mla`, the catalog `cite` lines, `trace_spec.py mla`.

### MLA-F10 Missing facts: a recorded fact is reported as missing, and a shared fact is not named in the second finding

- Severity / dimension / confidence: S3 / C and D / confirmed.
- Regulation: not a reading of the text. The related text is 232.3(f)(2)(ii) and (iii) for the first part.
- Repository: `compliance_mcp/mla/rules.py:158-159`; `compliance_common/templates/catalog/mla.yaml:235-239`, `:240-244` (`borrowers`), `:315-319` (`obligation_date`), `:325-334` (`mapr`, `billing_cycle_maprs`), `:335-339` (`charges`), `:435-444` (oral facts), `:470-474` (`lender_chartered_bank_savings_or_credit_union`); `compliance_common/templates/examiner.py:79`.
- What is wrong:
  1. When `purchase_credit_has_other_money` is recorded as `true`, the evaluator puts the same field in `missing_facts`. The loan-officer sheet then says that the fact must be recorded.
  2. Each catalog field has one `rule`. Seven facts are necessary for two rules. When only the second rule needs the fact, the examiner "Condition" names no missing fact, and the loan-officer sheet has the fact with no rule and a second generic line for the rule.
- Evidence:
  - probe1.py P3: `vehicle_purchase_express: true, secured_by_purchased_vehicle: true, purchase_credit_has_other_money: true`. Output: `facts_used` has `{'field': 'purchase_credit_has_other_money', 'value': True}` and `missing_facts` has `('purchase_credit_has_other_money', 'needed to test MLA-COVERAGE-EXCEPTION')`. Sheet text: "Loan operations must record whether the purchase credit also gives money for another purpose."
  - probe2.py: `vehicle_title_secures_credit: true`, charter removed. Examiner text: "Condition: The lender does not use the title of a vehicle as security (32 CFR 232.8(f)). Basis: Unable to determine: a fact is absent or conflicts." No fact is named. Sheet: the charter fact has `rule_ids: []` and `who: compliance reviewer` (from MLA-PROHIBIT-ROLLOVER), and a second line "Credit with no prohibited vehicle title security is not shown." The same for `mapr` with MLA-PROHIBIT-ACCOUNT-ACCESS.
- Fix: code: for purchase credit with other money that is recorded, do not add the field to `unknown`; give `unable_to_determine` with a message that states the recorded fact (until the issue "purchase credit with other money" is closed, see the review). Catalog: the `rule` of a field is a glob, so a shared fact needs either two field names from the evaluator (for example `account_access.mapr`) or a shared rule pattern; the simplest is that `rules.py` reports a rule-specific field name for the second rule (as it does for `borrowers.conclusive_status_determination`). Add tests in `SampleCaseTests` that each `unable_to_determine` paragraph names one missing fact.

### MLA-F11 MLA-CHARGES-AGREED tests every charge, but its only authority limits the duty to the MAPR

- Severity / dimension / confidence: S3 / B / likely.
- Regulation: 32 CFR 232.4(a), `32-cfr-232-4.xml`: "may not require the covered borrower to pay an MAPR for the credit ..., except as: (1) Agreed to under the terms of the credit agreement or promissory note; (2) Authorized by applicable State or Federal law; and (3) Not specifically prohibited by this part." 10 U.S.C. 987(a) and (i)(3), `10-usc-987.htm`: "shall not require the member or dependent to pay interest ... except as— (1) agreed to under the terms of the credit agreement or promissory note; (2) authorized by applicable State or Federal law"; "The term "interest" includes all cost elements associated with the extension of credit, including fees, service charges, renewal charges, credit insurance premiums, any ancillary product ..., and any other charge or premium".
- Repository: `specs/regimes/mla.md:270-286`; `compliance_mcp/mla/rules.py:422-427`; catalog `mla.yaml:63`, `:365-369`.
- What is wrong: the rule fails for a charge of the type `other` that is not in the MAPR. The quote of 232.4(a) names "an MAPR", which holds only the charges of 232.4(c)(1). The pinned statute supports the wider reading, but the requirement does not cite it. Also the wording "law permits" (specification line 272, catalog line 63, field `permitted_by_law`) is weaker than the word of the text, "Authorized by".
- Evidence (probe1.py P15): `charges = [{type: other, included_in_mapr: false, stated_in_agreement: false, permitted_by_law: true}]`. Output: `MLA-MAPR-CHARGES: satisfied`, `MLA-CHARGES-AGREED: not_satisfied`, result `Non-Compliant`.
- Fix: specification: add 10 U.S.C. 987(a) and 987(i)(3) as authorities of MLA-CHARGES-AGREED with the quotes above, and say that the rule follows the statute for a charge that is not in the MAPR; or limit the rule to the charges of 232.4(c)(1). Use the word "authorized" in the specification, the catalog and the label of the field. Counsel decides which reading applies. Then export, catalog, `trace_spec.py mla`.

### MLA-F12 MLA-COVERAGE-PURPOSE holds an institution test of the primary purpose under the mark V

- Severity / dimension / confidence: S3 / B / likely. The Regulation Z part is from knowledge, not verified against text.
- Regulation: 32 CFR 232.3(f)(1): "primarily for personal, family, or household purposes". 232.3(s), `32-cfr-232-3.xml`: "Words that are not defined in this part have the same meanings given to them in Regulation Z (12 CFR part 1026) issued by the Bureau, as amended from time to time, including any interpretation thereof". 232.2(b): "Regulation Z shall control the meaning of that term or provision."
- Repository: `specs/regimes/mla.md:61`; issue "MLA-COVERAGE-PURPOSE: primary purpose of a farm loan" (status applied, owner direction).
- What is wrong: the requirement says "The lender finds it from the use of the largest part of the proceeds and records it." No pinned text has this test. The pinned text sends the meaning to Regulation Z and its interpretations. From knowledge, the commentary to 12 CFR 1026.3(a) gives several factors for the purpose of a credit, and it is not a test of the largest part of the proceeds. The sentence is institution policy inside a requirement with the mark V, and it is not recorded as a reading. The evaluator does not test it (it reads `primary_purpose`), so no outcome is wrong.
- Evidence: comparison of line 61 with the two quotes.
- Fix: specification: move the sentence out of the V requirement into a note that names it as institution policy (owner direction of 2026-12-10) and says that Regulation Z controls the meaning; or pin the Regulation Z text (12 CFR 1026.3(a) and its commentary) and quote it. Counsel must confirm the test for a loan with a farm part and a household part.

### MLA-F13 Terms: two or three words for one defined thing

- Severity / dimension / confidence: S3 / D / confirmed by reading.
- Regulation and repository, term by term:
  1. "creditor" (232.3(i), with other meanings in 232.8(a), (f), (g)) against "lender". The specification, the catalog and the messages use "lender" for the regulated person, and "creditor" in two lines of rule text (`specs/regimes/mla.md:290`, `:293`). "Payday-type lender" (`mla.md:414`, catalog `:119`, `rules.py:527`) stands for "a person engaged in the business of extending consumer credit subject to applicable law to engage in deferred presentment transactions or similar payday loan transactions".
  2. "before or at the time the borrower becomes obligated on the transaction or establishes an account" (232.6(a)) against "closing": `specs/regimes/mla.md:51` ("after the loan closes"), `:336` ("given at the closing"); catalog `mla.yaml:88`, `:409`, `:414`; schema field `given_at_closing`. The specification defines "obligation date" at line 29 and then uses a second word for the same event.
  3. "covered borrower" against "borrower": the duties of 232.6 and 232.8 run to the covered borrower. The messages say "The borrower gets a statement of the MAPR" (`rules.py:443`, `:448`, `:492`), and the catalog mixes both (`mla.yaml:71` against `:87`, `:95`). `prompts/mla.md:45` tells the narrator to keep the two apart.
  4. The database: "Department of Defense database" (`mla.md:31`, `prompts/mla.md:46`), "covered-borrower database" (`mla.md:48`, `regime.yaml:5`, `prompts/mla.md:40`, `rules.py:7`), "Department database" (`mla.md:193`, `prompts/mla.md:34`, catalog `:39`). The text: "the database maintained by the Department".
  5. Catalog `mla.yaml:167`: "except for a relief society". The text names two: a "military welfare society" and a "service relief society" (232.8(g)).
  6. Catalog `mla.yaml:119`: "may not refinance its covered credit". The text: "any consumer credit extended to the covered borrower by the same creditor". "Covered credit" is not a term of the part.
  7. Catalog `mla.yaml:254`: "whether the call or order specifies a short period". The text: "a period of 30 days or fewer" (232.3(g)(2)(i)).
- What is wrong: an examiner reads "lender", "closing" and "borrower" as different things from the defined terms.
- Fix: specification "Terms": define "lender" as the creditor of 232.3(i) once, or use "creditor" everywhere; use "obligation" and never "closing" (rename the field `given_at_closing` to `given_at_obligation` in the schema, code, tests and catalog); use "covered borrower" in each sentence about a duty of 232.6 and 232.8; pick one name for the database. Then the catalog lines above and the prompt body lines 34, 40, 46.

### MLA-F14 MLA-DISCLOSURE-TOLL-FREE-NUMBER fails when the oral information was given in person

- Severity / dimension / confidence: S3 / B / question (the text is unclear; a question for counsel).
- Regulation: 32 CFR 232.6(d)(2)(ii), `32-cfr-232-6.xml`: "A creditor may satisfy the requirement in paragraph (d)(2)(i) of this section if the creditor provides— (A) The information to the covered borrower in person; or (B) A toll-free telephone number". (d)(2)(iii): "If applicable, the toll-free telephone number must be included on—".
- Repository: `specs/regimes/mla.md:397-399`; `compliance_mcp/mla/rules.py:506-520`.
- What is wrong: the specification reads "if applicable" as "if the lender uses a number". The other reading is "if the creditor relies on the number to meet (d)(2)(i)". When the creditor gave the information in person, the oral duty is met by (A), and a number that is not printed on a form may not be a violation.
- Evidence (probe1.py P6): `disclosures.oral = {in_person: true, toll_free_number_provided: true, number_on_application_form: false, number_on_written_disclosure: false}`. Output: `MLA-DISCLOSURE-ORAL: satisfied`, `MLA-DISCLOSURE-TOLL-FREE-NUMBER: not_satisfied`, result `Non-Compliant`.
- Fix: add an issue entry (unclear) and ask counsel. If counsel takes the second reading: `does_not_apply` when the information was given in person; specification, `rules.py` `_toll_free`, one test row.

### MLA-F15 The scope note of `regime.yaml` omits real limits of the evaluator

- Severity / dimension / confidence: S3 / D / confirmed by reading.
- Regulation: 232.6(a)(2) (Regulation Z disclosures), 232.3(f)(2)(iv) and 232.3(i) (Regulation Z exemption and creditor standard), 232.8(c), (d) (terms that need a judgment).
- Repository: `compliance_mcp/mla/regime.yaml:5`: "This review does not query the covered-borrower database, calculate the MAPR or decide Servicemembers Civil Relief Act duties." `prompts/mla.md:40` adds "does not judge a contract term".
- What is wrong: the note does not say that the review takes the Regulation Z result and the status of each borrower from the case, does not test the Regulation Z disclosures of 232.6(a)(2), does not judge a contract term or other law, and does not apply the interpretive rules of the Department. An examiner reads the note as the full list of limits.
- Fix: `regime.yaml` `scope_note` and `prompts/mla.md:40` (the same list in both). Rebuild the prompt with `python3 -m builders.build body --domain mla` and run `verify-prompts`.

### MLA-F16 MLA-STATUS-NO-LOOKBACK: readings that the specification does not record

- Severity / dimension / confidence: S4 / B / question.
- Regulation: 32 CFR 232.5(b)(2)(i)(B) (quoted in MLA-F04). Interpretive rule 81 FR 58840, Q&A 10 (fetched): the paragraph prohibits access "for a specific purpose"; "the plain language of the regulation does not prohibit a creditor or assignee from accessing the DMDC database for other purposes, such as determining whether a previously covered borrower retains that status."
- Repository: `specs/regimes/mla.md:193-197`, `:37-38`, `:43`; `compliance_mcp/mla/rules.py:328-333`.
- What is wrong, as notes:
  1. A query on the obligation date is never a lookback (`asked <= obligated`, line 328). The text says "At any time after". The case has no time for a query. (probe1.py P11: `satisfied`.)
  2. A query after the obligation that asks the status as of a date before the obligation date is `not_satisfied` (line 332, `as_of <= obligated`; probe1.py P11b). The text names the status "as of the date of that transaction". This is a more restrictive reading and the specification does not record it as one.
  3. The specification applies the ban to a borrower who is not covered (line 43), but not to a natural person whose credit has another purpose or an exception (lines 37-38: no other rule). The words of the ban, "a transaction ... involving an extension of credit", are the same for both. The sample loan (`sample_loan.json`, dwelling-secured) gets 2 rules and no lookback rule (probe3.py G7).
- Fix: record items 1 and 2 as readings in MLA-STATUS-NO-LOOKBACK. Put item 3 in the issue "MLA-STATUS-NO-LOOKBACK: a failure on a loan that the regime does not cover" as a part of the question for counsel.

### MLA-F17 Pack values: a made-up start date, chosen by the review date

- Severity / dimension / confidence: S4 / C / confirmed.
- Regulation: the numbers are in 232.3(f)(1)(ii), 232.4(b) and 232.5(b)(3). The eCFR versions list shows no amendment of part 232 after 2016-12-05.
- Repository: `compliance_mcp/mla/pack/thresholds.yaml:3-6` ("The start date is made up for the demonstration") and `:9`; `compliance_mcp/mla/rules.py:685-687`; `specs/regimes/mla.md:23` ("this specification has no institution policy requirement").
- What is wrong: the pack has values from 2026-01-01 only, and the evaluator picks them by `review_date`, not by the obligation date. A review dated 2025-12-31 gives `unable_to_determine` for the purpose rule and all 22 rules run. The numbers were the same on that date. Also the messages of `rules.py:132` and `:352` and the catalog hold "36 percent" and "four installments" as text, apart from the pack values.
- Evidence (probe1.py P13): `review_date = 2025-12-31`. Output: `MLA-COVERAGE-PURPOSE: unable_to_determine`, `MLA-RATE-CAP: unable_to_determine`, classification `Unable To Determine`, missing fact `pack_values_for_review_date`.
- Fix: `thresholds.yaml`: an `effective_start` that the text supports. From knowledge, 32 CFR 232.13 gives the compliance date 2016-10-03 (and 2017-10-03 for credit card accounts); pin 232.12 and 232.13 first. State in the specification which date selects the values.

### MLA-F18 Places where the code is stricter or looser than the specification, with no wrong pass

- Severity / dimension / confidence: S4 / C / confirmed.
- Regulation: 232.5(b)(3); 232.8(e), (f), (g).
- Repository and evidence:
  1. `rules.py:211-214`: a firm offer is recorded, the check is not on the offer date, and no application date is recorded. Output `review_required` (probe1.py P8). The specification (`mla.md:164`) says `unable_to_determine` when "a necessary date ... is not recorded".
  2. `rules.py:296-301`: a borrower who is recorded as a dependent and has no `status_check` object gets `MLA-STATUS-SAFE-HARBOR: unable_to_determine` and the missing fact `borrowers.status_check.result` (probe1.py P10). The specification (`mla.md:161`) says `does_not_apply` "when the case records no check and no result". The code needs `method: none`.
  3. `rules.py:631-633`: an allotment condition with the society fact not recorded is `not_satisfied` (probe3.py G3). For the vehicle title, a charter that is not recorded is `unable_to_determine` (`rules.py:621-624`). The two exclusions of "creditor" are handled in two ways.
  4. `rules.py:600-603` and the schema text "Other law prohibits the use or may prohibit it": one boolean holds "prohibits" and "may prohibit". Both give `review_required` (probe1.py P14b). When other law prohibits the use, 232.8(e)(1) to (3) give no permission.
  5. `rules.py:556`: `arbitration_clause_excludes_covered_borrowers: true` with `requires_arbitration` not recorded is `satisfied` (probe1.py P18). The specification (`mla.md:455-457`) agrees. The savings clause exists only for arbitration, not for the waiver and the notice terms (81 FR 58840 Q&A 15 names all three).
  6. `specs/regimes/mla.md:290`: "The rule reads the recorded content of the statement." The schema has only `provided`.
- Fix: one specification pass that states each case, then the small code changes for items 1 to 4.

### MLA-F19 An empty list of charges passes two rules for a credit that has a finance charge

- Severity / dimension / confidence: S4 / C / confirmed.
- Regulation: 232.4(c)(1)(iii)(A): "Finance charges associated with the consumer credit".
- Repository: `compliance_mcp/mla/rules.py:377-382`, `:417-422`; `tests/test_mla_evaluator.py:252`.
- What is wrong: the case can say `has_finance_charge: true` and `charges: []`. The two recorded facts do not agree, and MLA-MAPR-CHARGES and MLA-CHARGES-AGREED are `satisfied` with nothing tested.
- Evidence (probe1.py P5): output `MLA-COVERAGE-PURPOSE: applies`, `MLA-MAPR-CHARGES: satisfied`, `MLA-CHARGES-AGREED: satisfied`, result `Compliant`.
- Fix: specification: when the credit has a finance charge and the list has no charge of the type `finance_charge`, the two rules are `unable_to_determine` (conflict). Then `rules.py` and the test row at line 252.

### MLA-F20 Test gaps

- Severity / dimension / confidence: S4 / E / confirmed by reading the test file.
- Repository: `tests/test_mla_evaluator.py`.
- Gaps:
  1. No test with an `inconclusive` result against a recorded covered status (MLA-F01). The one `inconclusive` row (line 161) passes through the defect.
  2. Lines 207 and 375 expect answers that the interpretive rule of the Department contradicts (MLA-F06, MLA-F02).
  3. No test of the compliance result for an unknown coverage with a failed rule, or for a not-covered borrower with an unknown lookback (MLA-F03, MLA-F04).
  4. MLA-STATUS-SAFE-HARBOR: no test with `initiation_date`; no test of a firm offer with the check on another date; no test of the order `review_required`, `unable_to_determine`, `satisfied` for two borrowers (only the fixture case has two).
  5. MLA-STATUS-NO-LOOKBACK: no test of a query on the obligation date, or of a status date before the obligation date.
  6. MLA-RATE-CAP: no test of open-end credit with no billing cycle, or of closed-end credit with no `mapr` (MLA-F05).
  7. MLA-MAPR-CHARGES: `debt_cancellation` and `debt_suspension` are not tested.
  8. MLA-COVERAGE-PURPOSE: the boundary of four installments is tested (lines 118 and 122). Good.
- Fix: add the rows with the findings that they belong to.

### MLA-F21 Small items of the text with no line in the specification or the issue file

- Severity / dimension / confidence: S4 / A / confirmed by reading; item 5 from fetched text.
- Items:
  1. 232.3(k), second sentence: "The term includes an individual condominium unit, cooperative unit, mobile home, and manufactured home." The quote at `specs/regimes/mla.md:108` and the schema text (`input.schema.json:18`) stop before it. A manufactured home is common collateral for an ACA.
  2. 232.3(t): the tests of a short-term, small amount loan (a Federal rate limit comparable to 36 percent, a term of not more than 9 months, a fixed limit on the application fee) are not in a requirement or an issue. The case records one boolean. An ACA is not a Federal credit union and not an insured depository institution (232.3(m), (o)), so the exclusion of 232.4(c)(1)(iii)(B) cannot apply to the institution. The specification could say so, as it does for the vehicle title.
  3. 32 CFR 232.9 to 232.13 are not pinned, and the out-of-scope list has no line for them (section names verified in the eCFR versions list: penalties and remedies, administrative enforcement, SCRA protections unaffected, effective dates, compliance dates).
  4. 10 U.S.C. 987(e)(7): "is charged a penalty or fee for prepaying". 232.8(h): "is charged a penalty fee". MLA-PROHIBIT-PREPAYMENT follows the regulation. The difference is not in the issue file (the same kind of entry as the two statute entries that are there).
  5. 81 FR 58840 Q&A 14 (fetched): "the disclosures required in Sec. 232.6(a) may be provided at the time prescribed in Regulation Z" (for example an order by mail or telephone under 12 CFR 1026.17(g)). MLA-DISCLOSURE-TIMING has no such case. Q&A 19 defines "vehicle" (on-road, self-propelled; not a motor home, recreational vehicle, golf cart or motor scooter); the two vehicle facts of the schema do not carry this.
  6. The statute pin is the 2024 edition. Not verified against current text.
- Fix: one specification pass: extend the quote of (k), add the out-of-scope lines and the issue entries.

## Known issues review

| Heading | Class | Sentence |
| --- | --- | --- |
| Regulation Z meanings and exemptions are not pinned | 1 | Stays open as a limit; the case records the Regulation Z result, and the auditor regime should compare `regulation_z_exempt_or_not_subject` with the coverage result of the Regulation Z regimes. |
| MLA-RATE-CAP: a split word in the pinned statute | 2 | Answer: the pinned file has `an<!-- PDFPage:895 -->nual` in 987(b); the quote that starts after the word is correct and 232.4(b) states the full duty, so no legal question is open (the checker could remove page markers). |
| MLA-COVERAGE-EXCEPTION: purchase credit with other money | 3 | The Department answered it: 81 FR 58840 Q&A 2, put back by 85 FR 11842 ("Any credit transaction that provides purchase money secured financing of personal property along with additional "cash-out" financing is not eligible for the exception"), so the outcome should be `applies` after the pin; see also MLA-F10 for the wrong missing fact. |
| MLA-COVERAGE: creditor | 1 | Stays open; it is a fact of the institution (the transaction standard of Regulation Z), and the present reading is the more restrictive one. |
| MLA-COVERAGE-BORROWER: dependent | 1 | Stays open; a pin of 10 U.S.C. 1072(2) would let the wording say who a dependent is, but no outcome depends on it. |
| MLA-COVERAGE-BORROWER: paragraph reference in 232.3(g)(4) | 2 | Answer: the pinned text has the wrong reference "(g)(2)" for "dependent"; no rule uses the paragraph at origination, so nothing changes. |
| MLA-STATUS-SAFE-HARBOR: own method | 1 | Stays open for counsel; note that the recorded status booleans have no source and alone give `does_not_apply` with no review flag when no check was made (probe1.py P17), while an own-method check result alone does not. |
| MLA-PROHIBIT-ROLLOVER: the statute has no limit to payday-type lenders | 2 | Answer from the pinned statute: 987(i)(5)(A)(ii) makes a creditor a person who "meets such additional criteria as are specified for such purpose in regulations", and 987(h)(2)(D) gives the definition to the regulation; add that quote as an authority and keep the confirmation by counsel. |
| MLA-PROHIBIT-ACCOUNT-ACCESS: exceptions that the statute does not have | 3 | The rule also fails uses that the Department reads as not prohibited; see MLA-F02. |
| Regulation Z disclosures under 232.6(a)(2) | 3 | The entry and the out-of-scope line (`specs/regimes/mla.md:50`) say that the regimes of Regulation Z decide these disclosures, but the `trid` regime reviews only mortgage transactions under 12 CFR 1026.19(e) and (f), and a dwelling-secured loan is never consumer credit here (232.3(f)(2)(i)); so no regime tests the Regulation Z disclosures of a loan that this regime covers. Correct the statement, and add a requirement that reads a recorded fact (disclosures given, and in time) or keep the gap with the true reason. Confidence: likely (I read the scope of `trid` and the list of regimes, not each other specification). |
| New disclosures on a refinance or renewal | 3 | The entry itself says that the result can be too strict; 232.6(e) gives the test, so add one recorded fact (the refinance is a new transaction under Regulation Z) and `does_not_apply` for the five disclosure rules when it is false. |
| Open-end fee in a billing cycle with no balance | 1 | Stays open; it is after origination. Make it agree with the decision of MLA-F05 on open-end credit. |
| MAPR calculation and bona fide fee tests | 1 | Stays open; the case gives the MAPR and a reviewer judges a bona fide fee. |
| Preemption and State law | 1 | Stays open; no State law is pinned. |
| Penalties and remedies | 1 | Stays open; add the out-of-scope line for 232.9 to 232.13 (MLA-F21). |
| Interpretations of the Department of Defense | 3 | Pin 81 FR 58840 (FR Doc. 2016-20486), 82 FR 58739 (FR Doc. 2017-26974) and 85 FR 11842 (FR Doc. 2020-04041); they are official interpretations and they decide MLA-F02, MLA-F06, the purchase credit entry, and parts of MLA-F16, MLA-F18 and MLA-F21. |

## Narrative facts

1. Rule messages: 22 of 22 are one fixed sentence for every outcome. 0 of 22 vary with the facts. The messages of the good case and of the failing fixture case are equal for all 22 rules (probe2.py). No message carries a `value` or a `threshold`.
2. The longest `cite` lists in the catalog: MLA-MAPR-CHARGES (8 cites), MLA-COVERAGE-BORROWER (7 cites), then MLA-STATUS-SAFE-HARBOR and MLA-COVERAGE-EXCEPTION (6 cites each). Three lists hold the same cite twice (MLA-STATUS-SAFE-HARBOR, MLA-PROHIBIT-ROLLOVER, MLA-PROHIBIT-ACCOUNT-ACCESS). Five authorities repeat the text of another authority under a parent cite (MLA-F09). Without the duplicates and the parents the three longest lists become 5, 6 and 4 or 5.
3. Catalog `requirement` sentences that explain the regulation at length: none. Each is one sentence of 11 to 22 words. The longest are MLA-COVERAGE-PURPOSE (22 words) and MLA-STATUS-SAFE-HARBOR (21 words).
4. Other facts for the tightening work: one missing disclosure gives three or four findings (statement or payment, timing, written); each finding paragraph repeats the full cite list; in the examiner text of the failing fixture case the "Condition" repeats the "Requirement" in other words for each of the 22 rules.

## Proposed plan steps

1. **Record the audit in the issue file.** Findings: all. Files: `specs/regimes/issues/mla.md` (new entries for MLA-F03, F04, F05, F07, F11, F12, F14, F16, F21; status changes for the five class 3 entries). Check: `.venv/bin/python scripts/check_regime_spec.py mla`.
2. **Pin the three interpretive rules.** Findings: MLA-F02, F06; issues "Interpretations of the Department of Defense", "purchase credit with other money". Files: `compliance_mcp/mla/pack/sources/` (three files from govinfo), `pack/manifest.yaml`, `builders/sources.yaml`. Check: `check_regime_spec.py mla` (hashes) and `tests.test_mla_evaluator.MLAContractTests`.
3. **Specification revision 5, part 1: results and coverage.** Findings: MLA-F03, F04, F05, F12, F16. Files: `specs/regimes/mla.md` (new "Results" section; MLA-RATE-CAP; out-of-scope line 51; MLA-COVERAGE-PURPOSE line 61; lookback readings). Check: `check_regime_spec.py mla`.
4. **Specification revision 5, part 2: interpretations.** Findings: MLA-F02, F06; purchase credit entry. Files: `specs/regimes/mla.md` (MLA-PROHIBIT-ACCOUNT-ACCESS, MLA-STATUS-SAFE-HARBOR, MLA-COVERAGE-EXCEPTION with the new quotes). Check: `check_regime_spec.py mla`.
5. **Specification revision 5, part 3: information.** Findings: MLA-F07, F14; issues "Regulation Z disclosures under 232.6(a)(2)", "New disclosures on a refinance or renewal". Files: `specs/regimes/mla.md` (oral timing; out-of-scope line 50; the refinance fact). Check: `check_regime_spec.py mla`.
6. **Specification revision 5, part 4: citations and terms.** Findings: MLA-F09, F11, F13, F21. Files: `specs/regimes/mla.md`; then `scripts/check_regime_spec.py --export mla`. Check: `check_regime_spec.py --current mla`.
7. **Fix the inconclusive determination.** Finding: MLA-F01. Files: `compliance_mcp/mla/rules.py` (`_borrower_status`), `tests/test_mla_evaluator.py` (three rows in `test_borrower`). Check: `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_mla_evaluator.CoverageTests`.
8. **Change the result mapping.** Findings: MLA-F03, F04. Files: `rules.py` (`_compliance_result`, the status code), `tests/test_mla_evaluator.py` (new tests for probe cases G1, G2, P2, P2b). Check: `tests.test_mla_evaluator.CoverageTests`.
9. **Make MLA-RATE-CAP use the type of credit.** Finding: MLA-F05. Files: `rules.py` (`_rate_cap`, `_maprs`), tests (`test_rate_cap` rows P4, P4b, P4c). Check: `tests.test_mla_evaluator.CostTests`.
10. **Change the safe harbor time.** Findings: MLA-F06, F18 items 1 and 2. Files: `rules.py` (`_conclusive_timing`, `_safe_harbor`), tests (line 207, new rows). Check: `tests.test_mla_evaluator.StatusTests`.
11. **Change the account access rule and the purchase exception.** Findings: MLA-F02, F10 part 1, F18 item 4. Files: `pack/input.schema.json`, `rules.py` (`_account_access`, `_purchase_exception`), tests (lines 143, 373, 375), `tests/fixtures/regimes/mla.json`. Check: `tests.test_mla_evaluator.ProhibitionTests` and `SampleCaseTests`.
12. **Add the time of the oral information and the refinance fact.** Findings: MLA-F07, F14; issue "New disclosures on a refinance or renewal". Files: `pack/input.schema.json`, `rules.py` (`_timing`, `_oral`, `_toll_free`), tests. Check: `tests.test_mla_evaluator.DisclosureTests`.
13. **Small code cases.** Findings: MLA-F17, F18 item 3, F19. Files: `pack/thresholds.yaml`, `rules.py` (`_allotment`, `_mapr_charges`, `_charges_agreed`), tests (line 252). Check: the full `tests.test_mla_evaluator`.
14. **Outcome-specific messages.** Finding: MLA-F08. Files: `rules.py` (each `message`), tests (a test that the message of a `not_satisfied` rule holds the recorded figure). Check: `tests.test_mla_evaluator.SampleCaseTests` (word limit) and `PYTHONPATH=tests .venv/bin/python scripts/trace_spec.py mla`.
15. **Add the missing boundary tests.** Finding: MLA-F20. Files: `tests/test_mla_evaluator.py`. Check: the full `tests.test_mla_evaluator`.
16. **Catalog.** Findings: MLA-F09, F10 part 2, F11, F13. Files: `compliance_common/templates/catalog/mla.yaml` (cite lists, shared facts, the words "authorized", "obligation", "covered borrower", line 119, 167, 254; new field entries of steps 11 and 12). Check: `PYTHONPATH=tests .venv/bin/python scripts/trace_spec.py mla` and `SampleCaseTests.test_the_catalog_names_each_fact_and_fits_each_finding`.
17. **Scope note and prompt.** Findings: MLA-F13, F15. Files: `compliance_mcp/mla/regime.yaml`, the prompt body through `python3 -m builders.build body --domain mla`. Check: `python3 -m builders.build verify-prompts`.
18. **Close.** Files: `specs/regimes/README.md` (count of deferred issues), `docs/traceability.md` through `scripts/trace_spec.py --matrix`. Check: `check_regime_spec.py --all`, `PYTHONPATH=tests scripts/trace_spec.py mla`, `python3 scripts/check_context.py`.
