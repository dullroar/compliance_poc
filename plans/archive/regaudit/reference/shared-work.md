---
gist: "Read me when: you do a closing step of plan regaudit (z01-join, z02-source-registry, z03-spec-revision, z06-documents) and need the shared work that the audit and the plan author found before the run."
---

# Shared work for the closing steps

A regime plan changes only the files of its regime. The audits and the authors of the plan inputs found work in shared files. This file holds it, by closing step. A line number is of the commit from which the plan started; search for the text if it moved.

The "Record" and "Resume notes" of the regime steps hold what the workers found during the run. Read both.

## Step `z01-join`: the shared loan files

`sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json` need the facts that the changed evaluators read. The plan input of a regime (`regimes/<key>.yaml`) and its step files name the exact fields. Known before the run:

| Regime | What the shared loans need |
| --- | --- |
| `atr` | the monthly payment fact; the verification records; the new name of the field for a dwelling value that is counted as an asset. The consummation date 2024-05-01 is now tested against the amounts of 2024: check each ATR-QM result |
| `brr` | the form and the recipients of the rate review notice; the stock or participation certificates that the borrower holds; the facts of the three new credit review committee rules, if a review is recorded |
| `cev` | the date of value; a second evaluator record (a loan officer and a fee appraiser; the pair `is_officer_or_employee` and `fee_appraiser` both true is no longer valid); the transaction date (the date of the credit decision). `business_loan` is true for the sample loan, because the farm purchase finances the farming enterprise: the appraisal rule then gives `does_not_apply` and the result stays Compliant. Check `lien_statutorily_required: false` on the primary security against the statutory first lien of a long-term real estate loan |
| `ecoa` | the facts of the notice time limit (convention S-2); `incomplete_matters_applicant_can_complete`; the two `status_inquiry` facts of 12 CFR 1002.9(e); `incompleteness_notice.applicant_responded` |
| `elig` | the fact that gives the basis of the part-time farmer decision (ELIG-PM-BASIS). The sample case needs no `other_credit_kinds`: a full-time farmer with no other credit. A case of a preferred part-time farmer needs `other_credit_kinds`; a rural home case reads `borrower_will_occupy_as_principal_residence` |
| `esign` | `recipient_is_individual: true` and `primary_purpose: personal_family_household` replace `recipient_is_consumer` (the schema rejects the old field); `electronic_recipient_count: 1` in each case that reaches the consent rules; the consent facts, so that the sample reaches the consent rules. In the loan in which each regime fails, `retainable: false` now gives `review_required`, not `not_satisfied` |
| `fcra` | a score below the cutoff, so that the risk-based pricing rules are reached; one fact for each item of the score disclosure in place of `score_information_complete`; the fact on terms set after a prescreened offer; the top group of tiers |
| `fzd` | Decided (plan author, 2026-12-11): the one sample loan becomes a designated loan, and no second case is added. The facts are below the table |
| `hmda` | the prepayment penalty term; the reverse mortgage, Regulation Z and assumption facts; the farm dwelling fact; the county facts |
| `hpml` | the open days of the creditor |
| `hvcre` | Decided (plan author, 2026-12-11): no third loan file. The sample loan (closed 2024-05-01) gets `material_change_after_closing: false` and the three agricultural facts, and shows the date rules (expected: Non-HVCRE, Not Applicable). The loan in which each regime fails moves its `hvcre_case` closing date from 2025-06-01 to 2026-01-01 or later, so that it reaches the definition and still fails |
| `mla` | the facts of the covered borrower check. In the loan in which each regime fails (near line 812), `account_access.type: check_or_other` becomes `remotely_created_check_or_payment_order` |
| `respa` | the amounts of the case; the list of the documents for section 8; `affiliated_business.loan_estimate_date` or the date of the good faith estimate; the telephone referral facts; `affiliated_business.payments` (the things of value, each with its kind); the three facts of a change that is not a refinancing; `escrow.established_date`. The steps `disclosure-timing` and `exemption-result` of plan `regaudit-respa` can change the RESPA result of the two loans: a failed exemption condition with no recorded thing of value outside 12 CFR 1024.14(g) is now Potential Issue. Read the "Resume notes" of those steps |
| `trid` | the review date; the natural-person fact. The application window now starts on 2018-10-01; both loans use 2024-03-15, so no date changes |
| `vmi` | the natural-person fact of the applicant; the written application fact; the co-applicant fact; `inquiry_permissions.self_test_disclosure_given` if a case claims a self-test |
| `ybs` | a second borrower; in `ybs_case`: `loan_origination_date` (the closing date), `primary_obligor_ids` (replaces `determination_subject_ids`), `annual_gross_cash_farm_income` (replaces `annual_gross_ag_sales`), and for an entity `closely_held` and `material_ownership_interest`. The input schema has `additionalProperties: false`, so the old fields fail validation after plan `regaudit-ybs` |

