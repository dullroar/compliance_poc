---
id: z03-spec-revision
status: done
depends_on: [z02-source-registry]
touches:
  - specs/regimes/README.md
  - specs/regimes/issues/auditor.md
  - specs/regimes/issues/README.md
  - docs/regimes.md
  - specs/README.md
lane: none
gate: python3 scripts/check_regime_spec.py --all --current && python3 scripts/check_context.py
requirements: [R9]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T08:28:40Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The specification index is current, and the suite conventions are written down

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit/goal.md`, `plan.md` and `spec.md`.
- `plans/archive/regaudit/reference/owner-decisions.md`: the suite conventions S-1 to S-4 and the decisions of the owner.
- `specs/regimes/README.md` and each `specs/regimes/issues/<key>.md`.

## Change

- `specs/regimes/README.md`: correct the title, the revision and the count of open and deferred issues of each regime. Count them from the files.
- `docs/regimes.md`: add a part "Suite conventions" with S-1 (a recorded failure with coverage not determined), S-2 (a duty whose time limit has not passed), S-3 (only institution policy rules failed) and S-4 (the type of a pack value file), each in three sentences, with the regimes that apply it. Correct the command line of `scripts/trace_spec.py`: it needs `PYTHONPATH=tests`.
- `specs/regimes/issues/auditor.md`: confirm that it has one entry for each cross-regime comparison that plan `regaudit-auditor` did not build (question 14 of that plan; `plans/archive/regaudit/reference/owner-decisions.md`, item 29), with the reason. Add an entry that is missing. Do not add a rule here.
- The rule of direction: this step writes down what the regime plans decided. It does not change a requirement. If a specification and its evaluator differ, that is a defect for the orchestrator, not a thing to write over.

## Do not change

- A regime specification `specs/regimes/<key>.md`.
- A file outside `touches`. The gate command. A file in `plans/archive/regaudit/acceptance/`, `reference/` or `tools/`.

## Done when

- The counts in the index are equal to the counts in the issue files.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py --all --current && python3 scripts/check_context.py`
Result: exit 0 on 2026-12-13.
Notes: the index now has the revision, the open count (173) and the deferred count (150) of each regime. `docs/regimes.md` has the part "Suite conventions" and the `PYTHONPATH=tests` fix. The auditor issue file already had the six comparisons with reasons (question 14), so it is unchanged. `specs/README.md` does not exist, so it is unchanged.

## Resume notes

(none)
