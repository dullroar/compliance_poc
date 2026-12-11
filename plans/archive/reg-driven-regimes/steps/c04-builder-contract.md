---
id: c04-builder-contract
status: done
depends_on: [c03-auditor-authority-code]
touches:
  - builders/*
  - tests/test_builder_contract.py
  - tests/test_builders.py
lane: none
gate: python3 -m unittest tests.test_builder_contract tests.test_builders
requirements: [R5]
claimed_by: claude sonnet
claimed_at: "2026-12-10T05:20:42Z"
evidence: gate passed 2026-12-10 (driver-verified)
---

# Make the builder agents work from the regime specifications

Write for an agent with no chat history.

## Read first

- `plans/reg-driven-regimes/spec.md`, requirement R5, and `docs/design/builders-propose-reviewable-output.md`.
- `builders/agent_builder.md`, `builders/mcp_builder.md`, `builders/build.py` (`_context`, `build_domain`, `rebuild_prompts`, `main`), `builders/sources.yaml`.
- `AGENTS.md`, "Anthropic API spending", and `python3 scripts/anthropic_cost_estimator.py --help`.
- `plans/reg-driven-regimes/reference/regimes.yaml`: the new regimes, with the agent name, the track and the authority of each.

## Change

- `builders/agent_builder.md`: the inputs name `regime_spec` (the requirements of `specs/regimes/<key>.md`: ID, basis, citations, outcomes) in place of `long_form_spec`. The agent that the prompt describes has two sources: the decision record and the authorities in the record. The prompt body cites a paragraph only if the regime specification has it. Raise the builder version.
- `builders/mcp_builder.md`: an evaluator emits only rule IDs of the regime specification. When a source changed and the specification does not cover the change, the builder returns a proposed entry for `specs/regimes/issues/<key>.md` and no rule. Raise the builder version.
- `builders/build.py`:
  - the build sends `rule_ids`, `extras_keys` and `regime_spec`, which the builder prompt names and the build does not send today;
  - `python3 -m builders.build body --domain K --file F` takes a prompt body from a file and puts it through the same steps as a model build (the checks of the body, the header, the standard blocks, the version) with no model call;
  - `python3 -m builders.build verify-prompts [--domain K ...]` fails when a prompt cites a paragraph that its regime specification lacks, holds a regulatory number, lacks a required section, or has standard blocks that `prompts` would change;
  - `run` with a provider API refuses to call the provider unless an estimate and a reservation were made as `AGENTS.md` says. Use `scripts/anthropic_cost_estimator.py`. Do not change that script or a ledger. A local Ollama model needs no reservation.
- `builders/sources.yaml` and `builders/sources.lock.yaml`: one entry for each new regime of `regimes.yaml`, with the sources that step `a03-sources` pinned (compute the lock values from the pinned files, with no fetch).
- `tests/test_builder_contract.py` (new): the build context has the three inputs; `body` builds a prompt from a file in a temporary folder and refuses a body with a number of a regulation; `verify-prompts` fails on a citation that the specification lacks and passes on a good prompt; `run` refuses a provider call with no reservation and makes no request; each new regime is in the source registry.

## Do not change

- A prompt in `prompts/` (step `c05-rebuild-prompts`). The spending scripts and ledgers.

## Done when

- The gate passes. `python3 -m builders.build verify-prompts` can still fail here: the prompts are built again in the next step.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- 2026-12-09. Gate `python3 -m unittest tests.test_builder_contract tests.test_builders`: 34 tests, OK.
- 2026-12-09. Also run: `plan_tool.py suite`, 917 tests, OK, 8 live tests skipped. `check_context.py`, OK. No model call and no fetch.
- `verify-prompts` still fails for `ecoa`, `hmda`, `trid` and `ybs`. Step `c05-rebuild-prompts` builds them again. A citation of a whole part (for example "12 CFR part 1002") passes only if the title or the Scope of the specification has it.
- Found, not changed: `run --apply` after a source change gives the manifest source a new ID, and the regime specification still names the old ID. The build does not run `check_regime_spec.py`. The owner can ask for that check, with a rollback.

## Resume notes

(none)
