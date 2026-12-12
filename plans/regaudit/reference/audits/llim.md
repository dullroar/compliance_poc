---
gist: "Read me when: you work on a finding of the regulation audit of the regime `llim` (2026-12-11), or you review what the audit found."
---

> Audit record of 2026-12-11, model Claude Fable 5.2 at high effort, read-only. It is the reading of a model, not a legal review. `<audit work folder>` is the work folder of the auditor: the probe scripts and the fetched regulation text are not kept in the repository. Each probe input and output that a finding needs is in the finding. The brief of the audit is [audit-brief.md](../audit-brief.md).

# Audit: llim (Lending and leasing limit of a direct lender association), specification revision 2
Auditor: Claude Fable 5.2, effort high, 2026-12-11. Method: brief of 2026-12-11.

## Verdict

NEEDS WORK. There are 18 findings: 7 of S1, 3 of S2, 5 of S3 and 3 of S4. Six deferred issues are in class 3.
The three that matter most:

1. LLIM-F01. The evaluator does not compare the total in the file with the limit. A file that shows a total of 5000 against a limit of 1500 gets LLIM-LIMIT `satisfied` and the result Compliant, when the lists of the case add up to less.
2. LLIM-F02. A recorded violation with no written plan gets Not Covered and Not Applicable when the present transaction makes no loan. 12 CFR 614.4360(c) has the duty for all violations.
3. LLIM-F03 and LLIM-F04, with the deferred issues "Failed exception or exclusion claim" and "More than one exclusion claim on one loan". The evaluator gives Non-Compliant in cases where no pinned text is broken or where the deciding fact is not recorded.

The reading of the percentages, the operators at the boundaries (15, 50, 25, 110 percent, 90 days, 1 year) and the quotes are correct against the pinned text. The pins are current.

## Checks run

All commands ran in `<repository root>`. No file of the repository was changed.

- `.venv/bin/python scripts/check_regime_spec.py llim`: `ok llim: 18 requirements`.
- `.venv/bin/python scripts/trace_spec.py llim` (as the brief gives it): FAIL for each outcome, because the test module cannot import `evaluator_contract`. This is a path problem of the command, not a defect of the regime.
- `PYTHONPATH=tests .venv/bin/python scripts/trace_spec.py llim`: `ok llim: 18 requirements traced (stage code)`.
- `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_llim_evaluator`: 84 tests, OK.
- Probes: `<audit work folder>/probe/llim/p1.py`, `p2.py`, `p3.py`, `p4.py` with `common.py`. The base case of the probes is the base case of the tests with `total_in_file=600`: base 10000, limit 1500, one loan L1 (400 + 100), new amount 100, total 600, loan date 2026-06-15, review date 2026-06-20.
- Fetched from the eCFR API on 2026-12-11, date 2026-12-07 (saved in `<audit work folder>/probe/llim/fetched/`): 12 CFR 614.4345, 614.4352, 614.4361, 614.4362, 615.5090, the title list and the version list of part 614 subpart J.
- Currency: verified. Title 12 is up to date as of 2026-12-09. The version list shows no substantive amendment of a section of subpart J after 2022-01-01 (614.4351). All other sections have one substantive version (2017-01-01, the start of the eCFR history). The pins of 2026-12-07 are current. The regime has no number that is adjusted each year.

## Coverage table

| Paragraph of the pinned text | Requirement, issue, out of scope or GAP |
| --- | --- |
| 614.4350(a) borrower; excluded association or other financing institution | LLIM-COVERAGE; issue "Excluded borrowers" |
| 614.4350(a) last sentence, lessee is a borrower | Scope terms (a loan includes a lease) |
| 614.4350(b) commitment, with "purchase or participate" and "pay the obligation of another" | GAP for the obligation to pay for another (LLIM-F10); LLIM-TOTAL-INCLUSIONS holds the undisbursed commitment only |
| 614.4350(c) loan includes contracts of sale, notes receivable, other similar obligations, guarantees | GAP (LLIM-F10) |
| 614.4350(c) "makes a loan or lease" | LLIM-COVERAGE (the kind `purchase` is not in the quote, LLIM-F12) |
| 614.4350(d), (e) primary and secondary liability | LLIM-ATTRIBUTION-LIABILITY (one fact `borrower_liable`; the definitions are not quoted) |
| 614.4351(a) content of the base | Out of scope; issue "Content of the limit base" |
| 614.4351(b) monthly, preceding month end | LLIM-LIMIT-BASE |
| 614.4353 15 percent | LLIM-COVERAGE, LLIM-LIMIT |
| 614.4358(a)(1) principal, lease balances, commitments, charged-off amounts | LLIM-TOTAL-INCLUSIONS; issue "Charged-off amount with no recorded collectibility" |
| 614.4358(a)(2) purchased interests | LLIM-PURCHASED-INTERESTS |
| 614.4358(a)(3) attributed loans are in the total | Tested by LLIM-RELATED-DESIGNATION, but no requirement cites it (LLIM-F11) |
| 614.4358(b) lead-in, documentation in the loan file | The six LLIM-EXCLUSION rules |
| 614.4358(b)(1) United States guaranty | LLIM-EXCLUSION-US-GUARANTY |
| 614.4358(b)(2) System guaranty under 614.4345 | LLIM-EXCLUSION-SYSTEM-GUARANTY; issue "Guaranty agreements" |
| 614.4358(b)(3) first sentence, United States obligations | LLIM-EXCLUSION-US-OBLIGATIONS |
| 614.4358(b)(3) second sentence, 5 business days | Issue "Market value decline of United States obligations" |
| 614.4358(b)(4) loan interests sold | LLIM-EXCLUSION-LOAN-SALE |
| 614.4358(b)(5) lease interests sold | LLIM-EXCLUSION-LEASE-SALE |
| 614.4358(b)(6) sale to a certified pooler | LLIM-EXCLUSION-POOLER-SALE |
| 614.4359(a) lead-in, combine and attribute | The three LLIM-ATTRIBUTION rules (the lead-in is not quoted, LLIM-F11) |
| 614.4359(a)(1)(i) liability | LLIM-ATTRIBUTION-LIABILITY |
| 614.4359(a)(1)(ii) abundance of caution, for a guarantee | LLIM-ABUNDANCE-OF-CAUTION (the condition "guarantee" is missing, LLIM-F09); issue "Underwriting standards" |
| 614.4359(a)(1)(iii) look-through notes | Out of scope; issue "Look-through notes and bank limits" |
| 614.4359(a)(2), (2)(i), (2)(ii) financial interdependence | LLIM-ATTRIBUTION-INTERDEPENDENCE (the sentence on gross receipts is not held, LLIM-F13) |
| 614.4359(a)(3)(i), (ii), (A), (B), (C) control | LLIM-ATTRIBUTION-CONTROL |
| 614.4359(b) designation | LLIM-RELATED-DESIGNATION |
| 614.4359(c) Table 1 | Issue "Attribution table and text differ" |
| 614.4360(a) first sentence, compliance on the date of the loan | LLIM-LIMIT |
| 614.4360(a) grandfathered loans (614.4361) | Issue "Grandfathered loans" (applied); LLIM-F08 |
| 614.4360(a) "at all times thereafter" | Out of scope; issue "Compliance at all times after the loan"; LLIM-F02 for the plan |
| 614.4360(a) second sentence and (b)(1), (b)(2), 615.5090 | Issues "Exemptions from 12 CFR 615.5090" and "Advance on an earlier commitment" |
| 614.4360(b)(3) merger or acquisition | LLIM-MERGER-ADVANCE; issue "Extension after a merger"; LLIM-F04, LLIM-F07 |
| 614.4360(c) written plan in 90 days | LLIM-VIOLATION-PLAN; LLIM-F02 |
| 614.4360(d) leases | LLIM-LIMIT |
| 614.4360(e) FCA administrative action | Issue "FCA administrative action" |

