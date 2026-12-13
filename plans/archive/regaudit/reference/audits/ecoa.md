---
gist: "Read me when: you work on a finding of the regulation audit of the regime `ecoa` (2026-12-11), or you review what the audit found."
---

> Audit record of 2026-12-11, model Claude Fable 5.2 at high effort, read-only. It is the reading of a model, not a legal review. `<audit work folder>` is the work folder of the auditor: the probe scripts and the fetched regulation text are not kept in the repository. Each probe input and output that a finding needs is in the finding. The brief of the audit is [audit-brief.md](../audit-brief.md).

# Audit: ecoa (Equal Credit Opportunity Act (Regulation B)), specification revision 3
Auditor: Claude Fable 5.2, effort high, 2026-12-11. Method: brief of 2026-12-11.

## Verdict

NEEDS WORK. 18 findings: 4 S1, 4 S2, 8 S3, 2 S4. Six deferred issues are in class 3.
The three that matter most:
(1) ECOA-F01: ECOA-NOTICE-CONTENT gives `not_satisfied` and Non-Compliant when no notice is sent yet and the 30-day or 90-day period is still open.
(2) ECOA-F02: ECOA-MARITAL-INQUIRY gives `not_satisfied` when the community-property fact is not recorded.
(3) The deferred issue "ECOA-NOTICE-CONTENT small business exceptions" is in class 3. Almost all credit of an ACA is business credit (12 CFR 1002.2(g) includes agricultural purposes), and the evaluator applies the consumer rule to it.
The incomplete-application path (ECOA-F03, ECOA-F04, ECOA-F05) has two results that cannot both be right under one reading of 1002.9(a)(1)(ii) and (c).

## Checks run

- `.venv/bin/python scripts/check_regime_spec.py ecoa`: `ok ecoa: 9 requirements`, exit 0.
- `.venv/bin/python scripts/trace_spec.py ecoa` (as written in the brief): exit 1, `ModuleNotFoundError: No module named 'evaluator_contract'`. The command needs `PYTHONPATH=tests`.
- `PYTHONPATH=tests .venv/bin/python scripts/trace_spec.py ecoa`: `ok ecoa: 9 requirements traced (stage code)`, exit 0.
- `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_ecoa_evaluator`: 31 tests, OK.
- Probes: `<audit work folder>/probe/ecoa/probe.py`, `probe2.py`, `fields.py`. Output: `<audit work folder>/probe/ecoa/probe.out`. Probe IDs (P1, P2, ...) in this report are the labels in those files.
- Currency, eCFR versions list for 12 CFR part 1002 (fetched 2026-12-11): the latest amendment date of the part is 2026-07-21. The pins have the issue date 2026-10-07. The latest versions of the pinned sections are 1002.2 (2023-08-29), 1002.5 (2026-06-30), 1002.6 (2026-07-21), 1002.7 (2023-08-29), 1002.9 (2023-08-29). The pins are current.
- Currency against the test dates (2024): I fetched 1002.5 and 1002.6 as of 2024-03-01. Each quote of ECOA-MARITAL-INQUIRY and ECOA-AGE-PUBLIC-ASSISTANCE is in the 2024 text, word for word. The 2026 amendments changed 1002.5(a)(4) and 1002.6(a). No requirement quotes these.
- Regulation B has no number that is adjusted each year. The numbers 30, 60, 90, 150 and $1 million are in the pinned text and agree with `pack/thresholds.yaml` and the code.
- Sample loan: `evaluate_ecoa(sample_loan.json["ecoa_case"])` gives No Adverse Action, Potential Issue (ECOA-NOTICE-RECIPIENT and ECOA-SPOUSE-SIGNATURE `unable_to_determine`). This agrees with the specification.
- I changed no file of the repository. During the audit, `git status` started to show `memory/AGENTS.md`, `memory/claude-only-testing.md` and `plans/archive/regaudit/`. These changes are not from this audit.

## Coverage table

| Paragraph (pinned text) | Held by |
| --- | --- |
| 1002.2(c)(1)(i) refusal, counteroffer | ECOA-ADVERSE-ACTION |
| 1002.2(c)(1)(ii) termination, unfavorable change | ECOA-ADVERSE-ACTION (decision type `existing_account_adverse`) |
| 1002.2(c)(1)(iii) refusal to increase | Issue "ECOA account action exclusions" |
| 1002.2(c)(2)(i) to (iii) exclusions | Issue "ECOA account action exclusions" |
| 1002.2(c)(2)(iv), (v) | ECOA-ADVERSE-ACTION, ECOA-NOTICE-TIMING |
| 1002.2(e) applicant includes guarantors for 1002.7(d) | Not quoted. See ECOA-F18 |
| 1002.2(f) completed application, reasonable diligence | GAP (start date of the 30 days, no authority). See ECOA-F05 |
| 1002.2(g) business credit includes agricultural | Not quoted. See the known issues review, small business exceptions |
| 1002.2(o), (p), (t), (v), (y) definitions for age | Used by ECOA-AGE-PUBLIC-ASSISTANCE, not quoted. See ECOA-F08 |
| 1002.5(a)(2) monitoring information | Out of scope (VMI evaluator) |
| 1002.5(a)(3), (a)(4), (b) | Issue "ECOA information requests not decided" |
| 1002.5(c) spouse or former spouse | Issue "ECOA information requests not decided" |
| 1002.5(d)(1) marital status | ECOA-MARITAL-INQUIRY. See ECOA-F02 |
| 1002.5(d)(2), (d)(3) | Issue "ECOA information requests not decided" |
| 1002.6(a) general rule | Out of scope (whether discrimination occurred) |
| 1002.6(b)(1), (3) to (9) | Issue "ECOA evaluation duties not decided" |
| 1002.6(b)(2)(i) to (iv) | ECOA-AGE-PUBLIC-ASSISTANCE. Proviso of (i): GAP, see ECOA-F08 |
| 1002.7(a) to (c), (e) | Issue "ECOA credit extension duties not decided" |
| 1002.7(d)(1) first sentence | ECOA-SPOUSE-SIGNATURE |
| 1002.7(d)(1) second sentence (joint financial statement) | GAP. See ECOA-F07 |
| 1002.7(d)(2), (3) | Issue "ECOA-SPOUSE-SIGNATURE state law flag" |
| 1002.7(d)(4) | ECOA-SPOUSE-SIGNATURE and the same issue |
| 1002.7(d)(5), (6) | Issue "ECOA-SPOUSE-SIGNATURE additional party" |
| 1002.9(a)(1)(i) | ECOA-NOTICE-TIMING. No-notice case: issue "ECOA-NOTICE-TIMING counteroffer notice not sent" |
| 1002.9(a)(1)(ii) | Quoted by ECOA-NOTICE-TIMING, but its start date is not used: GAP. See ECOA-F03, ECOA-F05 |
| 1002.9(a)(1)(iii) | ECOA-NOTICE-TIMING |
| 1002.9(a)(1)(iv) | ECOA-ADVERSE-ACTION, ECOA-NOTICE-TIMING-COUNTEROFFER. See ECOA-F10 |
| 1002.9(a)(2) lead-in | ECOA-NOTICE-CONTENT. See ECOA-F01 |
| 1002.9(a)(2)(i) | ECOA-REASONS-SPECIFIC through 1002.9(b)(2). (a)(2)(i) has no quote |
| 1002.9(a)(2)(ii) right to reasons: 30 and 60 days, contact data, written confirmation | Request handling: issue "ECOA statement of reasons on request". Content of the disclosure: GAP. See ECOA-F06 |
| 1002.9(a)(3)(i)(A) to (C) | Issue "ECOA-NOTICE-CONTENT small business exceptions" |
| 1002.9(a)(3)(ii), (A) | ECOA-NOTICE-TIMING, ECOA-NOTICE-CONTENT (`review_required`); issue "trade credit and factoring" |
| 1002.9(a)(3)(ii)(B) | Issue "ECOA statement of reasons on request" |
| 1002.9(b)(1) | ECOA-NOTICE-CONTENT |
| 1002.9(b)(2) | ECOA-REASONS-SPECIFIC |
| 1002.9(c)(1) | ECOA-NOTICE-TIMING. See ECOA-F03 |
| 1002.9(c)(2) | ECOA-NOTICE-CONTENT. See ECOA-F04 |
| 1002.9(c)(3) | Issue "ECOA oral request for information" |
| 1002.9(d) | ECOA-NOTICE-CONTENT |
| 1002.9(e) | Issue "ECOA-NOTICE-TIMING withdrawal of an approved application" |
| 1002.9(f) | ECOA-NOTICE-RECIPIENT; issue "ECOA-NOTICE-RECIPIENT facts" |
| 1002.9(g) | Issue "ECOA third-party applications" |