`sample_loan_results.json` holds old output. Write it again or remove it.

**The flood facts of the sample loan.** Only the dwelling is in the special flood hazard area; say so where the loan is described. `fzd_case`, with the field names that the steps of plan `regaudit-fzd` define: in a special flood hazard area, zone AE, flood insurance available; an NFIP policy in force with a coverage amount of 250000 and a maximum available coverage of 250000; no personal property as collateral; original principal balance 425000; the borrower notice dated 2024-04-12 with each of the six contents and a retained record of receipt; the institution is the servicer and retains the record; the premium is escrowed and the escrow notice went with the flood notice; no separate notice to the FEMA servicer is recorded, so the sample shows the NFIP reading. Add the flood premium to the escrow facts of `hpml_case` and `respa_case`. In `tests/fixtures/loan_every_regime_fails.json` change the flood zone from X to AE.

**The facts that the auditor compares.** Plan `regaudit-auditor` (stage 2) adds ten rules that compare a fact of two regimes. Set the shared facts of `sample_loan.json` so that the sample gives no new audit finding, and read the "Record" of its step `shared-fact-rules`, which names each difference that it found:

- `elig_case.transaction_date` and `cev_case.transaction_date` are the date of the credit decision (2024-04-10 in the sample), not the closing date. `AUD-DATES` now compares them.
- The bona fide farmer fact of `hvcre` is true, as the land and production facts of `elig` are. One primary obligor of `ybs` has the producer fact true.
- `hmda_case.subject_to_reg_z` is true and `mla_case.regulation_z_exempt_or_not_subject` is false.
- The open days of the creditor in `hpml` equal the value of `trid`.
- `respa_case.escrow.account_established` is true: the flood premium is escrowed, and `hpml` records an escrow.
- The lender kind of `brr`, `elig`, `llim`, `terr` and `cev` agree, and the natural-person facts of `atr`, `mla` and `trid` agree.
- If a disclosure of `trid` in a shared loan becomes `electronic`, the `esign` case needs `electronic_record_used` true and a consent on or before that date.

Check `tests/fixtures/loan_every_regime_fails.json` against the ten rules too; the plan author did not.

## Step `z01-join`: the shared tests and the shared code

- `tests/test_agent_runner.py` (near lines 259 and 383 to 386): expected texts of the old forms. The expected classifications change too: `vmi` gets "Prohibited Information Request" and "Policy Exception"; `hvcre` gets Non-HVCRE with Not Applicable for the sample loan.
- `tests/test_loan_officer_sheet.py` (near line 210) and `tests/test_examiner_finding.py`: the old line formats. Each of the two, and `tests/test_agent_runner.py` (near line 378), can hold the old YBS rule IDs and fields (`YBS-PERSON-SMALL-SALES` is now `YBS-PERSON-SMALL-INCOME`).
- `tests/test_response_catalog.py` (lines 26 and 27): the list `NEVER_EMITTED` names `HMDA-LAR-FIELDS`. Check it against the new HMDA rules.
- `tests/test_code_wording_citations.py`: each citation of a new message must be an authority of its record.
- `tests/test_agent_runner.py` (near line 386): the expected ATR result of the sample loan changes to the true result with the amounts of 2024.
- `tests/test_auditor_evaluator.py` (near line 252): a workaround for the amounts of 2024, which the pack lacked. The plan of `atr` now adds those amounts, so remove the workaround. Read the "Record" of the plans of `atr` and of the auditor first.
- `compliance_common/templates/examiner.py` (near line 23): a fixed sentence that the tight form does not use. The opening steps remove it for the marker value 2; remove what remains when each regime has the value 2.
- The join of repeated citations in one line: when two authorities of a finding have the same citation, the line names it one time.

## Step `z02-source-registry`

- `builders/sources.yaml`: one entry for each source that a regime plan added to a manifest. `plans/archive/regaudit/records/fetched-sources.yaml` lists them. Supplement I to 12 CFR part 1026 is in three packs (`atr`, `hpml`, `trid`), about 2.8 MB each.
- A caution for each step that reads Supplement I to part 1026: the eCFR text of 2026-12-08 prints a wrong amount for one 2025 line of comment 43(e)(3)(ii)-1. The rule of 2026-12-10 (91 FR 80837) corrects it. The plan of `atr` quotes the amounts from that rule, not from the supplement.
- The entry of `elig` gets 12 CFR 619.9020 and 614.4050. The three Federal Register documents and 12 U.S.C. 2019 of `elig` stay pack sources only; they are large.
- The entry of `ybs` needs the key `agent_track`. The agent name of `ybs` changes only from "Eligibility" to "Classification"; "FCA" stays, because the definitions now follow FCA Bookletter BL-040.
- Sources of the type `institution_policy` that are a fetched page (`ybs`: the FCA questions and answers page; `hvcre`: the FCA questions and answers page on HVCRE exposures): check that `load_pack` and the test `test_rule_pack_sources_and_contracts_validate` accept an HTML source of that type. If they do not, change the loader, not the type.
- A fetched page of an agency or of the Federal Register can hold the contact block of the agency (the name and the office telephone of a public official). The plan author decided (2026-12-11) that this is public record and not personal data of the kind that `AGENTS.md` keeps out; the checks `security.personal-data` and `secret_guard.py` pass on such a page. The owner can reverse this for one source with `fetch_sources.py waive`.