Sections of subpart J that are not pinned:

| Section | Status |
| --- | --- |
| 614.4352, 614.4355, 614.4356, 614.4357 (banks, leasing corporation, look-through notes) | Out of scope ("The limits of a bank"). 614.4352 was fetched. It gives the Farm Credit Banks the same 15 percent. |
| 614.4361 Transition | Fetched. It holds an exception that the specification denies (LLIM-F08). |
| 614.4362 Loan and lease concentration risk mitigation policy | Fetched. It is a duty of the board. The Out of scope line on a stricter limit does not name it (LLIM-F14). |

## Findings

### LLIM-F01 A file total over the limit still gives LLIM-LIMIT satisfied and Compliant

- Severity / dimension / confidence: S1 / B and C / confirmed (probe). The remedy is a decision of the specification.
- Regulation: 12 CFR 614.4353, `12-cfr-614-4353.xml`: "No direct lender association may make a loan to a borrower if the consolidated amount of all loans outstanding and undisbursed commitments to that borrower exceed 15 percent of the association's lending and leasing limit base."
- Repository: `specs/regimes/llim.md:387` ("The evaluator computes the total from the recorded amounts. It does not use the total in the file."); `compliance_mcp/llim/rules.py:394-399` (`_held` tests only that the file total is not less); `rules.py:471-482` (`_limit`); `tests/test_llim_evaluator.py:54-58` and `:425` (the base case has `total_in_file=5000` against a limit of 1500, and the test expects `satisfied`).
- What is wrong: `total_in_file` is the consolidated amount that the institution computed. The evaluator tests only that this total is not too low. When the file total is more than the sum of the lists, the lists of the case do not hold each amount, or the file total is wrong. The evaluator then says that the borrower is within the limit. A recorded fact that conflicts is used as compliance. The specification says in its Scope that a fact that is not recorded is never compliance. Here the fact is recorded, and it is ignored.
- Evidence: probe P1 (`p1.py`). Input: base case with `total_in_file=5000`. Output: `LLIM-TOTAL-INCLUSIONS = satisfied`, `LLIM-LIMIT = satisfied`, classification Covered, result Compliant, `recorded_total: 600`, `limit_amount: 1500`, `all_amounts_recorded: true`, no missing fact.
- Fix: Specification first. In LLIM-LIMIT (and in the term "The total is the sum..."), add: when the total in the file is more than the gross recorded total (the recorded amounts before exclusions), LLIM-LIMIT is `unable_to_determine` and names `total_in_file`, unless the recorded amounts alone are over the limit. Give the same rule a place in LLIM-TOTAL-INCLUSIONS (`unable_to_determine`: the file total holds an amount that the lists do not hold). Then `rules.py` (`_limit`, `_held`), then tests: change the base case of `tests/test_llim_evaluator.py` to `total_in_file=600` and add a test for the conflict. Add a field entry or reuse `total_in_file` in `compliance_common/templates/catalog/llim.yaml`.

### LLIM-F02 A recorded violation with no plan gives Not Applicable when the transaction makes no loan

- Severity / dimension / confidence: S1 / B / likely (the text is clear; the limit of the Scope to origination is the decision of the owner). The behaviour is confirmed by probe.
- Regulation: 12 CFR 614.4360(c), `12-cfr-614-4360.xml`: "For all lending and leasing limit violations except those exempted under § 614.4360(b)(3), within 90 days of the identification of the violation, the institution must develop a written plan ... and must document the plan in the loan file." Also 614.4360(a): "on the date the loan is made, and at all times thereafter."
- Repository: `specs/regimes/llim.md:35` ("When LLIM-COVERAGE is `does_not_apply`, the evaluator gives no other rule") and `:57`; `rules.py:130-132` and `:583-585`. Also `specs/regimes/llim.md:44` (Out of scope: "the treatment of a violating loan") against `:20` (Scope: "whether a required plan for a violation is in the file").
- What is wrong: the duty of 614.4360(c) does not depend on the kind of the present transaction. The gate of LLIM-COVERAGE removes LLIM-VIOLATION-PLAN when `transaction_kind` is `none_of_these` (for example a renewal with no new funds). The record then says Not Covered and Not Applicable for a file that records a violation and no plan. The Scope and the Out of scope sections also contradict each other on the plan.
- Evidence: probe P4 (`p1.py`). Input: base case with `transaction_kind="none_of_these"`, `violation_identified=true`, `violation_identified_date="2026-01-01"`, `violation_plan_in_loan_file=false` (review date 2026-06-20, 170 days later). Output: one rule, `LLIM-COVERAGE = does_not_apply`, classification Not Covered, result Not Applicable.
- Fix: Specification: LLIM-COVERAGE stops the other rules only for a lender that is not a direct lender association and for an excluded borrower. For a transaction that makes no loan, the evaluator still gives LLIM-VIOLATION-PLAN when the case records `violation_identified` or `violation_identified_date`. Remove "the treatment of a violating loan" from Out of scope, or limit it to 12 CFR 615.5090. Then `rules.py` (`evaluate_llim`, `_coverage`), a test in `tests/test_llim_evaluator.py`, and the sentence of the prompt body on LLIM-COVERAGE (`prompts/llim.md:33`).

