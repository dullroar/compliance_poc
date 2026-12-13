---
gist: "Read me when: a step of plan regaudit or of a regime plan needs a decision of the owner or of the plan author: the suite conventions S-1 to S-4, the release version, the page limits, or how an open question was decided."
---

# Decisions for plan regaudit

The owner asked for the work on 2026-12-11 in one message, read the defaults and the questions of the plan author, and answered on the same day. Part 1 holds what the owner said. Part 2 holds the defaults of the author that the owner accepted. Part 3 holds the questions that the owner gave to the plan author, with the answers. The answers for one regime are in [regime-decisions.md](./regime-decisions.md).

No lawyer reviewed an answer in this file or in `regime-decisions.md`. The owner is not a lawyer, and the plan author is a model. Each answer is a reading that counsel must confirm. The documents of the repository say this plainly.

## Part 1. Decided by the owner on 2026-12-11

### The request

1. **Audit each regime against its regulation**, with a frontier model, for completeness, accuracy of the implementation and language. A regime that passes gets a pull request with the text "Passed audit against regs by Fable 5.2 High." Result: no regime passed, so no such pull request exists.
2. **A series of plans:** one for each regime that needs work, and one for the overall changes, which also drives the others as a loop of loops.
3. **No local model in testing from now on.** The owner puts them back later. The repository memory is `memory/claude-only-testing.md`.
4. **Claude only.** Usage credits and budget are ample. Opus orchestrates Sonnet workers.
5. **Tighter narratives, first.** The loan-officer text is very tight: what to get and why. The examiner text has more detail, but it points to the regulation and does not explain it. The aim is both on a printed page. This work runs before the regime plans, updates the builder agent, gives each built agent a new version, and raises the release version by a full version.
6. **The audience is an examiner first.**

Decisions of earlier dates that still hold: the purpose of the repository and the exclusions (2026-12-09: no funds pricing, no loan servicing, no general ledger); the legal reading is not proven and the documents say so (2026-12-09); the regime decisions of 2026-12-10 that the issue files record.

### The answer to the defaults and the questions (the same day)

7. **Each default of the plan author is accepted.** "Per both the owner-decisions.md and open-questions.md, I accept your recommendations."
8. **The plan author decides each question that was left open.** "For those left open, do your best based on your understanding of the regs, interpretations from trusted sources (Federal sites, legal review sites, Farm Credit organization sites - both the FCA but others - the FCC, the ACAs, the FCBs and ACBs, etc.) I could do no better." Such a decision can replace an owner decision of 2026-12-10 when the sources support it.
9. **The loan origination proof of concept is left alone for now.** A plan is active there. Its audit comes in a later session.
10. **The memories of the repository are brought up to date first**, so that the orchestrator of this plan starts with them. Done before this plan was merged.

## Part 2. Defaults of the author, accepted by the owner on 2026-12-11

