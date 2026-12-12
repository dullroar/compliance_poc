---
gist: "Read me when: you work on a finding of the regulation audit of the regime `terr` (2026-12-11), or you review what the audit found."
---

> Audit record of 2026-12-11, model Claude Fable 5.2 at high effort, read-only. It is the reading of a model, not a legal review. `<audit work folder>` is the work folder of the auditor: the probe scripts and the fetched regulation text are not kept in the repository. Each probe input and output that a finding needs is in the finding. The brief of the audit is [audit-brief.md](../audit-brief.md).

# Audit: terr (Loans and chartered territory), specification revision 3
Auditor: Claude Fable 5.2, effort high, 2026-12-11. Method: brief of 2026-12-11.

## Verdict

NEEDS WORK. 13 findings: S1 1, S2 1, S3 8, S4 3. No deferred issue is in class 3.

The three that matter most:

- TERR-F01 (S1). A recorded "notice not given" or "concurrence not given" gives `not_satisfied` and Non-Compliant when the loan is not made yet (date of the loan after the date of the review, or not recorded). 614.4070(b) and (c)(1) make notice and concurrence conditions of the financing. Before the financing there is no breach. The same state gives `unable_to_determine` when the file records it as a planned date.
- TERR-F02 (S2). 12 CFR 616.6200 lets a System institution make leases outside its chartered territory. The specification, the issue file and the "Out of scope" section do not name leases. The input cannot record a lease.
- TERR-F03 to TERR-F05 (S3). The record names institutions "without timely concurrence" for a rule that does not apply, reports a recorded planned date as a missing date, and does not name a missing institution list in the examiner paragraph of the notice rule.

The reading of each of the nine requirements against paragraphs (a), (b) and (c) is correct for a loan that is made. Each quote is the right sentence and each citation is the right paragraph.

## Checks run

- `.venv/bin/python scripts/check_regime_spec.py terr`: `ok terr: 9 requirements`.
- `PYTHONPATH=tests .venv/bin/python scripts/trace_spec.py terr`: `ok terr: 9 requirements traced (stage code)`. Without `PYTHONPATH=tests` the command of the brief fails, because the test module cannot import `evaluator_contract`. That is an environment fact, not a regime defect.
- `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_terr_evaluator`: 60 tests, OK.
- Probes: `<audit work folder>/probe/terr/probe1.py` and `<audit work folder>/probe/terr/probe2.py` (21 cases, the two renderers, the catalog globs). Results are in the findings.
- Currency of the pin. eCFR (`/api/versioner/v1/full/2026-12-09/...`) returned 503 for each section: not verified against current eCFR text. govinfo, annual edition of title 12 as of 2025-01-01, section 614.4070: paragraphs (a) to (d) are word for word equal to the pin (script comparison, result `True`). The source note is the same: last amendment 76 FR 30250, May 25, 2011. From knowledge, there is no later amendment. The regime has no number that is adjusted each year.
- Sections fetched from govinfo (2025 annual edition, not pinned): 616.6200, 614.4325, 614.4330, 619.9050. Copies are in `<audit work folder>/probe/terr/fetched/`.
- Sample loan: `terr_case` of `sample_loan.json` gives Covered, Compliant (operations wholly within). Its review date is 2024-06-01. The section text was the same on that date (last amended 2011). The row of `docs/suite.md` (line 34) agrees with the `los` fields of the specification.
- I changed no file of the repository. During the audit, `git status` began to show `memory/AGENTS.md` (modified) and `memory/claude-only-testing.md` (new), both written at 08:50:13. No command of this audit writes there. Another process made that change.

## Coverage table

| Paragraph of 12 CFR 614.4070 | Held by |
| --- | --- |
| Heading (kinds of institution) | TERR-COVERAGE |
| (a) operations wholly within the territory, residence of the applicant | TERR-COVERAGE, TERR-WITHIN-TERRITORY |
| (b) sentence 1: headquartered and operating in the territory, operation partly outside, notice to all Farm Credit institutions that provide similar credit | TERR-PARTIAL-NOTICE |
| (b) sentence 1: time of the notice (the text gives none) | issue "Time of notice and concurrence"; see TERR-F06 |
| (b) sentence 2: headquartered outside, operations partly within and partly outside, concurrence | TERR-PARTIAL-CONCURRENCE |
| (c) lead-in: authorized by the policies of the bank and/or association involved | TERR-OUTSIDE-POLICY; issue "Whose policies must authorize the loan" |
| (c) lead-in: no significant shift in loan volume | TERR-OUTSIDE-VOLUME-SHIFT; issue "Significant shift in loan volume" (applied) |
| (c) lead-in: "made and administered in accordance with paragraphs (c)(1) and (c)(2)" | TERR-OUTSIDE-CONCURRENCE, TERR-OUTSIDE-DESIGNATION, TERR-OUTSIDE-MONITORING. Administration after origination: issue "Monitoring of the portfolio" |
| (c)(1) concurrence of all Farm Credit institutions that provide similar credit | TERR-OUTSIDE-CONCURRENCE; issue "Headquarters in the territory and operations wholly outside it" |
| (c)(2) designation | TERR-OUTSIDE-DESIGNATION |
| (c)(2) monitoring of number and volume | TERR-OUTSIDE-MONITORING; issue "Monitoring of the portfolio" |
| (d), (d)(1) purchase of loans from the FDIC, notice to the institution of the headquarters territory | out of scope; issue "Loan purchases from the Federal Deposit Insurance Corporation"; see TERR-F07 |
| (d)(2) additional financing after the purchase | issue "Loan purchases from the Federal Deposit Insurance Corporation" (a loan, so the other rules apply) |
| "eligible" borrower operations (each paragraph) | out of scope; issue "Eligible borrower operations" |
| No form, content or response period for notice and concurrence | issue "Form of notice and concurrence" |
| No definition of chartered territory, headquarters, place of an operation | issue "Territory of the chartered institution" |
| No definition of "similar credit" | GAP (note only, TERR-F13) |
| Not pinned: 12 CFR 616.6200, out-of-territory leasing | GAP (TERR-F02) |
| Not pinned: 12 CFR 614.4325 and 614.4330, purchases, sales and participations | out of scope; issues "Loan participations and loan sales" and "Loan purchases from the Federal Deposit Insurance Corporation" |

