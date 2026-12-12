---
gist: "Read me when: you work on a finding of the regulation audit of the regime `fzd` (2026-12-11), or you review what the audit found."
---

> Audit record of 2026-12-11, model Claude Fable 5.2 at high effort, read-only. It is the reading of a model, not a legal review. `<audit work folder>` is the work folder of the auditor: the probe scripts and the fetched regulation text are not kept in the repository. Each probe input and output that a finding needs is in the finding. The brief of the audit is [audit-brief.md](../audit-brief.md).

# Audit: fzd (Flood zone determination and flood insurance, 12 CFR part 614, subpart S), specification revision 2
Auditor: Claude Fable 5.2, effort high, 2026-12-11. Method: brief of 2026-12-11.

## Verdict

NEEDS WORK. 20 findings: 5 S1, 3 S2, 8 S3, 4 S4. Four deferred issues are in class 3, and one of them is an S1-level wrong answer. The three that matter most: (1) the exemptions of 12 CFR 614.4932 are not pinned and not in the specification, so a loan of 5,000 USD or less with a term of one year or less gets `FZD-INSURANCE not_satisfied` and Non-Compliant where the regulation exempts it (FZD-F01); (2) a gap or defect in the record of the determination form (not retained, no date) stops the insurance, escrow and force placement tests, so a designated loan with no flood insurance gets "Unable To Determine" and no FZD-INSURANCE result (FZD-F02); (3) the evaluator requires the full amount two times when personal property also secures the loan, and it requires the "where applicable" statement of 614.4955(b)(3) when insurance is not available, and both give Non-Compliant where the text permits (FZD-F03, deferred issue "FZD-NOTICE element (b)(3)").

## Checks run

- `.venv/bin/python scripts/check_regime_spec.py fzd`: `ok fzd: 7 requirements`, exit 0.
- `.venv/bin/python scripts/trace_spec.py fzd` (as the brief gives it): FAIL, exit 1. The test module cannot import `evaluator_contract`. This is a fault of the command, not of the regime.
- `PYTHONPATH=tests .venv/bin/python scripts/trace_spec.py fzd`: `ok fzd: 7 requirements traced (stage code)`, exit 0.
- `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_fzd_evaluator`: 26 tests, OK.
- Probes: `<audit work folder>/probe/fzd/probe.py` (cases P1 to P18) and `<audit work folder>/probe/fzd/probe2.py` (examiner paragraphs and the loan-officer sheet). Each probe case is the base `case()` of `tests/test_fzd_evaluator.py:10` with the changes that the finding names.
- Fetch from ecfr.gov, date 2026-10-07 (title 12 `up_to_date_as_of` 2026-12-09): sections 614.4920, 614.4932, 614.4950, 614.4960, the first part of appendix A, and the version list of subpart S. Files are in `<audit work folder>/probe/fzd/fetched/`. The first try got HTTP 503. One retry worked.
- Currency: the version list gives the latest amendment of subpart S as 2019-12-02 and the latest issue as 2023-03-29. The six pins of 2026-10-07 are current. The regime has no number that changes each year. The 45 days, 2016-01-01, 1 billion USD and 5,000 USD are fixed in the text. The NFIP maximum limits are supplied facts, not pack values.
- Read-only: this audit changed no file of the repository.

## Coverage table

| Paragraph | Held by |
| --- | --- |
| 614.4920(b) scope: 614.4940 and 614.4950 apply regardless of location (fetched, not pinned) | Code agrees (`rules.py:318` runs before the SFHA test). Not pinned: FZD-F08 |
| 614.4925 Building, Designated loan, Mobile home | FZD-APPLICABILITY (supplied facts, Scope) |
| 614.4925 Mutual aid society, Private flood insurance, SFIP | Supplied fact `insurance.type` (Scope). No quote; acceptable |
| 614.4925 Residential improved real estate | FZD-ESCROW, fact `collateral.residential`. Wording: FZD-F13 |
| 614.4925 Servicer | FZD-NOTICE. Own-servicer case: FZD-F19 (question) |
| 614.4925 Table funding; 614.4930(b) | Scope, sentence 2 |
| 614.4930(a) sentence 1 (cover of building, mobile home, personal property, for the term) | FZD-INSURANCE; issues "FZD-INSURANCE term of the loan", "FZD-INSURANCE personal property" |
| 614.4930(a) sentence 2 (amount) | FZD-INSURANCE. Wrong test for personal property: FZD-F03 |
| 614.4930(c)(1) mandatory acceptance | FZD-INSURANCE; issue "FZD-INSURANCE mandatory acceptance of private insurance" |
| 614.4930(c)(2) compliance aid | GAP (FZD-F08) |
| 614.4930(c)(3)(i) to (iv) discretionary acceptance | FZD-INSURANCE. Reading of an absent written conclusion: FZD-F09 |
| 614.4930(c)(4)(i) to (iv) mutual aid | FZD-INSURANCE. Same: FZD-F09 |
| 614.4932(a), (b), (c) exemptions (fetched, not pinned) | GAP (FZD-F01) |
| 614.4935(a)(1) escrow duty | FZD-ESCROW. "payable with the same frequency": GAP (FZD-F08) |
| 614.4935(a)(2)(i) to (vi) exceptions | FZD-ESCROW. Unknown exception facts: FZD-F05 |
| 614.4935(a)(3) duration of exception | Out of scope |
| 614.4935(a)(4) escrow account | Out of scope |
| 614.4935(b) escrow notice | FZD-ESCROW-NOTICE; issue "FZD-ESCROW-NOTICE" |
| 614.4935(c)(1), (c)(2) small lender | FZD-ESCROW, FZD-ESCROW-NOTICE; issue "FZD-ESCROW small lender exception" |
| 614.4935(d) option to escrow | Out of scope |
| 614.4940(a) use of form | FZD-DETERMINATION; issue "FZD-DETERMINATION date of the form" |
| 614.4940(b) retention | FZD-DETERMINATION. Gate on later rules: FZD-F02 |
| 614.4945(a) notice and purchase | FZD-FORCE-PLACEMENT; issue "FZD-FORCE-PLACEMENT is a servicing duty" |
| 614.4945(b) termination and refund | Out of scope |
| 614.4950 determination fees (fetched, not pinned) | GAP, no out-of-scope line (FZD-F08) |
| 614.4955(a) notice to borrower and servicer | FZD-NOTICE |
| 614.4955(b)(1), (2), (4), (6) | FZD-NOTICE |
| 614.4955(b)(3) "where applicable" | FZD-NOTICE; issue "FZD-NOTICE element (b)(3)" (class 3) |
| 614.4955(b)(5) two statements | FZD-NOTICE holds the first statement only: FZD-F13 |
| 614.4955(c) timing, borrower | FZD-NOTICE; issue "FZD-NOTICE reasonable time" (class 3) |
| 614.4955(c) timing, servicer | FZD-NOTICE; issue "FZD-NOTICE time of the servicer notice" |
| 614.4955(d) record of receipt | FZD-NOTICE. With the alternate method: FZD-F04 |
| 614.4955(e) seller or lessor assurance | FZD-NOTICE. FZD-F04 |
| 614.4955(f) sample form | Out of scope (wording of forms). Safe harbor has no fact: FZD-F19 |
| 614.4960(a) notice of the identity of the servicer to FEMA (fetched, not pinned) | GAP (FZD-F06) |
| 614.4960(b) change of servicer | Not at origination. Needs an out-of-scope line (FZD-F06) |
| Appendix A, appendix B | Out of scope |

