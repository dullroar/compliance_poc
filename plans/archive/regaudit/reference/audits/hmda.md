---
gist: "Read me when: you work on a finding of the regulation audit of the regime `hmda` (2026-12-11), or you review what the audit found."
---

> Audit record of 2026-12-11, model Claude Fable 5.2 at high effort, read-only. It is the reading of a model, not a legal review. `<audit work folder>` is the work folder of the auditor: the probe scripts and the fetched regulation text are not kept in the repository. Each probe input and output that a finding needs is in the finding. The brief of the audit is [audit-brief.md](../audit-brief.md).

# Audit: hmda (Home Mortgage Disclosure Act (Regulation C)), specification revision 2
Auditor: Claude Fable 5.2, effort high, 2026-12-11. Method: brief of 2026-12-11.

## Verdict

NEEDS WORK. 20 findings: 4 S1, 4 S2, 6 S3, 6 S4. In addition, 5 of the 18 deferred issues are in class 3 (fix now); each of the 5 is a wrong answer that a probe confirmed. The other deferred issues are 8 in class 2 and 5 in class 1.

The three that matter most:

1. HMDA-F01. The evaluator gives `not_satisfied` (Non-Compliant) for "not applicable" reports that the official interpretations of part 1003 (Supplement I) say are the correct report: property address not known, no prepayment penalty, loan with no definite term, income for a multifamily loan, "initially payable" not decided, location not known for an application. The pinned text is silent on each. Supplement I is part of 12 CFR part 1003 and is not pinned.
2. HMDA-F05. The agricultural-purpose exclusion (1003.3(c)(9)) has two prongs in comment 3(c)(9)-1: the use of the funds, or a dwelling located on real property used primarily for agricultural purposes (a farm). The specification, the schema and the wording hold only the first prong. For an ACA this is the main coverage question.
3. The deferred issue "HMDA preapproval requests". The pinned text of 1003.2(b)(2) and 1003.4(a) decides it. The evaluator gives Compliant for a preapproval "requested" on an open-end line, a reverse mortgage, a multifamily dwelling, a purchased loan and a denied or withdrawn application.

What is sound: each of the 13 exclusions of 1003.3(c) has a rule with the right paragraph and the right boundary (`< 500`, `< 25` in either year, `< 200` in either year, `>= 500` removes the partial exemption). The optional-data list of `lar_items.yaml` is equal to 1003.3(d)(1)(iii). Each of the 38 items of 1003.4(a) has a requirement with a quote from its own paragraph. The pins are current.

## Checks run

- `.venv/bin/python scripts/check_regime_spec.py hmda`: `ok hmda: 58 requirements`.
- `.venv/bin/python scripts/check_regime_spec.py --current hmda`: `ok hmda: 58 requirements` (authorities.yaml is equal to a new export).
- `PYTHONPATH=tests .venv/bin/python scripts/trace_spec.py hmda`: `ok hmda: 58 requirements traced (stage code)`. Without `PYTHONPATH=tests` the command of the brief fails with `ModuleNotFoundError: evaluator_contract`.
- `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_hmda_evaluator`: 57 tests, OK.
- Currency, fetched: `https://www.ecfr.gov/api/versioner/v1/versions/title-12.json?part=1003` (title 12 up to date as of 2026-12-09). Last amendment dates: 1003.2 and 1003.3 2022-12-21; 1003.4 2020-01-01; appendix B 2018-01-01; appendix C 2018-02-13; Supplement I 2026-01-07. All five pins (issue date 2026-10-07) are current. The amounts $500, 25, 200 and 500 are not adjusted each year. The test and sample dates are in 2024; the pinned text was in effect then.
- Fetched: Supplement I to part 1003, eCFR, date 2026-12-09 (one retry after HTTP 429). Saved at `<audit work folder>/probe/hmda/fetch/supp1.xml`; plain text with line numbers in `supp1.lines.txt` in the same folder. Each comment quoted below is from this file. It is NOT a pinned source of the pack.
- Not verified against current text: the FFIEC Filing Instructions Guide (not fetched). Statements about it are marked "from knowledge".
- Probes: `<audit work folder>/probe/hmda/probe1.py`, `probe2.py`, `probe3.py`. Each probe starts from `case()` or `with_lar()` of `tests/test_hmda_evaluator.py` (a complete covered origination that is Compliant) and changes the named fields.
- No file of the repository was changed. `git status` shows only changes that were present before the audit or that another process made (`memory/`, `plans/archive/regaudit/`).

## Coverage table

| Paragraph of the pinned text | Requirement, issue, "out of scope" or GAP |
| --- | --- |
| 1003.2(b)(2) preapproval program; not for an open-end line, a reverse mortgage or a multifamily dwelling | issue "HMDA preapproval requests" (deferred, class 3) |
| 1003.2(c)(2) nondepository institution is deemed to have a branch office in an MSA or MD with five or more covered loans | GAP (HMDA-F07) |
| 1003.2(d), (f), (o) | HMDA-DWELLING |
| 1003.2(e) | HMDA-COVERAGE |
| 1003.2(g) | HMDA-INSTITUTION; issue "HMDA-INSTITUTION criteria not tested" |
| 1003.2(i), (j) "in whole or in part" | HMDA-EXCL-BUSINESS; issue "HMDA loan purpose in part" |
| 1003.2(l), (n) | case facts of HMDA-LAR-05, -29, -30, -32; no cross-check with total units (HMDA-F16) |
| 1003.2(p) | HMDA-EXCL-BUSINESS |
| 1003.2(q) | case fact `reverse_mortgage` (HMDA-RATE-SPREAD, HMDA-LAR-22, HMDA-LAR-36); see HMDA-F04 |
| 1003.3(a)(1) | HMDA-INSTITUTION |
| 1003.3(a)(2), (a)(3), (b) | no entry; not a duty of one loan file |
| 1003.3(c)(1) | HMDA-EXCL-FIDUCIARY-CAPACITY (question HMDA-F15) |
| 1003.3(c)(2) | HMDA-EXCL-UNIMPROVED-LAND; issue "HMDA-EXCL-TEMPORARY-FINANCING and unimproved land not defined" |
| 1003.3(c)(3) | HMDA-EXCL-TEMPORARY-FINANCING; same issue |
| 1003.3(c)(4), (5), (6), (8) | HMDA-EXCL-POOL-INTEREST-PURCHASE, -SERVICING-RIGHTS-PURCHASE, -MERGER-ACQUISITION-PURCHASE, -PARTIAL-INTEREST-PURCHASE |
| 1003.3(c)(7) | HMDA-EXCL-AMOUNT |
| 1003.3(c)(9) | HMDA-EXCL-AGRICULTURAL; second prong of comment 3(c)(9)-1: GAP (HMDA-F05) |
| 1003.3(c)(10) | HMDA-EXCL-BUSINESS |
| 1003.3(c)(11), (12) first clause | HMDA-EXCL-VOLUME |
| 1003.3(c)(11), (12) second clause (optional reporting) | issue "HMDA-EXCL-VOLUME voluntary reporting" |
| 1003.3(c)(13) | HMDA-EXCL-NY-SUPPLEMENTAL-CONSOLIDATION |
| 1003.3(d)(1) to (3), (6) | HMDA-PARTIAL-EXEMPTION |
| 1003.3(d)(4) | issue "HMDA partial exemption voluntary optional data" |
| 1003.3(d)(5) NULI format | HMDA-LAR-01 |
| 1003.3(d)(5)(ii), (iii) NULI unique, no direct identifier | no entry (the issue "HMDA identifier duties not tested" names only the ULI) |
| 1003.4(a) first sentence | HMDA-LAR-ITEMS |
| 1003.4(a) second sentence (which preapproval requests are collected) | issue "HMDA preapproval requests" |
| 1003.4(a)(1)(i), (B), (C), appendix C | HMDA-LAR-01 (HMDA-F03) |
| 1003.4(a)(1)(i)(A), (B)(2), (B)(3), (D) | issues "HMDA-LAR-01 length of the LEI", "HMDA identifier duties not tested" |
| 1003.4(a)(1)(ii) | HMDA-ACTION |
| 1003.4(a)(2) to (6) | HMDA-LAR-02 to HMDA-LAR-06 |
| 1003.4(a)(7), (7)(i) to (iii) | HMDA-LAR-07; issue "HMDA-LAR-07 amount basis" |
| 1003.4(a)(8) | HMDA-ACTION, HMDA-LAR-08 |
| 1003.4(a)(9), 1003.4(e) | HMDA-LAR-09 |
| 1003.4(a)(10), 1003.4(b)(1), (b)(2) | HMDA-LAR-10 |
| 1003.4(a)(11) | HMDA-LAR-11 |
| 1003.4(a)(12) | HMDA-RATE-SPREAD, HMDA-LAR-12 |
| 1003.4(a)(13) to (38) | HMDA-LAR-13 to HMDA-LAR-38, one each; HMDA-LAR-DENIAL-REASON-LIMIT with (16) |
| 1003.4(a)(15)(ii), (a)(35)(ii) definitions | case facts `credit_score_relied_on`, `aus_used`; the definitions are not in any wording (HMDA-F12) |
| 1003.4(f) | issue "HMDA quarterly recording" |
| Appendix B paragraphs 1 to 4 (ask, inform, video and facsimile, guarantor) | GAP (HMDA-F08) |
| Appendix B paragraph 5 | HMDA-LAR-10; absent co-applicant: issue "HMDA-LAR-10 appendix B duties not tested" |
| Appendix B paragraphs 6, 7, 9.i to 9.v, 10, 11 | HMDA-LAR-10 |
| Appendix B paragraphs 8, 12, 13 | issue "HMDA-LAR-10 appendix B duties not tested" |
| Not pinned: Supplement I to part 1003 | out of scope ("The commentary to part 1003"); see HMDA-F01, HMDA-F05, HMDA-F06 |
| Not pinned: 1003.5, 1003.6 | out of scope |

