# LangGraph trial - specification and execution agreement

Status: draft (written 2026-12-09). The owner approves it when the owner starts the run.

Each rule is marked **documented** (with its source) or **inferred** (the judgement of the author; the owner can change it).

## Goal and exclusions

Add LangGraph as a second, optional engine for the batch, beside the asyncio engine. Prove with tests that it gives the same batch. Add the one ability that the asyncio engine lacks: a saved run that can stop and continue. Measure what the library costs. The owner then decides to keep it, to extend it or to remove it.

"LangGraph" is the Python library `langgraph` of LangChain Inc. A colleague of the owner named it as "GraphLang". The package `graphlang` on PyPI is a different, small project and is not meant.

This work does NOT:

- change the work inside one agent (`agents/runner.py`), an A2A server, the registry, a prompt, a specification in `specs/` or an evaluator;
- change the behavior or the default of the asyncio engine;
- add a stop for human review, a retry policy or streaming;
- use LangChain model classes, LangGraph prebuilt agents, LangSmith or LangGraph Platform;
- make a model call or a provider API call.

## Requirements

### R1. The LangGraph engine gives the same batch as the asyncio engine

- Basis: inferred (a second engine is useful only if it is interchangeable). The rules that it must keep are documented in [registry-driven A2A orchestration](../../../docs/design/registry-driven-a2a-orchestration.md) and [raw and parsed results are both retained](../../../docs/design/raw-and-parsed-results-retained.md): the domain agents run independently, the auditor runs after all of them, the narrative role is opt-in and runs last, and a failed agent is a visible result that stops nothing and reaches the later stages as failure evidence.
- Interface: `orchestrator.graph_engine.run_graph(loan_data, config, agents=None, verbose=True, concurrency=None, remote_concurrency=None, local_concurrency=None, provider=None, narrative=False, checkpoint=None, run_id=None, resume=False)` is a coroutine. It returns `(results, narrative_result_or_None)`: the values of `batch.run_batch` and then `batch.run_narrative`. It calls the agents through `orchestrator.batch`, so a test that replaces `batch.send` replaces the transport of both engines. `graph_engine.RunError` is a `ValueError`. `graph_engine.mermaid()` returns the graph as Mermaid text.
- Example: with ECOA unreachable, both engines return the eight domain results in registry order and then `auditor`; `results["ecoa"]` has `parse_error` and no parsed output; the auditor got `{"status": "failed", ...}` for ECOA; each role got the same payload from both engines, with the same numbers and number types.
- Example: the widths are the same. Remote agents share a gate of `remote_concurrency` (default 2). Ollama agents share a gate of 1. An explicit `concurrency` is an overall cap.
- Acceptance check: `tests/test_graph_engine.py` (`ParityTests`, `GateTests`, `OperatorOutputTests`, `DiagramTests`).

### R2. A run with a checkpoint can stop and continue, and a good saved result is never called again

- Basis: inferred. The need is documented: a rate limit fails one role alone (`agents.yaml`, [parallelize spec R3](../parallelize/spec.md)), and today the only repair is a new batch that calls all roles again.
- Rule: `checkpoint` is the path of a SQLite file and `run_id` names one run in it. They go together. With `resume=True` the engine continues that run: if the run stopped in the middle, it first finishes the domain calls that did not finish. Then it calls again each domain role whose saved result is failed. The auditor runs again only if its input changed or its own saved result is failed. The narrative role, when asked for, runs again only if its input changed or its own saved result is failed or absent. A "failed" result has no parsed output and no text.
- Rule: the engine refuses, with `RunError` and with no agent call: a new run with a run id that the checkpoint has; a resume with no checkpoint file, an unknown run id, other loan data or another role selection; a checkpoint without a run id or a run id without a checkpoint; a checkpoint in a folder that does not exist.
- Example: a first run in which ECOA and VMI fail, then a resume in which all answer: the resume calls ECOA, VMI and the auditor, and no other role. The results equal those of one clean batch.
- Example: a resume of a complete run calls no agent and returns the saved results.
- Example: a process that is killed after three roles finished: a resume in a new process calls the other five roles and the auditor. It does not call the three.
- Acceptance check: `tests/test_graph_resume.py` (`RetryTests`, `StoppedRunTests`, `RefusalTests`).

