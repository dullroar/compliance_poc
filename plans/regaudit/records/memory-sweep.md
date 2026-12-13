---
gist: "Read me when: you want to know what the memory sweep of plan regaudit changed in each memory file."
---

# Memory sweep of plan regaudit

Swept: 2026-12-13

- `anthropic-max-tokens-truncation.md`: kept. The two limits and the note on the smaller output still hold.
- `claude-only-testing.md`: corrected. The live check uses the API that the owner names (OpenAI `gpt-6-luna` on 2026-12-13); the old "Make no OpenAI API call" line is marked as history; the title and gist follow.
- `local-model-sizing-and-selection.md`: kept. It is marked dormant already.
- `model-floor.md`: corrected. The live check of z08 did not use a Claude model, so it gives no Claude floor; the gist says that the numbers are old.
- `narrate-only-and-grounding-guards.md`: kept. The 2026-12-13 line already marks the retired parts.
- `narrative-and-request-size.md`: corrected. F7 has its place in the plan reference; the live request sizes of z08 are added; the gist follows.
- `ollama-service-and-context-limits.md`: kept. It is marked dormant already.
- `owner-standing-decisions.md`: kept. No owner decision is changed. The later dated lines name the ones that they replace.
- `plan-run-lessons.md`: corrected. The suite takes about 75 seconds; the plans are model-neutral, so a plan agent step names no agent.
- `regulation-audit-lessons.md`: kept. Counts and paths still hold.
- `regulation-source-access.md`: kept. No change.
- `sdk-migration-quirks.md`: kept. No change.
- `thinking-tokens-and-benchmark-gotchas.md`: corrected. A dormant notice is added, because local models are out of testing.
- `tool-calling-and-harness-fallback.md`: corrected. A dormant notice is added for the small-model notes; the harness fallback stays in use.
