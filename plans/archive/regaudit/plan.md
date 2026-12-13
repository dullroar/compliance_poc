---
gist: "Read me when: you run or review the plan that brings each compliance regime in line with its regulation audit of 2026-12-11, makes the examiner text and the loan-officer text of a regime fit on a printed page, and runs one plan for each regime as a series."
---

# Plan: regulation audit

This file is the high-level plan. See [spec.md](./spec.md) for requirements and protected checks. The decisions of the owner of 2026-12-11 and the defaults of the author are in [reference/owner-decisions.md](./reference/owner-decisions.md). The contract of the tight forms is [reference/formats.md](./reference/formats.md). The work of this plan is in `steps/`. The work of each regime is in its own plan, `plans/archive/regaudit-<key>/`.

## Approach

**What the owner asked for (2026-12-11).** An audit of each regime against its regulation, by a frontier model, with an eye toward completeness, accuracy and language. A series of plans: one for each regime that needs work, and one for the overall changes that also drives the others as a loop of loops. Claude only, with Opus as the orchestrator and Sonnet as the workers. No local model in testing. An explanation of why the narratives are long, and both narratives of a regime on a printed page. A full step of the release version. The audience is an examiner first.

**What the owner decided next (2026-12-11).** The owner accepted each default of the plan author. For the questions that were left open, the owner told the plan author to decide them from the regulation text and from trusted sources: federal sites, the Farm Credit Administration, Farm Credit System institutions and legal review sites. The answers are in [reference/owner-decisions.md](./reference/owner-decisions.md) (the suite) and [reference/regime-decisions.md](./reference/regime-decisions.md) (each regime), with the basis of each. No lawyer reviewed an answer.

**What the audit found.** Claude Fable 5.2 at high effort audited the 18 regimes and the cross-regime auditor: one agent for each, with the pinned regulation text, the specification, the evaluator, the tests, the catalog and the prompt, and with probe inputs that ran against the evaluator. Each report is in [reference/audits/](./reference/audits/). The brief of the audit is [reference/audit-brief.md](./reference/audit-brief.md). No regime passed. The reports hold 65 findings of the highest severity (a wrong answer for a record that an examiner can meet), 65 of the second (a duty or an exception inside the scope of the regime that no requirement holds), and 146 on a wrong term, a wrong citation or a misleading message. The most frequent wrong answer: a regime reports a failure before the time limit of the duty has passed.

**Why the texts are long.** The measurement is in [reference/why-so-long.md](./reference/why-so-long.md). In short: a finding states the requirement of the regulation again, then the condition in almost the same words, then a fixed sentence on the basis and one on the effect. The loan-officer text does the same. The request to the model carries the full record: each satisfied rule and each authority with its quote. The texts that a model writes are a small part of it. So the cure is in the forms and in the request, not in the model.

**Point to the regulation, do not explain it.** [reference/formats.md](./reference/formats.md) is the contract. An examiner finding is one line: what the record shows, the result, and the paragraph. The quote of the paragraph stays in the decision record, where an examiner can open it. The loan-officer sheet has three lists (Get, Do, With others), and each line has a reason of a few words. A model writes one short examiner narrative for a regime, and code writes all other text. The request holds what that narrative needs.

**The opening steps run first, because they change what each regime builds on.** Steps `a01` to `a10` install the wording checker, add a marker to each regime (`narrative_contract`), build the tight forms in the shared code, reduce the request, update the builders and the prompt bodies, and stop the use of local models in testing. After them, each regime still has its old messages and its old catalog, and the marker has the value 1. A regime plan sets the marker to 2 when its own wording passes.

**One regime is one plan.** A script wrote each regime plan from a plan input: [reference/regimes/](./reference/regimes/) holds one file for each regime, with the findings of the audit that the plan acts on, the findings that it does not act on, and the questions for the owner. `tools/make_regime_plans.py` reads the inputs and the template. A regime plan has these kinds of step, in this order: the specification, the evaluator, the rule messages, the catalog, the prompt, and a last script step that runs each check of the regime. A regime plan changes only the files of its regime.

**The closing steps join the results.** The shared loan files and the shared tests follow the changed regimes. The source registry of the builders gets the new pins. The specification index and the documents are revised, the traceability file is written again, and each built agent gets the version 1.0.0. The combined validation runs the full suite in Docker. One operator step checks the tight forms with a real model narrator (`gpt-6-luna` by owner decision, 2026-12-13).