11. **Suite convention S-1: a recorded failure in a file whose coverage is not determined is a Potential Issue.** When a rule finds a failure in the record, and the coverage rule of the regime is `unable_to_determine`, the classification is "Potential Issue" and the status is "Unable To Determine". It is not "Non-Compliant": the regime does not know that the duty applies. The finding line still shows the failure. **This reverses the method of two regimes:** `atr` (the method section of `specs/regimes/atr.md`, accepted on 2026-12-10) and `fcra` (an applied issue). The audits of `mla`, `respa` and `esign` asked for the same convention. The generator switch `SUITE_S1` in `tools/make_regime_plans.py` adds the convention to the last specification step and the last evaluator step of each regime plan.
12. **Suite convention S-2: a duty whose time limit has not passed is not a failure.** When the record lacks the act and the last day for the act is after the review date, the outcome is `unable_to_determine`, with the last day in the message. It is `not_satisfied` only after the last day. Six regimes report a failure too early today (`terr`, `brr`, `ecoa`, `elig`, `respa`, `hpml`), and their plans fix it. No owner decision of an earlier date is reversed.
13. **The forms and their limits** are in [formats.md](./formats.md): a rule message of at most 25 words; an examiner line of at most 60 words; 420 words of findings for a regime with 12 findings or fewer, 900 in each case; a loan-officer line of at most 30 words and a sheet of at most 250 words; both texts of a regime in 500 words for the sample loan. A page is a page for one regime. The report of a loan with 19 roles has more than one page. 
14. **A model writes only the examiner narrative of a regime** (at most 80 words). Code writes the findings and the loan-officer sheet. The catalog option `templates: model` is retired. Reason: the measured cost of the old design is in [why-so-long.md](./why-so-long.md), and a text that code writes cannot explain a regulation wrongly.
15. **The request guard has one bound again: 100 000 bytes for each role.** The bound of 250 000 bytes for the auditor is removed. The target for each request is 60 000 bytes.
16. **The release version.** The repository has no release version today: no tag, no release and no version file. The reading of the author: each built agent prompt and both builder prompts get the agent version 1.0.0 (step `z05-release-versions`), and the owner puts the tag `v1.0.0` on the merge commit. The evaluator versions and the pack versions follow their own changes, as `docs/design/versions-live-in-artifacts.md` says.
17. **The live check uses Claude Haiku 5.5 through the Anthropic API**, inside the budget of USD 20 that `AGENTS.md` sets (about USD 18.87 was open on 2026-12-11). The step stops if its reservation does not fit. A higher budget is a decision of the owner.
18. **Official interpretations are pinned where a result depends on them.** Supplement I to 12 CFR part 1002 (`vmi`), part 1003 (`hmda`) and part 1026 (`hpml`, `trid`). Each is a large file, and the supplement of part 1026 is in two packs. (After the decisions of part 3, `atr` also pins the supplement of part 1026 and `ecoa` the supplement of part 1002.) The operator can waive one (step `a11-pin-sources`).
19. **The cross-regime auditor runs after the regimes** (stage 2 of the series), because its rules read their results.
20. **The plan folders stay apart.** One folder for each regime plan, so that the driver can run each as a plan. Archive the 20 folders together after the run.

## Part 3. Decided by the plan author for the owner on 2026-12-11

The owner gave each open question to the plan author (item 8). This part holds the method, the decisions for the suite, and the list of the owner decisions of 2026-12-10 that a new decision replaces. The answer to each question of one regime, with its sources and its confidence, is in [regime-decisions.md](./regime-decisions.md) and in the part "Decisions" of the `plan.md` of that regime plan. That file holds 135 questions: 48 with a default that the owner accepted, and 87 that the plan author decided or confirmed from sources.

### The method

21. **How a question was decided.** One model session for each regime read the question, the audit report and the pinned text. It then read primary sources on the open web: the eCFR, the Federal Register and the United States Code at govinfo.gov, the pages of the Farm Credit Administration, the Consumer Financial Protection Bureau and the other agencies, and pages of the Farm Credit Council. It wrote the answer, each source with its URL and what the source says, and a confidence (high, medium or low). The plan author read each answer and changed one (`hmda`: a fiduciary application that is not originated gives `review_required`, not "Not Covered").
22. **The rules that each answer follows.**
    - A statute, a regulation or a final rule in the Federal Register is a regulatory source. A rule that quotes it gets the mark V, and the plan pins the text.
    - A preamble in the Federal Register is the reading of the agency, not rule text. The plan pins it as a regulatory source. A requirement that quotes a preamble has the paragraph of the regulation as its authority, and the issue file says that the quote is from a preamble (`llim` quotes the preamble of a proposed rule, 75 FR 50936, for the reading of 12 CFR 614.4361; `elig` and `respa` name preambles of final rules).
    - Guidance of an agency (an FCA bookletter, an FCA informational memorandum, a page of questions and answers) is not a regulation. A rule that follows it is institution policy with the mark P, and the issue file names the document, its date and its URL.
    - When the sources are silent or do not agree, the answer is the more restrictive reading or the outcome `review_required`. Silence of the record is never a pass.
    - A worker of the loop has no web access. A source that exists only as a PDF is not pinned. Its exact values are in the plan step, and the issue file names the document, the date, the URL and the sha256 of the copy that the author read.
    - Each answer with the confidence medium or low goes into the part "Decisions that counsel must confirm" of the audit document (step `z06-documents`).

