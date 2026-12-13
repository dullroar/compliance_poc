---
gist: "Read me when: you work on a finding of the regulation audit of the regime `atr` (2026-12-11), or you review what the audit found."
---

> Audit record of 2026-12-11, model Claude Fable 5.2 at high effort, read-only. It is the reading of a model, not a legal review. `<audit work folder>` is the work folder of the auditor: the probe scripts and the fetched regulation text are not kept in the repository. Each probe input and output that a finding needs is in the finding. The brief of the audit is [audit-brief.md](../audit-brief.md).

# Audit: atr (Ability to repay and qualified mortgages), specification revision 4
Auditor: Claude Fable 5.2, effort high, 2026-12-11. Method: brief of 2026-12-11.

## Verdict

NEEDS WORK. 19 findings: 5 of S1, 4 of S2, 8 of S3, 2 of S4. Three deferred issues are in class 3.
The findings that matter most:

1. The debt rules can give `satisfied` and `Compliant` when the file itself shows that a debt is not in the total (F01), or that the total of monthly debt obligations is less than its recorded parts (F02).
2. The evaluator gives `Non-Compliant` for a loan that the file calls a general qualified mortgage, with each tested qualified mortgage condition met, because of a paragraph (c) factor that paragraph (e)(1) does not require (deferred issue "Safe harbor and presumption of compliance", class 3).
3. The pack amounts for 2026 are the base amounts of the regulation, not the 2026 amounts of the official commentary. `ATR-QM-POINTS-FEES` and `ATR-QM-PRICE` give `not_satisfied` for loans that the 2026 amounts permit, and `ATR-QM-POINTS-FEES` gives `satisfied` in two bands of loan amounts where the 2026 limit is lower (F05). The shipped sample loan (2024) gets `Potential Issue` only because the pack has no record for 2024 (F06).

No finding shows a wrong quote. Each quote of the specification is in the pinned text.

## Checks run

- `.venv/bin/python scripts/check_regime_spec.py atr`: `ok atr: 25 requirements`.
- `.venv/bin/python scripts/check_regime_spec.py --current atr`: `ok atr: 25 requirements` (`authorities.yaml` is equal to a new export).
- `.venv/bin/python scripts/trace_spec.py atr`: FAIL, `ModuleNotFoundError: No module named 'evaluator_contract'`. The command of the brief needs `PYTHONPATH=tests`.
- `PYTHONPATH=tests .venv/bin/python scripts/trace_spec.py atr`: `ok atr: 25 requirements traced (stage code)`.
- `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_atr_evaluator`: 40 tests, OK.
- Probes: `<audit work folder>/probe/atr/probe1.py`, `<audit work folder>/probe/atr/probe2.py` and `<audit work folder>/probe/atr/probe3.py`. All ran. The findings give the inputs and outputs.
- Currency of the pins: I fetched 12 CFR 1026.3 and 1026.43 from the eCFR versioner for 2026-12-09 (title 12 `up_to_date_as_of` 2026-12-09, `latest_amended_on` 2026-12-04). Both files are byte-identical to the pins (`cmp`). The pins are current.
- Official commentary: I fetched Supplement I to Part 1026 from the eCFR versioner for 2026-12-09 (2.8 MB, not pinned in the pack). I read the comments to 1026.43 and to 1026.3(a). Where a finding uses them, it says "fetched commentary".
- This audit wrote no file in the repository. At the end, `git status --short` shows ` M memory/AGENTS.md`, `?? memory/claude-only-testing.md` and `?? plans/archive/regaudit/`. This audit did not make these changes; they were not there at the first check.

## Coverage table

Source: `compliance_mcp/atr/pack/sources/12-cfr-1026-43.xml` unless the row says 1026.3.

| Paragraph | Requirement, issue or gap |
| --- | --- |
| 1026.3(a)(1), (a)(2) | ATR-APPLIES-PURPOSE |
| 1026.3(b) to (h) | issue "Other exemptions of 12 CFR 1026.3" |
| (a), (a)(1), (a)(2) | ATR-APPLIES-SCOPE |
| (a)(3)(i), (ii), (iv), (v)(A), (vi) | ATR-APPLIES-REPAYMENT |
| (a)(3)(iii) | ATR-APPLIES-REPAYMENT for the construction phase. GAP for the permanent phase (F08) |
| (a)(3)(v)(B) | ATR-APPLIES-REPAYMENT, but the condition "operating in accordance with regulations prescribed by" HUD is dropped (F12) |
| (a)(3)(v)(C) | ATR-APPLIES-REPAYMENT |
| (a)(3)(v)(D), (a)(3)(vii) | issue "Nonprofit creditor exemption" |
| (b)(1) | ATR-APPLIES-SCOPE (same words as (a)) |
| (b)(2), (b)(3), (b)(5), (b)(6), (b)(7), (b)(11) | facts of the case, used by ATR-PAYMENT-CALCULATION. No line in "Out of scope" says that the case gives these pinned definitions as facts (note in F19) |
| (b)(4) first sentence | ATR-PAYMENT-CALCULATION |
| (b)(4) second sentence | GAP, no effect today (F19) |
| (b)(8) | ATR-MORTGAGE-OBLIGATIONS |
| (b)(9), (b)(10) | issue "Definitions in sections that are not pinned" |
| (b)(12) | fact of the case (`simultaneous_loan.known`), not quoted (F19) |
| (b)(13)(i) | ATR-VERIFY-INCOME, but "or reviewed" is dropped (F03) |
| (b)(13)(ii) to (iv) | ATR-VERIFY-INCOME, ATR-VERIFY-EMPLOYMENT, ATR-VERIFY-DEBTS |
| (b)(14), (b)(15) | ATR-QM-PACE; issue "PACE escrow and PACE company duties" |
| (c)(1) | ATR-DETERMINATION. "Reasonable and good faith" is out of scope (line 47 of the specification) |
| (c)(2) lead-in "Except as provided otherwise in paragraphs (d), (e), and (f)" | issue "Safe harbor and presumption of compliance" (class 3) |
| (c)(2)(i) | ATR-CONSIDER-INCOME (F15) |
| (c)(2)(ii) | ATR-CONSIDER-EMPLOYMENT |
| (c)(2)(iii), (c)(5) | ATR-PAYMENT-CALCULATION (F11, F16) |
| (c)(2)(iv), (c)(6) | ATR-SIMULTANEOUS-LOAN |
| (c)(2)(v) | ATR-MORTGAGE-OBLIGATIONS |
| (c)(2)(vi) | ATR-CONSIDER-DEBTS (F01) |
| (c)(2)(vii), (c)(7)(ii) | ATR-CONSIDER-DTI (F04) |
| (c)(7)(i)(A), (B) | GAP: no requirement holds what the two totals contain (F02) |
| (c)(2)(viii) | ATR-CONSIDER-CREDIT-HISTORY |
| (c)(3) general duty | ATR-VERIFY-EMPLOYMENT, ATR-VERIFY-DEBTS. GAP for mortgage-related obligations, simultaneous loans and credit history (F07) |
| (c)(3)(i), (c)(4) | ATR-VERIFY-INCOME |
| (c)(3)(ii) | ATR-VERIFY-EMPLOYMENT |
| (c)(3)(iii) | ATR-VERIFY-DEBTS |
| (d)(1), (d)(2), (d)(3) | ATR-APPLIES-REFINANCE; issue "Refinancing of a non-standard mortgage" (class 3) |
| (d)(4) | issue "Refinancing of a non-standard mortgage" (a permission) |
| (d)(5) | issue "Refinancing of a non-standard mortgage" |
| (e)(1) | issue "Safe harbor and presumption of compliance" (class 3) |
| (e)(2)(i) | ATR-QM-PAYMENTS |
| (e)(2)(ii) | ATR-QM-TERM |
| (e)(2)(iii), (e)(3)(i), (ii) | ATR-QM-POINTS-FEES (F05) |
| (e)(2)(iv) | ATR-QM-UNDERWRITING |
| (e)(2)(v) | issue "General qualified mortgage conditions that no requirement tests separately" |
| (e)(2)(vi) | ATR-QM-PRICE (F05) |
| (e)(3)(iii), (iv) | issue "Points and fees cure" |
| (e)(4) to (e)(7), (f) | out of scope (line 49); issue "Other qualified mortgage types" |
| (g)(1)(i) | issue "Prepayment penalty offers through a broker or an originator" (class 3 for this part) |
| (g)(1)(ii) | ATR-PREPAY-PERMITTED |
| (g)(2) | ATR-PREPAY-LIMITS |
| (g)(3)(i), (ii), (v) | ATR-PREPAY-ALTERNATIVE |
| (g)(3)(iii), (iv) | ATR-PREPAY-ALTERNATIVE tests them, with no authority (F13) |
| (g)(4), (g)(5) | issue "Prepayment penalty offers through a broker or an originator" |
| (g)(6) | GAP (F09) |
| (h) | issue "Evasion with open-end credit" |
| (i)(1), (i)(3) | issue "PACE escrow and PACE company duties" |
| (i)(2) | ATR-QM-PACE (F17) |
| Not pinned: Supplement I, comments 43(e)(3)(ii)-1 and 43(e)(2)(vi)-3 (annual amounts) | F05. Fetched |
| Not pinned: Supplement I, comment 43(b)(13)(i)-1 (reviewed record), comments 43(c)(3)-3 to -7 (verification) | F01, F03, F07. Fetched |
| Not pinned: 1026.25(c)(3) (records of compliance with 1026.43) | issue "Record retention". From knowledge, not verified against text |
| Not pinned: 1026.32(b)(1), (b)(6), 1026.35(a), 1026.36(a), 1026.2(a) | issue "Definitions in sections that are not pinned" |

