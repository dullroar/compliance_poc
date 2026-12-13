---
id: s01-issues
status: done
depends_on: []
touches:
  - specs/regimes/hpml.md
  - specs/regimes/issues/hpml.md
  - compliance_mcp/hpml/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py hpml && PYTHONPATH=tests python3 scripts/trace_spec.py hpml --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T15:32:04Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Record the new open questions and the answers of the audit in the issue file

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hpml/goal.md` and `plans/archive/regaudit-hpml/plan.md`.
- `plans/archive/regaudit/reference/audits/hpml.md`: the findings HPML-F03, HPML-F04, HPML-F05, HPML-F06. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/hpml.md` and `specs/regimes/issues/hpml.md`.
- The pinned text in `compliance_mcp/hpml/pack/sources/`. It is your only regulation text.

## Change

- The operator pinned new regulation text for this regime (plan `regaudit`, step `a11-pin-sources`). Run `python3 plans/archive/regaudit/tools/fetch_sources.py manifest hpml`: it adds each new source to `compliance_mcp/hpml/pack/manifest.yaml`. Do not write a manifest entry or a source file by hand.
- If the command says that a source was not fetched, do not use that text: keep the more restrictive reading, and record the source and the open question in the issue file and under "Resume notes".
- Add one issue entry for each of HPML-F03 (with the question for counsel about the copy of (c)(2)(viii)(B), and the entry "HPML-APPRAISAL-COPY electronic copy"), HPML-F04 and HPML-F05 (option a, and the PACE exemption before 2026-03-01). Change `specs/regimes/issues/hpml.md` only.
- Record the class 2 answers of part "Known issues review" for "HPML-SPREAD baseline method", "HPML-ESCROW insured depository exemption", "HPML-ESCROW contents of the account" and "HPML loan origination pointers". Mark that counsel confirms each one.
- For "HPML loan origination pointers", record AR-05 as a candidate pointer that a person confirms against the sibling repository. Do not add a pointer in this plan. Record that DL-15, DL-16 and DL-17 were not checked.
- Update "Citations in code-written wording with no authority": its decision produced the parent authorities of HPML-F06. Record the audit answer of the two class 3 entries; the next steps apply them.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The issue file has an entry for the date of a copy, for reasonable diligence and for the version of the text, and each class 2 entry has the audit answer.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py hpml && PYTHONPATH=tests python3 scripts/trace_spec.py hpml --stage spec`
Result: ok (8 requirements; traced at stage spec). Date: 2026-12-12.
Notes: the manifest command added 2 sources (Supplement I and 12 CFR 1026.2). `revision` is now 3. Issue file: new entries for the date of a copy, reasonable diligence and the text version; class 2 answers added with "Counsel confirms" lines. AR-05 is a candidate pointer only; DL-15, DL-16 and DL-17 were not checked.

## Resume notes

(none)