### Decisions for the suite

23. **Suite convention S-3: a failure of institution policy alone is a Potential Issue.** When each rule that is `not_satisfied` has the basis `institution_policy` (mark P or S), and no regulatory rule failed, the classification is "Potential Issue" and not "Non-Compliant". The finding line names the policy. Reason: the regulation does not state the duty, so the suite must not tell an examiner that the regulation was broken. A regime that has its own name for a policy failure keeps it (`vmi`: "Policy Exception").
24. **Suite convention S-4: a file of numbers that the regulation prints is reference data.** A pack value file that holds only numbers that a regulation, its official commentary or a final rule prints has the source type `reference_data` in the manifest, and each record names its source. It is not `institution_policy`. A value that the institution chose stays in a policy file with the mark P. This answers the open question on the type of the pack value files (`atr`, `cev`, `ecoa`, `elig`, `hvcre`).
25. **Regime results next to S-1 and S-3.** `respa`: a failed condition of the affiliated business exemption, with no recorded thing of value outside 12 CFR 1024.14(g), is "Potential Issue" with the status "Review Required"; the texts say that the arrangement has no exemption, not that a referral fee was paid. `vmi`: the classifications are "Prohibited Information Request", "VMI Collection Deficiency" and "Policy Exception". `hvcre`: the rule HVCRE-IMPLEMENTATION (mark P) follows the FCA date of 2026-01-01 for the start of the HVCRE risk weight.
26. **The shared loans.** The one sample loan becomes a loan on a building in a special flood hazard area (`fzd`); no second flood case is added. No third loan file is added for `hvcre`: the sample loan shows the date rules, and the loan in which each regime fails gets a closing date of 2026-01-01 or later for its HVCRE case. The facts are in [shared-work.md](./shared-work.md).
27. **A contact block of an agency in a pinned page is public record.** A page of the Federal Register or of an agency can name a public official and an office telephone. The plan pins such a page as fetched. `AGENTS.md` keeps personal data out of tracked files; the author reads that rule as protection for private persons, borrowers and the owner. The checks `security.personal-data` and `secret_guard.py` pass on such a page. The owner can reverse this for one source: `python3 plans/archive/regaudit/tools/fetch_sources.py waive <source> "<reason>"`. The steps of that regime then use the more restrictive reading.
28. **The auditor compares facts of two regimes; it does not decide a regulation.** Plan `regaudit-auditor` adds ten rules, each institution policy with the mark S: `AUD-FARMER-HVCRE`, `AUD-FARMER-YBS`, `AUD-REGZ-COVERAGE`, `AUD-ESIGN-TRID`, `AUD-ESIGN-RESPA`, `AUD-MARITAL`, `AUD-ESCROW`, `AUD-NATURAL-PERSON`, `AUD-OPEN-DAYS` and `AUD-LENDER-KIND`. A rule states that two cases of one loan record a different fact, and names both values. It does not say which value is correct. When a fact is not recorded, the rule gives no result, and the record lists it as a check that did not run. It is never a failure and never a pass.
29. **Six comparisons are not built, each with its reason** (question 14 of plan `regaudit-auditor`): the electronic appraisal copy of `hpml` and the electronic notice of `brr` against the consent of `esign`; program credit and territory of `ybs`; the business days of `respa`; the reverse mortgage facts; the inquiry facts of `ecoa` and `vmi`. The case files do not record the facts that such a rule needs, or the two regimes define the fact differently. The issue file of the auditor holds each one.
30. **Accepted defaults that the author changed.** Item 7 accepted each default. Five changed after that, because a source or a decision of another regime removed the premise. `fcra`: a lender that gives each consumer the credit score disclosure, with the disclosure recorded, has no duty to recalculate a cutoff score. `respa`: a failed condition of the affiliated business exemption alone is not Non-Compliant (item 25). `elig`: a farm-related service business gets no guard like ELIG-PM-BASIS, and a borrower who will reside in the financed rural home gives `review_required`. `auditor`: the transaction date of `cev` and `elig` joins the comparison of the decision dates, because both schemas define it as the date of the credit decision. Each is in `regime-decisions.md` with its basis.

