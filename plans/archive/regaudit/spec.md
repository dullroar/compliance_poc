# Regulation audit - specification and execution agreement

Status: complete (2026-12-13). The 19 regime plans are merged, and the examiner text and the loan-officer sheet of each regime pass the limits of `tools/measure.py check --stage final`. The one live check ran with the narrator `gpt-6-luna`, and the plan waits for counsel and for the owner on the items in the plan part "After the run".

Approval: the owner approved this file on 2026-12-11. The owner asked for the work on that date, read the decisions and the questions, and wrote: "I accept your recommendations and for those left open, do your best based on your understanding of the regs, interpretations from trusted sources". The approval of this file is the approval of the series: each regime plan (`plans/archive/regaudit-<key>/spec.md`) points here.

Each rule is marked **documented** (with its source) or **inferred** (the judgement of the author; the owner can change it). The decisions of the owner and the defaults of the author are in [reference/owner-decisions.md](./reference/owner-decisions.md).

Two kinds of specification are in this plan. This file is the plan specification: it says what the plan must deliver. A *regime specification* is a product file, `specs/regimes/<key>.md`: it says what the evaluator of one compliance regime decides, and from which regulation text.

## Goal and exclusions

Bring each compliance regime of this repository in line with the findings of its regulation audit of 2026-12-11. Make the examiner text and the loan-officer text of a regime short enough for one printed page, by pointing to the regulation and not explaining it. Do the work as a series: this plan holds the shared changes and drives one plan for each regime.

The audience is an examiner first (owner, 2026-12-11). When a step must choose, it chooses what an examiner can verify: the paragraph, the fact of the record, and the result.

This work does NOT:

- give a legal review. An audit report is the reading of a model;
- change an answer that the decision files record (`reference/owner-decisions.md`, `reference/regime-decisions.md`);
- add a regime, change the default batch engine, or add a stop for human review;
- touch funds pricing, loan servicing or the general ledger (owner, 2026-12-09);
- audit the loan origination proof of concept (`reg-driven-los-poc`);
- make a model call from the loop, or change a spending rule;
- remove the code of the local model backend.

## Requirements

### R1. The examiner text and the loan-officer text of a regime have the tight forms, and both fit on a printed page

- Basis: documented (owner, 2026-12-11: the loan-officer text is "instructions of what to get and why"; the examiner text points to the regulation and does not explain it; "can we aim to get both on a printed page?"). The limits in numbers are inferred (author): see [reference/formats.md](./reference/formats.md), parts F3, F4 and "Both on one page".
- Rule: an examiner finding is one line of at most 60 words: the rule ID, what the record shows, the result and the citation. The citation of the line is the governing section when the full citation would be longer than 15 words (F3, 2026-12-13); the decision record keeps each authority. The findings of a regime have at most 420 words when the regime has 12 findings or fewer, and at most 900 words in each case. A regime over the limit prints the line that F3 gives and keeps the full list in the record.
- Rule: the loan-officer sheet of a regime has the lists Get, Do and With others. A line has at most 30 words. The sheet has at most 250 words.
- Rule: for the sample loan, the examiner text and the sheet of each regime have at most 500 words together.
- Rule: the report reads both texts from one view, `report.regime_view(key, result)` (F7).
- Example: `ECOA-NOTICE-TIMING` not satisfied gives one examiner line with `12 CFR 1002.9(a)(1)` and one line under "Do" with the reason in a few words. Neither holds a sentence of the paragraph.
- Acceptance check: `python3 plans/archive/regaudit/tools/measure.py check --stage opening` (after the opening steps: the forms, for each regime with the marker value 1) and `--stage final` (each regime, each limit); `python3 scripts/check_wording.py --all --marker`.

### R2. A protected checker reads the wording, and each regime has a marker

- Basis: inferred (author). A limit that no check reads does not hold.
- Rule: `scripts/check_wording.py` is the copy of `plans/archive/regaudit/acceptance/check_wording.py`. It checks the rule messages and the catalog of a regime against F1 and F2.
- Rule: `compliance_mcp/<key>/regime.yaml` has the field `narrative_contract`. The value 1 says that the regime prints the tight forms from its old wording. The value 2 says that its messages and its catalog pass the checker. With the value 2, `examiner_limit` is at most 60.
- Example: a rule message of 40 words fails the checker for a regime with the value 2.
- Acceptance check: `python3 plans/archive/regaudit/tools/plan_tool.py check-install`; `python3 plans/archive/regaudit/tools/plan_tool.py check-markers 2`.

