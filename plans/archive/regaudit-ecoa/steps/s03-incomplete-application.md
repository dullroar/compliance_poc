---
id: s03-incomplete-application
status: done
depends_on: [s02-notice-not-due]
touches:
  - specs/regimes/ecoa.md
  - specs/regimes/issues/ecoa.md
  - compliance_mcp/ecoa/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py ecoa && PYTHONPATH=tests python3 scripts/trace_spec.py ecoa --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T20:46:01Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Each notice on an incomplete application is tested as a whole, and the reading of a closed application has its basis

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-ecoa/goal.md` and `plans/archive/regaudit-ecoa/plan.md`.
- `plans/archive/regaudit/reference/audits/ecoa.md`: the findings ECOA-F03, ECOA-F04, ECOA-F16. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/ecoa.md` and `specs/regimes/issues/ecoa.md`.
- The pinned text in `compliance_mcp/ecoa/pack/sources/`. It is your only regulation text.

## Change

- For `closed_incomplete`, timing and content are `satisfied` only when one notice is in time and has its content. A notice of incompleteness in time with each item of 1002.9(c)(2) gives `satisfied`, and a later notice is not tested.
- Add the fact `incompleteness_notice.applicant_responded`. Recorded true - the notice of incompleteness is not sufficient and an action notice is due (third sentence of 1002.9(c)(2)). Not recorded gives `unable_to_determine` only where it changes the outcome (ECOA-F04).
- In ECOA-ADVERSE-ACTION, state the confirmed reading - a closed incomplete application is treated as adverse action (1002.2(c)(1)(i); 1002.9(a)(1)(ii) names "adverse action on an incomplete application"), and a conforming notice of incompleteness in time ends the duty to notify.
- Add the quote of comment 9(a)(1)-3 of Supplement I to ECOA-ADVERSE-ACTION, with a cite that starts "Supplement I to 12 CFR part 1002, comment". Say that counsel must confirm the reading. Remove the words "owner decision" from the requirement text.
- In `compliance_mcp/ecoa/pack/manifest.yaml`, give the Supplement I source an `excerpt` that holds the comments on section 1002.9 only (start "1. Use of the term adverse action.", end "Furnishing of Credit Information"). In the Scope, name it as a pinned source.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The specification states the outcome of each probe P20 and P23, and `check_regime_spec.py ecoa` finds the quote of comment 9(a)(1)-3.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py ecoa && PYTHONPATH=tests python3 scripts/trace_spec.py ecoa --stage spec`. Result: both parts exit 0 (`ok   ecoa: 9 requirements`; `ok   ecoa: 9 requirements traced (stage spec)`). Date: 2026-12-12. I ran the two parts as separate commands.

Note: `touches` does not include this step file. The Record is here as the step asks.

## Resume notes

(none)