## Findings

### FZD-F01 The exemptions of 614.4932 are not pinned and not in the specification
- Severity / dimension / confidence: S1 / A and B / confirmed (probe, and text fetched from ecfr.gov for 2026-10-07; the text is not pinned).
- Regulation: 12 CFR 614.4932, file `fetched/614.4932.xml` (sha256 7fc5c73d...): "The flood insurance requirement prescribed by § 614.4930 does not apply with respect to: (a) Any State-owned property covered under a policy of self-insurance satisfactory to the Administrator of FEMA ...; (b) Property securing any loan with an original principal balance of $5,000 or less and a repayment term of one year or less; or (c) Any structure that is a part of any residential property but is detached from the primary residential structure of such property and does not serve as a residence." Paragraph (c)(1) says that such a structure is "not used primarily for agricultural, commercial, industrial, or other business purposes".
- Repository: `specs/regimes/fzd.md:19` (list of pinned sources), `specs/regimes/fzd.md:21-25` (Out of scope has no line), `specs/regimes/fzd.md:72-78` (FZD-INSURANCE has no `does_not_apply`), `compliance_mcp/fzd/rules.py:108-110`, `compliance_mcp/fzd/pack/manifest.yaml:152`. The issue file has no entry.
- What is wrong: the specification says that it decides "the amount and kind of insurance". It has no exemption. The evaluator gives `not_satisfied` and Non-Compliant for a loan that 614.4932(b) exempts. Paragraph (c) matters to an ACA in the other direction: a detached farm building is not exempt, because (c)(1) excludes agricultural use.
- Evidence: probe P1. Input: base case with `loan_balance=4000`, `term_months=12`, `insurance={"type": "none"}`. Output: `FZD-INSURANCE not_satisfied "No flood insurance is in force on a designated loan (614.4930(a))."`, result Non-Compliant.
- Fix: pin 614.4932 (`pack/sources/`, `manifest.yaml`, `builders/sources.yaml`). Specification: add the outcome `does_not_apply` to FZD-INSURANCE with authorities 614.4932(a) and (b); say that the notice (614.4955) and the determination form (614.4940) stay due; say that escrow and force placement do not apply when no insurance is required ("any flood insurance required under § 614.4930"); put 614.4932(c) in Out of scope with the limit of one structure, and say that the reviewer must apply (c) by hand. Schema: `original_principal_balance`, `collateral.state_owned_self_insured`. Code: `rules.py` `_insurance`, `_escrow`, `_monitoring`. Catalog: `fzd.yaml` FZD-INSURANCE and two field entries. Tests: exempt at 5,000 and 12 months; not exempt at 5,000.01 or 13 months.

### FZD-F02 A gap or defect in the determination record hides a recorded insurance failure
- Severity / dimension / confidence: S1 / C (a recorded failure against a missing fact) and B / confirmed (probe). The cause is in the specification first.
- Regulation: 12 CFR 614.4930(a), `12-cfr-614-4930.xml`: "A System institution shall not make, increase, extend, or renew any designated loan unless the building or mobile home and any personal property securing the loan is covered by flood insurance". 614.4925: "Designated loan means a loan secured by a building or mobile home that is located or to be located in a special flood hazard area in which flood insurance is available". Neither text makes the insurance duty depend on the retention or the date of the form (614.4940(b)).
- Repository: `specs/regimes/fzd.md:31` ("`review_required` means that the SFHA status cannot be used because the standard determination is deficient"), `compliance_mcp/fzd/rules.py:327-336` (return before `_insurance`), `rules.py:63-70` (the form is "defective" for `retained: false` or a late date, and "unknown" for a missing `retained` or `date`).
- What is wrong: the form facts `retained` and `date` say nothing about the SFHA status. When one of them is false or absent, the evaluator does not run FZD-INSURANCE, FZD-ESCROW, FZD-ESCROW-NOTICE or FZD-FORCE-PLACEMENT, although `sfha.in_sfha` and `sfha.flood_insurance_available` are recorded as true. With a missing form fact the result is "Unable To Determine" for a loan whose record shows no insurance.
- Evidence: probe P2b. Input: `determination={"completed": true, "standard_form_used": true, "date": "2024-03-20"}` (no `retained`), `insurance={"type": "none"}`. Output: classification and result "Unable To Determine"; rules FZD-DETERMINATION `unable_to_determine`, FZD-APPLICABILITY `unable_to_determine`, FZD-NOTICE `satisfied`; no FZD-INSURANCE result. Probe P2c (no `date`, `escrowed: false`): the same. Probe P2a (`retained: false`): result Non-Compliant, but only from FZD-DETERMINATION; no FZD-INSURANCE result.
- Fix: specification, FZD-APPLICABILITY: `review_required` and `unable_to_determine` from the form only when `completed` or `standard_form_used` is false or not recorded. A form that is not retained or has a late or missing date fails FZD-DETERMINATION only, and the other rules run on the recorded SFHA facts. Code: `rules.py:60-79` return a second value "status usable", `rules.py:327-336`. Tests: three new cases (P2a, P2b, P2c) that expect FZD-INSURANCE `not_satisfied` and Non-Compliant.

