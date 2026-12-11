---
gist: "Read me when: you work on a finding of the regulation audit of the regime `respa` (2026-12-11), or you review what the audit found."
---

> Audit record of 2026-12-11, model Claude Fable 5.2 at high effort, read-only. It is the reading of a model, not a legal review. `<audit work folder>` is the work folder of the auditor: the probe scripts and the fetched regulation text are not kept in the repository. Each probe input and output that a finding needs is in the finding. The brief of the audit is [audit-brief.md](../audit-brief.md).

# Audit: respa (Real Estate Settlement Procedures Act (Regulation X), origination), specification revision 4
Auditor: Claude Fable 5.2, effort high, 2026-12-11. Method: brief of 2026-12-11.

## Verdict

NEEDS WORK. 25 findings: 5 S1, 7 S2, 11 S3, 2 S4. Three deferred issues are in class 3.
The three that matter most:
(1) RESPA-F01: an escrow account that is set up at settlement and is not a condition of the loan gets `does_not_apply` for the initial statement. The file can be Compliant when no statement was ever delivered. 12 CFR 1024.17(c)(2) requires the statement for each account.
(2) RESPA-F02: a counseling list that is not yet due gives `not_satisfied` on the source and form rules, so the result is Non-Compliant before the third business day ends.
(3) RESPA-F03 and RESPA-F04: two affiliated business rules give Non-Compliant where the text permits. RESPA-AFBA-RETURN fails a payment that 12 CFR 1024.14(g) lists. The bona fide error rule of 1024.15(b)(1)(iii) reaches one of the three disclosure rules only.
The pins are current: each pinned file is byte-equal to eCFR on 2026-12-07 and on 2026-12-08. No number of this regime is adjusted each year.

## Checks run

- `.venv/bin/python scripts/check_regime_spec.py respa`: `ok respa: 25 requirements`.
- `.venv/bin/python scripts/trace_spec.py respa`: failed as the brief gives it (`ModuleNotFoundError: No module named 'evaluator_contract'`). With `PYTHONPATH=tests`: `ok respa: 25 requirements traced (stage code)`.
- `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_respa_evaluator`: 40 tests, OK.
- Probes: `<audit work folder>/probe/respa/probe1.py` to `probe4.py`. Each probe case is the `good_case()` of `tests/test_respa_evaluator.py:19` with the named changes. Outputs are in the findings.
- Currency: fetched the six sections from `ecfr.gov/api/versioner/v1/full/2026-12-07/title-12.xml` and again for 2026-12-08 (the latest issue date of title 12). The sha256 of each file is equal to the manifest. Result: the pins are current.
- Fetched and read: 12 CFR 1024.3, 1024.6, 1024.7, 1024.12, 1024.16, 1024.33, 1026.3, 1026.40 (eCFR, 2026-12-07) and 12 U.S.C. 2604 and 2607 (govinfo). The fetch of 12 CFR 1026.1 and 1026.2 failed (HTTP 503). Statements about those two are "from knowledge".
- No file of the repository was changed.

## Coverage table

| Paragraph of the pinned text | Held by |
| --- | --- |
| 1024.2(b) Application | GAP: the timing rule of the counseling list uses it, no authority (RESPA-F15) |
| 1024.2(b) Business day | Prose of RESPA-COUNSELING-LIST-TIMING, no authority (RESPA-F15); issue "RESPA-COUNSELING-LIST-TIMING: home equity lines and business days" |
| 1024.2(b) Dealer, Dealer loan, Lender, Loan originator, Mortgage broker, Mortgaged property, Settlement service, Table funding | The case records the result. No requirement quotes them. |
| 1024.2(b) Federally related mortgage loan (1)(i), (1)(i)(A), (1)(i)(B), (2) | RESPA-COVERAGE-SECURITY |
| 1024.2(b) Federally related mortgage loan (1)(ii)(A) to (F) | RESPA-COVERAGE-LENDER. (D): the "creditor" condition and the State agency exclusion are a GAP (RESPA-F11) |
| 1024.2(b) Federally related mortgage loan (3); State | RESPA-COVERAGE-STATE |
| 1024.2(b) Manufactured home | Issue "Other definitions and texts that the pinned files lack" |
| 1024.2(b) Refinancing (five transactions that are not a refinancing) | GAP (RESPA-F10) |
| 1024.2(b) Regulation Z ("includes the Commentary") | Not held. RESPA-EXEMPT-BUSINESS-PURPOSE states another test (RESPA-F17) |
| 1024.2(b) Required use (with the package and discount exception) | GAP: RESPA-AFBA-REQUIRED-USE reads the result, no authority (RESPA-F15) |
| 1024.2(b) Settlement | Term used. No authority. |
| 1024.2(b) Changed circumstances, Good faith estimate, HUD-1, Special information booklet, Tolerance | Out of scope (booklet, good faith estimate, settlement statement) |
| 1024.2(b) Servicer, Servicing, Effective date of transfer | Out of scope (servicing) |
| 1024.5(a), (b)(2) | RESPA-EXEMPT-BUSINESS-PURPOSE |
| 1024.5(b)(3) | RESPA-EXEMPT-TEMPORARY-FINANCING |
| 1024.5(b)(4) | RESPA-EXEMPT-VACANT-LAND; issue "RESPA-EXEMPT-VACANT-LAND: the two sentences differ" |
| 1024.5(b)(5), (6), (7) | RESPA-EXEMPT-TRANSACTION. Last sentence of (7) (dealer loans): GAP (RESPA-F10) |
| 1024.5(c) | No duty on one loan file |
| 1024.5(d) | Scope section (states that it removes no duty of the specification) |
| 1024.14(a), (d), (f), (i) | Issue "Section 8: duties that a loan file cannot show" |
| 1024.14(b), (e), (g)(2) | RESPA-REFERRAL-FEE |
| 1024.14(c), (g)(3) | RESPA-UNEARNED-FEE |
| 1024.14(g)(1)(i) to (vii) | Prose and schema of RESPA-REFERRAL-FEE, no authority (RESPA-F15). (vi): issue "Section 8: duties that a loan file cannot show" |
| 1024.14(h), 1024.15(d) | RESPA-RECORD-RETENTION |
| 1024.15(a), (c), (e) | Issue "Section 8: duties that a loan file cannot show" |
| 1024.15(b) second sentence (statute limits (b)(1)) | Issue "Other definitions and texts that the pinned files lack" (class 3) and RESPA-F06 |
| 1024.15(b)(1) | RESPA-AFBA-DISCLOSURE, RESPA-AFBA-DISCLOSURE-CONTENT, RESPA-AFBA-DISCLOSURE-TIMING |
| 1024.15(b)(1)(i), (ii) | RESPA-AFBA-DISCLOSURE-TIMING |
| 1024.15(b)(1)(iii) | RESPA-AFBA-DISCLOSURE only. Not in the content and timing rules (RESPA-F04) |
| 1024.15(b)(2) | RESPA-AFBA-REQUIRED-USE |
| 1024.15(b)(3), (3)(ii)(B) | RESPA-AFBA-RETURN |
| 1024.15(b)(3)(i)(A), (ii)(A), (ii)(C), (iv) | RESPA-AFBA-RETURN through one fact, no authority (RESPA-F03) |
| 1024.15(b)(3)(i)(B) (bona fide loans and contributions) | GAP (RESPA-F03) |
| 1024.17(a) (payment periods that are not monthly) | GAP (RESPA-F08) |
| 1024.17(b) Pre-accrual | RESPA-ESCROW-PREACCRUAL |
| 1024.17(b) Delivery, Submission | Used by RESPA-ESCROW-STATEMENT-TIMING, no authority (RESPA-F15) |
| 1024.17(b) Escrow account; (l) last two sentences | The case records the result (`escrow.account_established`) |
| 1024.17(b) Initial escrow account statement (format of (h)) | Issue "Other escrow duties that are left out" |
| 1024.17(c)(1), (c)(5), (c)(8), (d)(2)(ii) | RESPA-ESCROW-CUSHION |
| 1024.17(c)(1)(i) | RESPA-ESCROW-SETTLEMENT-DEPOSIT |
| 1024.17(c)(1)(ii) | RESPA-ESCROW-MONTHLY-PAYMENT; issue "RESPA-ESCROW-MONTHLY-PAYMENT: amount to maintain the cushion" |
| 1024.17(c)(2), (c)(4), (f)(1)(i) | RESPA-ESCROW-ANALYSIS |
| 1024.17(c)(2) "must prepare and deliver an initial escrow account statement" | RESPA-ESCROW-STATEMENT-TIMING for a loan-condition account only. Other accounts at settlement: GAP (RESPA-F01) |
| 1024.17(c)(3), (e), (f)(1)(ii), (f)(2)(i), (ii), (f)(3) to (5), (i), (j), (k)(1) to (3), (k)(5) | Out of scope; issue "Escrow duties after the loan closes" |
| 1024.17(c)(6) | RESPA-ESCROW-PREACCRUAL |
| 1024.17(c)(7), (c)(9), (h)(1), (h)(2), (k)(4) | Issue "Other escrow duties that are left out" |
| 1024.17(d)(1), (d)(2)(i) | Out of scope (calculation of an analysis) |
| 1024.17(f)(2)(iii) (voluntary agreement above the limits) | GAP (RESPA-F07) |
| 1024.17(g)(1) | RESPA-ESCROW-STATEMENT-TIMING |
| 1024.17(g)(1)(i), (l) first sentence | RESPA-ESCROW-STATEMENT-CONTENT |
| 1024.17(g)(1)(ii) (separate document) | GAP (RESPA-F09) |
| 1024.17(g)(2) | Issue "Other escrow duties that are left out"; see RESPA-F01 |
| 1024.17(h)(3) (payees, each payment and disbursement date) | Issue "Other escrow duties that are left out" names (h) as a format in documents that are not pinned. Paragraph (h)(3) is in the pinned text (class 3) |
| 1024.20(a)(1) | RESPA-COUNSELING-LIST-TIMING, -SOURCE, -FORM |
| 1024.20(a)(1)(i) | RESPA-COUNSELING-LIST-SOURCE, no authority (RESPA-F15) |
| 1024.20(a)(1)(ii) | RESPA-COUNSELING-LIST-SOURCE |
| 1024.20(a)(2), (a)(6) | Issue "Counseling list: more than one lender or applicant" |
| 1024.20(a)(3) | Prose of RESPA-COUNSELING-LIST-TIMING, no authority (RESPA-F15) |
| 1024.20(a)(4) | RESPA-COUNSELING-LIST-FORM |
| 1024.20(a)(5), (b), (c)(1), (c)(2) | RESPA-COUNSELING-LIST-TIMING |