### LLIM-F03 LLIM-TOTAL-INCLUSIONS is not_satisfied while the exclusion that explains the file total is unable_to_determine

- Severity / dimension / confidence: S1 / C / confirmed (probe).
- Regulation: 12 CFR 614.4358(a)(1), `12-cfr-614-4358.xml`: "The total unpaid principal of all loans and lease balances outstanding and the total amount of undisbursed commitments except as excluded by paragraph (b) of this section."
- Repository: `rules.py:335-341` (`_count` returns the amount minus `satisfied` exclusions only), `rules.py:327-332` (`Level.hold`), `rules.py:394-399` (`_held`); `specs/regimes/llim.md:100` ("and no exclusion rule permits that") against `:390` (LLIM-LIMIT counts an exclusion that is `unable_to_determine` in favour of the file before it gives `not_satisfied`).
- What is wrong: when one fact of a claim is not recorded, the exclusion rule is `unable_to_determine`. The evaluator still says that the file total is short and gives `not_satisfied` and Non-Compliant. The missing fact can make the file total correct. A recorded failure is given against a missing fact. LLIM-LIMIT treats the same claim the other way. The same path (`_held`) reaches LLIM-PURCHASED-INTERESTS and LLIM-RELATED-DESIGNATION.
- Evidence: probe P3 (`p1.py`). Input: base case with `total_in_file=400` and one claim `us_guaranty` on L1 of 200 with all conditions true and `documented_in_loan_file` not recorded. Output: `LLIM-EXCLUSION-US-GUARANTY = unable_to_determine`, `LLIM-TOTAL-INCLUSIONS = not_satisfied`, `LLIM-LIMIT = satisfied`, result Non-Compliant. Probe P3b: loan L1 with `in_total=false`, a `loan_sale` claim on its full 500 with `sold_without_recourse` not recorded: `LLIM-TOTAL-INCLUSIONS = not_satisfied`, result Non-Compliant.
- Fix: Specification: in LLIM-TOTAL-INCLUSIONS, LLIM-PURCHASED-INTERESTS and LLIM-RELATED-DESIGNATION, `not_satisfied` needs a file total that is short after the subtraction of each exclusion that is `satisfied` or `unable_to_determine`. When the shortfall depends on a claim that is `unable_to_determine`, the outcome is `unable_to_determine`. Write the method (the fact `in_total` and the comparison of sums) in the specification; see the issue "LLIM-TOTAL-INCLUSIONS". Then `rules.py` (`Level`, `_count`, `_held`) and two tests.

### LLIM-F04 LLIM-MERGER-ADVANCE not_satisfied gives Non-Compliant when the total is within the limit

- Severity / dimension / confidence: S1 / B and C / confirmed (probe). The input of the probe contradicts itself, so this is the weakest S1.
- Regulation: 12 CFR 614.4360(b)(3), `12-cfr-614-4360.xml`: "A loan that exceeds the lending and leasing limit as a result of the consolidation of the debt of two or more borrowers ... Such a loan may be extended or renewed ..." The paragraph is a permission for a loan that exceeds the limit. 614.4353 is not broken when the total is within the limit.
- Repository: `specs/regimes/llim.md:417-420`; `rules.py:437-468` (`_merger` does not read the total); `rules.py:631-632` (each `not_satisfied` gives Non-Compliant); `tests/test_llim_evaluator.py:469-472` (the tests expect `not_satisfied` with a total of 600 against a limit of 1500).
- What is wrong: LLIM-MERGER-ADVANCE is a permission, like the exclusion rules. When its conditions fail, the effect in the text is that the permission is not available, so 614.4353 decides. The evaluator makes the failed permission a violation by itself. The deferred issue "Failed exception or exclusion claim" records the same defect for 614.4358(b) and 614.4359(a)(1)(ii). It does not name the merger rule.
- Evidence: probe P21 (`p2.py`). Input: base case with `excess_from_merger_or_acquisition=true`, `merger_or_acquisition_date="2025-06-15"`, `extension_or_renewal=false`, advances 110 against 100, 100, 100. Output: `LLIM-LIMIT = satisfied` (total 600, limit 1500), `LLIM-MERGER-ADVANCE = not_satisfied`, result Non-Compliant.
- Fix: Specification: LLIM-MERGER-ADVANCE is `does_not_apply` when the total is not over the limit without it (or `unable_to_determine` when the case records a merger excess and the evaluator finds none). State the compliance result of a failed permission rule: see the review of "Failed exception or exclusion claim". Then `rules.py` (`evaluate_llim`, the mapping at `:631`) and the tests of `MergerAdvanceTests`.

### LLIM-F05 LLIM-LIMIT is satisfied when the loans of a related borrower are not recorded

- Severity / dimension / confidence: S1 (rule outcome; the compliance result is Potential Issue from another rule) / C / confirmed (probe).
- Regulation: 12 CFR 614.4359(a)(1)(i), `12-cfr-614-4359.xml`: "The borrower has primary or secondary liability on a loan made to the related borrower." 12 CFR 614.4358(a)(3): "Loans attributed to a borrower in accordance with § 614.4359."
- Repository: `rules.py:369-374` (a related borrower with no recorded `loans` adds to `raising` only when control or interdependence is not ruled out); `specs/regimes/llim.md:389` ("all facts that can raise the total are recorded").
- What is wrong: the code and the specification differ, and the regulation agrees with the specification. When the list of loans of a related borrower is not recorded, the liability of the borrower on those loans is not known. LLIM-ATTRIBUTION-LIABILITY says so. LLIM-LIMIT ignores it and says `satisfied`, and the summary says `all_amounts_recorded: true`.
- Evidence: probe P2 (`p1.py`). Input: base case with one related borrower with all control and interdependence facts recorded as absent and `loans` not recorded. Output: `LLIM-ATTRIBUTION-LIABILITY = unable_to_determine` (missing `loans`), `LLIM-RELATED-DESIGNATION = unable_to_determine`, `LLIM-LIMIT = satisfied`, `possible_total: 600`, `all_amounts_recorded: true`, result Potential Issue.
- Fix: No change of the specification. `rules.py:371`: add `loans` to `raising` for each related borrower with no recorded list. Add the case to `LimitTests.test_unable_to_determine` in `tests/test_llim_evaluator.py`.