### R3. A model writes one thing for a regime

- Basis: documented (owner, 2026-12-11: the narratives are too long) and inferred (author: the cure). See F5.
- Rule: a model writes the field `examiner_narrative` of a regime, at most 80 words. Code writes each finding line, the sheet and each citation. The catalog option `templates: model` is retired.
- Rule: the guard of the narrative stays: a narrative that names a citation, a number or a result that the record lacks is rejected, and code writes the text.
- Example: a narrator that returns a loan-officer text gets it ignored, and the sheet of the report is the code-written one.
- Acceptance check: the tests that step `a03-model-narrative` writes (`tests/test_agent_runner.py`, `tests/test_narrative_guard.py`); `python3 plans/archive/regaudit/tools/measure.py check --stage final --part narrative`.

### R4. A model request holds what the narrator needs, and no role has a bound of its own

- Basis: documented (owner, 2026-12-11: the bound of the auditor had to be raised to 250 KB, and that is too much). See F6 and [reference/why-so-long.md](./reference/why-so-long.md).
- Rule: no request to a model, for a role and a provider, is larger than 60 000 bytes for the two shared loans. The request guard has one bound for each role: 100 000 bytes.
- Rule: a request holds no satisfied rule, no authority that no finding names, and no quote. The decision record keeps all of them.
- Example: the request of the auditor for the loan in which each regime fails was 158 685 bytes on 2026-12-11. After step `a06-request-content` it is under 60 000.
- Acceptance check: `python3 plans/archive/regaudit/tools/measure.py check --stage opening --part requests`.

### R5. The builder agents know the tight forms, and each prompt is built again

- Basis: documented (owner, 2026-12-11: "this updates the agent-builder agent and re-versions all the built agents").
- Rule: `builders/agent_builder.md` and `builders/mcp_builder.md` hold the rules of F1 to F5. No prompt body asks a model for a text that code writes. Each prompt passes the guards of the build.
- Acceptance check: `python3 -m builders.build verify-prompts`; `tests/test_builder_contract.py`, `tests/test_builders.py`.

### R6. Testing uses Claude only

- Basis: documented (owner, 2026-12-11: "Remove local models from testing from now on. We will re-include them later." and "make this a Claude-only plan"). See `memory/claude-only-testing.md`.
- Rule: no test, live check or benchmark of this repository calls a local model while `LOCAL_MODELS_IN_TESTING` in `tests/live_parity_common.py` is false. The code of the local backend and its offline tests with fakes stay.
- Rule: each agent step of the series has `agent: claude` and `fallback: claude`.
- Acceptance check: the test that step `a09-claude-only-testing` writes; `grep -L 'agent: claude\|agent: script\|agent: operator' plans/archive/regaudit*/steps/*.md` prints nothing.

### R7. The regulation text that the audit found missing is pinned, and the registry names it

- Basis: documented (`docs/design/the-regime-specification-leads-the-evaluator.md`: a quote comes from a pinned source) and the audit reports (the findings that name a paragraph outside the pinned files).
- Rule: each source in the field `sources` of a plan input is fetched by the operator into `compliance_mcp/<key>/pack/sources/`, or waived with a reason. A regime plan adds a fetched source to its manifest. `builders/sources.yaml` names each source of each manifest.
- Example: the regime `terr` gets 12 CFR 614.4050, which defines the territory term that its rule uses.
- Acceptance check: `python3 plans/archive/regaudit/tools/fetch_sources.py check`; `python3 scripts/check_regime_spec.py --all --current`.

### R8. Each regime follows its audit, in a plan of its own

