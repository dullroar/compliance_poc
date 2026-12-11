# Goal: regulation-driven regimes

## Ralph loop prompt

Use this prompt for each loop iteration. It has no chat history, so keep it complete.

> You work on plan `reg-driven-regimes` in this repository. Read `AGENTS.md`, then `plans/reg-driven-regimes/goal.md`, `plan.md` and `spec.md`.
> Open the step file you were given. Read its "Resume notes" and the history of the worktree. Work only in the worktree you were given, on its branch.
> Do only that step. Change only the files in `touches`.
> Read `plans/reg-driven-regimes/reference/method.md` before you write a regime specification, an evaluator, a test or a template. It holds the format of a specification and the rules of the two checkers.
> The regime specification leads the code. `specs/regimes/<key>.md` says what the evaluator of a regime decides. Only a specification step changes it. If a specification is wrong, silent or unclear, write an entry in `specs/regimes/issues/<key>.md` and build the more restrictive reading. Never change a specification to match the code.
> Your only source of regulation text is the pinned source files in `compliance_mcp/<key>/pack/sources/`. You have no web access. Do not use what you remember about a regulation. Do not cite a paragraph that you did not read in a pinned file. A requirement with a regulatory basis has a quote, and `scripts/check_regime_spec.py` finds the quote in the pinned file. If the pinned files do not hold the text that a rule needs, do not write the rule: write the gap in the issue file.
> Do not copy a legal conclusion from another repository or from a prompt. The loan origination repository is named in some steps as a pointer to the same regime. It is not a source.
> Stay away from funds pricing, loan servicing and the general ledger. If a rule needs one of them, the case gives the value as a fact, or the rule is out of scope.
> The protected checks are `scripts/check_regime_spec.py`, `scripts/trace_spec.py`, `tests/test_regime_method.py`, the four `tests/test_graph_*.py` files and `tests/test_batch_concurrency.py`. Do not change, skip or delete them. Do not change `plans/reg-driven-regimes/acceptance/`, `reference/` or `tools/`. If a protected check cannot pass as written, write the exact check and the reason under "Resume notes" and stop. Do not work around it.
> Code decides and models narrate. A model never decides a result, a citation or a quote. Absence of a fact is never compliance.
> Make no model call and no provider API call. All tests use fakes. Do not set a `RUN_LIVE_*` variable. Do not install or upgrade a package. Do not fetch from the network.
> A rule pack, an evaluator, a prompt, `agents.yaml` and the builders are under change control (`YBS_CHANGE_CONTROL.md`). Update the hashes, schemas and regression tests that your change affects in the same step. Do not weaken a test to get a pass. Keep every pack at the status `draft_engineering_review`.
> Run the `gate` command from the repository root. If it fails, find the cause and fix it. Do not weaken or delete the gate.
> When the gate passes, write the gate command, the result and the date under "Record" in the step file, and commit. The driver runs the gate again and records the status and the evidence. Do not write that the step passed.
> If you cannot finish, write what remains under "Resume notes" in the step file, and commit.
> If you are blocked, or a tool that the step needs is refused, write the failed check and the necessary decision under "Resume notes". Do not guess.
> Never write secrets, personal data or personal paths in any file. Write code comments and documents in Simplified Technical English.
> You can be Claude, Codex or another agent, and another agent can continue your step. Leave the worktree in a state that the next agent can read: commit often, and keep "Resume notes" current.

## Goal

Today each compliance agent of this repository has a deterministic evaluator, and each evaluator has rules that a person wrote from the regulation. Nothing connects a rule to the sentence of the regulation that it comes from. The narrator gets the full pinned text of its regulation in the prompt and must find the applicable part.

When this plan is done:

1. Each regime has a specification in `specs/regimes/`. Each requirement has an ID, a basis, and for a regulatory basis a quote that a script finds in the pinned regulation text.
2. Each evaluator follows its specification. The requirement ID is the rule ID. A checker fails when a rule has no requirement, when a requirement has no rule, and when an outcome of a requirement has no test.
3. Each decision record carries the authorities of the rules that it holds: the citation, the quote and the hash of the pinned source. The narrator, the auditor and the narrative role use those and no other regulation text.
4. The builder agents know the specifications, and the prompts of all agents are built again.
5. The repository has the retail loan compliance regimes of the loan origination proof of concept (`reg-driven-los-poc`): ten new regimes, each with a specification, an evaluator and a narrative agent.
6. The batch, with both engines, runs all regimes. A regime that code finds not applicable gets a code-written result with no model call.
7. The documents, the design premises and the plan specification are current.

Before all of that, the first step removes the seven security alerts that GitHub reported for the dependencies on 2026-12-09.

The two repositories then make a pair. The loan origination proof of concept ([reg-driven-los-poc](https://github.com/dullroar/reg-driven-los-poc)) decides at origination from a regulation-driven specification. This repository reviews a loan file with agents whose every finding names the regulation text that it comes from.

**Why (owner, 2026-12-09).** Both repositories are demonstrations. They show how far regulation-driven development can go. The product is not a working system: it is specifications and test suites that a lender can put on the table when a project starts. They set the agenda of the first meeting, and a prospective vendor must come prepared, because the discovery work is done. So in this plan the regime specifications, the tests, the traceability file and the list of open questions matter most. When a step must choose between a wider product and a clearer specification, it chooses the specification.

## Done when

- `python3 plans/reg-driven-regimes/tools/plan_tool.py verify` exits with 0. It includes the check of the patched dependency versions.
- `bash scripts/test_docker.sh` exits with 0.
- `python3 scripts/check_context.py` and `python3 scripts/plan_preflight.py plans/reg-driven-regimes` exit with 0.
- `docs/traceability.md` lists each requirement of each regime.

## Out of scope

- Funds pricing, loan servicing and the general ledger (owner, 2026-12-09). This includes RESPA servicing, distressed loan restructuring and the calculation of the lending limit base.
- The regimes in `reference/regimes.yaml` under `not_added`.
- A legal review. The marks of a specification say what a script verified (the quote is in the pinned text). They do not say that the rule reads the regulation correctly, and no lawyer reviewed it. The documents say this plainly (owner, 2026-12-09).
- Full parity with each rule of the loan origination specification. This plan adds regimes. It does not add each deadline and notice of that specification to the regimes that exist.
- A stop for human review in the graph, and a change of the default engine.
- Live model calls by the loop. Step `e06-live-check` is an operator step, with a local model by default.

## Launch (operator)

1. Merge the branch of plan `langgraph-trial` into `master` and keep its engine. (Its run finished on 2026-12-09 on the local branch `plan/langgraph-trial`.) Read `reference/owner-decisions.md`: part 1 holds the decisions of the owner, part 2 the defaults of the author, which the owner can change before the run.
2. Use the Python environment of plan `langgraph-trial` (the base packages and the pinned LangGraph packages). Put its `bin` folder first on `PATH`. Make sure that no `RUN_LIVE_*` variable and no tracing variable is set. Export `PYTHONPATH=tests` in that shell: the gates and `scripts/trace_spec.py` run `python3 -m unittest tests.test_<key>_evaluator` from the repository root, and several evaluator tests import `evaluator_contract` by its bare name (orchestrator decision, 2026-12-09, found by step `a04-rule-trace`).
3. Start `ralph-looper` for plan `reg-driven-regimes` with `--agent claude --on-limit handoff`. Docker must be available for the last script gate. The agent steps name no agent. Cost does not limit the run (owner, 2026-12-09): when a usage limit stops the driver, start it again with another agent, for example `--agent codex`.
4. The first step, `a00-dependencies`, is a script: it sets the patched versions of `mcp` and `anyio`. The driver then stops at the operator step `a01-environment`. Bring the environment up to date as that step says (`python3 -m pip install -r requirements.txt -r requirements-langgraph.txt anthropic==0.109.1`), check it with `python3 plans/reg-driven-regimes/tools/plan_tool.py check-env`, and start the driver again.
5. When the driver stops at step `a03-sources`, run `python3 plans/reg-driven-regimes/tools/plan_tool.py fetch-sources` on a machine with network access, commit the result on the step branch, and start the driver again.