Sections that are not pinned (from knowledge, not verified against text, except that the eCFR versions list shows that they exist): 1002.4(b) discouragement, 1002.4(c) written applications, 1002.4(d) form of disclosures (clear and conspicuous, in a form the applicant can keep), 1002.12 record retention, 1002.14 copies of appraisals and the notice within three business days of the application, Appendix A (the agency name and address; for a Farm Credit institution this is the Farm Credit Administration), Supplement I (commentary). The "Out of scope" line "Appendix A, the commentary and the other sections of part 1002" holds them, so they are not silent gaps. 1002.4(d) and Appendix A bear on "the required form and content" of the Scope. No other regime of the repository pins 1002.14. See ECOA-F15.

## Findings

### ECOA-F01 The content rule fails a notice that is not due yet
- Severity / dimension / confidence: S1 / B and C / confirmed (probe).
- Regulation: 12 CFR 1002.9(a)(1), `12-cfr-1002-9.xml`: "A creditor shall notify an applicant of action taken within: (i) 30 days after receiving a completed application ... (iv) 90 days after notifying the applicant of a counteroffer". 1002.9(c)(1): "Within 30 days after receiving an application that is incomplete ...". The creditor has the full period.
- Repository: `specs/regimes/ecoa.md:137` ("or the case records that no notice was sent", with no time condition); `compliance_mcp/ecoa/rules.py:181-184` and `rules.py:131-134`; `tests/test_ecoa_evaluator.py:48-50` (expects Non-Compliant with no review date).
- What is wrong: when `notice.sent` is false, ECOA-NOTICE-CONTENT is `not_satisfied` at once. The result is Non-Compliant on a day when the regulation still permits the creditor to send the notice. ECOA-NOTICE-TIMING is `unable_to_determine` in the same record, so the two rules disagree. The timing message also says "the notice date or the start date is missing", but no date is missing. The specification has the defect first.
- Evidence:
  - P1 input: `{"application_received_date":"2024-03-01","application_complete_date":"2024-03-01","decision_date":"2024-03-05","review_date":"2024-03-10","decision_type":"denied","notice":{"sent":false}, ...}`. Output: `ECOA-NOTICE-TIMING: unable_to_determine`; `ECOA-NOTICE-CONTENT: not_satisfied :: Adverse action was taken but no notification is recorded as sent (1002.9(a)(1)).`; result Non-Compliant. The review date is day 9 of 30.
  - P1c input: `closed_incomplete`, received 2024-03-01, review 2024-03-06, both notices `sent: false`. Output: `ECOA-NOTICE-CONTENT: not_satisfied :: Neither an action notice nor a notice of incompleteness was sent (1002.9(c)(1)).`; Non-Compliant on day 5.
  - P1d input: counteroffer notice 2024-03-05, `accepted: false`, `notice.sent: false`, review 2024-03-15. Output: `ECOA-NOTICE-TIMING-COUNTEROFFER: unable_to_determine`; `ECOA-NOTICE-CONTENT: not_satisfied`; Non-Compliant on day 10 of 90.
  - P1b: the same denial with no `review_date` is also Non-Compliant.
- Fix: Specification, ECOA-NOTICE-CONTENT: `not_satisfied` when the case records that no notice was sent AND the review date is after the last day of the period of ECOA-NOTICE-TIMING (or of ECOA-NOTICE-TIMING-COUNTEROFFER for an unaccepted counteroffer). `unable_to_determine` when no notice was sent and the period is open or the review date is not recorded. Increase `revision`, add an issue entry. Code: `rules.py` `_content`, `_incompleteness_content` (pass the deadline and the review date), and a third message in `_deadline_rule` ("no notice sent yet; the last day is <date>"). Tests: change `test_no_notice_at_all_on_a_denial`; add the three probe cases. Catalog: no change.

### ECOA-F02 An unrecorded community-property fact is read as "no"
- Severity / dimension / confidence: S1 / B / confirmed (probe). The specification has the defect first.
- Regulation: 12 CFR 1002.5(d)(1), `12-cfr-1002-5.xml`: "a creditor shall not inquire about the applicant's marital status unless the applicant resides in a community property state or is relying on property located in such a state as a basis for repayment of the credit requested."
- Repository: `specs/regimes/ecoa.md:212` ("If community property is not recorded for individual unsecured credit, the rule reads it as no."); `rules.py:254-255`; `tests/test_ecoa_evaluator.py:125`.
- What is wrong: the exception depends on a fact. When the fact is absent, the evaluator states a violation. Each other fact of this rule gives `unable_to_determine` when it is absent. The message states that the credit is "outside a community property context", which the record does not show. The issue file has no entry for this reading.
- Evidence: P2 input: `"marital_status_inquiry":{"asked":true,"credit_type":"individual_unsecured","terms_valid":true}` (no `community_property`), approval with a notice in time. Output: `ECOA-MARITAL-INQUIRY: not_satisfied :: A creditor shall not inquire about marital status for individual unsecured credit outside a community property context (1002.5(d)(1)).`; result Non-Compliant; `missing_facts` is empty.
- Fix: Specification: remove the sentence at line 212. `not_satisfied` only when `community_property` is recorded as false. `unable_to_determine` when it is not recorded, with the missing fact `marital_status_inquiry.community_property`. Add an issue entry. Code: `rules.py` `_marital`. Catalog: a field entry for `marital_status_inquiry.community_property`. Tests: change line 125, add the recorded-false case.