## Findings

### ATR-F01 A debt that the credit report shows and the application does not state can be left out of the total, and the rule is `satisfied`
- Severity / dimension / confidence: S1 / B (specification), then C / confirmed (probe and text).
- Regulation: 12 CFR 1026.43(c)(2)(vi), `12-cfr-1026-43.xml`: "The consumer's current debt obligations, alimony, and child support;". The text has no limit to debts that the application states. Fetched commentary, comment 43(c)(3)-3: "If a credit report reflects a current debt obligation that a consumer has not listed on the application, the creditor complies with § 1026.43(c)(3) if the creditor considers the existence and amount of the debt obligation as it is reflected in the credit report."
- Repository: `specs/regimes/atr.md:384-385` ("each debt of the application is in the total"); `compliance_mcp/atr/rules.py:388-390` (`continue  # The rule tests the debts of the application.`); catalog `compliance_common/templates/catalog/atr.yaml:88-90`.
- What is wrong: The rule tests only debts with `stated_on_application` true. A debt that the file records with `shown_on_credit_report: true`, `stated_on_application: false` and `included_in_total: false` is skipped. The file itself shows a known debt that is not in the total, and the result is `Compliant`.
- Evidence: probe P2. `good_case()` plus the debt `{"id": "d2", "kind": "debt", "monthly_amount": 900, "stated_on_application": false, "shown_on_credit_report": true, "included_in_total": false, "record_type": "credit_report", "record_prepared_by": "third_party"}`. Output: `ATR-CONSIDER-DEBTS = satisfied`, `ATR-VERIFY-DEBTS = satisfied`, `ATR-CONSIDER-DTI = satisfied`, classification `Covered`, result `Compliant`.
- Fix: Specification first: `ATR-CONSIDER-DEBTS` tests each recorded debt, alimony and child support item. `not_satisfied` when a recorded item has `included_in_total: false`. If the owner wants the flexibility of comment 43(c)(2)(vi)-1 (a debt that is paid off at or before consummation, a disputed credit report item), add a fact `debts[].exclusion_reason` and give `review_required` for an excluded item with a reason. Increase the revision. Then `rules.py` (remove lines 389-390), `input.schema.json`, catalog `refer` and `action` of `ATR-CONSIDER-DEBTS`, and a test in `tests/test_atr_evaluator.py::AbilityTests.test_debts_considered` with the probe case.

### ATR-F02 No requirement holds what "total monthly debt obligations" contains; a total that is less than its recorded parts is `satisfied`
- Severity / dimension / confidence: S1 / A and C / confirmed (probe and text).
- Regulation: 12 CFR 1026.43(c)(7)(i)(A), `12-cfr-1026-43.xml`: "The term total monthly debt obligations means the sum of: the payment on the covered transaction, as required to be calculated by paragraphs (c)(2)(iii) and (c)(5) of this section; simultaneous loans, as required by paragraphs (c)(2)(iv) and (c)(6) of this section; mortgage-related obligations, as required by paragraph (c)(2)(v) of this section; and current debt obligations, alimony, and child support, as required by paragraph (c)(2)(vi) of this section." Paragraph (c)(2)(vii) requires the ratio or residual income "in accordance with paragraph (c)(7)".
- Repository: `specs/regimes/atr.md:398-425` (the authorities are (c)(2)(vii), (c)(7)(ii)(A), (c)(7)(ii)(B) and the heading of (c)(7); no quote of (c)(7)(i)(A) or (B)); `compliance_mcp/atr/rules.py:399-400` (the only test of the total is `total < sum of the included debts`); `rules.py:405-427`.
- What is wrong: `ATR-CONSIDER-DTI` checks that the recorded ratio agrees with two totals. No rule checks that the debt total holds the loan payment, the simultaneous loan payment and the mortgage-related obligations. The evaluator already has the recorded mortgage-related obligations and debts, so it can see that a total is too small. The schema has no amount for the loan payment (except `payment.monthly_payment`, read only for a balloon loan) and none for the simultaneous loan payment.
- Evidence: probe P3. `make(total_monthly_debt_obligations=500, dti__value=6.25)`. The case records one debt of 500 and a property tax of 300 (`included_amount` 300). The total of 500 cannot hold the debt, the tax and a loan payment. Output: `ATR-CONSIDER-DEBTS = satisfied`, `ATR-CONSIDER-DTI = satisfied`, `ATR-MORTGAGE-OBLIGATIONS = satisfied`, result `Compliant`.
- Fix: Specification first: add the authorities (c)(7)(i)(A) and (c)(7)(i)(B) to `ATR-CONSIDER-DTI`, with the quotes above. Add the outcome text: `not_satisfied` when the total is less than the sum of the recorded parts (the loan payment considered, the simultaneous loan payment considered, the included mortgage-related obligations, the included debts); `unable_to_determine` when a part is not recorded. Add the facts `payment.monthly_payment` for each loan type and `simultaneous_loan.monthly_payment`. Then `input.schema.json`, `rules.py` (`_dti`, `_debts_considered`), the catalog fields, the fixture `tests/fixtures/regimes/atr.json`, `sample_loan.json` (`atr_case`), and a test with the probe case.

