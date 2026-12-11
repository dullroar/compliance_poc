---
id: s01-issues
status: pending
depends_on: []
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
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Record the new open questions in the issue file

Write for an agent with no chat history.

## Read first

- `plans/regaudit-cev/goal.md` and `plans/regaudit-cev/plan.md`.
- `plans/regaudit/reference/audits/cev.md`: the findings CEV-F01, CEV-F02, CEV-F05, CEV-F09, CEV-F11, CEV-F14. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/cev.md` and `specs/regimes/issues/cev.md`.
- The pinned text in `compliance_mcp/cev/pack/sources/`. It is your only regulation text.

## Change

- The operator pinned new regulation text for this regime (plan `regaudit`, step `a11-pin-sources`). Run `python3 plans/regaudit/tools/fetch_sources.py manifest cev`: it adds each new source to `compliance_mcp/cev/pack/manifest.yaml`. Do not write a manifest entry or a source file by hand.
- If the command says that a source was not fetched, do not use that text: keep the more restrictive reading, and record the source and the open question in the issue file and under "Resume notes".
- Add one issue entry for each of the findings, except CEV-F14. Change `specs/regimes/issues/cev.md` only; the next steps change the specification.
- The entries: the reading of 614.4255(b) against (c) (CEV-F01); one case fact for each lien (CEV-F02); leases of real property and pools of loans (CEV-F05); the readings of items 2 and 3 of CEV-F09; a business loan to an individual engaged in farming (CEV-F11).
- CEV-F14 item 9: correct the evidence of the entry "CEV-APPRAISAL-REQUIRED thresholds before the pinned text" (the amendment note of 614.4260 ends at 60 FR 2687, 1995). Keep its owner decision.
- Close the entries "No consumer purpose exemption" (keep only the question of CEV-F11), "CEV-OFFICER-ROLE" (618.8430 is now pinned) and "Staff evaluator of another institution as fee appraiser", with the answers of part "Known issues review". Mark that counsel confirms each.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The issue file has an entry for each of CEV-F01, CEV-F02, CEV-F05, CEV-F09 (items 2 and 3) and CEV-F11, and the three class 2 entries are closed.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