## Findings

### HMDA-F01 "Not applicable" reports that Supplement I permits are scored `not_satisfied`

- Severity / dimension / confidence: S1 / B, C, E / confirmed (probe and fetched text).
- Regulation: the pinned text is silent on "not applicable". Supplement I to part 1003 (fetched, eCFR 2026-12-09, not pinned) says:
  - comment 4(a)(9)(i)-3: "A financial institution complies with § 1003.4(a)(9)(i) by reporting that the requirement is not applicable if the property address of the property securing the covered loan is not known. For example, if the property did not have a property address at closing or if the applicant did not provide the property address ... before the application was denied, withdrawn, or closed for incompleteness".
  - comments 4(a)(9)(ii)(A)-1, (B)-2, (C)-2: for an application, State, county and census tract are "not applicable if the [State / county / census tract] ... was not known before the application was denied, withdrawn, or closed for incompleteness". Comment 4(a)(9)-5: "If the site of a manufactured home has not been identified, a financial institution complies by reporting that the information required by § 1003.4(a)(9) is not applicable."
  - comment 4(a)(22)-2: "For covered loans or applications that have no prepayment penalty, a financial institution complies with § 1003.4(a)(22) by reporting that the requirement is not applicable to the transaction."
  - comment 4(a)(25)-5: "For a covered loan or application without a definite term, such as a reverse mortgage, a financial institution complies with § 1003.4(a)(25) by reporting that the requirement is not applicable."
  - comment 4(a)(10)(iii)-8: income "is not applicable when the covered loan is secured by, or application is proposed to be secured by, a multifamily dwelling". Comment 4(a)(10)(iii)-3: the same for a loan to an employee.
  - comment 4(a)(33)(ii)-2: "not applicable if the institution had not determined whether the covered loan would have been initially payable to the institution ... when the application was withdrawn, denied, or closed for incompleteness."
  - 1003.2(b)(2)(i) (pinned, `12-cfr-1003-2.xml`): a preapproval commitment can be subject to "Conditions that require the identification of a suitable property". So the pinned text itself expects a reported preapproval request with no property.
- Repository: `specs/regimes/hmda.md:475` ("A value of "not applicable" for an item that applies is not valid, unless the requirement of the item permits it") and lines 635-639 (LAR-09), 678 (income), 918 (LAR-22), 960 (LAR-25), 1081 (LAR-33). `compliance_mcp/hmda/lar.py:238-239` (generic rejection), 296-297 and 307-314 (item 9), 356-358 (income), 421, 424, 446. `specs/regimes/issues/hmda.md` entry "HMDA-LAR-09 not applicable text" (applied) made the address case a failure. Tests: `tests/test_hmda_evaluator.py:488` expects `not_satisfied` for `property_address="not_applicable"`.
- What is wrong: the specification treats silence of the pinned text as a prohibition. The official interpretation says the opposite for these items. A rural property with no street address at closing is a normal case for an ACA. The record has no fact that says the address is known, that a prepayment penalty exists or that the loan has a definite term, so the evaluator cannot tell the correct "not applicable" from a wrong one. The sample loan and the tests use `prepayment_penalty_term_months: 0` for "no penalty"; the interpretation says the report is "not applicable", not zero.
- Evidence (each from the Compliant base case, one change):
  - `lar.prepayment_penalty_term_months="not_applicable"` -> Non-Compliant; HMDA-LAR-22 `not_satisfied` "Item 22 (Prepayment penalty term) applies but was reported not applicable".
  - action `preapproval_approved_not_accepted`, `lar.property_address="not_applicable"` -> Non-Compliant; HMDA-LAR-09 `not_satisfied` "the street address was reported not applicable (1003.4(a)(9))".
  - action `denied`, address, State, county and tract all `"not_applicable"` -> Non-Compliant; HMDA-LAR-09 `not_satisfied` with four reasons.
  - `reverse_mortgage=true`, `lar.loan_term_months="not_applicable"` -> Non-Compliant; HMDA-LAR-25 `not_satisfied`.
  - `is_multifamily=true`, `lar.income="not_applicable"` -> Non-Compliant; HMDA-LAR-10 `not_satisfied` "gross annual income relied on was reported not applicable".
  - action `withdrawn`, `initially_payable_to_institution="not_applicable"` -> Non-Compliant; HMDA-LAR-33 `not_satisfied`.
- Fix: (1) pin Supplement I (HMDA-F06). (2) Specification, revision 3: in HMDA-LAR-09, -10, -22, -25 and -33 state when "not applicable" is the valid report, each with a quote of its comment; add the facts that decide it to `lar_context` (for example `property_address_known`, `property_location_known`, `has_prepayment_penalty`, `has_definite_term`, `initially_payable_determined`, `loan_to_employee`); when the fact is not recorded and the value is "not applicable", the item is open, as the rule for `applicant_is_natural_person` already does. Change the general rule at line 475 to match. Mark the issue "HMDA-LAR-09 not applicable text" as superseded. (3) `lar.py`, `input.schema.json`. (4) Tests: change line 488; add one test for each case above; change `prepayment_penalty_term_months: 0` in `LAR` and in `sample_loan.json` to the value that the new rule asks for. (5) Catalog field entries for the new facts.

