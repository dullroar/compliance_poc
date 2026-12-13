---
id: s02-closing-disclosures
status: done
depends_on: [s01-issues]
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
claimed_at: "2026-12-12T15:55:56Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The receipt rule, the authorities and the corrected Closing Disclosures follow the pinned text

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-trid/goal.md` and `plans/archive/regaudit-trid/plan.md`.
- `plans/archive/regaudit/reference/audits/trid.md`: the findings TRID-F01, TRID-F08, TRID-F13. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/trid.md` and `specs/regimes/issues/trid.md`.
- The pinned text in `compliance_mcp/trid/pack/sources/`. It is your only regulation text.

## Change

- Raise `revision` to 4. In the Scope write "is considered to have received". A recorded receipt date with recorded evidence replaces the presumption when it is earlier than the presumed date and not before the delivery date.
- Add the comments 19(e)(1)(iv)-2, 19(f)(1)(ii)-2, 19(f)(1)(iii)-1 and 19(f)(1)(iii)-2 as authorities of TRID-LE-7DAY, TRID-CD-3DAY, TRID-CD-REVISED-3DAY and TRID-CD-CORRECTED. Replace the Out-of-scope line on the commentary with the comments that the rules use.
- TRID-CD-REVISED-3DAY and TRID-CD-CORRECTED judge a list of corrected Closing Disclosures. Each entry records its delivery date, its method, its receipt facts and the changes of (f)(2)(ii) that it corrects (empty for none).
- Authorities (TRID-F13): add (f)(1)(ii)(A), (f)(1)(iii) and 1026.2(a)(6) to TRID-CD-REVISED-3DAY; add (f)(1)(iii) and 1026.2(a)(6) to TRID-CD-CORRECTED; remove the authority "12 CFR 1026.19(e)(3)" from TRID-TOLERANCE.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- Each of the four receipt rules states its outcome for an earlier receipt with evidence and for a receipt date without evidence (probes P2a and P2b).
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- Gate: `python3 scripts/check_regime_spec.py trid && PYTHONPATH=tests python3 scripts/trace_spec.py trid --stage spec`
- Result: both checks pass (10 requirements). `scripts/check_context.py` also passes.
- Date: 2026-12-12
- Change: revision 4; the four receipt rules state the outcome for an earlier receipt with evidence and for a receipt date without evidence; the corrected Closing Disclosures are a list; the authorities of TRID-F13 are changed. The manifest needs no change: the pack already pins Supplement I. The issue file has two new entries (corrected Closing Disclosures, authority lists) and a decision under "TRID earlier receipt of a disclosure".

## Resume notes

(none)
