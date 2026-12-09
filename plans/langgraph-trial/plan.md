---
gist: "Read me when: you run or review the trial of LangGraph as a second, optional engine for the batch (parity with the asyncio engine, checkpoint and resume)."
---

# Plan: LangGraph trial

This file is the high-level plan. See [spec.md](./spec.md) for requirements and protected checks. The work is in `steps/`. The measured facts about the library are in [reference/findings.md](./reference/findings.md).

## Approach

**Why this repository.** The owner asked on 2026-12-09 if LangGraph fits one of the repositories whose product is a set of agents. This repository is the best candidate. Its batch is a small graph: eight domain agents fan out, the auditor joins their results, the narrative role follows. The other repositories are not: one is a single prompt, one runs coding agents from state in Git, and the loan origination system has no model at run time.

**Why a trial and not a migration.** The asyncio engine is about 20 lines, has strong tests and has no defect. LangGraph cannot make that part simpler. What it can add is saved state: a run that stops (a rate limit, a closed laptop, a killed process) can continue without a second call to the roles that answered. The cost is 21 more packages. So the plan adds LangGraph beside the asyncio engine, behind `--engine langgraph`, and the default does not change. If the owner does not want it, removal is one closed pull request.

**The protected tests come first.** The author wrote the acceptance tests before the plan and ran them against a reference engine outside the repository. All of them passed on 2026-12-09 (see findings). Step 02 copies them into `tests/`. No later step has them in `touches`, so the driver rejects a change to them. Each step has a gate that runs the tests for its part.

**The asyncio engine is the reference.** A parity test runs both engines against the same fake A2A transport and compares the results, the payload of each role and the stage order. No test calls a model.

**One file imports LangGraph.** `orchestrator/graph_engine.py` builds the graph and calls the agents through the helpers of `orchestrator/batch.py`. The agents stay behind A2A. The work inside one agent does not change.

**The owner decides at the end.** Step 08 writes measured facts to `results.md`. The pull request of the plan branch is the decision point.

## Steps

| Step | Goal | Route | Depends on |
| --- | --- | --- | --- |
| 01-environment | The Python of the run has the pinned LangGraph packages. | operator | none |
| 02-protected-files | The pinned requirement files and the four protected test files are in place. | script | 01 |
| 03-graph-engine | The LangGraph engine runs one batch and gives the same batch as the asyncio engine. | claude | 02 |
| 04-checkpoint-resume | A run with a checkpoint can stop and continue. | claude | 03 |
| 05-command-line | `batch --engine langgraph`, `--checkpoint`, `--run-id`, `--resume` and `graph`. | claude | 04 |
| 06-documents | The operator guide, the README section, the design premise and the Git ignore lines. | claude | 05 |
| 07-test-image | The test image installs the optional packages and requires their tests. | claude | 06 |
| 08-results | `results.md` with the measured facts, and the combined validation. | script | 07 |

## Parallelism

None. The steps are a chain: each step needs the code of the step before it. Use `jobs: 1`.

## Risks

- **The executor remembers an older LangGraph API.** The findings file gives the measured facts for the pinned version, and the loop prompt tells the executor to read the installed package, not to trust memory.
- **A test is skipped, and the gate passes with nothing proved.** Each gate sets `COMPLIANCE_REQUIRE_LANGGRAPH=1`. With it, a missing package is an import error. The test image sets the same variable.
- **The asyncio engine changes by accident when helpers move.** `tests/test_batch_concurrency.py` is protected and is in the gates of steps 03, 04 and 05.
- **Loan data leaves the machine through tracing.** The engine refuses to run with a tracing variable set, and a protected test fails if the engine opens a network connection.
- **The Docker gate is slow.** The full suite takes about 6 minutes on the machine of the author, and the image build needs the network. `loop.yaml` gives the gate 45 minutes.
- **A pinned wheel is not available later.** The run then stops at step 01 or 07 with a clear message. The owner decides on new pins. The executor does not change them.
- **The trial shows that the library is not worth its cost.** That is a valid result. `results.md` records the facts, and the owner closes the pull request.
