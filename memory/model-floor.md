---
gist: "Read when: deciding which Claude model or setting a role needs, or before changing agents.yaml models or templates, or when the model floor report may be out of date."
---

# Model floor (Anthropic)

- 2026-11-07 — Measured on the synthetic workload of that date: ten roles (eight domain roles, the auditor, the narrative role). The full numbers and caveats are in `plans/archive/tune-ais/floor.md`. Code alone (no model request) cleared the quality bar for all ten roles. With the model kept only for the narrative (`templates: code`), Haiku 5.5 cleared it for 7 roles and not for vmi (retries on gap cases), the auditor (one fallback) or the narrative role (invented numbers in 3 of 18 summaries). Do not read this as "turn the model off": no `agents.yaml` setting does it.
- **Out of date since 2026-12-11 for the numbers.** The registry now has 18 regimes plus the auditor and the narrative role. Plan `regaudit` retired `templates: model` (the option is accepted and has no effect, and the runner logs one warning). The model writes one short narrative of at most 80 words for a regime, and no model request is larger than 60 000 bytes. The numbers above are of the old form (`templates: code` with a model that rephrased paragraphs). Measure again, with a Claude narrator, before you choose a model from this file; step `z08-live-check` of the plan does one run. `benchmarks/floor_sweep.py` still lists the old roles.
- **Facts about the API that still hold and cost time.** Sonnet 5.5, Opus 5.5 and Fable 5.1 return a 400 on a forced `tool_choice`: the code sends `auto` plus an instruction that names the tool for them. The reservation for a full Haiku registry run is far above the spend (about USD 2 reserved for about USD 0.05 spent on ten roles), because the reservation covers the bound of each request and each retry.
- Re-run offline with `python3 -m benchmarks.floor_sweep --dry-run`.