## Findings

### TERR-F01 A "not given" record before the loan is made gives Non-Compliant

- Severity / dimension / confidence: S1 / B and C / likely. The behaviour is confirmed by probe. The reading of the text is clear, but counsel decides it.
- Regulation: 12 CFR 614.4070(b), `compliance_mcp/terr/pack/sources/12-cfr-614-4070.xml`: "may finance the operations of a borrower ... provided notice is given to all Farm Credit institutions"; "may lend ... only if the concurrence ... is obtained". (c)(1): "If a loan is made ... the lending institution shall obtain concurrence". Each duty is a condition of the financing. The text has no duty that is due before the loan is made.
- Repository: `specs/regimes/terr.md:32` (planned date gives `unable_to_determine`), `specs/regimes/terr.md:94`, `:114`, `:133` ("recorded as not notified" or "not concurring" gives `not_satisfied`, with no condition on the date of the loan); `compliance_mcp/terr/rules.py:90-95` (`item.get(given) is False` is a failure in all cases); `tests/test_terr_evaluator.py:208` (expects `not_satisfied` with no date of the loan).
- What is wrong: the specification lets the review come before the loan (line 32 and the test at lines 225-227 have a date of the loan after the date of the review). In that state a record of "notice not given yet" is `not_satisfied` and the result is Non-Compliant. The lender has made no loan, so the text permits the state. The specification is also not consistent: the same open state is `unable_to_determine` when the file has `notice_given: true` with a future date, which is the less correct record. The schema has one boolean for "refused" and "not yet asked".
- Evidence (probe1.py, base: ACA, loan, `partly_outside`, headquarters `within`, `review_date` 2026-06-01, `loan_date` 2026-06-15):
  - P1 `[{"id":"I1","notice_given":false}]`: TERR-PARTIAL-NOTICE `not_satisfied`, Covered / Non-Compliant. Paragraph: "Basis: Not satisfied: the facts break the rule."
  - P1b `[{"id":"I1","notice_given":false,"notice_date":"2026-06-10"}]`: `not_satisfied`, Non-Compliant.
  - P1c `[{"id":"I1","notice_given":true,"notice_date":"2026-06-10"}]`: `unable_to_determine`, Potential Issue.
  - P1d as P1 with no `loan_date`: `not_satisfied`, Non-Compliant.
  - P1e `wholly_outside`, each other condition met, `[{"id":"I1","concurrence_given":false}]`: TERR-OUTSIDE-CONCURRENCE `not_satisfied`, Non-Compliant.
- Fix:
  - Specification (`specs/regimes/terr.md`, revision 4; add an issue entry first). In "Terms and order of the rules": a record of "not notified" or "not concurring" is a failure only when the loan is made, that is, the date of the loan is recorded and is not after the date of the review. When the date of the loan is after the date of the review or is not recorded, the condition is open and the rule is `unable_to_determine`. Change the `not_satisfied` and `unable_to_determine` lines of TERR-PARTIAL-NOTICE, TERR-PARTIAL-CONCURRENCE and TERR-OUTSIDE-CONCURRENCE to agree. If the owner wants Non-Compliant to mean "the file is not ready to close", the specification must say that, and the rule message must not say that the facts break the rule.
  - Code (`compliance_mcp/terr/rules.py`, `_institution_failures` and `_approval`): count `given is False` as a failure only when `loan_date` is recorded and is not after `review_date`. In the other case add the gap (`notice_given` or `concurrence_given`, and `loan_date` when it is not recorded).
  - Tests (`tests/test_terr_evaluator.py`): change line 208 to `unable_to_determine`; add a test for P1, P1b and P1e; keep the case with the loan before the review as `not_satisfied`.
  - Catalog and prompt: no change is needed for this finding.