### ATR-F03 A record that the consumer or the creditor prepared and an appropriate third party reviewed is failed
- Severity / dimension / confidence: S1 / B (specification), then C / confirmed (probe and text).
- Regulation: 12 CFR 1026.43(b)(13)(i), `12-cfr-1026-43.xml`: "A document or other record prepared or reviewed by an appropriate person other than the consumer, the creditor, or the mortgage broker, ..., or an agent of the creditor or mortgage broker;". Fetched commentary, comment 43(b)(13)(i)-1: "a profit-and-loss statement prepared by a self-employed consumer and reviewed by a third-party accountant is a third-party record".
- Repository: `specs/regimes/atr.md:452` ("the record type and who prepared it"; the quote at line 467 has "prepared or reviewed"); `compliance_mcp/atr/rules.py:448-449`; `compliance_mcp/atr/pack/input.schema.json:129,154,164` (`record_prepared_by` only); catalog `atr.yaml:112` ("record who prepared it"), `atr.yaml:354-358`; test `tests/test_atr_evaluator.py:301-302`.
- What is wrong: The rule reads only who prepared the record. A case cannot record that a third party reviewed it. A profit-and-loss statement of a self-employed farmer, reviewed by an accountant, is the example of the commentary and a usual record for this institution. The evaluator gives `not_satisfied` and `Non-Compliant` for it. The enum also has no value for an agent of the mortgage broker.
- Evidence: probe P6. `make(income_items=[{"id": "i", "kind": "income", "record_type": "profit_and_loss_reviewed_by_accountant", "record_prepared_by": "consumer"}])`. Output: `ATR-VERIFY-INCOME = not_satisfied`, result `Non-Compliant`.
- Fix: Specification first: in the three `ATR-VERIFY-*` requirements, read "who prepared it and, if a person other than the consumer, the creditor, the broker or their agents reviewed it, who reviewed it". A record with a third-party reviewer is a third-party record. Then add `record_reviewed_by` (same enum plus `none`) to the three places of `input.schema.json`, add `mortgage_broker_agent` to the enum, change `_third_party` in `rules.py`, change the catalog `action` of `ATR-VERIFY-INCOME` and the `why` of `debts.record_prepared_by`, and add tests for a reviewed record (satisfied) and a record with no third-party reviewer (not satisfied).

### ATR-F04 `ATR-CONSIDER-DTI` gives `not_satisfied` for a rounding difference; the tolerance is a made-up pack value that the requirement does not name, under the mark V
- Severity / dimension / confidence: S1 / B and C / behavior confirmed (probe); the reading is likely.
- Regulation: 12 CFR 1026.43(c)(7)(ii)(A), `12-cfr-1026-43.xml`: "the creditor must consider the ratio of the consumer's total monthly debt obligations to the consumer's total monthly income." The text sets no precision for a recorded ratio.
- Repository: `specs/regimes/atr.md:404-405` ("the recorded value agrees with the two totals"; "the value does not agree with the totals"); `specs/regimes/atr.md:38-42` ("Pack values" names only the annual amounts); `compliance_mcp/atr/pack/thresholds.yaml:23-24` (`dti_agreement_tolerance_points: 0.05`, `residual_agreement_tolerance_dollars: 0.5`, "made up for the demonstration"); `compliance_mcp/atr/rules.py:420-427`; rule message `rules.py:407`.
- What is wrong: The requirement has the mark V and the basis `regulatory`. Its `not_satisfied` boundary is a policy value that the specification does not name. A creditor that records a ratio as a whole percent gets `Non-Compliant` with the citation 1026.43(c)(7). The message says "must ... agree with the totals (1026.43(c)(7))"; paragraph (c)(7) does not say that.
- Evidence: probe Q1. `make(total_monthly_debt_obligations=2780, dti__value=35)` (income 8000, computed 34.7500). Output: `ATR-CONSIDER-DTI = not_satisfied`, `value 35`, `computed 34.7500`, result `Non-Compliant`. Probe P20: value 35.05 gives `satisfied`, value 35.06 gives `not_satisfied` (computed 35).
- Fix: Specification first: keep `ATR-CONSIDER-DTI` (V) for "the creditor considered a measure and the file records its value and the totals". Move the agreement test to a new requirement, for example `ATR-DTI-AGREEMENT`, basis `institution_policy`, mark S, source `pack-atr-thresholds`, with the outcome `review_required` (not `not_satisfied`) when the value differs from the totals by more than the tolerance. State the tolerance in "Pack values". Then `rules.py`, catalog (new rule entry), tests for both sides of the boundary, and the fixture count in `tests/test_atr_evaluator.py:115` (21 duties becomes 22, or the fixture changes).

### ATR-F05 The pack amounts for 2026 are the base amounts of the regulation, not the 2026 amounts
- Severity / dimension / confidence: S1 (a stale number that gives wrong answers in both directions) / A (currency) / confirmed (fetched commentary and probes).
- Regulation: 12 CFR 1026.43(e)(3)(ii), `12-cfr-1026-43.xml`: "The dollar amounts, including the loan amounts, in paragraph (e)(3)(i) of this section shall be adjusted annually on January 1 ... See the official commentary to this paragraph (e)(3)(ii) for the current dollar amounts." Paragraph (e)(2)(vi) says the same for the price tiers. Fetched commentary (eCFR, 2026-12-09), comment 43(e)(3)(ii)-1.xii: "For 2026 ... A. For a loan amount greater than or equal to $137,958: 3 percent of the total loan amount; B. ... greater than or equal to $82,775 but less than $137,958: $4,139; C. ... greater than or equal to $27,592 but less than $82,775: 5 percent of the total loan amount; D. ... greater than or equal to $17,245 but less than $27,592: $1,380; E. ... less than $17,245: 8 percent of the total loan amount." Comment 43(e)(2)(vi)-3.v: for 2026 the tiers are $137,958 and $82,775. The commentary has no entry for 2027 on 2026-12-09.
- Repository: `compliance_mcp/atr/pack/thresholds.yaml:10-22` (100000, 60000, 3000, 20000, 12500, 1000; 110260, 66156, for 2026-01-01 to 2026-12-31); `specs/regimes/atr.md:42`; tests `tests/test_atr_evaluator.py:363-368` and `385-390`; contract strings `tests/test_atr_evaluator.py:100-101`. The issue "Annual dollar amounts have no pinned source and no policy source" has the status `applied` and records the owner decision to use demonstration values.
- What is wrong: The specification says the truth about the values. But the decision record shows them as the limit of the rule, with the quote "(indexed for inflation)", and gives a firm result. Most errors are a false `not_satisfied`, because each base amount is lower than the 2026 amount. But `ATR-QM-POINTS-FEES` also gives a false `satisfied` in two bands: a loan amount from $12,500 to less than $17,245 (the pack gives the dollar limit $1,000; the 2026 limit is 8 percent of the total loan amount) and from $60,000 to less than $82,775 (the pack gives $3,000; the 2026 limit is 5 percent of the total loan amount), when the total loan amount is less than $12,500 or $60,000. The total loan amount is usually less than the loan amount. For the price tiers of `ATR-QM-PRICE` the error is only a false `not_satisfied` (I compared each tier).
- Evidence: false `satisfied`, probe R1 (probe3): loan 60000, total loan amount 58000, points and fees 2950, consummation 2026-11-16: `ATR-QM-POINTS-FEES = satisfied`, threshold 3000, result `Compliant`. The 2026 limit is 5 percent of 58000 = $2,900. Probe R2: loan 12500, total loan amount 12000, points and fees 990: `satisfied`, threshold 1000, result `Compliant`. The 2026 limit is 8 percent of 12000 = $960. A scan of loan amounts from 1000 to 200000 with a total loan amount of 97 percent of the loan amount finds a higher pack limit from 12500 to 12850 and from 60000 to 61850; with 100 percent it finds none. False `not_satisfied`, probe P5a: loan 120000, total loan amount 118000, points and fees 4000: `ATR-QM-POINTS-FEES = not_satisfied`, threshold 3540.00. The 2026 limit is $4,139. Probe P5b: loan 90000, points and fees 3500: `not_satisfied`, threshold 3000. The 2026 limit is $4,139. Probe P5c: first lien, loan 120000, spread 2.5: `ATR-QM-PRICE = not_satisfied`, threshold 2.25. The 2026 limit is 3.5. Probe P5d: first lien, loan 80000, spread 4.0: `not_satisfied`, threshold 3.5. The 2026 limit is 6.5. The test at `tests/test_atr_evaluator.py:387` expects `not_satisfied` for loan 80000 with a spread of 3.5; with the 2026 amounts the answer is `satisfied`.
- Fix: Owner decision first (this reverses the decision of 2026-12-10). Pin an extract of Supplement I with the comments 43(e)(3)(ii)-1 and 43(e)(2)(vi)-3 as a regulatory source in `pack/manifest.yaml` and `builders/sources.yaml`. Specification: change "Pack values" (the amounts are the commentary amounts for each year), and add an authority with a quote of the 2026 entries to `ATR-QM-POINTS-FEES` and `ATR-QM-PRICE`. Pack: 2026 record with 137958, 82775, 4139, 27592, 17245, 1380 and 137958, 82775. Add 2024 (130461, 78277, 3914, 26092, 16308, 1305; 130461, 78277) and 2025 (134841, 80905, 4045, 26968, 16855; 134841, 80905) if the sample loan stays in 2024. Check the 2025 amount for tier D against the Federal Register before use: the fetched eCFR text prints $1,305 for 2025, the same as 2024, which does not fit a 3.4 percent increase. Then the tests `test_points_and_fees_tiers` and `test_price`, and the contract strings.

