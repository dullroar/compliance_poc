---
gist: "Read me when: you work on a finding of the regulation audit of the regime `esign` (2026-12-11), or you review what the audit found."
---

> Audit record of 2026-12-11, model Claude Fable 5.2 at high effort, read-only. It is the reading of a model, not a legal review. `<audit work folder>` is the work folder of the auditor: the probe scripts and the fetched regulation text are not kept in the repository. Each probe input and output that a finding needs is in the finding. The brief of the audit is [audit-brief.md](../audit-brief.md).

# Audit: esign (Consumer consent to electronic records (E-SIGN Act)), specification revision 2
Auditor: Claude Fable 5.2, effort high, 2026-12-11. Method: brief of 2026-12-11.

Paths are relative to `<repository root>` unless they start with `/`.
"Pinned" means `compliance_mcp/esign/pack/sources/15-usc-7001.htm`. "Fetched" means text that I fetched on 2026-12-11 and that the pack does not pin. The fetched files are in `<audit work folder>/probe/esign/fetch/`.
The probe scripts are `<audit work folder>/probe/esign/probe1.py`, `probe2.py` and `probe3.py`. The "base case" of a probe is a consumer loan with each duty met: one electronic-only required record on 2026-03-05, statement and hardware statement on 2026-03-01, electronic consent on 2026-03-02, no withdrawal, no change. The base case gives Covered / Compliant.

## Verdict

NEEDS WORK. 18 findings: 4 of S1, 3 of S2, 8 of S3, 3 of S4. Three deferred issues are in class 3.

The three that matter most:

1. ESIGN-F01. The specification, the prompt and an owner decision say that each natural person who borrows is a consumer, also on an agricultural or business loan. 15 U.S.C. 7006(1) (fetched, not pinned) defines a consumer by a personal, family or household purpose. The FCA rule 12 CFR 609.950(c) (fetched) says that the consumer disclosure requirements of E-SIGN do not apply to parties other than consumers. The evaluator gives Covered / Non-Compliant for an agricultural loan with no consent process. This reverses the owner decision of 2026-12-10, so the owner must decide before a step changes it.
2. ESIGN-F02 and ESIGN-F03. The time rules accept an unknown or wrong order of events. A new confirmation that is dated before the change, or before the revised statement, is `satisfied`. A consent on the day of the first electronic record is `satisfied` with no recorded order, also when the consent time is 23:30.
3. ESIGN-F05. An exemption from the consent provision (15 U.S.C. 7004(d)(1); 12 CFR 1002.4(d)(2), both fetched) cannot be recorded. A Regulation B notice that goes with an electronic application before consent gives Non-Compliant.

The pin itself is good. The pinned file has the same sha256 as the govinfo file today. The quotes are in the text. No number of this regime changes each year.

## Checks run

- `.venv/bin/python scripts/check_regime_spec.py esign`: `ok esign: 20 requirements`, exit 0.
- `.venv/bin/python scripts/check_regime_spec.py --current esign`: ok, exit 0. `authorities.yaml` is equal to a new export.
- `.venv/bin/python scripts/trace_spec.py esign` (the command of the brief): FAIL, exit 1. Each outcome is reported as not produced. The cause is not the regime: the inner test run cannot import `evaluator_contract` because `tests` is not on the path.
- `PYTHONPATH=tests .venv/bin/python scripts/trace_spec.py esign`: `ok esign: 20 requirements traced (stage code)`, exit 0.
- `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_esign_evaluator`: 53 tests, OK.
- `.venv/bin/python -m builders.build verify-prompts --domain esign`: `ok esign`, exit 0.
- Pin currency: `sha256sum` of a new download of the manifest URL is `f66b287d...54db`, equal to the manifest. The file says `currentthrough:20250106`. govinfo has no 2025 edition of the section yet (HTTP 302). The preliminary text at uscode.house.gov was not fetched (HTTP 404 on the section link), so 7001 is not verified against text later than 2025-01-06. I know of no amendment of 7001 since 2000 (from knowledge).
- Fetched and read: 15 U.S.C. 7003, 7004, 7006 (govinfo, 2024 edition); 12 CFR part 609 and 12 CFR 1002.4 (eCFR, date 2026-12-01). 12 CFR 1026.17 was not fetched (HTTP 429). Statements about Regulation Z below are from knowledge.
- Probes: `probe1.py` (19 cases), `probe2.py` (rendered paragraphs, catalog counts), `probe3.py` (Condition text). No file of the repository was changed.

## Coverage table