Sections that are not pinned and hold rules that the Scope implies:
- 12 U.S.C. 2607(c)(4)(A) (fetched): it limits 1024.15(b)(1). See RESPA-F06.
- 12 CFR 1024.3 (fetched): electronic form of each disclosure of part 1024. See RESPA-F12.
- 12 CFR 1026.40(b) (fetched): the second timing of a home equity line. See the known issues review.
- 12 CFR 1024.12 (fetched): no fee for the preparation of escrow account statements. The issue "Booklet, good faith estimate, settlement statement and other sections" names it.
- 12 CFR 1026.3(a)(1) (fetched) and its Commentary (from knowledge, not verified against text): the purpose test. See RESPA-F17.
- Appendix D (format of the disclosure) and appendix E (escrow arithmetic): the issue file names them.

## Findings

### RESPA-F01 An escrow account at settlement that is not a loan condition gets `does_not_apply` for the initial statement
- Severity / dimension / confidence: S1 / A, B, E / confirmed (probe). The exact last day for this kind of account is a question for counsel.
- Regulation: 12 CFR 1024.17(c)(2), `12-cfr-1024-17.xml`: "Upon completing the initial escrow account analysis, the servicer must prepare and deliver an initial escrow account statement to the borrower, as set forth in paragraph (g) of this section." 1024.17(g)(2): "For escrow accounts established after settlement (and which are not a condition of the loan), a servicer shall submit an initial escrow account statement to a borrower within 45 calendar days of the date of establishment of the escrow account."
- Repository: `specs/regimes/respa.md:541` ("`does_not_apply`: no escrow account is established as a condition of the loan"); `compliance_mcp/respa/rules.py:525-526`; `tests/test_respa_evaluator.py:486`.
- What is wrong: the text requires an initial statement for each escrow account. Paragraph (g)(1) and (g)(2) set the time. No paragraph removes the duty for an account that the borrower chose at settlement. The rule returns `does_not_apply` when `escrow.condition_of_loan` is false, also when `escrow.account_established` is true. The Scope says that the evaluator decides if the account "that is set up at settlement ... has an initial statement". The test at line 486 expects `does_not_apply` for an established account.
- Evidence: probe P5. Input: `escrow.condition_of_loan=false`, `escrow.initial_statement_delivered=false`, no `initial_statement_date`, `review_date=2027-06-01` (settlement 2026-11-02). Output: `RESPA-ESCROW-STATEMENT-TIMING: does_not_apply`, classification Covered, result Compliant, no missing fact.
- Fix: specification first. RESPA-ESCROW-STATEMENT-TIMING is for each account that is established at or before settlement. `does_not_apply` only when no account is established. For a loan-condition account the last day stays 45 calendar days after settlement. For another account the last day is 45 calendar days after `escrow.established_date`. Add the (c)(2) quote and the (g)(2) quote as authorities. Add an issue entry with the question: does (g)(1) require the statement at settlement for an account at settlement that is not a loan condition? Then change `rules.py` `_statement_timing`, the test at line 486 and add tests for the new last day.

### RESPA-F02 A counseling list that is not yet due gives `not_satisfied` on source and form
- Severity / dimension / confidence: S1 / B, C / confirmed (probe).
- Regulation: 12 CFR 1024.20(a)(1), `12-cfr-1024-20.xml`: "not later than three business days after a lender, mortgage broker, or dealer receives an application ... the lender must provide the loan applicant with a clear and conspicuous written list".
- Repository: `specs/regimes/respa.md:626` and `:648` ("or the file records that no list was provided"); `compliance_mcp/respa/rules.py:609-610` and `:630-631`.
- What is wrong: the source rule and the form rule return `not_satisfied` when `counseling_list.provided` is false. They do not read the last day. Before the end of the third business day the lender has broken no duty. RESPA-COUNSELING-LIST-TIMING gives `unable_to_determine` for that case, but the two other rules make the result Non-Compliant. The same defect removes the effect of `review_required` for a home equity line: the timing rule says review, the two other rules say failure.
- Evidence: probe P6. Input: `counseling_list={"third_business_day": "2026-10-06", "provided": false}`, `review_date=2026-10-06`, no escrow account. Output: `RESPA-COUNSELING-LIST-TIMING: unable_to_determine`, `RESPA-COUNSELING-LIST-SOURCE: not_satisfied`, `RESPA-COUNSELING-LIST-FORM: not_satisfied`, result Non-Compliant. Probe P7 (home equity line, no list, after the last day): timing `review_required`, source and form `not_satisfied`, result Non-Compliant.
- Fix: specification first. In RESPA-COUNSELING-LIST-SOURCE and RESPA-COUNSELING-LIST-FORM: when the file records that no list was provided, the rule is `not_satisfied` only when RESPA-COUNSELING-LIST-TIMING is `not_satisfied`. In each other case it is `unable_to_determine`. Then change `_list_source` and `_list_form` and add a test with a review date on the last day and a test for a home equity line.

