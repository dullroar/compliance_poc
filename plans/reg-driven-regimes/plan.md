---
gist: "Read me when: you run or review the plan that gives each compliance regime a specification from the regulation text, puts the applicable regulation text into each decision record, and adds the ten regimes of the loan origination proof of concept."
---

# Plan: regulation-driven regimes

This file is the high-level plan. The decisions of the owner of 2026-12-09 and the defaults of the author are in [reference/owner-decisions.md](./reference/owner-decisions.md). See [spec.md](./spec.md) for requirements and protected checks. The method is in [reference/method.md](./reference/method.md), the regimes are in [reference/regimes.yaml](./reference/regimes.yaml), and the work is in `steps/`.

This plan follows plan `langgraph-trial` and needs its engine.

## Approach

**What the owner asked for (2026-12-09).** Seven things: specifications that come from the regulations; deterministic code that follows them, as in the loan origination proof of concept (`reg-driven-los-poc`); narrators and auditors that are certain about the regulations, best by letting the deterministic results give out the applicable text; an updated builder agent and rebuilt agents; all retail loan compliance regimes of the loan origination proof of concept, each with a deterministic evaluator and a narrative agent; an updated graph; updated documents and specification. Not funds pricing, not loan servicing, not the general ledger.

**Why.** Both repositories are demonstrations of regulation-driven development. Their product is specifications and test suites that a lender can bring to the start of a project, so that the first meeting has an agenda and a vendor cannot sell the discovery again. This plan therefore puts the specifications, the tests and the open questions first, and says plainly what they do not prove.

**What the loan origination proof of concept does, and what this plan takes from it.** That repository has one specification with requirement IDs. Code names the ID that it implements, a test names the ID that it tests, and a script fails when an ID has no code or no test. The specification leads: a step that finds it wrong writes an issue file and builds the more restrictive reading. This plan takes all of that. It changes two things:

- *The ID is the rule ID.* An evaluator of this repository already gives each rule result an ID (`ECOA-MARITAL-INQUIRY`), and the template catalog is keyed by it. So the requirement of a regime specification has that ID, and no marker in the code is necessary. The trace runs the evaluator tests and reads which rule IDs, bases and outcomes they produce.
- *A quote is verified by a script.* In the loan origination repository the regulation text is in notes that an agent wrote, with no hash, and no person read them line by line. Here each regulatory requirement quotes the pinned source of the rule pack, and a script finds the quote in the file and checks the hash of the file. A citation or a text that does not exist cannot pass.

**The record carries its authority.** The export of a regime specification becomes a hashed file of the rule pack. Each decision record then holds, for the rules that fired, the citation, the quote and the source hash. The narrator reads those and gets no other regulation text; a citation that the record lacks is rejected, and code writes the text. The auditor checks the authorities of each record with a deterministic rule. So the certainty of the narrator comes from code, not from a longer prompt.

**The protected checks come first.** The author wrote the two checkers and their tests before the plan and ran them on the real YBS evaluator in a scratch copy (see `method.md`, part 6). They found real differences there. Step `a02` installs them, and no later step has them in `touches`. Each regime step has the checker of its regime as its gate.

**One regime is one chain.** An existing regime has a specification step and a code step. A new regime has a specification step, an evaluator step and an agent step. A regime step changes only files of its regime, so the chains run at the same time. One join step after each group repairs the shared tests and runs the full suite.

**The builder is a contract, and the loop agent can follow it.** The builder prompts and the build are updated so that they work from the regime specification. The prompts are built again by the loop agent, which follows the builder contract, and the build puts each body through its guards. The loop makes no provider call. The build with a provider call gets the spending guard that it lacks today.

**The graph.** The graph of plan `langgraph-trial` takes its regimes from the registry, so ten more regimes need no new node. The useful change is elsewhere: an agent whose evaluator finds the regime not applicable returns a code-written result with no model call. Both engines get that, and a test runs all regimes through both.

**The plan ends with the specification.** Step `e02` puts each decided issue into the regime specifications and closes the issue files, before the documents and the last validation.

## Steps

71 steps. `python3 plans/reg-driven-regimes/tools/make_steps.py` writes them from `reference/regimes.yaml`.