### TERR-F02 Leases have no requirement, no issue entry and no out-of-scope line

- Severity / dimension / confidence: S2 / A / likely. Verified against the govinfo annual edition of 2025-01-01. Not verified against current eCFR text (503).
- Regulation: 12 CFR 616.6200 (not pinned; `<audit work folder>/probe/terr/fetched/gi-2025-616-6200.xml`): "A System institution may make leases outside its chartered territory." The heading of 614.4070 is "Loans and chartered territory".
- Repository: `specs/regimes/terr.md:39-44` (Out of scope: no line for leases); `specs/regimes/issues/terr.md` (no entry); `compliance_mcp/terr/pack/input.schema.json:13` (`transaction_kind` has `loan`, `loan_participation`, `loan_sale`, `loan_purchase`); `compliance_mcp/terr/regime.yaml:5`.
- What is wrong: the suite has leases (the regimes `llim` and `cev` read lease facts). For a lease, the TERR input has no value. A lease recorded as `loan` with operations outside the territory gets the notice or concurrence duties of 614.4070, which 616.6200 does not impose. A lease with no `transaction_kind` gives Unable To Determine. Nothing tells the reader that the regime does not review leases.
- Evidence: comparison of the schema enum and the specification with the fetched section. `grep -i lease` in `specs/regimes/terr.md`, `specs/regimes/issues/terr.md` and `prompts/terr.md` finds nothing.
- Fix (smallest): add an issue entry "Leases" and one "Out of scope" line that names 12 CFR 616.6200 as not pinned; add "leases" to the `scope_note` of `regime.yaml`. Fix (full, preferred for an examiner): pin 616.6200 (`compliance_mcp/terr/pack/sources/`, `pack/manifest.yaml`, `builders/sources.yaml`); add `lease` to the `transaction_kind` enum; add to TERR-COVERAGE the `does_not_apply` case "the transaction is a lease" with the quote of 616.6200 as a second authority; export `authorities.yaml`; add `lease` to `_NOT_COVERED_TRANSACTIONS` in `rules.py`; add a coverage test; change the `why` of `transaction_kind` in the catalog; run `check_regime_spec.py terr` and `trace_spec.py terr`.

### TERR-F03 The summary names institutions "without timely" notice or concurrence for a duty that does not apply

- Severity / dimension / confidence: S3 / C, D and E / confirmed.
- Regulation: 614.4070(b) sentence 1 requires notice only ("provided notice is given"). 614.4070(c)(1) requires concurrence only. No paragraph requires both from one institution.
- Repository: `compliance_mcp/terr/rules.py:185-192` (both lists are computed for every covered case); `prompts/terr.md:37` ("When the record names institutions without a timely notice or concurrence, name them"); `tests/test_terr_evaluator.py:142-146` (expects `institutions_without_timely_concurrence == ["I2"]` in a case where only notice is a duty).
- What is wrong: `terr_evaluation` is in the record that the narrator restates. It lists an institution as without timely concurrence when TERR-PARTIAL-CONCURRENCE is `does_not_apply`, and without timely notice when the operations are wholly outside. The narrator is told to name these institutions. The result can be Compliant with a named "failure".
- Evidence (probe1.py):
  - P2 `partly_outside`, headquarters `within`, `[{"id":"I1","notice_given":true,"notice_date":"2026-06-01","concurrence_given":false}]`, review 2026-06-20, loan 2026-06-15: Covered / Compliant, TERR-PARTIAL-CONCURRENCE `does_not_apply`, summary `institutions_without_timely_concurrence: ["I1"]`.
  - P2b `wholly_outside`, concurrence given, `notice_given:false`: Covered / Compliant, summary `institutions_without_timely_notice: ["I1"]`.
- Fix: specification: add one sentence to "Terms" (the record names the institutions that fail a rule only for a rule that applies to the loan). Code: in `evaluate_terr`, fill each list only when its rule has the outcome `not_satisfied` (notice list from TERR-PARTIAL-NOTICE; concurrence list from the concurrence rule that applies). Test: change lines 142-146 (concurrence list empty in the notice case; add a wholly-outside case). Prompt: no change after the code fix.

### TERR-F04 The catalog ties the institution list and the date of the loan to the concurrence rules only