### RESPA-F03 RESPA-AFBA-RETURN fails a payment that 1024.14(g) lists when it varies with referrals
- Severity / dimension / confidence: S1 / B, C / confirmed (probe and unambiguous text). The part on (b)(3)(i)(B) is a gap (likely).
- Regulation: 12 CFR 1024.15(b)(3), `12-cfr-1024-15.xml`: "The only thing of value that is received from the arrangement other than payments listed in § 1024.14(g) is a return on an ownership interest or franchise relationship." (b)(3)(ii): "A return on an ownership interest does not include: ... (B) Any payment which varies according to the relative amount of referrals". (b)(3)(i)(B): "Bona fide business loans, advances, and capital or equity contributions between entities in an affiliate relationship (in any direction), are not prohibited". 12 CFR 1024.14(g)(1)(vii), `12-cfr-1024-14.xml`: "An employer's payment to its own employees for any referral activities."
- Repository: `specs/regimes/respa.md:376` ("a recorded payment is of another kind, or it varies with the number or amount of referrals"); `compliance_mcp/respa/rules.py:396`; `compliance_mcp/respa/pack/input.schema.json:152`.
- What is wrong: the text tests variation with referrals only for a return on ownership or franchise. A payment that 1024.14(g) lists is outside the test. The code fails each payment with `varies_with_referrals` true, of any kind. An employer's referral payment to its own employee varies with referrals and the text permits it. Also, the schema has no kind for a bona fide loan, advance or contribution between affiliates. The file must record it as `other`, and `other` fails. The rule cites (b)(3)(ii)(B) only. The fact also holds (b)(3)(ii)(A), (ii)(C) and (iv), which are not authorities. The words "number or amount of referrals" are from (iv).
- Evidence: probe P3. Input: `affiliated_business.payments=[{"kind": "listed_in_1024_14_g", "varies_with_referrals": true}]`. Output: `RESPA-AFBA-RETURN: not_satisfied`, result Non-Compliant. Probe P26: `[{"kind": "other", "varies_with_referrals": false}]` gives `not_satisfied`.
- Fix: specification first. `not_satisfied`: a payment of another kind, or a return on ownership or franchise that the file records as one of the payments of (b)(3)(ii) or (iv). A payment listed in 1024.14(g) is not tested for variation. Add a kind for the loans, advances and contributions of (b)(3)(i)(B) (permitted when the file records an ordinary business purpose). Add authorities with quotes for (b)(3)(i)(B), (ii)(A), (ii)(C) and (iv). Then change `_return`, the schema enum, the catalog entry and `ReturnTests`.

### RESPA-F04 The bona fide error rule reaches one of the three disclosure rules, and the result stays Non-Compliant
- Severity / dimension / confidence: S1 / B, C / confirmed (probe) for the behavior; likely for the reading.
- Regulation: 12 CFR 1024.15(b)(1)(iii), `12-cfr-1024-15.xml`: "Failure to comply with the disclosure requirements of this section may be overcome if the person making a referral can prove by a preponderance of the evidence that procedures reasonably adopted to result in compliance with these conditions have been maintained and that any failure to comply with these conditions was unintentional and the result of a bona fide error."
- Repository: `specs/regimes/respa.md:286` (review only in RESPA-AFBA-DISCLOSURE), `:311`, `:332`; `compliance_mcp/respa/rules.py:312-313`, `:324`, `:337-338`; `tests/test_respa_evaluator.py:326-327`.
- What is wrong: the text names "the disclosure requirements of this section". Content and time are disclosure requirements. The specification gives `review_required` for a claimed bona fide error in RESPA-AFBA-DISCLOSURE only. The content rule and the timing rule give `not_satisfied` for the same claim. When no disclosure was given, all three rules fire, so the review outcome never decides the result.
- Evidence: probe P2a. Input: `affiliated_business.disclosure.given=false`, `affiliated_business.bona_fide_error_claimed=true`. Output: `RESPA-AFBA-DISCLOSURE: review_required`, `RESPA-AFBA-DISCLOSURE-CONTENT: not_satisfied`, `RESPA-AFBA-DISCLOSURE-TIMING: not_satisfied`, result Non-Compliant. Probe P2b (late disclosure, error claimed): timing `not_satisfied`, Non-Compliant. Probe P2c (one content item absent, error claimed): content `not_satisfied`, Non-Compliant.
- Fix: specification first. Add `review_required` and the (b)(1)(iii) authority to RESPA-AFBA-DISCLOSURE-CONTENT and RESPA-AFBA-DISCLOSURE-TIMING: a failure with a claimed bona fide error is `review_required`. Then change `_disclosure_content` and `_disclosure_timing`, the catalog `refer` wording and add tests for each rule and for the result (Potential Issue, Review Required).

### RESPA-F05 RESPA-RECORD-RETENTION gives `does_not_apply` when the file records a disclosure that was given
- Severity / dimension / confidence: S1 / C / confirmed (probe). It needs two facts of the case that disagree.
- Regulation: 12 CFR 1024.15(d), `12-cfr-1024-15.xml`: "Any documents provided pursuant to this section shall be retained for 5 years after the date of execution."
- Repository: `specs/regimes/respa.md:396`; `compliance_mcp/respa/rules.py:409-410`; `compliance_mcp/respa/pack/input.schema.json:159`.
- What is wrong: the disclosure of 1024.15(b)(1) is a document provided under that section. When `affiliated_business.disclosure.given` is true and `section_8_documents` is an empty list, the rule says that no document exists. The result can be Compliant with no record of retention.
- Evidence: probe P4. Input: `section_8_documents=[]` (the good case has a disclosure that was given). Output: `RESPA-AFBA-DISCLOSURE: satisfied`, `RESPA-RECORD-RETENTION: does_not_apply`, result Compliant.
- Fix: specification first. `does_not_apply` only when the list is empty and the file does not record a disclosure that was given. When the file records a given disclosure and the list is empty, the rule is `unable_to_determine` with `section_8_documents` as the missing fact. Then change `_retention` and add a test.

### RESPA-F06 The statute that limits 1024.15(b)(1) is not pinned, and the loan estimate decision was made without it
- Severity / dimension / confidence: S2 / A, B / question (for counsel). The words of the statute are confirmed by fetch.
- Regulation: 12 CFR 1024.15(b), `12-cfr-1024-15.xml`: "Paragraph (b)(1) of this section shall not apply to the extent it is inconsistent with section 8(c)(4)(A) of RESPA (12 U.S.C. 2607(c)(4)(A))." 12 U.S.C. 2607(c)(4)(A) (fetched from govinfo, not pinned): "(iii) in the case of a referral by a lender (including a referral by a lender to an affiliated lender), at the time the estimates required under section 2604(c) of this title are provided (notwithstanding clause (i) or (ii))". 12 U.S.C. 2604(c) (fetched): "Each lender shall include with the booklet a good faith estimate of the amount or range of charges for specific settlement services ... as prescribed by the Bureau."
- Repository: `specs/regimes/respa.md:328` ("The date of a loan estimate gives no later date, because the quoted text does not name the loan estimate"); `specs/regimes/issues/respa.md:64-72` (status applied); `compliance_mcp/respa/rules.py:351-356`.
- What is wrong: the applied decision reads only 1024.15(b)(1)(i). The pinned text says that the statute wins where the two differ. The statute names "the estimates required under section 2604(c)", not the form "good faith estimate" of 12 CFR 1024.7. From knowledge, not verified against text: for most closed-end loans the Bureau prescribed the Loan Estimate of 12 CFR 1026.19(e) as the estimate of section 2604(c). If counsel agrees, a lender that gives the disclosure with the Loan Estimate is in time, and the evaluator says `not_satisfied`.
- Evidence: probe P24. Input: `affiliated_business.referred_by="lender"`, `disclosure.date=2026-10-06` (referral 2026-10-05), no `good_faith_estimate_or_statement_date`. Output: `RESPA-AFBA-DISCLOSURE-TIMING: not_satisfied`, result Non-Compliant. The telephone clause of the same statute is in the deferred issue "Other definitions and texts that the pinned files lack" (see the known issues review).
- Fix: pin 12 U.S.C. 2607 (and 2604(c)). Specification: quote 2607(c)(4)(A)(iii). Until counsel answers, a lender referral with a disclosure on or before the recorded date of the estimates of section 2604(c) is `review_required`, not `not_satisfied`. Add `review_required` to the outcomes. Re-open the issue entry with the question for counsel. Then change `_disclosure_timing`, the schema (a fact for the date of the estimates), the catalog and the tests.