### LLIM-F06 LLIM-RELATED-DESIGNATION is satisfied when the attributed amount is not recorded

- Severity / dimension / confidence: S1 (rule outcome; the compliance result is Potential Issue from LLIM-LIMIT) / C / confirmed (probe).
- Regulation: 12 CFR 614.4359(a)(1)(i): "The amount of such loan attributable to the borrower is limited to the amount of the borrower's liability." 12 CFR 614.4359(b): "... designating loans to a related borrower that are combined with the borrower's loan and attributed to the borrower to ensure that loans to the borrower are within the lending and leasing limits."
- Repository: `specs/regimes/llim.md:231` (`unable_to_determine`: "the designation or the attributed amount is not recorded"); `rules.py:296-297` (no `liability_amount`: the recorded amount is 0), `:385-388` (`attributed.hold(loan, recorded)` needs nothing for 0), `:412-427`.
- What is wrong: the borrower is liable on a related loan and the amount of the liability is not recorded. The attributed amount is not known, so the evaluator cannot say that the file total holds it. It says `satisfied`.
- Evidence: probe P31 (`p2.py`). Input: base case (file total 600, which holds no attributed amount) with a related loan R1 of 300, `borrower_liable=true`, no `liability_amount`, `designated_related=true`, `in_total=true`. Output: `LLIM-ATTRIBUTION-LIABILITY = applies`, `LLIM-RELATED-DESIGNATION = satisfied`, `LLIM-LIMIT = unable_to_determine` (missing `liability_amount`).
- Fix: No change of the specification. `rules.py`: give `liability_amount` (and each other fact of `why` in `_attributed`) to `attributed.gaps`. Add a test to `DesignationTests.test_unable_to_determine`.

### LLIM-F07 LLIM-MERGER-ADVANCE does not test the end of the extension period

- Severity / dimension / confidence: S1 / B / likely (the reading is for counsel; the code and the schema are confirmed by reading).
- Regulation: 12 CFR 614.4360(b)(3), `12-cfr-614-4360.xml`: "Such a loan may be extended or renewed, for a period not to exceed 1 year from the date of such merger or acquisition, during which period the institution may advance and/or readvance funds not to exceed the greater of:"
- Repository: `specs/regimes/llim.md:418` ("its date is not more than 1 year after the merger or acquisition"); `rules.py:446-451`; `compliance_mcp/llim/pack/input.schema.json:128` (the case has `extension_or_renewal` and no end date of the extension).
- What is wrong: in the text, the period of the extension or renewal ends not later than 1 year after the merger or acquisition. The specification tests only that the transaction date is in that year. A renewal made 11 months after the merger with a term of 5 years gets `satisfied`. Then LLIM-LIMIT is `review_required` in place of `not_satisfied` and LLIM-VIOLATION-PLAN is `does_not_apply`. The issue "Extension after a merger" does not record this reading.
- Evidence: comparison of the text with the specification and the schema. Probe P6 (`p1.py`) shows the effect of `satisfied`: `LLIM-LIMIT = review_required` with a total of 2500 against 1500.
- Fix: Specification: add the fact "end date of the extension or renewal" to LLIM-MERGER-ADVANCE. `satisfied` needs an end date not later than 1 year after the merger or acquisition; `not_satisfied` when it is later; `unable_to_determine` when it is not recorded. Record the reading in the issue "Extension after a merger" as a question for counsel. Then `input.schema.json` (new date field), `rules.py` (`_merger`), tests, and a field entry in the catalog.

### LLIM-F08 12 CFR 614.4361 (transition) is not pinned, and the specification denies what it permits

- Severity / dimension / confidence: S2 / A and B / confirmed against the fetched text (eCFR, date 2026-12-07; not a pinned source). The effect on the outcome is a question for counsel.
- Regulation: 12 CFR 614.4361 (fetched): "(a) A loan (not including a commitment) made or attributed to a borrower prior to the effective date of this subpart, which does not comply with the limits contained in this subpart, will not be considered a violation of the lending and leasing limits during the existing contract terms of such loans. A new loan must conform with the rules set forth in this subpart." and "(b) A commitment made prior to the effective date of these regulations which exceeds the lending and leasing limit may be funded to the full extent of the legal commitment. Any advances that exceed the lending and leasing limit are subject to the provisions prescribed in § 614.4360." Pinned: 614.4360(a), "except loans that are grandfathered under the provisions of § 614.4361".
- Repository: `specs/regimes/llim.md:32` ("No loan is excepted as grandfathered, because 12 CFR 614.4361 is not pinned. An advance on an earlier commitment that takes the total over the limit is `not_satisfied`."); issue "Grandfathered loans" (applied, decided without the text); `compliance_mcp/llim/pack/manifest.yaml` (no source for 614.4361); `compliance_mcp/llim/regime.yaml:5` (the scope note does not state this limit).
- What is wrong: the decision was made without the text. The text supports one half of it: a new loan must conform, so an old amount stays in the total of a new loan. The text is against the other half: paragraph (b) says that a commitment made before the effective date "may be funded to the full extent". The evaluator gives `not_satisfied` and Non-Compliant for such an advance. Which loans are "prior to the effective date" in 2026 is not verified (the section has no amendment note after 1999; from knowledge, the 15 percent limit is from the 2011 amendment). The case has no fact for the date of the commitment.
- Evidence: comparison. The schema (`input.schema.json`) has no fact for a commitment before the effective date, so no probe can make the exception.
- Fix: Pin 614.4361 (`compliance_mcp/llim/pack/sources/`, `manifest.yaml`, `builders/sources.yaml`). Specification: replace the term at `:32`. Add to LLIM-LIMIT an authority from 614.4361(b) and the outcome `review_required` when the case records that the advance is on a commitment made before the effective date. Keep old loans in the total, with a quote of 614.4361(a) ("A new loan must conform"). Ask counsel which effective date applies. Update the issue "Grandfathered loans". Then schema, `rules.py`, tests, catalog, and the scope note.

### LLIM-F09 The abundance of caution exception is not limited to a guarantee

