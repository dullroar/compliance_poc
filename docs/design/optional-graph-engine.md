---
gist: "Read when: you change the LangGraph batch engine, add a second batch engine, or decide whether to keep, extend or remove LangGraph."
---

# Optional graph engine

- **Constraint.** The batch is a small graph: the domain agents run at the same time, the auditor joins their results, and the narrative role follows. The asyncio engine does this in about 20 lines, with strong tests. It cannot continue a run that stopped.
- **Choice.** The asyncio engine is the reference and the default. The LangGraph engine is optional (`--engine langgraph`). It must give the same batch: the same results, the same payload for each role and the same stage order.
- **One module imports LangGraph.** Only `orchestrator/graph_engine.py` imports it. The base requirements do not name it. The default engine needs no new package.
- **The agents stay behind A2A.** The engine calls the agents only through the helpers of `orchestrator/batch.py`. The work inside one agent does not change.
- **The checkpoint never holds the loan payload.** It holds the agent results and a digest of the loan file. The nodes are closures over the loan data, so the graph state has no loan data. The engine refuses to run when a tracing variable is on.
- **Reason.** Saved state lets a run continue after a rate limit or a killed process without a second call to the roles that answered. The cost is a set of extra packages, so the engine stays optional and removal is one change.
- **What would contradict it.** A second module that imports LangGraph. A loan payload in the checkpoint or in a trace. A result that differs between the two engines. LangGraph in `requirements.txt`. A change to the default engine without a decision of the owner.

See [the operator guide](../langgraph-engine.md).