| Paragraph of 15 U.S.C. 7001 (pinned) | Held by |
| --- | --- |
| (a) validity of electronic form | out of scope (Out of scope line 1; issue "Validity, signature and agency provisions") |
| (b)(1) other requirements stay | issue "Validity, signature and agency provisions" |
| (b)(2) no person must agree to electronic records | issue "Validity, signature and agency provisions"; ESIGN-CONSENT-AFFIRMATIVE |
| (c)(1) lead-in: consumer, writing required, electronic record, commerce | ESIGN-COVERAGE. The definition of "consumer" is not held: see ESIGN-F01 |
| (c)(1)(A) affirmative consent, not withdrawn | ESIGN-CONSENT-AFFIRMATIVE, ESIGN-CONSENT-NOT-WITHDRAWN. Each consumer of a joint loan: GAP (ESIGN-F07) |
| (c)(1)(B) lead-in: clear and conspicuous statement before consent | ESIGN-STATEMENT-TIMING, ESIGN-STATEMENT-CONSPICUOUS |
| (c)(1)(B)(i)(I) paper or nonelectronic option | ESIGN-STATEMENT-PAPER-OPTION |
| (c)(1)(B)(i)(II) right to withdraw; conditions, consequences, fees | ESIGN-STATEMENT-WITHDRAWAL-RIGHT |
| (c)(1)(B)(ii) scope of the consent | ESIGN-STATEMENT-CONSENT-SCOPE |
| (c)(1)(B)(iii) procedures to withdraw and to update contact information | ESIGN-STATEMENT-WITHDRAWAL-PROCEDURE, ESIGN-STATEMENT-CONTACT-UPDATE |
| (c)(1)(B)(iv)(I) and (II) paper copy and its fee | ESIGN-STATEMENT-PAPER-COPY, ESIGN-STATEMENT-PAPER-COPY-FEE |
| (c)(1)(C)(i) hardware and software statement before consent | ESIGN-HARDWARE-SOFTWARE-STATEMENT |
| (c)(1)(C)(ii) electronic consent or confirmation that shows access | ESIGN-ACCESS-DEMONSTRATION |
| (c)(1)(D) lead-in and (D)(i)(I) revised requirements | ESIGN-CHANGE-REQUIREMENTS-STATEMENT |
| (c)(1)(D)(i)(II) right to withdraw with no fee and no new condition | ESIGN-CHANGE-WITHDRAWAL-TERMS |
| (c)(1)(D)(ii) again complies with (C) | ESIGN-CHANGE-NEW-DEMONSTRATION holds (C)(ii). The order "statement before the new consent" of (C)(i): GAP (ESIGN-F02) |
| (c)(2)(A) content and timing of disclosures stay | out of scope (line 3); issue "Preservation of the content and time of disclosures" |
| (c)(2)(B) verification or acknowledgment of receipt | ESIGN-RECEIPT-ACKNOWLEDGMENT |
| (c)(3) contract stays effective after a failure of (C)(ii) | issue "Effect of no electronic consent on a contract" |
| (c)(4) sentence 1, effect of records before the withdrawal is implemented | out of scope (validity); read by ESIGN-CONSENT-NOT-WITHDRAWN |
| (c)(4) sentences 2 and 3, reasonable period; election after a failure of (D) | ESIGN-CONSENT-NOT-WITHDRAWN; issue "no value for the reasonable period" |
| (c)(5) consent before the effective date | ESIGN-COVERAGE |
| (c)(6) oral communication | ESIGN-ORAL-COMMUNICATION |
| (d) retention | out of scope (line 2); issue "Records retention" |
| (e) form that can be kept and reproduced | ESIGN-RECORD-RETAINABLE; issue "ESIGN-RECORD-RETAINABLE reaches more than consumer records" |
| (f) proximity | issue "Proximity of posted notices" |
| (g), (h), (i), (j) | issue "Validity, signature and agency provisions" |
| Note, Effective Date (a) | ESIGN-COVERAGE |
| Note, Effective Date (b)(1) to (b)(3) | issue "Student loans and government guaranteed loans" |
| Not pinned: 15 U.S.C. 7006(1) definition of consumer | issue "Definitions in 15 U.S.C. 7006 are not pinned" (deferred, class 3); ESIGN-F01 |
| Not pinned: 15 U.S.C. 7004(d)(1) exemption from the consent provision; 12 CFR 1002.4(d)(2) | GAP (ESIGN-F05) |
| Not pinned: 15 U.S.C. 7003 exceptions; 12 CFR 609.945 and 609.950 (FCA) | GAP (ESIGN-F06) |

## Findings

### ESIGN-F01 A natural person on an agricultural or business loan is recorded as a consumer; the Act defines a consumer by purpose
- Severity / dimension / confidence: S1 / A, B, D / confirmed (fetched text is unambiguous; probe). The text is fetched, not pinned.
- Regulation: 15 U.S.C. 7006(1), fetched `fetch/usc-7006.htm`: "The term "consumer" means an individual who obtains, through a transaction, products or services which are used primarily for personal, family, or household purposes, and also means the legal representative of such an individual." 12 CFR 609.950(c), fetched `fetch/cfr-609.xml`: "The consumer disclosure requirements of E-SIGN and of Federal Reserve Board Regulation B (12 CFR part 202) do not apply to your communications with parties other than consumers." Pinned 7001(c)(1) says "to a consumer in writing" and 7006 opens "For purposes of this subchapter".
- Repository: `specs/regimes/esign.md:54` ("A loan purpose that is agricultural or business does not remove the loan by itself. ... The institution of this demonstration records each natural person who borrows as a consumer, also on an agricultural or business loan."); `specs/regimes/esign.md:44` (7006 out of scope); `specs/regimes/esign.md:24` ("this specification has no institution policy requirement"); `specs/regimes/issues/esign.md:9-17` (owner decision 2026-12-10); `prompts/esign.md:33`; `compliance_common/templates/catalog/esign.yaml:7`; `compliance_mcp/esign/regime.yaml:5`; `compliance_mcp/esign/pack/input.schema.json:11`.
- What is wrong: The sentence "the pinned text has no such exemption" is true only because the pin stops at 7001. The definition in 7006(1) limits subsection (c) to an individual with a personal, family or household purpose. A farmer who borrows for the farm is not a consumer under the Act. The specification tells the institution to record that farmer as a consumer. The rule then has the mark V and cites 7001(c). The owner decision was made without the text of 7006. A wider class can stay as institution policy, but then it is not mark V, it must not cite 7001(c) as its authority, and the prompt must not say that the Act covers the loan.
- Evidence: probe P13. Input: `recipient_is_consumer: true` (a natural person, agricultural operating loan, recorded as the specification says), `writing_required: true`, `electronic_record_used: true`, one electronic-only required record, `consent: {given: false}`, `statement: {provided: false}`, `hardware_statement: {provided: false}`. Output: `Covered / Determined / Non-Compliant`, ESIGN-COVERAGE `applies`, ESIGN-CONSENT-AFFIRMATIVE `not_satisfied`. Under 7006(1) the consent rules do not apply to this recipient.
- Fix: Owner decision first (it reverses the decision of 2026-12-10). Then:
  - Pack: pin 15 U.S.C. 7006 (same govinfo path, `sec7006.htm`) in `compliance_mcp/esign/pack/sources/`, `pack/manifest.yaml` and `builders/sources.yaml`. Consider a pin of 12 CFR 609.950.
  - Specification: ESIGN-COVERAGE gets the authority 7006(1) with its quote. Replace line 54. The coverage reads two facts: the recipient is an individual (or the legal representative of one), and the primary purpose of the products or services is personal, family or household. `does_not_apply` when the case records that the recipient is not an individual or that the primary purpose is agricultural or business. `unable_to_determine` when the purpose is not recorded. Remove 7006 from "Out of scope". If the owner keeps the wider class, add a separate requirement with `basis: institution_policy` and mark P or S (for example ESIGN-POLICY-CONSENT-ALL-INDIVIDUALS), and change line 24.
  - Issue file: close "Definitions in 15 U.S.C. 7006 are not pinned"; revise the entry "ESIGN-COVERAGE: no exemption for an agricultural or business purpose".
  - Code: `compliance_mcp/esign/rules.py:89-100` and `pack/input.schema.json` (add the purpose fact; describe `recipient_is_consumer` with the words of 7006(1)).
  - Catalog: `esign.yaml:7` and the field entry `recipient_is_consumer`.
  - Prompt: `prompts/esign.md:33`, through `builders.build body`.
  - `regime.yaml` `scope_note`: say that the review takes the consumer status from the recorded purpose.
  - Tests and fixture: `tests/test_esign_evaluator.py` CoverageTests; `tests/fixtures/regimes/esign.json` (add an agricultural loan to an individual).