- Severity / dimension / confidence: S2 / B and C / likely.
- Regulation: 12 CFR 614.4359(a)(1)(ii), `12-cfr-614-4359.xml`: "This section does not require attribution of a guarantee taken out of an abundance of caution." Table 1 of 614.4359(c): "Borrower's liability is taken out of an abundance of caution".
- Repository: `specs/regimes/llim.md:134-139` and `:154-158` (the exception is read "for that liability"); `rules.py:228-239` (`_abundance` and `_liability` read `borrower_liable` and the claim); `input.schema.json:84-86` (one fact for "primary or secondary liability"; no fact for the kind of liability); `prompts/llim.md:50` ("The abundance of caution exception concerns the liability of the borrower").
- What is wrong: paragraph (a)(1)(ii) excepts "a guarantee". The specification and the code accept the exception for each liability, also that of a co-maker. The case cannot say that the liability is a guarantee. The table uses the wider word "liability", so the text is not uniform; the specification follows paragraph (a) in all other places (issue "Attribution table and text differ").
- Evidence: probe P5 (`p1.py`). Input: a related loan of 2000 with `borrower_liable=true`, `liability_amount=300`, the claim and both documentation facts true. Output: `LLIM-ABUNDANCE-OF-CAUTION = satisfied`, `LLIM-ATTRIBUTION-LIABILITY = does_not_apply`, total 600, result Compliant. No fact of the case says that the liability is a guarantee.
- Fix: Specification: LLIM-ABUNDANCE-OF-CAUTION is `satisfied` only when the case records that the liability is a guarantee; `not_satisfied` when it records another kind; `unable_to_determine` when the kind is not recorded. Add the first sentence of (a)(1)(ii) as a quote. Then schema (kind of liability), `rules.py`, tests, catalog field, and `prompts/llim.md:50` ("concerns a guarantee of the borrower").

### LLIM-F10 The definitions of loan and commitment are not held

- Severity / dimension / confidence: S2 / A / likely.
- Regulation: 12 CFR 614.4350(c), `12-cfr-614-4350.xml`: "The term “loan” includes loans and leases outstanding, obligated but undisbursed commitments to lend or lease, contracts of sale, notes receivable, other similar obligations, guarantees, and all types of leases." 614.4350(b): "Commitment means a legally binding obligation to extend credit, enter into lease financing, purchase or participate in loans or leases, or pay the obligation of another, which becomes effective at the time such commitment is made."
- Repository: `specs/regimes/llim.md:30` ("A loan includes a lease and a commitment."); `:97-101` (LLIM-TOTAL-INCLUSIONS names principal, lease balance, undisbursed commitment and charged-off amounts); `input.schema.json:25-37` (`borrower_loans` with "Unpaid principal of a loan or balance of a lease"); `catalog/llim.yaml:166-167`.
- What is wrong: the total of 614.4358(a)(1) is of "loans" as 614.4350 defines them. No requirement, issue entry or Out of scope line holds contracts of sale, notes receivable, other similar obligations, guarantees that the institution gives, or a commitment to pay the obligation of another (for example a standby letter of credit). A file that leaves these out gets `satisfied`. 614.4350(b) is quoted in no requirement.
- Evidence: comparison of the text with the specification, the schema and the catalog.
- Fix: Specification: put the two definitions in the terms of the Scope and add the sentence of 614.4350(c) as a second authority of LLIM-TOTAL-INCLUSIONS. Then the description of `borrower_loans` in `input.schema.json` and the `why` of `borrower_loans` and `undisbursed_commitment` in the catalog. No change of the logic.

### LLIM-F11 LLIM-RELATED-DESIGNATION tests inclusion in the total with no authority for it

- Severity / dimension / confidence: S3 / B / confirmed (text).
- Regulation: 12 CFR 614.4358(a)(3), `12-cfr-614-4358.xml`: "Loans attributed to a borrower in accordance with § 614.4359." 12 CFR 614.4359(a) lead-in: "loans to a related borrower shall be combined with loans outstanding to the borrower and attributed to the borrower when any one of the following three conditions exist". The only authority of the requirement is 614.4359(b), which requires "provisions for appropriately designating" these loans.
- Repository: `specs/regimes/llim.md:224-241`; `catalog/llim.yaml:67-74` (cite 12 CFR 614.4359(b) only).
- What is wrong: the outcome `not_satisfied` for "is not in the total" rests on 614.4358(a)(3). No requirement cites that paragraph. Paragraph (b) is a duty of the institution to make provisions. The specification reads it as a test of each loan and does not record that reading.
- Evidence: comparison.
- Fix: Specification: add 614.4358(a)(3) (and the lead-in of 614.4359(a)) as authorities of LLIM-RELATED-DESIGNATION. Record in the issue file that the per-loan reading of 614.4359(b) is the reading of the specification. Export the authorities; the catalog cite follows (`tests/test_llim_evaluator.py:545-549` checks it).

### LLIM-F12 The transaction kind `purchase` is not supported by the quote of LLIM-COVERAGE

- Severity / dimension / confidence: S3 / B / confirmed (text).
- Regulation: 614.4350(c), the quoted sentence: "An institution “makes a loan or lease” when it enters into a commitment to lend or lease, advances new funds, substitutes a different borrower or lessee ..., or where any other person's liability is added". A purchase is not in this sentence. It is in the first sentence of (c) ("or is purchased from or discounted for another lender. This includes participation interests.") and in (b) ("purchase or participate in loans or leases").
- Repository: `specs/regimes/llim.md:56` ("or a purchase of a loan or interest") and `:68-69`; `input.schema.json:18`.
- What is wrong: the rule has a condition that its quoted text does not have. The reading is supported by other words of the same section, which are not quoted.
- Evidence: comparison.
- Fix: Specification: add the first sentence of 614.4350(c) or 614.4350(b) as an authority of LLIM-COVERAGE. Export the authorities.

### LLIM-F13 Terms that the regulation defines are recorded as bare facts

