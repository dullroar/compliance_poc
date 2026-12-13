---
id: s03-business-days
status: done
depends_on: [s02-closing-disclosures]
touches:
  - specs/regimes/trid.md
  - specs/regimes/issues/trid.md
  - compliance_mcp/trid/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py trid && PYTHONPATH=tests python3 scripts/trace_spec.py trid --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T15:57:47Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The specification states the closed dates, the compliance result, the defaults and the definitions that the code uses

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-trid/goal.md` and `plans/archive/regaudit-trid/plan.md`.
- `plans/archive/regaudit/reference/audits/trid.md`: the findings TRID-F03, TRID-F04, TRID-F14, TRID-F17. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/trid.md`, part "Known issues review", and `specs/regimes/issues/trid.md`: the deferred issues "TRID revised Loan Estimates". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/trid.md` and `specs/regimes/issues/trid.md`.
- The pinned text in `compliance_mcp/trid/pack/sources/`. It is your only regulation text.

## Change

- TRID-CREDITOR-OPEN-DAYS names `creditor_closed_dates`. When it is not recorded and a pack holiday, or the weekday on which it is observed, is inside the three-day count, the deadline is computed both ways; a changed outcome gives TRID-LE-3DAY `unable_to_determine`.
- Add a section "Compliance result and classification" with the mapping of the code (TRID-F14), and name `review_date`. A refund date or a corrected-disclosure date after day 60 gives "Non-Compliant"; an absent `review_date` is a reported missing fact.
- One sentence each for the defaults of `reverse_mortgage` and `timeshare` and for the limit of 12 charges with unrecorded group facts. Add "The statement is not a printed form." to the waiver definition.
- Define `revision_documented` from comment 19(e)(3)(iv)-3, with the timing of (e)(4). Update the entries "TRID revised Loan Estimates" (the dates and a timing rule stay open) and "TRID-TOLERANCE excess inside the cure period".
- TRID-F17 items 2 and 3: a Loan Estimate dated before the application, or a recording fee with the category `zero_tolerance`, is conflicting evidence and gives `unable_to_determine`.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The specification states the outcome of the probes P1a, P1b, P5a, P5b and P5c.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py trid && PYTHONPATH=tests python3 scripts/trace_spec.py trid --stage spec`
Result: `ok trid: 10 requirements` and `ok trid: 10 requirements traced (stage spec)`. `python3 scripts/check_context.py` also passes.
Date: 2026-12-12

Notes:
- `compliance_mcp/trid/pack/manifest.yaml` needed no change: each cited source is already registered.
- `revision` stays at 4. Step `s02-closing-disclosures` raised it first.
- The specification states the outcomes of the probes P1a, P1b, P5a, P5b and P5c.

## Resume notes

(none)