### FZD-F03 The amount is tested two times when personal property also secures the loan
- Severity / dimension / confidence: S1 / B / likely (the text has one amount and one balance; the interagency flood questions and answers, from knowledge and not pinned, let the lender divide one required amount between the building and the contents).
- Regulation: 12 CFR 614.4930(a), `12-cfr-614-4930.xml`: "The amount of insurance must be at least equal to the lesser of the outstanding principal balance of the designated loan or the maximum limit of coverage available for the particular type of property under the 1968 Act."
- Repository: `compliance_mcp/fzd/rules.py:121-133` (the function `amount` is called one time for the building and one time for the personal property, each against the full balance), `specs/regimes/fzd.md:74` (the requirement does not say this), `specs/regimes/issues/fzd.md:23-28` (entry "FZD-INSURANCE amount for personal property", status applied, "A reviewer must confirm the reading"), `tests/test_fzd_evaluator.py:108-110`.
- What is wrong: the code requires cover of the building of at least min(balance, building maximum) and also cover of the personal property of at least min(balance, personal property maximum). The total can be two times the principal. The text asks for one amount of insurance that is at least the lesser of the balance and the maximum available. The reading is in the issue file but not in the requirement, so the mark V covers a rule that the specification does not state.
- Evidence: probe P5b. Input: `loan_balance=100000`, `personal_property: true`, building cover 100000 (maximum 500000), personal property cover 60000 (maximum 500000). Total cover is 160000 for a balance of 100000. Output: `FZD-INSURANCE not_satisfied "Personal property coverage 60000 is below the required 100000 (lesser of principal 100000 and maximum available 500000) (614.4930)."`, Non-Compliant. Probe P5 (balance 200000, building 150000 of 150000, contents 50000 of 100000, total 200000): also `not_satisfied`.
- Fix: specification, FZD-INSURANCE: required amount = the lesser of the balance and the sum of the two maximum limits; the building cover plus the personal property cover must reach it; each cover must be more than zero (both must be "covered"); record the reading in the requirement and send the split to counsel. Code: `rules.py:121-133`. Tests: `test_fzd_evaluator.py:103-113` (change line 110, add P5 and P5b as `satisfied`, add a case with personal property cover 0 as `not_satisfied`). Reopen the issue entry.

### FZD-F04 With a seller or lessor assurance, the evaluator still requires a record of receipt by the borrower
- Severity / dimension / confidence: S1 / B / likely (clear reading of (d) with (e); counsel can confirm).
- Regulation: 12 CFR 614.4955(e), `12-cfr-614-4955.xml`: "Instead of providing the notice to the borrower required by paragraph (a) of this section, a System institution may obtain satisfactory written assurance from a seller or lessor ... The System institution shall retain a record of the written assurance from the seller or lessor for the period of time it owns the loan." 614.4955(d): "shall retain a record of the receipt of the notices by the borrower and the servicer".
- Repository: `compliance_mcp/fzd/rules.py:170-173`, `compliance_mcp/fzd/pack/input.schema.json:203` (`record_retained`: "True if the records of receipt by the borrower and by the servicer are both retained"), `specs/regimes/fzd.md:119-121`, `tests/test_fzd_evaluator.py:181`.
- What is wrong: under (e) the institution gives no notice to the borrower, and the record that the text requires is the assurance. One fact holds both records of receipt. A file with a retained assurance and a retained servicer record, and no receipt by the borrower, must give `record_retained: false`, and the outcome is `not_satisfied`. The same path also needs the six content facts of a notice that the seller wrote; the text asks only for a "satisfactory written assurance" (question for counsel).
- Evidence: probe P4. Input: `notice={"servicer_date": "2024-04-22", "record_retained": false, "contents": all true, "seller_assurance": {"provided_date": "2024-04-10", "retained": true}}`. Output: `FZD-NOTICE not_satisfied "... the records of receipt by the borrower and the servicer are not both retained (614.4955(d))."`, Non-Compliant.
- Fix: specification, FZD-NOTICE: two facts, `notice.borrower_receipt_retained` and `notice.servicer_receipt_retained`; with a retained assurance and no notice of the institution, only the servicer record and the assurance are necessary. Schema `input.schema.json:203`. Code `rules.py:149-185`. Catalog field `notice.record_retained` (`fzd.yaml:115-119`). Tests `test_fzd_evaluator.py:170-182` (line 181 changes).

### FZD-F05 FZD-ESCROW gives `not_satisfied` when a fact that decides an exception is not recorded
- Severity / dimension / confidence: S1 (the weak form: Non-Compliant on facts that the record does not hold) / C / confirmed (probe).
- Regulation: 12 CFR 614.4935(a)(2), `12-cfr-614-4935.xml`: "Paragraph (a)(1) of this section does not apply if: ... (ii) The loan is in a subordinate position to a senior lien ... for which the borrower has obtained flood insurance coverage that meets the requirements of § 614.4930; ... (vi) The loan has a term of no longer than 12 months."
- Repository: `specs/regimes/fzd.md:164` ("`not_satisfied` means that escrow is necessary and is recorded as not set up ... `unable_to_determine` means that a necessary fact is not recorded"), `compliance_mcp/fzd/rules.py:205-238` (only `credit_purpose` and `collateral.residential` are treated as necessary).
- What is wrong: the code reads an absent `term_months`, `lien_position`, `senior_lien_flood_insured`, `heloc` or `nonperforming_90_days` as "no exception". It then says that escrow is required. The specification gives `unable_to_determine` for a missing necessary fact, and the code already does that for `credit_purpose`.
- Evidence: probe P6b. Input: `lien_position="subordinate"`, no `senior_lien_flood_insured`, `escrow.escrowed=false`. Output: `FZD-ESCROW not_satisfied "Flood insurance premiums and fees must be escrowed for this designated loan (614.4935(a)(1))."`, Non-Compliant, no missing fact. Probe P6a (no `term_months`) and P6c (no `lien_position`): the same.
- Fix: specification, FZD-ESCROW: name the necessary facts. At least: `term_months`; `lien_position`; `senior_lien_flood_insured` when the lien is subordinate. The owner decides if an absent `heloc` or `nonperforming_90_days` means false. Code `rules.py:222-233`: when escrow is recorded as not set up and one of these facts is absent, give `unable_to_determine` and the missing fact. Catalog: field entries for the new missing facts. Tests: P6a, P6b, P6c.

