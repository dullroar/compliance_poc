# Owner decisions for plan reg-driven-regimes

The plan is a draft. Each point below has a default that the plan uses now, and what changes if the owner decides differently. Decide them before the run starts. Record each decision in this file with its date.

## 1. Which regimes the plan adds

- Default: the ten regimes under `new` in `regimes.yaml`: ability to repay and qualified mortgages, RESPA at origination, the Military Lending Act, the notices of the Fair Credit Reporting Act, E-SIGN consent, Farm Credit borrower rights at origination, eligibility and scope of financing, chartered territory, collateral evaluation, and the lending limit.
- The first five are consumer regimes. The last five are Farm Credit Administration rules for one loan. The loan origination proof of concept has all ten (RESPA, the Military Lending Act and ability to repay are in its plan in progress).
- Open point: is "retail loan compliance" the ten, or the five consumer regimes only? Each regime is three steps. To remove a regime, delete its entry in `regimes.yaml` and run `python3 plans/reg-driven-regimes/tools/make_steps.py`.
- Open point: the lending limit needs the lending limit base, which comes from capital in the general ledger. The default keeps the regime and takes the base as a fact of the case. If that is too near to the general ledger, remove `llim`.
- Open point: borrower rights include the disclosure of the effective interest rate of the borrower. The default keeps it, because it is a disclosure to the borrower and not the cost of funds of the lender. If that is too near to funds pricing, the specification step leaves subpart B out.
- Not added, with the reason, under `not_added` in `regimes.yaml`: high-cost mortgages (HOEPA), identity theft red flags, and the regimes that the loan origination proof of concept excludes.

## 2. The LangGraph engine

- Default: the owner keeps the engine of plan `langgraph-trial`, and it stays optional. This plan needs `orchestrator/graph_engine.py` (gate of step `a01-environment`).
- If the owner removes the engine after the trial: delete `langgraph` from `BASE_MODULES` and the engine check in `tools/plan_tool.py`, delete the LangGraph parts of step `e01-graph`, and keep its asyncio parts.
- Fact for the decision: the graph of the trial takes its regimes from the registry. Ten more regimes need no new node. What this plan changes for the graph is a test with all regimes on both engines, the result of a regime that does not apply, and the guide.
- Option not taken: a visible `scope` node in the graph that decides the applicable regimes before the fan-out. It makes a better picture. The plan does not use it, for two reasons. The orchestrator would run the evaluators itself, and today only the agents do that behind A2A. The two engines must give the same batch, so the asyncio engine would need the same stage. The plan puts the decision inside the agent instead (R8): both engines and the chat get it, and no boundary moves.

## 3. How the prompts are built again

- Default: the loop agent is the builder. It follows `builders/agent_builder.md`, writes the prompt body, and `python3 -m builders.build body` puts it through the guards of the build. No provider API call, no cost.
- The plan also gives `builders.build run` (the build with a provider call) the estimate and reservation that `AGENTS.md` requires. Today it has none.
- Alternative: the operator runs `builders.build run` for each agent after step `c04-builder-contract`, inside the USD 20 budget for the Anthropic API. This needs the baseline of earlier spending in the ledger first (`AGENTS.md`).

## 4. A live check at the end

- Default: step `e05-live-check` is an operator step. The operator runs one batch on the fixture with all regimes, with a real model, and records how many narratives the model wrote and how many fell back to code. The fakes in the tests cannot show whether a real model keeps to the stricter citation rule.
- The operator chooses the provider. A local Ollama model costs nothing. A provider API needs the estimate, the reservation and the ledger of `AGENTS.md`, for 18 domain agents, the auditor and the narrative role.
- To skip it: delete the step and remove it from the `depends_on` of `e06-spec-revision`.

## 5. The old long-form specifications

- Default: `specs/<key>.md` (the long-form agent guidance, with no requirement IDs) stays. Each file gets one line that says that `specs/regimes/<key>.md` replaces it for regulation content. The builder stops reading it. `specs/trid.md` does not exist today and is not created.
- Alternative: move the nine files to `specs/archive/`.

## 6. Publication of the regime specifications

- Default: none. The regime specifications are files of this public repository.
- The loan origination specification is also a public gist with a sync check. If the owner wants the same here, it is one more script and one operator step, and it is not in this draft.

## 7. Cross-check with the loan origination specification

- Default: a requirement can name IDs of the loan origination specification in its `los` field. The checker tests the form of the ID only.
- The plan `demo-correctness` of that repository is in progress, and its IDs for RESPA, the Military Lending Act and ability to repay were reserved and not written on 2026-12-09. When it is done, a script can pin the list of its IDs and test each `los` entry against it. That check is not in this draft.

## 8. Review of the legal reading

- The plan proves that each quote is in the pinned regulation text. It does not prove that each rule reads the text correctly. No person reviews the specifications inside the plan.
- `docs/traceability.md` puts each requirement beside its citation for a reviewer. Who reviews it, and when, is the decision of the owner. Each pack stays at `draft_engineering_review` until then.