### R3. Loan data and results stay inside the boundary

- Basis: documented ([agent contract, Safety](../../../AGENTS.md#safety): no sensitive record-level data in tracked files; the spending rules forbid a data disclosure without owner approval) and inferred (LangGraph installs the LangSmith client, which can send run data to a hosted service when a tracing variable is set).
- Rule: the engine refuses to run when `LANGSMITH_TRACING`, `LANGSMITH_TRACING_V2`, `LANGCHAIN_TRACING_V2` or `LANGCHAIN_TRACING` has a value other than empty, `false` or `0`. The engine opens no network connection of its own. The checkpoint holds the results of the agents and a digest of the loan payload, not the payload. The engine makes the checkpoint file readable by its owner only. Git ignores `*.sqlite` files and their side files.
- Acceptance check: `tests/test_graph_engine.py` (`DataBoundaryTests`), `tests/test_graph_resume.py` (`CheckpointFileTests`), `tests/test_graph_delivery.py` (`DocumentTests.test_checkpoint_files_are_ignored_by_git`).

### R4. LangGraph is optional and the default engine does not change

- Basis: inferred (the trial must be removable; [LLMRC-lite](https://github.com/dullroar/llmrc) asks for no framework lock-in).
- Rule: only `orchestrator/graph_engine.py` imports LangGraph. `requirements.txt` and `requirements-mcp.lock` do not name it. A batch with the default engine runs when every LangGraph import fails. `tests/test_batch_concurrency.py` passes with no change to that file.
- Acceptance check: `tests/test_batch_concurrency.py` (unchanged), `tests/test_graph_cli.py` (`OptionRuleTests`), `tests/test_graph_delivery.py` (`PinTests.test_the_base_requirements_do_not_pull_in_langgraph`).

### R5. The command line selects the engine and the run

- Basis: inferred.
- Rule: `batch` takes `--engine asyncio|langgraph` (default `asyncio`), `--checkpoint PATH`, `--run-id ID` and `--resume`. The last three need `--engine langgraph`; an option set that does not fit is a usage error (exit 2) before any agent call. A `RunError` prints `Error: <reason>` and exits with 1, with no result file. With `--engine langgraph` and no LangGraph package, the command prints what to install (it names `requirements-langgraph.txt`) and exits with 1, with no traceback. `graph` prints the Mermaid text. The result file, the report file and the exit codes of a batch are the same for both engines.
- Acceptance check: `tests/test_graph_cli.py`.

### R6. The packages are pinned and the test image requires them

- Basis: documented (the repository pins MCP packages in `requirements-mcp.lock` and runs its tests in Docker with no network: `scripts/test_docker.sh`).
- Rule: `requirements-langgraph.txt` names `langgraph==1.3.0` and `langgraph-checkpoint-sqlite==3.1.3` and uses `requirements-langgraph.lock` as constraints. The lock pins the 21 packages that they add. The test image installs them and sets `COMPLIANCE_REQUIRE_LANGGRAPH=1`. With that variable a missing LangGraph package is an error, not a skipped test.
- Acceptance check: `tests/test_graph_delivery.py` (`PinTests`, `ImageTests`) and `bash scripts/test_docker.sh`.

### R7. The documents tell an operator how to use the engine and why it is optional

- Basis: documented ([agent contract, Context ownership](../../../AGENTS.md#context-ownership): a design reason belongs in `docs/design/`, one premise per file).
- Rule: `docs/langgraph-engine.md` is the operator guide. Its one Mermaid block equals `graph_engine.mermaid()`. `README.md` and `docs/README.md` point to it. `docs/design/optional-graph-engine.md` records the premise.
- Acceptance check: `tests/test_graph_delivery.py` (`DocumentTests`), `python3 scripts/build_indexes.py --check`, `python3 scripts/check_context.py`.

### R8. The trial ends with measured facts and the owner decides

- Basis: documented (owner request of 2026-12-09: use LangGraph here only if it fits).
- Rule: `plans/langgraph-trial/results.md` records the number and size of the added packages, the code lines of each engine, the import times, the time that each engine adds to one batch, the size of a checkpoint, and a clean run of the protected tests. A script writes it. It gives no verdict.
- Acceptance check: `python3 plans/langgraph-trial/tools/plan_tool.py check-results` and `verify`.

## Constraints and assumptions

- The facts about LangGraph 1.3.0 in [reference/findings.md](./reference/findings.md) were measured on 2026-12-09. A later version can differ. The pins hold the trial to the measured version.
- The agents stay behind A2A. The engine runs in the orchestrator process and calls `batch._one`. So the engine adds no state to an agent, and an agent does not know which engine called it.
- The checkpoint is a local SQLite file. One process writes one run at a time. Two processes that write the same run id at the same time are not supported (inferred; the guide must say so).
- A resume needs the same loan file. The engine compares a digest and does not save the payload. So a lost loan file cannot be recovered from the checkpoint. This is intended (R3).
- Assumption that can be wrong: the pinned wheels exist for the platform of the operator. The measured platform is Linux x86-64 with Python 3.12. The owner can confirm other platforms.

## Domain challenge

- *Suspicious - explain it:* the batch is three stages and about 20 lines of asyncio. Does a graph library earn its place? Answer (author): not for the fan-out alone. The trial judges it on what the repository lacks (a saved run that can continue) and on what it costs (21 packages). The same resume can be written by hand without LangGraph; the author estimates about 60 lines, and nobody measured it. `results.md` gives the owner the measured side of that comparison. The engine is optional so that removal is one decision.
- *Suspicious - explain it:* a resume shows the auditor a mix of old and new domain results. Answer: each result is a deterministic decision record with its own timestamp, and each agent is independent of the others (design premise). The auditor runs again whenever its input changed, so its result never describes an older input.
- *Suspicious - explain it:* a role fails again on resume with the same error. The auditor is not called again. Answer: its input did not change, so its saved result is still correct.
- *Contradicts a confirmed rule:* stop the batch when one domain agent fails, to make a resume simpler. Rejected: a failed agent is a result and does not stop the batch.
- *Contradicts a confirmed rule:* save the loan payload in the checkpoint so that a resume needs no loan file. Rejected by R3.
- *Suspicious - explain it:* the work inside one agent has a retry loop (narrative, check, one retry, fallback). It also has the shape of a graph. Answer: it is provider-specific, well tested and has no need for saved state. A port would add risk and no ability. It is out of scope.

## Delegated authority

- The executor MAY: change the files in the `touches` of its step; add helper functions to `orchestrator/batch.py` when the behavior of `run_batch` and `run_narrative` does not change; choose the internal design of `orchestrator/graph_engine.py`.
- The executor MUST NOT: change a protected test or a file in `plans/langgraph-trial/acceptance/`, `reference/` or `tools/`; change a requirement; add LangGraph to `requirements.txt`; install or upgrade a package; make a model call or a provider API call; set a `RUN_LIVE_*` variable; change `agents/`, `compliance_common/`, `compliance_mcp/`, `prompts/`, `specs/`, `agents.yaml`, `scripts/`, a workflow or `controls.toml`; push or publish.

## Acceptance and evidence

- Protected checks: `tests/test_graph_engine.py`, `tests/test_graph_resume.py`, `tests/test_graph_cli.py`, `tests/test_graph_delivery.py` (exact copies of `plans/langgraph-trial/acceptance/`), `tests/test_batch_concurrency.py` (as it is on `master`), and `plans/langgraph-trial/tools/plan_tool.py`.
- Combined validation: `python3 plans/langgraph-trial/tools/plan_tool.py verify && python3 scripts/check_context.py && python3 scripts/plan_preflight.py plans/langgraph-trial`, and `bash scripts/test_docker.sh`.
- Each step records its evidence in its `evidence:` field.

## Escalate when

A protected test cannot pass as written with the pinned packages. The pinned packages cannot be installed. A requirement needs a change outside `touches` or in an agent. The engine can meet R2 only if it saves the loan payload. Bring the specific decision, not a status report. A failed test inside scope is implementation trouble: diagnose, repair, continue.

## Exceptions and retirements

None expected. If the owner removes the engine after the trial, that is outcome 3 (requirement withdrawn): record who withdrew it and why in `results.md`.
