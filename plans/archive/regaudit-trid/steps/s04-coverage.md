---
id: s04-coverage
status: done
depends_on: [s03-business-days]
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
claimed_at: "2026-12-12T15:58:58Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# TRID-SCOPE tests the borrower and the exemptions of 1026.3, and the window starts where the pinned text is mandatory

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-trid/goal.md` and `plans/archive/regaudit-trid/plan.md`.
- `plans/archive/regaudit/reference/audits/trid.md`: the findings TRID-F05, TRID-F07, TRID-F15, TRID-F17. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/trid.md` and `specs/regimes/issues/trid.md`.
- The pinned text in `compliance_mcp/trid/pack/sources/`. It is your only regulation text.

## Change

- TRID-SCOPE: add the fact that the credit is extended to a natural person (a trust of comment 2(a)(11)-3 counts), with quotes of 1026.2(a)(11) and 1026.3(a). A recorded false gives `does_not_apply`; a fact that is not recorded gives `unable_to_determine`.
- Add 1026.3(a)(1) as an authority of the purpose test. Add an optional fact for the partial exemption of 1026.3(h), with its outcome. State that the `does_not_apply` result names the fact that is false (TRID-F15 (c)).
- Out of scope: whether the institution is a creditor (1026.2(a)(17)), a lien that arises solely by operation of law (1026.2(a)(25)), the other Regulation Z disclosures of a reverse mortgage or open-end credit, and comment 19(e)(1)(iii)-4.
- Change the title to "Coverage and timing of the integrated disclosures (12 CFR 1026.19(e) and (f))".
- TRID-APPLICATION-WINDOW: the window starts on 2018-10-01. Basis `regulatory`, mark V, with quotes of the comments 1(d)(5)-1.i (2015-10-03) and 1(d)(5)-2.i (2018-10-01) of Supplement I. An earlier application gives `unable_to_determine`; the text names both periods.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- `scripts/check_regime_spec.py trid` finds both quotes of TRID-APPLICATION-WINDOW in the pinned Supplement I.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py trid && PYTHONPATH=tests python3 scripts/trace_spec.py trid --stage spec`. Result: pass (`ok trid: 10 requirements`, `ok trid: 10 requirements traced (stage spec)`). Date: 2026-12-12.

The manifest needed no change: the new quotes use pinned sources that it already lists.

## Resume notes

(none)
