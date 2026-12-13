---
id: s05-dates-and-scope
status: done
depends_on: [s04-transaction-terms]
touches:
  - specs/regimes/cev.md
  - specs/regimes/issues/cev.md
  - compliance_mcp/cev/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py cev && PYTHONPATH=tests python3 scripts/trace_spec.py cev --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T23:49:43Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The thresholds apply from 1995-01-04, and the scope names what the review leaves out

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-cev/goal.md` and `plans/archive/regaudit-cev/plan.md`.
- `plans/archive/regaudit/reference/audits/cev.md`: the findings CEV-F08, CEV-F14. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/cev.md` and `specs/regimes/issues/cev.md`.
- The pinned text in `compliance_mcp/cev/pack/sources/`. It is your only regulation text.

## Change

- "Terms": the dollar thresholds apply from 1995-01-04. Cite the pinned 60 FR 2683 with its sentence "are effective January 4, 1995", and 59 FR 46725, which set $250,000 and $1,000,000. Remove the date 2010-06-24 (CEV-F14 item 9).
- For a transaction date before 1995-01-04 the evaluator compares no value: a rule that needs one is `unable_to_determine`, and `transaction_date` is a missing fact. The reason: the earlier rule (57 FR 54683) had a level of $100,000 and is not pinned.
- "Out of scope": from 1995-01-04 to 2007-01-31 the former 614.4265(c) required USPAP for business loan evaluations above $250,000 (removed by 71 FR 65383, effective 2007-02-01). The evaluator checks no USPAP duty. Before 2007-02-01 the present 614.4265(c) was (d).
- CEV-APPRAISER-CERTIFIED: "When an appraisal is required and the transaction value is more than $1,000,000" (CEV-F08 item 1). Scope: a subsequent transaction is reviewed only for the need of an appraisal (CEV-F14 item 10).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The specification names no start date other than 1995-01-04, and states the outcome for the transaction dates 1995-01-03 and 1995-01-04.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)

Gate record (2026-12-12): `python3 scripts/check_regime_spec.py cev` gave "ok cev: 24 requirements". `python3 scripts/trace_spec.py cev --stage spec` gave "ok cev: 24 requirements traced (stage spec)". The second command ran without the `PYTHONPATH=tests` prefix, because the shell denied the prefixed form. The driver runs the full gate.