### HMDA-F02 A negative income is scored `not_satisfied`; the unit of income is not stated

- Severity / dimension / confidence: S1 / B / likely (probe confirms the code; the reading that a negative amount is a valid report is from knowledge of the Filing Instructions Guide and of the public HMDA data, not verified against text).
- Regulation: 1003.4(a)(10)(iii), `12-cfr-1003-4.xml`: "the gross annual income relied on in making the credit decision or, if a credit decision was not made, the gross annual income relied on in processing the application." No lower limit. Comment 4(a)(10)(iii)-10 (fetched): "reporting the dollar amount of the income in thousands, rounded to the nearest thousand ($500 rounds up to the next $1,000). For example, $35,500 is reported as 36."
- Repository: `specs/regimes/hmda.md:678` ("as a number of zero or more"); `compliance_mcp/hmda/lar.py:361-362`. The issue "HMDA-LAR value formats with no pinned text" lists State, census tract, age and interest rate, but not this limit, nor the lower limits of items 23 and 24.
- What is wrong: the limit "zero or more" is a more restrictive reading that no text supports and no issue records. An applicant with a farm loss can have a negative relied-on income. The message "must be a number" is false for the value -15. The specification does not state the unit (thousands), so 120 and 120000 both pass.
- Evidence: `lar.income=-15` -> Non-Compliant; HMDA-LAR-10 `not_satisfied` "gross annual income relied on must be a number (1003.4(a)(10)(iii))".
- Fix: specification HMDA-LAR-10: income is a number, in thousands of dollars, rounded (quote comment 4(a)(10)(iii)-10 after the pin); remove "zero or more", or keep it as a recorded restrictive reading in the issue file with counsel to confirm. `lar.py:361`. Test: add a negative value. Add the lower limits of items 23, 24 and the upper age to the issue "HMDA-LAR value formats with no pinned text".

### HMDA-F03 A ULI whose last two characters are letters passes the check-digit test

- Severity / dimension / confidence: S1 / C / confirmed (low practical weight).
- Regulation: 1003.4(a)(1)(i)(C), `12-cfr-1003-4.xml`: "Ends with a two-character check digit, as prescribed in appendix C to this part." Appendix C, `12-cfr-1003-appendix-c.xml`: "Step 4: Subtract the result in step 3 from 98. If the result is one digit, add a leading 0 to make it two digits. Step 5: The two digits in the result from step 4 is the check digit."
- Repository: `compliance_mcp/hmda/lar.py:42-51` (`valid_uli`); `specs/regimes/hmda.md:497`.
- What is wrong: the code applies only the validation procedure (the whole string, converted, mod 97 = 1). It does not require that the last two characters are numerals. Letters convert to two numerals each, and some pairs give remainder 1.
- Evidence: `valid_uli("10Bx939c5543TqA1144M999143XQY")` returns `[]`. With `lar.uli` set to that value: Covered / Compliant, item 1 `satisfied`. The correct check digit of that base is 38 (appendix C example).
- Fix: specification HMDA-LAR-01: "the check digit is two numerals". `lar.py:47-50`: require `uli[-2:].isdigit()`. Test in `HMDAULITests.test_invalid_ulis`.

### HMDA-F04 A reverse mortgage fact that is not recorded is read as "not a reverse mortgage"

- Severity / dimension / confidence: S1 / B, C / confirmed.
- Regulation: 1003.4(a)(36), `12-cfr-1003-4.xml`: "Whether the covered loan is, or the application is for, a reverse mortgage." 1003.4(a)(12)(i): "other than assumptions, purchased covered loans, and reverse mortgages". 1003.4(a)(22): "other than reverse mortgages or purchased covered loans".
- Repository: `specs/regimes/hmda.md:1132` ("A fact of the case that is not recorded means that the loan is not a reverse mortgage") against the Scope at line 20 ("A fact that is not recorded is never compliance"). `compliance_mcp/hmda/lar.py:449` and 421; `compliance_mcp/hmda/rules.py:165-166`.
- What is wrong: when the case does not record `reverse_mortgage` and the register reports a reverse mortgage, item 36 fails against a fact that the case does not hold. In the same record the rate spread is `satisfied` and item 22 is required, although both do not exist for a reverse mortgage. HMDA-LAR-38 does the right thing for the same situation (the item is open). The deferred issue "HMDA-RATE-SPREAD applicability facts not recorded" covers the rate spread only; this finding is the same default in items 22 and 36.
- Evidence: `lar.reverse_mortgage=true`, no `reverse_mortgage` in the case -> Non-Compliant; HMDA-LAR-36 `not_satisfied` "differs from the case's reverse_mortgage fact"; HMDA-RATE-SPREAD `satisfied` "Reported rate spread 1.26 matches APR minus APOR = 1.260".
- Fix: specification HMDA-LAR-36, HMDA-LAR-22 and HMDA-RATE-SPREAD: a fact (`reverse_mortgage`, `subject_to_reg_z`, `assumption`) that is not recorded leaves the item open, with the field in `missing_facts`. `rules.py:165-166`, `lar.py:421`, `lar.py:449`. Tests: the base `case()` must record the three facts; add one test for each fact not recorded. Do this in one step with the deferred issue.

### HMDA-F05 The agricultural-purpose exclusion holds only one of its two prongs

- Severity / dimension / confidence: S2 / A, D / confirmed against fetched text (Supplement I is not pinned).
- Regulation: 1003.3(c)(9), `12-cfr-1003-3.xml`: "A closed-end mortgage loan or open-end line of credit used primarily for agricultural purposes". Comment 3(c)(9)-1 (fetched): "A loan or line of credit is used primarily for agricultural purposes if its funds will be used primarily for agricultural purposes, or if the loan or line of credit is secured by a dwelling that is located on real property that is used primarily for agricultural purposes (e.g., a farm). An institution may refer to comment 3(a)-8 in the official interpretations of Regulation Z ... An institution may use any reasonable standard to determine the primary use of the property."
- Repository: `specs/regimes/hmda.md:239-256` (HMDA-EXCL-AGRICULTURAL: "Is the loan used primarily for agricultural purposes? ... The case records the judgment"); `compliance_mcp/hmda/pack/input.schema.json:45-51` (no description); `compliance_common/templates/catalog/hmda.yaml:43-50` and 468-472 (label "farm use of the loan", route `customer`, "We need to know if the customer will use this loan mainly for farm purposes"). No entry in the issue file. The out-of-scope line names the commentary as a whole, not this reading.
- What is wrong: the fact, its label and the question to the customer ask only for the use of the funds. A home purchase loan secured by a farmhouse on a working farm is then recorded as `not_primarily`, the evaluator gives Covered and asks for 38 register items, and the interpretation says the transaction is excluded. The second prong is a fact about the property, which the institution knows; it is not a question for the customer. The sample loan ("1234 Rural Route 2, Shelby County", agricultural purpose `undetermined`) is exactly this case and the review cannot settle it.
- Evidence: comparison of the texts. Base case (home purchase, `agricultural_purpose="not_primarily"`) -> Covered / Compliant; no fact of the schema can carry "the dwelling is on a farm".
- Fix: specification HMDA-EXCL-AGRICULTURAL: state both prongs, add the authority with a quote of comment 3(c)(9)-1 (after the pin), name the facts. Schema: add a fact such as `dwelling_on_agricultural_property` (`yes`, `no`, `undetermined`), or define `agricultural_purpose` in its `description` to include both prongs. `rules.py:107-117`: either prong excludes; not recorded gives `unable_to_determine`. Catalog: two field entries; the property prong routes to `refer`. Tests: one for each prong. Sample loan: record the new fact.