### ESIGN-F02 The change rules do not test the order of the change, the revised statement and the new confirmation
- Severity / dimension / confidence: S1 / B, C / confirmed for a confirmation before the change (probe; "again" in the text); likely for a confirmation before the revised statement.
- Regulation: 7001(c)(1)(D), pinned: "after the consent of a consumer ..., if a change ... creates a material risk ..., the person providing the electronic record— (i) provides the consumer with a statement of (I) the revised hardware and software requirements ...; and (ii) again complies with subparagraph (C)." 7001(c)(1)(C)(i), pinned: "prior to consenting, is provided with a statement of the hardware and software requirements".
- Repository: `specs/regimes/esign.md:360-365` and `:373-376` (authority has (D)(ii) and (C)(ii), not (C)(i)); `compliance_mcp/esign/rules.py:326-337` (the only date test is `sent > later`, line 337); `rules.py:289-302`.
- What is wrong: "Again complies with subparagraph (C)" includes (C)(i): the consumer gets the statement before the new consent or confirmation. The specification and the code test only that each of the two dates is on or before the next electronic record. They do not test that the new confirmation is after the change, or after the revised statement. Also, the time rule "on or before the date of the next electronic record" (`esign.md:322`, `:363`) is a reading. The text states no time. The issue file does not record it.
- Evidence: probe P3. Base case with records on 2026-03-03 and 2026-03-10, `change: {occurred: true, date: 2026-03-06, revised_statement: {provided: true, date: 2026-03-09, ...all true}, applied_withdrawal_terms: [], new_confirmation: {given_electronically: true, date: 2026-03-07, shows_access: true}}`. Output: the three change rules `satisfied`, result `Compliant`. The confirmation is two days before the revised statement. Probe P3b: the same with `new_confirmation.date: 2026-03-02` (the date of the first consent, four days before the change). Output: ESIGN-CHANGE-NEW-DEMONSTRATION `satisfied`, result `Compliant`.
- Fix:
  - Specification: ESIGN-CHANGE-NEW-DEMONSTRATION gets the authority 7001(c)(1)(C)(i) with its quote. `satisfied` needs a new confirmation on or after the date of the change and after the revised statement. `not_satisfied` when the confirmation is before the change or before the revised statement. `unable_to_determine` when the two are on one day with no recorded order. Record the reading "on or before the next electronic record" in the issue file.
  - Code: `rules.py` `_change_demonstration`; schema: a `time` or an order fact for the revised statement and the new confirmation.
  - Catalog: cite of ESIGN-CHANGE-NEW-DEMONSTRATION (`esign.yaml:134`).
  - Tests: `tests/test_esign_evaluator.py` ChangeTests (three new cases).

### ESIGN-F03 An unknown order within one day counts as compliance in three places
- Severity / dimension / confidence: S1 / B, C, E / likely (the code result is confirmed by probe; the reading is clear but counsel can accept same-day).
- Regulation: 7001(c)(1), pinned: the use of an electronic record satisfies the writing requirement "if— (A) the consumer has affirmatively consented to such use". The consent comes before the use. 7001(c)(1)(D) as in ESIGN-F02.
- Repository: `specs/regimes/esign.md:80` ("on or before that date"); `rules.py:115` (`when <= sent`); `rules.py:257` (`confirmation > first`); `rules.py:301` and `:337` (`sent > later`); `pack/input.schema.json:27-39` (a record has a date and no time); `tests/test_esign_evaluator.py:151` (expects `satisfied` for a consent on the record date).
- What is wrong: A date has no order within the day. ESIGN-STATEMENT-TIMING gives `unable_to_determine` for two equal dates (`esign.md:124`). The withdrawal rule counts a same-day record as later (issue "a record on the day of receipt or effect"). The consent rule, the late confirmation of ESIGN-ACCESS-DEMONSTRATION and the two change rules do the opposite: the same day is `satisfied`. That is the less restrictive reading. It is not recorded as a reading. It is against the line "A fact that is not recorded is never compliance". The consent has a `time` field, but the code does not read it here, and a record cannot carry a time.
- Evidence: probe P1. Base case with `consent.date: 2026-03-05` (the record date; statements on 2026-03-04). Output: ESIGN-CONSENT-AFFIRMATIVE `satisfied`, `Compliant`. Probe P1b: the same with `consent.time: "23:30"`. Output: the same. Probe P12: `consent: {manner: paper, electronic_confirmation: true, confirmation_date: 2026-03-05}`. Output: ESIGN-ACCESS-DEMONSTRATION `satisfied`, `Compliant`. Probe P16: revised statement and new confirmation on the day of the next record. Output: `satisfied`, `Compliant`.
- Fix:
  - Specification: ESIGN-CONSENT-AFFIRMATIVE: `satisfied` when the consent is before the date of the first electronic-only required record, or on that date when the case records that the consent came first. `unable_to_determine` for the same date with no recorded order. The same rule for the confirmation date of ESIGN-ACCESS-DEMONSTRATION and for the two dated change rules. If the owner keeps "on or before", write an issue entry that names it as the less restrictive reading for counsel.
  - Schema: `time` on `electronic_records` items, `consent.confirmation_time`, or one order flag (as `statement.given_before_consent`).
  - Code: `rules.py:113-120`, `:254-258`, `:301`, `:337`.
  - Tests: change `test_satisfied` of ConsentTests (line 151); add the boundary cases.

### ESIGN-F04 ESIGN-HARDWARE-SOFTWARE-STATEMENT fails when the other statement was not given
- Severity / dimension / confidence: S1 (rule outcome; the compliance result does not change) / B, C, E / likely (probe confirms the code; the text has two statements).
- Regulation: 7001(c)(1)(B), pinned: "the consumer, prior to consenting, is provided with a clear and conspicuous statement—" with clauses (i) to (iv). 7001(c)(1)(C)(i), pinned: "prior to consenting, is provided with a statement of the hardware and software requirements". Subparagraph (C) is a separate condition with its own statement.
- Repository: `rules.py:226` (`if provided is False or run.statement.get("provided") is False`); `specs/regimes/esign.md:36` and `:284-285` (the requirement names only "it", the hardware statement); `specs/regimes/issues/esign.md:137-144` (status `applied`: "It does not say whether the hardware statement is part of that statement"); `tests/test_esign_evaluator.py:206-210`.
- What is wrong: The code reads a fact that the requirement does not name. When the case records that the (B) statement was not given and that the hardware statement was given before consent with its full content, the rule is `not_satisfied`. The examiner finding then says that the hardware and software requirements were not given. The record says that they were. The specification leads, and it does not say this. The issue entry records the code, not a reading of the text.
- Evidence: probe P2. Base case with `statement: {provided: false}`; `hardware_statement: {provided: true, date: 2026-03-01, states_access_requirements: true, states_retention_requirements: true}`, consent 2026-03-02. Output: ESIGN-HARDWARE-SOFTWARE-STATEMENT `not_satisfied`.
- Fix:
  - Specification: in "Order of the rules" say that the line about no statement does not reach ESIGN-HARDWARE-SOFTWARE-STATEMENT. Define the three statements as terms (see ESIGN-F09). Update the issue entry.
  - Code: remove the second condition of `rules.py:226`.
  - Tests: `test_no_statement_fails_each_rule` (line 210) expects `satisfied` for the hardware rule; add a case with no hardware statement.