- Basis: documented (owner, 2026-12-11: "Write a SERIES of plans, one for each reg that needs tweaking work in the repo, plus one for any overall changes and to drive the plans as a loop-of-loops").
- Rule: each regime that did not pass has a plan `plans/archive/regaudit-<key>/`, written by `tools/make_regime_plans.py` from `reference/regimes/<key>.yaml`. Each finding of severity S1, S2 or S3 of its report is in a step, or in the list "Findings with no step" with a reason.
- Rule: each question that an audit raised has an answer in `reference/regime-decisions.md`, and a step builds it. An answer that the plan author decided for the owner has its basis (the sources, with a URL) and a confidence, and the issue file of the regime records it with the words "counsel must confirm".
- Rule: a regime plan changes only the files of its regime. Its requirements are in its own `spec.md`.
- Rule: `tools/series.py` runs the plans and merges each finished plan into the branch of this plan.
- Acceptance check: `python3 plans/archive/regaudit/tools/make_regime_plans.py --check`; `python3 plans/archive/regaudit/tools/series.py verify`.

### R9. The shared files follow the regimes, and the specification index is current

- Basis: documented (`AGENTS.md`: after parallel steps merge, run the combined validation; owner preference: each plan ends with a specification revision).
- Rule: the shared loan files, the shared tests and the shared code follow the changed regimes. [reference/shared-work.md](./reference/shared-work.md) holds what the author found before the run.
- Rule: `docs/regimes.md` holds the suite conventions S-1 to S-4 (see the owner decisions), and `specs/regimes/README.md` holds the current counts. `docs/traceability.md` is written again.
- Acceptance check: `python3 plans/archive/regaudit/tools/plan_tool.py suite`; `PYTHONPATH=tests python3 scripts/trace_spec.py --matrix --check`.

### R10. The release has the version 1.0.0

- Basis: documented (owner, 2026-12-11: "bump the release version a full version, too"). The reading is inferred (author): the repository has no release version today, so the release is the agent version 1.0.0 in each built prompt and in both builder prompts, and the tag `v1.0.0`, which the owner sets.
- Acceptance check: `python3 plans/archive/regaudit/tools/plan_tool.py check-versions`.

### R11. The documents say what the audit found, what changed and what is open

- Basis: inferred (author), from the purpose of the repository (owner, 2026-12-09): the open questions are a deliverable.
- Rule: `docs/audit-2026-12.md` gives the method of the audit, the result for each regime and the limits of the audit. `docs/design/point-to-the-regulation.md` holds the premise of the tight forms. `docs/regimes.md` and `README.md` are current.
- Rule (owner, 2026-12-12): each count in `README.md`, `docs/` and `specs/README.md` that describes the suite is current. A line about an earlier measurement gives its year.
- Rule (owner, 2026-12-12): before the plan is archived, each file of `memory/` is swept: it is true after the run, or it is corrected or retired. The record `plans/archive/regaudit/records/memory-sweep.md` gives the outcome of each file.
- Acceptance check: the gates of steps `z06-documents` and `z09-memory-sweep`; `python3 plans/archive/regaudit/tools/plan_tool.py check-counts`; `python3 plans/archive/regaudit/tools/plan_tool.py check-memory-sweep`; `python3 scripts/check_context.py`.

### R12. The combined validation passes, and the plan specification is closed

- Basis: documented (`AGENTS.md`).
- Acceptance check: `python3 plans/archive/regaudit/tools/plan_tool.py verify && bash scripts/test_docker.sh`.

### R13. A real model narrator works with the tight forms

- Basis: inferred (author). The offline suite uses fakes, so it does not prove that a model writes a narrative of 80 words that the guard accepts.
- Rule: the operator runs the guarded live check with a real model, inside the spending rules of `AGENTS.md`, and records the numbers in `plans/archive/regaudit/results.md`. No request body and no response body is recorded. Owner decision, 2026-12-13: the Anthropic API has no funds, so the check runs `gpt-6-luna` through the OpenAI API, under the OpenAI rules and ledger of `AGENTS.md`.
- Former rule (kept for the record): the operator ran the check with a Claude model through the Anthropic API, and records the numbers in `plans/archive/regaudit/results.md`. No request body and no response body is recorded.
- Acceptance check: the gate of step `z08-live-check`.

## Constraints and assumptions