- Severity / dimension / confidence: S3 / D / confirmed (text).
- Regulation: 614.4359(a)(2)(i): "gross receipts include, but are not limited to, revenues, intercompany loans, dividends and capital contributions." 614.4359(a)(2)(ii): commingled "if they cannot be separated without materially impacting the economic survival of the individual operations and their ability to repay their loans." 614.4359(a)(3)(ii)(A): "A common directorate is deemed to exist when a majority of the directors ... also serves the other borrower in a like capacity. A common management is deemed to exist if any employee of the borrower holds the position of chief executive officer, chief operating officer, chief financial officer, or an equivalent position". 614.4359(a)(3)(ii)(C): "through the provisions of management placement or marketing agreements, or providing services such as insurance carrier or bookkeeping". 614.4358(b)(1): "performance guaranty or surety".
- Repository: `input.schema.json:63-71` (the booleans have no description); `catalog/llim.yaml:192-197` and `:202-209` ("Record whether assets or operations of the two borrowers are commingled.", "Record whether the borrower and the related borrower have common management."); `specs/regimes/llim.md:175-179` (the sentence on gross receipts is not in the requirement).
- What is wrong: "commingled", "common directorate", "common management", "controlling influence" and "gross receipts" are used without their regulatory definition in the schema and in the wording for the person who records the fact. A person can record the common meaning of the word. The sentence on gross receipts is in no requirement.
- Evidence: comparison.
- Fix: Specification: add the sentence on gross receipts to LLIM-ATTRIBUTION-INTERDEPENDENCE. Schema: add a `description` with the defining words to each of these fields. Catalog: put the test in each `why` (limit of 20 words, `tests/test_llim_evaluator.py:554`).

### LLIM-F14 The scope note, the prompt and Out of scope do not state the real limits of the evaluator

- Severity / dimension / confidence: S3 / A and D / confirmed (text and fetched text).
- Regulation: 12 CFR 614.4362 (fetched, not pinned): "The board of directors of each title I, II, and III System institution must adopt and ensure implementation of a written policy to effectively measure, limit and monitor exposures to concentration risks ..." and "(b)(1) At a minimum, the quantitative methods included in the policy must measure and limit identified exposures ... emanating from: (i) A single borrower;". Also 614.4361 (LLIM-F08).
- Repository: `compliance_mcp/llim/regime.yaml:5` (`scope_note`); `prompts/llim.md:42`; `specs/regimes/llim.md:31` ("The institution of this demonstration sets no lower internal hold limit.") and `:45` ("A stricter limit of the institution. The pack has no policy source."); issue "Institution limits" ("the pinned sections set no internal limit").
- What is wrong: the scope note names three limits. The evaluator has more: it gives no grandfather exception (614.4361), it does not test a single-borrower limit of the board policy that 614.4362 requires, and it reads the conditions of 614.4345, section 1.7(b) and 614.4150 as recorded facts. The Out of scope line on a stricter limit does not name 614.4362, which is a section of the same subpart. An examiner will ask for it.
- Evidence: comparison.
- Fix: Specification: name 614.4362 in the Out of scope line and in the issue "Institution limits" (pin it if the owner wants a policy requirement with mark P or S later). Then `regime.yaml` `scope_note` and the last bullet of the Purpose of `prompts/llim.md` (through `python3 -m builders.build body --domain llim`): add "apply a transition exception for an old loan or commitment, or test a limit of the institution's own policy".

### LLIM-F15 A recorded fact is reported as a missing fact

- Severity / dimension / confidence: S3 / D / confirmed (probe).
- Regulation: none; the wording is that of the record. The examiner paragraph takes its "missing:" list from these entries (`compliance_common/templates/examiner.py:72-85`).
- Repository: `rules.py:75-76` and `:475` (`loan_date` when the pack has no values for the date), `:473` (`limit_base_as_of_date` when the date is wrong), `:494` (`violation_identified` when the case records `false` and LLIM-LIMIT is not `satisfied`), `:505` and `:510` (`violation_plan_in_loan_file`, `violation_plan_has_specific_actions` recorded as `false` before the 90 days end), `:408` (`purchased_interests` recorded as an empty list).
- What is wrong: the record says "missing" for a fact that the case holds. The reader is told to record a fact that is recorded. The true condition is a conflict, a wrong value, or a duty that is not yet due.
- Evidence: probes P13, P16, P34, P11, P35 (`p2.py`). P13: `loan_date="2020-06-15"` recorded; missing fact `loan_date`, "needed for LLIM-LIMIT". P34: `violation_identified=false` recorded, total 2500 over 1500; missing fact `violation_identified`. P11: plan not in the file 19 days after the identification; missing fact `violation_plan_in_loan_file`.
- Fix: Evaluator: give these entries a reason that states the condition ("recorded value conflicts with LLIM-LIMIT", "the 90 days end on <date>", "no pack values for this date of the loan"). The field `reason` of `missing_facts` exists (`rules.py:574`). Add one test for each reason. No change of outcomes.

### LLIM-F16 Pack values: wrong source type, start date and numbers in the messages

- Severity / dimension / confidence: S4 / C / confirmed.
- Regulation: 614.4353 (15 percent), 614.4359 (50, 25, 50 percent), 614.4360 (1 year, 110 percent, 90 days).
- Repository: `compliance_mcp/llim/pack/thresholds.yaml:2` (`source_type: institution_policy`, while `authority_note` says "Each value is regulatory"; the packs of `mla`, `respa` and `fcra` use `regulatory_values`); `thresholds.yaml:7` (`effective_start: '2021-10-01'`); `rules.py:534` and `:536` ("15 percent" and "90 days" are fixed in the messages, while the comparison reads the pack).
- What is wrong: the label contradicts the note. The start date is the publication date in the last amendment note of 614.4351. The eCFR version list shows the versions of 614.4351 on 2021-10-01, 2021-12-02 and 2022-01-01, and that amendment did not change one of these values. A changed pack value will not change the two messages.
- Evidence: reading; fetched version list.
- Fix: `thresholds.yaml`: `source_type: regulatory_values` (the pack is under change control). Build the two messages from the pack values, or keep them and add a test that compares them with the pack. See the review of "Date of the pack values".

### LLIM-F17 Boundaries and rules of the specification that no test exercises

- Severity / dimension / confidence: S4 / E / confirmed (reading of `tests/test_llim_evaluator.py`).
- Regulation: as cited in the specification.
- Repository: `tests/test_llim_evaluator.py`.
- What is wrong: these have no test:
  - the review date equal to the last of the 90 days with no plan (probe P53 gives `unable_to_determine`, which is right);
  - the rule of `specs/regimes/llim.md:33` (the smaller of the liability and the loan amount minus the excluded portion; probe P51 gives 700, which is right);
  - the rules of `:36` for more than one related borrower, loan or claim (probe P52);
  - a claim on the new amount (`loan_id: new`), on a purchased interest and on a related loan; a claim that is more than its item;
  - a charged-off amount that is partly not legally collectible;
  - the outcome of LLIM-LIMIT when the loans of a related borrower are not recorded (LLIM-F05) and of LLIM-RELATED-DESIGNATION when the liability amount is not recorded (LLIM-F06);
  - a merger on 29 February (probes P40 and P40b: 2025-02-28 is in the year, 2025-03-01 is not).
  The base case has a file total of 5000 against a limit of 1500 (LLIM-F01). No test expects an answer that the pinned text contradicts, with the exceptions of LLIM-F01 (`:425`) and LLIM-F04 (`:469-472`).
