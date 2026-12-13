---
id: s04-channels
status: done
depends_on: [s03-coverage-exceptions]
touches:
  - specs/regimes/vmi.md
  - specs/regimes/issues/vmi.md
  - compliance_mcp/vmi/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py vmi && PYTHONPATH=tests python3 scripts/trace_spec.py vmi --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T21:20:35Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Mail, online and video applications and an unrecorded channel get the outcome that the interpretation gives

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-vmi/goal.md` and `plans/archive/regaudit-vmi/plan.md`.
- `plans/archive/regaudit/reference/audits/vmi.md`: the findings VMI-F03, VMI-F11. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/vmi.md` and `specs/regimes/issues/vmi.md`.
- The pinned text in `compliance_mcp/vmi/pack/sources/`. It is your only regulation text.

## Change

- VMI-REQUEST-*: a blank item is `satisfied` when the channel is mail, or online without video, and the item was requested on the form. Quote 13(b)-3.ii and 13(b)-4.ii.
- VMI-OBSERVATION-*: a video application counts as face to face (quote 13(b)-4.i). Add the channel value `online_video`.
- VMI-OBSERVATION-*: a recorded channel that is not face to face gives `review_required`; an unrecorded channel gives `unable_to_determine` with the missing fact `application_channel`.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py vmi && PYTHONPATH=tests python3 scripts/trace_spec.py vmi --stage spec`
Result: both commands passed ("ok vmi: 15 requirements", "ok vmi: 15 requirements traced (stage spec)"), run as two commands. Date: 2026-12-12.
Changed: `specs/regimes/vmi.md` (VMI-REQUEST-*, VMI-OBSERVATION-*), `specs/regimes/issues/vmi.md`. `manifest.yaml` needs no change: the Supplement I source is already pinned. `revision` stays 5: an earlier step raised it.

## Resume notes

(none)
