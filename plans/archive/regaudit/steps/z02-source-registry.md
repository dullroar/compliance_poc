---
id: z02-source-registry
status: done
depends_on: [z01-join]
touches:
  - builders/sources.yaml
  - builders/sources.lock.yaml
  - tests/test_builder_contract.py
  - tests/test_builders.py
lane: none
gate: PYTHONPATH=tests python3 -m unittest tests.test_builder_contract tests.test_builders && python3 scripts/check_regime_spec.py --all --current
requirements: [R7]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T08:27:16Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The source registry of the builders names each pinned source

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit/goal.md`, `plan.md` and `spec.md`.
- `plans/archive/regaudit/records/fetched-sources.yaml`: the sources that this plan pinned.
- `builders/sources.yaml`, `builders/sourcing.py`, and the registry tests in `tests/test_builder_contract.py`.

## Change

- Add each fetched source that a pack manifest names to the entry of its regime in `builders/sources.yaml`, with the kind that `builders/sourcing.py` knows and the snapshot path of the pack. Do not add a waived source.
- Write the lock entry of each new source from the pinned file, with the functions of `builders/sourcing.py`. Make no network call: the test of the registry shows how to read a pinned file in place of a fetch.
- The registry test compares the sources of a regime with a list in the archived plan `reg-driven-regimes`. Change the test so that it compares with the pack manifest of the regime, which is the fact that matters.
- YBS-F11: correct `agent_track` of the entry `ybs` as the finding says, if the regime plan of `ybs` changed the title.

## Do not change

- A pack manifest and a pinned file.
- A file outside `touches`. The gate command. A file in `plans/archive/regaudit/acceptance/`, `reference/` or `tools/`.

## Done when

- Each regulatory source of each pack manifest is in the registry.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `PYTHONPATH=tests python3 -m unittest tests.test_builder_contract tests.test_builders && python3 scripts/check_regime_spec.py --all --current`
Result: 38 tests ok; 19 regime specifications ok. Date: 2026-12-13.
Change: 75 sources added to 18 regimes in `builders/sources.yaml`, with 75 lock entries made from the pinned files. No source was waived. The registry test now compares with the pack manifests. The `ybs` entry now says "Classification" in `agent_name` and `agent_track`.

## Resume notes

- The header line of `prompts/ybs.md` still says "Eligibility" in Name and Track. `prompts/` is outside `touches` of this step. Build the prompt again (`python3 -m builders.build body --domain ybs --file <body file>`) in the step that owns the prompts, so that the header follows the registry.