### HMDA-F06 Supplement I to part 1003 is not pinned, and the Scope needs it

- Severity / dimension / confidence: S2 / A / confirmed.
- Regulation: Supplement I to part 1003 (Official Interpretations) is part of 12 CFR part 1003 in the eCFR (last amended 2026-01-07). It is the Bureau's reading of each paragraph that the pack pins.
- Repository: `compliance_mcp/hmda/pack/manifest.yaml:13-47` (five sources, no Supplement I); `specs/regimes/hmda.md:32`; `compliance_mcp/hmda/lar.py:12-14`.
- What is wrong: the out-of-scope line is true, but the evaluator decides questions that only the interpretations answer, and decides several of them the other way (HMDA-F01, HMDA-F05, and the deferred issues on preapproval, entity applicants and the NMLSR identifier). An examiner uses the interpretations. Comments that the Scope needs, each verified in the fetched text: 2(f)-3 (recreational vehicles, houseboats and transitory residences are not dwellings), 3(c)(2)-1 (unimproved land), 3(c)(3)-1 and -2 (temporary financing; a construction loan that converts to permanent financing is not temporary financing), 3(c)(9)-1, 3(c)(10)-2 (business purpose follows Regulation Z, 12 CFR 1026.3(a)), 4(a)(4)-2, 4(a)(7)-1 to -9, 4(a)(9)(i)-2 and -3, 4(a)(9)(ii)(A)-1, (B)-2, (C)-2, 4(a)(10)(ii)-1 to -4, 4(a)(10)(iii)-3, -6 to -10, 4(a)(11)-10, 4(a)(12)-5 to -8, 4(a)(13)-1, 4(a)(15)-4 to -7, 4(a)(16)-1, 4(a)(22)-1 and -2, 4(a)(25)-5, 4(a)(26)-3, 4(a)(33)(ii)-2, 4(a)(34)-2, 4(a)(35)-2.
- Evidence: see HMDA-F01, HMDA-F05, HMDA-F09 and the known issues review.
- Fix: add the source `ecfr-12-cfr-1003-supplement-i-<date>` to `compliance_mcp/hmda/pack/sources/`, `manifest.yaml` and `builders/sources.yaml` (URL form: `.../full/<date>/title-12.xml?part=1003&appendix=Supplement%20I%20to%20Part%201003`). Change the Scope ("The pinned sources are ...") and the out-of-scope line of the specification. Then the other steps can quote it.

### HMDA-F07 The deemed branch office of a nondepository institution has no requirement and no issue

- Severity / dimension / confidence: S2 / A / likely.
- Regulation: 1003.2(c)(2), `12-cfr-1003-2.xml`: "A for-profit mortgage-lending institution (other than a bank, savings association, or credit union) is also deemed to have a branch office in an MSA or in an MD, if, in the preceding calendar year, it received applications for, originated, or purchased five or more covered loans related to property located in that MSA or MD, respectively." 1003.4(a)(9)(ii): "If the property is located in an MSA or MD in which the financial institution has a home or branch office ...".
- Repository: `specs/regimes/hmda.md:636` (fact `property_in_msa_with_office`); `compliance_mcp/hmda/pack/input.schema.json:344-349` (no description); catalog `hmda.yaml:745-749` (label "register context flag").
- What is wrong: an ACA is not a bank, savings association or credit union. If Regulation C applies to it, it is a nondepository institution, and the deemed-office rule decides when State, county and census tract are required. No requirement, issue entry, schema description or wording tells the person who records `property_in_msa_with_office` to apply it. With the fact recorded as false, item 9 asks for no location and is `satisfied`. 1003.4(e) applies only to banks and savings associations, so `subject_to_cra_data_reporting` is always false for an ACA; the wording does not say so.
- Evidence: comparison. `tests/test_hmda_evaluator.py:275` shows item 9 `satisfied` with no State, county or tract when the fact is false.
- Fix: specification HMDA-LAR-09: add the authority 1003.2(c)(2) with its quote and one sentence on the deemed office; schema `description` of the two facts; a catalog field entry for `lar_context.property_in_msa_with_office`. No code change.

### HMDA-F08 Appendix B paragraphs 1 to 4 have no requirement, no issue and no out-of-scope line

- Severity / dimension / confidence: S2 / A / confirmed (silent gap).
- Regulation: `12-cfr-1003-appendix-b.xml`. Paragraph 1: "You must ask the applicant for this information (but you cannot require the applicant to provide it) whether the application is taken in person, by mail or telephone, or on the internet." Paragraph 2: "Inform the applicant that Federal law requires this information to be collected ... Inform the applicant that if the information is not provided where the application is taken in person, you are required to note the information on the basis of visual observation or surname." Paragraph 3: "If you accept an application through electronic media with a video component, you must treat the application as taken in person. If you accept an application through electronic media without a video component (for example, facsimile), you must treat the application as accepted by mail." Paragraph 4: "you do not report the guarantor's ethnicity, race, and sex." 1003.4(b)(1), `12-cfr-1003-4.xml`: "A financial institution shall collect data about the ethnicity, race, and sex of the applicant or borrower as prescribed in appendix B to this part."
- Repository: `specs/regimes/hmda.md:663-726` (HMDA-LAR-10 has no authority for 1003.4(b)(1) or these paragraphs); `specs/regimes/issues/hmda.md` entry "HMDA-LAR-10 appendix B duties not tested" lists paragraphs 5, 8, 12 and 13 only; `input.schema.json:387-394` (`application_mode` has four values and no description).
- What is wrong: the duties to ask and to inform are duties of the institution at application for one loan file. Paragraph 3 decides the value of `application_mode`, on which the `information_not_provided` rule depends; nothing tells the recorder that video is "in person".
- Fix: add paragraphs 1 to 4 to the issue entry (deferred, with the reason), or add them to "Out of scope". Add the paragraph 3 mapping to the `description` of `application_mode` and to HMDA-LAR-10, with a quote. Add the authority 1003.4(b)(1) to HMDA-LAR-10.

### HMDA-F09 The limit of four reasons for denial is marked S, "made up for the demonstration"; it is in the official interpretation

- Severity / dimension / confidence: S3 / B (mark) / confirmed against fetched text.
- Regulation: comment 4(a)(16)-1 (fetched): "A financial institution complies with § 1003.4(a)(16) by reporting the principal reason or reasons it denied the application, indicating up to four reasons."
- Repository: `specs/regimes/hmda.md:818-831` ("The pinned files do not hold it; it was made up for the demonstration", mark S, `institution_policy`); `rules.py:209`; catalog `hmda.yaml:283-290` ("The institution reports no more reasons for denial than the limit of its rule pack"); `thresholds.yaml` (`max_denial_reasons: 4`).
- What is wrong: the number is correct, but the mark, the basis and the wording tell an examiner that the institution invented it. The outcome is right.
- Fix: after the pin, change the requirement to `basis: regulatory`, mark V, authority Supplement I comment 4(a)(16)-1 with the quote. `rules.py:209` basis `regulatory`. Catalog: basis `regulation`, the cite, and a requirement sentence that names the comment. Test `test_more_denial_reasons_than_the_pack_limit_are_an_institution_policy_finding` (line 448). Update the applied issue "HMDA-LAR-DENIAL-REASON-LIMIT value with no pinned text".