### ATR-F06 `ATR-CONSIDER-DTI` depends on the dated pack record; a recorded consummation date outside 2026 is reported as a missing fact, and the sample loan gets `Potential Issue`
- Severity / dimension / confidence: S2 / C and E / confirmed (probe).
- Regulation: 12 CFR 1026.43(c)(2)(vii) and (c)(7), `12-cfr-1026-43.xml`. The duty has no annual amount.
- Repository: `compliance_mcp/atr/rules.py:414-415` (`if c.threshold is None: unknown.append("consummation_date")`); `compliance_mcp/atr/pack/thresholds.yaml:10-12, 23-24` (the tolerances are in the record for 2026); `specs/regimes/atr.md:40` (only the qualified mortgage limits give `unable_to_determine` when the pack has no amount); `sample_loan.json` (`atr_case.consummation_date` 2024-05-01, `review_date` 2024-06-01); `tests/test_agent_runner.py:386` (expects `("Covered", "Potential Issue")` for `atr`); `tests/test_auditor_evaluator.py:252` (comment "the ATR pack amounts cover 2026 only").
- What is wrong: The tolerance of the DTI rule is not an annual amount, but the code reads it from the record for the consummation year. For a date outside 2026 the rule gives `unable_to_determine`. The missing fact is named `consummation_date` with the reason "needed to test ATR-CONSIDER-DTI", though the date is recorded. The loan officer is told to record a fact that the file has. The specification does not have this outcome. The sample loan of the product shows `Potential Issue` for this reason only, and a test expects it.
- Evidence: probe P1. `sample_loan.json` `atr_case`: classification `Covered`, result `Potential Issue`; the only rule that is not `satisfied`, `applies` or `does_not_apply` is `ATR-CONSIDER-DTI = unable_to_determine`; missing facts `[("consummation_date", "needed to test ATR-CONSIDER-DTI")]`. Probe P14: consummation 2025-12-31 and 2027-01-04 give the same.
- Fix: Move the two tolerances out of the dated record (top level of `thresholds.yaml`, or the new requirement of F04). `rules.py`: `_dti` does not read `c.threshold` for a date. Where a rule does need a pack amount for the date, report `pack_amounts_for_consummation_date` (as `_qm_points` does), never `consummation_date`. Then change `tests/test_agent_runner.py:386` to the true result of the sample loan, remove the workaround at `tests/test_auditor_evaluator.py:252` if F05 adds a 2024 record, and add a test `test_dti_does_not_depend_on_the_pack_year`.

### ATR-F07 No requirement holds the verification of mortgage-related obligations, simultaneous loans and credit history
- Severity / dimension / confidence: S2 / A / confirmed (text; no issue entry, no line in "Out of scope").
- Regulation: 12 CFR 1026.43(c)(3), `12-cfr-1026-43.xml`: "A creditor must verify the information that the creditor relies on in determining a consumer's repayment ability under § 1026.43(c)(2) using reasonably reliable third-party records, except that:". The duty covers all of (c)(2), not only income, employment and debts. Fetched commentary: comment 43(c)(3)-4 "Verification of simultaneous loans", 43(c)(3)-5 "Verification of mortgage-related obligations" (a record of a taxing authority for property taxes), 43(c)(3)-7 "Verification of credit history".
- Repository: `specs/regimes/atr.md:357-378` (`ATR-MORTGAGE-OBLIGATIONS` reads amounts only), `330-355` (`ATR-SIMULTANEOUS-LOAN`), `427-446` (`ATR-CONSIDER-CREDIT-HISTORY`), `448-532` (the three `ATR-VERIFY-*` requirements); `compliance_mcp/atr/pack/input.schema.json:87-111` (no record fields for the simultaneous loan or the obligations).
- What is wrong: A file with property taxes that the consumer stated, with no record, gets `satisfied` for `ATR-MORTGAGE-OBLIGATIONS` and can be `Compliant`. The specification is silent about it.
- Evidence: comparison of the text with the requirements. Probe Q5: `good_case()` has no record of the property tax and gives `ATR-MORTGAGE-OBLIGATIONS = satisfied`; the schema has no field to record one.
- Fix: Specification first: add `ATR-VERIFY-OBLIGATIONS` (each mortgage-related obligation has a third-party record), `ATR-VERIFY-SIMULTANEOUS-LOAN` and `ATR-VERIFY-CREDIT-HISTORY`, each with the quote of (c)(3) above and the definitions of (b)(13); or one requirement `ATR-VERIFY-OTHER` with three parts. If the owner defers them, write one issue entry and one line in "Out of scope". Then schema (`record_type`, `record_prepared_by`, `record_reviewed_by` on the obligation items, the simultaneous loan and a `credit_history_record` object), `rules.py` (reuse `_third_party`), catalog entries, tests for each outcome.

### ATR-F08 The exemption for a construction phase covers the whole file; the permanent phase has no requirement
- Severity / dimension / confidence: S2 / A and B / likely (clear text, the case model decides the effect).
- Regulation: 12 CFR 1026.43(a)(3)(iii), `12-cfr-1026-43.xml`: "A construction phase of 12 months or less of a construction-to-permanent loan;". The exemption is for the phase. Fetched commentary, comment 43(a)(3)-2: "the construction phase and the permanent phase may be treated as separate transactions for the purpose of compliance with § 1026.43(c) through (f), and the construction phase of the loan is exempt". Comment 43(a)(3)-1: for a renewable bridge loan "the loan term does not include any additional period of time that could result from a renewal provision provided that any renewal possible under the loan contract is for one year or less".
- Repository: `specs/regimes/atr.md:114`; `compliance_mcp/atr/rules.py:142-146`; `compliance_mcp/atr/pack/input.schema.json` (`repayment_exemption`, `exemption_term_months`); catalog `atr.yaml:234-238`.
- What is wrong: With `repayment_exemption: construction_phase` and a term of 12 months or less, no repayment ability rule runs and the result is `Not Applicable`. A construction-to-permanent loan is one file at this kind of lender. The specification does not say that the permanent phase stays subject to paragraphs (c) through (f), and a case cannot say which phase it is. The specification also does not say which term `exemption_term_months` is (the initial term, without a renewal of one year or less).
- Evidence: probe P10. `make(repayment_exemption="construction_phase", exemption_term_months=12)`: classification `Exempt From Repayment Ability`, result `Not Applicable`, no `ATR-DETERMINATION` result.
- Fix: Specification first: in `ATR-APPLIES-REPAYMENT`, state that the value `construction_phase` is for a case that holds only the construction phase, and that the permanent phase is a case of its own with the exemption `none`. Add a fact `permanent_phase_in_this_case` (true gives `applies`, so the duties run). State that the term is the initial term. Then schema, `rules.py`, catalog `why` of `exemption_term_months`, tests.

