# Memory index

<!-- IMMUTABLE HEADER: do not edit the text above the BEGIN marker. -->

This folder holds memories for agents. Humans read `docs/` instead.

- One memory is one file. Many agents can write at the same time without a lock.
- Each file starts with a `gist` in front matter. Use `Read me when:` for new files. Existing `Read when:` lines also work.
- Edit the existing file for a topic. Do not add a second file for the same topic.
- **Do not put PII, secrets, keys, tokens, passwords, personal paths or private host names in a memory**, because Git tracks memory files and they can become public.
- Write in Simplified Technical English (ASD-STE100).
- This file is generated. Run `python3 scripts/build_indexes.py` after any change. Do not edit the list below by hand.

Open only the files whose routing lines match your task.

<!-- BEGIN GENERATED INDEX -->

* [anthropic-max-tokens-truncation.md](./anthropic-max-tokens-truncation.md)
  Read when: Anthropic domain-agent calls produce JSON parse errors, or an agent's output schema gains fields.
* [claude-only-testing.md](./claude-only-testing.md)
  Read me when: you plan or run a live model check, choose a narrator model or an API for a test or a demonstration, write a plan step that calls a model, or choose the agent of a plan step.
* [local-model-sizing-and-selection.md](./local-model-sizing-and-selection.md)
  Read when: local models come back into testing and you choose or compare them, judge pipeline latency, or interpret the results in benchmarks/RESULTS.md.
* [model-floor.md](./model-floor.md)
  Read when: deciding which Claude model or setting a role needs, or before changing agents.yaml models or templates. The numbers are of 2026-11-07 and are out of date.
* [narrate-only-and-grounding-guards.md](./narrate-only-and-grounding-guards.md)
  Read when: a narrative contradicts the decision record, evidence appears fabricated, or the grounding and fact-check guards are changed.
* [narrative-and-request-size.md](./narrative-and-request-size.md)
  Read me when: a narrative, a report or a model request is too long, a request guard rejects a request for its size, or you want to raise a byte bound (cause, forms F1 to F7, live sizes).
* [ollama-service-and-context-limits.md](./ollama-service-and-context-limits.md)
  Read when: local models come back into testing and Ollama output is truncated or plausible-but-wrong, a long run is interrupted, or the Ollama service settings need changing.
* [owner-standing-decisions.md](./owner-standing-decisions.md)
  Read me when: a plan, a step or an open question needs a decision of the owner and the owner is not at hand, or you must choose between a wider product and a clearer specification.
* [plan-run-lessons.md](./plan-run-lessons.md)
  Read me when: you write, launch, watch or repair a plan that ralph-looper runs in this repository, or a gate fails for a reason that is not the work of the step.
* [regulation-audit-lessons.md](./regulation-audit-lessons.md)
  Read me when: you audit a regime against its regulation, review an audit report, act on an audit finding, or want to know which defects the checkers do not find.
* [regulation-source-access.md](./regulation-source-access.md)
  Read when: fetching or rebuilding from eCFR, FFIEC, FEMA, FCA, govinfo or Federal Register sources, pinning a new regulation text, or a source returns 403/404/406/429/503.
* [sdk-migration-quirks.md](./sdk-migration-quirks.md)
  Read when: upgrading or testing against the mcp 2.x or a2a-sdk 1.x libraries, or an A2A task fails with an enqueue-order error.
* [thinking-tokens-and-benchmark-gotchas.md](./thinking-tokens-and-benchmark-gotchas.md)
  Read when: benchmarking models, a model's latency is unexpectedly high, or JSON parsing sees inline think tags.
* [tool-calling-and-harness-fallback.md](./tool-calling-and-harness-fallback.md)
  Read when: a model skips or malforms its MCP tool call, a tool_calls entry shows by=harness, or choosing tool_mode for a small model.

<!-- END GENERATED INDEX -->