## Step `z03-spec-revision`

- `specs/regimes/README.md`: the counts of the requirements and the titles; the suite conventions S-1 and S-2; the suite conventions S-3 and S-4 (owner decisions, items 23 and 24).
- `docs/regimes.md`: the trace command needs `PYTHONPATH=tests`. Each audit agent found this the hard way.
- `specs/vmi.md`: the names of the classifications differ from the regime specification (three names after the plan of `vmi`).
- Each document outside a regime that names a start date that a regime plan changed: `cev` 1995-01-04 (was 2010-06-24), `fcra` 2011-12-30 (was 2026-01-01), `trid` 2018-10-01 (was 2015-10-03).
- `docs/suite.md` and `docs/traceability.md`: `brr` goes from 25 to 28 requirements. The auditor gets ten requirements for the comparisons of two regimes, and those of its step `coverage-facts`. Count each from its specification.
- The audit input grows, because more case facts pass through the adapter. Step `z07-verify` checks the request of the auditor role against the bound of 100 000 bytes.

## For the auditor and for the documents: readings that two regimes share

- `ecoa` and `vmi` build one reading of 12 CFR 1002.5(d)(1). For individual unsecured credit, a marital status inquiry is `not_satisfied` only when the case records that the applicant does not reside in a community property state and does not rely on property in one. Each permitted inquiry uses only the terms married, unmarried and separated. It is the more restrictive reading; the examination procedures of the agencies test the three terms only for other credit.
- `ecoa` keeps `applies` for an application that is closed as incomplete. That alone does not make a notice duty of `fcra`, which needs an action that is based on a consumer report.
- `ybs` and `elig` share one meaning of a producer: a bona fide farmer or rancher of 12 CFR 613.3000(a)(1) (owns agricultural land or produces agricultural products) or a producer or harvester of aquatic products of (a)(4). Both packs pin 12 CFR 613.3000. The link is the reading of the FCA (questions 5 and 9 of its questions and answers page), because 613.3000(a) says "For purposes of this subpart". So the `ybs` fact `is_agricultural_producer` is true when ELIG-FARMER or ELIG-AQUATIC is satisfied; a person who owns agricultural land and does not produce is a farmer in `elig` and a producer in `ybs`. The auditor rule `AUD-FARMER-YBS` compares the two for an individual borrower. The `hvcre` bona fide farmer fact is narrower than both: it adds the land and the agricultural or aquatic need. The `elig` facts `full_time_farmer`, `preferred_part_time_farmer` and `business_essentially_other_than_farming` set the scope of financing (12 CFR 613.3005); they do not say who is a farmer, and the auditor does not compare them with the facts of `ybs` or `hvcre`.
- `respa` and `trid` use one business day for the counseling list and the estimates: the general business day of 12 CFR 1026.2(a)(6) and 12 CFR 1024.2. One recorded third business day serves both.
- `respa` has a result mapping of its own next to S-1 and S-3: a failed condition of the affiliated business exemption, with no recorded thing of value outside 12 CFR 1024.14(g), is Potential Issue with the status Review Required. The auditor must not read that result as a recorded referral fee.
- Three packs pin Supplement I to 12 CFR part 1026, and two pin Supplement I to part 1002.

## Step `z06-documents`

- `docs/suite.md`: line 24 (the regime `elig`); the IDs of the loan origination specification in the line of `brr`; the title of `trid`.
- `README.md` (near lines 166 to 168): the text on the receipt presumption of the integrated disclosures.
- `docs/audit-2026-12.md` (new): the method, the result for each regime, the limits. Name what the audit did not verify: the eCFR service refused some requests, so some reports did not confirm that a pin is current; a finding on text outside the pinned files came from the knowledge of the model until the operator pinned the text.
- The checks across regimes: the ten that plan `regaudit-auditor` builds and the six that it does not build, each with its reason (owner decisions, item 29; question 14 of the plan).
- The withdrawal of an approved application in the regime `ecoa` (probe P8 of the audit report) was a known wrong answer. Plan `regaudit-ecoa` now fixes it with 12 CFR 1002.9(e) and two new facts. Say in the audit document that the fix depends on the reading that counsel must confirm: the 30 days count from the receipt of the application.
