# Regulation-driven regimes - specification and execution agreement

Status: in execution (2026-12-10). The regime specifications, the evaluators, the agents and the batch are built. The open questions of the regimes are decided or deferred, and each citation in code-written wording has an authority of its record (steps `r02` to `r04`). The traceability file, the documents, the combined validation and the live check (steps `e03` to `e06`) remain. The specification was written on 2026-12-09. The owner decided the main points on that date; they and the defaults of the author are in [reference/owner-decisions.md](./reference/owner-decisions.md).

Each rule is marked **documented** (with its source) or **inferred** (the judgement of the author; the owner can change it).

Two kinds of specification are in this plan. This file is the plan specification: it says what the plan must deliver. A *regime specification* is a product file, `specs/regimes/<key>.md`: it says what the evaluator of one compliance regime decides, and from which regulation text.

## Goal and exclusions

Make each compliance regime of this repository follow a specification that comes from the regulation text, in the way that the loan origination proof of concept ([reg-driven-los-poc](https://github.com/dullroar/reg-driven-los-poc)) does. Make each decision record carry the regulation text that its rules come from, so that the narrators and the auditor need no other regulation text. Add the retail loan compliance regimes that the loan origination proof of concept handles and this repository lacks. Keep the builders, the batch graph and the documents current.

The purpose of both repositories (owner, 2026-12-09) is to show how far regulation-driven development can go. The product is specifications and test suites that a lender can bring to the start of a project, not a working system. So the regime specifications, their tests, the traceability file and the open questions are the deliverables that matter most.

This work does NOT:

- touch funds pricing, loan servicing or the general ledger (owner, 2026-12-09);
- add the regimes listed under `not_added` in [reference/regimes.yaml](./reference/regimes.yaml);
- give a legal review, or copy a legal conclusion from the loan origination specification;
- add each deadline and notice of the loan origination specification to a regime that exists;
- change the default batch engine, or add a stop for human review;
- make a model call from the loop, or change a spending rule;
- change a dependency other than the two packages with security alerts (R11).

## Requirements

### R1. Each regime has a specification that comes from the pinned regulation text

- Basis: documented (owner request of 2026-12-09, item 1: "creates specs based on the regs").
- Rule: `specs/regimes/<key>.md` exists for each regime in `reference/regimes.yaml` (`existing` and `new`). Its format is in [reference/method.md](./reference/method.md). Each requirement has a basis. A regulatory requirement has the mark V, and each of its authorities has a quote that is text of a pinned source of the rule pack. An institution policy requirement has the mark P, or S for a value that was made up for the demonstration. No regulatory requirement is without a verified quote.
- Rule: a regulatory source is the fetched text of the regulation with its hash in the pack manifest. A summary that a person wrote is not a source.
- Example: `ECOA-MARITAL-INQUIRY` names `12 CFR 1002.5(d)(1)` and quotes the sentence of that paragraph. A changed word in the quote fails the check.
- Acceptance check: `python3 scripts/check_regime_spec.py --all`; `tests/test_regime_method.py` (`SpecCheckTests`).

### R2. Each evaluator follows its regime specification

- Basis: documented (owner request, item 2: "makes the deterministic code follow the specs like in the LOS POC").
- Rule: the requirement ID is the rule ID that the evaluator emits. For each regime: each rule ID that the tests produce belongs to a requirement, with the basis and an outcome of that requirement; each outcome of each requirement is produced by a test; each rule ID text in the evaluator code belongs to a requirement; each rule entry of the template catalog belongs to a requirement and has its basis and its citations.
- Rule: the regime specification leads. A difference between the regulation text and the code is recorded in `specs/regimes/issues/<key>.md`, the specification follows the regulation, and the code step changes the code.
- Example: the YBS code gives `YBS-PERSON-*-PRODUCER` the basis `regulatory` and the template catalog gives it `institution policy`. The specification decides which is right, and the trace fails until the code and the catalog agree with it. (The author measured this difference on 2026-12-09.)
- Acceptance check: `python3 scripts/trace_spec.py --all`; `tests/test_regime_method.py` (`TraceLogicTests`, `RuleTraceHookTests`).

### R3. Each decision record carries the authorities of the rules that it holds

- Basis: documented (owner request, item 3: have the applicable regulations come out of the deterministic results).
- Rule: `compliance_mcp/<key>/pack/authorities.yaml` is the export of the regime specification and is a hashed file of the pack. Each rule result has a field `authority` (a list of authority IDs). The record has a field `authorities`: for each authority that a rule of this record names, the citation, the source ID, the sha256 of the source, the issue date and the quote. An authority of a rule that the record does not hold is not in the record.
- Example: a record with the one rule `ECOA-MARITAL-INQUIRY` has one authority, `12 CFR 1002.5(d)(1)`, with its quote. It does not have the text of 12 CFR 1002.9.
- Acceptance check: `tests/test_regime_method.py` (`AuthorityRecordTests`); `python3 scripts/check_regime_spec.py --all --current`; `tests/test_authority_record.py` (written by step `a06-authority-record`).

### R4. The narrators and the auditor use the authorities of the record and no other regulation text

- Basis: documented (owner request, item 3: "makes the agentic narrators and auditors certain about the regs").
- Rule: by default the runner does not put the full pinned text into the prompt. The model reads the authorities in the record. A citation in a narrative or in an examiner paragraph that the record does not have is a grounding violation: one retry, then code writes the text. The same rule holds for the narrative role across the records of a batch.
- Rule: the auditor has a deterministic rule `AUD-AUTHORITY`. It fails when a regulatory rule result of a domain record has no authority, when an authority names a source hash that the rule pack of that record does not list, or when a narrative of that agent cites a paragraph that the record lacks.
- Example: a model writes "(12 CFR 1002.9(b)(2))" for a record whose only authority is 12 CFR 1002.5(d)(1). The runner rejects the text.
- Acceptance check: `tests/test_record_authorities_runtime.py` (written by step `c01-runner-authorities`); `python3 scripts/trace_spec.py auditor`.

### R5. The builder agents know the regime specifications, and the prompts are built again

- Basis: documented (owner request, item 4) and documented ([agent contract, Anthropic API spending](../../../AGENTS.md#anthropic-api-spending): an estimate and a reservation come before each provider call; `builders.build run` has none today).
- Rule: `builders/agent_builder.md` and `builders/mcp_builder.md` take the regime specification as the source of rule IDs and citations. The build sends the inputs that the builder prompt names (`rule_ids`, `extras_keys`, `regime_spec`). A builder never emits a rule that the specification lacks: it proposes an issue entry.
- Rule: `python3 -m builders.build body --domain K --file F` puts a prompt body through the same guards as a model build, with no model call. `python3 -m builders.build verify-prompts` fails when a prompt has a citation that its regime specification lacks, a regulatory number, or stale standard blocks. `builders.build run` refuses a provider call that has no estimate and reservation.
- Rule: the prompt of each agent is built again under the new builder contract.
- Acceptance check: `python3 -m builders.build verify-prompts`; `python3 -m unittest tests.test_builders`.

### R6. The repository has the retail loan compliance regimes of the loan origination proof of concept

- Basis: documented (owner request, item 5: all regimes that the LOS POC handles, including those of its plan in progress, "with a new deterministic decider/narrative agent for each").
- Rule: each regime under `new` in `reference/regimes.yaml` has a regime specification, an evaluator with a rule pack, an MCP server, a template catalog file, a prompt and an entry in `agents.yaml`. The evaluator passes the shared evaluator contract tests.
- Example: for a loan to a covered borrower, the MLA record has a rule result for the limit on the military annual percentage rate, with the quote of 32 CFR 232.4.
- Acceptance check: `python3 plans/reg-driven-regimes/tools/plan_tool.py check-group new`; `tests/test_<key>_evaluator.py` for each new key; the registry check of `plan_tool.py verify`.

### R7. No regime touches funds pricing, loan servicing or the general ledger

- Basis: documented (owner statement of 2026-12-09).
- Rule: each regime specification has a section "Out of scope". A value that comes from one of the three areas (for example the lending limit base) is a fact of the case, never a calculation of the evaluator.
- Acceptance check: the section is required by `scripts/check_regime_spec.py`. The content is a review point for the owner: no script can prove it.

### R8. The batch runs all regimes with both engines, and code answers for a regime that does not apply

- Basis: documented (owner request, item 6) and inferred (with 18 domain regimes, a model call for a regime that code found not applicable has no value).
- Rule: both engines take the regimes from the registry. When the evaluator gives the compliance result `Not Applicable` with no missing fact, the agent returns the record with a code-written narrative and makes no model call. The result says so. The asyncio engine and the LangGraph engine give the same batch.
- Example: for an agricultural operating loan, the MLA, RESPA and ATR agents return a code-written result. A resume does not call them again.
- Acceptance check: `tests/test_all_regimes_batch.py` (written by step `e01-graph`); the four `tests/test_graph_*.py` files and `tests/test_batch_concurrency.py` pass with no change.

### R9. A regime is registered in one place

- Basis: inferred (today the list of regimes is written in at least twelve places; ten new regimes would change each of them ten times).
- Rule: `compliance_mcp/<key>/regime.yaml` holds the key, the rule ID prefix, the title and the scope note of a regime. The lists of regimes in the product code and in the tests come from those files and from `agents.yaml`.
- Acceptance check: `tests/test_regime_registry.py` (written by step `a07-regime-registry`); `python3 plans/reg-driven-regimes/tools/plan_tool.py suite`.

### R10. The documents, the design premises and the specifications are current

- Basis: documented (owner request, item 7; owner statements of 2026-12-09 on the purpose, the legal reading and the link between the two repositories; [agent contract, Context ownership](../../../AGENTS.md#context-ownership)).
- Rule: `docs/traceability.md` is generated and current. `docs/regimes.md` tells how to add a regime (sources, specification, evaluator, agent). `docs/suite.md` describes the pair of repositories and links to the loan origination repository; `README.md` has that link too. `docs/kickoff.md` tells a project team what it gets: the regime specifications, the tests, the traceability file, and the open questions (the deferred entries of the issue files) as agenda items.
- Rule: `README.md`, `docs/regimes.md`, `docs/kickoff.md`, `docs/traceability.md` and `specs/regimes/README.md` each say plainly what is proven (each quote is in the pinned regulation text) and what is not (that a rule reads the regulation correctly; no lawyer reviewed it). Two design premises record why the specification leads and why the record carries its authority. The long-form files `specs/<key>.md` say that the regime specification replaces them for regulation content. The last step revises this plan specification to what was built.
- Acceptance check: `python3 scripts/trace_spec.py --matrix --check`; `python3 scripts/build_indexes.py --check`; `python3 scripts/check_context.py`.

### R11. The dependencies have none of the security alerts of 2026-12-09

- Basis: documented (owner, 2026-12-09: the seven alerts that GitHub reports for the default branch are the first step of this plan).
- Rule: `requirements.txt` and `requirements-mcp.lock` pin `mcp` 2.2.0 and `anyio` 4.14.2 (and `mcp-types` 2.2.0 in the lock), the first versions without the alerts in [reference/dependency-alerts.md](./reference/dependency-alerts.md). No other pin changes. The MCP path works with these versions. The Python environment of the run and the Docker test image have them.
- Example: `tests/test_mcp_dependency_compat.py` expects the two new versions and passes in the environment of the run.
- Acceptance check: `python3 plans/reg-driven-regimes/tools/plan_tool.py check-pins`; the gate of step `a01-environment` (`check-env` and the four MCP test modules); `bash scripts/test_docker.sh` in the last script gate.

## Constraints and assumptions

- The pinned text is the eCFR as issued on the date of the fetch, and for a statute the 2024 edition of the United States Code at govinfo.gov. The author fetched each source of `reference/regimes.yaml` on 2026-12-09 to prove that a script can get it.
- A verified quote proves that the words are in the regulation. It does not prove that the rule reads the words correctly. The owner or counsel reviews the reading. The mark V means "verified against the text by a script".
- This plan follows plan `langgraph-trial` and needs its engine (`orchestrator/graph_engine.py`). Assumption that can be wrong: the owner keeps that engine. See decision 8.
- The packs, evaluators, prompts, `agents.yaml` and the builders are under change control (`YBS_CHANGE_CONTROL.md`, `.github/CODEOWNERS`). The pull request of the plan branch is the review. Each pack stays at `draft_engineering_review`.
- The loop agents have no web access. The operator fetches the sources in step `a03-sources`.
- Cost does not limit the run (owner, 2026-12-09). The agent steps name no agent, so the run can pass from one agent to another when a usage limit stops it. The spending rules of `AGENTS.md` for provider API calls do not change.
- The decision ID of each record changes, because the record gets new fields and the pack gets a new hashed file. Stored results from before this plan do not compare by ID with new results.

## Domain challenge

- *Suspicious - explain it:* a quote can be real and the rule can still be wrong. Answer (author): yes. The method removes one failure (a citation or a text that does not exist) and makes the other visible (the reviewer reads the quote next to the rule in `docs/traceability.md`). It does not replace the review.
- *Suspicious - explain it:* the narrator gets less regulation text than today. Answer: that is the intent of the owner. The record gives the text of the rules that fired. If a narrative needs a paragraph that no rule names, the rule is missing from the specification: write an issue, do not widen the prompt.
- *Suspicious - explain it:* a requirement ID with a `*` part (for example `HMDA-LAR-*`) has one authority for many rule IDs. Answer: allowed, because the template catalog has the same form today. A more specific requirement wins over a wider one, so a specification can become more exact over time.
- *Suspicious - explain it:* an agricultural loan is exempt from most consumer regimes. Do ten more agents add noise? Answer: the exemption is a decision with an authority (for example 12 CFR 1026.3(a)), and code makes it. R8 keeps the model out of it.
- *Contradicts a confirmed rule:* let the model choose the applicable paragraphs from the full text. Rejected: code decides, models narrate.
- *Contradicts a confirmed rule:* treat a regime as compliant when the case has no facts for it. Rejected: absence is never compliance. A regime with missing facts is not "not applicable", and the model path stays.
- *Contradicts a confirmed rule:* calculate the lending limit base from capital accounts. Rejected by R7.

## Delegated authority

- The executor MAY: change the files in the `touches` of its step; choose the requirement IDs of a new regime; split or join rule IDs of an existing regime when the specification step recorded the reason in the issue file; choose the internal design of new code.
- The executor MUST NOT: change a protected check or a file in `plans/reg-driven-regimes/acceptance/`, `reference/` or `tools/`; change a regime specification in a step that does not have it in `touches`; write a regulatory requirement without a verified quote; use regulation text that is not in a pinned file; make a model call, a provider API call or a network fetch; install a package; change a spending rule, a workflow or `controls.toml`; set a pack to a status other than `draft_engineering_review`; push or publish.

## Acceptance and evidence

- Protected checks: `scripts/check_regime_spec.py`, `scripts/trace_spec.py` and `tests/test_regime_method.py` (exact copies of `plans/reg-driven-regimes/acceptance/`); `plans/reg-driven-regimes/tools/plan_tool.py`; from plan `langgraph-trial`, the four `tests/test_graph_*.py` files and `tests/test_batch_concurrency.py`.
- A test module that a step writes for a requirement (R3, R4, R8, R9) is protected from the end of that step: a later step can add tests to it and cannot weaken it.
- Combined validation: `python3 plans/reg-driven-regimes/tools/plan_tool.py verify && python3 scripts/check_context.py && python3 scripts/plan_preflight.py plans/reg-driven-regimes`, and `bash scripts/test_docker.sh`.
- Each step records its evidence in its `evidence:` field.

## Escalate when

A regulation text that a rule needs is not in a pinned file. Two pinned texts contradict each other. A rule needs funds pricing, loan servicing or the general ledger. A protected check cannot pass as written. A change needs a file outside `touches`. Bring the specific decision, not a status report. A failed test inside scope is implementation trouble: diagnose, repair, continue.

## Exceptions and retirements

A rule ID that a specification step removes is outcome 3 (requirement withdrawn): the issue file of the regime records who withdrew it and why. A regime that the owner removes from `reference/regimes.yaml` before the run is not an exception: remove its steps.

State on 2026-12-10 (step `e02`):

- Removed rule IDs: none. No specification step removed a rule ID that an evaluator emits. The template catalog entry `HMDA-EXCL-*` is now one entry for each exclusion; the rule IDs did not change.
- R4, not fully met (tolerated violation): code-written wording (rule messages, missing-fact and validation reasons, scope notes) of some regimes cites paragraphs that no authority of the record has. The citation check accepts a citation that the code-written wording of the record holds. Each such citation is a deferred entry "Citations in code-written wording with no authority" in the issue file of its regime. The owner must add the authority or change the wording.
- R10, not met yet: `docs/traceability.md` (step `e03`), the other documents, the design premises and the notes in the long-form specifications (step `e04`) remain. `specs/regimes/README.md` is written.
- R11 and the combined validation: step `e05` runs the Docker test image. This step did not run it.
- No real model was used. Step `e06` measures the batch with a real model.