### ECOA-F03 A notice of incompleteness that does not conform can meet the timing rule
- Severity / dimension / confidence: S1 / B and C / confirmed (probe) that two results contradict each other; which one is wrong is a question for counsel.
- Regulation: 12 CFR 1002.9(c)(1), `12-cfr-1002-9.xml`: "the creditor shall notify the applicant either: (i) Of action taken, in accordance with paragraph (a) of this section; or (ii) Of the incompleteness, in accordance with paragraph (c)(2) of this section." 1002.9(a)(1)(ii): "30 days after taking adverse action on an incomplete application, unless notice is provided in accordance with paragraph (c) of this section".
- Repository: `specs/regimes/ecoa.md:75` ("the action notice or the notice of incompleteness can meet it"); `rules.py:105-110` (the earlier of the two dates); `rules.py:178-180` (the content rule tests only the action notice when one was sent).
- What is wrong: the timing rule takes the earlier date of the two notices. The content rule tests the action notice. So one notice can meet the period and the other can meet the content. A notice of incompleteness that is not written and has no warning is not "in accordance with paragraph (c)(2)", but it makes the timing `satisfied`. With the specification's own reading (30 days from receipt for each notice), P23 must fail. With the other reading (30 days from the adverse action), P24 must pass. The evaluator passes P23 and fails P24.
- Evidence:
  - P23 input: `closed_incomplete`, received 2024-03-01; `incompleteness_notice` sent 2024-03-10 with `written: false` and `warns_no_further_consideration: false`; action notice sent 2024-05-01, written, all content. Output: `ECOA-NOTICE-TIMING: satisfied :: Incomplete application: notified 2024-03-10; deadline 2024-03-31`; `ECOA-NOTICE-CONTENT: satisfied :: Adverse-action notice is written and contains every element`; result Compliant.
  - P24 input: `closed_incomplete`, received 2024-03-01, decision 2024-04-25, no notice of incompleteness, action notice 2024-04-28 with all content. Output: `ECOA-NOTICE-TIMING: not_satisfied :: Incomplete application: notified 2024-04-28; deadline 2024-03-31`; result Non-Compliant.
- Fix: Specification: for `closed_incomplete`, test each notice as a whole. The outcome of timing and content is `satisfied` only when ONE notice is in time and has its content. State the start date for an action notice with no notice of incompleteness, and record the choice: 30 days from receipt (1002.9(c)(1)) or 30 days from the adverse action (1002.9(a)(1)(ii)). Counsel decides; record it in the issue "ECOA oral request for information". Code: `rules.py` `_timing` and `_content`. Tests: P23 and P24.

### ECOA-F04 A later letter is tested as an adverse action notice after a sufficient notice of incompleteness
- Severity / dimension / confidence: S1 / B / likely (behavior confirmed by probe; the reading of "no further obligation" is clear, but the case has no fact for "the applicant did not respond in the period").
- Regulation: 12 CFR 1002.9(c)(2), `12-cfr-1002-9.xml`: "The creditor shall have no further obligation under this section if the applicant fails to respond within the designated time period."
- Repository: `specs/regimes/ecoa.md:130` ("The creditor has no further duty to notify, so the evaluator does not ask for a second notice."); `rules.py:178-180`.
- What is wrong: the specification says that a notice of incompleteness with all items is sufficient. But when the case also records an action notice, the code ignores the notice of incompleteness and applies 1002.9(a)(2) to the second notice. A closing letter with no ECOA notice then gives Non-Compliant.
- Evidence: P20 input: `closed_incomplete`, received 2024-03-01; `incompleteness_notice` sent 2024-03-10, written, all three items; `notice` sent 2024-05-01 with `ecoa_notice`, `agency_name_address` and `reasons_or_right_disclosure` false. Output: `ECOA-NOTICE-TIMING: satisfied`; `ECOA-NOTICE-CONTENT: not_satisfied :: Adverse-action notice content is deficient; missing: the ECOA notice (1002.9(b)(1)), ...`; `ECOA-REASONS-SPECIFIC: unable_to_determine`; result Non-Compliant.
- Fix: with ECOA-F03 (one notice must conform). A notice of incompleteness that is in time and has all items gives `satisfied`; the later notice is not tested. Add the fact `incompleteness_notice.applicant_responded` (not recorded gives `unable_to_determine` only where it changes the answer). Files: `specs/regimes/ecoa.md`, `rules.py`, `pack/input.schema.json`, tests.

### ECOA-F05 Adverse action on an application that was never complete has no start date
- Severity / dimension / confidence: S2 / A and B / confirmed (probe) for the behavior; likely for the gap.
- Regulation: 12 CFR 1002.9(a)(1)(ii), `12-cfr-1002-9.xml`: "30 days after taking adverse action on an incomplete application, unless notice is provided in accordance with paragraph (c) of this section". 1002.2(f), `12-cfr-1002-2.xml`: "A completed application means an application in connection with which a creditor has received all the information that the creditor regularly obtains and considers ... The creditor shall exercise reasonable diligence in obtaining such information."
- Repository: `specs/regimes/ecoa.md:75` ("It starts on the date of the completed application for an approval, a counteroffer or a denial."); `specs/regimes/ecoa.md:90-92` (the quote of (a)(1)(ii) is an authority, but no rule uses its start date); `rules.py:123-124`.
- What is wrong: for the decision type `denied` the only start date is `application_complete_date`. A denial of an application that never became complete has no such date. The outcome is `unable_to_determine` for ever, and the missing fact asks for a date that cannot exist. The start date of (a)(1)(ii) is the date of the adverse action (`decision_date`). The definition of "completed application" in 1002.2(f) decides the start of the 30 days, but it is not an authority of the rule.
- Evidence: P4 input: `denied`, `application_complete_date: null`, `decision_date: "2024-03-20"`, notice 2024-03-25 with all content. Output: `ECOA-NOTICE-TIMING: unable_to_determine :: Notification of action taken: the notice date or the start date is missing, so the 30-day deadline cannot be tested.`; missing fact `notice.date / application_complete_date`.
- Fix: Specification, ECOA-NOTICE-TIMING: add the case "adverse action on an application that is not complete: the period starts on the decision date (1002.9(a)(1)(ii))", or record in the issue file that counsel must decide it with ECOA-F03. Add the quote of 1002.2(f) as an authority. Code: `rules.py` `_timing`; split the combined missing-fact names (`notice.date / application_complete_date`) so that the record names the one fact that is absent. Tests: P4.