- Severity / dimension / confidence: S3 / D (routing) / confirmed.
- Regulation: 614.4070(b) sentence 1: the notice goes "to all Farm Credit institutions providing similar credit". The list of institutions is a fact of the notice rule too.
- Repository: `compliance_common/templates/catalog/terr.yaml:96-105` (`similar_credit_institutions` and `loan_date` have `rule: TERR-*-CONCURRENCE`); `:86-90` (`operations_location` has `rule: TERR-WITHIN-TERRITORY`); readers: `compliance_common/templates/examiner.py:82-90`, `compliance_common/templates/loan_officer.py:31-48`.
- What is wrong: `TERR-*-CONCURRENCE` does not match TERR-PARTIAL-NOTICE. When the list or the date of the loan is missing in a notice case, (1) the examiner paragraph of TERR-PARTIAL-NOTICE says "Unable to determine: a fact is absent or conflicts" and names no fact; (2) the loan officer sheet gives the item `rule_ids: []` and `who: "compliance reviewer"`, while its text says "The loan officer must list ..." or "Loan operations must record ..."; (3) the sheet adds a second item for the same finding ("Notice ... is not shown"). The same pattern makes seven paragraphs with no named fact when `operations_location` is missing (probe P10).
- Evidence: probe1.py P3 (notice case, no list): paragraph has no "missing:" part; sheet item `{"field":"similar_credit_institutions","rule_ids":[],"who":"compliance reviewer"}` plus a second item with `who: "loan officer"`. probe2.py (no `loan_date`): the same for `loan_date`. Glob test: `TERR-*-CONCURRENCE` matches 2 rules; `TERR-**CE` matches TERR-PARTIAL-NOTICE, TERR-PARTIAL-CONCURRENCE and TERR-OUTSIDE-CONCURRENCE and no other rule; `TERR-*` matches all nine.
- Fix: catalog only. Set `rule: TERR-**CE` for `similar_credit_institutions` and `loan_date` (or let the catalog take a list of rules, which is a shared-code change). Consider `rule: TERR-*` for `operations_location`, so that each paragraph names it. Add a test to `CatalogTests`: for a notice case with no list, the paragraph of TERR-PARTIAL-NOTICE has "missing: the similar-credit institutions" and the sheet item has `rule_ids == ["TERR-PARTIAL-NOTICE"]`.

### TERR-F05 A recorded planned date is reported as a missing date, and a missing fact does not name its institution

- Severity / dimension / confidence: S3 / C and D / confirmed.
- Regulation: 614.4070(b): "notice is given to all Farm Credit institutions". The duty is counted for each institution.
- Repository: `compliance_mcp/terr/rules.py:110-115` (a date after the review appends the gap `on`; gaps have no institution ID); `:164-167` (one entry for each field name); `compliance_common/templates/catalog/terr.yaml:111-125` (labels "the date of each notice", "whether each institution got notice").
- What is wrong: (1) a notice or concurrence date that is recorded, but is after the date of the review, becomes the missing fact `notice_date` or `concurrence_date`. The paragraph says "missing: the date of each notice" and the sheet says "The loan officer must record the date of each notice that was given." The date is in the file. The real state (a planned notice) is not said. (2) With two or more institutions, the missing fact has no ID, so the record does not say which institution has no record. The summary names only the institutions that fail.
- Evidence: probe1.py P1c (`notice_date` 2026-06-10, review 2026-06-01): `missing_facts: [{"field":"notice_date","reason":"needed for TERR-PARTIAL-NOTICE"}]`, paragraph "missing: the date of each notice". P4 (`I1` complete, `{"id":"I2"}`): `missing_facts` has `notice_given` and `notice_date` with no ID; `terr_evaluation` does not name `I2`.
- Fix: specification: say in "Terms" that the record names each institution with no usable record and gives the reason (not recorded, or planned after the date of the review). Code: add to `terr_evaluation` two lists, for example `institutions_with_unrecorded_notice` and `institutions_with_planned_notice` (the same for concurrence, only for the rule that applies); give the missing fact the reason "date is after the date of the review" for a planned date. Catalog: a `why` that covers the planned case. Tests: P1c and P4 as tests. Prompt: one line that tells the narrator to name these institutions.

### TERR-F06 The wording gives the date of the loan as the limit of the notice as if 614.4070(b) said it

- Severity / dimension / confidence: S3 / B (mark, unrecorded reading in the wording) and D / confirmed for the wording. The reading itself stays a question for counsel (issue "Time of notice and concurrence").
- Regulation: 614.4070(b) sentence 1: "provided notice is given to all Farm Credit institutions". The text gives no time for the notice. For concurrence the text is stronger: "may lend ... only if the concurrence ... is obtained" and (c)(1) "If a loan is made ... shall obtain concurrence".
- Repository: `compliance_mcp/terr/rules.py:35-36` ("needs notice to each institution that provides similar credit, on or before the date of the loan"); `specs/regimes/terr.md:93-94` (mark V, no word that the limit is a reading); `compliance_mcp/terr/rules.py:189-190` and `prompts/terr.md:37` ("timely").
- What is wrong: the issue file records the limit as the more restrictive reading. The specification requirement, the rule message and the examiner paragraph do not. An examiner reads "Requirement: TERR-PARTIAL-NOTICE, 12 CFR 614.4070(b) ... Condition: ... on or before the date of the loan. Basis: Not satisfied: the facts break the rule" for a notice one day after the loan (probe P5). The citation does not hold a time limit. "Timely" has no base in the text for notice.
- Evidence: probe1.py P5 (`notice_date` 2026-06-16, loan 2026-06-15): `not_satisfied`, Non-Compliant, paragraph as quoted.
- Fix: specification: add to TERR-PARTIAL-NOTICE one sentence: "The regulation gives no time for the notice. The rule uses the date of the loan. This is the more restrictive reading of the institution." Decide with the owner whether the limit is a separate P requirement or stays in the V rule with that sentence. Code: the message for a late notice says "the notice to <ID> is dated after the date of the loan; the institution reads 614.4070(b) to need notice on or before that date". Rename the summary keys so that "timely" is not used for notice, or define the word in the specification. Prompt line 37: same term. Tests: message test for the late case.

