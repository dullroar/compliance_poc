# LangGraph 1.3.0: facts that were measured for this plan

The author measured these facts on 2026-12-09 with Python 3.12.3 on Linux x86-64, with the packages of `requirements-langgraph.lock.txt` in this folder. Each fact comes from a run of real code, not from memory or from a document. If the installed package behaves differently, the installed package is right: record the difference in your step file.

No step may change this file.

## The name

The owner's colleague said "GraphLang". The library that is meant is LangGraph (`langgraph` on PyPI, by LangChain Inc., MIT license). A package with the name `graphlang` exists on PyPI at version 0.0.1. It is a different, small project. Do not install it.

## Packages

- `pip install -r requirements.txt -r requirements-langgraph.txt anthropic==0.109.1` (with the two requirement files at the repository root) resolves with the constraints of `requirements-mcp.lock`, and `pip check` reports no conflict.
- LangGraph adds 21 packages (about 50 MB on disk): `langgraph`, `langgraph-checkpoint`, `langgraph-checkpoint-sqlite`, `langgraph-prebuilt`, `langgraph-sdk`, `langchain-core`, `langchain-protocol`, `langsmith`, `aiosqlite`, `sqlite-vec`, `orjson`, `ormsgpack`, `xxhash`, `zstandard`, `uuid_utils`, `tenacity`, `jsonpatch`, `jsonpointer`, `requests-toolbelt`, `websockets`, `distro`.
- No package that `requirements.txt` installs changes its version.
- The existing test suite passes in that environment: 690 tests, 8 skipped (the live tests).

## Imports that work

```python
from langgraph.graph import END, START, StateGraph
from langgraph.types import Send
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
```

## Graph

- The state is a `TypedDict`. A field with `Annotated[dict, reducer]` merges the writes of parallel tasks: `reducer(old, new)` returns the merged value. Without a reducer, two writes to one field in one step raise `InvalidUpdateError`.
- A fan-out is a conditional edge from `START` whose function returns a list of `Send("domain", {"key": key})`. The function can also return the name of a node, for example when the list would be empty. Give the possible targets as the third argument, so that the diagram is complete: `builder.add_conditional_edges(START, fan_out, ["domain", "auditor"])`.
- A node that a `Send` starts gets only the argument of the `Send`. It does not get the state.
- `builder.add_edge("domain", "auditor")` makes `auditor` run once, after all `domain` tasks of the step.
- A node can be `async`. Its return value is a dictionary of state fields to write. A node can return `{}`: the state does not change.
- An `asyncio.Semaphore` inside a node limits how many tasks call an agent at the same time. The peaks were exactly the widths of the asyncio engine.
- The merged results came out in the order of the `Send` list in each measured run. Do not rely on it: build the result dictionary in the order of the selected roles.
- Integers, floats, `None`, booleans and nested values keep their value and their type through the state and through the SQLite checkpoint (`3` stays `3`, `3.0` stays `3.0`, `2**53 + 1` stays exact).
- `builder.compile().get_graph().draw_mermaid()` returns Mermaid text. Two calls return the same text.
- With no checkpoint, `await builder.compile().ainvoke(input)` returns the final state as a dictionary.

## Checkpoint and resume

- `async with AsyncSqliteSaver.from_conn_string(path) as saver:` opens the file and makes its tables. `builder.compile(checkpointer=saver)` uses it. The folder must exist.
- One run is one thread: `config = {"configurable": {"thread_id": run_id}}`. One file can hold many threads.
- `snapshot = await graph.aget_state(config)`. For an unknown thread, `snapshot.values` is `{}` and `snapshot.next` is `()`. For a complete run, `snapshot.next` is `()` and `snapshot.values` is the final state. For a run that stopped in the middle, `snapshot.next` is not empty.
- **A run that stopped in the fan-out:** the results of the tasks that finished before the stop are saved, also when the step did not complete. `snapshot.values["results"]` shows them. `await graph.ainvoke(None, config)` continues the run: it does not run the finished tasks again, and it runs the tasks that had started but not finished again.
- **`interrupt_before`:** `await graph.ainvoke(None, config, interrupt_before=["auditor", "narrative"])` finishes the open `domain` tasks and stops before those nodes. When the run already waits at one of those nodes, the call returns at once and calls nothing.
- **A new pass on a saved thread:** `await graph.ainvoke({"want_narrative": True}, config)` on a thread that is complete, or that waits at a node, starts again at `START`. The saved state stays. The fields of the input replace the saved fields. So a fan-out function that selects only the roles with no good result makes this pass a retry of the failed roles.
- **A killed process:** a child process ended with `os._exit` one second after three roles had finished. A new process opened the same file and continued. It did not call those three roles again.
- An exception class that extends `BaseException` (not `Exception`) passes through `batch._one` and out of `ainvoke`. The tests use one to model the end of the process.
- The checkpoint of one run with results of real size (the committed `sample_loan_results.json`) is about 1.7 MB.