### ECOA-F06 The content of the right-to-reasons disclosure has no fact
- Severity / dimension / confidence: S2 / A / likely.
- Regulation: 12 CFR 1002.9(a)(2)(ii), `12-cfr-1002-9.xml`: "A disclosure of the applicant's right to a statement of specific reasons within 30 days, if the statement is requested within 60 days of the creditor's notification. The disclosure shall include the name, address, and telephone number of the person or office from which the statement of reasons can be obtained. If the creditor chooses to provide the reasons orally, the creditor shall also disclose the applicant's right to have them confirmed in writing within 30 days of receiving the applicant's written request for confirmation."
- Repository: `specs/regimes/ecoa.md:147-149` (the first two sentences are quoted); `rules.py:26-32` (one item `reasons_or_right_disclosure`); `pack/input.schema.json` (`notice.contents`).
- What is wrong: the specification quotes the duty to include the name, address and telephone number, but the evaluator has one true/false fact for "reasons or right disclosure". A notice with `reasons_basis: right_disclosure` is `satisfied` with no fact about the contact data or the right to written confirmation (P22: result Compliant). The issue "ECOA statement of reasons on request" holds the handling of a request. It does not hold the content of the disclosure.
- Evidence: P22 input: denial, `reasons_basis: "right_disclosure"`, all five content items true. Output: `ECOA-NOTICE-CONTENT: satisfied`; result Compliant.
- Fix: Specification: for `reasons_basis: right_disclosure`, add the items "the disclosure names the 30-day and 60-day terms" and "the disclosure has the name, address and telephone number of the person or office". Add the third sentence as a quote if oral reasons are in scope, or an issue entry. Schema: `notice.contents.right_disclosure_contact` (and `right_disclosure_terms`). Code: `rules.py` `_content`. Catalog: `notice.contents.*` already matches. Tests: each new item absent and not recorded.

### ECOA-F07 Joint applicant status is accepted with no fact for how it was established
- Severity / dimension / confidence: S2 / A / likely.
- Regulation: 12 CFR 1002.7(d)(1), `12-cfr-1002-7.xml`: "A creditor shall not deem the submission of a joint financial statement or other evidence of jointly held assets as an application for joint credit."
- Repository: `specs/regimes/ecoa.md:254-255` (the sentence is inside a quote); `specs/regimes/ecoa.md:240` (`satisfied` when "the signer is a joint applicant"); `rules.py:285-287`.
- What is wrong: `spouse_signature.joint_applicant: true` gives `satisfied` and can give Compliant. The prohibition in the second sentence of (d)(1) has no fact, no outcome, no issue entry and no out-of-scope line. From knowledge, not verified against text: the commentary to 1002.7(d)(1) describes the evidence of intent to apply for joint credit, and examiners of Farm Credit institutions test it.
- Evidence: comparison of the text with `rules.py:285-287`; `tests/test_ecoa_evaluator.py:136` expects `satisfied` for `applicant_qualified_alone=True, joint_applicant=True`.
- Fix: Specification: add the fact "joint intent is evidenced at application (not only by a joint financial statement)". `joint_applicant: true` with this fact not recorded gives `unable_to_determine`. Or add an issue entry and a reviewer note. Files: `specs/regimes/ecoa.md`, `specs/regimes/issues/ecoa.md`, `pack/input.schema.json`, `rules.py`, catalog field entry, tests.

### ECOA-F08 The age rule does not hold the capacity proviso or the qualification of the scoring system
- Severity / dimension / confidence: S2 / A and B / likely.
- Regulation: 12 CFR 1002.6(b)(2)(i), `12-cfr-1002-6.xml`: "a creditor shall not take into account an applicant's age (provided that the applicant has the capacity to enter into a binding contract)". 1002.2(p)(1), `12-cfr-1002-2.xml`: "To qualify as an empirically derived, demonstrably and statistically sound, credit scoring system, the system must be: ..." with the four conditions (i) to (iv). 1002.2(o): "Elderly means age 62 or older."
- Repository: `specs/regimes/ecoa.md:263-267`; `rules.py:295-296`; `pack/input.schema.json` (`age_use` enum).
- What is wrong: the enum of `age_use` has no value for "age considered to decide capacity to contract". The only value left is `other`, which gives `not_satisfied`, but the proviso permits that use. The value `credit_scoring_non_negative` asserts that the system meets 1002.2(p). The specification says "qualified credit scoring system" and has no fact and no quote for the qualification. No issue entry holds these two points.
- Evidence: comparison of the text with the enum and with `rules.py:295`.
- Fix: Specification: add the permitted use "capacity to contract" with the quote of (b)(2)(i) (already an authority). Add the quotes of 1002.2(o) and 1002.2(p)(1) as authorities, or an issue entry that says that the case asserts the qualification. Schema: enum value `capacity_to_contract`. Code: `rules.py:295`. Tests: the new value.

### ECOA-F09 The classification and the determination status are not in the specification, and a declined counteroffer is classified "Counteroffer"
- Severity / dimension / confidence: S3 / C / confirmed (probe).
- Regulation: 12 CFR 1002.2(c)(1)(i), `12-cfr-1002-2.xml`: a refusal is adverse action "unless the creditor makes a counteroffer ... and the applicant uses or expressly accepts the credit offered".
- Repository: `rules.py:38-43` (CLASSIFICATION), `rules.py:349-357`; `specs/regimes/ecoa.md` has no text on `final_classification`, `determination_status` or `compliance_result`.
- What is wrong: the specification does not define the six classifications or the mapping to the compliance result. So the code cannot be checked against it. For a counteroffer that the applicant declined, ECOA-ADVERSE-ACTION is `applies`, but the classification stays "Counteroffer", not "Adverse Action Notice Required". The examiner paragraph then reads "Effect: classification Counteroffer, result Non-Compliant". `determination_status` is "Determined" in each record, also when ECOA-ADVERSE-ACTION is `unable_to_determine`. The schema values "Unable To Determine" and "Review Required" are never used.
- Evidence: P3 (declined counteroffer, notice in time): `classification: Counteroffer | status: Determined | result: Compliant`, `ECOA-ADVERSE-ACTION: applies`. P17 (no response, day 85): `classification: Counteroffer | status: Determined`, `ECOA-ADVERSE-ACTION: unable_to_determine`.
- Fix: Specification: add a section "Classification and result" with the mapping from decision type and ECOA-ADVERSE-ACTION to `final_classification`, the rule for `determination_status`, and the mapping to `compliance_result`. A counteroffer with `applies` gets "Adverse Action Notice Required". Code: `rules.py:38-43`, `rules.py:357`. Tests: P3, P17.