**The plan ends with the specification.** The regime specifications lead the code in each regime plan. Step `z03-spec-revision` brings the index and the suite conventions up to date, step `z09-memory-sweep` brings `memory/` up to date, and step `z10-close` closes the plan specification.

## Who does what

- **The owner** approved `spec.md` and the answers on 2026-12-11, and puts the tag on the release.
- **The orchestrator** is Claude Opus, in a session with the owner. It starts the drivers, does the operator steps or hands them to the owner, reads the log and the step file when a plan stops, and corrects a step file. It does not change a gate to get a pass. It does not change an answer that the decision files record: a new question gets the more restrictive reading and an issue entry, and the orchestrator tells the owner at the end of the run.
- **The workers** are Claude Sonnet at medium effort, one for each agent step, started by `ralph-looper`. Each step has `agent: claude` and `fallback: claude`.
- **Scripts** do the steps that need no judgement.

## Steps

| Step | Goal | Requirement | Who |
| --- | --- | --- | --- |
| `a01-install-checker` | Install the wording checker as a protected script | R2 | script |
| `a02-contract-marker` | Each regime has the marker `narrative_contract`, and the catalog accepts the keys of the tight form | R2 | Sonnet |
| `a03-model-narrative` | A model writes one thing for a regime: the examiner narrative | R3 | Sonnet |
| `a04-examiner-lines` | The examiner findings of a regime are one line for each finding, and the report prints them from one view | R1 | Sonnet |
| `a05-officer-sheet` | The loan-officer sheet says what to get, from where, and why | R1 | Sonnet |
| `a06-request-content` | A model request holds what the narrator needs, and no role needs a bound of its own | R4 | Sonnet |
| `a07-builder-contract` | The builder agents know the tight forms | R5 | Sonnet |
| `a08-prompt-bodies` | No prompt body asks for the old output | R5 | Sonnet |
| `a09-claude-only-testing` | No local model is in a test, a live check or a benchmark until the owner says so | R6 | Sonnet |
| `a10-baseline` | Record the sizes after the opening steps | R1 | script |
| `a11-pin-sources` | OPERATOR: pin the regulation text that the audit found missing | R7 | operator |
| `m01-series` | OPERATOR: run the regime plans of the series | R8 | operator |
| `z01-join` | The shared loan files and the shared tests follow the changed regimes | R9 | Sonnet |
| `z02-source-registry` | The source registry of the builders names each pinned source | R7 | Sonnet |
| `z03-spec-revision` | The specification index is current, and the suite conventions are written down | R9 | Sonnet |
| `z04-traceability` | Write the traceability file again | R9 | script |
| `z05-release-versions` | Each built agent and each builder has the agent version 1.0.0 | R10 | Sonnet |
| `z06-documents` | The documents say what the audit found, what changed and what is open | R11 | Sonnet |
| `z06a-finding-lines` | Each finding line and each page of the two loans is inside its limit | R1 | Sonnet |
| `z07-verify` | Run the combined validation | R12 | script |
| `z08-live-check` | OPERATOR: check the tight forms with a real model narrator | R13 | operator |
| `z09-memory-sweep` | Each memory file is true after the run | R11 | Sonnet |
| `z10-close` | Close the plan specification | R12 | Sonnet |

The steps make one chain: each step depends on the step before it.

## The series

[series.tsv](./series.tsv) lists the regime plans. `tools/series.py` runs them.

- The driver of this plan stops at the operator step `m01-series`. Its gate is `python3 plans/archive/regaudit/tools/series.py verify`: each step of each regime plan is done in the tree of the plan branch.
- `python3 plans/archive/regaudit/tools/series.py run --width 3` then does the work. For each regime plan it makes the branch `plan/regaudit-<key>` from the head of `plan/regaudit`, so the plan has the shared code of the opening steps. It runs the driver of that plan. When each step of the plan is done, it merges the plan branch into `plan/regaudit`.
- The series has two stages. Stage 1 holds the 18 regimes. Stage 2 holds the cross-regime auditor: its rules read the results of the other regimes, so its plan starts from a branch that holds them all.
- You can stop the series and start it again. A plan that is merged is not run again.
- A regime plan has no operator step. The regulation text that the audit found missing is pinned one time, by the operator step `a11-pin-sources` of this plan, before the series starts.
- When each plan is merged, the operator starts the driver of this plan again. The gate of `m01-series` passes, and the closing steps run.

