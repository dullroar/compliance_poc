---
gist: "Read me when: you work on a finding of the regulation audit of the regime `trid` (2026-12-11), or you review what the audit found."
---

> Audit record of 2026-12-11, model Claude Fable 5.2 at high effort, read-only. It is the reading of a model, not a legal review. `<audit work folder>` is the work folder of the auditor: the probe scripts and the fetched regulation text are not kept in the repository. Each probe input and output that a finding needs is in the finding. The brief of the audit is [audit-brief.md](../audit-brief.md).

# Audit: trid (Regulation Z coverage and the timing of the integrated disclosures), specification revision 3
Auditor: Claude Fable 5.2, effort high, 2026-12-11. Method: brief of 2026-12-11.

## Verdict

NEEDS WORK. 17 findings: 4 of S1, 4 of S2, 7 of S3, 2 of S4. Three matter most. (1) The receipt rule is absolute: the case cannot record evidence that the consumer received a disclosure earlier than the three-day presumption, so an emailed Closing Disclosure that the consumer acknowledged the same day gives `not_satisfied` and "Non-Compliant" (TRID-F01). (2) The ten percent baseline keeps the estimate of a service that was not performed, so an excess can show as `satisfied` and "Compliant" (TRID-F02). (3) The default creditor open days count legal public holidays as open days, so a Loan Estimate that was delivered on the true third business day after a holiday gives `not_satisfied` and "Non-Compliant" (TRID-F03). F01, F02 and F06 rest on the official interpretations (Supplement I to part 1026). The pack does not pin them. I fetched them. On the pinned text alone the code agrees with the specification for these three. Three deferred issues are in class 3.

The timing arithmetic of the pinned text is correct. I checked each count (third creditor business day, seventh and third specific business day, three-day receipt, 60 calendar days, 10 percent) against the text and against the examples of the commentary. All boundaries use the right operator.

## Checks run

- `.venv/bin/python scripts/check_regime_spec.py trid`: `ok trid: 10 requirements`.
- `.venv/bin/python scripts/trace_spec.py trid`: `ok trid: 10 requirements traced (stage code)`.
- `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_trid_evaluator`: 37 tests, OK.
- Probe script `<audit work folder>/probe/trid/probe1.py` (20 cases, run with the repository `.venv`): outputs are in the findings.
- eCFR title list (`/api/versioner/v1/titles.json`): title 12 `up_to_date_as_of` 2026-12-09.
- eCFR 12 CFR 1026.2 as of 2026-12-09: byte-identical to the pin (`diff -q`, no difference).
- eCFR 12 CFR 1026.19 as of 2026-12-09: full text not fetched (HTTP 429 twice; I did not loop). The eCFR version list for the section was fetched: the last version is 2018-06-01. The pin of 2026-10-07 is therefore the current text. Not verified by a full-text diff.
- eCFR 12 CFR 1026.3 as of 2026-12-09: fetched (not pinned). Used in TRID-F05.
- eCFR 12 CFR 1026.22: not fetched (HTTP 429). Not verified against current text.
- Official interpretations of 1026.19, 1026.2 and 1026.3 (consumerfinance.gov, `rules-policy/regulations/1026/interp-19`, `interp-2`, `interp-3`): fetched on 2026-12-11 and read as plain text. The pack does not pin them. Each use below says "commentary, fetched, not pinned".
- Annual numbers: this regime has none. The numbers 3, 7, 3, 3, 60 and 0.10 of `thresholds.yaml` match the pinned text. The holiday rules of `calendar.yaml` give the right dates for 2024 (sample loan) and 2026 (tests).

## Coverage table

| Paragraph of the pinned text | Requirement, issue heading, out of scope, or GAP |
| --- | --- |
| 1026.19(a) reverse mortgage disclosures | out of scope (line 41 of the specification) |
| 1026.19(b) to (d) variable-rate disclosures | out of scope (line 41) |
| 1026.19(e)(1)(i) duty to give the Loan Estimate; coverage | TRID-SCOPE; TRID-LE-3DAY (`unable_to_determine` when no delivery is recorded) |
| 1026.19(e)(1)(ii) mortgage broker | issue "TRID other duties" |
| 1026.19(e)(1)(iii)(A) third business day | TRID-LE-3DAY |
| 1026.19(e)(1)(iii)(B) seventh business day | TRID-LE-7DAY |
| 1026.19(e)(1)(iii)(C) timeshare | TRID-LE-7DAY |
| 1026.19(e)(1)(iv) receipt of early disclosures | TRID-LE-7DAY (waiver test); see TRID-F01 |
| 1026.19(e)(1)(v) waiver; "Printed forms for this purpose are prohibited" | TRID-LE-7DAY; the printed-form sentence is not in the definition of the waiver fact (TRID-F14) |
| 1026.19(e)(1)(vi) shopping, written list | out of scope (line 39); issue "TRID other duties" |
| 1026.19(e)(2)(i) to (iii) fees, written estimates, verification documents | out of scope (line 39); issue "TRID other duties" |
| 1026.19(e)(3)(i) general rule | TRID-TOLERANCE |
| 1026.19(e)(3)(ii) ten percent group | TRID-TOLERANCE; see TRID-F02 |
| 1026.19(e)(3)(iii) charges with no fixed limit | TRID-TOLERANCE (not tested); issue "TRID charges of (e)(3)(iii)" |
| 1026.19(e)(3)(iv)(A) changed circumstance | TRID-TOLERANCE |
| 1026.19(e)(3)(iv)(B) to (F) other reasons | TRID-TOLERANCE (reason is a fact); issue "TRID reasons for a revised estimate" |
| 1026.19(e)(3)(iv)(D), second sentence: revised disclosure within three business days of the rate lock | no line names it. The out-of-scope line cites only (e)(4). See TRID-F17 |
| 1026.19(e)(4)(i) and (ii) revised disclosures | out of scope (line 38); issue "TRID revised Loan Estimates" |
| 1026.19(f)(1)(i) duty to give the Closing Disclosure | TRID-SCOPE; TRID-CD-3DAY |
| 1026.19(f)(1)(ii)(A) three business days | TRID-CD-3DAY |
| 1026.19(f)(1)(ii)(B) timeshare | TRID-CD-3DAY |
| 1026.19(f)(1)(iii) receipt | TRID-CD-3DAY; used without citation by TRID-CD-REVISED-3DAY and TRID-CD-CORRECTED (TRID-F13); see TRID-F01 |
| 1026.19(f)(1)(iv) waiver | TRID-CD-3DAY; TRID-CD-REVISED-3DAY |
| 1026.19(f)(1)(v) settlement agent | no line names it. No duty of its own for one file (TRID-F17) |
| 1026.19(f)(2)(i) corrected disclosures at or before consummation | TRID-CD-CORRECTED; see TRID-F08 |
| 1026.19(f)(2)(i) inspection on the business day before consummation | issue "TRID other duties" |
| 1026.19(f)(2)(ii) new waiting period | TRID-CD-REVISED-3DAY; see TRID-F08 |
| 1026.19(f)(2)(iii), (iv) changes after consummation, clerical errors | out of scope (line 40) |
| 1026.19(f)(2)(v) refund and corrected disclosures in 60 days | TRID-TOLERANCE; see TRID-F04 |
| 1026.19(f)(3) actual charge, average charge | out of scope (line 40); issue "TRID other duties" |
| 1026.19(f)(4) seller | out of scope (line 40) |
| 1026.19(f)(5) no fee for the disclosures | issue "TRID other duties" |
| 1026.19(g) special information booklet | out of scope (line 40) |
| 1026.2(a)(3)(ii) application (six items) | TRID-LE-3DAY (authority). The schema does not say that the date is the date of the sixth item (TRID-F17) |
| 1026.2(a)(6) business day, both definitions | TRID-LE-3DAY, TRID-LE-7DAY, TRID-CD-3DAY, TRID-CREDITOR-OPEN-DAYS, TRID-HOLIDAY-CALENDAR; see TRID-F03 |
| 1026.2(a)(10), (a)(20) closed-end and open-end credit | TRID-SCOPE (fact `closed_end`; no quote) |
| 1026.2(a)(11) consumer is a natural person | GAP (TRID-F05) |
| 1026.2(a)(12) consumer credit | TRID-SCOPE |
| 1026.2(a)(13) consummation | used by each timing rule; no quote; the catalog says "closing" (TRID-F11) |
| 1026.2(a)(17) creditor (regularly extends consumer credit) | GAP (TRID-F05) |
| 1026.2(a)(25) security interest (not one "that arises solely by operation of law" for 1026.19(e) and (f)) | GAP, small (TRID-F05) |
| Not pinned: 12 CFR 1026.3(a), (h) exemptions | GAP (TRID-F05); fetched |
| Not pinned: Supplement I comments to 1026.19 and 1026.2(a)(6) | out of scope (line 42), but three comments change results: TRID-F01, TRID-F02, TRID-F06 |
| Not pinned: 12 CFR 1026.22, 5 U.S.C. 6103(a) | issue "TRID text that is not pinned" |

