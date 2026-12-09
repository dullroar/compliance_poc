"""Optional LangGraph engine for the batch: domain roles in parallel, then the auditor, then (optionally) narrative.

This is the only module that imports LangGraph. It calls the agents through `batch._one`, so the gates, the
failure records and the progress lines are the same as in the asyncio engine (`batch.run_batch`).
"""
from __future__ import annotations

import os
from typing import Annotated, Any, TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import Send

from . import batch

TRACING_VARIABLES = ("LANGSMITH_TRACING", "LANGSMITH_TRACING_V2", "LANGCHAIN_TRACING_V2", "LANGCHAIN_TRACING")


class RunError(ValueError):
    """The engine refuses to run with these arguments or in this environment."""


def _merge(old: dict | None, new: dict | None) -> dict:
    return {**(old or {}), **(new or {})}


class State(TypedDict, total=False):
    keys: list[str]
    want_narrative: bool
    results: Annotated[dict, _merge]
    auditor: dict
    narrative: dict


def check_tracing() -> None:
    """Tracing sends node inputs and outputs to a hosted service. Loan data must not leave this way."""
    for name in TRACING_VARIABLES:
        if os.environ.get(name, "").strip().lower() not in ("", "false", "0"):
            raise RunError(f"{name} is on. LangSmith tracing would send loan data to a hosted service. Unset {name} and run again.")


def build(loan_data: Any = None, config: dict | None = None, gates: dict | None = None, overall: Any = None,
          provider: str | None = None, verbose: bool = True, narrative: bool = False):
    """Make the graph. The nodes are closures over the loan data, so the loan is not in the graph state."""
    config = config or {}
    gates = gates or {}

    def fan_out(state: State):
        return [Send("domain", {"key": key}) for key in state["keys"]]

    async def domain(arg: dict) -> dict:
        key = arg["key"]
        gate = gates.get(batch.gate_class(batch.resolve_provider(config[key], provider)))
        return {"results": {key: await batch._one(key, config, loan_data, verbose, gate, overall)}}

    async def auditor(state: State) -> dict:
        results = state["results"]
        batch.report_rate_limits(results)
        return {"auditor": await batch._one("auditor", config, batch.auditor_input(loan_data, results), verbose)}

    async def narrative_node(state: State) -> dict:
        everything = {**state["results"], "auditor": state["auditor"]}
        return {"narrative": await batch.run_narrative(everything, config, verbose)}

    def after_auditor(state: State) -> str:
        return "narrative" if state.get("want_narrative") else END

    builder = StateGraph(State)
    builder.add_node("domain", domain)
    builder.add_node("auditor", auditor)
    builder.add_node("narrative", narrative_node)
    builder.add_conditional_edges(START, fan_out, ["domain"])
    builder.add_edge("domain", "auditor")
    builder.add_conditional_edges("auditor", after_auditor, ["narrative", END])
    builder.add_edge("narrative", END)
    return builder.compile()


def mermaid() -> str:
    return build().get_graph().draw_mermaid()


async def run_graph(loan_data: Any, config: dict[str, dict], agents: list[str] | None = None, verbose: bool = True,
                    concurrency: int | None = None, remote_concurrency: int | None = None, local_concurrency: int | None = None,
                    provider: str | None = None, narrative: bool = False, checkpoint: str | None = None,
                    run_id: str | None = None, resume: bool = False) -> tuple[dict[str, dict], dict | None]:
    """Run one batch through the graph. Returns (results, narrative result or None), like the asyncio engine."""
    check_tracing()
    if checkpoint or run_id or resume:
        raise RunError("checkpoint, run_id and resume are not supported yet")
    keys = batch.select_keys(config, agents)
    gates, overall = batch.make_gates(concurrency, remote_concurrency, local_concurrency)
    graph = build(loan_data, config, gates, overall, provider, verbose, narrative)
    final = await graph.ainvoke({"keys": keys, "want_narrative": narrative, "results": {}})
    results = {key: final["results"][key] for key in keys}
    results["auditor"] = final["auditor"]
    return results, (final["narrative"] if narrative else None)
