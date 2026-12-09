# Goal: LangGraph trial

## Ralph loop prompt

Use this prompt for each loop iteration. It has no chat history, so keep it complete.

> You work on plan `langgraph-trial` in this repository. Read `AGENTS.md`, then `plans/langgraph-trial/goal.md`, `plan.md` and `spec.md`.
> Open the step file you were given. Read its "Resume notes" and the history of the worktree. Work only in the worktree you were given, on its branch.
> Do only that step. Change only the files in `touches`.
> Read `plans/langgraph-trial/reference/findings.md` before you write code that uses LangGraph. It holds the facts that were measured with the pinned version. You have no web access. Do not trust what you remember about LangGraph when it differs from that file or from the installed package. To check an API, read the installed package with `python3 -c "import langgraph, inspect; ..."`.
> The protected tests are `tests/test_graph_engine.py`, `tests/test_graph_resume.py`, `tests/test_graph_cli.py`, `tests/test_graph_delivery.py` and `tests/test_batch_concurrency.py`. They decide what the code must do. Do not change, skip or delete them. Do not change `plans/langgraph-trial/acceptance/`, `reference/` or `tools/`. If a protected test cannot pass as written, write the exact test and the reason under "Resume notes" and stop. Do not work around it.
> LangGraph is optional. Only `orchestrator/graph_engine.py` imports it. Do not add it to `requirements.txt`. Do not use LangChain model classes, LangGraph prebuilt agents or LangSmith. The engine calls the agents only through the helpers of `orchestrator/batch.py`.
> Make no model call and no provider API call. All tests use fakes. Do not set a `RUN_LIVE_*` variable. Do not install or upgrade a package: the operator made the environment.
> Do not change `agents/`, `compliance_common/`, `compliance_mcp/`, `prompts/`, `specs/`, `agents.yaml`, a script in `scripts/`, a workflow or `controls.toml`.
> Run the `gate` command from the repository root. If it fails, find the cause and fix it. Do not weaken or delete the gate.
> When the gate passes, write the gate command, the result and the date under "Record" in the step file, and commit. The driver runs the gate again and records the status and the evidence. Do not write that the step passed.
> If you cannot finish, write what remains under "Resume notes" in the step file, and commit.
> If you are blocked, or a tool that the step needs is refused, write the failed check and the necessary decision under "Resume notes". Do not guess.
> Never write secrets, personal data or personal paths in any file. Write code comments and documents in Simplified Technical English.

## Goal

LangGraph is a Python library that runs a workflow as a graph of steps with saved state. This plan tests it on the one part of this repository that has the shape of a graph: the batch (the domain agents at the same time, then the auditor, then the narrative role).

When the plan is done, `python -m orchestrator.cli batch` has a second, optional engine. `--engine langgraph` runs the same batch through LangGraph and gives the same results as the default engine. It adds one ability that the default engine does not have: a run with `--checkpoint` and `--run-id` can stop and continue with `--resume`, and a role with a good saved result is not called again. The default engine stays `asyncio`, does not change its behavior, and needs no new package.

The plan ends with measured facts in `results.md`. The owner then decides to keep the engine, to extend it or to remove it.

## Done when

- `python3 plans/langgraph-trial/tools/plan_tool.py verify` exits with 0. It checks the protected files, `results.md` and the full offline test suite with the LangGraph tests required.
- `bash scripts/test_docker.sh` exits with 0. The test image installs the optional packages, and no LangGraph test is skipped there.
- `python3 scripts/check_context.py` and `python3 scripts/plan_preflight.py plans/langgraph-trial` exit with 0.
- `plans/langgraph-trial/results.md` holds the facts for the decision of the owner.

## Out of scope

- The work inside one agent (`agents/runner.py`: the tool call, the narrative checks, the retry and the fallback). It stays as it is.
- The A2A servers, the registry `agents.yaml`, chat mode, the builders and the benchmarks.
- A stop for human review (a LangGraph interrupt). It is the most useful next step if the owner keeps the engine, and it needs its own plan, because it changes the result structure.
- LangChain model classes, LangGraph prebuilt agents, LangSmith and LangGraph Platform.
- A change of the default engine.
- Live model calls. This plan spends nothing on a provider API.

## Launch (operator)

1. Make a Python 3.12 environment outside the repository. Install the packages of the test image and the pinned LangGraph packages:
   `python3 -m pip install -r requirements.txt -c plans/langgraph-trial/reference/requirements-langgraph.lock.txt langgraph==1.3.0 langgraph-checkpoint-sqlite==3.1.3 anthropic==0.109.1`
2. Put the `bin` folder of that environment first on `PATH`. Make sure that no `RUN_LIVE_*` variable and no `LANGSMITH_*` or `LANGCHAIN_*` tracing variable is set.
3. Check it: `python3 plans/langgraph-trial/tools/plan_tool.py check-env`. This is also the gate of step `01-environment`.
4. Start `ralph-looper` for plan `langgraph-trial` with `--agent claude`. Docker must be available: the gate of step `07-test-image` builds the test image.