| Plan | Regime | Findings (S1 / S2 / S3 / S4) | Steps |
| --- | --- | --- | --- |
| [regaudit-ybs](../regaudit-ybs/plan.md) | Young, beginning and small farmers and ranchers (12 CFR 614.4165) | 0 / 5 / 9 / 2 | 14 |
| [regaudit-hpml](../regaudit-hpml/plan.md) | Higher-priced mortgage loans (12 CFR 1026.35) | 2 / 3 / 7 / 3 | 16 |
| [regaudit-trid](../regaudit-trid/plan.md) | Coverage and timing of the integrated disclosures (12 CFR 1026.19(e) and (f)) | 4 / 4 / 7 / 2 | 18 |
| [regaudit-hmda](../regaudit-hmda/plan.md) | Home Mortgage Disclosure Act, Regulation C (12 CFR part 1003) | 4 / 4 / 6 / 6 | 17 |
| [regaudit-ecoa](../regaudit-ecoa/plan.md) | Equal Credit Opportunity Act, Regulation B (12 CFR part 1002) | 4 / 4 / 8 / 2 | 21 |
| [regaudit-vmi](../regaudit-vmi/plan.md) | Monitoring information under Regulation B (12 CFR 1002.13 and 1002.5) | 1 / 3 / 9 / 6 | 17 |
| [regaudit-fzd](../regaudit-fzd/plan.md) | Flood zone determination and flood insurance (12 CFR part 614, subpart S) | 5 / 3 / 8 / 4 | 18 |
| [regaudit-hvcre](../regaudit-hvcre/plan.md) | High volatility commercial real estate (12 CFR 628.2) | 1 / 1 / 9 / 6 | 18 |
| [regaudit-auditor](../regaudit-auditor/plan.md) | Cross-regime audit (institution audit policy; no regulation) | 1 / 7 / 7 / 6 | 24 |
| [regaudit-atr](../regaudit-atr/plan.md) | Ability to repay and qualified mortgages (12 CFR 1026.43) | 5 / 4 / 8 / 2 | 23 |
| [regaudit-respa](../regaudit-respa/plan.md) | Real Estate Settlement Procedures Act, origination (Regulation X, 12 CFR part 1024) | 5 / 7 / 11 / 2 | 21 |
| [regaudit-mla](../regaudit-mla/plan.md) | Military Lending Act (32 CFR 232, 10 U.S.C. 987) | 5 / 2 / 8 / 6 | 23 |
| [regaudit-fcra](../regaudit-fcra/plan.md) | FCRA adverse action and risk-based pricing notices (15 U.S.C. 1681m, 12 CFR 1022.70 to 1022.75) | 3 / 2 / 8 / 4 | 22 |
| [regaudit-esign](../regaudit-esign/plan.md) | Consumer consent to electronic records (15 U.S.C. 7001(c)) | 4 / 3 / 8 / 3 | 18 |
| [regaudit-brr](../regaudit-brr/plan.md) | Farm Credit borrower rights at origination (12 CFR part 617) | 4 / 4 / 5 / 2 | 20 |
| [regaudit-elig](../regaudit-elig/plan.md) | Eligibility of the borrower and scope of financing (12 CFR 613.3000 to 613.3030) | 6 / 2 / 11 / 4 | 16 |
| [regaudit-terr](../regaudit-terr/plan.md) | Loans outside the chartered territory (12 CFR 614.4070) | 1 / 1 / 8 / 3 | 10 |
| [regaudit-cev](../regaudit-cev/plan.md) | Collateral evaluation (12 CFR 614, subpart F) | 3 / 3 / 4 / 4 | 19 |
| [regaudit-llim](../regaudit-llim/plan.md) | Lending and leasing limit of a direct lender association (12 CFR 614.4353) | 7 / 3 / 5 / 3 | 18 |

The regime plans have 353 steps in total. S1 is a wrong answer: the evaluator can give a result that the regulation text contradicts. S2 is a gap: a duty or an exception inside the scope with no requirement. S3 is wording or citation: the outcome is right. S4 is a note, not a defect.

## Parallelism

- The steps of this plan run one at a time. The opening steps change the same shared files.
- The regime plans of stage 1 run at the same time, as many as `--width` says. They do not touch the same files: a regime plan changes the files of its regime only. Two exceptions are named in the plan inputs (`touches`): the fixtures of the regime `ybs`, and the audit policy file of the auditor.
- The steps of one regime plan run one at a time.
- After the series, step `z01-join` runs the full suite on the merged result. That is the combined validation of the parallel work. Step `z07-verify` runs it again in Docker with each checker.