### TERR-F07 A purchase of loans is reported as Not Covered, and the scope note does not name purchases

- Severity / dimension / confidence: S3 / D / confirmed. The scope decision itself is the issue "Loan purchases from the Federal Deposit Insurance Corporation" and is not repeated here.
- Regulation: 614.4070(d): "may finance eligible borrower operations conducted wholly or partially outside its chartered territory through the purchase of loans from the Federal Deposit Insurance Corporation ... provided: (1) Notice is given to the Farm Credit System institution(s) chartered to serve the territory where the headquarters of the borrower's operation being financed is located".
- Repository: `compliance_mcp/terr/regime.yaml:5` (`scope_note` names participations and sales, not purchases); `compliance_mcp/terr/rules.py:23`, `:31-32`, `:176-178`; `prompts/terr.md:51` (names participations and sales, not purchases); `specs/regimes/terr.md:41`.
- What is wrong: for `transaction_kind: loan_purchase` the record says Not Covered / Not Applicable and TERR-COVERAGE `does_not_apply`, with the message "The territory rules apply to a loan of a title I or II bank ...". Paragraph (d) is a territory rule and it does apply to a purchase from the FDIC, with a notice duty. The true statement is "this review does not review purchases". The `scope_note` is the place for that, and it leaves purchases out.
- Evidence: probe1.py P6 (`loan_purchase`, operations `partly_outside`): `Not Covered / Not Applicable`, one rule, `does_not_apply`, no other text.
- Fix: `regime.yaml` `scope_note`: "This review does not review loan participations, loan sales or loan purchases (which include purchases from the FDIC under 12 CFR 614.4070(d)), ...". Specification line 41: write "Loan participations, loan sales and loan purchases. A purchase of loans from the Federal Deposit Insurance Corporation has its own notice duty in 614.4070(d), which this regime does not review." Code: a message for the `does_not_apply` outcome of TERR-COVERAGE that names the recorded reason (kind of lender, or kind of transaction that this review does not review). Prompt line 51: add loan purchases. Test: message test.

### TERR-F08 Terms in the messages and the catalog differ from the text

- Severity / dimension / confidence: S3 / D / confirmed by comparison.
- Regulation and repository, term by term:
  1. Text (b), (c)(1): "all Farm Credit institutions providing similar credit in the territory(ies) in which the operations being financed are conducted". `rules.py:35-41`: "each institution that provides similar credit". `catalog/terr.yaml:23`, `:31`, `:39`: "similar-credit institutions"; `:99`: label "the similar-credit institutions". The words "Farm Credit" and the place are gone. The wording can be read to include a commercial bank. The `refer` lines (`:26`, `:34`) have the right words.
  2. Text (b): "A bank or association ... may finance ... provided notice is given"; (c)(1): "the lending institution shall obtain concurrence". `rules.py:35`, `:37` and `catalog/terr.yaml:23`, `:31`: "A borrower ... needs notice", "A borrower ... needs the concurrence". The subject of the duty is the lender, not the borrower.
  3. Text (c): "the policies of the bank and/or association involved". `catalog/terr.yaml:48`: "the policies of the bank and association involved" (both). `rules.py:42` and `catalog/terr.yaml:47`, `:130`: "the institutions involved". See also the issue "Whose policies must authorize the loan".
  4. Text (c)(2): "Loans to finance eligible borrower operations conducted wholly outside a bank's or association's territory". The catalog uses "out-of-territory loan(s)" (`:55`, `:64`, `:66`, `:71`, `:74`, `:139`) and "a loan for operations wholly outside the territory" (`:39`, `:47`, `:63`) for one thing. "Out-of-territory" can be read to include a loan for operations partly outside the territory, which (c)(2) does not cover. The schema field names have the same term.
  5. Text (a): "chartered under title I or II of the Act". `rules.py:31` and `catalog/terr.yaml:7`: "a title I or II bank or association" with no Act. From knowledge (12 CFR part 619, not pinned), "the Act" is the Farm Credit Act of 1971.
- What is wrong: each is a loose or second term in wording that an examiner reads next to the citation.
- Fix: catalog and `_MESSAGES` only. Use "each Farm Credit institution that provides similar credit where the financed operations are conducted"; make the lender the subject ("The lender must give notice ...", "The lender must obtain the concurrence ..."); use "the bank and/or association involved"; define "out-of-territory loan" one time in the specification "Terms" as "a loan to finance operations wholly outside the territory", or do not use it; write "title I or II of the Farm Credit Act" only if the owner accepts a term from knowledge, else "title I or II of the Act". Keep each catalog `requirement` within the examiner limit of 130 words for a paragraph (the tests render them).

