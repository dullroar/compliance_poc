---
id: s01-issues
status: done
depends_on: []
touches:
  - specs/regimes/fcra.md
  - specs/regimes/issues/fcra.md
  - compliance_mcp/fcra/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py fcra && PYTHONPATH=tests python3 scripts/trace_spec.py fcra --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T01:59:05Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Record the decisions of 2026-12-11 and the answers of the audit in the issue file

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-fcra/goal.md` and `plans/archive/regaudit-fcra/plan.md`.
- `plans/archive/regaudit/reference/audits/fcra.md`: the findings FCRA-F02, FCRA-F04, FCRA-F06, FCRA-F07, FCRA-F15, FCRA-F17. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/fcra.md`, part "Known issues review", and `specs/regimes/issues/fcra.md`: the deferred issues "Content of 15 U.S.C. 1681g(f)(1)". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/fcra.md` and `specs/regimes/issues/fcra.md`.
- The pinned text in `compliance_mcp/fcra/pack/sources/`. It is your only regulation text.

## Change

- The operator pinned new regulation text for this regime (plan `regaudit`, step `a11-pin-sources`). Run `python3 plans/archive/regaudit/tools/fetch_sources.py manifest fcra`: it adds each new source to `compliance_mcp/fcra/pack/manifest.yaml`. Do not write a manifest entry or a source file by hand.
- If the command says that a source was not fetched, do not use that text: keep the more restrictive reading, and record the source and the open question in the issue file and under "Resume notes".
- Change `specs/regimes/issues/fcra.md` and, through the command above, the manifest only. Add or update one entry for each finding.
- For each decision 2 to 7 of part "Decisions" of `plans/archive/regaudit-fcra/plan.md`, write an entry with the question, the decision, the basis with each URL, and the sentence "Decided by the plan author for the owner on 2026-12-11; counsel must confirm."
- In "Start date of the pack values", say that decision 5 reverses the owner direction of 2026-12-10. Correct "issued on 2026-12-07" to the date of the eCFR snapshot (FCRA-F15). In the P4b entry, say that decision 3 changes the first default (FCRA-F06).
- Record in the applied entry "A recorded failure while the duty is open" that the suite convention S-1 reverses it, with the probes Q1, Q2 and P3 (FCRA-F02).
- Extend "Definitions that the pack does not pin" with 1022.71(b), (c), (e), (m), (n), (o) and (p) (FCRA-F04). Say that 15 U.S.C. 1681a and 1691 and 12 CFR 1002.2 are now pinned, and name the staff report of decision 7 (FCRA-F17).
- Set "Content of 15 U.S.C. 1681g(f)(1)", "Section 609(g) disclosure" and "Tiered pricing with five or more tiers" to open, with the decision; a later step applies each one.
- Close "No deadline for the adverse action notice", "One notice for each credit extension" and "Timing in the statute and in the regulation" with the answers of "Known issues review".

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- Each finding of this step, each decision 2 to 7 and each class 2 answer of "Known issues review" has an entry or a changed entry.
- Each decided entry holds the URLs of its basis and the words "counsel must confirm".
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py fcra && PYTHONPATH=tests python3 scripts/trace_spec.py fcra --stage spec`
Result: `ok fcra: 22 requirements`; `ok fcra: 22 requirements traced (stage spec)`. Date: 2026-12-12.
The manifest command added 5 sources; all were fetched.

## Resume notes

(none)