### HMDA-F10 The `scope_note` says that the review does not check transactions that the evaluator does check

- Severity / dimension / confidence: S3 / D / confirmed.
- Regulation: not applicable (the limits of the evaluator).
- Repository: `compliance_mcp/hmda/regime.yaml:5`: "This review does not check ... preapproval requests, purchased loans, assumptions, or construction-to-permanent loans." `compliance_common/narrative.py:47` adds this sentence to each examiner narrative.
- What is wrong: the evaluator has rules for purchased loans (HMDA-ACTION, items 10, 15, 17, 22 to 24, 33, 35), for the two preapproval actions (items 4, 12, 21) and for assumptions (rate spread). A purchased loan can get Compliant, and the narrative then says in the next sentence that purchased loans are not checked. The note does not name the real limits: the official interpretations, the accuracy of each reported value against the loan documents, the criteria of 1003.2(g), 1003.4(f).
- Evidence: action `purchased`, applicant blocks `"not_applicable"`, no rate spread -> Covered / Compliant / Determined; HMDA-LAR-ITEMS "24 satisfied, 0 not satisfied, 0 cannot be determined from the input, 14 not applicable, 0 exempt".
- Fix: `regime.yaml`: write the note from the "Out of scope" section and the deferred issues. Say what is not checked for purchased loans and preapproval requests (for example the reuse of the earlier ULI, which preapproval requests are reported), not that they are not checked.

### HMDA-F11 Catalog requirement sentences: wrong capitals, "must report" for conditional items, repeated citations

- Severity / dimension / confidence: S3 / D / confirmed (rendered by `examiner.render`).
- Regulation: 1003.4(a)(11) ("that the financial institution originates or purchases and then sells within the same calendar year"), (13) ("For covered loans subject to the Home Ownership and Equity Protection Act"), (15), (16) ("if applicable"), (17) to (20), (23), (24), (26), (28), (29), (30), (32), (35): each item exists only under its condition. 1003.4(a)(34): "Nationwide Mortgage Licensing System and Registry".
- Repository: `compliance_common/templates/catalog/hmda.yaml:255-258` ("hOEPA status"), 431-434 ("nMLS identifier"), 155-466 (38 entries from one template: "The register must report <item> for a covered loan, with an allowed value."), 150 (`cite: 12 CFR 1003.4(a); 12 CFR 1003.4(a)`), 158 (Appendix C two times). `lar_items.yaml:142` ("NMLS identifier"; the specification says NMLSR at line 1101).
- What is wrong: (1) "hOEPA" and "nMLS" are in the examiner text. (2) The sentence says "must report ... for a covered loan" for 16 items that the text asks for only under a condition; the Requirement part of a finding then states a wider duty than the text. (3) Two names for one thing: NMLS and NMLSR. (4) A citation printed two times.
- Evidence (probe2): "Requirement: HMDA-LAR-13, 12 CFR 1003.4(a)(13): The register must report hOEPA status for a covered loan, with an allowed value." and "Requirement: HMDA-LAR-ITEMS, 12 CFR 1003.4(a); 12 CFR 1003.4(a): ...".
- Fix: the catalog (or the script that writes the 38 entries): keep the capitals of the item name; write the condition of each conditional item in its `requirement` ("for a covered loan that is subject to HOEPA", "when the decision relied on a credit score", and so on); use "NMLSR identifier" in `lar_items.yaml` and the catalog; remove a repeated cite when the `cite` string is built.

### HMDA-F12 Field entries: wrong label for ethnicity, race and sex; "register context flag" on each finding; institution facts routed to the customer

- Severity / dimension / confidence: S3 / D / confirmed (probe2).
- Regulation: 1003.4(a)(10)(iii): "the gross annual income relied on in making the credit decision" (a fact of the institution's decision). 1003.4(a)(4): "Whether the application or covered loan involved a request for a preapproval ... under a preapproval program" (a fact of the institution's program). Appendix B paragraph 10: "If the applicant chooses not to provide the information for an application taken in person, note this fact on the collection form and then collect the applicant's ethnicity, race, and sex on the basis of visual observation or surname." 1003.4(a)(35)(ii) and (a)(15)(ii) define "automated underwriting system" and "credit score".
- Repository: `compliance_common/templates/catalog/hmda.yaml:535-544` (`lar.applicant.*`, `lar.co-applicant.*`), 745-749 (`lar_context.*`, rule `HMDA-LAR-*`), 550-554 (`lar.income`, route `customer`), 580-584 (`lar.preapproval`, route `customer`), 523-534 (`lar.applicant`: "Ask; the applicant may decline; record the decline.").
- What is wrong:
  - A missing `lar.applicant.race` (or ethnicity, or sex) gets the label "how the applicant's information was collected" and the text "must record whether visual observation or surname was used".
  - The entry `lar_context.*` has the rule glob `HMDA-LAR-*`. When one context fact is missing, the Condition of every HMDA-LAR finding of the record ends with "missing: register context flag", also for an item whose facts are all recorded.
  - A missing income and a missing preapproval value go to "Needed from the customer". Both are records of the institution.
  - "record the decline" is not the whole duty for an application in person: paragraph 10 requires visual observation or surname.
  - Each of the 23 context facts has one label, "register context flag", and the text 'must record the register context flag "aus used"'. An examiner cannot see from it which legal test the fact holds (for example the definition of an automated underwriting system).
- Evidence (probe2: base case without `income`, `preapproval`, `nmls_identifier`, applicant `race`, and without `dti_relied_on`; `hoepa_status="yes"` with `subject_to_hoepa=true`): "HMDA-LAR-13 ... Condition: 'yes' is not one of ['high_cost_mortgage', 'not_high_cost_mortgage']; missing: register context flag." Loan officer sheet: `needed_from_customer`: "preapproval request", "gross annual income"; `refer_to_compliance`: `lar.applicant.race | how the applicant's information was collected`.
- Fix: catalog `fields`: one entry for each of `lar.applicant.ethnicity`, `.race`, `.sex` (and the co-applicant), and keep the "how collected" entry for `collected_by_visual_observation_or_surname` only; one entry for each `lar_context` fact with its own rule ID (not the glob) and a text that names the test; route `lar.income` and `lar.preapproval` to `refer`; add the in-person rule to the text of `lar.applicant` and `lar.co_applicant`.

### HMDA-F13 Citations: paragraphs cited in wording with no authority, the address duty with no authority, quotes that run into another paragraph

