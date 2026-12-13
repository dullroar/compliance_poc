---
gist: "Read me when: you plan or run a live model check, choose a narrator model for a test or a demonstration, write a plan step that calls a model, or choose the agent of a plan step."
---

# Testing uses Claude models only

- 2026-12-11, owner decision: local models are out of testing from now on. Do not run a local Ollama model in a plan step, a live check, a parity run or a benchmark. The owner will say when local models come back.
- Live checks use Claude models only. A live check of the narrators uses the Anthropic API, inside the spending rules of [AGENTS.md](../AGENTS.md#anthropic-api-spending). Make no OpenAI API call.
- 2026-12-12, owner decision: the plans are model-neutral. A plan agent step names no agent; Claude (an Opus orchestrator and Sonnet workers) starts it. When Claude hits a usage limit, `plans/regaudit/tools/series.py` restarts the driver with Codex (its ChatGPT login, not the OpenAI API), and back again at the next limit. A step that runs a live check stays Claude: it is an operator step.
- 2026-12-13, owner decision: the Anthropic API has no funds, so the live check of plan `regaudit` (step `z08-live-check`) runs `gpt-6-luna` through the OpenAI API, inside the OpenAI spending rules of [AGENTS.md](../AGENTS.md#openai-api-spending) and its ledger. A later live check uses the API the owner names; with no word from the owner, ask. Local models stay out.
- Why: the last live check with a 3-billion-parameter local model showed nothing about the product. On a loan that fails, the model said that the loan complies, and code wrote 13 of 19 narratives (see `plans/archive/reg-driven-regimes/results.md`). The owner has usage credit on Claude.
- Keep the code. The Ollama and OpenAI backends, their settings and their offline tests (tests with a fake backend, no model call) stay in the repository and stay in the suite. This decision removes runs, not code.
- The older memories about local models ([local-model-sizing-and-selection.md](./local-model-sizing-and-selection.md), [ollama-service-and-context-limits.md](./ollama-service-and-context-limits.md), [tool-calling-and-harness-fallback.md](./tool-calling-and-harness-fallback.md), [thinking-tokens-and-benchmark-gotchas.md](./thinking-tokens-and-benchmark-gotchas.md)) stay as history. Do not act on them until local models come back.