## Findings

### TRID-F01 The receipt presumption is absolute; the case cannot record evidence of earlier receipt

- Severity / dimension / confidence: S1 / A and B / confirmed (fetched commentary and probe). The commentary is not pinned. On the pinned text alone the code is a literal reading.
- Regulation: 12 CFR 1026.19(f)(1)(iii), `12-cfr-1026-19.xml`: "the consumer is considered to have received the disclosures three business days after they are delivered or placed in the mail." Supplement I, comment 19(f)(1)(iii)-1 (fetched, not pinned): "The creditor may, alternatively, rely on evidence that the consumer received the disclosures earlier than three business days after mailing." Comment 19(f)(1)(iii)-2: "The creditor may, alternatively, rely on evidence that the consumer received the emailed disclosures earlier after delivery." Comment 19(e)(1)(iv)-2 gives the example: an email at 1 p.m., an acknowledgement at 5 p.m., "the creditor could demonstrate that the disclosures were received on the same day." Comment 19(f)(1)(ii)-2 says that email delivery on Monday satisfies a Thursday consummation "provided that the creditor obtains evidence that the consumer received the emailed disclosures on Monday."
- Repository: `specs/regimes/trid.md:27` ("A disclosure that is delivered in another way is received three specific business days after it is delivered or placed in the mail."); `compliance_mcp/trid/rules.py:64-68` (`receipt`); `compliance_mcp/trid/pack/input.schema.json:94-130` (no receipt fact; `additionalProperties: false`); `README.md:166-168`.
- What is wrong: The text says "is considered". The specification says "is received". The commentary lets the creditor rely on evidence of earlier receipt. The schema has no fact for it. Electronic delivery with an acknowledgement is the usual method. For it the evaluator reports a violation that the commentary says does not exist. The defect touches TRID-CD-3DAY, TRID-CD-REVISED-3DAY, TRID-CD-CORRECTED and each waiver test.
- Evidence: Probe P2a. Base test case, consummation Friday 2026-06-12, `closing_disclosure = {delivery_date: 2026-06-08, delivery_method: electronic}`. Output: `TRID-CD-3DAY: not_satisfied | Closing Disclosure received 2026-06-11; must be received on or before 2026-06-09`, result "Non-Compliant". With evidence of receipt on Monday 2026-06-08 the commentary gives compliance. Probe P2b adds `receipt_date: 2026-06-08`: `VALIDATION ERROR ... Additional properties are not allowed ('receipt_date' was unexpected)`.
- Fix: (1) Pin the comments to 1026.19(e)(1)(iv), (f)(1)(ii) and (f)(1)(iii) in the pack. (2) Specification, Scope: write "is considered to have received"; add that a recorded receipt date with recorded evidence replaces the presumption when it is earlier; add the comments as authorities of TRID-LE-7DAY, TRID-CD-3DAY, TRID-CD-REVISED-3DAY and TRID-CD-CORRECTED. (3) Schema: optional `receipt_date` and `receipt_evidence_documented` in `loan_estimate`, `closing_disclosure` and `revised_closing_disclosure`. (4) `rules.py` `receipt`: use the recorded date only when the evidence flag is true and the date is not before the delivery date. (5) Tests: acknowledged email on the limit date gives `satisfied`; a receipt date without the evidence flag keeps the presumption. (6) Catalog: action text of TRID-CD-3DAY names the evidence of receipt. (7) `README.md` line 167.

### TRID-F02 The ten percent baseline keeps the estimate of a service that was not performed

- Severity / dimension / confidence: S1 / A and B / confirmed (fetched commentary and probe). The commentary is not pinned.
- Regulation: 12 CFR 1026.19(e)(3)(ii)(A), `12-cfr-1026-19.xml`: "The aggregate amount of charges for third-party services and recording fees paid by or imposed on the consumer does not exceed the aggregate amount of such charges disclosed under paragraph (e)(1)(i) of this section by more than 10 percent;". Supplement I, comment 19(e)(3)(ii)-5 (fetched, not pinned): "the aggregate amount of estimated charges must reflect charges for services that are actually performed." Its example removes a $100 pest inspection estimate from the disclosed total when no inspection was obtained.
- Repository: `specs/regimes/trid.md:257`; `compliance_mcp/trid/rules.py:206-208` (`ten_base += baseline` for each charge of the group); `input.schema.json:157-219` (no fact for a service that was not performed).
- What is wrong: A charge of the ten percent group with an estimate and an actual amount of 0 adds its estimate to the baseline. The baseline is too high. An excess of the other charges can show as no excess.
- Evidence: Probe P3. Charges: `pest` (ten percent, shoppable, disclosed 500, actual 0) and `title` (ten percent, shoppable, disclosed 1000, actual 1500). Output: `TRID-TOLERANCE: satisfied | Charges are within the zero and 10% tolerances`, `ten_percent_baseline: 1500`, `ten_percent_allowed: 1650.0`, `ten_percent_actual: 1500`, result "Compliant". With the comment: baseline 1000, limit 1100, actual 1500, excess 400.
- Fix: (1) Pin comment 19(e)(3)(ii)-5. (2) Specification, TRID-TOLERANCE: "The disclosed total of the ten percent group holds only the estimates of services that were performed." Add the comment as an authority. (3) Schema: optional boolean `service_performed` on a charge. (4) `rules.py` `_excess`: leave a ten percent charge with `service_performed: false` out of `ten_base`. When the fact is not recorded and `actual_amount` is 0, test both cases; give `unable_to_determine` when the result changes (same pattern as the group facts). (5) Tests for each branch. (6) Catalog field entry for the new missing fact.