### ECOA-F10 The 90 days of 1002.9(a)(1)(iv) are worded as a response period of the applicant
- Severity / dimension / confidence: S3 / D / likely.
- Regulation: 12 CFR 1002.9(a)(1)(iv), `12-cfr-1002-9.xml`: "A creditor shall notify an applicant of action taken within: ... 90 days after notifying the applicant of a counteroffer if the applicant does not expressly accept or use the credit offered." The 90 days are the creditor's limit to send the notice.
- Repository: `pack/thresholds.yaml:6` (`counteroffer_response_days`); `rules.py:331` ("the 90-day period has not run"), `rules.py:334` ("acceptance or the passing of 90 days decides whether adverse action occurred"); catalog `ecoa.yaml:9` and `ecoa.yaml:131` ("the response period passed"); `specs/regimes/ecoa.md:44`; `rules.py:173` ("No adverse action: ...") is also the message while the counteroffer is open.
- What is wrong: the wording tells credit operations to wait until "the response period passed". On that day the adverse action notice is already late (ECOA-NOTICE-TIMING-COUNTEROFFER is `not_satisfied` from day 91). The message of ECOA-NOTICE-CONTENT says "No adverse action" while ECOA-ADVERSE-ACTION is `unable_to_determine`.
- Evidence: P17 output: `ECOA-ADVERSE-ACTION: unable_to_determine :: The counteroffer's outcome is not yet determined (no express acceptance or use, and the 90-day period has not run).`; `ECOA-NOTICE-CONTENT: does_not_apply :: No adverse action: the 1002.9(a)(2) content requirements do not apply.`
- Fix: Specification: say that the adverse action notice is due on or before day 90 unless the applicant accepts or uses the credit. Code: change the two messages to name the last day ("the adverse action notice is due by <date> unless the applicant accepts"); for the open state use "adverse action is not established". Rename the pack key to `counteroffer_notice_days`. Catalog: lines 9 and 131.

### ECOA-F11 The referral text says "the record does not show" for a recorded violation
- Severity / dimension / confidence: S3 / D / confirmed (probe).
- Regulation: 12 CFR 1002.5(d)(1), 1002.7(d)(1), 1002.6(b)(2)(i) (the three prohibitions; quotes as in the specification).
- Repository: `compliance_common/templates/catalog/ecoa.yaml:59`, `:67`, `:75` (`refer`); `:57`, `:65`, `:73` (`action`).
- What is wrong: the `refer` text of ECOA-MARITAL-INQUIRY, ECOA-SPOUSE-SIGNATURE and ECOA-AGE-PUBLIC-ASSISTANCE describes only a missing record. The loan-officer sheet uses it also for `not_satisfied`, where the record shows the violation. The `action` text for the same findings is only "Record ...". It names no corrective action.
- Evidence: probe "marital not_satisfied" (asked, individual unsecured, `community_property: false`; signature required, qualified alone, not joint; `age_use: other`). Loan-officer output: `"text": "The record does not show whether marital status was asked; compliance must check this."`, `"The record does not show if a spouse signature was required; ..."`, `"The record does not show how age or public-assistance income was used; ..."`.
- Fix: Catalog: write each `refer` for both cases, for example "The record shows a marital status inquiry that 1002.5(d)(1) does not permit, or the record of the inquiry is incomplete." Add the corrective part to `action` (release the signer, remove the question from the form, review the decision). File: `compliance_common/templates/catalog/ecoa.yaml`. Check: `trace_spec.py ecoa` and the template tests.

### ECOA-F12 Catalog requirement sentences are wrong for some outcomes
- Severity / dimension / confidence: S3 / D / confirmed (probe) for the first item; likely for the others.
- Regulation: 12 CFR 1002.9(a)(3)(ii)(A): "Notify the applicant, within a reasonable time, orally or in writing, of the action taken". 1002.9(f): "must be given to the primary applicant where one is readily apparent". 1002.9(a)(1)(i): notification is due for "approval of, counteroffer to, or adverse action". 1002.9(a)(2): "shall be in writing".
- Repository: `ecoa.yaml:24-25`, `:32`, `:48`, `:8`, `:121`.
- What is wrong:
  - ECOA-NOTICE-TIMING (`:24-25`): "within 30 days" and "the date the 30 days start". The same sentences are in the `review_required` finding for large business credit, where the text says "a reasonable time".
  - ECOA-NOTICE-CONTENT (`:32`): the sentence leaves out "in writing" and says "creditor" and "agency address" for "name and address". It is also the Requirement of a finding about a notice of incompleteness, which has other items (1002.9(c)(2)), and of the large-business finding.
  - ECOA-NOTICE-RECIPIENT (`:48`): "the notice goes to the primary applicant" leaves out "where one is readily apparent".
  - ECOA-ADVERSE-ACTION (`:8`): "Adverse action starts the notice duties of 1002.9". The duty to notify also applies to an approval and a counteroffer. The sentence cites the whole section and says that facts "must be recorded" with the basis `regulation`; the pinned text has no recording duty.
  - Field `notice.date**` (`:121`): "the date the 30 days start" is also the text for the 90-day rule.
- Evidence: examiner paragraph of the probe "large business" (100 words, at the limit): `Requirement: ECOA-NOTICE-TIMING, ...: The creditor must notify the applicant ... within 30 days of the trigger date. Condition: Business credit to a business with gross revenues over $1 million: notice is due within a reasonable time ... Action: Record the notice date and the date the 30 days start, or send the late notice.`
- Fix: Catalog: neutral requirement sentences ("within the period of 1002.9(a)(1), or within a reasonable time for business credit under 1002.9(a)(3)(ii)"); "in writing ... the name and address of the creditor ... of the agency"; "where one is readily apparent"; a requirement for ECOA-ADVERSE-ACTION that defines adverse action. File: `compliance_common/templates/catalog/ecoa.yaml`.

### ECOA-F13 Citations in wording that are not authorities of the rule, and duplicate or parent citations
- Severity / dimension / confidence: S3 / B and D / confirmed (comparison of the files).
- Regulation: the cited paragraphs are in the pinned files; the point is the authority list of each requirement.
- Repository and what is wrong:
  - `rules.py:96`: ECOA-NOTICE-TIMING message cites "1002.2(c)(2)(iv)/(v)". These are authorities of ECOA-ADVERSE-ACTION only.
  - `rules.py:134` and `:137`: ECOA-NOTICE-CONTENT message and missing-fact reason cite "1002.9(c)(1)". It is an authority of ECOA-NOTICE-TIMING only.
  - `rules.py:162`: ECOA-REASONS-SPECIFIC missing-fact reason cites "1002.9(a)(2)". The only authority is 1002.9(b)(2). 1002.9(a)(2)(i) ("A statement of specific reasons for the action taken; or") has no quote in the specification.
  - `rules.py:253`: ECOA-MARITAL-INQUIRY message cites "1002.13". No pinned source holds it. The applied issue "Citations in code-written wording with no authority" says that this citation is gone.
  - `specs/regimes/ecoa.md:226-228` and `ecoa.yaml:55`: the citation "12 CFR 1002.5(d)(1)" is there twice. Each examiner paragraph prints "12 CFR 1002.5(d)(1); 12 CFR 1002.5(d)(1)".
  - `specs/regimes/ecoa.md:254-255`: the cite "12 CFR 1002.7(d)" has the quote of (d)(1). `:286-287`: the cite "12 CFR 1002.6(b)(2)" has the quote of (b)(2)(i). `:66-67`: "12 CFR 1002.2(c)" is the heading. `:163-164`: 1002.9(a)(1) (the time rule) is an authority of the content rule. These parent cites make the cite lists longer and give no new text.
  - `rules.py:94` and `specs/regimes/ecoa.md:77`: `does_not_apply` for a withdrawal has no quote. The only pinned text on withdrawal is 1002.9(e), which is deferred. Confidence for this item: question.
