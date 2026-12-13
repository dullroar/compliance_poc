---
id: s01-issues
status: done
depends_on: []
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
claimed_at: "2026-12-12T15:53:44Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Record the new open questions in the issue file

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-trid/goal.md` and `plans/archive/regaudit-trid/plan.md`.
- `plans/archive/regaudit/reference/audits/trid.md`: the findings TRID-F01, TRID-F02, TRID-F03, TRID-F05, TRID-F06, TRID-F07, TRID-F09, TRID-F17. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/trid.md`, part "Known issues review", and `specs/regimes/issues/trid.md`: the deferred issues "TRID text that is not pinned". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/trid.md` and `specs/regimes/issues/trid.md`.
- The pinned text in `compliance_mcp/trid/pack/sources/`. It is your only regulation text.

## Change

- The operator pinned new regulation text for this regime (plan `regaudit`, step `a11-pin-sources`). Run `python3 plans/archive/regaudit/tools/fetch_sources.py manifest trid`: it adds each new source to `compliance_mcp/trid/pack/manifest.yaml`. Do not write a manifest entry or a source file by hand.
- If the command says that a source was not fetched, do not use that text: keep the more restrictive reading, and record the source and the open question in the issue file and under "Resume notes".
- Change `specs/regimes/issues/trid.md` only; the next steps change the specification. Add one entry each for TRID-F01, TRID-F02 and TRID-F06: each rests on a comment of Supplement I, and counsel confirms the reading.
- Add one entry each for the holiday default (TRID-F03), the window date (TRID-F07, TRID-F17 item 8) and a revised estimate below the original (TRID-F09). Each holds the question, the decision and the basis URLs of `plan.md`.
- End each of these three entries with "decided by the plan author for the owner on 2026-12-11; counsel must confirm". The TRID-F09 entry says that the reading "replaces" of revision 3 changes; it reverses no owner decision.
- Add one entry for the limits of TRID-SCOPE (TRID-F05): creditor status (1026.2(a)(17)) and a lien solely by operation of law (1026.2(a)(25)) are not decided. Add 1026.19(f)(1)(v) and the second sentence of 1026.19(e)(3)(iv)(D) to "TRID other duties".
- TRID-F17: add entries for items 1, 9, 11 and 10 (E-Sign consent, for the cross-regime review). Update "TRID text that is not pinned": comment 2(a)(6)-2 confirms the calendar; 5 U.S.C. 6103(a) stays open; the inaccurate APR stays a case fact.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The issue file has an entry for each finding of this step.
- Each of the three decided entries holds its decision, its basis URLs and the sentence on counsel.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py trid && PYTHONPATH=tests python3 scripts/trace_spec.py trid --stage spec`
Result: both parts passed (10 requirements; traced at stage spec), run as two commands. Date: 2026-12-12.
The command `fetch_sources.py manifest trid` added three sources: 12 CFR 1026.3, Supplement I and 82 FR 37656. All were fetched.

## Resume notes

(none)