### TRID-F03 The default creditor open days count legal public holidays as open days; `creditor_closed_dates` is not in the specification

- Severity / dimension / confidence: S1 / B and C / confirmed (probe).
- Regulation: 12 CFR 1026.2(a)(6), `12-cfr-1026-2.xml`: "Business day means a day on which the creditor's offices are open to the public for carrying on substantially all of its business functions." 12 CFR 1026.19(e)(1)(iii)(A): "not later than the third business day after the creditor receives the consumer's application".
- Repository: `specs/regimes/trid.md:61-76` (TRID-CREDITOR-OPEN-DAYS names only the weekdays and the Saturday case); `compliance_mcp/trid/rules.py:59-62` (open weekdays, minus `creditor_closed_dates`); `input.schema.json:61-67`; `thresholds.yaml:17`.
- What is wrong: With the default, each Monday to Friday is a business day, also a legal public holiday on which the offices are closed. The deadline is then one day early. The evaluator gives a firm `not_satisfied` and "Non-Compliant" from a demonstration default. The code reads the fact `creditor_closed_dates`. The specification, the catalog and the tests do not name it. The owner decision of 2026-12-10 covers the Saturday direction (later deadline) only. The message of TRID-CREDITOR-OPEN-DAYS does not say that holidays count as open days.
- Evidence: Probe P1a. Application Friday 2026-05-22, Loan Estimate in person Thursday 2026-05-28, no open days supplied. Memorial Day is Monday 2026-05-25. Output: `TRID-LE-3DAY: not_satisfied | Loan Estimate delivered 2026-05-28; due by 2026-05-27`, result "Non-Compliant". Probe P1b adds `creditor_closed_dates: ["2026-05-25"]`: `TRID-LE-3DAY: satisfied | ... due by 2026-05-28`, result "Compliant".
- Fix: (1) Specification, TRID-CREDITOR-OPEN-DAYS: name the fact `creditor_closed_dates`; state what the default does with holidays. Recommended rule: when the closed dates are not recorded and a holiday of the pack calendar, or the weekday on which it is observed, is inside the three-day count, the evaluator computes the deadline both ways; when the outcome changes, TRID-LE-3DAY gives `unable_to_determine` with the missing fact `creditor_closed_dates`. The owner can instead choose to make the pack holidays closed dates by default; record that as a policy value. (2) `rules.py`: implement it; the message of TRID-CREDITOR-OPEN-DAYS states how holidays were counted. (3) Tests: the probe cases; a closed date that is supplied. (4) Catalog: field entry `creditor_closed_dates`; the action of TRID-CREDITOR-OPEN-DAYS says "open to the public for carrying on substantially all of its business functions". (5) Schema: descriptions for `creditor_open_days` and `creditor_closed_dates`.

### TRID-F04 An excess whose cure failed on the record stays "Potential Issue"

- Severity / dimension / confidence: S1 / C / confirmed (probe). The rule outcome is right (`not_satisfied`). The compliance result is understated. It is not a false pass.
- Regulation: 12 CFR 1026.19(f)(2)(v), `12-cfr-1026-19.xml`: "the creditor complies with paragraph (e)(1)(i) of this section if the creditor refunds the excess to the consumer no later than 60 days after consummation, and the creditor complies with paragraph (f)(1)(i) of this section if the creditor delivers or places in the mail corrected disclosures that reflect such refund no later than 60 days after consummation."
- Repository: `compliance_mcp/trid/rules.py:341-344` (Non-Compliant only when `review_date` is after the cure date); `specs/regimes/trid.md` (no line names `review_date` or the compliance result); `sample_loan.json` `trid_case` (no `review_date`); issue "TRID-TOLERANCE excess inside the cure period".
- What is wrong: The result depends only on `review_date`. (a) A refund date or a corrected-disclosure date after day 60 proves that the cure period ended without a cure. The result is still "Potential Issue". (b) A case with no `review_date` can never be "Non-Compliant" for an excess, however old the loan is. The sample loan of 2024 has no `review_date`. (c) The specification does not name `review_date` or this mapping, so the code leads here.
- Evidence: Base case with one zero tolerance charge 1000 to 1100, consummation 2026-06-12, cure date 2026-08-11. Probe P5a: `tolerance_refund = {amount: 100, date: 2026-08-12, corrected_disclosure_delivery_date: 2026-08-12}`: `TRID-TOLERANCE: not_satisfied`, result "Potential Issue". Probe P5b: refund 2026-07-01, corrected disclosures 2026-08-12: `not_satisfied`, "Potential Issue". Probe P5c: no refund, no `review_date`: "Potential Issue".
- Fix: (1) Specification: add a short section "Compliance result" that states the mapping, names `review_date`, and says: an excess is "Non-Compliant" when the record shows a refund date or a corrected-disclosure date after day 60, or when the review date is after day 60 with no cure. Decide and record what an absent `review_date` means (recommended: the missing fact `review_date` is reported, so the reader sees why the result is not final). (2) `rules.py:337-348`. (3) Tests for P5a, P5b and the absent review date. (4) Catalog field entry `review_date`. (5) Issue file: update the deferred entry.

### TRID-F05 TRID-SCOPE does not test that the borrower is a natural person, that the lender is a creditor, or the exemptions of 12 CFR 1026.3

- Severity / dimension / confidence: S2 / A / confirmed for the pinned definitions; 1026.3 fetched, not pinned.
- Regulation: 12 CFR 1026.2(a)(11), `12-cfr-1026-2.xml`: "Consumer means a cardholder or natural person to whom consumer credit is offered or extended." 1026.2(a)(12): "credit offered or extended to a consumer primarily for personal, family, or household purposes." 1026.2(a)(17)(i) and (v): a creditor is "A person who regularly extends consumer credit"; "only if it extended credit ... more than 25 times (or more than 5 times for transactions secured by a dwelling) in the preceding calendar year." 1026.2(a)(25): for 1026.19(e) and (f) a security interest "does not include an interest that arises solely by operation of law." 12 CFR 1026.3 (eCFR 2026-12-09, fetched, not pinned): "(a) ... (1) An extension of credit primarily for a business, commercial or agricultural purpose. (2) An extension of credit to other than a natural person"; "(h) Partial exemption for certain mortgage loans. The special disclosure requirements in § 1026.19(g) and, unless the creditor chooses to provide the disclosures described in § 1026.19(e) and (f), in § 1026.19(e) and (f) do not apply to a transaction that satisfies all of the following criteria". Comment 2(a)(11)-3 (fetched): credit to a trust for tax or estate planning is credit to a natural person.
- Repository: `specs/regimes/trid.md:92-114`; `compliance_mcp/trid/rules.py:301-316`; `input.schema.json:22-25` (`consumer_purpose` is the only purpose fact).
- What is wrong: The Scope says that the evaluator decides "whether 12 CFR 1026.19(e) and (f) cover the transaction". TRID-SCOPE tests four facts. It gives "TRID Covered" for consumer-purpose credit to a corporation or a partnership, for a lender that is not a creditor, and for a loan of 1026.3(h). No issue entry and no out-of-scope line records these limits. The exemption for agricultural credit, the main reason that most loans of an ACA are not covered, has no authority: the `does_not_apply` result cites only 1026.19(e)(1)(i) and 1026.2(a)(12).
- Evidence: Comparison of the four facts of `rules.py:302-305` with the passages above. No probe is possible: the schema has no borrower-type fact.
- Fix: (1) Pin 12 CFR 1026.3. (2) Specification, TRID-SCOPE: add the fact that the credit is extended to a natural person (a trust of comment 2(a)(11)-3 counts as one), with quotes of 1026.2(a)(11) and 1026.3(a); a recorded false gives `does_not_apply`; not recorded gives `unable_to_determine`. Add 1026.3(a)(1) as an authority of the purpose test. Add an optional fact for the partial exemption of 1026.3(h). Add an out-of-scope line: the evaluator does not decide whether the institution is a creditor (1026.2(a)(17)) or whether the lien arises solely by operation of law (1026.2(a)(25)). (3) Schema, `rules.py`, tests, catalog field entries, sample case.

