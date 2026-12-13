---
id: s01-issues
status: done
depends_on: []
touches:
  - specs/regimes/atr.md
  - specs/regimes/issues/atr.md
  - compliance_mcp/atr/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py atr && PYTHONPATH=tests python3 scripts/trace_spec.py atr --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T02:31:20Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The issue file holds each open question and the answers of the audit

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-atr/goal.md` and `plans/archive/regaudit-atr/plan.md`.
- `plans/archive/regaudit/reference/audits/atr.md`: the findings ATR-F01, ATR-F04, ATR-F05, ATR-F07, ATR-F15, ATR-F17, ATR-F19. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/atr.md`, part "Known issues review", and `specs/regimes/issues/atr.md`: the deferred issues "Safe harbor and presumption of compliance", "Refinancing of a non-standard mortgage", "Prepayment penalty offers through a broker or an originator". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/atr.md` and `specs/regimes/issues/atr.md`.
- The pinned text in `compliance_mcp/atr/pack/sources/`. It is your only regulation text.

## Change

- The operator pinned new regulation text for this regime (plan `regaudit`, step `a11-pin-sources`). Run `python3 plans/archive/regaudit/tools/fetch_sources.py manifest atr`: it adds each new source to `compliance_mcp/atr/pack/manifest.yaml`. Do not write a manifest entry or a source file by hand.
- If the command says that a source was not fetched, do not use that text: keep the more restrictive reading, and record the source and the open question in the issue file and under "Resume notes".
- Add an issue entry for each owner question of `plan.md`, with its answer. For an answer with a basis, write the question, the decision, the URLs and "decided by the plan author for the owner on 2026-12-11; counsel must confirm". Change `specs/regimes/issues/atr.md` only.
- Set the entry "Annual dollar amounts have no pinned source and no policy source" to `open`. Add the evidence of ATR-F05 and the new decision, and say that it reverses the owner decision of 2026-12-10. Keep the old decision line.
- Add an entry for the one simultaneous loan of the schema and for the fact `higher_priced_mortgage_loan` that no rule compares with `apr` (ATR-F19).
- Record the class 2 answers of the report for "Other qualified mortgage types", "Points and fees cure" and "ATR-PREPAY-PERMITTED for a loan that is exempt from repayment ability". Mark that counsel confirms them.
- Set the three class 3 entries of this step to `open`. Record in "Refinancing of a non-standard mortgage" the 10 percent reading of comment 43(d)(2)(ii)-1, and in the prepayment entry that the plan adds requirements for (g)(4) and (g)(5).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- Each owner question of `plan.md` and each class 2 answer of the report has an entry or a changed entry in the issue file.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py atr && PYTHONPATH=tests python3 scripts/trace_spec.py atr --stage spec`. Result: `ok atr: 25 requirements` and `ok atr: 25 requirements traced (stage spec)`. Date: 2026-12-12.

## Resume notes

- The manifest command added three sources (Supplement I, 91 FR 80837, 12 CFR 1026.36). All were fetched.
- Comment 25(c)(3)-2 is not in a pinned file. The prepayment issue entry says so: no requirement may quote it.
- Class 2 answers recorded: "Other qualified mortgage types", "Points and fees cure", "ATR-PREPAY-PERMITTED for a loan that is exempt from repayment ability".
- `specs/regimes/atr.md` is unchanged: the first specification step (s02) raises `revision`.