### ESIGN-F05 An exemption from the consent provision cannot be recorded
- Severity / dimension / confidence: S2 / A / confirmed for 15 U.S.C. 7004(d)(1) and Regulation B (fetched; probe); from knowledge, not verified against text, for Regulation Z.
- Regulation: 15 U.S.C. 7004(d)(1), fetched `fetch/usc-7004.htm`: "A Federal regulatory agency may, ... by regulation or order ..., exempt without condition a specified category or type of record from the requirements relating to consent in section 7001(c) of this title". 12 CFR 1002.4(d)(2), fetched `fetch/cfr-1002-4.xml`: "Where the disclosures under §§ 1002.5(b)(1), 1002.5(b)(2), 1002.5(d)(1), 1002.5(d)(2), 1002.13, and 1002.14(a)(2) accompany an application accessed by the applicant in electronic form, these disclosures may be provided to the applicant in electronic form on or with the application form, without regard to the consumer consent or other provisions of the E-Sign Act." From knowledge: 12 CFR 1026.17(a)(1) has a like sentence for the disclosures of 1026.17(g), 1026.19(b) and 1026.24.
- Repository: `specs/regimes/esign.md:13-15` (Scope: "whether the consumer consent rules ... apply"); `specs/regimes/esign.md:39-46` (no out-of-scope line); `specs/regimes/issues/esign.md` (no entry); `pack/input.schema.json:27-39` (a record has no exemption fact); `rules.py:103-121`.
- What is wrong: A required record that a regulation exempts from the consent provision is a normal event at origination: the appraisal notice of 12 CFR 1002.14(a)(2) with an online application. The case can record it only as `required_record: true`, `electronic_only: true`. The consent rule then counts it as a record before consent.
- Evidence: probe P14. Base case with a second record `{id: appraisal-notice, date: 2026-02-20, required_record: true, electronic_only: true}`; consent 2026-03-02. Output: ESIGN-CONSENT-AFFIRMATIVE `not_satisfied`, `Covered / Non-Compliant`. The schema has no fact that removes the record.
- Fix:
  - Minimum: an issue entry and an "Out of scope" line that name 7004(d) and the two regulations, and a sentence in the `scope_note`.
  - Full: pin 15 U.S.C. 7004 and 12 CFR 1002.4. Add a fact on each record (for example `consent_exempt: true` with the citation). ESIGN-CONSENT-AFFIRMATIVE, ESIGN-CONSENT-NOT-WITHDRAWN and ESIGN-ACCESS-DEMONSTRATION do not count a record that the case records as exempt. `unable_to_determine` is not needed: a fact that is not recorded means not exempt.
  - Files: `specs/regimes/esign.md`, `specs/regimes/issues/esign.md`, `pack/manifest.yaml`, `builders/sources.yaml`, `pack/input.schema.json`, `rules.py` (`_Run.only_electronic`), catalog, tests.

### ESIGN-F06 Sections that are not pinned and have no issue entry: 15 U.S.C. 7003 and the FCA rules of 12 CFR part 609
- Severity / dimension / confidence: S2 / A / confirmed that the texts say this (fetched); likely that they are inside the Scope.
- Regulation: 15 U.S.C. 7003(a), fetched `fetch/usc-7003.htm`: "The provisions of section 7001 of this title shall not apply to a contract or other record to the extent it is governed by— ... (3) the Uniform Commercial Code, as in effect in any State, other than sections 1–107 and 1–206 and Articles 2 and 2A." 7003(b)(2)(B): notices of "default, acceleration, repossession, foreclosure, or eviction, or the right to cure, under a credit agreement secured by ... a primary residence of an individual". 12 CFR 609.945, fetched: "Records stored electronically must be accurate, accessible, and reproducible for later reference." 12 CFR 609.950(a): "E-commerce transactions require the agreement of all parties when you do business." 609.950(b) and (c) as in ESIGN-F01.
- Repository: `specs/regimes/esign.md:39-46` (Out of scope names 7006 and 7001(d) only); `specs/regimes/issues/esign.md` (no entry for 7003, 7004 or part 609); `pack/manifest.yaml:11-19` (one source).
- What is wrong: The first reader is an FCA examiner. Part 609 is the FCA rule on electronic communications of a System institution. The pack and the issue file do not name it. 7003(a)(3) removes a record that the UCC governs (for example a security agreement under Article 9) from all of 7001, which includes (e). ESIGN-RECORD-RETAINABLE has no fact for it. The notices of 7003(b)(2)(B) come after origination, so one out-of-scope line is enough for them. 609.945 is an FCA duty with the word "must" that ESIGN-RECORD-RETAINABLE now takes from 7001(e) (see ESIGN-F10).
- Evidence: comparison of the fetched texts with the specification, the issue file and the manifest. No probe: there is no code for these sections.
- Fix: Issue entries for 7003 and for 12 CFR 609.945 and 609.950 (kind gap). An "Out of scope" line for the notices of 7003(b). Owner decision: pin 12 CFR part 609 subpart D and 609.945, and add 609.945 as a second authority of ESIGN-RECORD-RETAINABLE. Files: `specs/regimes/esign.md`, `specs/regimes/issues/esign.md`, then `pack/manifest.yaml` and `builders/sources.yaml` if pinned.