### ATR-F09 Paragraph (g)(6) has no requirement, no issue entry and no line in "Out of scope"
- Severity / dimension / confidence: S2 (low weight) / A / confirmed (text and probe).
- Regulation: 12 CFR 1026.43(g)(6), `12-cfr-1026-43.xml`: "This paragraph (g) applies only if a covered transaction is consummated with a prepayment penalty and is not violated if: (i) A covered transaction is consummated without a prepayment penalty; or (ii) The creditor and consumer do not consummate a covered transaction."
- Repository: `specs/regimes/atr.md:714-806` (the three `ATR-PREPAY-*` requirements); `compliance_mcp/atr/rules.py:638-644` (`_penalty_gate` reads only `has_penalty`).
- What is wrong: The three rules give `not_satisfied` for a file with no consummation date. A review before consummation, or of a loan that was not consummated, gets `Non-Compliant` where the text says that paragraph (g) is not violated.
- Evidence: probe P9. `make(penalty_case(), qm_designation="none", consummation_date=DROP)`: `ATR-PREPAY-PERMITTED = not_satisfied`, result `Non-Compliant`.
- Fix: Specification first: state in "How the requirements work together" that the prepayment requirements read the terms with which the loan is, or will be, consummated, and add the authority (g)(6) to `ATR-PREPAY-PERMITTED`. When the consummation date is not recorded, a failed condition gives `review_required` with a message that the penalty must be removed before consummation. Then `rules.py`, a test.

### ATR-F10 For a loan that is exempt from repayment ability, `ATR-APPLIES-REFINANCE` still runs
- Severity / dimension / confidence: S3 / C / confirmed (probe).
- Regulation: 12 CFR 1026.43(a)(3), `12-cfr-1026-43.xml`: "For purposes of paragraphs (c) through (f) of this section:". Paragraph (d) is one of these paragraphs.
- Repository: `specs/regimes/atr.md:31` ("the repayment ability and qualified mortgage requirements do not run") and `:36` ("A covered loan that is exempt from repayment ability and has no prepayment penalty has the compliance result `Not Applicable`"); `compliance_mcp/atr/rules.py:717` (`rules.extend([repayment, _refinance(c)])` before the test of `exempt`).
- What is wrong: A reverse mortgage with no penalty and no refinance facts gets `Potential Issue`, not `Not Applicable`, and a missing fact `refinance.exemption_claimed`. With `exemption_claimed: false`, the record holds `ATR-APPLIES-REPAYMENT = does_not_apply` and `ATR-APPLIES-REFINANCE = applies` ("the duties apply") for the same paragraphs.
- Evidence: probe P4a. `make(repayment_exemption="reverse_mortgage", refinance=DROP)`: classification `Exempt From Repayment Ability`, result `Potential Issue`, `ATR-APPLIES-REFINANCE = unable_to_determine`. Probe P4b (refinance not claimed): `ATR-APPLIES-REFINANCE = applies`, result `Not Applicable`.
- Fix: Specification: say in "How the requirements work together" that `ATR-APPLIES-REFINANCE` does not run when `ATR-APPLIES-REPAYMENT` gives `does_not_apply`. `rules.py`: run `_refinance` only when the loan is not exempt. Test: change `test_exempt_loan_runs_only_the_prepayment_rules` to assert that the rule IDs are the three `ATR-APPLIES-*` rules that ran and the three `ATR-PREPAY-*` rules, and add the case of P4a.

### ATR-F11 For an interest-only or negative amortization loan the code needs `payment.fully_amortizing: true`; the specification and the text do not
- Severity / dimension / confidence: S3 / C / confirmed (probe).
- Regulation: 12 CFR 1026.43(c)(5)(ii)(B)(2), `12-cfr-1026-43.xml`: "Substantially equal, monthly payments of principal and interest that will repay the loan amount over the term of the loan remaining as of the date the loan is recast." The words "fully amortizing" are only in the general rule (c)(5)(i)(B). Paragraph (b)(2) defines a fully amortizing payment as one that repays the loan amount "over the loan term", which the special payment does not.
- Repository: `specs/regimes/atr.md:291-292`; `compliance_mcp/atr/rules.py:290-297` (the three flags are tested for a loan with no feature and for both special loan types).
- What is wrong: The code reads a fact that the requirement does not name for this method. A file that records `fully_amortizing: false` for the payment of an interest-only loan, which is correct by the definition of (b)(2), gets `not_satisfied`.
- Evidence: probe P7b. Interest-only case of the test (`principal_repaid` 300000, `term_repaid_months` 240, `term_remaining_at_recast_months` 240) with `fully_amortizing: false`: `ATR-PAYMENT-CALCULATION = not_satisfied`, result `Non-Compliant`. With `true` (P7a): `satisfied`.
- Fix: `rules.py`: for the features `interest_only` and `negative_amortization`, test `payment.monthly` and `payment.substantially_equal` only; the principal and term tests at lines 298-306 hold the rest. Add a test with `fully_amortizing` dropped for an interest-only loan (expected `satisfied`).

### ATR-F12 `ATR-APPLIES-REPAYMENT` drops a condition of paragraph (a)(3)(v)(B)
- Severity / dimension / confidence: S3 / B / confirmed (text).
- Regulation: 12 CFR 1026.43(a)(3)(v)(B), `12-cfr-1026-43.xml`: "A creditor designated as a Downpayment Assistance through Secondary Financing Provider, pursuant to 24 CFR 200.194(a), operating in accordance with regulations prescribed by the U.S. Department of Housing and Urban Development applicable to such persons;".
- Repository: `specs/regimes/atr.md:139` (the quote stops before "operating in accordance with"); `specs/regimes/atr.md:114`; `compliance_mcp/atr/rules.py:23-24` (`downpayment_assistance_provider` is in `_EXEMPT_ALWAYS`).
- What is wrong: The specification treats the condition of (C) ("provided that") as a fact, and treats (B) as a designation only. The text of (B) has a second condition. The designation alone gives `does_not_apply` (probe P18).
- Evidence: probe P18. `make(repayment_exemption="downpayment_assistance_provider")`: `ATR-APPLIES-REPAYMENT = does_not_apply`, result `Not Applicable`.
- Fix: Specification: extend the quote to the end of the paragraph, and either add a fact (as for (C)) or state that the value `downpayment_assistance_provider` means that the file records both the designation and the operation under the HUD regulations. Then `rules.py` and a test if a fact is added. This institution is unlikely to use this exemption, so the second option is enough.

### ATR-F13 Citations: parent paragraphs for sub-paragraph quotes, two tested conditions with no authority, and one message that cites the exception for the duty
- Severity / dimension / confidence: S3 / B and D / confirmed (text).
- Regulation and repository:
  - `specs/regimes/atr.md:310-314`: two quotes with the cite "12 CFR 1026.43(c)(5)(ii)(A)". The words are in (c)(5)(ii)(A)(1) and (c)(5)(ii)(A)(2). The catalog `atr.yaml:62` shows the same cite twice.
  - `specs/regimes/atr.md:316`: cite (c)(5)(ii)(B); the words are in (c)(5)(ii)(B)(2). Line 319: cite (c)(5)(ii)(C); the words are in (c)(5)(ii)(C)(2).
  - `specs/regimes/atr.md:645`: cite (e)(2)(iv)(B); the words "The outstanding principal balance over the remaining term ..." are in (e)(2)(iv)(B)(1). The requirement also uses (e)(2)(iv)(B)(2) ("The loan amount over the loan term;", 35 characters) with no authority.
  - `specs/regimes/atr.md:793-804`: `ATR-PREPAY-ALTERNATIVE` tests the periodic payment conditions and the points and fees condition (`rules.py:699-700`). The text is (g)(3)(iii) "Satisfies the periodic payment conditions under paragraph (e)(2)(i) of this section;" and (g)(3)(iv) "Satisfies the points and fees conditions under paragraph (e)(2)(iii) of this section, based on the information known to the creditor at the time the transaction is offered; and". The requirement has no authority for either.
  - `compliance_mcp/atr/rules.py:476`: the message "The employment status must be verified when the creditor relies on it (1026.43(c)(3)(ii))". Paragraph (c)(3)(ii) is the permission to verify orally ("a creditor may verify ... orally"). The duty is in (c)(3).
- What is wrong: An examiner who opens the cited paragraph finds a heading, or a permission, and not the words.
- Evidence: the comparison above; `scripts/check_regime_spec.py` checks that a quote is in the source file, not that it is in the cited paragraph.
- Fix: Specification: correct the five cites to the sub-paragraph, add authorities for (e)(2)(iv)(B)(2), (g)(3)(iii) and (g)(3)(iv), increase the revision, export the authorities. `rules.py:476`: cite (c)(3). The catalog cites follow from the export (`trace_spec.py` checks them).