- The audit reports are the reading of a model. No lawyer reviewed them. A worker verifies a finding in the pinned text. (Counsel can confirm a finding.)
- During the audit the eCFR service refused some requests. A report says where it did not confirm that a pin is current. (The operator confirms at step `a11-pin-sources`.)
- The loop agents have no web access. New regulation text comes only from the operator.
- A rule pack, an evaluator, a prompt and the builders are under change control (`YBS_CHANGE_CONTROL.md`). Every pack stays at the status `draft_engineering_review`.
- A new source in a manifest changes the hash of each decision record of that regime. The regime plan updates the tests that hold a hash.
- Assumption (author): the page is about 500 words of text for a regime. (The owner can change the numbers in `tools/measure.py` and `formats.md` before the run.)
- The suite conventions S-1 and S-2 are accepted by the owner (2026-12-11). S-3 and S-4 are decisions of the plan author for the owner. (Counsel can confirm.)
- An answer that the plan author decided rests on sources that the author read on 2026-12-11. A source can change. (Counsel confirms each answer.)
- The cumulative budget for the Anthropic API is USD 20, and the ledger showed about USD 18.87 open on 2026-12-11. Step `z08-live-check` stops if its reservation does not fit.

## Domain challenge

- *A regime with one fixed message for each rule cannot say what the record shows.* Suspicious - explain it: ten regimes are so today, and that is why "Condition" repeats "Requirement". Answer (author): the messages step of a regime plan writes a message for each outcome.
- *A short line hides the reason from the examiner.* Suspicious - explain it. Answer (author): the line names the paragraph and the rule ID, and the decision record holds the quote and the facts. An examiner who wants the text opens the record.
- *A failure that is recorded, in a file whose coverage is not determined.* Contradicts a method that the owner accepted for the regime `atr` on 2026-12-10 (Non-Compliant). Answer: Potential Issue, because the regime does not know that the duty applies (convention S-1; the owner accepted it on 2026-12-11).
- *A duty whose time limit has not passed.* Suspicious - explain it: six regimes report Non-Compliant. Answer (author): Unable To Determine, because no failure exists yet (convention S-2).
- *An audit finding that rests on agency guidance and reverses an owner decision of 2026-12-10* (the regime `ybs`, and others). Contradicts a confirmed rule. Answer (owner, 2026-12-11): the plan author decides from the regulation text and trusted sources. A rule that rests on guidance is institution policy (mark P), and the issue file names the document.
- *A failed institution policy rule gives Non-Compliant.* Suspicious - explain it: an examiner reads Non-Compliant as a breach of the regulation. Answer (author, for the owner): Potential Issue when only policy rules fail (convention S-3).
- *The request guard of the auditor at 100 000 bytes rejects a real file with many findings.* Suspicious - explain it. Answer (author): the request holds the findings in compact form and has a count above which it holds the totals for a regime. `tools/measure.py` measures the loan in which each regime fails.

## Delegated authority

- The executor MAY: change the files in the `touches` of its step; add an issue entry; raise the versions of the artifacts that it changes; update the hashes and the tests that its change affects; make no change for a finding that the pinned text does not support, with a record; build the more restrictive reading for a new question, with an issue entry.
- The orchestrator MAY: start and stop the drivers; correct a step file of this plan or of a regime plan on its plan branch when the step cannot be done as written; run the generator again before the run starts.
- The executor and the orchestrator MUST NOT: weaken, skip or delete a protected check; change a requirement of this file; change a gate to get a pass; change an answer that the decision files record; push or publish; call a model from the loop; use a local model or another provider; reset or replace a spending ledger.

## Acceptance and evidence

- Protected checks (the executor may not edit these without renewed agreement): `scripts/check_wording.py` and its source `plans/archive/regaudit/acceptance/check_wording.py`; `scripts/check_regime_spec.py`; `scripts/trace_spec.py`; `tests/test_regime_method.py`; the four `tests/test_graph_*.py` files; `tests/test_batch_concurrency.py`; each file in `plans/archive/regaudit/acceptance/`, `plans/archive/regaudit/reference/` and `plans/archive/regaudit/tools/`.
- Combined validation after the regime plans merge: `python3 plans/archive/regaudit/tools/plan_tool.py verify && bash scripts/test_docker.sh`.
- Completion evidence is recorded in the `evidence:` field of each step by the driver.