### FZD-F06 The notice of the identity of the servicer (614.4960) has no requirement and no out-of-scope line
- Severity / dimension / confidence: S2 / A / confirmed (text fetched from ecfr.gov for 2026-10-07; not pinned).
- Regulation: 12 CFR 614.4960(a), file `fetched/614.4960.xml`: "When a System institution makes, increases, extends, renews, sells, or transfers a loan secured by a building or mobile home located or to be located in a special flood hazard area, it shall notify the Administrator of FEMA (or the Administrator's designee) in writing of the identity of the servicer of the loan."
- Repository: `specs/regimes/fzd.md:13` (Scope: "the flood duties of a System institution for one loan transaction that makes, increases, extends or renews a loan"), `specs/regimes/fzd.md:21-25`, `specs/regimes/issues/fzd.md` (no entry), `compliance_mcp/fzd/regime.yaml:5`.
- What is wrong: this is a duty of the same subpart for the same transactions, at origination. The specification, the issue file and the Out of scope section do not name it.
- Evidence: comparison of the fetched text with the three files.
- Fix: pin 614.4960. Then one of two: (1) a new requirement FZD-SERVICER-IDENTITY (V, authority 614.4960(a); fact `fema_servicer_notice.given`; outcomes `satisfied`, `not_satisfied`, `unable_to_determine`; due when `sfha.in_sfha` is true), with code, catalog entry, field entry and tests; or (2) an Out of scope line and a clause in `scope_note`. Paragraph (b) (change of servicer, 60 days) is servicing: Out of scope line.

### FZD-F07 The evaluator applies the text of 2019 to each transaction date, and the pack says that it covers transactions from 2015-07-21
- Severity / dimension / confidence: S2 / A (currency) and C / confirmed for the behavior and for the amendment; the effective dates 2015-10-01 and 2019-07-01 are from knowledge (the fetched version list has a version of 614.4925 and 614.4930 dated 2019-07-01).
- Regulation: source notes of `12-cfr-614-4925.xml` and `12-cfr-614-4930.xml`: "[80 FR 43254, July 21, 2015, as amended at 84 FR 4973, Feb. 20, 2019]". Paragraphs 614.4930(c)(1) to (c)(4) and the definitions of private flood insurance and mutual aid society are from the amendment of 2019.
- Repository: `compliance_mcp/fzd/pack/thresholds.yaml:1-3` ("The pack covers transactions from 2015-07-21, the date of the FCA flood rule"), `thresholds.yaml:8` (`effective_start: '2015-07-21'`), `compliance_mcp/fzd/rules.py:296` (the record is looked up and not tested), `specs/regimes/fzd.md:19`.
- What is wrong: 2015-07-21 is the date of the Federal Register, not the date on which the rule took effect. The evaluator does not test `effective_start`. It gives Non-Compliant under 614.4930(c)(3)(iv) for a transaction of 2018, when that paragraph did not exist. The escrow rule has a branch for dates before 2016, so the evaluator invites old dates.
- Evidence: probe P12b. Input: `transaction_date="2018-05-01"`, `insurance.type="private_discretionary"` with no other private facts. Output: `FZD-INSURANCE not_satisfied "Discretionary acceptance of a private policy needs a written sufficiency conclusion (614.4930(c)(3)(iv)) (614.4930)."`. Probe P12 (`transaction_date="2015-07-20"`, before `effective_start`): the evaluator runs and gives a result.
- Fix: specification, Scope: say from which transaction date the pinned text is used. Recommended: the evaluator gives "Unable To Determine" with one message for a transaction date before the start. Pack: set `effective_start` to the date that the owner confirms (2019-07-01 from knowledge) and correct `authority_note`. Code `rules.py:296`: test the result of `threshold_record`. Tests: `test_fzd_evaluator.py:154-156` (the case of 2015-12-31) changes or goes.

### FZD-F08 Parts of the regulation with no requirement, no issue entry and no out-of-scope line
- Severity / dimension / confidence: S2 / A / confirmed (pinned text for the first two; fetched text for the third and fourth).
- Regulation and repository:
  - 614.4935(a)(1), `12-cfr-614-4935.xml`: "payable with the same frequency as payments on the designated loan are required to be made for the duration of the loan". The quote of FZD-ESCROW stops before these words (`specs/regimes/fzd.md:172`). Out of scope names only (a)(3), (a)(4) and (d) (`fzd.md:23`).
  - 614.4930(c)(2), `12-cfr-614-4930.xml`: "A System institution may determine that a policy meets the definition of private flood insurance in § 614.4925, without further review of the policy, if the following statement is included within the policy". No fact, no line.
  - 614.4950 (fetched): the determination fee "may be charged to the borrower if the determination: (1) Is made in connection with a making, increasing, extending, or renewing of the loan that is initiated by the borrower". No line.
  - 614.4920(b) (fetched): the scope rule of the subpart is not pinned. The code agrees with it.
  - More than one building: `compliance_mcp/fzd/regime.yaml:5` says that the review "does not assess ... multiple structures or parcels". The specification does not say it (`fzd.md:21-25`). A farm loan often has more than one building.
- What is wrong: each is a silent gap. None gives a wrong outcome today.
- Evidence: comparison.
- Fix: specification, Out of scope: one line for each (escrow payment frequency; the compliance aid of (c)(2), or a fact `insurance.compliance_aid_statement` in the schema description of `private_compliant`; determination fees of 614.4950; loans with more than one building, mobile home or parcel). Scope, last paragraph: name the sections of subpart S that are not pinned.