- Evidence: `specs/regimes/ecoa.md` authority blocks against the message strings in `rules.py`.
- Fix: Specification: one authority for each cite; remove the duplicate (d)(1) (join the two sentences in one quote of at most 1500 characters); remove the parent cites or change the messages to cite the child paragraph; add the quote of 1002.9(a)(2)(i) to ECOA-REASONS-SPECIFIC; add 1002.9(c)(1) to ECOA-NOTICE-CONTENT; add 1002.2(c)(2)(iv) and (v) to ECOA-NOTICE-TIMING. Code: `rules.py:253` (no 1002.13). Then `check_regime_spec.py --export ecoa` and the catalog `cite` lines.

### ECOA-F14 The catalog has no entry for the missing fact `notice.date`, and two labels are wrong
- Severity / dimension / confidence: S3 / C and D / confirmed (probe `fields.py`).
- Regulation: 12 CFR 1002.9(a)(1)(iv) (the rule that reports the fact).
- Repository: `rules.py:119-121` (field name `notice.date`); `ecoa.yaml:117` (`notice.date**` needs one character or more after `notice.date`); `ecoa.yaml:102-106` (`spouse_signature.*`); `ecoa.yaml:147-151` (`incompleteness_notice.*`).
- What is wrong: ECOA-NOTICE-TIMING-COUNTEROFFER reports the missing fact `notice.date`. No catalog entry matches it. The loan-officer sheet shows the default text. `docs/regimes.md` says that the catalog has one entry for each fact that the evaluator can report as missing. `spouse_signature.required` gets the label "who signed and why". `incompleteness_notice.sent` gets "has this element: sent". The entries for `notice.date**` and `counteroffer.notice_date**` name the rule ECOA-NOTICE-TIMING only, so a missing date of the 90-day rule is not joined to its finding.
- Evidence: `fields.py` output: `'notice.date' rule='' label='an item in the record' why='A reviewer must check this item in the record.'`. Loan-officer output for a declined counteroffer with no notice date: `"field": "notice.date", "label": "an item in the record", "rule_ids": []`.
- Fix: Catalog: add `notice.date` (exact) for ECOA-NOTICE-TIMING-COUNTEROFFER; add `spouse_signature.required` and `incompleteness_notice.sent` with their own labels. Code (with ECOA-F05): one field name for each missing fact. Add a test that resolves each field name that `rules.py` can report.

### ECOA-F15 The scope note does not state the real limits of the evaluator
- Severity / dimension / confidence: S3 / D / likely.
- Regulation: the duties that the evaluator does not decide: 1002.5(b), (c), (d)(2), (d)(3); 1002.6(b)(1), (3) to (9); 1002.7(a) to (c), (e), (d)(2), (3), (5), (6); 1002.9(a)(3)(i), (e), (g) (all in the pinned files); 1002.4, 1002.12, 1002.14, Appendix A (not pinned; from knowledge).
- Repository: `compliance_mcp/ecoa/regime.yaml:5`; `specs/regimes/ecoa.md:28-34`.
- What is wrong: the scope note names discrimination, true reasons, policy exceptions, statistical patterns and VMI. It does not say that the evaluator tests only the notifications, one inquiry rule, one signature rule and one evaluation rule. A reader of "Compliant" under the title "Equal Credit Opportunity Act (Regulation B)" cannot see that most duties of 1002.5 to 1002.7 are not tested, that the small-business rules of 1002.9(a)(3)(i) are not applied, that a primary applicant is assumed to be apparent, and that the copy-of-appraisal duty (1002.14) is in no regime.
- Evidence: comparison of `regime.yaml:5` with the issue file (15 deferred entries) and the coverage table.
- Fix: `regime.yaml` `scope_note`: add one sentence, for example "It tests the notifications of 1002.9, the marital status inquiry of 1002.5(d)(1), the signature rule of 1002.7(d)(1) and (4) and the age and public assistance rule of 1002.6(b)(2). It does not test the other duties of 12 CFR part 1002." Specification "Out of scope": name 1002.4(d), 1002.12, 1002.14 and Appendix A in the line about other sections.

### ECOA-F16 The message states an owner decision as the definition of the regulation
- Severity / dimension / confidence: S3 / D / question.
- Regulation: 12 CFR 1002.9(c)(2), `12-cfr-1002-9.xml`: "The creditor shall have no further obligation under this section if the applicant fails to respond within the designated time period." 1002.2(c) does not name a closed incomplete application.
- Repository: `rules.py:337-339` ("Decision 'closed_incomplete' is adverse action as defined in 1002.2(c)."); issue "ECOA-ADVERSE-ACTION incomplete application" (applied; "The text does not say whether that closing is adverse action"; owner decision of 2026-12-10); the mark V of ECOA-ADVERSE-ACTION.
- What is wrong: the issue file records that the text is silent and that the owner decided. The message tells the examiner that the regulation defines it. No finding on the decision; the finding is the wording and the missing note in the requirement.
- Evidence: P18 output: `ECOA-ADVERSE-ACTION: applies :: Decision 'closed_incomplete' is adverse action as defined in 1002.2(c).`
- Fix: Specification: add the sentence "This is the reading of the institution (owner decision 2026-12-10); counsel must confirm it" to ECOA-ADVERSE-ACTION. Code: message "An application closed as incomplete is treated as a refusal to grant credit (1002.2(c)(1)(i))."

### ECOA-F17 Test gaps
- Severity / dimension / confidence: S4 / E / confirmed (reading of the test file).
- Regulation: as for each rule.
- Repository: `tests/test_ecoa_evaluator.py`.
- What is wrong: boundaries that have a test: 30 days for an approval, an existing account and an incomplete application; 90 days for the notice and for the open counteroffer; 150 and 151 applications; the review date for a notice that was not sent. No test for:
  - the 30-day boundary of the counteroffer notification (ECOA-NOTICE-TIMING with `counteroffer.notice_date` on day 30 and day 31);
  - `closed_incomplete` with an action notice, and with both notices (ECOA-F03, ECOA-F04);
  - a denial with no completed-application date (ECOA-F05);
  - `business_credit: true` with `business_revenue_over_1m` false or not recorded;
  - large business credit with an approval (`ECOA-NOTICE-CONTENT` `does_not_apply`);
  - `community_property: false` recorded, and `terms_valid: false` in a community property case;
  - `age_use` `credit_scoring_non_negative` and `judgmental_pertinent_element`;
  - the recipient rule with an action notice and a counteroffer notice in one case;
  - `creditor_applications_prior_year: 0`.
  Tests that expect an answer that this report questions: line 48-50 (ECOA-F01), line 125 (ECOA-F02), line 137 (deferred issue "ECOA-SPOUSE-SIGNATURE additional party"), line 32-35 (Compliant with `joint_application` not recorded; deferred issue "ECOA-NOTICE-RECIPIENT facts").
