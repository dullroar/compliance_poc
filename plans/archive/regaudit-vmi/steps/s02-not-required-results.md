---
id: s02-not-required-results
status: done
depends_on: [s01-issues]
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
claimed_at: "2026-12-12T21:18:31Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# An unrecorded community property fact is not a violation, and each result names what failed

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-vmi/goal.md` and `plans/archive/regaudit-vmi/plan.md`.
- `plans/archive/regaudit/reference/audits/vmi.md`: the findings VMI-F01, VMI-F05, VMI-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/vmi.md` and `specs/regimes/issues/vmi.md`.
- The pinned text in `compliance_mcp/vmi/pack/sources/`. It is your only regulation text.

## Change

- Raise `revision` to 5.
- VMI-PROHIBITED: `not_satisfied` only when the case records `community_property` as false; `unable_to_determine` with the missing fact `community_property` when it is not recorded.
- In section "Scope", name the classifications. A failed VMI-PROHIBITED or VMI-INQUIRY-LIMIT gives "Prohibited Information Request". Another failed regulatory rule keeps "VMI Collection Deficiency". The result of both is Non-Compliant, except where suite convention S-1 applies.
- A record where only VMI-USE or VMI-FIREWALL fails gives "Policy Exception", status Determined, result Potential Issue (suite convention S-3). When VMI-COVERAGE is `unable_to_determine`, the classification and the status of suite convention S-1 have priority.
- State that a permitted collection with no other tested duty gives the result "Not Applicable", not "Compliant" (VMI-F15).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- VMI-PROHIBITED states the outcome for `community_property` true, false and not recorded (probes P1, P1b and P1c).
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py vmi && PYTHONPATH=tests python3 scripts/trace_spec.py vmi --stage spec`. Result: both parts passed (12 requirements; traced at stage spec). Date: 2026-12-12.
The manifest needed no change in this step.

## Resume notes

(none)
