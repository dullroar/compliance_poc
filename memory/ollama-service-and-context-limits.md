---
gist: "Read when: local models come back into testing and Ollama output is truncated or plausible-but-wrong, a long run is interrupted, or the Ollama service settings need changing."
---

# Ollama service and context limits

**Dormant since 2026-12-11.** Local models are out of testing until the owner says so (see [claude-only-testing.md](./claude-only-testing.md)).

- 2026-10-08 — Ollama silently truncates input beyond its context window. The builder agents send ~25-100 KB prompts; set `OLLAMA_NUM_CTX` (honored in `agents/backends.py`) or use a remote model, otherwise a truncated prompt produces plausible-looking but wrong builder output.
- 2026-10-09 — If the machine sleeps mid-run, WSL's clock jumps but process timeouts use monotonic time, so an in-flight Ollama call just resumes and finishes after wake (observed: 2 h wall gap, one call completed). Keep the machine awake for long runs anyway.
- 2026-10-09 — Ollama runs as a systemd service inside WSL, not on Windows. A drop-in override sets a default context of 65 536 tokens: that is why a model with no explicit context loads with a big one. Changing the service needs sudo, which the agent does not have; ask the user to apply it. Restarting it kills any benchmark or batch in flight.
- 2026-10-12 — The override also sets `OLLAMA_FLASH_ATTENTION=1`, `OLLAMA_KV_CACHE_TYPE=q8_0`, `OLLAMA_NUM_PARALLEL=1` and `OLLAMA_MAX_LOADED_MODELS=1` (README.md, the part on local models). They were held constant in the benchmarks, not A/B-tested: do not infer their effect on speed.