- Evidence: the list of test methods and their inputs.
- Fix: add the cases with the steps that change each rule.

### ECOA-F18 Notes on the record and the pack
- Severity / dimension / confidence: S4 / C and D / confirmed (probe or reading).
- Regulation: not applicable.
- Repository and notes:
  - `rules.py:322`: `facts_used` holds only `decision_type`. No date, notice fact or revenue fact is in it (P19 output: `facts_used: [{"field": "decision_type", "value": "denied"}]`). An examiner cannot see from the record which facts gave `satisfied`.
  - `rules.py:316`: `evaluation_date` of the record is the application date, not the review date (P1: `evaluation_date: 2024-03-01`, review date 2024-03-10).
  - `pack/thresholds.yaml:4` and `pack/manifest.yaml` (`pack-ecoa-thresholds`): type `institution_policy` for numbers that `specs/regimes/ecoa.md:26` calls regulatory.
  - `pack/thresholds.yaml:8`: `reasons_request_days: 60` is not used (the issue file says so).
  - `rules.py:331`: "90-day" is fixed text; the number comes from the pack in the comparison.
  - `specs/regimes/ecoa.md:214` against `rules.py:253` and `ecoa.yaml:57`: the code and the catalog limit `asked` to "the credit decision process". The specification does not say this and does not quote 1002.5(a)(2) ("Notwithstanding paragraphs (b) through (d) ... a creditor shall request information for monitoring purposes as required by § 1002.13").
  - 1002.2(e): for 1002.7(d), "applicant" includes guarantors and sureties. The signature rule does not quote it.
  - P18: a joint application that got only a notice of incompleteness has no ECOA-NOTICE-RECIPIENT result. 1002.9(f) says "notification". Question for counsel: does (f) apply to a notice of incompleteness?
  - The sample `ecoa_case` and each test use dates of 2024 against text pinned at 2026-10-07. The quoted paragraphs are the same in the two texts (see "Checks run").
  - The prompt body (`prompts/ecoa.md:30-45`) has no defect that I found. It names no term against its definition and cites nothing.
- Fix: record the facts that each rule read in `facts_used`; use the review date as `evaluation_date` when it is recorded; add the definition of `asked` to the specification.

## Known issues review

| Deferred entry | Class | Reason |
| --- | --- | --- |
| ECOA-NOTICE-CONTENT small business exceptions | 3 | 1002.2(g) makes agricultural credit business credit, so 1002.9(a)(3)(i)(A) to (C) is the usual case of an ACA; the evaluator gives `not_satisfied` for an oral statement of action that (A) permits (P5: "missing: a written notice", Non-Compliant), and a `business_revenue_over_1m` that is not recorded is read as "not over" (P5b). |
| ECOA-NOTICE-CONTENT and ECOA-NOTICE-TIMING trade credit and factoring | 2 | The text is clear: these credit types use 1002.9(a)(3)(ii); add one fact, or an out-of-scope line if the institution confirms that it does not offer them. |
| ECOA-NOTICE-RECIPIENT facts | 3 | A `joint_application` that is not recorded gives no rule result and the record can be Compliant (P19); that is compliance from silence. Not recorded must give `unable_to_determine`. |
| ECOA-SPOUSE-SIGNATURE state law flag | 3 | The flag alone gives `does_not_apply` and Compliant (P6b), with no fact that the credit is secured and no fact for the instrument; 1002.7(d)(4) permits the signature only for secured credit and only on the instrument that makes the security available. |
| ECOA-SPOUSE-SIGNATURE additional party | 3 | `satisfied` when the applicant did not qualify alone (P6), but 1002.7(d)(5) says "the creditor shall not require that the spouse be the additional party"; the fact is absent, so the outcome must be `unable_to_determine`. |
| ECOA-NOTICE-TIMING withdrawal of an approved application | 2 | 1002.9(e) is clear: no notification is due when the parties expected an inquiry and the applicant did not inquire in 30 days; add one fact that gives `does_not_apply`. Today P8 gives `not_satisfied`. |
| ECOA third-party applications | 1 | The institution must say if it receives applications through third parties; then 1002.9(g) can become a rule. |
| ECOA statement of reasons on request | 2 | 1002.9(a)(2)(ii) and (a)(3)(ii)(B) give the terms (statement within 30 days of a request made within 60 days; written request for large business); it needs the request date and the statement date. The content of the disclosure is ECOA-F06. |
| ECOA oral request for information | 3 | The receipt date is not always the stricter reading: 1002.9(c)(1) applies only to "matters that an applicant can complete", and (a)(1)(ii) starts at the adverse action. The evaluator contradicts itself on this path (ECOA-F03, P24). |
| ECOA account action exclusions | 2 | 1002.2(c)(2)(i) to (iii) and (c)(1)(iii) are clear; add decision types or facts. Low priority at origination. |
| ECOA information requests not decided | 1 | A scope decision for the owner (four prohibitions of 1002.5 about the application form). Until then the scope note must say it (ECOA-F15). |
| ECOA evaluation duties not decided | 1 | A scope decision for the owner (1002.6(b)(1), (3) to (9)). Same condition. |
| ECOA credit extension duties not decided | 1 | A scope decision for the owner (1002.7(a) to (c), (e)). Same condition. |
| ECOA-NOTICE-TIMING counteroffer notice not sent | 3 | The input cannot record that no counteroffer notice was sent; one year later the outcome is still `unable_to_determine` (P21). Add `counteroffer.notice_sent` and use the not-sent logic of `_deadline_rule`. |
| ECOA loan origination pointers | 1 | The owner must supply the text of the loan origination IDs. |

## Narrative facts

- Messages: `rules.py` has 41 message templates for the 9 rules. 6 carry a value of the case (the decision type, the dates of the two deadline messages, the list of absent content items in two messages, the name of the use that is not permitted). 35 are fixed sentences.
- Rules with ONE fixed sentence for each outcome: 2 of 9. ECOA-REASONS-SPECIFIC (`rules.py:166-167`) and ECOA-NOTICE-RECIPIENT (`rules.py:236-237`). Their "Condition" repeats the "Requirement" for `satisfied`, `not_satisfied` and `unable_to_determine` (see the examiner paragraphs in `probe.out`).
- Other finding messages that restate the rule and not the record: ECOA-MARITAL-INQUIRY `not_satisfied` (`rules.py:255`, `:257`), ECOA-SPOUSE-SIGNATURE `not_satisfied` (`rules.py:286`). The messages "Some notice-content facts are not recorded." (`rules.py:205`) and "Some incompleteness-notice elements are not recorded." (`rules.py:149`) do not name the facts. The deadline message for a missing date (`rules.py:84`) does not say which date is missing.
- Rules whose messages vary with the facts: ECOA-NOTICE-TIMING and ECOA-NOTICE-TIMING-COUNTEROFFER (dates), ECOA-NOTICE-CONTENT (absent items), ECOA-AGE-PUBLIC-ASSISTANCE (which use), ECOA-ADVERSE-ACTION (decision type).
- Longest `cite` lists in the catalog: ECOA-NOTICE-CONTENT 7 citations (`ecoa.yaml:31`), ECOA-ADVERSE-ACTION 6 (`:7`), ECOA-NOTICE-TIMING 6 (`:23`). Next is ECOA-AGE-PUBLIC-ASSISTANCE with 5. Parent citations that repeat a child are in each of these lists (ECOA-F13). The large-business paragraph of ECOA-NOTICE-TIMING has 100 words, which is the limit of the regime; 18 of them are the cite list.
- Long requirement sentences: none. Each catalog `requirement` is one sentence. The longest are ECOA-MARITAL-INQUIRY (22 words) and ECOA-ADVERSE-ACTION (20 words).
- `facts_used` has one entry (`decision_type`) in each record, so the narrator has no facts to say what the record showed for a `satisfied` rule (ECOA-F18).
- The `action` of three rules is only "Record ..." also for a recorded violation (ECOA-F11).