### FZD-F09 An absent written conclusion or FCA determination gives `not_satisfied`; the requirement says `unable_to_determine`
- Severity / dimension / confidence: S3 / C / confirmed (probe).
- Regulation: 12 CFR 614.4930(c)(3)(iv) and (c)(4)(i), (iv), `12-cfr-614-4930.xml`: "the System institution documents its conclusion regarding sufficiency of the protection of the loan in writing"; "The FCA has determined that such plans qualify as flood insurance".
- Repository: `specs/regimes/fzd.md:78` ("`unable_to_determine` means that a necessary fact is not recorded"), `compliance_mcp/fzd/rules.py:91-92`, `rules.py:97-98`, `rules.py:100-101`, `specs/regimes/issues/fzd.md:30-35` (status applied), `tests/test_fzd_evaluator.py:86` and `:88`.
- What is wrong: the issue entry records the more restrictive reading and says "applied", but the requirement text does not hold it. The code and the requirement differ. The insurer status and the loss payees give `unable_to_determine` when absent, so three facts of one paragraph have two behaviors.
- Evidence: probe P13. Input: `type="private_discretionary"`, `insurer_approved=true`, `loss_payees_include_mortgagor_and_mortgagee=true`, no `discretionary_sufficiency_documented`. Output: `FZD-INSURANCE not_satisfied`, Non-Compliant, no missing fact.
- Fix: specification, FZD-INSURANCE, last paragraph: state the reading ("a written conclusion or an FCA determination that the file does not show gives `not_satisfied`; this is a more restrictive reading") or change the code to `unable_to_determine` with a missing fact. The owner chooses. Then tests lines 86 and 88 and two catalog field entries if the second way is chosen.

### FZD-F10 The message and the catalog say "before the transaction"; the specification says "on or before"
- Severity / dimension / confidence: S3 / D / confirmed (probe).
- Regulation: 12 CFR 614.4940, `12-cfr-614-4940.xml`, gives no time. The date test is a reading of the specification.
- Repository: `specs/regimes/fzd.md:54` ("dated on or before the transaction date"), `compliance_mcp/fzd/rules.py:78` ("was obtained before the transaction"), `compliance_common/templates/catalog/fzd.yaml:15` ("before the transaction").
- What is wrong: a form dated on the transaction date is `satisfied`, and the message says that it was obtained before the transaction. The catalog gives the reading as the words of the regulation.
- Evidence: probe P8. Input: `determination.date="2024-05-01"`, `transaction_date="2024-05-01"`. Output: `FZD-DETERMINATION satisfied "A completed standard FEMA flood hazard determination was obtained before the transaction and is retained (614.4940)."`.
- Fix: `rules.py:78`: "dated {date}, not after the transaction date {transaction}, and retained". `fzd.yaml:15`: "The institution must use the standard flood hazard determination form and keep the completed form while it owns the loan. This review also tests that the form is not dated after the transaction."

### FZD-F11 Citations in rule messages that are not authorities of the rule, and a lower-case fault
- Severity / dimension / confidence: S3 / D / confirmed (read of `authorities.yaml`, probe P9).
- Regulation: not a reading of the text. The rule of the repository is in `prompts/fzd.md:66-67`: "Do not cite a whole section, a parent paragraph or any other citation."
- Repository:
  - `compliance_mcp/fzd/rules.py:347`: the FZD-APPLICABILITY message cites 614.4955(a). The authorities of FZD-APPLICABILITY are 614.4925 and 614.4940(a) (`specs/regimes/fzd.md:36-48`).
  - Whole-section citations: `rules.py:73` and `:78` (614.4940), `rules.py:140` (614.4930), `rules.py:183` (614.4955), `rules.py:246` (614.4935). The examiner check requires the model to repeat the message (`compliance_common/templates/examiner.py:200-202`), and the prompt forbids a whole-section citation.
  - `rules.py:218` cites the parent 614.4935(c). To serve it, FZD-ESCROW has a second authority with the cite "12 CFR 614.4935(c)" whose quote is the first line of (c)(1) (`fzd.md:195-196`).
  - `rules.py:140`: `"; ".join(problems).capitalize()` makes the rest of the text lower case and adds a second citation.
- What is wrong: the wording cites paragraphs that the record does not hold as authorities, and the join damages the text.
- Evidence: probe P9. Output: `"A mutual aid plan needs an fca determination that it qualifies (614.4930(c)(4)(i)) (614.4930)."` ("FCA" became "fca"; two citations).
- Fix: `rules.py`: line 347, remove the citation or add 614.4955(a) as an authority of FZD-APPLICABILITY; lines 73, 78, 140, 183, 246, cite the paragraph; line 218, cite 614.4935(c)(1); line 140, make only the first letter a capital and drop " (614.4930)". Specification: remove the duplicate authority `fzd.md:195-196`, then export. Check: `scripts/check_regime_spec.py --export fzd`, `scripts/trace_spec.py fzd`.

### FZD-F12 The force placement message says "after the 45-day period ended" for each date
- Severity / dimension / confidence: S3 / D / confirmed (probe).
- Regulation: 12 CFR 614.4945(a), `12-cfr-614-4945.xml`: "If the borrower fails to obtain flood insurance within 45 days after notification, then the System institution, or its servicer, shall purchase insurance on the borrower's behalf."
- Repository: `compliance_mcp/fzd/rules.py:278-279`; `rules.py:265` (the dates are ignored when the flag is absent); the fixed words "45 days" (`rules.py:275`), "45-day" (`:277`, `:279`, `:281`) and "2016-01-01" (`:202`) beside the pack values `thresholds.yaml:11-12`.
- What is wrong: the code accepts each recorded force placement date (issue "FZD-FORCE-PLACEMENT time of the purchase and restored cover", applied). The message states an order of events that the code did not test.
- Evidence: probe P11e. Input: notified 2024-06-01, `force_placed_date="2024-01-01"`, review 2024-08-01. Output: `satisfied "Insurance was force-placed 2024-01-01 after the 45-day period ended 2024-07-16 (614.4945(a))."`. Probe P11f: a notification date with no lapse flag gives `does_not_apply "No lapse or coverage shortfall is recorded."`.
- Fix: `rules.py:279`: "Insurance was force-placed {date}; the 45-day period ended {due}". Specification, FZD-FORCE-PLACEMENT: say what a force placement date before the notification means (recommended: `review_required`). Use the pack values in the messages.