### RESPA-F07 The voluntary agreement of 1024.17(f)(2)(iii) is not held
- Severity / dimension / confidence: S2 / A, B / likely.
- Regulation: 12 CFR 1024.17(f)(2)(iii), `12-cfr-1024-17.xml`: "After an initial or annual escrow analysis has been performed, the servicer and the borrower may enter into a voluntary agreement for the forthcoming escrow accounting year for the borrower to deposit funds into the escrow account for that year greater than the limits established under paragraph (c) of this section. Such an agreement shall cover only one escrow accounting year".
- Repository: `specs/regimes/respa.md:436-511` (the three limit rules); `compliance_mcp/respa/rules.py:463-508`; `specs/regimes/issues/respa.md:18-25` (names paragraph (f) as servicing only).
- What is wrong: the text has an exception to the limits of paragraph (c) that can start after the initial analysis. No requirement, issue entry or out-of-scope line holds it. The schema has no fact for it. A deposit above a limit is always `not_satisfied`.
- Evidence: probe P23. Input: `escrow.cushion=700` (limit 600). Output: `RESPA-ESCROW-CUSHION: not_satisfied`, Non-Compliant. No fact of the schema can record the agreement.
- Fix: specification first. Add the quote to RESPA-ESCROW-CUSHION, RESPA-ESCROW-SETTLEMENT-DEPOSIT and RESPA-ESCROW-MONTHLY-PAYMENT. An amount above the limit with a recorded voluntary agreement for one escrow accounting year, made after the initial analysis, is `review_required`. Add the outcome to the two rules that lack it. Then add a schema fact, change the three functions, the catalog fields and the tests.

### RESPA-F08 Escrow payment periods other than monthly are not held
- Severity / dimension / confidence: S2 / A / likely.
- Regulation: 12 CFR 1024.17(a), `12-cfr-1024-17.xml`: "If an escrow account involves biweekly or any other payment period, the requirements in this section shall be modified accordingly."
- Repository: `specs/regimes/respa.md:488-498`; `compliance_mcp/respa/rules.py:491-508`; `compliance_mcp/respa/pack/input.schema.json:188`.
- What is wrong: RESPA-ESCROW-MONTHLY-PAYMENT tests one-twelfth for each account. The schema has only `escrow.monthly_payment`. Loans of an agricultural lender can have quarterly, semi-annual or annual payments. A correct periodic payment that is not monthly fails the rule. No requirement, issue entry or out-of-scope line holds the sentence.
- Evidence: probe P22. Input: `escrow.monthly_payment=900` (a quarterly payment, annual disbursements 3600). Output: `RESPA-ESCROW-MONTHLY-PAYMENT: not_satisfied`, Non-Compliant.
- Fix: specification first. Quote 1024.17(a). Record the number of escrow payments in a year. For 12 the rule is as now. For another number the rule is `review_required` (the text gives no formula), or the limit is the annual payments divided by that number if the owner records this as a reading. Add an issue entry. Then the schema, `_monthly_payment`, catalog and tests.

### RESPA-F09 The separate-document duty of 1024.17(g)(1)(ii) is not held
- Severity / dimension / confidence: S2 / A / confirmed (unambiguous text, no requirement, no issue entry, no out-of-scope line).
- Regulation: 12 CFR 1024.17(g)(1)(ii), `12-cfr-1024-17.xml`: "If the servicer does not incorporate the initial escrow account statement into the HUD-1 or HUD-1A settlement statement, then the servicer shall submit the initial escrow account statement to the borrower as a separate document."
- Repository: `specs/regimes/respa.md:556-579` (RESPA-ESCROW-STATEMENT-CONTENT has no such item); `specs/regimes/issues/respa.md:27-34` (does not name (g)(1)(ii)).
- What is wrong: a duty of the initial statement at settlement has no requirement. Most loans have no HUD-1 now, so the statement must be a separate document.
- Evidence: comparison of the text with the seven items in `compliance_mcp/respa/rules.py:24-26` and `:562-563`.
- Fix: specification first. Add the quote and one item ("the statement is a separate document, or it is part of the HUD-1 or HUD-1A") to RESPA-ESCROW-STATEMENT-CONTENT, or write a new requirement RESPA-ESCROW-STATEMENT-FORM that also holds 1024.17(h)(3) (see the known issues review). Then the schema, `_statement_content`, the catalog field and tests.

### RESPA-F10 The limits of the definition "Refinancing" and the dealer loan sentence are not held
- Severity / dimension / confidence: S2 / A / likely for the gap; question for the effect on coverage.
- Regulation: 12 CFR 1024.2(b) (Refinancing), `12-cfr-1024-2.xml`: "The following shall not be treated as a refinancing, even when the existing obligation is satisfied and replaced by a new obligation with the same lender ...: (1) A renewal of a single payment obligation with no change in the original terms; (2) A reduction in the annual percentage rate ...; (3) An agreement involving a court proceeding; (4) A workout agreement ...; and (5) The renewal of optional insurance". 12 CFR 1024.5(b)(7), `12-cfr-1024-5.xml`: "Neither the creation of a dealer loan or dealer consumer credit contract, nor the first assignment of such loan or contract to a lender, is a secondary market transaction".
- Repository: `specs/regimes/respa.md:207` ("the transaction is a new loan or a refinancing"); `compliance_mcp/respa/pack/input.schema.json:77`; `compliance_mcp/respa/rules.py:228-244`.
- What is wrong: the specification uses the defined term "refinancing" for `applies` and does not hold the five transactions that the definition removes. The enum has no value for a renewal, a rate reduction or a workout. The file must record `new_loan` or `refinancing`, and the loan gets each duty. An agricultural lender renews single-payment notes often. The dealer loan sentence of (b)(7) also has no place.
- Evidence: the enum at `input.schema.json:77` against the text.
- Fix: specification first. Quote the definition in RESPA-EXEMPT-TRANSACTION. Add a transaction kind for a change that the definition does not treat as a refinancing. Its outcome is `unable_to_determine` until counsel says if such a change is a new covered loan. Write the question in the issue file. State that the first assignment of a dealer loan is not a secondary market transfer. Then the schema enum, `_transaction`, catalog field and tests.

### RESPA-F11 RESPA-COVERAGE-LENDER drops the "creditor" condition and the State agency exclusion of paragraph (1)(ii)(D)
- Severity / dimension / confidence: S2 / B, C / confirmed (probe and text). An association that the Farm Credit Administration regulates meets (1)(ii)(A), so this path does not decide its loans.
- Regulation: 12 CFR 1024.2(b) (Federally related mortgage loan)(1)(ii)(D), `12-cfr-1024-2.xml`: "Is made in whole or in part by a "creditor," as defined in section 103(g) of the Consumer Credit Protection Act (15 U.S.C. 1602(g)), that makes or invests in residential real estate loans aggregating more than $1,000,000 per year. For purposes of this definition, the term "creditor" does not include any agency or instrumentality of any State".
- Repository: `specs/regimes/respa.md:80` and `:100-101` (the quote starts at "that makes or invests"); `compliance_mcp/respa/rules.py:149-151`; `compliance_mcp/respa/pack/input.schema.json:45`.
- What is wrong: the quote leaves out the two conditions on the lender. The rule gives `applies` for any lender with more than $1,000,000 a year.
- Evidence: probe P10. Input: each lender fact false, `lender.annual_residential_real_estate_loans=1000001`. Output: `RESPA-COVERAGE-LENDER: applies`.
- Fix: specification first. Extend the (D) quote to the whole sentence and add the exclusion sentence. The (D) fact is true only when the file records that the lender is such a creditor and is not a State agency or instrumentality. Then two schema facts, `_lender`, catalog fields and `LenderTests`.

### RESPA-F12 Section 1024.3 (electronic form) is not pinned, and `separate_paper` cannot record an electronic disclosure
- Severity / dimension / confidence: S2 / A / likely. The text of 1024.3 is confirmed by fetch.
- Regulation: 12 CFR 1024.3 (fetched from eCFR, 2026-12-07, not pinned): "The disclosures required by this part may be provided in electronic form, subject to compliance with the consumer consent and other applicable provisions of the Electronic Signatures in Global and National Commerce Act". 12 CFR 1024.15(b)(1), `12-cfr-1024-15.xml`: "The disclosures must be provided on a separate piece of paper".
- Repository: `specs/regimes/respa.md:284-285`; `compliance_mcp/respa/rules.py:310-311`; `compliance_mcp/respa/pack/input.schema.json:128`; `specs/regimes/issues/respa.md:14` (the list of sections that are not pinned does not name 1024.3).
- What is wrong: a rule of the same part permits electronic form for each disclosure of the part. The specification does not hold it and the issue file does not name it. A disclosure that was sent as a separate electronic document with consent has no "paper". The file must record `separate_paper` false (a failure) or true (not exact). The rule also bears on the delivery of the initial escrow account statement.
- Evidence: comparison of the fetched text with the schema fact.
- Fix: pin 12 CFR 1024.3. Specification: in RESPA-AFBA-DISCLOSURE, "separate" means a separate paper, or a separate electronic document with the consumer consent of the E-Sign Act. Ask counsel to confirm. Then schema facts (electronic form, consent recorded), `_disclosure`, catalog fields and tests. Use the same pattern as RESPA-COUNSELING-LIST-FORM.