- Severity / dimension / confidence: S3 / B (citation) / confirmed.
- Regulation: 1003.3(c)(2), (c)(3), (c)(7), (c)(12); 1003.4(a)(9)(i) "The property address; and"; 1003.4(a)(9)(ii)(B) "County; and"; Appendix B paragraphs 9.iv and 9.v; 1003.4(b)(1).
- Repository: `specs/regimes/hmda.md:134-136` (HMDA-EXCL-TEMPORARY-FINANCING: cite (c)(3), quote "(3) Temporary financing; (4) The purchase of an interest in a pool"); lines 366-368 (HMDA-COVERAGE: cite (c)(3), quote "(2) A closed-end mortgage loan or open-end line of credit secured by a lien on unimproved land; (3) Temporary financing;"); HMDA-COVERAGE has no authority with the cite (c)(2), (c)(7) or (c)(12); `rules.py:82` and 130-132 write the missing-fact reasons "needed to test excluded transaction 1003.3(c)(2)" and "needed to test the volume exclusion 1003.3(c)(12)" for a HMDA-COVERAGE result; `lar.py:310` cites "(1003.4(a)(9)(ii)(B))" and `hmda.md:641-661` (HMDA-LAR-09) has no authority for (ii)(B) or for (a)(9)(i); `hmda.md:670` reads appendix B paragraphs 9.iv and 9.v, and the authority list (lines 695-724) has 9.i, 9.ii, 9.iii only.
- What is wrong: the decision of step r04 (issue "Citations in code-written wording with no authority") was that each cited paragraph is an authority of its rule. Three cites are still without one: (c)(2), (c)(12) and (a)(9)(ii)(B). The street address is the first duty of item 9 and has no authority of its own. Two quotes were extended into the next or the preceding paragraph to reach 30 characters, so the words under the cite (c)(3) are mostly the words of (c)(4) or (c)(2).
- Evidence (probe3 A: `exclusions.unimproved_land` removed, open-end line, no counts): missing facts `('exclusions.unimproved_land', 'needed to test excluded transaction 1003.3(c)(2)')`, `('prior_year_originations.open_end', 'needed to test the volume exclusion 1003.3(c)(12)')`; the authority cites of the record have no (c)(2) and no (c)(12).
- Fix: specification: HMDA-COVERAGE add authorities (c)(2), (c)(7), (c)(12) with their own quotes and drop the mixed quote; HMDA-EXCL-TEMPORARY-FINANCING quote "(c) Excluded transactions. The requirements of this part do not apply to:" plus the words "Temporary financing" in the requirement text, or quote comment 3(c)(3)-1 after the pin; HMDA-LAR-09 add (a)(9)(i) and (ii)(B) (a quote that starts at "(9) The following information ..." can hold "(i) The property address; and"); HMDA-LAR-10 add 9.iv, 9.v and 1003.4(b)(1). Then `check_regime_spec.py --export hmda`; catalog cites follow.

### HMDA-F14 Rule messages state as law what the case only records; terms that the regulation does not use

- Severity / dimension / confidence: S3 / D / confirmed (reading).
- Regulation: 1003.2(g) (five criteria for a depository institution, two for a nondepository institution). 1003.3(d)(1)(iv): "Partially exempt transaction means a covered loan or application that is partially exempt".
- Repository: `rules.py:67` ("The institution is not a financial institution under 1003.2(g) (or is exempt), so Regulation C does not apply."), `rules.py:69` ("The institution is a financial institution under 1003.2(g)."), `rules.py:73-75`, `rules.py:116`; `rules.py:171`, `lar.py:231`, `lar.py:375` ("partially exempt institution"); `rules.py:178` (the missing-fact reason ends with "use `python -m intake.apor`"); `lar.py:362` ("must be a number", see HMDA-F02).
- What is wrong: the specification says "The case records the answer. The evaluator does not test the criteria of 1003.2(g)" (line 41), but the message is a legal conclusion with no "the case records". The same holds for the dwelling and the agricultural purpose. The regulation exempts transactions in part, not institutions. A developer command is in a reason that goes to the examiner narrative ("Obtain apr/apor: ...").
- Fix: `rules.py`: start these messages with "The case records that ..."; use "partially exempt transaction"; remove the command from the reason (put it in the catalog field entry for `apr/apor` if the loan operations staff need it).

### HMDA-F15 The fiduciary exclusion does not reach an application

- Severity / dimension / confidence: S4 / B / question (for counsel).
- Regulation: 1003.3(c)(1): "A closed-end mortgage loan or open-end line of credit originated or purchased by a financial institution acting in a fiduciary capacity". 1003.2(b)(1): "Application means an oral or written request for a covered loan". 1003.2(e): a covered loan is one "that is not an excluded transaction".
- Repository: `specs/regimes/hmda.md:82-100`; `rules.py:31-35`, 95-96; test line 81-82.
- What is wrong: maybe nothing. The specification reads "originated or purchased" as a limit, so a denied application that the institution took as a fiduciary is Covered. Another reading: a request for a loan that would be excluded is not a request for a covered loan, so it is not an application. The evaluator applies (c)(2), (c)(3) and (c)(9) to applications with that second reading.
- Evidence: `fiduciary_capacity=true`, action `denied` -> Covered / Compliant; HMDA-EXCL-FIDUCIARY-CAPACITY `does_not_apply`.
- Fix: add an entry "HMDA-EXCL-FIDUCIARY-CAPACITY and applications" to the issue file, kind unclear, status deferred.

### HMDA-F16 No cross-check between `is_multifamily` and the total units

- Severity / dimension / confidence: S4 / C / confirmed.
- Regulation: 1003.2(n): "Multifamily dwelling means a dwelling, regardless of construction method, that contains five or more individual dwelling units."
- Repository: `lar.py:437-444`; `specs/regimes/hmda.md:1051-1077`.
- Evidence: `is_multifamily=true`, `total_units=1`, `multifamily_affordable_units=0` -> Covered / Compliant, items 31 and 32 `satisfied`.
- Fix: specification HMDA-LAR-31: when the case records a multifamily dwelling, a total below 5 is not valid (authority 1003.2(n)). `lar.py:437`. One test.

### HMDA-F17 Small differences between the code and the specification

- Severity / dimension / confidence: S4 / C / confirmed.
- Repository and evidence:
  - `lar.py:374-375`: with a valid partial exemption and a wrong reported rate spread, HMDA-RATE-SPREAD is `not_satisfied` (Non-Compliant) and item 12 shows `exempt`. The specification (line 744) says "The result of the item is the result of HMDA-RATE-SPREAD". Probe3 B.
  - `lar.py:251-255`: with no exemption, a NULI and no ULI, item 1 is open ("no value is supplied"). 1003.4(a)(1)(i) permits a NULI only for a partially exempt transaction, so the report is not valid. Probe3 C.
  - `lar.py:47`, 252, 348, 420: the numbers 23 to 45, 22, 150 and 100 are in the code; the pack files hold only 500, 25, 200, 4 and 5.
  - `manifest.yaml:48-62` and the three pack files have `type: institution_policy` for regulatory numbers; the specification (line 26) says "They are not institution policy requirements."
- Fix: one step for each, specification first where the outcome changes (item 12 and item 1).

### HMDA-F18 Test gaps and two tests that the interpretation contradicts

- Severity / dimension / confidence: S4 / E / confirmed (reading of the test file).
- Repository: `tests/test_hmda_evaluator.py`.
- Tests that expect an answer that the fetched interpretation contradicts: line 488 (`property_address="not_applicable"` expects `not_satisfied`; comment 4(a)(9)(i)-3); line 494 (an applicant that is not a natural person, with `age: 34` and `income: 120` in the register, expects item 10 `satisfied`; comments 4(a)(10)(ii)-4 and (iii)-7 say both are "not applicable").
- Outcomes and boundaries with no test: HMDA-EXCL-BUSINESS with the loan purpose not recorded (specification line 265); an absent co-applicant reported as "information not provided" (appendix B paragraph 5); a ULI of 46 characters; age 0 and 150; a negative income; `county_population_over_30000` not recorded; a preapproval "requested" on an open-end line, a reverse mortgage or a multifamily dwelling; `subject_to_reg_z`, `assumption` and `reverse_mortgage` not recorded; an open-end line of credit through the register items (only coverage is tested for open-end).
- Fix: add the tests with the steps of the findings that they belong to.

### HMDA-F19 Sample loan: the county facts do not agree with the address