### FZD-F13 Terms and sentences in the catalog, the code and the registry that differ from the text
- Severity / dimension / confidence: S3 / D / confirmed (comparison with the pinned words).
- Items (regulation words, then repository location):
  1. 614.4955(a) "in all cases whether or not flood insurance is available" against `catalog/fzd.yaml:7` "The flood rules apply to a designated loan". The notice and the form are due for loans that are not designated loans. Write: "The insurance, escrow and force placement duties apply to a designated loan ...".
  2. 614.4955(b)(5) has two statements: the comparison, "and that the borrower should direct inquiries regarding the availability, cost, and comparisons of flood insurance coverage to an insurance agent". The quote stops after the first (`specs/regimes/fzd.md:144`), the code names only "the encouragement to compare policies" (`rules.py:36`), and the fact `compare_policies_statement` has no description (`input.schema.json:256`). Extend the quote, the message and the schema description.
  3. 614.4930(a) "outstanding principal balance" against "loan balance" (`fzd.yaml:23`, `:102-104`; schema `loan_balance`, line 49, no description).
  4. 614.4930(a) "for the term of the loan": `fzd.yaml:23` says "for the full term" and `fzd.yaml:26` says "does not cover the term", but the evaluator tests the transaction date only (`rules.py:134-135`; issue "FZD-INSURANCE term of the loan"). The refer sentence must say "is not in force on the transaction date".
  5. 614.4930(c)(3)(iii) "the mortgagor(s) and the mortgagee(s)" against "the borrower and the lender" (`fzd.yaml:159`).
  6. 614.4925 "a home or other residential building" against "if the building is a home" (`fzd.yaml:129`).
  7. 614.4935(a)(1) "all premiums and fees" against "flood premiums" (`fzd.yaml:39`, `:42`, `:174`).
  8. 614.4945(a) "not covered by flood insurance or is covered ... in an amount less than the amount required" against "a lapse" only, and the duty to notify the borrower is absent (`fzd.yaml:55`).
  9. 614.4955(a) "mail or deliver" and (c) "provide": the messages say "delivered" (`rules.py:167`, `:181`, `:183`), the catalog says "got" (`fzd.yaml:109`), and the schema does not say which date `notice.borrower_date` is (`input.schema.json:195`).
  10. `compliance_mcp/fzd/regime.yaml:3` title "Flood insurance for loans secured by buildings" leaves out mobile homes and differs from the title of the specification. The catalog uses "institution" in lines 15 and 55 and "lender" in line 31 for one party.
  11. `rules.py:183`: with a seller assurance the message says "Notice with all six elements was delivered {date}" and does not say that the seller or lessor gave it (614.4955(e)).
- Fix: `fzd.yaml`, `rules.py`, `input.schema.json` descriptions, `regime.yaml:3`, and the quote in `fzd.md:144` (then export the authorities).

### FZD-F14 Routing: an institution fact goes to the customer, and `who` differs from the `why` sentence
- Severity / dimension / confidence: S3 / D / confirmed (probe2).
- Regulation: 12 CFR 614.4930(a): "any personal property securing the loan". What secures the loan is a fact of the security documents of the institution.
- Repository: `compliance_common/templates/catalog/fzd.yaml:135-139` (`collateral.personal_property`, `route: customer`). `fzd.yaml:9` and `:25` (`who: loan officer` for FZD-APPLICABILITY and FZD-INSURANCE) against the field sentences "Closing staff must record ..." (`fzd.yaml:69`, `:74`, `:99`, `:104`, `:149`, `:154`, `:159`). `fzd.yaml:33` (`who: closing staff` for FZD-NOTICE) against "Servicing must record ..." (`fzd.yaml:114`).
- What is wrong: the sheet asks the customer if personal property secures the loan. The referral list names one role in `who` and another role in the sentence.
- Evidence: probe2, case "personal property silent": `needed_from_customer` holds `collateral.personal_property`. Case "availability unknown": `who` is "loan officer", text is "Closing staff must record whether flood insurance is available for this property."
- Fix: `fzd.yaml:137` `route: refer`. Write the field sentences with no role ("Record ...") or make `who` and the sentence agree.

### FZD-F15 The `scope_note` and the Out of scope section do not give the same limits, and neither gives all real limits
- Severity / dimension / confidence: S3 / D / confirmed (comparison).
- Regulation: see FZD-F01, FZD-F06, and 614.4930(a) "for the term of the loan".
- Repository: `compliance_mcp/fzd/regime.yaml:5`; `specs/regimes/fzd.md:21-25`.
- What is wrong: the `scope_note` names map revisions, more than one structure and life-of-loan tracking; the specification does not. The specification names the escrow account, the option to escrow, the refund of force-placed insurance and the wording of the forms; the `scope_note` does not. Neither names the exemptions of 614.4932, the notice to FEMA of 614.4960, the test of the policy on the transaction date only, or the timing of the servicer notice.
- Evidence: comparison.
- Fix: after FZD-F01, F06 and F08, write one list in the specification and take the `scope_note` from it.

### FZD-F16 Quotes that stop before a condition
- Severity / dimension / confidence: S3 / B (citation) / confirmed (comparison with the pinned text).
- Regulation and repository:
  - 614.4935(c)(1): the quote ends at "(ii) On or before July 6, 2012:" and leaves out conditions (A) and (B) (`specs/regimes/fzd.md:193`).
  - 614.4930(c)(3)(iii): the quote ends at "or other applicable group" and leaves out "and for which the premium is paid ... as a common expense", the second condition of the exception (`fzd.md:98`).
  - 614.4930(c)(3)(ii): the quote leaves out the surplus lines clause that the requirement text uses (`fzd.md:95`, `fzd.md:76`).
  - 614.4955(c): the quote leaves out "and in any event no later than the time the System institution provides other similar notices to the servicer", which the requirement text uses (`fzd.md:150`, `fzd.md:119`).
- What is wrong: an examiner who reads the authority does not see each condition that the rule tests or states.
- Fix: extend the four quotes in `fzd.md` (each stays under 1500 characters), then `scripts/check_regime_spec.py --export fzd`.