### Owner decisions of 2026-12-10 that a decision of 2026-12-11 replaces

Item 8 permits this. Each issue file keeps the old decision line and adds the new one.

| Regime | Decision of 2026-12-10 | Decision of 2026-12-11 | Main source | Confidence |
| --- | --- | --- | --- | --- |
| `atr` | demonstration amounts for the annual dollar thresholds | the amounts of 2024 to 2027 that the commentary prints, as reference data | 91 FR 80837; comments 43(e)(3)(ii)-1 and 43(e)(2)(vi)-3 | high |
| `cev` | the dollar thresholds start on 2010-06-24 | they start on 1995-01-04 | 59 FR 46725 | high |
| `esign` | a natural person who borrows is a consumer; no purpose exemption | a consumer by the purpose of the loan; an agricultural or business purpose is Not Covered | 15 U.S.C. 7006(1) | high |
| `fcra` | the pack values start on 2026-01-01 | they start on 2011-12-30 | 76 FR 79308 | high |
| `fzd` | a separate amount for personal property (the reading of the specification, an applied issue; not an owner direction) | one required amount for the building and the personal property together | 12 CFR 614.4930; interagency questions and answers of 2022 | high |
| `llim` | no exception for a grandfathered loan; an advance over the limit is `not_satisfied` | the rule LLIM-TRANSITION-COMMITMENT with the date 2012-07-01; over the limit gives `review_required` | 12 CFR 614.4361(b) | medium |
| `mla` | the use of the largest part of the proceeds decides the primary purpose | Regulation Z decides it; the proceeds test is an aid of the institution. No outcome changes | 32 CFR 232.3(s); comment 3(a)-3 of Regulation Z | high |
| `respa` | the date of a Loan Estimate gives a lender no later time; the disclosure is due at the referral | a lender disclosure with the estimates is in time | 12 U.S.C. 2607(c)(4)(A)(iii) | medium |
| `ybs` | demonstration limits of the pack, measured on the evaluation date; no FCA guidance is relied upon | the FCA definitions as institution policy: age 35 or younger, 10 years or less, gross cash farm income less than 350000, on the date the loan is originally made | FCA Bookletter BL-040 (revised 2023-12-29) | high |
| `ybs` | each attributed person of an entity must qualify | a closely held entity qualifies through one person with a material ownership interest | FCA questions and answers on YBS, question 4 | medium |

The convention S-1 (item 11) also replaces the method of `atr`, an applied issue of `fcra`, and the result of the `mla` lookback rule for a borrower who is not covered (now "Potential Issue"; the ban itself stays).

### What the author did not verify

31. **Limits of the research.** The host `ww3.fca.gov` (the FCA handbook of bookletters and memoranda) did not answer. The author read BL-040 from an archive copy whose sha256 equals the value in the audit report. The eCFR service refused some requests (HTTP 503 and 406), so some answers quote the pinned copy and do not confirm that it is current; step `a11-pin-sources` fetches each source again. Some sources are PDF files that the plan cannot pin (the FCA bookletter, one consent order of the Bureau, the FCA call report instructions, which the author did not read). The pre-2024 definitions of `ybs` were not read in full, so a loan made before 2024-01-01 gets "Unable To Determine". For `elig`, the FCA documents on other credit needs and on moderately priced rural housing were not read. The decisions for the auditor rest on the schemas of the regimes and on pages of the Bureau and of a law school mirror of the CFR, not on the eCFR. No answer was checked by a lawyer.
