---
gist: "Read me when: you run the optional LangGraph engine for the batch, resume a stopped run from a checkpoint, or review what the engine saves and refuses."
---

# LangGraph engine

The batch has two engines. The default engine is `asyncio`. It needs no extra package. The optional engine is `langgraph`. It gives the same batch results. It adds one ability: a run with a checkpoint can stop and continue. The reason for the choice is in [the design premise](./design/optional-graph-engine.md).

## Install

Install the optional packages in the same environment as the base packages:

```bash
python3 -m pip install -r requirements.txt -r requirements-langgraph.txt
```

`requirements-langgraph.txt` names two packages and a lock file of exact versions. Do not add them to `requirements.txt`. Without them, `--engine langgraph` prints one line and exits with 1.

## Run

Add `--engine langgraph` to the `batch` command. All other options work as before.

```bash
# The same batch through LangGraph, with no checkpoint
python -m orchestrator.cli batch sample_loan.json --engine langgraph

# A run that saves its state
python -m orchestrator.cli batch sample_loan.json --engine langgraph --checkpoint runs.sqlite --run-id R1
```

`--checkpoint` is the path of a SQLite file. `--run-id` is the name of the run in that file. Give both or neither. Without them, the engine saves nothing.

The engine refuses to start a run when:

- the run id already exists in the checkpoint (use `--resume`, or give a new run id);
- the folder of the checkpoint does not exist;
- a tracing variable is on (see Tracing).

## Regimes and code-written results

Both engines take the roles from `agents.yaml`. A batch with no `--agents` option runs all 18 domain agents, then the auditor. With `--narrative-out`, the narrative role runs last. The graph has one `domain` node for all domain agents, so a new regime needs no new node.

An agent can answer with no model call. This occurs when its evaluator finds that the regime does not apply and no fact is missing. Code writes the narrative, and the result has the narrative source `deterministic_not_applicable`. This works in both tool modes. In `tool_mode: model`, code runs the evaluator before the first model request. The option `skip_model_when_not_applicable` is on by default.

A code-written result is a good result. The auditor and the narrative role get it as a normal result. Both engines print one line that names these roles:

```text
  3 roles answered by code, the regime does not apply: atr, respa, mla
```

## Resume

Run the same command again with `--resume`. Use the same loan file.

```bash
python -m orchestrator.cli batch sample_loan.json --engine langgraph --checkpoint runs.sqlite --run-id R1 --resume
```

A resume calls again each domain agent that has no good saved result. A result is not good when it has no parsed output and no text. A resume does not call again an agent with a good saved result. It does not call the auditor again when the saved auditor result is good and its input is the same. The narrative role follows the same rule.

A resume refuses when:

- the checkpoint file does not exist;
- the run id is not in the checkpoint;
- the loan file differs from the loan file of the saved run;
- `--agents` names a different set of roles from the saved run.

## What the checkpoint holds

The checkpoint holds the results of the agents, the list of roles, and a SHA-256 digest of the loan file. It does not hold the loan file. The loan file is private data.

A resume needs the same loan file, because the engine compares the digest. The checkpoint file holds agent results, so treat it as private data too. The engine creates it with mode `0600`. The `.gitignore` file lists the SQLite file names, so Git does not track them.

## Tracing

The engine does not run when one of these variables is on: `LANGSMITH_TRACING`, `LANGSMITH_TRACING_V2`, `LANGCHAIN_TRACING_V2` or `LANGCHAIN_TRACING`. LangSmith tracing sends the input and output of each graph node to a hosted service. That input holds loan data. Unset the variable and run again.

## The graph

This diagram is the exact output of `python3 -m orchestrator.cli graph`. A test compares it with the code. Do not edit it by hand.

```mermaid
---
config:
  flowchart:
    curve: linear
---
graph TD;
	__start__([<p>__start__</p>]):::first
	domain(domain)
	auditor(auditor)
	narrative(narrative)
	__end__([<p>__end__</p>]):::last
	__start__ -.-> auditor;
	__start__ -.-> domain;
	auditor -.-> __end__;
	auditor -.-> narrative;
	domain --> auditor;
	narrative --> __end__;
	classDef default fill:#f2f0ff,line-height:1.2
	classDef first fill-opacity:0
	classDef last fill:#bfb6fc
```

## Limits

- One process writes one run at a time.
- The work inside one agent does not use LangGraph. The tool call, the narrative checks, the retry and the fallback stay in `agents/runner.py`.
- The engine has no stop for human review.