### TERR-F09 The action and the referral text fit a missing record, not a recorded failure

- Severity / dimension / confidence: S3 / D / confirmed.
- Regulation: 614.4070(c): "provided such loans are authorized by the policies"; (c)(1): "shall obtain concurrence"; (c)(2): "shall be appropriately designated". A failure of these is closed by the act, not by a record of the failure.
- Repository: `compliance_common/templates/catalog/terr.yaml` `action` lines 24, 32, 40, 48, 56, 64, 72 ("Record ...") and `refer` lines 26, 34, 42, 50, 58, 66, 74 ("... is not shown").
- What is wrong: for `not_satisfied` the record already shows the fact. The paragraph still says "Action: Record whether the policies of the bank and association involved authorize the loan" for a recorded "the policies do not authorize", and "Action: Record each institution ..., its notice and the notice date" for a late notice. The sheet says "Notice to each Farm Credit institution that provides similar credit is not shown" when the notice is shown and is late. The Action part must say what closes the finding (`examiner.py:3-4`).
- Evidence: probe2.py, fixture `fails` (five paragraphs with "Basis: Not satisfied" and "Action: Record ..."); probe1.py P5 (late notice, sheet text "is not shown").
- Fix: catalog. One `action` for each rule that serves both outcomes, for example: "Give the notice and record each institution and date; refer a notice that is missing or late to compliance." "Obtain the concurrence before the loan is made and record it; refer a loan made without it to compliance." "Record the policy authorization; when the policies do not authorize the loan, refer it to compliance." One `refer` sentence for each rule that is true for both outcomes, for example "Notice to each Farm Credit institution that provides similar credit is not shown or is late." If the catalog format gets an action for each outcome, that is a shared-code change for a separate plan.

### TERR-F10 A notice or concurrence rule that does not apply because of the lender's finding looks the same as one that does not apply because of the location

- Severity / dimension / confidence: S3 / D / confirmed for the behaviour.
- Regulation: 614.4070(c)(1): "the lending institution shall obtain concurrence of all Farm Credit institutions providing similar credit in the territory(ies) in which the operation being financed is conducted." The text does not say what holds when there is none (issue "No institution provides similar credit", applied).
- Repository: `specs/regimes/terr.md:34`; `compliance_mcp/terr/rules.py:103-105`, `:185-192`; `prompts/terr.md:24`, `:30-41`.
- What is wrong: with `no_institution_provides_similar_credit: true` and no list, a loan for operations wholly outside the territory is Covered / Compliant with TERR-OUTSIDE-CONCURRENCE `does_not_apply`. The rule message is the fixed sentence. `terr_evaluation` does not carry the finding. The prompt does not name it. The result rests on one unverified statement of the lender, and the narrative cannot say so. From knowledge, each part of the United States is in the chartered territory of one or more associations, so an examiner will ask for the base of such a finding.
- Evidence: probe1.py P8: `Covered / Compliant`, TERR-OUTSIDE-CONCURRENCE `does_not_apply`, summary `{"operations_location":"wholly_outside","headquarters_location":"within","institutions_listed":0,...}` with no trace of the finding outside `facts_used`.
- Fix: specification: say in "Terms" that the record states when a notice or concurrence rule does not apply because of the recorded finding. Code: add `no_institution_finding: true` to `terr_evaluation` and a message for that `does_not_apply` case ("The lender recorded a finding that no other Farm Credit institution provides similar credit there; this review did not verify it"). Prompt: one line in "Purpose" that tells the narrator to state the finding as the lender's. Test: P8 as a test of the summary and the message.

### TERR-F11 Test gaps

- Severity / dimension / confidence: S4 / E / confirmed by reading and by probe.
- Regulation: not a text conflict, except the two tests named in TERR-F01 (line 208) and TERR-F03 (lines 142-146).
- Repository: `tests/test_terr_evaluator.py`.
- What is wrong (a probe ID shows the present answer where one was run):
  1. No test at the date of the review: a date equal to `review_date` with the loan later (P9a: `satisfied`) and one day after it (P9b: `unable_to_determine`). The only test (lines 225-227) is five days after.
  2. No test of a review before the loan with a "not given" record (TERR-F01).
  3. No test of unknown coverage with a recorded failure (P7: result Unable To Determine with TERR-OUTSIDE-POLICY `not_satisfied`).
  4. No test of the finding of no institution with the location not recorded.
  5. No test that the examiner paragraph and the sheet name a missing fact of the notice rule (TERR-F04).
  6. `sample_loan.json` and the fixture have no case for operations partly outside the territory. The two (b) rules are shown only in unit tests.
- Fix: add the tests to `tests/test_terr_evaluator.py`; add a `partial` case to `tests/fixtures/regimes/terr.json`.

