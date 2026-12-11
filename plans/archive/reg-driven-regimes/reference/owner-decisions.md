# Decisions for plan reg-driven-regimes

The owner decided the main points on 2026-12-09 and asked the author to make reasonable defaults for the rest and to record them. Part 1 holds what the owner said. Part 2 holds the defaults of the author: the owner can change each of them before the run starts.

## The purpose (owner, 2026-12-09)

This repository and the loan origination proof of concept ([reg-driven-los-poc](https://github.com/dullroar/reg-driven-los-poc)) are demonstrations. Their purpose is to show how far regulation-driven development can go. The product of that work is not a working system. It is specifications and test suites that a lender can put on the table when a project starts: they set the agenda of the first meeting, and a prospective vendor must come prepared, because the discovery work is already done.

What follows from that for this plan (author): the regime specifications, the tests and the traceability file are the deliverables that matter most. A step that must choose between a wider product and a clearer specification chooses the specification. The open questions that the plan finds (the deferred issues) are a deliverable too: they are agenda items.

## Part 1. Decided by the owner on 2026-12-09

1. **Regimes: all ten.** Ability to repay and qualified mortgages, RESPA at origination, the Military Lending Act, the notices of the Fair Credit Reporting Act, E-SIGN consent, Farm Credit borrower rights at origination, eligibility and scope of financing, chartered territory, collateral evaluation, and the lending limit.
   - The lending limit stays. It is not too near to the general ledger: the case gives the lending limit base as a fact, and the evaluator does not calculate it.
   - The disclosure of the effective interest rate of the borrower stays in the borrower rights regime. It is a disclosure to the borrower, not the cost of funds of the lender.
2. **The graph: no visible scope node.** The decision that a regime does not apply is made inside the agent, by code (requirement R8). Both engines get it.
3. **The prompts are built again by the loop agent**, which follows the builder contract. No provider API call.
4. **Cost does not limit the run.** The subscription plans of the owner have their own limits and do not renew by themselves. The run goes on until a limit stops it. Then the owner can hand the run to another agent (Codex) with the same driver.
5. **The legal reading is not proven, and the documents say so plainly.** The plan proves that each quote is in the pinned regulation text. It does not prove that each rule reads the text correctly.
6. **This repository points at the loan origination repository.** The other repository will point back.

7a. **The seven security alerts of the dependencies are the first step of the plan** (said after the first six). Step `a00-dependencies` sets the patched versions of `mcp` and `anyio`. See `dependency-alerts.md`.

## Part 2. Defaults of the author

7. **The steps name no agent.** An agent step has no `agent:` key, so the driver uses the agent of its `--agent` option. Start with `--agent claude --on-limit handoff` (the owner prefers Anthropic agents first). When a usage limit stops the run, start the driver again with `--agent codex`. The loop prompt and the step files are written for any agent. Reason: a step with `agent: claude` would ignore `--agent`, and decision 4 could not work.
8. **The LangGraph engine is kept, and it stays optional.** This plan needs `orchestrator/graph_engine.py` (gate of step `a01-environment`). If the owner removes the engine after the trial: delete `langgraph` from `BASE_MODULES` and the engine check in `tools/plan_tool.py`, and delete the LangGraph parts of step `e01-graph`.
9. **The spending rules of `AGENTS.md` for provider APIs do not change.** Decision 4 is about the subscription plans that the loop agents use. A call of a provider API from this repository still needs the estimate, the reservation and the ledger. The plan gives `builders.build run` that guard, which it lacks today.
10. **The live check at the end uses a local model.** Step `e06-live-check` is an operator step. Its default is a local Ollama model, which costs nothing and needs no reservation. The operator can use a provider API under the rules of `AGENTS.md`. To skip the check, delete the step.
11. **Regimes that the plan does not add:** high-cost mortgages (HOEPA), identity theft red flags, and the regimes that the loan origination proof of concept excludes. The reasons are under `not_added` in `regimes.yaml`.
12. **Scope inside a regime.** Where a regulation has more duties than one evaluator step can hold, the specification step takes the duties that a loan file at origination can show and that fail most clearly, and records each duty that it left out in the issue file of the regime. Those entries are agenda items, not defects.
13. **Values that the regulation leaves to the institution** (a policy threshold, a list of covered counties, a lending limit base) are pack values with the mark P, or S when the value was made up for the demonstration. The made-up institution of the demonstration has no real policy, so most such values are S.
14. **Statutes come from the 2024 edition of the United States Code at govinfo.gov.** A script can fetch it. A requirement that quotes a statute names the edition. A change of the law after that edition is not in the pinned text: the issue file of the regime says so where a step knows it from the regulation text.
15. **The old long-form files `specs/<key>.md` stay.** Each gets one line that says that `specs/regimes/<key>.md` replaces it for regulation content. The builder stops reading them. `specs/trid.md` does not exist and is not created.
16. **No gist for the regime specifications.** They are files of this public repository, and `docs/traceability.md` is the overview. A gist with a sync check, as the loan origination specification has, can be a later plan.
17. **The `los` pointers are not tested against the other repository.** A requirement can name IDs of the loan origination specification. The checker tests the form of the ID only. The plan of that repository was in progress on 2026-12-09, and its IDs for RESPA, the Military Lending Act and ability to repay were reserved, not written. A script that pins the list of IDs and tests each pointer can come when both plans are done.
18. **One pull request for the plan branch.** It will be large, and almost each file is under change control. The owner can stop the driver after a join step (`b90-existing-join`, `d90-register`) and review a group alone.
19. **Each pack stays at `draft_engineering_review`.** Who reviews the legal reading, and when, is not part of this plan.