### ESIGN-F07 The case holds one consent; a loan with two or more consumers cannot be recorded
- Severity / dimension / confidence: S2 / A, C / likely.
- Regulation: 7001(c)(1), pinned: information "be provided or made available to a consumer in writing ... if— (A) the consumer has affirmatively consented to such use". The condition is on the consumer who gets the record.
- Repository: `pack/input.schema.json:11` (`recipient_is_consumer`: "false: no recipient is a consumer") and `:42-56` (one `consent` object); `specs/regimes/esign.md:13-20` (Scope says "the consumer"); no issue entry; no out-of-scope line.
- What is wrong: A joint loan (two spouses) is usual for an ACA. When each of two consumers gets a required record electronically, each one must consent, get the statements and show access. The schema has one consent, one statement and one withdrawal. A file where one consumer consented and the other did not can be recorded only as one of the two. The specification does not say which. The FCRA regime of this repository has a rule for each consumer, so the gap is specific to this regime.
- Evidence: comparison of the schema with the text. No probe: the fact cannot be put in a case.
- Fix: Specification first: say in Scope that the case is one consumer, or make the consent facts a list with one entry for each consumer who gets a required record electronically, with the rule that the worst outcome of a consumer is the outcome of the rule. Minimum: an issue entry (kind gap) and a sentence in the `scope_note`. Files: `specs/regimes/esign.md`, `specs/regimes/issues/esign.md`, `pack/input.schema.json`, `rules.py`, tests.

### ESIGN-F08 Each rule message states the compliant condition, also in a finding that failed
- Severity / dimension / confidence: S3 / D / confirmed (rendered paragraphs).
- Regulation: not a text conflict. The conflict is with the record: the "Condition" of a finding must say what the record showed.
- Repository: `rules.py:91, 105, 126, 190, 207, 218, 224, 240, 291, 307, 328, 358, 369, 391, 412-424` (20 fixed sentences); `compliance_common/templates/examiner.py` `_condition` (uses the message as the Condition); catalog `action` of each rule.
- What is wrong: The message is the rule in the present tense. For `not_satisfied` the paragraph says the opposite of the finding. The `action` is "Record ..." for each outcome. A recorded failure is not closed when a person records it again.
- Evidence: probe2 on the fixture `fails`: "Requirement: ESIGN-STATEMENT-CONSPICUOUS, 15 U.S.C. 7001(c)(1)(B): The statement before consent must be clear and conspicuous. Condition: The statement is clear and conspicuous. Basis: Not satisfied: the facts break the rule." And: "Condition: The lender stops electronic delivery after a withdrawal of consent (15 U.S.C. 7001(c)(4)). Basis: Not satisfied". Probe3: a consent on 2026-03-06 after a record on 2026-03-05 gives "Condition: The consumer consents affirmatively before the lender uses the electronic record", with no date.
- Fix: `rules.py`: one message for each outcome that names the recorded facts (for example "The consent is dated 2026-03-06; the first electronic-only required record is dated 2026-03-05."). Catalog: an action for `not_satisfied` that is different from the action for a missing fact, if the catalog format permits it. Tests: assert that a `not_satisfied` message has the dates.

### ESIGN-F09 "The statement" names three different statements
- Severity / dimension / confidence: S3 / D / confirmed.
- Regulation: 7001(c)(1)(B) "a clear and conspicuous statement"; (c)(1)(C)(i) "a statement of the hardware and software requirements"; (c)(1)(D)(i) "a statement of (I) the revised hardware and software requirements ... and (II) the right to withdraw consent". Three statements.
- Repository: `prompts/esign.md:44` and `specs/regimes/esign.md:31` (the term: "The statement is the statement that the consumer gets before consent"); `rules.py:307` (message of ESIGN-CHANGE-WITHDRAWAL-TERMS: "The statement gives the right to withdraw with no fee and with no new condition or consequence."); `esign.yaml:127` ("After such a change, withdrawal must have no fee ..."); `esign.yaml:104` and `:120`.
- What is wrong: In the message of ESIGN-CHANGE-WITHDRAWAL-TERMS, "the statement" is the revised statement after a change. By the defined term it is the statement before consent. The narrator must use the term exactly. The catalog sentence drops that the duty is the content of the revised statement, and "such a change" has nothing before it in a paragraph. "New condition" is used for "condition ... that was not disclosed under subparagraph (B)(i)".
- Evidence: comparison of the lines above with the three passages.
- Fix: Specification and prompt terms: "the consent statement" ((B)), "the requirements statement" ((C)(i)), "the revised statement" ((D)(i)). Use them in `rules.py` messages, catalog `requirement`, `action`, `label` and `why`. `esign.yaml:127`: "After a change with a material risk, the revised statement must give the right to withdraw consent with no fee and with no condition or consequence that the consent statement did not disclose."

### ESIGN-F10 ESIGN-RECORD-RETAINABLE says "must"; 7001(e) says that effect "may be denied"
- Severity / dimension / confidence: S3 / B, D / likely.
- Regulation: 7001(e), pinned: "the legal effect, validity, or enforceability of an electronic record of such contract or other record may be denied if such electronic record is not in a form that is capable of being retained and accurately reproduced". It is a rule about validity. It states a possible consequence, not a duty.
- Repository: `esign.yaml:159` ("Each required electronic record must be in a form ..."); `rules.py:391`; `specs/regimes/esign.md:41` (validity is out of scope) against `:418-434`; `prompts/esign.md:53` ("Do not say that ... a record is valid or invalid").
- What is wrong: The catalog makes a "must" from a "may be denied". A `not_satisfied` outcome gives Non-Compliant from a provision that only permits a denial of effect. The regime puts validity out of scope and takes this rule from a validity provision. The "must" exists in 12 CFR 609.945 (fetched, not pinned; see ESIGN-F06).
- Evidence: comparison of the catalog line with the pinned sentence.
- Fix: Specification: say in the requirement that (e) states a consequence, and that the rule tests the condition of that consequence. Catalog: "If a required electronic record is not in a form that entitled parties can keep and accurately reproduce, its legal effect may be denied." Or add 12 CFR 609.945 as an authority after a pin and keep "must" with that cite. Owner decision: whether `not_satisfied` here gives Non-Compliant or Potential Issue.

### ESIGN-F11 ESIGN-ACCESS-DEMONSTRATION is `satisfied` from equal form names; the reading is not recorded
- Severity / dimension / confidence: S3 / B, C / likely.
- Regulation: 7001(c)(1)(C)(ii), pinned: "in a manner that reasonably demonstrates that the consumer can access information in the electronic form that will be used".
- Repository: `specs/regimes/esign.md:302`; `rules.py:242-271` (`shows_access` is read only when it is false; `form != used` is a text comparison of two free strings); `rules.py:329-336` (ESIGN-CHANGE-NEW-DEMONSTRATION needs `shows_access: true`); `pack/input.schema.json:37, 53, 54`; no issue entry.
- What is wrong: "Reasonably demonstrates" is a judgment. The rule replaces it with equality of two free-text names ("pdf" and "pdf"). The result of the check (`shows_access`) is not needed for `satisfied`. The second rule that reads the same clause needs it. The reading is the method of the institution, not the text, and the issue file does not record it.
- Evidence: probe P9. Base case, `shows_access` not recorded. Output: ESIGN-ACCESS-DEMONSTRATION `satisfied`, `Compliant`.
- Fix: Specification: `satisfied` needs the recorded result `shows_access: true`; equal forms without it give `unable_to_determine`; different forms give `review_required` as now. Or keep the rule and write an issue entry that names the equality test as the method of the institution. Code: `rules.py:242-271`. Catalog: a field entry for `consent.shows_access`. Tests: AccessTests.