## Tracing and network

- LangGraph installs the LangSmith client. With no variable set, tracing is off.
- Tracing turns on when one of these variables is `true`: `LANGSMITH_TRACING`, `LANGSMITH_TRACING_V2`, `LANGCHAIN_TRACING_V2`, `LANGCHAIN_TRACING`. The LangSmith documentation says that tracing sends the inputs and outputs of each node to a hosted service. The author did not turn it on to measure that.
- `langsmith.utils.tracing_is_enabled()` reads the variables through a cache. A test that sets a variable later can get the old answer. Read `os.environ` yourself.
- With `socket.socket.connect`, `socket.socket.connect_ex` and `socket.create_connection` replaced by a function that raises, a batch with and without a checkpoint ran to the end. The engine opened no network connection.

## Cost of the engine

Measured with instant fake agents that return the sample results, all roles and the narrative role, median of 5:

| Engine | Time for one batch |
| --- | --- |
| asyncio | about 2 ms |
| LangGraph, no checkpoint | about 6 ms |
| LangGraph, with checkpoint | about 50 ms |

`import orchestrator.graph_engine` takes about 0.4 s more than `import orchestrator.batch`. A real batch takes tens of seconds, because the models are slow.

## One design that passed the protected tests

The author wrote a reference engine outside the repository (about 130 code lines in `orchestrator/graph_engine.py`, about 20 changed lines in `orchestrator/batch.py`, about 50 added lines in `orchestrator/cli.py`). With it, the four protected test files and `tests/test_batch_concurrency.py` passed (100 tests, 0 skipped), and the full suite passed. The reference is not in the repository. You can use this design or another one. The tests decide.

- **Shared helpers in `batch.py`.** `failed(result)` is true when a result has no parsed output and no text (the same case as the failure branch of `_as_text_or_parsed`). `select_keys(config, agents)`, `make_gates(concurrency, remote_concurrency, local_concurrency)`, `report_rate_limits(results)` and `auditor_input(loan_data, results)` hold the parts of `run_batch` that both engines need. `run_batch` calls them.
- **State.** `loan_digest`, `keys`, `want_narrative`, `results` (with a merge reducer), `auditor`, `auditor_basis`, `narrative`, `narrative_basis`.
- **The loan payload is not in the state.** The function that builds the graph gets `loan_data`, `config`, the gates, the provider and `verbose` as arguments, and the nodes are closures over them. A `Send` carries only the role key. The state has a SHA-256 digest of the JSON text of the loan payload (`json.dumps(value, sort_keys=True, default=str)`).
- **Fan-out.** It selects the roles for which `batch.failed(state["results"].get(key))` is true. On a first pass that is every role. With no such role it returns `"auditor"`.
- **Basis.** The auditor node builds its input, takes the digest of that input, and returns `{}` when the saved auditor result is good and the saved `auditor_basis` equals the digest. Otherwise it calls the auditor and saves the result and the digest. The narrative node does the same with `narrative_basis`. This gives the rule "a stage runs again only if its input changed or its own result failed".
- **The rate-limit line.** The auditor node prints it (through `report_rate_limits`) before it does its own work. That is the point where all domain results are there.
- **Resume.** Read the snapshot. Refuse the cases of R2. If `snapshot.next` is not empty, call `ainvoke(None, config, interrupt_before=["auditor", "narrative"])`. Then call `ainvoke({"want_narrative": narrative}, config)` in every case. The first call finishes only the domain calls. So a stopped run that also has a failed role calls the auditor once, not twice.
- **A new run.** Refuse it when the snapshot has values or a next node. Else `ainvoke({"loan_digest": ..., "keys": ..., "want_narrative": ...}, config)`.
- **The file.** If the file does not exist, make it with `os.open(path, os.O_CREAT | os.O_RDWR, 0o600)` and close it, before `AsyncSqliteSaver` opens it. Check first that the folder exists.
- **Tracing.** Before anything else, refuse when one of the four variables has a value that is not empty, `false` or `0` (compare in lower case).
- **`mermaid()`.** Build the graph with empty arguments, compile it with no checkpoint and return `get_graph().draw_mermaid()`.
- **The command line.** A function returns the reason why the options do not fit, and `main` gives it to `batch_parser.error`. A second function imports `graph_engine` inside a `try` and prints the install line on `ImportError`.
