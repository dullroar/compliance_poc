"""Optional LangGraph engine for the batch: domain roles in parallel, then the auditor, then (optionally) narrative.

This is the only module that imports LangGraph. It calls the agents through `batch._one`, so the gates, the
failure records and the progress lines are the same as in the asyncio engine (`batch.run_batch`).
"""
from __future__ import annotations

import hashlib
import json
import os
from typing import Annotated, Any, TypedDict

from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Send

from . import batch

TRACING_VARIABLES = ("LANGSMITH_TRACING", "LANGSMITH_TRACING_V2", "LANGCHAIN_TRACING_V2", "LANGCHAIN_TRACING")


class RunError(ValueError):
    """The engine refuses to run with these arguments or in this environment."""


def _merge(old: dict | None, new: dict | None) -> dict:
    return {**(old or {}), **(new or {})}


def digest(value: Any) -> str:
    """SHA-256 of the JSON text of a value. The checkpoint holds this digest, not the value."""
    return hashlib.sha256(json.dumps(value, sort_keys=True, default=str).encode("utf-8")).hexdigest()


def failed(result: dict | None) -> bool:
    """True when a result has no parsed output and no text (or is absent)."""
    return not result or (result.get("parsed") is None and not result.get("raw_text"))


class State(TypedDict, total=False):
    loan_digest: str
    keys: list[str]
    want_narrative: bool
    results: Annotated[dict, _merge]
    auditor: dict
    auditor_basis: str
    narrative: dict
    narrative_basis: str


def check_tracing() -> None:
    """Tracing sends node inputs and outputs to a hosted service. Loan data must not leave this way."""
    for name in TRACING_VARIABLES:
        if os.environ.get(name, "").strip().lower() not in ("", "false", "0"):
            raise RunError(f"{name} is on. LangSmith tracing would send loan data to a hosted service. Unset {name} and run again.")


def build(loan_data: Any = None, config: dict | None = None, gates: dict | None = None, overall: Any = None,
          provider: str | None = None, verbose: bool = True, narrative: bool = False, checkpointer: Any = None):
    """Make the graph. The nodes are closures over the loan data, so the loan is not in the graph state."""
    config = config or {}
    gates = gates or {}

    def fan_out(state: State):
        """Call the roles that have no good result. With none, go on to the auditor."""
        saved = state.get("results") or {}
        todo = [key for key in state["keys"] if failed(saved.get(key))]
        return [Send("domain", {"key": key}) for key in todo] or "auditor"

    async def domain(arg: dict) -> dict:
        key = arg["key"]
        gate = gates.get(batch.gate_class(batch.resolve_provider(config[key], provider)))
        return {"results": {key: await batch._one(key, config, loan_data, verbose, gate, overall)}}

    async def auditor(state: State) -> dict:
        results = {key: state["results"][key] for key in state["keys"]}
        payload = batch.auditor_input(loan_data, results)
        basis = digest(payload)
        if not failed(state.get("auditor")) and state.get("auditor_basis") == basis:
            batch.report_code_answered(results)     # a resume that calls no role still names the roles that code answered
            return {}
        batch.report_rate_limits(results)
        batch.report_code_answered(results)
        return {"auditor": await batch._one("auditor", config, payload, verbose), "auditor_basis": basis}

    async def narrative_node(state: State) -> dict:
        everything = {**{key: state["results"][key] for key in state["keys"]}, "auditor": state["auditor"]}
        basis = digest(batch._as_text_or_parsed(everything))
        if not failed(state.get("narrative")) and state.get("narrative_basis") == basis:
            return {}
        return {"narrative": await batch.run_narrative(everything, config, verbose), "narrative_basis": basis}

    def after_auditor(state: State) -> str:
        return "narrative" if state.get("want_narrative") else END

    builder = StateGraph(State)
    builder.add_node("domain", domain)
    builder.add_node("auditor", auditor)
    builder.add_node("narrative", narrative_node)
    builder.add_conditional_edges(START, fan_out, ["domain", "auditor"])
    builder.add_edge("domain", "auditor")
    builder.add_conditional_edges("auditor", after_auditor, ["narrative", END])
    builder.add_edge("narrative", END)
    return builder.compile(checkpointer=checkpointer)


def mermaid() -> str:
    return build().get_graph().draw_mermaid()


async def run_graph(loan_data: Any, config: dict[str, dict], agents: list[str] | None = None, verbose: bool = True,
                    concurrency: int | None = None, remote_concurrency: int | None = None, local_concurrency: int | None = None,
                    provider: str | None = None, narrative: bool = False, checkpoint: str | None = None,
                    run_id: str | None = None, resume: bool = False) -> tuple[dict[str, dict], dict | None]:
    """Run one batch through the graph. Returns (results, narrative result or None), like the asyncio engine."""
    check_tracing()
    if not (checkpoint or run_id or resume):
        keys = batch.select_keys(config, agents)
        gates, overall = batch.make_gates(concurrency, remote_concurrency, local_concurrency)
        graph = build(loan_data, config, gates, overall, provider, verbose, narrative)
        final = await graph.ainvoke({"keys": keys, "want_narrative": narrative, "results": {}})
        return _answer(final, keys, narrative)
    if not checkpoint:
        raise RunError("A run id or a resume needs a checkpoint file. Give the path of the checkpoint.")
    if not run_id:
        raise RunError("A checkpoint needs a run id. Give a run id.")
    folder = os.path.dirname(os.path.abspath(checkpoint))
    if not os.path.isdir(folder):
        raise RunError(f"The folder of the checkpoint does not exist: {folder}")
    exists = os.path.exists(checkpoint)
    if resume and not exists:
        raise RunError(f"The checkpoint file does not exist: {checkpoint}. Nothing to resume.")
    if not exists:
        os.close(os.open(checkpoint, os.O_CREAT | os.O_RDWR, 0o600))
    thread = {"configurable": {"thread_id": run_id}}
    gates, overall = batch.make_gates(concurrency, remote_concurrency, local_concurrency)
    async with AsyncSqliteSaver.from_conn_string(checkpoint) as saver:
        graph = build(loan_data, config, gates, overall, provider, verbose, narrative, saver)
        snapshot = await graph.aget_state(thread)
        saved = snapshot.values or {}
        known = bool(saved or snapshot.next)
        if not resume:
            if known:
                raise RunError(f"Run id {run_id} exists in this checkpoint. Use resume, or give a new run id.")
            keys = batch.select_keys(config, agents)
            first = {"loan_digest": digest(loan_data), "keys": keys, "want_narrative": narrative, "results": {}}
            return _answer(await graph.ainvoke(first, thread), keys, narrative)
        if not known:
            raise RunError(f"Run id {run_id} is not in this checkpoint. Nothing to resume.")
        if saved.get("loan_digest") != digest(loan_data):
            raise RunError(f"The loan data differs from the loan data of run id {run_id}. Resume with the same loan data.")
        keys = saved["keys"]
        if agents is not None and batch.select_keys(config, agents) != keys:
            raise RunError(f"The selection differs from the saved roles of run id {run_id}: {', '.join(keys)}.")
        if snapshot.next:       # a stopped run: finish the open domain calls, but do not call the auditor yet
            await graph.ainvoke(None, thread, interrupt_before=["auditor", "narrative"])
        final = await graph.ainvoke({"want_narrative": narrative}, thread)
        return _answer(final, keys, narrative)


def _answer(final: dict, keys: list[str], narrative: bool) -> tuple[dict[str, dict], dict | None]:
    results = {key: final["results"][key] for key in keys}
    results["auditor"] = final["auditor"]
    return results, (final["narrative"] if narrative else None)