## Risks

- **An audit finding is wrong.** The reports are the reading of a model. A worker verifies each finding in the pinned text before it acts. When the pinned text does not support a finding, the worker makes no change and records it. The specification step is the first step of a regime plan, so a wrong finding stops there.
- **A finding rests on text that is not pinned.** The plan inputs name 75 sources: 37 sections and 7 appendices from the eCFR (six of them an official interpretation), and 31 pages (the U.S. Code and the Federal Register at govinfo.gov, and 2 pages of FCA guidance). The operator pins them before the series. Each page names words that the real text holds, so that an error page is not pinned. A source that the operator waives leaves the more restrictive reading and an issue entry.
- **Three sources are large.** Supplement I to 12 CFR parts 1002, 1003 and 1026 are official interpretations of a whole part. Three regimes (`atr`, `hpml`, `trid`) pin the supplement of part 1026 and two (`ecoa`, `vmi`) pin the supplement of part 1002, each in its own pack. The owner can waive one (`fetch_sources.py waive`).
- **The eCFR service refuses requests at some times.** It did so during the audit. `fetch_sources.py fetch` can run again for the sources that failed.
- **A changed rule changes the result of the sample loan.** The regime plans do not change the shared loan files. Step `z01-join` repairs them and records each expected result that changed.
- **A suite convention reverses the method of a regime.** Convention S-1 (a recorded failure with coverage that is not determined is a Potential Issue) changes the regimes `atr` and `fcra`. The owner accepted it on 2026-12-11.
- **The page limit fails for a real regime.** The limits are measured on the two shared loans by `tools/measure.py`. A regime with many findings prints the line `over_page` and the full list stays in the record. The limit for a model request (60 000 bytes) is a hard gate of step `a06-request-content`.
- **The gates are slow.** Many gates run the full offline suite (about 35 minutes). The run settings give a gate 150 minutes.
- **A usage limit stops a driver.** The drivers run with `--on-limit wait`. The series can be started again at any time.
- **Many plan folders.** The series adds 20 plan folders. Archive them together after the run.

## After the run

The numbers come from `records/measure-opening.json` (after the opening steps) and `records/measure-final.json` (after the series). The loan is the fixture in which each regime fails. The words are the sum for the 19 regimes.

| Measure | After the opening steps | After the series |
| --- | --- | --- |
| Findings (all regimes) | 201 | 223 |
| Examiner lines printed | 200 | 212 |
| Examiner finding words | 7 463 | 7 763 |
| Loan-officer sheet words | 1 066 | 1 063 |
| Examiner narrative words | 967 | 728 |
| Longest examiner line (words) | 123 (`hmda`) | 58 (`atr`, `fcra`) |
| Largest model request (bytes) | 51 521 (`fcra`) | 58 818 (`atr`) |
| Regimes over the page | 0 | 0 |
| Lines or sheet lines outside their limit | 0 | 0 |

Each request is under the 60 000 byte limit. The sums are from the two record files. The finding count rose because the regime plans added rules for duties that the audit found missing.

Items that wait for the owner:

1. Read `plans/archive/regaudit/results.md` and `docs/audit-2026-12.md`.
2. Give `reference/regime-decisions.md` to counsel. Each answer with a basis is a reading that counsel must confirm, and an agenda item for the lender.
3. Decide the four paragraphs with no pinned source (12 CFR 613.3010(c) and (d), 12 CFR 614.4070(d), 12 CFR 614.4260(c), section 609(g) of the FCRA): pin the text, or keep the more restrictive reading.
4. Decide whether the review outcome of `RESPA-AFBA-REQUIRED-USE` joins the specification (`respa`).
5. Decide whether to keep the F3 citation rule as built (each paragraph in full), because a cut to two levels gives a parent paragraph that the test rejects.
6. Decide whether to run the live check again with a Claude narrator when the Anthropic API has funds. The check used `gpt-6-luna`, and one narrative of the every-regime fixture was code-written.
7. Move the 20 plan folders to `plans/archive/`, change the links of `docs/audit-2026-12.md` to `plans/archive/regaudit/`, run `python3 scripts/build_indexes.py`, and merge the plan branch.
8. Put the tag `v1.0.0` on the merge commit.