### TRID-F06 Lender credits cannot be recorded; a reduced lender credit is not tested

- Severity / dimension / confidence: S2 / A / confirmed (fetched commentary and probe). The commentary is not pinned.
- Regulation: 12 CFR 1026.19(e)(3)(i), `12-cfr-1026-19.xml`: "the charge paid by or imposed on the consumer does not exceed the amount originally disclosed". Supplement I, comment 19(e)(3)(i)-5 (fetched, not pinned): "Non-specific lender credits and specific lender credits are negative charges to the consumer. The actual total amount of lender credits ... that is less than the estimated 'lender credits' ... is an increased charge to the consumer for purposes of determining good faith under § 1026.19(e)(3)(i)."
- Repository: `input.schema.json:182-193` (`disclosed_amount`, `actual_amount`, `revised_amount`: `minimum: 0`); `specs/regimes/trid.md:250-268` (no word on lender credits); issue file (no entry).
- What is wrong: A lender credit that is lower at consummation than on the Loan Estimate is an increased charge with zero tolerance. The case cannot hold a negative amount, and there is no other fact for credits. The evaluator can give `satisfied` for a file with a reduced credit.
- Evidence: Probe P4. Charge `{category: zero_tolerance, disclosed_amount: -750, actual_amount: -500}`: `VALIDATION ERROR: ... charges.0.actual_amount: -500 is less than the minimum of 0`.
- Fix: (1) Pin comments 19(e)(3)(i)-5 and -6. (2) Specification, TRID-TOLERANCE: a new paragraph: the total of the lender credits that the consumer received is compared with the disclosed total; a shortfall is an excess of the zero tolerance group; a documented revision of 1026.19(e)(3)(iv) can replace the disclosed total. If the totals are not recorded, the specification must say so in the message (see TRID-F12), or the owner records an issue entry that lender credits are out of scope. (3) Schema: `lender_credits: {disclosed_total, actual_total, revised_total, revision_reason, revision_documented}`. (4) `rules.py` `_excess`, tests, catalog.

### TRID-F07 The pack window starts on 2015-10-03, but the pinned text is the text of 2026

- Severity / dimension / confidence: S2 / A (currency) / confirmed that the section changed (pinned amendment note and eCFR version list); which words changed is from knowledge, not verified against text.
- Regulation: `12-cfr-1026-19.xml:110`: "[76 FR 79772, Dec. 22, 2011, as amended at 78 FR 80108, Dec. 31, 2013; 80 FR 8776, Feb. 19, 2015; 82 FR 37768, Aug. 11, 2017; 83 FR 19174, May 2, 2018]". eCFR version list of 1026.19 (fetched): versions of 2017-08-11, 2017-10-10, 2018-05-02 and 2018-06-01.
- Repository: `compliance_mcp/trid/pack/thresholds.yaml:9-18` (`effective_start: "2015-10-03"`, `effective_end: null`, "eCFR snapshot issued 2026-10-07"); `specs/regimes/trid.md:47-49` and `:33`.
- What is wrong: TRID-APPLICATION-WINDOW says that the pack covers applications from 2015-10-03. For an application from 2015-10-03 to the amendments of 2017 and 2018, the evaluator applies text that was not yet in force. From knowledge: the amendment of 2017 added "or a cooperative unit" to (e)(1)(i) and changed (e)(1)(vi), (e)(3) and (e)(4); its use was optional until 2018-10-01; the amendment of 2018 changed (e)(4)(ii). The calendar already has a year rule (Juneteenth from 2021); the regulation text has none.
- Evidence: The comparison above. Not a probe matter.
- Fix: The owner decides. (a) Move `effective_start` of the record and the date of TRID-APPLICATION-WINDOW to the date from which the pinned text was mandatory (from knowledge 2018-10-01; verify against 82 FR 37656 and 83 FR 19159 before use), so an earlier application gives `unable_to_determine`. Or (b) keep 2015-10-03 and add to the specification and to the message of TRID-SCOPE that an application before that date is judged on later text. Files: `specs/regimes/trid.md`, `thresholds.yaml`, `manifest.yaml` (authority note and hash), `rules.py:296`, catalog (`TRID-APPLICATION-WINDOW`, field `application_received_date`), test `test_pre_trid_applications_are_not_guessed`.

### TRID-F08 The case holds one corrected Closing Disclosure; the Scope promises each one

- Severity / dimension / confidence: S2 / C / confirmed (schema).
- Regulation: 12 CFR 1026.19(f)(2)(i): "if the disclosures provided under paragraph (f)(1)(i) of this section become inaccurate before consummation, the creditor shall provide corrected disclosures reflecting any changed terms". 1026.19(f)(2)(ii): "the creditor shall ensure that the consumer receives corrected disclosures containing all changed terms in accordance with the requirements of paragraph (f)(1)(ii)(A)". Comment 19(f)(2)(ii)-1.iii (fetched) has a file with two corrections: a prepayment penalty is added (new waiting period), then removed (correction at or before consummation).
- Repository: `specs/regimes/trid.md:17` ("the Closing Disclosure, and each corrected Closing Disclosure"); `input.schema.json:131-156` (`revised_closing_disclosure` is one object); `rules.py:137-164`.
- What is wrong: A file with a change that needs a new waiting period and a later change that does not has two corrected disclosures with two limits. The case can hold one. When a change of (f)(2)(ii) is recorded, the evaluator gives no TRID-CD-CORRECTED result at all (`rules.py:142-152` returns). The second disclosure is not judged. The case also has no date for a change, so the evaluator cannot tell that the recorded corrected disclosure followed the change.
- Evidence: Schema and code as cited.
- Fix: (1) Specification: TRID-CD-REVISED-3DAY and TRID-CD-CORRECTED judge a list of corrected disclosures; each entry records its delivery, its method and the changes of (f)(2)(ii) that it corrects (empty for none). (2) Schema: `corrected_closing_disclosures: [...]`, keep the old object as a one-entry form or migrate the sample and tests. (3) `rules.py`: one result per rule, the worst outcome first, the message names the entry. (4) Tests: the two-correction file of the comment.