### ATR-F14 Terms in messages and catalog wording that differ from the text
- Severity / dimension / confidence: S3 / D / confirmed (text).
- Regulation and repository:
  - "higher-priced" for two defined terms. `rules.py:649-650` ("that is not higher-priced (1026.43(g)(1))") and catalog `atr.yaml:183` ("A prepayment penalty needs a fixed-rate qualified mortgage that is not higher-priced"), `atr.yaml:482` ("the higher-priced loan result"). Paragraph (g)(1)(ii)(C) says "Is not a higher-priced mortgage loan, as defined in § 1026.35(a)." The same regime uses the other term, "higher-priced covered transaction" of (b)(4), in `ATR-PAYMENT-CALCULATION`. The two terms have different limits.
  - "fixed-rate" and "fixed-APR". Catalog `atr.yaml:183` and `rules.py:649`. Paragraph (g)(1)(ii)(A) says "Has an annual percentage rate that cannot increase after consummation;". Paragraph (g)(3)(i) shows that a step-rate mortgage can be such a loan. "Fixed-rate mortgage" is a defined term of 1026.18(s)(7)(iii) and excludes a step-rate mortgage.
  - "primarily" is dropped. `rules.py:110` and catalog `atr.yaml:7` ("Business, commercial or agricultural credit ... is exempt"). 12 CFR 1026.3(a)(1), `12-cfr-1026-3.xml`: "An extension of credit primarily for a business, commercial or agricultural purpose." For an agricultural lender the word decides mixed-purpose loans.
  - `rules.py:133`: the message of `ATR-APPLIES-REPAYMENT` is "Paragraphs (c) through (f) do not apply to the loans of 1026.43(a)(3)." for each outcome. With the outcome `applies` it reads as the opposite of the result (see the fixture output in probe2).
  - `rules.py:226-227`: with the outcome `satisfied`, the message "A reasonable and good faith determination at or before consummation is necessary" reads as a finding that the determination was reasonable and in good faith. The evaluator tests the date and the conclusion only (`specs/regimes/atr.md:227`).
  - `compliance_mcp/atr/regime.yaml:5`: the `scope_note` names three limits. The evaluator has more: it does not test a qualified mortgage of paragraph (e)(4) to (e)(7) or (f), it does not decide whether other law permits a prepayment penalty ((g)(1)(i)), it does not judge whether a record is "reasonably reliable", and its annual amounts are demonstration values (until F05 is done).
- What is wrong: each item names a term or a sentence that an examiner will read against the paragraph.
- Fix: `rules.py` messages: "a qualified mortgage with an annual percentage rate that cannot increase, that is not a higher-priced mortgage loan (1026.43(g)(1))"; "primarily for a business, commercial or agricultural purpose"; an outcome-specific message for `ATR-APPLIES-REPAYMENT`; for `ATR-DETERMINATION` "The file records a determination dated on or before consummation; the evaluator does not judge whether it was reasonable and in good faith". Catalog `atr.yaml:7, 183, 482`. `regime.yaml:5`. No specification change.

### ATR-F15 `ATR-CONSIDER-INCOME` fails a file that also relied on the value of the dwelling; the text does not have this prohibition in these words
- Severity / dimension / confidence: S3 / B / question (for counsel).
- Regulation: 12 CFR 1026.43(c)(2)(i), `12-cfr-1026-43.xml`: "The consumer's current or reasonably expected income or assets, other than the value of the dwelling, including any real property attached to the dwelling, that secures the loan;". The text says which income or assets count. It does not say that a creditor that considered income fails when it also looked at the value of the dwelling.
- Repository: `specs/regimes/atr.md:248-249`; `compliance_mcp/atr/rules.py:230-233`; catalog `atr.yaml:264-268`.
- What is wrong: `income_or_assets_considered: true` with `relied_on_dwelling_value: true` gives `not_satisfied`. The meaning of the second fact is not defined. If it means "the assets that the creditor counted were the value of the dwelling", the rule is right. If it means "the creditor also took the loan-to-value ratio into account", the rule adds a condition, and the reading is not recorded as a more restrictive one.
- Evidence: probe P12. `make(relied_on_dwelling_value=True)`: `ATR-CONSIDER-INCOME = not_satisfied`, result `Non-Compliant`.
- Fix: Specification: define the fact as "the income or assets that the determination counts include the value of the dwelling that secures the loan", rename it (for example `dwelling_value_counted_as_asset`), and record the question in the issue file. Then schema, `rules.py`, catalog field, fixture, sample loan.

### ATR-F16 `ATR-PAYMENT-CALCULATION` can be `satisfied` because of a small creditor designation that no rule confirms
- Severity / dimension / confidence: S3 / B / likely.
- Regulation: 12 CFR 1026.43(b)(4), `12-cfr-1026-43.xml`: "by 3.5 or more percentage points for a first-lien covered transaction that is a qualified mortgage under paragraph (e)(5), (e)(6), or (f) of this section". The higher limit is for a loan that is such a qualified mortgage, not for a loan that the file calls one.
- Repository: `specs/regimes/atr.md:293`; `compliance_mcp/atr/rules.py:263-266`; test `tests/test_atr_evaluator.py:239`.
- What is wrong: For a first-lien balloon loan with a spread from 1.5 to less than 3.5, the designation `small_creditor` makes the loan "not higher-priced", and the payment of the first five years is enough. The `ATR-QM-*` rules give `review_required` for the same designation, because the evaluator does not test it. The payment rule gives a firm `satisfied` on the same untested fact.
- Evidence: probe P21. Balloon case, `apr` 8.0, `apor` 6.4, `qm_designation: small_creditor`: `ATR-PAYMENT-CALCULATION = satisfied`, `ATR-QM-PAYMENTS = review_required`.
- Fix: Specification: in that band, when the designation is `small_creditor` and the payment does not meet the schedule maximum, the outcome is `review_required` (add it to the outcomes of the requirement). Then `rules.py`, catalog, the test at line 239.

### ATR-F17 `ATR-QM-PACE` gives `not_satisfied` for the designation `other`, which includes paragraph (e)(4)
- Severity / dimension / confidence: S3 / B / question (for counsel).
- Regulation: 12 CFR 1026.43(i)(2), `12-cfr-1026-43.xml`: "Notwithstanding paragraphs (e)(2), (e)(5), (e)(7), or (f) of this section, a PACE transaction is not a qualified mortgage as defined in this section." The list has no (e)(4) and no (e)(6).
- Repository: `specs/regimes/atr.md:696-699`; `compliance_mcp/atr/rules.py:633`.
- What is wrong: The rule gives `not_satisfied` for a PACE transaction with each designation other than `none`. The designation `other` covers (e)(4) and (e)(7). The text may not reach an (e)(4) loan. The reading is not recorded.
- Evidence: probe P8. `make(pace_transaction=True, qm_designation="other")`: `ATR-QM-PACE = not_satisfied`.
- Fix: Specification: record the reading in the issue file, or give `review_required` for `other`. This institution does not make PACE transactions (from knowledge), so a line in the issue file is enough.