### RESPA-F13 Each rule message is a fixed sentence that states compliance for every outcome
- Severity / dimension / confidence: S3 / D / confirmed (probe).
- Regulation: 12 CFR 1024.5(b)(2), `12-cfr-1024-5.xml`: "An extension of credit primarily for a business, commercial, or agricultural purpose". 12 CFR 1024.17(c)(6): "A servicer must not practice pre-accrual." 1024.17(g)(1): "within 45 calendar days of settlement".
- Repository: `compliance_mcp/respa/rules.py`, the 25 message strings at lines 121, 145, 161, 168, 173, 206, 230, 254, 272, 302, 319, 333, 363, 387, 406, 438, 465, 479, 493, 513, 524, 553, 573, 606, 627; `compliance_common/templates/examiner.py:70-71` (the Condition of a finding is the message).
- What is wrong: each message states the rule as met. The same sentence goes with `not_satisfied`, `does_not_apply` and `unable_to_determine`. For a failure the record says the opposite of the fact. For the most frequent case of an agricultural lender the record says that the credit is not agricultural. The outcome `does_not_apply` on a rule with the name RESPA-EXEMPT-... also reads as "the exemption does not apply", which is the opposite of its meaning. Two messages are loose: line 524 says "in 45 days" (the text: 45 calendar days of settlement); line 406 says "The records of referral fees" (the text: "documents provided pursuant to this section").
- Evidence: probe M1. Input: `primary_purpose="agricultural"`. Output: `RESPA-EXEMPT-BUSINESS-PURPOSE does_not_apply | The credit is not primarily for a business, commercial or agricultural purpose (12 CFR 1024.5(b)(2)).` Probe M2. Input: `escrow.uses_pre_accrual=true`. Output: "Requirement: RESPA-ESCROW-PREACCRUAL, ...: The escrow account must not use pre-accrual. Condition: The account does not use pre-accrual (12 CFR 1024.17(c)(6)). Basis: Not satisfied: the facts break the rule."
- Fix: no change of the specification. In `rules.py` write one message for each outcome of each rule. A failure message says what the record showed, with the recorded amounts and dates (for example the cushion and its limit). A coverage message for `does_not_apply` says which recorded fact puts the loan outside Regulation X. Add a test that the message of a `not_satisfied` result is not the message of a `satisfied` result. Run `tests/test_code_wording_citations.py`.

### RESPA-F14 Messages cite parent paragraphs, and two authorities exist only to support them
- Severity / dimension / confidence: S3 / B, D / confirmed.
- Regulation: 12 CFR 1024.17(c)(5), `12-cfr-1024-17.xml`: "The cushion must be no greater than one-sixth". 12 CFR 1024.20(a)(1), `12-cfr-1024-20.xml`: "not later than three business days".
- Repository: `compliance_mcp/respa/rules.py:121`, `:145`, `:161` (cite "12 CFR 1024.2(b)", the whole list of definitions); `:465` ("1024.17(c)"); `:573` ("12 CFR 1024.20(a)"); `:465`, `:479`, `:493` (no "12 CFR"); `specs/regimes/respa.md:461-462` and `:615-616`; `prompts/respa.md:75-76`.
- What is wrong: the Output Contract tells the narrator "Do not cite a whole section, a parent paragraph". The code-written messages do that. Two authorities, "12 CFR 1024.17(c)" and "12 CFR 1024.20(a)", were added to make the parent cites pass (issue "Citations in code-written wording with no authority"). Their quotes are the text of (c)(1) and (a)(1), so the cite does not name the paragraph of the quote. Three escrow messages leave out "12 CFR".
- Evidence: the message strings and the two authority entries.
- Fix: specification first. Remove the two parent authorities. In `rules.py` cite the exact paragraphs: the definition paragraphs for the three coverage messages, "12 CFR 1024.17(c)(5) and (c)(8)" for the cushion, "12 CFR 1024.20(a)(1)" for the list. Add "12 CFR" to lines 465, 479 and 493. Update the catalog cites (the checker compares them). Run `check_regime_spec.py --export respa`, `trace_spec.py respa` and `tests/test_code_wording_citations.py`.

### RESPA-F15 Rules depend on pinned paragraphs that are not their authorities
- Severity / dimension / confidence: S3 / B / confirmed.
- Regulation and repository, one line for each:
  - RESPA-REFERRAL-FEE (`specs/regimes/respa.md:232`, schema `input.schema.json:91-94`): the permitted kinds are 12 CFR 1024.14(g)(1)(i) to (vii) ("Section 8 of RESPA permits: ..."). No authority quotes (g)(1). The narrator cannot cite it.
  - RESPA-AFBA-REQUIRED-USE (`respa.md:353`): 12 CFR 1024.2(b) (Required use), with "the offering of a package ... or the offering of discounts or rebates to consumers for the purchase of multiple settlement services does not constitute a required use". No authority. The exception is not in the specification.
  - RESPA-COUNSELING-LIST-TIMING (`respa.md:583-587`): 12 CFR 1024.2(b) (Business day) and (Application), and 12 CFR 1024.20(a)(3) ("A mortgage broker or dealer may provide the list"). The prose uses all three. No authority.
  - RESPA-COUNSELING-LIST-SOURCE (`respa.md:625`): 12 CFR 1024.20(a)(1)(i) ("The Web site maintained by the Bureau"). No authority.
  - RESPA-ESCROW-STATEMENT-TIMING (`respa.md:537-544`): 12 CFR 1024.17(b) (Delivery) ("the placing of a document in the United States mail, first-class postage paid ... Hand delivery also constitutes delivery") and (Submission). The rule reads a "delivery date". No authority.
- What is wrong: an outcome of each rule rests on text that the record does not carry. The catalog and the narrator can cite only the authorities of the rule.
- Evidence: comparison of each requirement block with the pinned text.
- Fix: specification only. Add one authority with a quote for each paragraph above. For Required use also write the exception in the prose (the recorded fact uses the definition). Then `check_regime_spec.py --export respa` and update the catalog cites.

### RESPA-F16 Three quotes stop before the base of the fraction
- Severity / dimension / confidence: S3 / B / confirmed.
- Regulation: 12 CFR 1024.17(c)(1)(i), `12-cfr-1024-17.xml` lines 32-33: "a cushion that shall be no greater than one-sixth (1/6) of the estimated total annual payments from the escrow account." (c)(1)(ii): "one-twelfth (1/12) of the total annual escrow payments which the servicer reasonably anticipates paying from the account." (c)(5): "one-sixth (1/6) of the estimated total annual disbursements from the escrow account."
- Repository: `specs/regimes/respa.md:453`, `:484`, `:506`, `:509`.
- What is wrong: each quote ends at "one-sixth" or "one-twelfth". The pinned XML has a line break and an `<FR>` element after those words, so the quote stops there. The amount that the fraction applies to is not in a quote of RESPA-ESCROW-SETTLEMENT-DEPOSIT or RESPA-ESCROW-MONTHLY-PAYMENT.
- Evidence: the four quotes against the source lines.
- Fix: specification only. Add a second quote for each: "of the estimated total annual payments from the escrow account.", "of the total annual escrow payments which the servicer reasonably anticipates paying from the account." and "of the estimated total annual disbursements from the escrow account." Each is 30 characters or more and is in the pinned text. Then the export and the catalog cites.

