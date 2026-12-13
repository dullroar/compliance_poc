---
id: z06-documents
status: done
depends_on: [z05-release-versions]
touches:
  - README.md
  - docs/*
  - memory/*
  - specs/README.md
lane: none
gate: python3 plans/archive/regaudit/tools/plan_tool.py check-counts && test -s docs/audit-2026-12.md && test -s docs/design/point-to-the-regulation.md && grep -q 'point to the regulation' docs/regimes.md && python3 scripts/build_indexes.py --check && python3 scripts/check_context.py
requirements: [R11]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T08:40:09Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The documents say what the audit found, what changed and what is open

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit/goal.md`, `plan.md` and `spec.md`.
- `plans/archive/regaudit/reference/formats.md`, `why-so-long.md`, `owner-decisions.md` and `regime-decisions.md`.
- `plans/archive/regaudit/records/measure-opening.json`, and run `python3 plans/archive/regaudit/tools/measure.py report --no-requests` for the numbers of today.
- `docs/README.md`, `docs/regimes.md`, `docs/suite.md`, `docs/kickoff.md`, `docs/design/README.md`.

## Change

- `docs/audit-2026-12.md` (new, with a `gist`): for an examiner. What was audited and how (nineteen audits against the pinned text, by a model, read-only, with probes; not a legal review). One table: regime, findings by severity, what the regime plan changed, what counsel must confirm. Take the counts from `plans/archive/regaudit/reference/regimes/*.yaml`. Add a part "Decisions that counsel must confirm": for each regime, each answer of `regime-decisions.md` that has a basis, in one line with its sources, and say plainly that the plan author decided them for the owner and that no lawyer reviewed them. Link each audit record in `plans/archive/regaudit/reference/audits/` (the plan folder moves there after the run; write the links for that place and say so under "Record" if the link check needs the present place).
- `docs/design/point-to-the-regulation.md` (new, one premise): a result points to the regulation and does not explain it; code writes the finding lines and the sheet; a model writes one short narrative; why (the measurement of `why-so-long.md`, in five sentences). Add it to `docs/design/README.md`.
- `docs/regimes.md`: add a part "The forms of a result" with the rules and the limits of F1 to F6, so that the document stands when the plan folder is archived. Correct `docs/suite.md` (titles, counts, the loan origination IDs that `shared-work.md` names) and `docs/kickoff.md` where a sentence is no longer true.
- `README.md`: the report example, the sentences on the examiner paragraphs and the sheet, the receipt presumption (TRID-F01), the page limits, Claude-only testing. Add each new document to `docs/README.md` by hand.
- Counts (owner, 2026-12-12: "the README and other docs get updated - number of regimes, if they have changed, etc."): read each count in `README.md`, `docs/` and `specs/README.md` that describes the suite (domain regimes, agents, requirements, rules, tests, pinned sources, tools) and correct it from the repository as it is now. A line about an earlier measurement keeps its number and gives its year, for example the local model comparison in `README.md` that ran eight domain agents. `plan_tool.py check-counts` checks the counts of domain regimes; check the other counts by hand.
- `README.md` and `docs/`: the plans are model-neutral (owner, 2026-12-12): a plan agent step names no agent; Claude starts it, and `plans/archive/regaudit/tools/series.py` hands the plan to Codex on a usage limit. Live checks still use Claude only. Say so where the documents describe Claude-only testing.
- `memory/`: correct `narrate-only-and-grounding-guards.md`, `model-floor.md` and `narrative-and-request-size.md` where they describe the old forms or `templates: model`, and `regulation-audit-lessons.md` where it names a place that moved. Add to `plan-run-lessons.md` what cost time in this plan, if a thing did. Run `python3 scripts/build_indexes.py`.

## Do not change

- A specification, code and tests.
- A file outside `touches`. The gate command. A file in `plans/archive/regaudit/acceptance/`, `reference/` or `tools/`.

## Done when

- A reader of `docs/audit-2026-12.md` knows, for each regime, what the audit found and what is still open.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 plans/archive/regaudit/tools/plan_tool.py check-counts && test -s docs/audit-2026-12.md && test -s docs/design/point-to-the-regulation.md && grep -q 'point to the regulation' docs/regimes.md && python3 scripts/build_indexes.py --check && python3 scripts/check_context.py`
Result: exit 0, every check ok (2026-12-13).

## Resume notes

- `specs/README.md` does not exist, so no count there changed. The index `specs/regimes/README.md` is outside `touches`; its counts were not checked.
- The links of `docs/audit-2026-12.md` point to `plans/archive/regaudit/reference/audits/`. After the plan folder moves, change them to `plans/archive/regaudit/`.
- The tables of `docs/kickoff.md` still list the questions of 2026-12-10. Only the counts in the headings changed.
