---
gist: "Read when: local models come back into testing and you choose or compare them, judge pipeline latency, or interpret the results in benchmarks/RESULTS.md."
---

# Local model sizing and selection

**Dormant since 2026-12-11.** Local models are out of testing until the owner says so (see [claude-only-testing.md](./claude-only-testing.md)). The tables, the method and the model choice are in `benchmarks/RESULTS.md`. This file keeps only what that file does not say and what cost time. All measurements are of 2026-09 and 2026-10, on a machine with a GPU of 8 GB, for the seven regimes of that time.

- **Fit decides speed.** About 6.1 GB of the 8 GB of GPU memory is usable by Ollama. A model that does not fit in full runs CPU-bound (13 to 20 tokens a second against 50 to 80). The context size decides the fit: set `OLLAMA_NUM_CTX` explicitly. A 3B model fits up to a 32k context. An 8B model does not fit at 8k.
- **Code decides, so every model gave the same classifications.** The models differ only in the narrative. Accuracy differences among the small models were inside the noise (one loan, two seeds). Speed and footprint decided the choice.
- **Small models state false things with confidence.** They called a Non-Compliant result compliant and invented evidence. The guards caught it and code wrote the text. Read whole reports, not scores or parse status: one model exported a report with `<think>` text and prompt text in it.
- **Cross-regime synthesis is weak in a 3B model.** Its auditor narrative reported no systemic issue and missed a conflict between two regimes. The answer was to make cross-regime checks deterministic (the auditor evaluator), not a larger model.
- **The code default for Ollama is still `gemma4:26b`** (`DEFAULT_MODELS` in `agents/backends.py`). It does not fit on that GPU and took about 17 minutes for one loan with seven regimes. With 18 regimes, no measurement exists.
- May be obsolete when local models come back: the model names, the Ollama version and the number of regimes have all changed since.