### ESIGN-F12 Missing facts that are wrong, or that a finding does not name
- Severity / dimension / confidence: S3 / C, D / confirmed (probes).
- Regulation: not a text conflict. The conflict is with the specification: `esign.md:82` ("`unable_to_determine`: the consent, its manner or one of the dates is not recorded") and `:22`.
- Repository: `rules.py:110-112` (no electronic-only record gives the missing fact `electronic_records`); `rules.py:137` and `:277` (`is None`: an empty list is not missing here, but it is missing at `:112`, `:371`, `:393`); `rules.py:156-157` (no consent gives the missing fact `consent.date`); `esign.yaml:170-177, 186, 190, 206` (a field entry belongs to one rule).
- What is wrong, in four parts:
  1. When each record was also given on paper, ESIGN-CONSENT-AFFIRMATIVE is `unable_to_determine` and the record says that `electronic_records` is missing. The list is recorded. No fact can close the finding. The paper copy met the writing requirement, so the specification needs an outcome for this case.
  2. When the case records that the consumer gave no consent, the missing fact is `consent.date`. The sheet then asks for the date of a consent that does not exist.
  3. An empty `electronic_records` list is "not recorded" for three rules and "no record" for ESIGN-CONSENT-NOT-WITHDRAWN and the dated change rules, which then give `satisfied`.
  4. A missing fact that two or more rules read has a catalog entry for one rule only. The paragraphs of the other rules name no missing fact.
- Evidence: probe P5: `electronic_records: [{... electronic_only: false}]` gives ESIGN-CONSENT-AFFIRMATIVE `unable_to_determine`, missing `['electronic_records']`, `Potential Issue`. Probe P6: `consent: {given: false}` gives missing `['consent.date']`. Probe P4: `withdrawal: {withdrew: true, received_date: 2026-03-04}`, `electronic_records: []` gives ESIGN-CONSENT-NOT-WITHDRAWN `satisfied` while three other rules report the list as missing. Probe P4b: the same for the change rules. Probe3: `consent.given` not recorded gives for ESIGN-ACCESS-DEMONSTRATION the Condition "The consumer consents or confirms electronically in a manner that reasonably shows access (15 U.S.C. 7001(c)(1)(C)(ii))" with no missing fact; a record with `required_record` not recorded gives the same for ESIGN-RECORD-RETAINABLE.
- Fix: Specification: ESIGN-CONSENT-AFFIRMATIVE gets an outcome for "no required record was given only electronically" (the owner selects `satisfied` or a `does_not_apply` outcome); say that an empty list with `electronic_record_used: true` is not recorded; say what ESIGN-STATEMENT-TIMING and ESIGN-HARDWARE-SOFTWARE-STATEMENT give with no consent (the issue entry "ESIGN-STATEMENT-TIMING: no consent" says that the specification does not say). Code: the lines above. Catalog: let a field entry name each rule that reads it (a glob such as `ESIGN-*` where all rules read it), or change `examiner._condition`. Tests: one case for each part.

### ESIGN-F13 Citations name the parent clause where the statute has a numbered subclause
- Severity / dimension / confidence: S3 / B / confirmed (the subclauses are in the pinned text).
- Regulation: 7001(c)(1)(B)(i) has "(I) any right or option ..." and "(II) the right of the consumer to withdraw ...". (B)(iv) has "(I) how ... obtain a paper copy" and "(II) whether any fee will be charged". (D)(i) has "(I) the revised hardware and software requirements" and "(II) the right to withdraw consent without the imposition of any fees".
- Repository: `specs/regimes/esign.md:167, 185, 257, 275, 334, 353` and the same cites in `esign.yaml:46, 54, 86, 94, 118, 126`.
- What is wrong: Six requirements cite the clause, not the subclause that holds the duty. ESIGN-STATEMENT-PAPER-COPY and ESIGN-STATEMENT-PAPER-COPY-FEE have the same cite and the same quote, so a finding does not show which half failed. The Output Contract of the prompt forbids a parent paragraph in the narrative.
- Evidence: comparison of the cites with the pinned lines 30, 33 and 40.
- Fix: Specification: cite (B)(i)(I), (B)(i)(II), (B)(iv)(I), (B)(iv)(II), (D)(i)(I), (D)(i)(II). Then `check_regime_spec.py --export esign` and the catalog cites (the test `test_each_catalog_cite_is_the_citations_of_the_requirement` proves them).

### ESIGN-F14 Loose terms against the text
- Severity / dimension / confidence: S3 / D / likely.
- Regulation and repository, term by term:
  - "The lender stops electronic delivery after a withdrawal" (`rules.py:126`, `prompts/esign.md:34`, `specs/regimes/esign.md:96`). 7001(c)(1)(A) and (c)(4) do not tell the lender to stop. They say that an electronic record meets the writing requirement only when the consumer "has not withdrawn such consent". The code is right (it tests records that were given only electronically). The sentence states a duty that the text does not have.
  - "An older law requires" (`rules.py:358`, `esign.yaml:143`, `specs/regimes/esign.md:382`). 7001(c)(2)(B): "a law that was enacted prior to this chapter expressly requires a record to be provided or made available by a specified method that requires verification or acknowledgment of receipt". The wording drops "expressly", "by a specified method" and the date. The pinned note says that "this chapter" is Pub. L. 106-229 of June 30, 2000. The schema field `receipt_acknowledgment.required_by_prior_law` has no description.
  - "Manner" has two meanings: affirmative or not (`specs/regimes/esign.md:78, 82`; catalog action `esign.yaml:16`) and electronic, paper or oral (`input.schema.json:50`; `esign.md:300`). ESIGN-CONSENT-AFFIRMATIVE does not read `consent.manner`.
  - The message of ESIGN-COVERAGE (`rules.py:91`) is the same for `does_not_apply`. It does not say which fact removed the loan (no consumer, no writing requirement, no electronic record, not in commerce, or a consent before October 1, 2000).
