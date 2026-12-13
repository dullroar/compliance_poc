---
id: s03-open-duty
status: done
depends_on: [s02-open-end-timing]
touches:
  - specs/regimes/fcra.md
  - specs/regimes/issues/fcra.md
  - compliance_mcp/fcra/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py fcra && PYTHONPATH=tests python3 scripts/trace_spec.py fcra --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T02:01:00Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# A recorded failure is a violation only when the record shows that the duty exists

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-fcra/goal.md` and `plans/archive/regaudit-fcra/plan.md`.
- `plans/archive/regaudit/reference/audits/fcra.md`: the findings FCRA-F02. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/fcra.md` and `specs/regimes/issues/fcra.md`.
- The pinned text in `compliance_mcp/fcra/pack/sources/`. It is your only regulation text.

## Change

- In "Scope", a recorded failure gives `not_satisfied` only when the coverage rule of the duty is `applies`. When the coverage rule or its fact is `unable_to_determine`, the rule gives `unable_to_determine` and names the missing coverage fact.
- Change the outcome lines of each notice, disclosure and timing rule to agree. State that the result is then Potential Issue with the status Unable To Determine (suite convention S-1).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The specification states the outcome and the result for the probes Q1, Q2 and P3.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py fcra && PYTHONPATH=tests python3 scripts/trace_spec.py fcra --stage spec`
Result: `ok fcra: 22 requirements` and `ok fcra: 22 requirements traced (stage spec)` (run as two commands). Date: 2026-12-12.
Changed: Scope, FCRA-RBP-NOTICE-TIMING, FCRA-CSD-TIMING and FCRA-ADVERSE-NOTICE outcome lines in `specs/regimes/fcra.md`; issue entry "A recorded failure while the duty is open" in `specs/regimes/issues/fcra.md`. The manifest needed no change.

## Resume notes

(none)