### FZD-F17 Boundaries and paths that no test exercises
- Severity / dimension / confidence: S4 / E / confirmed (read of the test file; the probes give the present answers).
- Repository: `tests/test_fzd_evaluator.py`.
- Missing: escrow on 2016-01-01 (P11a: `not_satisfied`, correct); form dated on the transaction date (P8); policy that ends on the transaction date (P11b: `satisfied`); cover restored on day 46 (P11d: `not_satisfied`); notice one day before the transaction (P10: `satisfied`); notice of the institution and an assurance in one case; `in_force: false` with valid dates; the three masking cases of FZD-F02; the escrow cases of FZD-F05; a notice with no (b)(3) statement when insurance is not available.
- Tests whose expected answer depends on a reading that a finding disputes: line 110 (FZD-F03), line 181 (FZD-F04), lines 86 and 88 (FZD-F09).
- Fix: add the cases when the related step changes the code.

### FZD-F18 The sample loan shows only the path "not in an SFHA"
- Severity / dimension / confidence: S4 / E / confirmed (probe P17).
- Repository: `sample_loan.json:439` (`fzd_case` has `in_sfha: false`, zone X, no insurance, notice or escrow facts).
- What is wrong: the demonstration gives "Flood Insurance Not Required, Not Applicable" with two rule results. An examiner sees none of the insurance, notice or escrow rules. `sfha.zone` is read by no rule (`input.schema.json:121`; probe P14: zone "X" with `in_sfha: true` passes).
- Fix: owner decision. A designated loan in the sample (with consistent facts in the other `*_case` objects) shows the regime.

### FZD-F19 Facts that the schema cannot carry, and one question
- Severity / dimension / confidence: S4 / C / question for the first item, confirmed for the others.
- Items:
  1. The institution is its own servicer (the usual case for an ACA). 614.4955(a) says "to the borrower and to the servicer in all cases". The evaluator gives `unable_to_determine` with no `notice.servicer_date` (probe P15). Question for counsel: is a separate notice and record necessary then? If not, add a fact `notice.institution_is_servicer`.
  2. 614.4955(f): "A System institution will be considered to be in compliance with the requirement for notice to the borrower of this section by providing written notice to the borrower containing the language presented in appendix A". No fact records the use of the sample form.
  3. 614.4955(e) applies to a "sale or lease transaction". The evaluator accepts an assurance for each transaction. An assurance that is recorded as not retained gives `unable_to_determine` with the message "No borrower notice date is recorded" (probe P16).
  4. `senior_lien_flood_insured` has no description (`input.schema.json:40`). The text needs cover "that meets the requirements of § 614.4930".
  5. `thresholds.yaml:5` has `source_type: institution_policy` for two regulatory values (45 days, 2016-01-01). `authority_note` says that they are regulatory.
- Fix: schema descriptions and optional facts; item 1 goes to the issue file as a question.

### FZD-F20 Fixed messages that do not say what the record showed
- Severity / dimension / confidence: S4 / D / confirmed (probe2).
- Repository: `compliance_mcp/fzd/rules.py:237-238` (one sentence for `satisfied`, `not_satisfied` and `unable_to_determine`), `rules.py:202` and `:245-246` (do not say if the date or the collateral is the cause), `rules.py:76` ("see missing_facts"), `rules.py:142`, `rules.py:179`.
- Evidence: probe2, case "escrow not set up": "Requirement: ... must escrow flood premiums, unless an exception applies. Condition: Flood insurance premiums and fees must be escrowed for this designated loan (614.4935(a)(1))." The Condition repeats the Requirement.
- Fix: one message for each outcome with the recorded fact ("Escrow is recorded as not set up; no exception is recorded"). See Narrative facts.

## Known issues review

- Repeated citations in the catalog | class 3 | The examiner paragraph prints "12 CFR 614.4925; 12 CFR 614.4925; 12 CFR 614.4925; 12 CFR 614.4940(a)" (probe2); remove equal citations in the join (shared checker, owner decision) and lower `examiner_limit` again.
- FZD-INSURANCE mandatory acceptance of private insurance | class 1 | A refused policy is not in a loan file unless the institution records it; keep open and add an Out of scope line, or add a fact `insurance.compliant_private_policy_refused`.
- FZD-INSURANCE term of the loan | class 1 | Counsel must confirm the reading; the catalog words "for the full term" must change now (FZD-F13 item 4).
- FZD-INSURANCE with no insurance record | class 3 | With no `insurance` object the message states "No flood insurance is in force on a designated loan" (probe P7), which the record does not show, and no missing fact is listed; write "No flood insurance policy is recorded" and add the missing fact `insurance.type`; the outcome (`not_satisfied` or `unable_to_determine`) stays a decision of the institution.
- FZD-DETERMINATION date of the form | class 1 | The reading is recorded; counsel confirms; the wording fault is FZD-F10.
- FZD-NOTICE time of the servicer notice | class 1 | The text gives no number and the case has no fact for the other notices; keep open, with the own-servicer question of FZD-F19.
- FZD-NOTICE element (b)(3) | class 3 | Answerable now: "where applicable" has a meaning when `sfha.flood_insurance_available` is false, and the evaluator then gives Non-Compliant for a correct notice (probe P3: availability false, `nfip_private_availability: false`, output `FZD-NOTICE not_satisfied "... missing that coverage is available from NFIP-participating insurers or the NFIP (b)(3)."`); require element (b)(3) only when insurance is available; the fetched appendix A puts this statement under the box for a community that participates in the NFIP.
- FZD-NOTICE reasonable time | class 3 | `satisfied` for a notice one day before the transaction (probe P10) is a conclusion on "a reasonable time" that the evaluator cannot make; add a pack value with mark P or S (from knowledge: the interagency flood questions and answers treat 10 calendar days as generally reasonable; not pinned), give `satisfied` at or above it and `review_required` below it.
- FZD-FORCE-PLACEMENT is a servicing duty | class 1 | Owner decision on scope; the Out of scope section says "loan servicing" and the rule stays, so the specification must say why.
- Loan origination IDs | class 1 | A person with the loan origination specification must give the IDs.

## Narrative facts