- What is wrong: each term differs from the passage that it names.
- Evidence: comparison.
- Fix: `rules.py` messages, catalog `requirement` sentences, schema descriptions, specification lines 78 to 82 and 96, prompt line 34 (through `builders.build body`).

### ESIGN-F15 ESIGN-STATEMENT-PAPER-OPTION when the consumer has no paper option
- Severity / dimension / confidence: S3 / B / question (for counsel).
- Regulation: 7001(c)(1)(B)(i), pinned: "informing the consumer of (I) any right or option of the consumer to have the record provided or made available on paper or in nonelectronic form".
- Repository: `specs/regimes/esign.md:156-160` ("each right or option"); `rules.py:413-414`; `input.schema.json:82` (no description).
- What is wrong: "Any right or option" can mean that a lender with no paper option has nothing to state. The rule has two values. A reviewer who records `states_paper_option: false` for that lender gets `not_satisfied`. ESIGN-STATEMENT-WITHDRAWAL-RIGHT handles the word "any" for conditions, consequences and fees (an empty list). This rule does not.
- Evidence: comparison; no probe (the outcome follows the recorded flag).
- Fix: An issue entry (kind unclear) with the question for counsel. Until the answer, a description on the schema field that says how to record a lender with no paper option.

### ESIGN-F16 The result mapping is not in the specification; an unknown coverage hides a recorded failure
- Severity / dimension / confidence: S4 / C / confirmed (probe).
- Regulation: none.
- Repository: `rules.py:451-466`; `specs/regimes/esign.md:33-37` (rule order only).
- What is wrong: The specification does not say how rule outcomes give the classification, the status and the compliance result. The code decides it. With ESIGN-COVERAGE `unable_to_determine`, a `not_satisfied` rule gives the result "Unable To Determine". The FCRA evaluator gives "Non-Compliant" in the same position (`compliance_mcp/fcra/rules.py` `_compliance_result`). A covered loan with a missing fact has the status "Determined" and the result "Potential Issue".
- Evidence: probe P7: `recipient_is_consumer` removed, `consent.affirmative: false`. Output: `Unable To Determine / Unable To Determine / Unable To Determine` with ESIGN-CONSENT-AFFIRMATIVE `not_satisfied`.
- Fix: Add a section "Result" to the specification with the mapping. The owner decides the case of P7.

### ESIGN-F17 Tests: boundaries and cases with no test
- Severity / dimension / confidence: S4 / E / confirmed (read of the test file).
- Repository: `tests/test_esign_evaluator.py`.
- What is wrong: Two tests expect answers that this audit disputes: line 151 (consent on the record date is `satisfied`, ESIGN-F03) and line 210 (no (B) statement fails the hardware rule, ESIGN-F04). No test exercises: a new confirmation before the change or before the revised statement; a revised statement on the day of the next record; a consent with a time on the record date; a hardware statement decided by time of day; two or more records (the first electronic-only record of several); a list where each record is also on paper for ESIGN-CONSENT-AFFIRMATIVE; an empty list with a withdrawal or a change; an unknown coverage with a recorded failure; a withdrawal with an effect date and no receipt date; `elected_after_change_failure` with `withdrew: true`; an agricultural loan to an individual. The boundary of October 1, 2000 has both sides tested.
- Fix: add the cases with the steps of ESIGN-F01 to ESIGN-F05 and ESIGN-F12.

### ESIGN-F18 Limits of the schema and of the sample case
- Severity / dimension / confidence: S4 / C / confirmed (read).
- Repository: `pack/input.schema.json:138-145`; `:42-56`; `sample_loan.json` (`esign_case`).
- What is wrong: `receipt_acknowledgment` is one object for the loan. 7001(c)(2)(B) is a rule for each record, so two records with different results cannot be recorded. No fact says that a record is inside the scope of the consent (one transaction or identified categories); "consented to such use" in (c)(1)(A) is then the judgment of the person who records `consent.given`. The `esign_case` of `sample_loan.json` has `electronic_record_used: false`, so the sample run shows only ESIGN-COVERAGE `does_not_apply`. The review date 2024-06-01 of the sample and 2026-06-01 of the tests need no yearly number.
- Fix: move the two receipt facts to the record items; add a description to `consent.given`; consider a sample case that reaches the consent rules.

## Known issues review

- Definitions in 15 U.S.C. 7006 are not pinned | class 3 | 7006(1) (fetched) changes the answer of ESIGN-COVERAGE; pin it and fix the coverage (ESIGN-F01).
- ESIGN-COVERAGE: interstate or foreign commerce | class 1 | The text does not say when a loan affects commerce; the default "in commerce" is the more restrictive reading and is recorded; counsel decides.
- ESIGN-CONSENT-NOT-WITHDRAWN: no value for the reasonable period | class 1 | The text gives no number; `review_required` is right until the institution sets a value.
- No institution policy file | class 3 | The specification already holds an institution policy (each natural person is a consumer) inside a V requirement; if the owner keeps it, it needs a policy source and a P or S requirement (ESIGN-F01).
- ESIGN-RECORD-RETAINABLE reaches more than consumer records | class 2 | The pinned (e) has no word "consumer", so by the text it reaches each record that a law requires in writing; the owner decision limits the regime; change the status to `applied` and note that (c)(5) and a non-consumer recipient also remove the (e) check.
- Preservation of the content and time of disclosures | class 2 | (c)(2)(A) gives no duty of its own; the out-of-scope line already holds it; close.
- Effect of no electronic consent on a contract | class 2 | (c)(3) is a validity rule; out of scope; close.
- Records retention | class 2 | (d) says how an electronic record meets a retention requirement of other law; no duty on one file at origination; close, and see ESIGN-F06 for 12 CFR 609.945.
- Validity, signature and agency provisions | class 2 | (a), (b), (g), (h), (i), (j) give no duty that one loan file shows; close.
- Proximity of posted notices | class 2 | (f) is about posted notices, not a loan file; close.
- Student loans and government guaranteed loans | class 2 | Each date of the Effective Date note (b) is before 2002, so a loan at origination today is after each one; close.

## Narrative facts