- Severity / dimension / confidence: S4 / E / likely (from knowledge, not verified against text).
- Repository: `sample_loan.json`, `hmda_case`: address "1234 Rural Route 2, Shelby County, IL 62565", census tract `17173960200`, `county_population_over_30000: true`, `property_in_msa_with_office: true`.
- What is wrong: from knowledge, Shelby County, Illinois has a population of about 21,000 (2020 census) and is not in an MSA. An examiner who knows the area sees two context facts that the address contradicts. The same values are in `LAR` and `CTX` of the test file.
- Fix: use a county that has more than 30,000 people and is in an MSA, or set the two facts to false and remove the census tract.

### HMDA-F20 The command of the brief and of `docs/regimes.md` for `trace_spec.py` needs `PYTHONPATH=tests`

- Severity / dimension / confidence: S4 / E / confirmed.
- Repository: `docs/regimes.md:46` ("python3 scripts/trace_spec.py <key>").
- Evidence: `.venv/bin/python scripts/trace_spec.py hmda` -> `ModuleNotFoundError: No module named 'evaluator_contract'`, "Ran 1 test ... FAILED (errors=1)". With `PYTHONPATH=tests` it is `ok`.
- Fix: `scripts/trace_spec.py` adds `tests/` to the path of the test run, or the document gives the full command. This is not a HMDA defect; it is here because it affects the "check that proves it" of each plan step.

## Known issues review

- HMDA-INSTITUTION criteria not tested | class 2 | For a nondepository institution (the ACA case) 1003.2(g)(2) needs no asset threshold: a home or branch office in an MSA on the preceding December 31 and the two-year counts, both testable from pinned text; whether an ACA is a "for-profit mortgage-lending institution" stays a question for counsel; for a depository institution comment 2(g)-2 (fetched) gives $59 million for data collection in 2026.
- HMDA loan purpose in part | class 2 | 1003.2(i) and (j) say "in whole or in part"; write that in the schema description and the catalog text of `loan_purpose`, because a mixed loan recorded as `other` with a business purpose is now excluded by HMDA-EXCL-BUSINESS.
- HMDA-EXCL-TEMPORARY-FINANCING and unimproved land not defined | class 2 | Comments 3(c)(2)-1, 3(c)(3)-1 and 3(c)(3)-2 (fetched) define both; pin Supplement I and quote them; construction loans are common for an ACA.
- HMDA-EXCL-VOLUME voluntary reporting | class 1 | It depends on a choice of the institution; keep open.
- HMDA-ACTION date order | class 1 | The text states no order; keep the question, and say in the requirement that the rule is a consistency check that the specification derives.
- HMDA preapproval requests | class 3 | 1003.2(b)(2) and the second sentence of 1003.4(a) are pinned and clear, and comment 4(a)(4)-2 lists the same cases; probes: "requested" with an open-end line, a reverse mortgage, a multifamily dwelling, a purchased loan, a denied application and a withdrawn application each give item 4 `satisfied` and Compliant, and the action `preapproval_denied` on an open-end line gives Compliant.
- HMDA-RATE-SPREAD applicability facts not recorded | class 3 | A fact that is not recorded gives `satisfied`, against the Scope; probe: a home purchase loan with `business_commercial_purpose="primarily"` and no `subject_to_reg_z` gives rate spread `satisfied` and item 22 `satisfied`, and comments 3(c)(10)-2 and 4(a)(22)-1 say such a loan is not subject to Regulation Z; fix with HMDA-F04.
- HMDA partial exemption voluntary optional data | class 2 | 1003.3(d)(4)(i) and (ii) are clear; an ACA cannot use the partial exemption, so the rule has low value for this demonstration; say so in the entry.
- HMDA partial exemption loan counts | class 2 | The words "not excluded from this part pursuant to" are in 1003.2(g) and 1003.3(d)(2) and (3), not in 1003.3(c)(11) and (12); the entry attributes them to the volume exclusion also; write the definition of each count in the schema description (for an ACA, agricultural-purpose loans are outside the (g) and (d) counts).
- HMDA quarterly recording | class 2 | 1003.4(f): within 30 calendar days after the end of the calendar quarter of the final action; a rule needs one new fact (the date of the register entry); the `scope_note` already names it as not checked; add a line to "Out of scope" if it stays out.
- HMDA-LAR-01 length of the LEI | class 1 | The pinned text gives no length (20 characters is from knowledge, ISO 17442); keep open.
- HMDA identifier duties not tested | class 1 | Uniqueness and reuse of an earlier ULI cannot be decided from one file; add the NULI duties of 1003.3(d)(5)(ii) and (iii) to the entry.
- HMDA-LAR value formats with no pinned text | class 2 | Comment 4(a)(9)(i)-2.iii confirms the two-letter State code and comment 4(a)(10)(ii)-1 the age in whole years; the limits 150 years and "above 0 and below 100 percent" have no text and should be institution policy requirements (mark S) or removed; add the limits of HMDA-F02.
- HMDA-LAR-07 amount basis | class 2 | Comments 4(a)(7)-1 to -9 state the basis for each action; put the basis in the schema description of `amount`; no rule is needed.
- HMDA-LAR-10 age and income of an applicant who is not a natural person | class 3 | Comments 4(a)(10)(ii)-4 and (iii)-7 say "not applicable" for both, and comment 4(a)(10)(ii)-2 says the age of the first co-applicant is reported; probes: entity applicant with age "not_applicable" gives Non-Compliant, with age 40 gives Compliant; the schema has no field for a co-applicant age.
- HMDA-LAR-10 appendix B duties not tested | class 3 | Appendix B paragraph 5 (pinned) says "you must report 'information not provided by applicant in mail, internet, or telephone application' for the absent co-applicant"; probe: that report with `application_mode="in_person"` gives Non-Compliant; paragraphs 12 and 13 can stay open.
- HMDA-LAR-34 purchased loans | class 3 | Comment 4(a)(34)-2: "not applicable" when the originator "is not required to obtain and has not been assigned an NMLSR ID" (the example is a commercial loan); probe: `nmls_identifier="not_applicable"` gives Non-Compliant; needs a fact such as `mlo_has_nmlsr_id`.
- HMDA loan origination pointers | class 1 | Not a question of the regulation; keep open.

## Narrative facts

1. Fixed against fact-specific messages.
   - `rules.py` (the 20 rules that are not item rules): 32 message templates. 22 are one fixed sentence (for example each "Excluded transaction under <cite>.", all three HMDA-COVERAGE messages, both HMDA-INSTITUTION and both HMDA-DWELLING messages, HMDA-EXCL-VOLUME, which holds the count only in `value`). 10 hold a fact of the record (the action in an exclusion that does not apply, the amount, the loan purpose, the two dates of HMDA-ACTION, three rate spread messages, the origination count of the partial exemption, the number of denial reasons, the counts of HMDA-LAR-ITEMS).
   - `lar.py` (38 item rules): the `unable_to_determine` message of each item is one of two templates: "Item N (name) applies but no value is supplied (...)" (fixed, restates the item) or "whether it applies depends on context flags not supplied: <names>" (names the missing facts). Item 9 and item 10 list the missing fields. For `not_satisfied`: 16 items can show a value of the record (1 only for the length, 2, 3, 4, 5, 6, 7, 8, 10 in part, 12, 13, 14, 16 through the limit rule, 29, 30, 32). 22 items give only a fixed sentence such as "must be a number at least 0" or "Item N (name) applies but was reported not applicable" (9, 11, 15, 17 to 28, 31, 33 to 38); the reported value is not in the message.
   - Catalog: 38 of the 58 `requirement` sentences are one template with the item name ("The register must report <item> for a covered loan, with an allowed value."). With a fixed Condition, the Requirement and the Condition of such a finding say the same thing two times, and neither says what the allowed values are.