### TRID-F09 A documented revised amount below the original estimate lowers the baseline; the reading is not recorded

- Severity / dimension / confidence: S3 (S1 if counsel reads "may use" as the choice of the creditor) / B / question.
- Regulation: 12 CFR 1026.19(e)(3)(i): good faith "if the charge paid by or imposed on the consumer does not exceed the amount originally disclosed". 1026.19(e)(3)(iv): "a creditor may use a revised estimate of a charge instead of the estimate of the charge originally disclosed". Comment 19(e)(3)(iv)-2 (fetched): "based on the increased charges reflected on revised disclosures".
- Repository: `specs/regimes/trid.md:260` ("A revised amount replaces the disclosed amount"); `rules.py:196-202`.
- What is wrong: The text says "may use". The specification and the code say "replaces". For a revised amount below the original, the code reports an excess where the charge is not above the amount originally disclosed. This is a more restrictive reading. Neither the specification nor the issue file records it as one.
- Evidence: Probe P15. Zero tolerance charge: disclosed 1000, documented revised 800 (`consumer_requested`), actual 900. Output: `TRID-TOLERANCE: not_satisfied | Charges exceed tolerance by 100`.
- Fix: Issue file: a new entry, kind `unclear`, with the question for counsel. Specification: state the reading and mark it "more restrictive". If counsel reads "may use" as an option: `rules.py:202` uses `max(disclosed, revised)`; add the P15 case as a test. No code change until the decision.

### TRID-F10 The catalog requirement of TRID-CD-REVISED-3DAY misstates the three changes

- Severity / dimension / confidence: S3 / D / confirmed.
- Regulation: 12 CFR 1026.19(f)(2)(ii)(A): "The annual percentage rate disclosed under § 1026.38(o)(4) becomes inaccurate, as defined in § 1026.22." (C): "A prepayment penalty is added". Comment 19(f)(2)(ii)-1.i.A (fetched): an APR that moves from 7.00 to 7.10 percent "is accurate pursuant to § 1026.22" and needs no new waiting period. Comment 19(f)(2)(ii)-1.iii: "§ 1026.19(f)(2)(ii)(C) applies only when a prepayment penalty is added."
- Repository: `compliance_common/templates/catalog/trid.yaml:63` ("A change to the APR, the loan product or a prepayment penalty needs a corrected Closing Disclosure and a new 3-business-day wait."); `:66`.
- What is wrong: Not each change to the APR needs a new wait. Only an APR that becomes inaccurate does. Not each change to a prepayment penalty needs one. Only an added penalty does. The examiner paragraph prints this sentence as the "Requirement". The specification (`trid.md:204`) is correct.
- Evidence: The comparison.
- Fix: Catalog line 63: "A new 3-business-day wait is needed when the disclosed APR becomes inaccurate, the loan product changes or a prepayment penalty is added. The consumer must receive a corrected Closing Disclosure before the wait." Check: `scripts/trace_spec.py trid`.

### TRID-F11 Two terms for one thing: closing and consummation, revised and corrected, tolerance and good faith, business day

- Severity / dimension / confidence: S3 / D / confirmed.
- Regulation: 12 CFR 1026.2(a)(13), `12-cfr-1026-2.xml`: "Consummation means the time that a consumer becomes contractually obligated on a credit transaction." 1026.19(f)(2): "corrected disclosures" (the word "revised" is the word of (e)(4) for a Loan Estimate). 1026.19(e)(3): "good faith" (the text has no word "tolerance"). 1026.2(a)(6): two definitions of "business day". 1026.19(e)(3)(ii)(A): "does not exceed the aggregate amount of such charges disclosed ... by more than 10 percent".
- Repository: catalog `trid.yaml:50` ("7 business days before closing"), `:56` and `:64` ("move the closing date"), `:58` ("before closing"), `:74` ("by closing"); `:64` and the field entry at `:117-118` ("revised Closing Disclosure") against `:63`, `:71`, `:72`, `:74` ("corrected Closing Disclosure"); `rules.py:140` (label "Revised Closing Disclosure") against `rules.py:163` ("Corrected Closing Disclosure"); catalog `:79`, `:82` and `rules.py:260`, `:263` ("tolerance") against the specification ("good faith limits"); catalog `:39`, `:47`, `:55` and `rules.py:117`, `:134` ("business day" for both counts) against `prompts/trid.md:38` ("Specific business day", a term that no message and no catalog entry uses); catalog `:79` ("or 10 percent in total for the 10-percent group").
- What is wrong: (a) Consummation is a defined time. Closing is not the same event in each State. The limits count from consummation. (b) One document has two names; the record of one case can call it "Revised" in one rule and "Corrected" in the next (probe P7 shows both). (c) The rule messages and the catalog use "tolerance"; the specification and the prompt use "good faith limits". (d) The catalog gives "third business day" and "seventh business day" with no word that the two counts differ; the prompt tells the narrator to use a term that the record does not hold. (e) "may not exceed ... 10 percent in total" drops "by more than"; it reads as a cap of 10 percent.
- Evidence: The lines cited. Probe P7 output: `TRID-CD-REVISED-3DAY: satisfied | Revised Closing Disclosure received 2026-06-09 ...` and `TRID-CD-CORRECTED: satisfied | Corrected Closing Disclosure received 2026-06-09 ...`.
- Fix: Catalog and `rules.py` messages: "consummation" in each place; "corrected Closing Disclosure" in each place (the rule ID and the field name can stay); "good faith limit" with "(tolerance)" once if the owner wants the trade word; "creditor business day" and "specific business day" in the two catalog requirements and in the messages at `rules.py:117`, `:88`; "the total may not exceed the disclosed total by more than 10 percent". Tests that match message text must follow.

### TRID-F12 Messages state what the evaluator cannot know, and the excess message does not say what the record showed