- Messages: 20 of 20 rules have one fixed sentence that restates the rule for each finding outcome (`not_satisfied`, `unable_to_determine`, `review_required`). 0 messages vary with the facts (no date, record id or value; no f-string in `rules.py`). 4 rules have a second fixed sentence: the three change rules ("No change of the hardware or software requirements created a material risk." and "It is not recorded whether the requirements changed.") and ESIGN-RECEIPT-ACKNOWLEDGMENT ("No record of the loan has such a requirement."). Total: 23 fixed strings.
- So the Condition of each finding repeats its Requirement. For `not_satisfied` it states the compliant condition (ESIGN-F08). For `unable_to_determine` the only fact-specific words are the "missing:" labels that `examiner.py` adds, and they are absent when the missing fact belongs to another rule in the catalog (ESIGN-F12 part 4).
- Longest `cite` lists in the catalog: ESIGN-COVERAGE (3 cites); then ESIGN-CONSENT-NOT-WITHDRAWN, ESIGN-CHANGE-REQUIREMENTS-STATEMENT and ESIGN-CHANGE-NEW-DEMONSTRATION (2 cites each). The other 16 rules have 1 cite.
- Long `requirement` sentences: none. The longest are 19 words (ESIGN-COVERAGE, ESIGN-STATEMENT-PAPER-OPTION). No sentence explains the regulation at length.
- Paragraph size: the fixture `fails` gives 19 paragraphs, each in the full form, the longest 70 words against the limit 115.
- Routing: each of the 52 field entries has `route: refer`; `who` is "loan operations" or "compliance reviewer". No duty of the institution goes to the customer.
- One `action` for each rule serves each outcome. Each starts with "Record". It does not close a `not_satisfied` finding.

## Proposed plan steps

0. Owner decisions before the steps (not a step for an agent): (a) ESIGN-F01: follow 7006(1), or keep the wider class as institution policy; (b) ESIGN-F03: same day is `unable_to_determine`, or keep "on or before" as a recorded reading; (c) ESIGN-F05 and ESIGN-F07: full fix or issue entry only; (d) ESIGN-F10: the result of a failed ESIGN-RECORD-RETAINABLE; (e) ESIGN-F06: pin 12 CFR part 609 or not.
1. Pin 15 U.S.C. 7006 (and 7004, 7003 if decided). Findings: F01, F05, F06. Files: `compliance_mcp/esign/pack/sources/`, `pack/manifest.yaml`, `builders/sources.yaml`. Check: `scripts/check_regime_spec.py esign` (hashes).
2. Specification revision 3, coverage: ESIGN-COVERAGE with the authority 7006(1), the purpose fact and the new outcomes; the policy requirement if decided; "Out of scope" and line 24 changed; issue entries revised. Findings: F01. Files: `specs/regimes/esign.md`, `specs/regimes/issues/esign.md`. Check: `check_regime_spec.py esign`, then `--export esign`.
3. Specification, time rules: order of change, revised statement and new confirmation, with the authority (C)(i); the same-day rule for the consent, the confirmation and the change rules; issue entries for the readings. Findings: F02, F03. Files: `specs/regimes/esign.md`, `specs/regimes/issues/esign.md`. Check: `check_regime_spec.py esign`.
4. Specification, statements and small points: the three statement terms; the hardware rule does not depend on the consent statement; an outcome for "no electronic-only record"; the empty list; no consent in the two timing rules; ESIGN-ACCESS-DEMONSTRATION needs the recorded result; subclause cites; the section "Result"; issue entries for 7003, part 609, exemptions, joint consumers and the paper option question; class 2 entries closed. Findings: F04, F06, F07, F09, F11, F12, F13, F15, F16. Files: `specs/regimes/esign.md`, `specs/regimes/issues/esign.md`, `specs/regimes/README.md` (count of deferred issues). Check: `check_regime_spec.py esign`, `--export esign`, `--current esign`.
5. Evaluator and schema, coverage: the purpose fact and the new ESIGN-COVERAGE. Findings: F01. Files: `compliance_mcp/esign/rules.py`, `pack/input.schema.json`, `tests/test_esign_evaluator.py` (CoverageTests), `tests/fixtures/regimes/esign.json`, `sample_loan.json` if the fact is needed there. Check: `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_esign_evaluator`; `PYTHONPATH=tests scripts/trace_spec.py esign`.
6. Evaluator and schema, time rules: record time or order facts; `_consent_affirmative`, `_access_demonstration`, `_change_statement`, `_change_demonstration`. Findings: F02, F03. Files: `rules.py`, `pack/input.schema.json`, `tests/test_esign_evaluator.py` (ConsentTests line 151, AccessTests, ChangeTests). Check: new tests `test_confirmation_before_the_change_fails`, `test_confirmation_before_the_revised_statement_fails`, `test_same_day_consent_is_unable`; trace_spec.
7. Evaluator, statements and lists: remove the coupling at `rules.py:226`; the outcome for no electronic-only record; one rule for an empty list; no `consent.date` request when there is no consent; `shows_access` for `satisfied`. Findings: F04, F11, F12. Files: `rules.py`, `tests/test_esign_evaluator.py` (line 206-210 and new cases). Check: unittest; trace_spec.
8. Evaluator and schema, exemption and receipt facts on the record (if decided): `consent_exempt` on a record; the receipt facts on a record. Findings: F05, F18. Files: `rules.py`, `pack/input.schema.json`, tests. Check: new test `test_an_exempt_record_before_consent_does_not_fail`.
9. Evaluator messages: one message for each outcome with the recorded dates and record ids; a coverage message that names the fact that removed the loan; the words of ESIGN-F14. Findings: F08, F09, F14. Files: `rules.py`, tests (assert the dates in a `not_satisfied` message). Check: unittest; `SampleCaseTests` (word limit).
10. Catalog: subclause cites; the three statement terms; ESIGN-RECORD-RETAINABLE wording; ESIGN-RECEIPT-ACKNOWLEDGMENT wording; ESIGN-COVERAGE requirement; field entries for the new facts and for `consent.shows_access`; field entries that name each rule that reads them. Findings: F01, F09, F10, F12, F13, F14. Files: `compliance_common/templates/catalog/esign.yaml`. Check: `test_each_catalog_cite_is_the_citations_of_the_requirement`, `test_each_missing_fact_has_words`, trace_spec.
11. Registry and prompt: `regime.yaml` `scope_note` (consumer by purpose, one consumer, exemptions); prompt body lines 33 and 34 and the Terminology block, through `python3 -m builders.build body --domain esign --file <body file>`. Findings: F01, F09, F14. Files: `compliance_mcp/esign/regime.yaml`, `prompts/esign.md`. Check: `python3 -m builders.build verify-prompts --domain esign`.
12. Tests, remaining gaps: the cases of ESIGN-F17 that the steps above did not add. Files: `tests/test_esign_evaluator.py`. Check: unittest; `PYTHONPATH=tests scripts/trace_spec.py esign`; `scripts/trace_spec.py --matrix` for `docs/traceability.md`.
