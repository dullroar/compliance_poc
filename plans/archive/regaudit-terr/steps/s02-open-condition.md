---
id: s02-open-condition
status: done
depends_on: [s01-issues]
touches:
  - specs/regimes/terr.md
  - specs/regimes/issues/terr.md
  - compliance_mcp/terr/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py terr && PYTHONPATH=tests python3 scripts/trace_spec.py terr --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T21:35:41Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# A "not given" record before the loan is made is an open condition

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-terr/goal.md` and `plans/archive/regaudit-terr/plan.md`.
- `plans/archive/regaudit/reference/audits/terr.md`: the findings TERR-F01. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/terr.md` and `specs/regimes/issues/terr.md`.
- The pinned text in `compliance_mcp/terr/pack/sources/`. It is your only regulation text.

## Change

- Raise `revision` to 4.
- In the Terms and in the outcome lines of the three notice and concurrence rules, state that "not given" is `not_satisfied` only when the loan is made (the date of the loan is recorded and is not after the date of the review). In each other case the outcome is `unable_to_determine`.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- Each of the three rules states the outcome for the four cases of the finding (the probes P1, P1b, P1d, P1e).
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py terr && PYTHONPATH=tests python3 scripts/trace_spec.py terr --stage spec`. Result: `ok terr: 9 requirements` and `ok terr: 9 requirements traced (stage spec)`. Date: 2026-12-12. The manifest has no `revision` field, so it is unchanged.

## Resume notes

(none)