2. Longest `cite` lists in the catalog: HMDA-LAR-10 (13 citations), HMDA-COVERAGE (12), HMDA-LAR-01 (7, one of them two times). Next: HMDA-LAR-09 and HMDA-PARTIAL-EXEMPTION (5 each).
3. `requirement` sentences that explain the regulation at length: none. The longest are HMDA-COVERAGE (24 words) and HMDA-PARTIAL-EXEMPTION (22 words). The problem is the opposite one: the 38 item sentences say too little (see HMDA-F11).
4. Other facts: a missing-fact reason of an item is 20 to 30 words and ends with "absence from the input is not proof it is absent from the register" each time. The examiner paragraph of HMDA-LAR-10 has 13 citations before its first content word.

## Proposed plan steps

1. Pin Supplement I. Findings: HMDA-F06. Files: `compliance_mcp/hmda/pack/sources/` (new file), `compliance_mcp/hmda/pack/manifest.yaml`, `builders/sources.yaml`, `specs/regimes/hmda.md` (Scope, Out of scope, revision 3). Check: `scripts/check_regime_spec.py hmda`.
2. Specification: agricultural purpose, both prongs. Findings: HMDA-F05. Files: `specs/regimes/hmda.md`, `specs/regimes/issues/hmda.md`. Check: `check_regime_spec.py hmda`.
3. Evaluator and tests for step 2. Files: `compliance_mcp/hmda/rules.py`, `pack/input.schema.json`, `tests/test_hmda_evaluator.py`, `sample_loan.json`. Check: `PYTHONPATH=tests python scripts/trace_spec.py hmda`; new test `test_a_dwelling_on_agricultural_property_is_excluded`.
4. Specification: "not applicable" values of items 9, 10 (income), 22, 25, 33, with the facts that decide them. Findings: HMDA-F01; issues "HMDA-LAR-09 not applicable text", "HMDA-LAR value formats with no pinned text". Files: `specs/regimes/hmda.md`, `specs/regimes/issues/hmda.md`. Check: `check_regime_spec.py hmda`.
5. Evaluator and tests for step 4. Files: `compliance_mcp/hmda/lar.py`, `pack/input.schema.json`, `tests/test_hmda_evaluator.py`, `sample_loan.json`. Check: `trace_spec.py hmda`; one new test for each of the six probe cases of HMDA-F01.
6. Specification, evaluator and tests: applicant that is not a natural person (age, income), co-applicant age, absent co-applicant. Issues "HMDA-LAR-10 age and income of an applicant who is not a natural person", "HMDA-LAR-10 appendix B duties not tested"; HMDA-F18 (line 494). Files: `specs/regimes/hmda.md`, issue file, `lar.py`, schema, tests. Check: `trace_spec.py hmda`; tests `test_an_applicant_who_is_not_a_natural_person` (changed), `test_an_absent_co_applicant`.
7. Specification, evaluator and tests: NMLSR identifier "not applicable". Issue "HMDA-LAR-34 purchased loans". Files: as step 6. Check: new test `test_originator_with_no_nmlsr_identifier`.
8. Specification, evaluator and tests: preapproval limits. Issue "HMDA preapproval requests". Files: `specs/regimes/hmda.md` (HMDA-LAR-04, authorities 1003.2(b)(2) and 1003.4(a)), issue file, `lar.py:262-270`, tests. Check: `test_preapproval_values` with the six probe cases.
9. Specification, evaluator and tests: facts not recorded (`reverse_mortgage`, `subject_to_reg_z`, `assumption`) leave the item open; a business-purpose loan recorded as subject to Regulation Z is a conflict. Findings: HMDA-F04; issue "HMDA-RATE-SPREAD applicability facts not recorded". Files: `specs/regimes/hmda.md`, issue file, `rules.py:165-166`, `lar.py:421`, `lar.py:449`, tests, `sample_loan.json`. Check: `trace_spec.py hmda`; new test `test_applicability_facts_not_recorded_leave_the_items_open`.
10. Specification, evaluator and tests: income sign and unit. Findings: HMDA-F02. Files: `specs/regimes/hmda.md`, issue file, `lar.py:361`, tests. Check: new test `test_a_negative_income_is_a_valid_report` (or the recorded restrictive reading).
11. Evaluator and tests: ULI check digit is two numerals. Findings: HMDA-F03. Files: `specs/regimes/hmda.md` (one sentence), `lar.py:42-51`, tests. Check: `HMDAULITests.test_invalid_ulis`.
12. Specification: denial reason limit as a regulatory requirement. Findings: HMDA-F09. Files: `specs/regimes/hmda.md`, issue file, `rules.py:209`, `pack/thresholds.yaml` (note), catalog entry, test at line 448. Check: `trace_spec.py hmda`.
13. Specification: citations. Findings: HMDA-F13, HMDA-F08 (authority 1003.4(b)(1), paragraph 3), HMDA-F07 (authority 1003.2(c)(2)). Files: `specs/regimes/hmda.md`, issue file, then `check_regime_spec.py --export hmda` (writes `pack/authorities.yaml`), catalog cites. Check: `check_regime_spec.py --current hmda`, `trace_spec.py hmda`.
14. Issue file and schema descriptions. Findings: HMDA-F08, HMDA-F15; issues class 2 (loan purpose in part, loan counts, amount basis, quarterly recording, identifier duties). Files: `specs/regimes/issues/hmda.md`, `pack/input.schema.json` (descriptions only), `specs/regimes/hmda.md` (Out of scope). Check: `check_regime_spec.py hmda`, `python3 scripts/check_context.py`.
15. Small code and specification differences. Findings: HMDA-F16, HMDA-F17. Files: `specs/regimes/hmda.md`, `lar.py`, pack files, tests. Check: `trace_spec.py hmda`.
16. `scope_note`. Findings: HMDA-F10. Files: `compliance_mcp/hmda/regime.yaml`. Check: `tests.test_regime_registry`.
17. Catalog rule entries. Findings: HMDA-F11. Files: `compliance_common/templates/catalog/hmda.yaml` (or its generator), `pack/lar_items.yaml` (item 34 name). Check: `trace_spec.py hmda`; a grep for "hOEPA" and "nMLS" finds nothing.
18. Catalog field entries. Findings: HMDA-F12, HMDA-F07 (label of `property_in_msa_with_office`). Files: `compliance_common/templates/catalog/hmda.yaml`. Check: the template tests; a new test that a record with one missing context fact does not add "register context flag" to a finding of another item.
19. Rule messages. Findings: HMDA-F14. Files: `compliance_mcp/hmda/rules.py`, `compliance_mcp/hmda/lar.py`. Check: `tests.test_hmda_evaluator`, `python3 -m builders.build verify-prompts`.
20. Remaining tests and the sample. Findings: HMDA-F18, HMDA-F19. Files: `tests/test_hmda_evaluator.py`, `sample_loan.json`. Check: `PYTHONPATH=tests python -m unittest tests.test_hmda_evaluator`.
21. Trace command. Findings: HMDA-F20. Files: `scripts/trace_spec.py` or `docs/regimes.md`. Check: `python3 scripts/trace_spec.py hmda` with no `PYTHONPATH`.
22. Prompt: no change is needed today. After steps 2 to 12, run `python3 -m builders.build verify-prompts`; add "NMLSR" and "HOEPA" to the Terminology line of `prompts/hmda.md` only if the new messages use them.