### RESPA-F17 Institution readings are under mark V, and the Scope says that there is none
- Severity / dimension / confidence: S3 / B / confirmed for the text; the Commentary part is from knowledge.
- Regulation: 12 CFR 1024.17(c)(1)(ii), `12-cfr-1024-17.xml`: "a monthly sum equal to one-twelfth". 12 CFR 1024.5(b)(2), `12-cfr-1024-5.xml`: "as defined by 12 CFR 1026.3(a)(1) of Regulation Z. Persons may rely on Regulation Z in determining whether the exemption applies." 12 CFR 1024.2(b) (Regulation Z), `12-cfr-1024-2.xml`: "and includes the Commentary on Regulation Z."
- Repository: `specs/regimes/respa.md:25` ("This specification has no institution policy value"); `:493` and `:498` (limit rounded up to the next cent); `:134` ("The lender finds the primary purpose from the use of the largest part of the proceeds"); `compliance_mcp/respa/rules.py:502`; `compliance_mcp/respa/pack/thresholds.yaml:9` (start date "made up for the demonstration"); `tests/test_respa_evaluator.py:459`.
- What is wrong: (1) The rounding to the next cent is an owner decision. The text states no rounding. It is a less restrictive reading inside a rule with mark V. (2) The "largest part of the proceeds" test is an owner decision. The pinned text sends the reader to Regulation Z and its Commentary. From knowledge, not verified against text: the Commentary to 1026.3(a) gives a list of factors and no proceeds-share test. The evaluator reads only the recorded purpose, so no outcome changes. (3) The start date of the pack values is made up, and a review date before 2026-01-01 gives `unable_to_determine` for rules whose text is older.
- Evidence: the lines above; `ClassificationTests.test_a_review_date_outside_the_pack_values_is_not_a_pass`.
- Fix: specification only. Change line 25 to name the three institution readings. In RESPA-ESCROW-MONTHLY-PAYMENT label the rounding as an institution reading (policy mark P for that sentence, or a note that counsel must confirm). In RESPA-EXEMPT-BUSINESS-PURPOSE say that the lender applies 12 CFR 1026.3(a)(1) and its Commentary and records the result; move the proceeds test to the issue file as institution practice. Pin 12 CFR 1026.3 so that the rule can quote (a)(1).

### RESPA-F18 Catalog wording states exemption conditions as duties and drops a condition
- Severity / dimension / confidence: S3 / D / likely (items 1 and 2 are a question for counsel).
- Regulation: 12 CFR 1024.15(b), `12-cfr-1024-15.xml`: "An affiliated business arrangement is not a violation of section 8 of RESPA (12 U.S.C. 2607) and of § 1024.14 if the conditions set forth in this section are satisfied." 12 CFR 1024.5(b)(4), `12-cfr-1024-5.xml`: "unless within two years from the date of the settlement of the loan".
- Repository: `compliance_common/templates/catalog/respa.yaml:80` ("needs a written disclosure"), `:104` ("must not require"), `:48`, and lines 209, 214, 219, 279, 314, 319, 324 ("this federal home loan law").
- What is wrong: (1) Paragraph (b) gives the conditions of an exemption. The Scope of the specification says so. The catalog says "needs" and "must not". (2) A failed condition alone gives the result Non-Compliant. The text says that the arrangement loses the exemption; a violation also needs a thing of value under 1024.14. The evaluator cannot make that conclusion. (3) The requirement of RESPA-EXEMPT-VACANT-LAND leaves out "within two years of settlement". (4) "this federal home loan law" is not a name of RESPA and is near the name of the Federal Home Loan Bank Act.
- Evidence: the catalog lines against the text.
- Fix: catalog. Line 80: "The exemption for an affiliated business arrangement needs a written disclosure ...". Line 104: "The exemption is lost when the person who refers requires the use ...". Line 48: add "within two years of settlement". Fields: "the federal settlement procedures law (RESPA)". Add an issue entry with the question for counsel on item 2. Run `trace_spec.py respa`.

### RESPA-F19 RESPA-REFERRAL-FEE reads a missing price fact and a missing repeated-receipt fact as `satisfied`
- Severity / dimension / confidence: S3 / B, C / likely.
- Regulation: 12 CFR 1024.14(e), `12-cfr-1024-14.xml`: "When a thing of value is received repeatedly and is connected in any way with the volume or value of the business referred, the receipt of the thing of value is evidence". (g)(2): "If the payment of a thing of value bears no reasonable relationship to the market value of the goods or services provided, then the excess is not for services or goods actually performed or provided."
- Repository: `specs/regimes/respa.md:234-237`; `compliance_mcp/respa/rules.py:258-264`; `input.schema.json:95-96`.
- What is wrong: the rule makes the two facts decide `review_required`, but it does not ask for them. A payment with a recorded kind and no other fact is `satisfied`. The same regime gives `unable_to_determine` for a charge with no duplicate fact (RESPA-UNEARNED-FEE). The header of the specification says "A fact that is not recorded is never compliance". RESPA-UNEARNED-FEE has the same pattern for `added_service_by_referral_source` (`rules.py:278-285`).
- Evidence: probe P8. Input: `referral_payments=[{"permitted_kind": "bona_fide_compensation"}]`. Output: `RESPA-REFERRAL-FEE: satisfied`, result Compliant, no missing fact.
- Fix: specification first. In RESPA-REFERRAL-FEE, `unable_to_determine` also when a recorded payment has no fact for repeated receipt or for the relation of the price to market value (the price fact for the kinds of (g)(1)(i) to (iv)). In RESPA-UNEARNED-FEE, name the added-service facts in `unable_to_determine`. Then `_referral_fee`, `_unearned_fee`, two catalog fields and tests.

### RESPA-F20 The scope note and the prompt leave out limits of the evaluator
- Severity / dimension / confidence: S3 / D / confirmed.
- Regulation: 12 CFR 1024.5(d), `12-cfr-1024-5.xml`: "Sections 1024.6, 1024.7, 1024.8, 1024.10, and 1024.33(a) do not apply to a federally related mortgage loan". 12 CFR 1024.15(c) (Control): "more than 20 percent of the voting interests".
- Repository: `compliance_mcp/respa/regime.yaml:5`; `prompts/respa.md:41`; `specs/regimes/respa.md:42-47`.
- What is wrong: the scope note names servicing, escrow duties after closing, and the booklet and settlement statement. It does not name the good faith estimate, which the Out of scope section names. It does not say that the evaluator takes the third business day, the affiliate relationship and the permitted kind of a payment from the file and does not decide them. An examiner reads the scope note as the list of limits.
- Evidence: the three texts side by side.
- Fix: `regime.yaml` scope note: add the good faith estimate and one sentence on the recorded results (business day, affiliate relationship, kind of payment). Prompt body line 41: the same words, through `python3 -m builders.build body --domain respa`. Run `python3 -m builders.build verify-prompts`.

### RESPA-F21 The examiner paragraph of RESPA-COVERAGE-LENDER does not fit the 115-word limit
- Severity / dimension / confidence: S3 / D / confirmed (probe).
- Regulation: 12 CFR 1024.2(b) (Federally related mortgage loan)(1)(ii), `12-cfr-1024-2.xml`: "For which one of the following paragraphs applies."
- Repository: `compliance_common/templates/catalog/respa.yaml:15` (six cites, 370 characters); `compliance_mcp/respa/regime.yaml:6` (`examiner_limit: 115`); `compliance_common/templates/examiner.py:151-158`.
- What is wrong: when the lender facts are missing, the paragraph of this rule needs 118 words in its shortest form. The strict renderer raises `LimitError`. The runtime sends a draft with `over_limit` true and a word limit that the model cannot meet, because the model must keep the whole cite.
- Evidence: probe 4. Input: the good case with no `lender` object (and the empty case). Output: `LimitError: RESPA-COVERAGE-LENDER needs 118 words in the compact form; the respa limit is 115`.
- Fix: specification first. Use one parent phrase for the six cites in the catalog form, or shorten the cite text ("12 CFR 1024.2(b) (Federally related mortgage loan)(1)(ii)(A) to (F)") if the checker permits a range, or raise `examiner_limit`. Add a test that renders the empty case in strict mode.

