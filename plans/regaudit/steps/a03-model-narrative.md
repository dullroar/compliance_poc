---
id: a03-model-narrative
status: pending
depends_on: [a02-contract-marker]
touches:
  - compliance_common/*
  - agents/*
  - orchestrator/*
  - tests/*
  - benchmarks/*
  - builders/narrative_contract.md
  - builders/prompts.py
  - agents.yaml
  - README.md
  - prompts/*
  - agent_prompts.py
lane: none
gate: python3 plans/regaudit/tools/plan_tool.py suite
requirements: [R3]
agent: claude
fallback: claude
tier: standard
claimed_by: ""
claimed_at: ""
evidence: ""
---

# A model writes one thing for a regime: the examiner narrative

Write for an agent with no chat history.

## Read first

- `plans/regaudit/goal.md`, `plan.md` and `spec.md`.
- `plans/regaudit/reference/formats.md`, part F5.
- `plans/regaudit/reference/why-so-long.md`: the measurement that led to this step.
- `agents/runner.py` (the template modes, the narrative guard, the retry, the fallback), `compliance_common/narrative_schema.py`, `compliance_common/narrative.py`, `compliance_common/assemble.py`, `builders/narrative_contract.md` and `builders/prompts.py` (`output_block`).

## Change

- The output of a regime narrator has one text that the model writes: `examiner_narrative`, at most 80 words, two to four sentences. Change the schema, the Output Contract (`builders/narrative_contract.md` and `output_block`), the guard and the retry message.
- Code writes `reasoning` and `data_gaps_followups` from the decision record, in each run, as the code-written narrative does today. The code-written `examiner_narrative` (the fallback, and a regime that code answers) also has at most 80 words.
- Retire the option `templates: model`. No model writes an examiner paragraph or a finding line again in other words. The runner accepts the key `templates` with each old value, logs one warning for `model`, and uses code. Remove the draft path (`DRAFTS_KEY`, `examiner.drafts`, the paragraph check of a model text) and its tests. Keep a test that proves that `templates: model` makes no other request and no other text.
- `agents.yaml`: correct the comment of `templates`. `README.md`: correct each sentence that says that a model writes the examiner paragraphs.
- The narrative role keeps its summary of at most 150 words. Do not change it here.
- The standard blocks of the prompts change with `output_block`. Run `python3 -m builders.build prompts` so that each prompt has the new block, and repair the tests that hold a prompt version or a prompt hash.

## Do not change

- The rule that code decides. A model text never changes a result, a citation or a quote.
- The grounding checks of the narrative guard. They stay as strict as they are.
- A file outside `touches`. The gate command. A file in `plans/regaudit/acceptance/`, `reference/` or `tools/`.

## Done when

- A run with a backend that answers with no text gives a result in which code wrote each text.
- No request of a regime narrator asks for a paragraph or a finding line.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

- Work is written: schema, guard, runner, contract, prompts rebuilt, tests, benchmarks, README, agents.yaml.
- Targeted tests pass (agent_runner, response_runtime, live_parity_common, floor_bar and others).
- Remaining: the full gate `python3 plans/regaudit/tools/plan_tool.py suite` was still running when this note was written. Run it again and repair any failure (likely a test that holds a prompt version or hash).
- Next verification: `python3 plans/regaudit/tools/plan_tool.py suite`