### TERR-F12 The specification does not state the mapping to the compliance result

- Severity / dimension / confidence: S4 / C / confirmed.
- Regulation: none. This is the contract between the specification and the code.
- Repository: `specs/regimes/terr.md:36`; `compliance_mcp/terr/rules.py:193-197`.
- What is wrong: the specification gives the outcomes of each rule. It does not say how the outcomes give the classification and the compliance result. The code decides: unknown coverage gives Unable To Determine for both, also when a duty rule is `not_satisfied` (P7); else a `not_satisfied` gives Non-Compliant, else an `unable_to_determine` gives Potential Issue, else Compliant. With the headquarters not recorded and neither notice nor concurrence given, both (b) rules are `unable_to_determine` and the result is Potential Issue, although one of the two rules must fail (P11). Both follow the specification text on conditions (line 37). The owner should confirm them.
- Fix: add four sentences on the result mapping to "Terms and order of the rules". Decide P11 (optional rule: with the operations partly outside and the headquarters unknown, an institution with neither notice nor concurrence is a failure).

### TERR-F13 Readings and undefined terms that the issue file does not record

- Severity / dimension / confidence: S4 / A and B / question.
- Regulation and repository:
  1. 614.4070(b) sentence 2 says "the concurrence of Farm Credit institutions providing similar credit", with no "all". Sentence 1 and (c)(1) say "all". TERR-PARTIAL-CONCURRENCE (`specs/regimes/terr.md:113`) needs each listed institution. That is the natural and the more restrictive reading. It is not recorded as a reading.
  2. 614.4070(c)(1) says "an eligible borrower whose operations are conducted wholly outside", that is, the operations of the borrower. The lead-in of (c) says "finance eligible borrower operations conducted wholly outside". The specification reads the financed operations (`specs/regimes/terr.md:29`, `:129`). For a borrower with other operations in the territory and a financed operation wholly outside, the specification needs concurrence. This is the more restrictive reading. The issue "Headquarters in the territory and operations wholly outside it" should name the words of (c)(1).
  3. "Similar credit" has no definition in the pinned text. The case gives the list as a fact. No issue entry says so (the entry "Territory of the chartered institution" names territory, headquarters and place only).
  4. "The Act" and "association" are defined in 12 CFR part 619 (619.9050 fetched; not pinned). The heading of 614.4070 gives the six kinds of institution, so the coverage rule does not need the definitions.
- Fix: add the four points to `specs/regimes/issues/terr.md` (points 1 to 3 as `deferred`, kind `unclear`; point 4 as a note). No code change.

## Known issues review

| Heading | Class | Reason |
| --- | --- | --- |
| No consumer purpose exemption | 2 | The pinned text has no purpose test in any paragraph; TERR-COVERAGE already says that the purpose does not remove a loan, so the entry can be closed as answered. |
| Loan purchases from the Federal Deposit Insurance Corporation | 1 | The owner decided the scope on 2026-12-10; (d)(1) still holds a notice duty that the regime does not review, so the entry stays open, and TERR-F07 corrects the wording. |
| Loan participations and loan sales | 2 | The pinned section speaks of financing, lending and loans made and does not name participations; 614.4325 and 614.4330 (fetched 2025 edition, not pinned) hold no notice or concurrence duty for them, only a policy limit "to assure that service to the territory is not impeded" (614.4325(c)(4)); record that answer, and counsel confirms it. |
| Time of notice and concurrence | 1 | For concurrence the text answers ("may lend ... only if ... is obtained"; "If a loan is made ... shall obtain"): the date of the loan is the limit. For notice the text gives no time, so the question stays open for counsel; TERR-F06 corrects the wording meanwhile. |
| Form of notice and concurrence | 1 | The text gives no form; the institution must set its procedure. |
| Whose policies must authorize the loan | 1 | "bank and/or association involved" is a question for counsel and the funding bank; TERR-F08 point 3 corrects the wording. |
| Headquarters in the territory and operations wholly outside it | 1 | The reading (paragraph (c) governs, concurrence needed) is the more restrictive one and should stay open; add the words of (c)(1) from TERR-F13 point 2. |
| Territory of the chartered institution | 1 | The charter is a document of the institution; the regime cannot hold it. |
| Eligible borrower operations | 1 | A scope boundary with the regime `elig`; no action in this regime. |
| Monitoring of the portfolio | 1 | One loan file cannot show reports or their frequency; (c)(2) "administered" is after origination. |

## Narrative facts

1. Rule messages: 9 of 9 are one fixed sentence for every outcome (`compliance_mcp/terr/rules.py:30-49`). 0 vary with the facts. In each examiner paragraph the Condition repeats the Requirement and does not say what the record showed (probe P10: seven paragraphs differ only in the rule sentence; fixture `fails`: five paragraphs). The only fact-specific part is the "missing:" list, and TERR-F04 shows where it is absent. No message names an institution, a date, the location or the determination.
2. Longest `cite` lists in the catalog: TERR-COVERAGE has 2 citations ("12 CFR 614.4070; 12 CFR 614.4070(a)"). Each of the other eight rules has 1. No list needs to be cut.
3. Long `requirement` sentences: none. The catalog requirements have 11 to 17 words. The rule messages have 15 to 29 words; the three longest are the notice and concurrence messages (28, 29 and 26 words), which repeat the catalog requirement and add "on or before the date of the loan".
4. Paragraph lengths with the present wording: 56 to 71 words for the fixture `fails`, against the limit of 130. There is room for one fact-specific Condition sentence.