### RESPA-F22 Coverage that is not determined, with one recorded failure, gives Non-Compliant; the specification has no result mapping
- Severity / dimension / confidence: S3 / C, D / question. Other regimes of the repository do the same.
- Regulation: 12 CFR 1024.5(a), `12-cfr-1024-5.xml`: "RESPA and this part apply to federally related mortgage loans, except as provided in paragraphs (b) and (d) of this section."
- Repository: `compliance_mcp/respa/rules.py:659-669` and `:686-692`; `specs/regimes/respa.md:31-38` (no line on the classification, the status or the compliance result).
- What is wrong: when a coverage fact is missing and a duty rule fails, the record says classification Unable To Determine and result Non-Compliant. A duty of Regulation X exists only for a covered loan. The result states a conclusion that the evaluator cannot make. The specification does not say how the outcomes make the classification, the status and the result, so the code has no specification to follow here.
- Evidence: probe P1. Input: no `primary_purpose`, `escrow.uses_pre_accrual=true`. Output: classification Unable To Determine, status Unable To Determine, result Non-Compliant.
- Fix: specification first. Add a section "Classification and result" that states the mapping of `rules.py:649-692`. Decide (owner) if a failure with coverage not determined is Non-Compliant or Potential Issue, and write the decision. Then the code and a test in `ClassificationTests`.

### RESPA-F23 One fact `reverse_mortgage` serves two definitions
- Severity / dimension / confidence: S3 / B, C / likely.
- Regulation: 12 CFR 1024.2(b) (Federally related mortgage loan)(1)(ii)(F), `12-cfr-1024-2.xml`: "a home equity conversion mortgage ... issued by any maker of mortgage loans specified in paragraphs (1)(ii)(A) through (D)". 12 CFR 1024.20(c)(1), `12-cfr-1024-20.xml`: "a reverse mortgage transaction subject to 12 CFR 1026.33(a)".
- Repository: `compliance_mcp/respa/pack/input.schema.json:16`; `compliance_mcp/respa/rules.py:148` and `:574-576`.
- What is wrong: the schema describes the fact with the words of paragraph (F). The list rule uses the same fact for the exemption of 1024.20(c)(1), which has another test (Regulation Z 1026.33(a)). The same fact also gives `applies` in the lender rule with no check of the maker.
- Evidence: the two uses in `rules.py`.
- Fix: specification first. Name two facts: the coverage fact of (F) and "reverse mortgage transaction subject to 12 CFR 1026.33(a)" for RESPA-COUNSELING-LIST-TIMING. Then the schema, `_list_timing`, catalog field and tests.

### RESPA-F24 Test gaps
- Severity / dimension / confidence: S4 / E / confirmed.
- Regulation: the time limits of 12 CFR 1024.20(a)(1) and (a)(5), 1024.17(c)(2), 1024.5(b)(3) and (b)(4).
- Repository: `tests/test_respa_evaluator.py`.
- What is wrong: no test has these cases. Probes show the current answers.
  - A list provided on the third business day (probe P20: `satisfied`).
  - An analysis on the date of the account (probe P21: `satisfied`).
  - A denial one day after the last day (must not give `does_not_apply`).
  - A construction loan with a term of 23 months; a home 25 months after settlement.
  - A list provided by `other` (probe P12: timing `not_satisfied`, source and form `satisfied`).
  - The result, not only the rule outcome, for a claimed bona fide error and for a home equity line (RESPA-F02, RESPA-F04).
  - A strict render of the examiner paragraphs for the empty case (RESPA-F21).
  - A failure together with a coverage fact that is missing (RESPA-F22).
- Evidence: the test file; probes P12, P20, P21.
- Fix: add the cases to the test classes of each rule.

### RESPA-F25 Notes
- Severity / dimension / confidence: S4 / C, D / confirmed.
- Regulation: as named in each note.
- Repository and note:
  - `input.schema.json:137` and `:141`: `lender_requires_provider` (timing rule) and `use_required` with `required_by` (required-use rule) record one thing. Probe P11: `lender_requires_provider=true` with `use_required=false` passes both rules. Add a consistency check or use one fact.
  - `input.schema.json:224`: the value `other` of `delivery_method` has no description. 12 CFR 1024.20(a)(4) permits delivery "by other means", so `other` must mean "not delivered". Probe P25 gives `not_satisfied`.
  - `specs/regimes/respa.md:207`: "permission is required and obtained". The schema has no fact for "obtained"; the code reads only the right to approve (`rules.py:235`). The outcome agrees with 1024.5(b)(5).
  - `specs/regimes/respa.md:326`: "a statement under section 1024.7(d)". The fetched 12 CFR 1024.7(d) is now "Content and form of GFE" and names no statement. The fact can stay; say in the issue file that the cross-reference is old.
  - `rules.py:357`: "no later than the time of each referral" is tested by date. A disclosure on the day of the referral, after the referral, passes. State this limit in the specification.
  - `sample_loan.json` (`respa_case`): the result is Compliant with each escrow amount exactly at its limit and a list on the first business day. `section_8_documents` holds "closing-file" with no affiliated referral; the text names no such document. The dates of the loan are in 2024 and the values come from the review date 2026-12-09; the text did not change between them.
  - The specification uses "settlement"; the scope note and the prompt say "after closing". 12 CFR 1024.2(b) (Settlement) permits "closing". Use one term.
  - When no list was provided after the last day, three rules fail for one missing document (timing, source, form).
- Fix: small edits with the steps of the related findings.

## Known issues review

- Booklet, good faith estimate, settlement statement and other sections | class 1 | A scope decision of the owner that can stay open; 12 CFR 1024.12 (fetched: no fee for "escrow account statements required pursuant to section 10 of RESPA") is the one section that touches a document in scope, and the entry does not name 12 CFR 1024.3 (RESPA-F12).
- Escrow duties after the loan closes | class 1 | Servicing duties stay out of scope; correct the entry, because 1024.17(f)(2)(iii) is an exception at origination (RESPA-F07).
- Other escrow duties that are left out | class 3 | The entry says that 1024.17(h) is a format in documents that are not pinned, but (h)(3) is pinned text with duties ("the statement shall indicate each payment and disbursement date", "shall identify each taxing body or insurer") and belongs in the content rule now; (k)(4) is a prohibition at loan approval that one recorded fact can decide; (g)(2) is part of RESPA-F01; (c)(7) and (c)(9) can stay open.
- RESPA-EXEMPT-VACANT-LAND: the two sentences differ | class 1 | A real question for counsel; the reading is recorded as the more restrictive one.
- Other definitions and texts that the pinned files lack | class 3 | The pinned 1024.15(b) says that (b)(1) does not apply where the statute differs, and the fetched 12 U.S.C. 2607(c)(4)(A)(ii) permits a written disclosure "in the case of a referral made by telephone, within 3 business days after the referral by telephone" with an abbreviated verbal disclosure; the evaluator gives `not_satisfied` for each disclosure dated after the referral, so pin the statute and add the telephone case (with RESPA-F06). The other texts of the entry can stay open.
- RESPA-ESCROW-MONTHLY-PAYMENT: amount to maintain the cushion | class 1 | The text gives no amount for one month; `review_required` is correct until counsel answers.
- RESPA-COUNSELING-LIST-TIMING: home equity lines and business days | class 2 for the home equity line, class 1 for the calendar | The fetched 12 CFR 1026.40(b) requires the disclosures "at the time an application is provided to the consumer" or "not later than three business days following receipt of a consumer's application" in three named cases, so it gives no later day than 1024.20(a)(1) (the Regulation Z business day is from knowledge); pin 1026.40 and make a late or missing list on a home equity line `not_satisfied`. The institution calendar stays a recorded fact.
- Counseling list: more than one lender or applicant | class 2 | The pinned (a)(6) answers it: one list to any applicant with primary liability is enough and the lenders agree who provides it; state this in RESPA-COUNSELING-LIST-TIMING with the (a)(6) quote and close the entry.
- Section 8: duties that a loan file cannot show | class 1 | An institution process question with a recorded owner decision; it can stay open, and RESPA-F20 asks that the scope note say it.

## Narrative facts