## Proposed plan steps

1. Specification: notice not due yet. Findings ECOA-F01. Files: `specs/regimes/ecoa.md` (ECOA-NOTICE-CONTENT outcomes, `revision` 4), `specs/regimes/issues/ecoa.md` (new entry, status `open`). Check: `python3 scripts/check_regime_spec.py ecoa`.
2. Specification: incomplete applications. Findings ECOA-F03, ECOA-F04, ECOA-F05, ECOA-F16; deferred issue "ECOA oral request for information". Files: `specs/regimes/ecoa.md` (ECOA-NOTICE-TIMING and ECOA-NOTICE-CONTENT text, the quote of 1002.2(f), the note on the owner decision), `specs/regimes/issues/ecoa.md` (the open question on the start date for counsel), `compliance_mcp/ecoa/pack/authorities.yaml` by `check_regime_spec.py --export ecoa`, the `cite` lines of `compliance_common/templates/catalog/ecoa.yaml`. Check: `check_regime_spec.py ecoa` and `PYTHONPATH=tests python3 scripts/trace_spec.py ecoa`.
3. Specification: marital status inquiry. Findings ECOA-F02, ECOA-F18 (definition of `asked`). Files: `specs/regimes/ecoa.md`, `specs/regimes/issues/ecoa.md`. Check: `check_regime_spec.py ecoa`.
4. Specification: new facts for the disclosure of the right to reasons, joint intent and the age proviso. Findings ECOA-F06, ECOA-F07, ECOA-F08. Files: `specs/regimes/ecoa.md`, `specs/regimes/issues/ecoa.md`, export of `authorities.yaml`, catalog `cite` lines. Check: `check_regime_spec.py ecoa`, `trace_spec.py ecoa`.
5. Specification: classification section, 90-day wording, clean authority lists. Findings ECOA-F09, ECOA-F10, ECOA-F13. Files: `specs/regimes/ecoa.md`, export of `authorities.yaml`, catalog `cite` lines. Check: `check_regime_spec.py ecoa`, `trace_spec.py ecoa`.
6. Specification: the deferred issues of class 3. Small business exceptions (1002.9(a)(3)(i), with the quote of 1002.2(g)), recipient facts, signature state-law flag and additional party, counteroffer notice not sent. Files: `specs/regimes/ecoa.md`, `specs/regimes/issues/ecoa.md` (status of the six entries), export of `authorities.yaml`, catalog `cite` lines. Check: `check_regime_spec.py ecoa`.
7. Evaluator and tests: notice not due yet. Findings ECOA-F01. Files: `compliance_mcp/ecoa/rules.py` (`_content`, `_incompleteness_content`, `_deadline_rule`), `tests/test_ecoa_evaluator.py` (change `test_no_notice_at_all_on_a_denial`; add P1, P1b, P1c, P1d). Check: `PYTHONPATH=tests python3 -m unittest tests.test_ecoa_evaluator`.
8. Evaluator and tests: incomplete applications. Findings ECOA-F03, ECOA-F04, ECOA-F05. Files: `rules.py` (`_timing`, `_content`), `pack/input.schema.json` (`incompleteness_notice.applicant_responded`), tests (P4, P20, P23, P24). Check: the unit tests and `trace_spec.py ecoa`.
9. Evaluator and tests: marital status inquiry. Finding ECOA-F02. Files: `rules.py` (`_marital`), tests (line 125 and new cases), catalog field entry `marital_status_inquiry.community_property`. Check: the unit tests.
10. Evaluator, schema and tests: disclosure content, joint intent, age proviso. Findings ECOA-F06, ECOA-F07, ECOA-F08. Files: `rules.py`, `pack/input.schema.json`, tests, catalog field entries. Check: the unit tests and `trace_spec.py ecoa`.
11. Evaluator and tests: classification, status and messages. Findings ECOA-F09, ECOA-F10, ECOA-F16, ECOA-F18 (`facts_used`, `evaluation_date`). Files: `rules.py`, `pack/thresholds.yaml` (key name), `pack/decision-record.schema.json` if a classification changes, tests (P3, P17). Check: the unit tests.
12. Evaluator, schema and tests: small business exceptions. Deferred issue "ECOA-NOTICE-CONTENT small business exceptions". Files: `rules.py`, `pack/input.schema.json` (facts for the oral statement of action, the disclosure at application, the telephone application; `business_revenue_over_1m` not recorded gives `unable_to_determine`), tests (P5, P5b). Check: the unit tests and `trace_spec.py ecoa`.
13. Evaluator, schema and tests: recipient, signature and counteroffer facts. Deferred issues "ECOA-NOTICE-RECIPIENT facts", "ECOA-SPOUSE-SIGNATURE state law flag", "ECOA-SPOUSE-SIGNATURE additional party", "ECOA-NOTICE-TIMING counteroffer notice not sent". Files: `rules.py`, `pack/input.schema.json`, tests (P6, P6b, P19, P21), `sample_loan.json` (`ecoa_case`) if a new fact is required. Check: the unit tests and the every-regime test loan.
14. Tests: the boundaries of ECOA-F17 that the steps above did not add. File: `tests/test_ecoa_evaluator.py`. Check: the unit tests.
15. Catalog: wording and field entries. Findings ECOA-F11, ECOA-F12, ECOA-F14. File: `compliance_common/templates/catalog/ecoa.yaml`; a test that resolves each missing-fact name of `rules.py`. Check: `trace_spec.py ecoa` and the template tests.
16. Scope note and out-of-scope lines. Finding ECOA-F15. Files: `compliance_mcp/ecoa/regime.yaml`, `specs/regimes/ecoa.md` ("Out of scope"). Check: `check_regime_spec.py ecoa`.
17. Prompt: no change to the body is necessary. If step 16 changes the scope sentence, build the body again and run `python3 -m builders.build verify-prompts`.
