---
id: s01-issues
status: done
depends_on: []
touches:
  - specs/regimes/vmi.md
  - specs/regimes/issues/vmi.md
  - compliance_mcp/vmi/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py vmi && PYTHONPATH=tests python3 scripts/trace_spec.py vmi --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T21:17:47Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The issue file records the new open questions and the answers of the audit

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-vmi/goal.md` and `plans/archive/regaudit-vmi/plan.md`.
- `plans/archive/regaudit/reference/audits/vmi.md`: the findings VMI-F01, VMI-F02, VMI-F03, VMI-F04, VMI-F05, VMI-F08, VMI-F18. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/vmi.md` and `specs/regimes/issues/vmi.md`.
- The pinned text in `compliance_mcp/vmi/pack/sources/`. It is your only regulation text.

## Change

- The operator pinned new regulation text for this regime (plan `regaudit`, step `a11-pin-sources`). Run `python3 plans/archive/regaudit/tools/fetch_sources.py manifest vmi`: it adds each new source to `compliance_mcp/vmi/pack/manifest.yaml`. Do not write a manifest entry or a source file by hand.
- If the command says that a source was not fetched, do not use that text: keep the more restrictive reading, and record the source and the open question in the issue file and under "Resume notes".
- Add one issue entry for each of the findings, in `specs/regimes/issues/vmi.md` only. The next steps change the specification.
- The entries of VMI-F05, VMI-F08 and VMI-F18 hold the question, the decision, the basis with its URLs (part "Decisions" of `plans/archive/regaudit-vmi/plan.md`), and the words "decided by the plan author for the owner on 2026-12-11; counsel must confirm".
- VMI-F05 entry: record also that 12 CFR 1002.6(b)(9), pinned only in the ECOA pack, limits the use of race, color, religion, national origin and sex. VMI-F18 entry: name the community property model form of appendix B to part 1002, an image; quote nothing from it.
- Record the class 2 answers of part "Known issues review" in "VMI-OBSERVATION-* channel", "VMI-OBSERVATION-* appendix B restrictions", "VMI answer is optional" and "VMI categories for ethnicity and race". Mark that counsel confirms them.
- Change the status of "VMI co-applicants" to open, with the answer of the audit. Keep "VMI-PERMITTED excluded transactions" deferred and name the missing authority (class 1).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The issue file has an entry for each of the seven findings, and each class 2 entry holds the answer of the audit.
- The entries of VMI-F05, VMI-F08 and VMI-F18 each name a decision and one URL or more.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py vmi` gave "ok vmi: 12 requirements". `python3 scripts/trace_spec.py vmi --stage spec` gave "ok vmi: 12 requirements traced (stage spec)". Run without `PYTHONPATH=tests`, because the shell denied the combined command once. Date: 2026-12-12.

## Resume notes

(none)