- Rule messages: 25 of 25 are one fixed sentence for every outcome. 0 vary with the facts. Each sentence states the rule as met, so the Condition of a finding repeats the Requirement and, for a failure, says the opposite of the record (RESPA-F13).
- Longest cite lists in the catalog: RESPA-COVERAGE-LENDER (6 cites, 370 characters), RESPA-COUNSELING-LIST-TIMING (6 cites, 124 characters), RESPA-COVERAGE-SECURITY (4 cites, 233 characters). RESPA-ESCROW-CUSHION, RESPA-EXEMPT-TRANSACTION and RESPA-EXEMPT-TEMPORARY-FINANCING also have 4.
- Repeated cites: 8 catalog entries print one cite two times or more, because the specification has one authority for each quote. RESPA-EXEMPT-TEMPORARY-FINANCING prints "12 CFR 1024.5(b)(3)" four times (probe M3: "Requirement: RESPA-EXEMPT-TEMPORARY-FINANCING, 12 CFR 1024.5(b)(3); 12 CFR 1024.5(b)(3); 12 CFR 1024.5(b)(3); 12 CFR 1024.5(b)(3): ..."). The others are RESPA-EXEMPT-VACANT-LAND, RESPA-EXEMPT-TRANSACTION, RESPA-UNEARNED-FEE, RESPA-AFBA-DISCLOSURE, RESPA-ESCROW-SETTLEMENT-DEPOSIT, RESPA-ESCROW-MONTHLY-PAYMENT and RESPA-ESCROW-STATEMENT-CONTENT.
- Long requirement sentences: 0. Each catalog `requirement` is one sentence. The longest has 23 words (RESPA-EXEMPT-VACANT-LAND).
- One examiner paragraph cannot fit its limit (RESPA-F21).
- The catalog has 90 field entries. 7 have the route `customer`; all 7 are coverage facts (the property, the purpose and the plans for vacant land). No duty of the institution goes to the customer.

## Proposed plan steps

Each specification step raises `revision` by one and ends with `python3 scripts/check_regime_spec.py --export respa` and `python3 scripts/check_regime_spec.py respa`. A specification step that changes outcomes makes `trace_spec.py respa` fail until its evaluator step is done, so run each pair in sequence.

1. Pin the texts that the pinned sections make controlling. Findings: RESPA-F06, RESPA-F12, RESPA-F17, known issues 5 and 7. Files: `compliance_mcp/respa/pack/sources/` (12 U.S.C. 2604 and 2607, 12 CFR 1024.3, 1026.3, 1026.40), `compliance_mcp/respa/pack/manifest.yaml`, `builders/sources.yaml`. Check: `scripts/check_regime_spec.py respa`.
2. Specification: authorities, quotes and marks, no outcome change. Findings: RESPA-F14, RESPA-F15, RESPA-F16, RESPA-F17. Files: `specs/regimes/respa.md`, `specs/regimes/issues/respa.md`, `compliance_mcp/respa/pack/authorities.yaml`, `compliance_common/templates/catalog/respa.yaml` (cites), `compliance_mcp/respa/rules.py` (cites in messages only). Check: `PYTHONPATH=tests scripts/trace_spec.py respa`, `tests/test_code_wording_citations.py`.
3. Specification: initial escrow account statement (each account at settlement, separate document, payees of (h)(3)). Findings: RESPA-F01, RESPA-F09, known issue 3. Files: `specs/regimes/respa.md`, `specs/regimes/issues/respa.md`. Check: `scripts/check_regime_spec.py respa`.
4. Evaluator and tests for step 3. Files: `compliance_mcp/respa/rules.py`, `pack/input.schema.json`, `tests/test_respa_evaluator.py` (`StatementTimingTests`, `StatementContentTests`), `tests/fixtures/regimes/respa.json`, catalog fields. Check: `tests.test_respa_evaluator`, `trace_spec.py respa`.
5. Specification: escrow limits (voluntary agreement, payment period, (k)(4)). Findings: RESPA-F07, RESPA-F08, known issue 3. Files: `specs/regimes/respa.md`, `specs/regimes/issues/respa.md`. Check: `scripts/check_regime_spec.py respa`.
6. Evaluator and tests for step 5. Files: `rules.py`, `input.schema.json`, `tests/test_respa_evaluator.py` (`CushionTests`, `SettlementDepositTests`, `MonthlyPaymentTests`), catalog fields. Check: `tests.test_respa_evaluator`, `trace_spec.py respa`.
7. Specification: counseling list (missing list before the last day, home equity line by 1026.40(b), (a)(6), the two reverse mortgage facts). Findings: RESPA-F02, RESPA-F23, known issues 7 and 8. Files: `specs/regimes/respa.md`, `specs/regimes/issues/respa.md`. Check: `scripts/check_regime_spec.py respa`.
8. Evaluator and tests for step 7. Files: `rules.py`, `input.schema.json`, `tests/test_respa_evaluator.py` (`ListTimingTests`, `ListSourceTests`, `ListFormTests`), catalog. Check: `tests.test_respa_evaluator`, `trace_spec.py respa`.
9. Specification: affiliated business arrangement (return rule, bona fide error in three rules, retention against a given disclosure, electronic form). Findings: RESPA-F03, RESPA-F04, RESPA-F05, RESPA-F12. Files: `specs/regimes/respa.md`, `specs/regimes/issues/respa.md`. Check: `scripts/check_regime_spec.py respa`.
10. Evaluator and tests for step 9. Files: `rules.py`, `input.schema.json`, `tests/test_respa_evaluator.py` (`ReturnTests`, `DisclosureTests`, `DisclosureContentTests`, `DisclosureTimingTests`, `RetentionTests`), catalog. Check: `tests.test_respa_evaluator`, `trace_spec.py respa`.
11. Specification and evaluator: timing of the disclosure by the statute (telephone referral, estimates of section 2604(c)). Findings: RESPA-F06, known issue 5. Files: `specs/regimes/respa.md`, `specs/regimes/issues/respa.md` (question for counsel), `rules.py`, `input.schema.json`, `DisclosureTimingTests`, catalog. Check: `tests.test_respa_evaluator`, `trace_spec.py respa`.
12. Specification and evaluator: coverage (creditor condition, transactions that are not a refinancing, dealer loans). Findings: RESPA-F10, RESPA-F11. Files: `specs/regimes/respa.md`, `specs/regimes/issues/respa.md`, `rules.py`, `input.schema.json`, `LenderTests`, `TransactionTests`, catalog. Check: `tests.test_respa_evaluator`, `trace_spec.py respa`.
13. Specification and evaluator: facts that RESPA-REFERRAL-FEE and RESPA-UNEARNED-FEE must have. Finding: RESPA-F19. Files: `specs/regimes/respa.md`, `rules.py`, `ReferralFeeTests`, `UnearnedFeeTests`, catalog fields, `sample_loan.json` if a fact becomes necessary. Check: `tests.test_respa_evaluator`, `trace_spec.py respa`, the every-regime fixture test.
14. Specification and evaluator: the section "Classification and result" and the owner decision on a failure with coverage not determined. Finding: RESPA-F22. Files: `specs/regimes/respa.md`, `rules.py`, `ClassificationTests`. Check: `tests.test_respa_evaluator`.
15. Evaluator: one message for each outcome, with the recorded amounts and dates. Findings: RESPA-F13, RESPA-F25. Files: `rules.py`, `tests/test_respa_evaluator.py`. Check: `tests.test_respa_evaluator`, `tests/test_code_wording_citations.py`.
16. Tests: the boundary cases. Finding: RESPA-F24. Files: `tests/test_respa_evaluator.py`. Check: `tests.test_respa_evaluator`.
17. Catalog: wording of the exemption conditions, the two-year condition, the customer wording, and the cite list or limit of RESPA-COVERAGE-LENDER. Findings: RESPA-F18, RESPA-F21. Files: `compliance_common/templates/catalog/respa.yaml`, `compliance_mcp/respa/regime.yaml` (`examiner_limit`), one strict-render test. Check: `trace_spec.py respa`, the new test.
18. Scope note and prompt body. Finding: RESPA-F20. Files: `compliance_mcp/respa/regime.yaml`, `prompts/respa.md` through `python3 -m builders.build body --domain respa`. Check: `python3 -m builders.build verify-prompts`.