| Steps | Goal | Route |
| --- | --- | --- |
| a00-dependencies | The patched versions of `mcp` and `anyio` are in the requirement files (seven security alerts). | script |
| a01-environment | The Python of the run has those versions, and the MCP path works with them. | operator |
| a02-protected-files | The two checkers and their protected tests are in place. | script |
| a03-sources | The regulation text of the new regimes (and of YBS) is fetched and pinned. | operator |
| a04-rule-trace | Each rule result leaves a trace when a variable asks for it. | agent |
| a05-ybs-source | The YBS pack uses the fetched regulation text, not a summary. | agent |
| a06-authority-record | Each decision record carries the authorities of its rules. | agent |
| a07-regime-registry | A regime is registered in one place. | agent |
| b-KEY-spec (9 regimes, HMDA in two parts) | The regime specification of an existing regime, with verified quotes. | agent |
| b-KEY-code (9 regimes) | The evaluator, its tests and its templates follow the specification. | agent |
| b90-existing-join | The shared tests and the full suite pass for the existing regimes. | agent |
| c01-runner-authorities | The narrators use the authorities of the record and no other regulation text. | agent |
| c02, c03 (auditor authority) | The auditor checks the authorities of each record: specification, then code. | agent |
| c04-builder-contract | The builder agents work from the regime specifications; the build has a spending guard. | agent |
| c05-rebuild-prompts | The prompts of the existing agents are built again. | agent |
| c06-skip-not-applicable | Code answers for a regime that does not apply. | agent |
| d-KEY-spec (10 regimes) | The regime specification of a new regime. | agent |
| d-KEY-evaluator (10 regimes) | The deterministic evaluator of a new regime. | agent |
| d-KEY-agent (10 regimes) | The templates, the prompt and the sample cases of a new agent. | agent |
| d90-register | The new regimes are in the registry, the shared loan files, the auditor and the shared tests. | agent |
| e01-graph | Both engines run all regimes; the batch shows the code-written results. | agent |
| e02-spec-revision | The regime specifications hold each decided issue; no issue is open. | agent |
| e03-traceability | `docs/traceability.md` is written. | script |
| e04-documents | The documents, the design premises, the kickoff page and the link to the loan origination repository are current. | agent |
| e05-verify | The combined validation, with the Docker test image. | script |
| e06-live-check | One batch with a real model; the facts go to `results.md`. | operator |

The existing regimes are ybs, hvcre, hpml, trid, vmi, ecoa, fzd, hmda and auditor. The new regimes are atr, respa, mla, fcra, esign, brr, elig, terr, cev and llim.

## Parallelism

Use `jobs: 3`. The route "agent" in the table means the agent of the `--agent` option of the driver.

- The `a` steps are a chain.
- After `a07`, the specification steps of all 19 regimes are independent: each has its own two files.
- The code step of an existing regime follows its specification step and changes only files of that regime. `b90` joins them.
- The `c` steps are a chain after `b90`. They change shared code and run the full suite.
- The evaluator step of a new regime waits for its specification step and for `c06`, so that no shared step runs the full suite while a new evaluator is not yet registered. The agent step follows the evaluator step. `d90` joins them.
- The `e` steps are a chain after `d90`.

`python3 scripts/plan_preflight.py plans/reg-driven-regimes` finds no overlap between steps that can run at the same time.

## Risks

- **A rule reads the regulation wrongly, with a correct quote.** The checker cannot see that. The plan makes it visible (`docs/traceability.md`) and keeps each pack at `draft_engineering_review`. The documents say so plainly (decision 5), and a review by a person is not part of this plan (decision 19).
- **A specification step writes many requirements with weak quotes to pass the gate.** The quote must be 30 characters or more and must be in the pinned text, and the step file asks for the sentence that states the duty. A reviewer still judges the fit. HMDA, with about 100 rule entries, has two specification steps.
- **A new regime is too large for one evaluator step.** The specification step is told to keep 8 to 25 requirements and to record what it left out in the issue file. A regime that still does not fit stops with resume notes; the owner splits or reduces it.
- **The stricter citation rule makes real models fail often, and code writes most narratives.** No fake can show this. Step `e06` measures it with a real model. The result of a batch is correct in both cases.
- **The shared tests break while the regime chains run.** A regime step runs only the tests of its regime. The join steps `b90` and `d90` run the full suite and repair the shared tests. The author ran the full suite with the new record fields and the new source folders in a scratch copy: it passed.
- **Change control.** Almost each step changes a file under `.github/CODEOWNERS`. The pull request of the plan branch is the review, and it will be large. The owner can ask for one pull request for each group (`a`, `b`, `c`, `d`, `e`): stop the driver after the join step of the group.
- **The patched packages break the MCP path.** The old pins were chosen on purpose in an earlier plan. The author ran the full suite with the new versions before this plan was merged (see `reference/dependency-alerts.md`). The gate of the operator step runs the MCP tests again in the environment of the run.
- **A source cannot be fetched on the day of the run.** The fetch stops and names the source. The author fetched all 60 on 2026-12-09.
- **The decision of the owner on plan `langgraph-trial` is "remove".** Then this plan needs the small changes of decision 8 before it starts.
- **A usage limit stops the run.** That is expected (decision 4). The agent steps name no agent. Start the driver again with another agent. A step that was in work continues from its worktree and its resume notes.
- **The loan origination plan changes its regimes while this plan runs.** This plan does not read that repository at run time. The `los` fields are pointers, and a wrong pointer breaks nothing.