- Evidence: reading and the named probes.
- Fix: add these tests to `tests/test_llim_evaluator.py`.

### LLIM-F18 A plan dated before the identification of the violation is satisfied

- Severity / dimension / confidence: S4 / C / confirmed (probe).
- Regulation: 614.4360(c): "within 90 days of the identification of the violation, the institution must develop a written plan".
- Repository: `rules.py:506-508`; `specs/regimes/llim.md:443`.
- What is wrong: the evaluator tests only that the plan is not dated after the 90 days. A plan dated 14 months before the identification is `satisfied`. The two dates conflict, or the plan is for another violation.
- Evidence: probe P12 (`p2.py`). Input: identified 2026-03-21, `violation_plan_date="2025-01-01"`. Output: `LLIM-VIOLATION-PLAN = satisfied`.
- Fix: Specification: a plan date before the identification date is `unable_to_determine` (the dates conflict). Then `rules.py` and one test.

## Known issues review

| Heading | Class | Comment |
| --- | --- | --- |
| No consumer purpose exemption | 2 | Answerable: 614.4353 and 614.4350(c) ("any extension of, or commitment to extend, credit authorized under the Act") have no purpose condition. The specification says so. Close it. |
| Exemptions from 12 CFR 615.5090 | 2 | Answerable from the fetched text: 615.5090 ("such loan shall be withdrawn from collateral until the cause of ineligibility is remedied") is the collateral treatment by the bank after closing. Add one Out of scope line and close it. |
| Advance on an earlier commitment | 2 | Answerable from the pinned text: the lead-in of 614.4360(b) calls the loan of (b)(2) "a loan that violates the lending and leasing limit", and (c) requires a plan for all violations except (b)(3). So `not_satisfied` follows the text. The exception is a commitment before the effective date (614.4361(b), LLIM-F08). |
| Extension after a merger | 1 | A question for counsel: does (b)(3) displace 614.4353, which year is "the prior calendar year", and is the cap for all advances of the period. Add the question of LLIM-F07 (end of the period). |
| Market value decline of United States obligations | 2 | Answerable: the sentence starts with a decline after the loan is made. It is in the Out of scope line "Compliance after the date of the loan". Close it. |
| Compliance at all times after the loan | 2 | Decided by the Out of scope section. Keep one exception: the plan of 614.4360(c), see LLIM-F02. |
| Guaranty agreements | 2 | Answerable from the fetched text: 614.4345 is one sentence ("Guaranty agreements under which a percentage of the risk associated with specific loans is assumed may be entered into by or among System banks and associations."). Pin it and put its words in the description of `agreement_under_614_4345`. It covers banks and associations, not each System institution. |
| Excluded borrowers | 1 | Stays open. Section 1.7(b) and subpart P are not pinned. An association seldom lends to such a borrower. The recorded fact is enough for the demonstration. |
| Underwriting standards | 1 | Stays open. The standards of 614.4150 are those of the institution. The recorded analysis is the right fact. |
| Look-through notes and bank limits | 1 | Decided by the owner (out of scope). The status can be `applied`. |
| Content of the limit base | 1 | Out of scope by design. The line is in the specification. |
| Attribution table and text differ | 1 | A question for counsel. Note that the reading matters for LLIM-F09 (the table says "liability", paragraph (a)(1)(ii) says "guarantee") and for LLIM-F13 (the definition of commingled). |
| FCA administrative action | 2 | Answerable: 614.4360(e) is not a duty of the institution. Add it to Out of scope and close it. |
| LLIM-COVERAGE | 3 | The code and the specification differ. Add "or of borrower" to `unable_to_determine` in `specs/regimes/llim.md:58` and increase the revision. |
| LLIM-TOTAL-INCLUSIONS | 3 | The specification leads, and it gives no method. The method of the code has the defects of LLIM-F01 and LLIM-F03. Write the method in the specification. |
| Charged-off amount with no recorded collectibility | 2 | Answerable from 614.4358(a)(1): the amount stays in the total "except to the extent that such amounts are not legally collectible". With no recorded uncollectible amount, the full charged-off amount stays. The code does this. Write it in the specification. |
| Purchase with no purchased interest | 3 | Probe P35: LLIM-PURCHASED-INTERESTS is `unable_to_determine` (the list "conflicts") and LLIM-LIMIT is `satisfied` on the same facts. Decide in the specification: the new amount holds the purchased amount (then `does_not_apply`), or the list is needed (then LLIM-LIMIT is `unable_to_determine` too). |
| More than one exclusion claim on one loan | 3 | Probe P50: one loan of 2000, a guaranteed portion of 400 and a sold interest of 400, both `satisfied`. The evaluator subtracts 400, the total is 1600, LLIM-LIMIT is `not_satisfied` and the result is Non-Compliant. 614.4358(b) excludes "Any loan or portion of a loan" under each paragraph, so separate portions give 1200, which is within 1500. Let a claim state that its portion is separate, or give `unable_to_determine` when the sum of the claims changes the result. |
| Failed exception or exclusion claim | 3 | Probes P7 and P8: a claim with a failed condition gives Non-Compliant while the amount is in the total and the total is within the limit. 614.4358(b) says "may be excluded". A failed claim breaks no duty. The duty that can be broken is LLIM-TOTAL-INCLUSIONS (the file left the amount out) or LLIM-LIMIT. Change the compliance result for a failed permission rule alone to Potential Issue, or the outcome to `does_not_apply` with the reason. LLIM-F04 is the same defect for the merger rule. |
| Date of the pack values | 2 | Answerable: the values are from 614.4353 (last amended 76 FR 29997, 2011), 614.4359 and 614.4360 (1999). The 2021 amendment of 614.4351 changed none of them. For a loan before the start date, the record names `loan_date` as missing though it is recorded (LLIM-F15). See LLIM-F16. |

## Narrative facts