- Severity / dimension / confidence: S3 / D / confirmed (probes).
- Regulation: 12 CFR 1026.19(f)(1)(iii): "is considered to have received". 1026.19(f)(1)(iv): "If the consumer determines that the extension of credit is needed to meet a bona fide personal financial emergency, the consumer may modify or waive"; comment 19(f)(1)(iv)-1 (fetched): "Whether these conditions are met is determined by the facts surrounding individual situations." 1026.19(e)(3)(ii): the group of a charge decides the limit.
- Repository: `rules.py:88`, `:163` ("received {date}" for a presumed date); `rules.py:114`, `:131`, `:149` ("waived by a documented bona fide emergency"); `rules.py:260-261` (one sentence for each uncured excess); `rules.py:246-247` (the excess of the worst case).
- What is wrong: (a) For mail or electronic delivery the date is a presumption. The message says "received". (b) The evaluator sees a flag. It cannot find that an emergency is bona fide. The consumer waives by a written statement; an emergency does not waive. (c) For `not_satisfied` the message is the same when no refund is recorded, when the refund is too small, when it is late and when the corrected disclosures are late. The Condition of the finding does not say which. (d) When the group facts of a charge are not recorded and each group gives an excess, the message states the larger excess as a fact.
- Evidence: Probe P5d (refund 99.99 on 2026-07-01 for an excess of 100): `Charges exceed tolerance by 100; a refund and corrected disclosures no later than 2026-08-11 are required`. The refund is not named. Probe P6 (ten percent charge 1000 to 1200, no group facts): `Charges exceed tolerance by 200`; in the ten percent group the excess is 100. Probe P2a: `Closing Disclosure received 2026-06-11` for an email of 2026-06-08.
- Fix: `rules.py`: "considered received {date} (three business days after {method} delivery on {date}, 1026.19(f)(1)(iii))" when the presumption is used; "The case records a written waiver statement of the consumer (1026.19(f)(1)(iv)); the evaluator does not test its content."; four `not_satisfied` messages for the four states of the cure, each with the recorded refund amount and dates; "by 100 to 200, by the group of the charge" when the scenarios differ. Tests that match the old text must follow. The specification needs no change for (a) to (c); for (d) add one sentence to TRID-TOLERANCE.

### TRID-F13 Authority lists: two rules use paragraphs that they do not cite; TRID-TOLERANCE cites a parent paragraph twice

- Severity / dimension / confidence: S3 / B / confirmed.
- Regulation: 12 CFR 1026.19(f)(1)(ii)(A) ("no later than three business days before consummation"), 1026.19(f)(1)(iii) (receipt), 1026.2(a)(6) (which days count).
- Repository: `specs/regimes/trid.md:211-231` (TRID-CD-REVISED-3DAY: authorities (f)(2)(ii), (A), (B), (C), (f)(1)(iv)); `:240-248` (TRID-CD-CORRECTED: authority (f)(2)(i) only); `:298-303` (TRID-TOLERANCE: authority "12 CFR 1026.19(e)(3)" whose quote is the text of (e)(3)(i), and authority "(e)(3)(ii)"); `rules.py:263` (message cites "1026.19(e)(3)").
- What is wrong: TRID-CD-REVISED-3DAY counts three specific business days and uses the receipt presumption. Its record holds no authority with the number three, none for the receipt rule and none for the business day. TRID-CD-CORRECTED uses the receipt presumption (the test `test_corrected_disclosure_without_new_wait_must_arrive_by_consummation` expects `not_satisfied` for mail on the consummation date) and cites only (f)(2)(i). In TRID-TOLERANCE the parent cite (e)(3) repeats the quote of (e)(3)(i); it was added so that a message could cite the parent. The prompt contract (`prompts/trid.md:68-69`) forbids a parent citation.
- Evidence: The comparison.
- Fix: Specification: add (f)(1)(ii)(A), (f)(1)(iii) and 1026.2(a)(6) to TRID-CD-REVISED-3DAY; add (f)(1)(iii) and 1026.2(a)(6) to TRID-CD-CORRECTED; remove the authority "12 CFR 1026.19(e)(3)" from TRID-TOLERANCE. `rules.py:263`: cite "1026.19(e)(3)(i) and (ii)(A)". Then `check_regime_spec.py --export trid`, the catalog `cite` lines, `trace_spec.py trid`.

### TRID-F14 The specification does not name facts, defaults and mappings that the code uses

- Severity / dimension / confidence: S3 / C / confirmed.
- Regulation: 12 CFR 1026.19(e)(1)(v) and (f)(1)(iv): "Printed forms for this purpose are prohibited." Comment 19(e)(3)(iv)-3 (fetched): the creditor documents "the original estimate of the cost at issue, explaining the reason for revision and how it affected settlement costs, showing that the corrected disclosure increased the estimate only to the extent that the reason for revision actually increased the cost, and showing that the timing requirements of § 1026.19(e)(4) were satisfied."
- Repository: `rules.py:337-351` (compliance result and classification); `rules.py:303` (`reverse_mortgage` absent means false); `rules.py:57` (`timeshare` absent means false); `rules.py:34` (`_MAX_UNCONFIRMED = 12`); `rules.py:281-282` (consummation before application is an input error); `specs/regimes/trid.md:29` (waiver definition); `:260` and `input.schema.json:204-206` (`revision_documented`, no description).
- What is wrong: The specification leads, but these are in code only: the mapping to "Compliant", "Potential Issue" and "Non-Compliant"; the classifications "TRID Covered", "Not Covered", "Review Required"; `review_date` (see TRID-F04); `creditor_closed_dates` (see TRID-F03); the defaults for `reverse_mortgage` and `timeshare`; the limit of 12 charges with unrecorded group facts. The definition of the waiver fact leaves out the prohibition of printed forms. The fact `revision_documented` has no definition; an examiner cannot tell whether it includes the timing of (e)(4).
- Evidence: `grep` of the specification for `review_date`, `creditor_closed_dates`, `Non-Compliant`, `Potential Issue`, `TRID Covered`: no match.
- Fix: Specification: a section "Compliance result and classification"; one sentence for each default; the limit of 12 as a stated rule; "The statement is not a printed form" in the waiver definition; a definition of `revision_documented` from comment 19(e)(3)(iv)-3 (this also closes the worst part of the issue "TRID revised Loan Estimates" until dates are added). Schema: descriptions for `revision_documented`, `review_date`, `application_received_date`, `consummation_date`.

### TRID-F15 The scope note, the title and the "Not Covered" message do not match the real limits

- Severity / dimension / confidence: S3 / D / confirmed.
- Regulation: 12 CFR 1026.19(a)(1)(i), `12-cfr-1026-19.xml`: "In a reverse mortgage transaction subject to both § 1026.33 and the Real Estate Settlement Procedures Act ... the creditor shall provide the consumer with good faith estimates of the disclosures required by § 1026.18". 1026.19(e)(3)(iii): good faith "if it is consistent with the best information reasonably available to the creditor".
- Repository: `compliance_mcp/trid/regime.yaml:3` (title "TILA-RESPA Integrated Disclosure (Regulation Z)") against the specification title "Regulation Z coverage and the timing of the integrated disclosures"; `regime.yaml:5` (`scope_note`); `rules.py:308-310`.
- What is wrong: (a) The scope note names three limits. The evaluator also does not decide: the good faith of the charges of (e)(3)(iii); whether a recorded reason for a revised estimate is valid; whether an APR is inaccurate; the content of a waiver statement; the fee and document restrictions before an intent to proceed; corrected disclosures after consummation; the disclosures of 1026.19(a), (b) and (g). It uses a default for the open days and a pack calendar. (b) The specification title says "Regulation Z coverage". The rule decides coverage by 1026.19(e) and (f) only. A reverse mortgage and an open-end plan are Regulation Z credit with other disclosure duties (1026.19(a) is in the pinned file). The result "Not Covered" with "Not Applicable" does not say this. (c) The `does_not_apply` message is one sentence for each cause. It does not say which fact was false.
- Evidence: Probes P19a (reverse mortgage), P19b (`consumer_purpose` false) and P19c (open-end) give the same message: `Not a closed-end consumer credit transaction secured by real property or a cooperative unit, other than a reverse mortgage (1026.19(e)(1)(i)).`
- Fix: Specification title: "Coverage and timing of the integrated disclosures (12 CFR 1026.19(e) and (f))"; one title in `regime.yaml` and the specification. `regime.yaml` `scope_note`: add the limits of (a) in one or two sentences. `rules.py:308`: name the fact that is false; for a reverse mortgage and for open-end credit add "other disclosure rules of Regulation Z can apply; this review does not decide them". Tests and `docs/suite.md` row if the title changes.

