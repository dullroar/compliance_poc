---
gist: "Read when: Anthropic domain-agent calls produce JSON parse errors, or an agent's output schema gains fields."
---

# Anthropic output truncation

- 2026-06-10 — With `MAX_TOKENS = 4096`, Anthropic domain-agent calls truncated mid-response on the full structured JSON output, producing JSON parse errors rather than a clean failure. Raised to 8192 (commit 760902e). The failure mode looks like a parsing bug, not a token-limit bug.
- 2026-11-07 — The same failure came back for the narrative report. Claude's tokenizer gives about 1.7 times the tokens of OpenAI's for the same text, and the report needs about 9 000 of them. The Anthropic calls now use their own limit, `ANTHROPIC_MAX_TOKENS = 16384` in `agents/backends.py`; `MAX_TOKENS = 8192` stays for the other providers.
- If parse errors reappear after an output schema gains fields, check these two limits before assuming a prompt or provider problem. Plan `regaudit` (2026-12) makes the model output much smaller (one narrative of at most 80 words for a regime), so the limit is then far from the output.