1. Rule messages: 18 of 18 are one fixed sentence that restates the rule for each outcome (`rules.py:518-537`, used at `:569` with no value or threshold). None varies with the facts. Example from probe `p4.py` for a total of 2500 against a limit of 1500: "Requirement: LLIM-LIMIT, 12 CFR 614.4353; 12 CFR 614.4360(a); 12 CFR 614.4360(d): The total of the borrower must not exceed 15 percent of the limit base on the loan date. Condition: The total of the borrower must not exceed 15 percent of the limit base. Basis: Not satisfied: the facts break the rule." The Condition repeats the Requirement. The total, the limit and the base are only in `llim_evaluation`. Seven messages state a permission (six with "can be excluded", one with "can be extended"), so a `not_satisfied` Condition for them reads as a permission.
2. Longest cite lists in the catalog: LLIM-ATTRIBUTION-CONTROL (5 cites), LLIM-EXCLUSION-LEASE-SALE (5 cites), then four rules with 3 cites each: LLIM-COVERAGE, LLIM-EXCLUSION-LOAN-SALE, LLIM-LIMIT and LLIM-MERGER-ADVANCE. The cite of LLIM-LIMIT has 614.4360(d) (leases) also for a loan.
3. Long `requirement` sentences: none explains the regulation at length. The longest are LLIM-MERGER-ADVANCE (21 words), LLIM-RELATED-DESIGNATION (20), LLIM-COVERAGE (19) and LLIM-EXCLUSION-US-GUARANTY (19). The opposite problem exists: the wording leaves out definitions (LLIM-F13).
4. The examiner Basis sentence "Not satisfied: the facts break the rule." is used for a failed exclusion claim, where no rule of the text is broken (issue "Failed exception or exclusion claim").

## Proposed plan steps

Checks used below: (S) `.venv/bin/python scripts/check_regime_spec.py llim`; (T) `PYTHONPATH=tests .venv/bin/python scripts/trace_spec.py llim`; (U) `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_llim_evaluator`; (P) `python3 -m builders.build verify-prompts`.

1. Pin 12 CFR 614.4361, 614.4362 and 614.4345. Findings LLIM-F08, LLIM-F14; issue "Guaranty agreements". Files: `compliance_mcp/llim/pack/sources/` (three new files), `compliance_mcp/llim/pack/manifest.yaml`, `builders/sources.yaml`. Check: (S).
2. Specification, inclusion method and file total. LLIM-F01, LLIM-F03; issues "LLIM-TOTAL-INCLUSIONS", "Charged-off amount with no recorded collectibility", "Purchase with no purchased interest". Files: `specs/regimes/llim.md` (revision 3), `specs/regimes/issues/llim.md`. Check: (S).
3. Specification, coverage and violation plan. LLIM-F02, LLIM-F12, LLIM-F18; issue "LLIM-COVERAGE". Files: `specs/regimes/llim.md`, `specs/regimes/issues/llim.md`. Check: (S).
4. Specification, permission rules. LLIM-F04; issues "Failed exception or exclusion claim", "More than one exclusion claim on one loan". State the compliance result of a failed permission rule and the rule for separate portions. Files: the same two. Check: (S).
5. Specification, merger period and transition. LLIM-F07, LLIM-F08; issues "Extension after a merger", "Grandfathered loans". Files: the same two. Check: (S).
6. Specification, authorities and definitions. LLIM-F09, LLIM-F10, LLIM-F11, LLIM-F13, LLIM-F14; close the class 2 issues with their answers and add the Out of scope lines. Then `scripts/check_regime_spec.py --export llim`. Files: `specs/regimes/llim.md`, `specs/regimes/issues/llim.md`, `compliance_mcp/llim/pack/authorities.yaml`, `specs/regimes/README.md` (count of deferred issues). Check: (S) with `--current`.
7. Evaluator, unrecorded related loans and liability amount. LLIM-F05, LLIM-F06. Files: `compliance_mcp/llim/rules.py`, `tests/test_llim_evaluator.py`. Check: (U) with the new tests `test_unrecorded_related_loans_block_the_limit` and `test_unrecorded_liability_amount_blocks_the_designation`.
8. Evaluator, file total. LLIM-F01, LLIM-F03. Change the base case of the tests to `total_in_file=600`. Files: `rules.py`, `tests/test_llim_evaluator.py`. Check: (U), (T).
9. Evaluator, coverage gate and plan dates. LLIM-F02, LLIM-F18. Files: `rules.py`, `tests/test_llim_evaluator.py`, `tests/fixtures/regimes/llim.json` if the fixture changes. Check: (U), (T).
10. Evaluator, permission rules and the compliance result. LLIM-F04 and the two class 3 issues of step 4. Files: `rules.py`, `compliance_mcp/llim/pack/input.schema.json` (fact for a separate portion), `tests/test_llim_evaluator.py`. Check: (U), (T).
11. Evaluator and schema, new facts. LLIM-F07 (end date of the extension), LLIM-F08 (commitment before the effective date), LLIM-F09 (kind of liability). Files: `input.schema.json`, `rules.py`, `tests/test_llim_evaluator.py`, `sample_loan.json` only if a new fact is required. Check: (U), (T).
12. Evaluator, reasons of missing facts and pack label. LLIM-F15, LLIM-F16. Files: `rules.py`, `compliance_mcp/llim/pack/thresholds.yaml`, `tests/test_llim_evaluator.py`. Check: (U).
13. Tests, boundaries. LLIM-F17. File: `tests/test_llim_evaluator.py`. Check: (U).
14. Schema descriptions and catalog. LLIM-F10, LLIM-F13 and the field entries of the new facts of steps 10 and 11. Files: `input.schema.json`, `compliance_common/templates/catalog/llim.yaml`. Check: (U) (`test_each_fact_of_the_input_has_a_field_entry`, `test_the_catalog_follows_the_specification`), (T).
15. Scope note and prompt. LLIM-F09 (terminology line), LLIM-F14, LLIM-F02 (coverage sentence). Files: `compliance_mcp/llim/regime.yaml`, the prompt body through `python3 -m builders.build body --domain llim --file <body file>`, `prompts/llim.md`. Check: (P).
16. Narrative tightening (optional, with the suite-wide work): build the messages of LLIM-LIMIT, LLIM-LIMIT-BASE, LLIM-TOTAL-INCLUSIONS, LLIM-MERGER-ADVANCE and LLIM-VIOLATION-PLAN from the figures of the record. Files: `rules.py`, `tests/test_llim_evaluator.py`. Check: (U), (T).

Steps 1, 6, 10, 11, 12 and 14 touch the rule pack, which is under change control (`YBS_CHANGE_CONTROL.md`).