### ATR-F18 Test gaps
- Severity / dimension / confidence: S4 / E / confirmed (read of the test file; `trace_spec.py` proves each outcome once).
- Repository: `tests/test_atr_evaluator.py`.
- What is missing (each probe gave the answer that the text supports, so these are gaps and not defects):
  - `ATR-DETERMINATION`: a determination on the consummation date (probe P13: `satisfied`).
  - `ATR-APPLIES-REFINANCE`: the application exactly two months after the recast (P22a: `review_required`); exactly one late payment in 12 months (P22b: `review_required`); two late payments; an introductory fixed period of 11 and 12 months; a new term of 480 and 481 months; a fixed period of 59 and 60 months; an old loan consummated on 2014-01-10.
  - `ATR-CONSIDER-DTI`: both sides of the tolerance (P20).
  - `ATR-PREPAY-LIMITS`: 2 percent in year 2 against 2.01; a period of 12 months with no value for the years 2 and 3.
  - `ATR-QM-PRICE`: a subordinate lien below the lower tier; a manufactured home at the high tier amount; the tier amounts themselves (loan equal to the tier amount).
  - `ATR-PREPAY-PERMITTED`: `higher_priced_mortgage_loan: true`; the designation `none`; each of the five income and debt results.
  - `ATR-VERIFY-DEBTS`: alimony and child support items.
  - The compliance result `Non-Compliant` with the classification `Unable To Determine` (P19 shows it; no test asserts it).
- Fix: add the cases to the existing test methods.

### ATR-F19 Notes
- Severity / dimension / confidence: S4 / A, C and D / confirmed where a probe is named.
- `record_type` is a free string in `input.schema.json:128,153,163`. The code tests five words (`rules.py:440-446`). A filed tax return recorded as `tax_return` (the sample loan uses this word) and prepared by the consumer gives `not_satisfied` (probe Q4), where (b)(13)(ii) counts it. Make `record_type` an enum, or document the words in the specification.
- The schema carries one simultaneous loan (`input.schema.json:87`). Paragraph (c)(2)(iv) says "any simultaneous loan".
- (b)(4), second sentence: for a general qualified mortgage with a rate that can change in the first five years, the annual percentage rate for the higher-priced test uses the maximum rate. `_higher_priced` (`rules.py:253-266`) reads `apr` only (probe Q6). It has no effect today: the function is used only for a balloon loan, which is not a general qualified mortgage, and the evaluator gives no safe harbor. It becomes a defect if the safe harbor is added.
- `higher_priced_mortgage_loan` is a fact of the case and is not compared with `apr` and `apor` (probe Q7: spread 1.6 on a first lien, fact `false`, `ATR-PREPAY-PERMITTED = satisfied`). The limits of 1026.35(a) are not pinned here; the `hpml` regime or the `auditor` regime is the place for the comparison.
- The designation `other` joins (e)(4) and (e)(7). Paragraph (g)(1)(ii)(B) does not list (e)(7), and a seasoned loan cannot be a qualified mortgage at origination ("Seasoning period means a period of 36 months"). See the review of "Other qualified mortgage types".
- "Out of scope" (`specs/regimes/atr.md:51`) covers definitions in sections that the pack does not pin. The definitions of (b)(3), (b)(7) and (b)(12), which are pinned, are also facts of the case. Add them to the line.
- The fetched commentary to (e)(2)(v)(A) says that a creditor "must maintain written policies and procedures" and "retain documentation" of how it took the factors into account. This is a duty of the institution and not of one loan file. No change.
- The brief gives the `trace_spec.py` command without `PYTHONPATH=tests`; it fails without it (see "Checks run").

## Known issues review

- Definitions in sections that are not pinned | class 1 | It stays open; the two commentary comments with the annual amounts are the exception and are in F05.
- Safe harbor and presumption of compliance | class 3 | Paragraph (e)(1)(i)(A) says that a creditor of a qualified mortgage of (e)(2) that is not a higher-priced covered transaction "complies with the repayment ability requirements of paragraph (c)", and (c)(2) begins "Except as provided otherwise in paragraphs (d), (e), and (f)"; probe Q2 (`good_case()` with `credit_history_considered: false`) gives `Non-Compliant` with status `Determined` while each `ATR-QM-*` result is `satisfied`, and probe Q3 does the same for a simultaneous loan payment; the smallest fix is that a `not_satisfied` result of a rule that only paragraph (c) requires (`ATR-DETERMINATION`, `ATR-CONSIDER-EMPLOYMENT`, `ATR-PAYMENT-CALCULATION`, `ATR-SIMULTANEOUS-LOAN`, `ATR-MORTGAGE-OBLIGATIONS`, `ATR-CONSIDER-CREDIT-HISTORY`, `ATR-VERIFY-EMPLOYMENT`) gives `Potential Issue` and `Review Required`, not `Non-Compliant`, when the designation is `general`, each `ATR-QM-*` result and each of the five income and debt results is `satisfied`, and the loan is not a higher-priced covered transaction.
- General qualified mortgage conditions that no requirement tests separately | class 1 | It stays open, but it must close before the evaluator gives a safe harbor: (e)(2)(v)(A) needs the ratio with the payment of (e)(2)(iv), "at or before consummation".
- Other qualified mortgage types | class 2 (in part) | The pinned text answers two parts: (e)(6)(ii) applies "only to covered transactions for which the application was received before April 1, 2016", and (e)(7) needs a seasoning period of 36 months after the first payment and is not in the list of (g)(1)(ii)(B), so neither can support a designation or a prepayment penalty at origination now; split `other` into `agency` and `seasoned`, give `not_satisfied` in `ATR-PREPAY-PERMITTED` for `seasoned`; (e)(4), (e)(5) and (f) stay open.
- Points and fees cure | class 2 | The text answers it: (e)(3)(iii) is for "covered transactions consummated on or before January 10, 2021", so it cannot apply to a file at origination now; move it to "Out of scope".
- Nonprofit creditor exemption | class 1 | The institution says whether it can ever be such a creditor; `applies` is the safe result.
- Other exemptions of 12 CFR 1026.3 | class 1 | It stays open; the pinned (b)(1)(i)(A) shows that only a dwelling that is personal property and not the principal dwelling can be exempt, above a threshold that is not pinned.
- Refinancing of a non-standard mortgage | class 3 | Paragraph (d)(3) says "A creditor is not required to comply with the requirements of paragraph (c)" when the conditions are met, but probe P22c (the refinance claim of the test with `credit_history_considered: false`) gives `ATR-APPLIES-REFINANCE = review_required` and the result `Non-Compliant` with status `Determined`; while the exemption waits for a reviewer, a failed paragraph (c) rule must give `Potential Issue` and `Review Required`. The question of "materially lower" is answerable when the commentary is pinned: fetched comment 43(d)(2)(ii)-1 says "In all cases, a payment reduction of 10 percent or more meets the 'materially lower' standard."
- ATR-CONSIDER-DTI limits | class 1 | It stays open; fetched comment 43(c)(7)-1 confirms that the regulation sets no ratio.
- Prepayment penalty offers through a broker or an originator | class 3 (for paragraph (g)(1)(i)), class 1 (for (g)(4) and (g)(5)) | `ATR-PREPAY-PERMITTED` gives `satisfied` and the file can be `Compliant` (probe P16) though the condition "The prepayment penalty is otherwise permitted by law" is never tested; add the fact `prepayment_penalty.permitted_by_other_law` (false gives `not_satisfied`, not recorded gives `unable_to_determine`) and the authority (g)(1)(i), in line with "A fact that is not recorded is never compliance".
- ATR-PREPAY-PERMITTED for a loan that is exempt from repayment ability | class 2 | The pinned text supports the rule as written: (a)(3) takes these loans out "For purposes of paragraphs (c) through (f)" only, so (g) applies, and (g)(1)(ii)(B) needs a qualified mortgage "under paragraph (e)(2), (e)(4), (e)(5), (e)(6), or (f)", paragraphs that do not reach these loans; record this chain in the specification and keep it on the list for counsel.
- Evasion with open-end credit | class 1 | A reviewer judges intent; it stays open.
- PACE escrow and PACE company duties | class 1 | The institution says whether it makes PACE transactions; if not, move it to "Out of scope".
- Record retention | class 1 | It is a duty after origination in a section that is not pinned (12 CFR 1026.25(c)(3), from knowledge, not verified against text).

## Narrative facts