- Rule messages: `rules.py` has 35 message templates. 10 vary with the facts (figures, dates or a list of the faults). 25 are fixed sentences. One fixed sentence serves three outcomes and restates the rule (FZD-ESCROW, `rules.py:237-238`). Of the 25 fixed sentences, 12 belong to a finding outcome (`not_satisfied`, `unable_to_determine`, `review_required`) and do not name the recorded fact: FZD-DETERMINATION 1, FZD-APPLICABILITY 4, FZD-INSURANCE 2, FZD-NOTICE 3, FZD-ESCROW 1, FZD-FORCE-PLACEMENT 1; FZD-ESCROW-NOTICE has 3 more that name only the rule fact.
- By rule (fixed / varying): FZD-APPLICABILITY 8 / 0; FZD-DETERMINATION 2 / 1; FZD-INSURANCE 2 / 2; FZD-NOTICE 3 / 2; FZD-ESCROW 2 / 2; FZD-ESCROW-NOTICE 5 / 0; FZD-FORCE-PLACEMENT 3 / 3.
- Longest `cite` lists in the catalog: FZD-INSURANCE 10 citations (614.4930(a) two times; 30 of the 97 words of a paragraph); FZD-NOTICE 10; FZD-ESCROW 9 (614.4935(c)(1) and its parent 614.4935(c)). FZD-APPLICABILITY has 4 with 614.4925 three times. A finding on an NFIP policy amount cites the mutual aid paragraphs: the list is for the rule, not for the outcome.
- Catalog `requirement` sentences: 7, each one sentence of 15 to 24 words. None explains the regulation at length. The faults are loose terms (FZD-F13), not length.
- Examiner paragraphs measured in probe2: 88, 93, 97 and 113 words against the limit of 115.

## Proposed plan steps

1. Pin four sections. Findings F01, F06, F08. Files: `compliance_mcp/fzd/pack/sources/` (614.4920, 614.4932, 614.4950, 614.4960), `pack/manifest.yaml`, `builders/sources.yaml`. Check: `scripts/check_regime_spec.py fzd`.
2. Specification revision 3, part 1 (scope). Findings F07, F08, F15. File: `specs/regimes/fzd.md` (Scope, Out of scope), `specs/regimes/issues/fzd.md`. Check: `scripts/check_regime_spec.py fzd`.
3. Specification, part 2 (FZD-INSURANCE). Findings F01, F03, F09, issue "FZD-INSURANCE with no insurance record". Files: `fzd.md` (exemption outcome `does_not_apply`, one required amount, reading of an absent written conclusion, words for no policy), issue file. Check: `scripts/check_regime_spec.py --export fzd` then `fzd`.
4. Specification, part 3 (FZD-APPLICABILITY, FZD-NOTICE, FZD-ESCROW, FZD-FORCE-PLACEMENT, quotes). Findings F02, F04, F05, F12, F16, F13 item 2, issues "FZD-NOTICE element (b)(3)" and "FZD-NOTICE reasonable time". Files: `fzd.md`, issue file, `pack/thresholds.yaml` (the policy value for the notice days). Check: `scripts/check_regime_spec.py --export fzd` then `fzd`.
5. Specification, part 4 (614.4960). Finding F06. Files: `fzd.md` (new requirement FZD-SERVICER-IDENTITY or an Out of scope line, as the owner decides), `specs/regimes/README.md` count if an issue is added. Check: `scripts/check_regime_spec.py fzd`.
6. Evaluator: exemptions. Finding F01. Files: `rules.py`, `pack/input.schema.json`, `tests/test_fzd_evaluator.py`. Check: new test `test_small_loan_and_state_property_are_exempt`; `PYTHONPATH=tests scripts/trace_spec.py fzd`.
7. Evaluator: the form gate. Finding F02. Files: `rules.py:60-79`, `:327-336`, tests. Check: new test `test_form_retention_gap_does_not_hide_missing_insurance`.
8. Evaluator: one required amount with personal property. Finding F03. Files: `rules.py:121-133`, tests lines 103-113. Check: `test_personal_property_that_secures_the_loan_needs_cover` with the new cases.
9. Evaluator: notice. Findings F04, F13 items 2, 9 and 11, issues "(b)(3)" and "reasonable time". Files: `rules.py:149-185`, `input.schema.json`, tests. Check: new tests `test_b3_statement_only_where_insurance_is_available`, `test_assurance_needs_no_borrower_receipt`, `test_notice_days_before_the_transaction`.
10. Evaluator: escrow and force placement. Findings F05, F12, F20. Files: `rules.py:198-282`, tests. Check: new test `test_unknown_exception_fact_is_unable_to_determine`; the boundary cases of F17.
11. Evaluator: transaction date before the pack start; messages and citations. Findings F07, F09, F10, F11, issue "FZD-INSURANCE with no insurance record". Files: `rules.py`, `pack/thresholds.yaml`, tests. Check: `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_fzd_evaluator`; `PYTHONPATH=tests scripts/trace_spec.py fzd`.
12. Evaluator: 614.4960, only if step 5 added a requirement. Finding F06. Files: `rules.py`, `input.schema.json`, tests, `pack/decision-record.schema.json` if it lists rule IDs. Check: `PYTHONPATH=tests scripts/trace_spec.py fzd`.
13. Catalog. Findings F10, F13, F14, F19 item 4, new field entries of steps 6 to 12. Files: `compliance_common/templates/catalog/fzd.yaml`, `compliance_mcp/fzd/regime.yaml` (title, `scope_note`). Check: `PYTHONPATH=tests scripts/trace_spec.py fzd`.
14. Citation join (shared). Issue "Repeated citations in the catalog". Files: `scripts/check_regime_spec.py` (owner decision), `regime.yaml` `examiner_limit`. Check: `scripts/check_regime_spec.py --all`, `PYTHONPATH=tests scripts/trace_spec.py --all`.
15. Sample loan and tests. Findings F17, F18. Files: `sample_loan.json` (`fzd_case`), `tests/test_fzd_evaluator.py`. Check: the unit tests and the every-regime test loan.
16. Prompt. No fault found in the body of `prompts/fzd.md` (lines 30-46). If step 5 adds a requirement, add its subject to the Purpose sentence and run `python3 -m builders.build verify-prompts`.