### TRID-F16 Test gaps

- Severity / dimension / confidence: S4 / E / confirmed (read of the test file).
- Regulation: as cited in each rule.
- Repository: `tests/test_trid_evaluator.py`.
- What is wrong: No test expects an answer that the pinned text contradicts. These boundaries have no test through the evaluator: (1) a legal public holiday inside a waiting period (the calendar functions are tested alone); (2) the policy of TRID-HOLIDAY-CALENDAR: a Saturday holiday and its observed Friday (probe P12: consummation Tuesday 2026-07-07 gives the limit 2026-07-02; Friday 2026-07-03 counts as a business day, which agrees with comment 2(a)(6)-2); (3) `creditor_closed_dates`; (4) a waiver with a mailed disclosure whose presumed receipt is after consummation; (5) TRID-CD-REVISED-3DAY for a timeshare (the "more restrictive reading" of the applied issue); (6) the compliance result for a late refund (TRID-F04); (7) a changed circumstance that raises the ten percent total by exactly 10 percent; (8) a revision of a ten percent charge for a reason other than a changed circumstance; (9) more than 12 charges with unrecorded group facts (`rules.py:236-252`); (10) the defaults of `reverse_mortgage` and `timeshare`. `test_no_tolerance_bona_fide_charges_are_not_tested` expects `satisfied` for a charge of 100 that became 900 with no fact about good faith; see the issue "TRID charges of (e)(3)(iii)".
- Evidence: The list.
- Fix: One test for each number. Use the probe cases P1, P5 and P12 as inputs.

### TRID-F17 Notes

- Severity / dimension / confidence: S4 / A to D / each as stated.
- Regulation and repository, one line each:
  1. Comment 19(e)(1)(iii)-4 (fetched): for a timeshare that is consummated within three business days of the application, the Closing Disclosure can take the place of the Loan Estimate. Probe P13: such a file with no Loan Estimate gives `TRID-LE-3DAY: unable_to_determine` and "Potential Issue". Rare for an ACA. Add an out-of-scope line or the exception.
  2. Probe P11: a Loan Estimate dated before the application date gives `satisfied` for both Loan Estimate rules. The dates conflict; the evaluator does not say so.
  3. Probe P10: a charge with `recording_fee: true` and `category: zero_tolerance` is tested at zero tolerance (`rules.py:171-172`). The specification (`trid.md:257`) puts a recording fee in the ten percent group. The inputs conflict; the stricter one wins without a note.
  4. `input.schema.json:32-35`: `application_received_date` has no description. 1026.2(a)(3)(ii) and comment 2(a)(3)-1 (fetched) make it the date on which the creditor has the six items. The catalog does not say so.
  5. Comment 19(e)(3)(i)-1 (fetched) puts fees paid to a mortgage broker or to an affiliate of a mortgage broker in the zero group. The fact `paid_to_creditor_or_affiliate` does not name the broker. The pinned (e)(3)(ii)(B) names only the creditor and its affiliate.
  6. Out-of-scope line 38 cites only (e)(4). The duty of (e)(3)(iv)(D), second sentence (revised disclosure within three business days of the rate lock) is also a timing duty for a revised Loan Estimate. The issue "TRID other duties" does not list (f)(1)(v).
  7. TRID-CD-REVISED-3DAY, list not recorded: a corrected disclosure that was received by the three-day limit gives `satisfied` and the case can be "Compliant" (probe P7). The case has no date for a change, so the same blind spot exists when the list is recorded. TRID-F08 covers the cause.
  8. TRID-APPLICATION-WINDOW has the mark S ("made up for the demonstration"). From knowledge, 2015-10-03 is the effective date of the integrated disclosure rule (80 FR 43911). The mark P with a note, or a pinned Federal Register source, would be more exact. Not verified against text.
  9. Juneteenth: the pack counts it from 2021. From knowledge, the CFPB issued an interpretive rule for closings that were in progress on 2021-06-19 (86 FR 44267). The fetched comment 2(a)(6)-2 still names four dated holidays. An edge case of one day; record it in the issue "TRID text that is not pinned".
  10. Comments 19(e)(1)(iv)-2 and 19(f)(1)(iii)-2 (fetched): electronic delivery without E-Sign consent does not comply with 1026.19(e)(1)(i) or (f)(1)(i). `delivery_method: electronic` has no link to the `esign` regime. This is a matter for the cross-regime `auditor`.
  11. Comment 19(e)(3)(iv)(B)-1 (fetched) speaks of an increase "beyond the applicable tolerance threshold" for reason (B). The pinned text has the 10 percent condition only in (iv)(A), and the code follows the pinned text. A question for counsel if the commentary is pinned.
- Fix: Items 1, 6, 9, 11: lines in the specification or the issue file. Items 2, 3: a `missing_facts` entry with the reason "conflicting evidence" and `unable_to_determine`. Items 4, 5: schema descriptions. Item 8: owner decision.

## Known issues review

- TRID-TOLERANCE excess inside the cure period | class 1 | The state of an excess before day 60 is a reading for counsel; the part that is a defect now (a failed cure on the record, an absent review date) is TRID-F04.
- TRID revised Loan Estimates | class 3 | A documented revision resets the baseline with no test of the three business days of (e)(4)(i) or the four business days of (e)(4)(ii), so `satisfied` can rest on an untimely revision; comment 19(e)(3)(iv)-3 (fetched) makes the timing part of the documentation; at least define `revision_documented` that way now (TRID-F14), then add the dates and a timing rule.
- TRID reasons for a revised estimate | class 1 | The reason is a recorded fact and the institution decides whether to add charge types and the conditions of (D), (E) and (F); the scope note must say that the reason is not tested (TRID-F15).
- TRID charges of (e)(3)(iii) | class 3 | Probe P9: a case with only such a charge (100 became 900) gives `satisfied`, "Compliant" and the message "Charges are within the zero and 10% tolerances"; the message must name the charges that were not tested, and a recorded fact (best information reasonably available; bona fide when paid to the creditor or an affiliate) is needed before the absence of a test can read as compliance.
- TRID other duties | class 1 | These are scope decisions of the institution; add (f)(1)(v) and the second sentence of (e)(3)(iv)(D) to the list (TRID-F17).
- TRID text that is not pinned | class 3 | The holiday part is answerable now: comment 2(a)(6)-2 (fetched) says "the observed holiday (in the example, July 3) is a business day", so the calendar reading is right; but three results depend on comments that are not pinned (TRID-F01, TRID-F02, TRID-F06), so the comments to 1026.19 and 1026.2(a)(6) and 5 U.S.C. 6103(a) must be pinned now; the inaccurate APR of 1026.22 stays a fact of the case.
- TRID loan origination pointers | class 1 | A person with the loan origination specification must add the IDs.