1. Rule messages (`rules.py`), 25 rules:
   - 12 rules have one fixed sentence for each outcome: `ATR-APPLIES-PURPOSE`, `ATR-APPLIES-SCOPE`, `ATR-APPLIES-REPAYMENT`, `ATR-DETERMINATION`, `ATR-CONSIDER-INCOME`, `ATR-CONSIDER-EMPLOYMENT`, `ATR-MORTGAGE-OBLIGATIONS`, `ATR-CONSIDER-DEBTS`, `ATR-CONSIDER-CREDIT-HISTORY`, `ATR-VERIFY-INCOME`, `ATR-VERIFY-EMPLOYMENT`, `ATR-VERIFY-DEBTS`.
   - 13 rules have a second or third fixed sentence that the outcome branch selects (the gate sentences "The file does not call the loan a qualified mortgage", "The loan has no prepayment penalty", and so on).
   - 0 rules put a recorded value into the message. 3 rules attach values as fields (`ATR-CONSIDER-DTI`: `value`, `computed`; `ATR-QM-POINTS-FEES` and `ATR-QM-PRICE`: `value`, `threshold`, `operator`).
   - For the outcome `not_satisfied` (21 rules can give it): 18 rules use the same sentence as for `satisfied` in each case. 3 rules have one sentence for one way to fail (`ATR-PAYMENT-CALCULATION`: no payment considered; `ATR-CONSIDER-DTI`: no measure; `ATR-PREPAY-ALTERNATIVE`: no offer). No rule with more than one condition says which condition failed (`ATR-PREPAY-ALTERNATIVE` has 10 conditions, `ATR-PREPAY-PERMITTED` has 5 ways to fail, `ATR-APPLIES-REFINANCE` says "A recorded fact fails a condition").
   - In the fixture `fails` (probe2 output), 20 of the 21 failed duties show the sentence that restates the rule.
2. Longest `cite` lists in the catalog: `ATR-APPLIES-REFINANCE` (14 cites), `ATR-APPLIES-REPAYMENT` (9), `ATR-PAYMENT-CALCULATION` (9, with (c)(5)(ii)(A) twice). Next: `ATR-QM-POINTS-FEES` and `ATR-QM-PRICE` (7 each).
3. Catalog `requirement` sentences that explain the regulation at length: none. Each is one sentence of 15 words or fewer.

## Proposed plan steps

Specification first.

1. Owner decisions before the plan starts. Findings: F05 (pin the commentary amounts, or keep demonstration values), F04 (the agreement test becomes a policy requirement), the three class 3 issues (safe harbor result, refinancing result, the fact for (g)(1)(i)), F07 (add the verification requirements now, or defer with an issue entry). Files: `specs/regimes/issues/atr.md`. Check: `python3 scripts/check_context.py`.
2. Pin the commentary extract with the annual amounts. Findings: F05. Files: `compliance_mcp/atr/pack/sources/` (new file), `pack/manifest.yaml`, `builders/sources.yaml`. Check: `.venv/bin/python scripts/check_regime_spec.py atr`.
3. Specification revision 5, debts and totals. Findings: F01, F02. Files: `specs/regimes/atr.md` (`ATR-CONSIDER-DEBTS`, `ATR-CONSIDER-DTI`, new authorities (c)(7)(i)(A) and (B)), `pack/authorities.yaml` (export). Check: `check_regime_spec.py --export atr`, then `check_regime_spec.py atr`.
4. Specification, third-party records and the other verifications. Findings: F03, F07. Files: `specs/regimes/atr.md` (three `ATR-VERIFY-*` requirements, new verification requirements or an issue entry and an "Out of scope" line), `specs/regimes/issues/atr.md`. Check: `check_regime_spec.py atr`.
5. Specification, DTI agreement and pack values. Findings: F04, F05, F06. Files: `specs/regimes/atr.md` ("Pack values", `ATR-CONSIDER-DTI`, new `ATR-DTI-AGREEMENT` with the mark S, authorities of `ATR-QM-POINTS-FEES` and `ATR-QM-PRICE`). Check: `check_regime_spec.py atr`.
6. Specification, applicability and results. Findings: F08, F09, F10, F12, F16, F17, and the class 3 issues "Safe harbor and presumption of compliance" and "Refinancing of a non-standard mortgage". Files: `specs/regimes/atr.md` ("How the requirements work together", `ATR-APPLIES-REPAYMENT`, `ATR-PAYMENT-CALCULATION`, `ATR-PREPAY-PERMITTED` with the authorities (g)(1)(i) and (g)(6)), `specs/regimes/issues/atr.md` (status changes, the class 2 answers). Check: `check_regime_spec.py atr`.
7. Specification, citations. Findings: F13, F15. Files: `specs/regimes/atr.md` (cites of `ATR-PAYMENT-CALCULATION`, `ATR-QM-UNDERWRITING`, `ATR-PREPAY-ALTERNATIVE`; the definition of the dwelling value fact), `pack/authorities.yaml` (export). Check: `check_regime_spec.py --current atr`.

Then evaluator and tests.

8. Pack values. Findings: F05, F06. Files: `pack/thresholds.yaml` (2026 amounts; 2024 and 2025 records; tolerances outside the dated records), `pack/manifest.yaml` (hash). Check: `tests.test_atr_evaluator.QualifiedMortgageTests.test_points_and_fees_tiers` and `test_price` with the new expected values, and a new `test_dti_does_not_depend_on_the_pack_year`.
9. Debt rules. Findings: F01, F02. Files: `compliance_mcp/atr/rules.py` (`_debts_considered`, `_dti`), `pack/input.schema.json`, `tests/test_atr_evaluator.py`, `tests/fixtures/regimes/atr.json`, `sample_loan.json`. Check: new tests `test_credit_report_debt_left_out_of_the_total_fails` and `test_total_less_than_its_parts_fails`.
10. Third-party records. Findings: F03, F07, F19 (`record_type` enum). Files: `rules.py` (`_third_party`, new verification rules), `pack/input.schema.json`, `tests/test_atr_evaluator.py`, fixture, sample loan. Check: new `test_reviewed_record_is_a_third_party_record`; `PYTHONPATH=tests .venv/bin/python scripts/trace_spec.py atr`.
11. DTI agreement rule. Findings: F04. Files: `rules.py`, `tests/test_atr_evaluator.py` (boundary tests, the count at line 115). Check: `tests.test_atr_evaluator.AbilityTests.test_dti`.
12. Applicability and result mapping. Findings: F08, F09, F10, F11, F16, and the three class 3 issues. Files: `rules.py` (`_evaluate_rules`, `_compliance_result`, `_repayment`, `_payment`, `_prepay_permitted`), `pack/input.schema.json`, `tests/test_atr_evaluator.py`. Check: new tests `test_exempt_loan_does_not_run_the_refinance_rule`, `test_general_qm_with_a_paragraph_c_finding_is_a_potential_issue`, `test_claimed_refinance_with_a_paragraph_c_finding_is_review_required`, `test_penalty_needs_the_other_law_fact`.
13. Sample loan and cross-regime tests. Findings: F06. Files: `tests/test_agent_runner.py:386`, `tests/test_auditor_evaluator.py:252`. Check: `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_agent_runner tests.test_auditor_evaluator`.
14. Boundary tests. Findings: F18. Files: `tests/test_atr_evaluator.py`. Check: `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_atr_evaluator`.

Then catalog.

15. Messages and catalog wording. Findings: F13 (message cite), F14, and catalog entries for each new rule and fact of the steps 9 to 12. Files: `compliance_mcp/atr/rules.py` (messages only), `compliance_common/templates/catalog/atr.yaml`, `compliance_mcp/atr/regime.yaml` (`scope_note`). Check: `PYTHONPATH=tests .venv/bin/python scripts/trace_spec.py atr`.

Then prompt.

16. Prompt body. Findings: F14 (limits), the class 3 issues. Files: `prompts/atr.md` (the body between "## Purpose" and "## Output Contract": add that a paragraph (c) finding on a loan that the file calls a qualified mortgage is a question for a reviewer, and that the evaluator does not decide whether other law permits a penalty), through `python3 -m builders.build body --domain atr --file <body file>`. Check: `python3 -m builders.build verify-prompts`.