## Proposed plan steps

1. Record the new issues. Findings: TERR-F01, F02, F13. Files: `specs/regimes/issues/terr.md`. Check: `python3 scripts/check_context.py`.
2. Specification revision 4, part 1: the open-condition rule for a "not given" record before the loan is made (Terms and the outcome lines of the three notice and concurrence rules). Findings: TERR-F01. Files: `specs/regimes/terr.md`, then `scripts/check_regime_spec.py --export terr`. Check: `scripts/check_regime_spec.py terr`.
3. Specification revision 4, part 2: leases (out-of-scope line, or pin 12 CFR 616.6200 and add the `does_not_apply` case to TERR-COVERAGE); loan purchases in the out-of-scope line; the sentence that the limit of the notice is a reading; the result mapping; the sentences on what the record names. Findings: TERR-F02, F03, F05, F06, F07, F10, F12. Files: `specs/regimes/terr.md`, for the pin also `compliance_mcp/terr/pack/sources/`, `compliance_mcp/terr/pack/manifest.yaml`, `builders/sources.yaml`, `compliance_mcp/terr/pack/authorities.yaml` (export). Check: `scripts/check_regime_spec.py terr`.
4. Evaluator: `_institution_failures` and `_approval` count a "not given" record as a failure only when the loan is made. Findings: TERR-F01. Files: `compliance_mcp/terr/rules.py`, `tests/test_terr_evaluator.py` (line 208 and new tests for P1, P1b, P1d, P1e). Check: `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_terr_evaluator` and `PYTHONPATH=tests .venv/bin/python scripts/trace_spec.py terr`.
5. Evaluator: `lease` in the `transaction_kind` enum and in the transactions that the regime does not cover (only with the pin of step 3). Findings: TERR-F02. Files: `compliance_mcp/terr/pack/input.schema.json`, `compliance_mcp/terr/rules.py`, `tests/test_terr_evaluator.py` (`CoverageTests.test_does_not_apply`). Check: the unit tests and `trace_spec.py terr`.
6. Evaluator: the summary names failing institutions only for a rule that applies; it names institutions with an unrecorded or a planned notice or concurrence; it carries the finding of no institution; a planned date has its own reason in `missing_facts`. Findings: TERR-F03, F05, F10. Files: `compliance_mcp/terr/rules.py`, `tests/test_terr_evaluator.py` (`test_the_summary_names_the_institutions_that_fail` and new tests for P2, P2b, P1c, P4, P8). Check: the unit tests.
7. Evaluator: fact-specific rule messages for each outcome (the recorded location, the institution IDs, late or not given, the lender's finding, the reason of Not Covered, the notice limit as a reading). Findings: TERR-F06, F07, F08, F10, narrative fact 1. Files: `compliance_mcp/terr/rules.py`, `tests/test_terr_evaluator.py` (message tests; `test_the_records_render_within_the_paragraph_limits` must still pass). Check: the unit tests.
8. Tests: the boundaries and the missing cases; a `partial` fixture case. Findings: TERR-F11. Files: `tests/test_terr_evaluator.py`, `tests/fixtures/regimes/terr.json`. Check: the unit tests and `trace_spec.py terr`.
9. Catalog: the `rule` of `similar_credit_institutions` and `loan_date` becomes `TERR-**CE`; consider `TERR-*` for `operations_location`; add the catalog test. Findings: TERR-F04. Files: `compliance_common/templates/catalog/terr.yaml`, `tests/test_terr_evaluator.py` (`CatalogTests`). Check: the unit tests.
10. Catalog: the terms (Farm Credit institutions, the lender as subject, "and/or", one term for an out-of-territory loan), the `action` and `refer` sentences for both outcomes, the `why` of a planned date. Findings: TERR-F05, F08, F09. Files: `compliance_common/templates/catalog/terr.yaml`. Check: the unit tests (`CatalogTests`, `FixtureTests`) and `trace_spec.py terr`.
11. Scope note: loan purchases with 614.4070(d), and leases. Findings: TERR-F02, F07. Files: `compliance_mcp/terr/regime.yaml`. Check: the unit tests.
12. Prompt body: loan purchases and leases in "What You Must Not Do"; the term for "timely"; the lines on unrecorded and planned institutions and on the lender's finding. Findings: TERR-F03, F05, F06, F07, F10. Files: the body file and `prompts/terr.md` through `python3 -m builders.build body --domain terr --file <body file>`. Check: `python3 -m builders.build verify-prompts`.