## Narrative facts

1. Rule messages in `rules.py`: 25 message templates. 15 are one fixed sentence. 10 vary with the facts.
   - Fixed (15): "No Loan Estimate delivery supplied." (TRID-LE-3DAY and TRID-LE-7DAY); the timeshare sentence of TRID-LE-7DAY; the waiver sentences of TRID-LE-7DAY, TRID-CD-3DAY and TRID-CD-REVISED-3DAY (3); "No Closing Disclosure delivery supplied."; the two `unable_to_determine` sentences of TRID-CD-REVISED-3DAY; three TRID-TOLERANCE sentences (no charges, group facts, within limits); the three TRID-SCOPE sentences; TRID-HOLIDAY-CALENDAR.
   - Fact-specific (10): TRID-LE-3DAY and TRID-LE-7DAY (dates); the receipt sentence of TRID-CD-3DAY and TRID-CD-REVISED-3DAY (dates); TRID-CD-CORRECTED (dates); three TRID-TOLERANCE sentences (refund without disclosures, excess, cured); TRID-APPLICATION-WINDOW (date); the two TRID-CREDITOR-OPEN-DAYS sentences (days).
   - Of the messages that can be the Condition of a finding (`not_satisfied` or `unable_to_determine`): 7 are fixed and 7 carry facts. The timing rules use one sentence with both dates for `satisfied` and `not_satisfied`; this is the good pattern. The weak ones: the `not_satisfied` sentence of TRID-TOLERANCE gives the excess and the cure date but not the refund facts (TRID-F12); the `does_not_apply` sentence of TRID-SCOPE does not name the false fact (TRID-F15); "No Loan Estimate delivery supplied." repeats the missing-fact entry.
2. Longest `cite` lists in the catalog: TRID-TOLERANCE, 10 citations (one is the parent (e)(3), see TRID-F13); then TRID-LE-7DAY, TRID-CD-3DAY and TRID-CD-REVISED-3DAY, 5 each. The examiner paragraph prints the full list in each finding.
3. Catalog `requirement` sentences that explain the regulation at length: none. The longest has 24 words (TRID-LE-7DAY, two sentences). Each is one or two short sentences.

## Proposed plan steps

1. Pin the missing texts. Findings F01, F02, F05, F06 and the issue "TRID text that is not pinned". Files: `compliance_mcp/trid/pack/sources/` (12 CFR 1026.3; Supplement I comments to 1026.19 and to 1026.2(a)(3), (a)(6), (a)(11); 5 U.S.C. 6103(a)), `pack/manifest.yaml`, `builders/sources.yaml`. Check: `scripts/check_regime_spec.py trid`; `tests.test_trid_evaluator.TRIDContractTests.test_pack_sources_and_contracts_validate`.
2. Specification revision 4, receipt and authorities. Findings F01, F13. Files: `specs/regimes/trid.md` (Scope line 27; authorities of four rules), `specs/regimes/issues/trid.md`, `pack/authorities.yaml` by `--export`. Check: `check_regime_spec.py trid`; `trace_spec.py trid`.
3. Specification, business days, compliance result, defaults and definitions. Findings F03, F04, F14. Files: `specs/regimes/trid.md` (TRID-CREDITOR-OPEN-DAYS; new section "Compliance result and classification"; waiver definition; `revision_documented`), issue file. Check: `check_regime_spec.py trid`.
4. Specification, coverage and window. Findings F05, F07 (after the owner decision on the window date), F15 (title). Files: `specs/regimes/trid.md` (TRID-SCOPE, TRID-APPLICATION-WINDOW, Out of scope, title), issue file. Check: `check_regime_spec.py trid`.
5. Specification, good faith test. Findings F02, F06, F09 (as a recorded reading and an issue entry), F12(d), and the issue "TRID charges of (e)(3)(iii)". Files: `specs/regimes/trid.md` (TRID-TOLERANCE), issue file. Check: `check_regime_spec.py trid`.
6. Specification, list of corrected Closing Disclosures. Finding F08. Files: `specs/regimes/trid.md` (Scope, TRID-CD-REVISED-3DAY, TRID-CD-CORRECTED), issue file. Check: `check_regime_spec.py trid`.
7. Evaluator: evidence of earlier receipt. Finding F01. Files: `pack/input.schema.json`, `rules.py` (`receipt`, messages), `tests/test_trid_evaluator.py`, `README.md:166-168`. Check: new test `test_recorded_receipt_evidence_replaces_the_presumption`; `trace_spec.py trid`.
8. Evaluator: closed dates and holidays in the creditor count. Finding F03. Files: `rules.py` (`_Ctx`, `_loan_estimate`, TRID-CREDITOR-OPEN-DAYS message), schema descriptions, tests. Check: new test `test_holiday_inside_the_three_creditor_days_is_not_guessed`.
9. Evaluator: compliance result for a failed cure. Finding F04. Files: `rules.py:337-348`, tests. Check: new test `test_failed_cure_on_the_record_is_non_compliant`.
10. Evaluator: natural person, exemption of 1026.3(h), window date, `does_not_apply` message. Findings F05, F07, F15(c). Files: schema, `rules.py:295-316`, `thresholds.yaml` and manifest hash, tests, `sample_loan.json` `trid_case`. Check: new test `test_scope_names_the_fact_that_is_false`; `test_pre_trid_applications_are_not_guessed`.
11. Evaluator: services that were not performed. Finding F02. Files: schema, `rules.py` (`_excess`, `_tolerance`), tests. Check: new test `test_ten_percent_baseline_leaves_out_services_not_performed`.
12. Evaluator: lender credits. Finding F06. Files: schema, `rules.py`, tests. Check: new test `test_reduced_lender_credit_is_a_zero_tolerance_excess`.
13. Evaluator: list of corrected Closing Disclosures. Finding F08. Files: schema, `rules.py` (`_corrected_disclosure`), tests, sample case if it has one. Check: new test `test_two_corrected_disclosures_each_get_their_limit`; `trace_spec.py trid`.
14. Evaluator: messages. Findings F11 (messages), F12, F13 (message cite), F17 items 2 and 3, and the untested-charge sentence of the issue "TRID charges of (e)(3)(iii)". Files: `rules.py`, tests that match text. Check: `tests.test_trid_evaluator`; `trace_spec.py trid`.
15. Tests for the open boundaries. Finding F16. File: `tests/test_trid_evaluator.py`. Check: `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_trid_evaluator`.
16. Catalog wording and new field entries. Findings F10, F11, F13 (cite lines), and the new missing facts of steps 7 to 13. File: `compliance_common/templates/catalog/trid.yaml`. Check: `trace_spec.py trid`.
17. Scope note and title. Finding F15. Files: `compliance_mcp/trid/regime.yaml`, `docs/suite.md` and `specs/regimes/README.md` if the title changes. Check: `check_regime_spec.py trid`; `python3 scripts/check_context.py`.
18. Prompt body. Finding F11(d) and the new limits. File: `prompts/trid.md` through `python3 -m builders.build body --domain trid --file <body file>`. Check: `python3 -m builders.build verify-prompts`.