## Escalate when

Contradictory requirements; scope expansion; an action outside delegated authority; a protected check that cannot pass as written; a finding that needs regulation text that is not pinned and not in the list of sources; a merge conflict in the series (a regime plan changed a file that it does not own). Bring back the specific decision, not a status report. Failed tests and unsuccessful approaches inside scope are implementation trouble: diagnose, repair, continue.

## Exceptions and retirements

1. Incorrect test - fix or remove the test. Each test below changed its expected outcome because the audit finding or the issue file says that the old outcome was wrong. The step file of the regime plan holds the detail.
   - `esign`, step `e05-missing-facts` (ESIGN-F10): a required record that a party cannot keep or reproduce gives `review_required`.
   - `esign`, step `e01-hardware-and-cites`: `test_no_statement_fails_each_rule` expects `satisfied` for the hardware rule.
   - `fcra`, step `e06-pricing-method` (FCRA-F16): probe P14 gives `unable_to_determine`, not `does_not_apply`.
   - `respa`, step `e09-exemption-result` (RESPA-F25): `test_conflicting_facts_need_review` expects `unable_to_determine` for `RESPA-AFBA-REQUIRED-USE`. Counsel or the owner can add the review outcome to the specification.
   - `trid`, step `e06-good-faith`: `test_no_tolerance_bona_fide_charges_are_not_tested` expects `unable_to_determine` (probe P9).
   - `cev`, step `e04-property-classes`: `test_officer` follows the specification.
   - `terr`, step `e01-open-condition`: the test of the old outcome follows probes P1, P1b, P1d and P1e.
   - `brr`, step `e01-waiver-form`: the `syndicated` fixture of `test_waiver_form` records `sba_guaranteed: False`, and a new row with no SBA fact gives `unable_to_determine`.
   - `atr`, step `e10-prepayment-offers`: the failing fixture case expects 27 duties.
   - Shared loans, step `z01-join`: `hvcre` gives Non-HVCRE with Not Applicable for a loan that closed before the effective date; `atr` and `fcra` give Compliant for the sample loan; `fzd` gives Flood Insurance Required with Compliant. The `vmi` shared tests that expected "VMI Collection Deficiency" follow the new result.
   - Convention S-1 (a recorded failure with coverage not determined gives Potential Issue) and convention S-2 (a duty whose time limit has not passed gives Unable To Determine) changed the expected result of each affected regime test. Each regime plan records the case.
2. Incorrect or outdated documentation - correct the documentation. Steps `z03-spec-revision`, `z06-documents` and `z09-memory-sweep` corrected it. Open: the links of `docs/audit-2026-12.md` must point to `plans/archive/regaudit/` after the plan folders move; the tables of `docs/kickoff.md` still list the questions of 2026-12-10.
3. Requirement withdrawn. The catalog option `templates: model` is retired by R3 (author default; the owner confirms with the approval of this file). The bound of 250 000 bytes for the auditor request is retired by R4.
4. Valid requirement with a tolerated violation.
   - R1 (limit of the citation): F3 says to cut the paragraphs of a governing section to two levels. A cut gives a parent paragraph that `test_code_wording_citations` rejects, and it saves no words. `short_citations` keeps each paragraph in full. The count rule is as F3 states.
   - R7 (pinned text): no pinned source exists for 12 CFR 613.3010(c) and (d) (`elig`), 12 CFR 614.4070(d) (`terr`), 12 CFR 614.4260(c) (`hvcre`) and section 609(g) of the FCRA (`fcra`). Each scope note names the paragraph, and the issue file of the regime holds the question.
   - R13 (live check): the narrator was `gpt-6-luna`, not a Claude model (owner decision, 2026-12-13). The sample loan passed. In the every-regime fixture, one narrative (`respa/seeded`) was code-written because the guard rejected the model text. `plans/archive/regaudit/results.md` holds the numbers.
   - A finding that no regime plan acts on is in `reference/regime-decisions.md`, part "Findings with no step", with its reason.

Requirements met with a limit: R1 (the citation limit above), R7 (the four open paragraphs above) and R13 (the narrator and the one code-written narrative above). Each other requirement is met as written.
