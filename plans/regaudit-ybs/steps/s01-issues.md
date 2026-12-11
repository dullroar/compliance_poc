---
id: s01-issues
status: pending
depends_on: []
touches:
  - specs/regimes/ybs.md
  - specs/regimes/issues/ybs.md
  - compliance_mcp/ybs/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py ybs && PYTHONPATH=tests python3 scripts/trace_spec.py ybs --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Record the FCA guidance differences and the open questions in the issue file

Write for an agent with no chat history.

## Read first

- `plans/regaudit-ybs/goal.md` and `plans/regaudit-ybs/plan.md`.
- `plans/regaudit/reference/audits/ybs.md`: the findings YBS-F01, YBS-F02, YBS-F03, YBS-F04, YBS-F05, YBS-F06, YBS-F07, YBS-F10. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/ybs.md` and `specs/regimes/issues/ybs.md`.
- The pinned text in `compliance_mcp/ybs/pack/sources/`. It is your only regulation text.

## Change

- Add one issue entry with the status `deferred` for each of YBS-F01 to YBS-F05. Give the quote of the FCA guidance, its URL, date and sha256 as the report gives them, the probe results, and the fixtures that would change.
- Each of these entries says that the fix rests on FCA guidance that is not pinned and reverses the owner decision of 2026-12-10. Keep the decisions in "YBS definitions of young, beginning and small" and "YBS entity producer status"; refer to the new entries.
- Add entries for the owner questions of YBS-F07 ("Compliant") and YBS-F10 ("Not Eligible"). Update "YBS-PERSON-*-PRODUCER meaning of producer" with the class 2 answer and the reading of 12 CFR 613.3000 for counsel, and the difference from the facts of `elig`.
- Record the class 2 answers of "YBS entity mixed outcomes" (status `open`) and "YBS covered credit and territory" (the owner decides on a check in `auditor`). Set "YBS entity kind not recorded" and "YBS different results for requested subjects" to `open`.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- The thresholds, the entity rule and the measurement date. The owner decides them (owner questions of the plan).
- A file outside `touches`. The gate command.

## Done when

- The issue file has an entry for each of YBS-F01 to YBS-F05 with the status `deferred` and the evidence of the report.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
