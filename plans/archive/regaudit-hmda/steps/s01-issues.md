---
id: s01-issues
status: done
depends_on: []
touches:
  - specs/regimes/hmda.md
  - specs/regimes/issues/hmda.md
  - compliance_mcp/hmda/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py hmda && PYTHONPATH=tests python3 scripts/trace_spec.py hmda --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T20:06:40Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The issue file records each open question of the audit and the answers of the known issues review

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hmda/goal.md` and `plans/archive/regaudit-hmda/plan.md`.
- `plans/archive/regaudit/reference/audits/hmda.md`: the findings HMDA-F01, HMDA-F02, HMDA-F05, HMDA-F06, HMDA-F07, HMDA-F08, HMDA-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/hmda.md` and `specs/regimes/issues/hmda.md`.
- The pinned text in `compliance_mcp/hmda/pack/sources/`. It is your only regulation text.

## Change

- The operator pinned new regulation text for this regime (plan `regaudit`, step `a11-pin-sources`). Run `python3 plans/archive/regaudit/tools/fetch_sources.py manifest hmda`: it adds each new source to `compliance_mcp/hmda/pack/manifest.yaml`. Do not write a manifest entry or a source file by hand.
- If the command says that a source was not fetched, do not use that text: keep the more restrictive reading, and record the source and the open question in the issue file and under "Resume notes".
- Add one issue entry for HMDA-F05, HMDA-F06 and HMDA-F08 (appendix B paragraphs 1, 2 and 4, deferred, with the reason), and record the question for counsel of HMDA-F01. Mark the applied entry "HMDA-LAR-09 not applicable text" as superseded by HMDA-F01. Change only the issue file.
- Add one entry for each decided question (HMDA-F02, HMDA-F07, HMDA-F15). Each entry has the question, the decision and the basis with its URLs from part "Decisions" of `plans/archive/regaudit-hmda/plan.md`, and the words "decided by the plan author for the owner on 2026-12-11; counsel must confirm".
- The HMDA-F15 entry "HMDA-EXCL-FIDUCIARY-CAPACITY and applications" states both readings, and that it changes the fiduciary sentence of the applied entry "HMDA exclusions that are purchases" to `review_required`. The HMDA-F02 entry names the 2026 Filing Instructions Guide, its URL, the field Income and edit V654.
- Record the class 2 answers of part "Known issues review" in their entries, and mark that counsel confirms each one. Add the lower limits of items 23 and 24 and the upper age to "HMDA-LAR value formats with no pinned text".
- Add the NULI duties of 1003.3(d)(5)(ii) and (iii) to the entry "HMDA identifier duties not tested". Keep the class 1 entries open.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- Each finding of this step and each class 2 entry of the review has an entry or an answer in the issue file.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py hmda && PYTHONPATH=tests python3 scripts/trace_spec.py hmda --stage spec`
Result: `ok hmda: 58 requirements` and `ok hmda: 58 requirements traced (stage spec)`. The agent ran the second command without the `PYTHONPATH=tests` prefix, because the shell denied the prefixed form. The driver runs the full gate.
Date: 2026-12-12

## Resume notes

- The manifest command added the source `ecfr-12-cfr-1003-supplement-i-2026-12-10`. It reported no source that was not fetched.
- Open: `builders/sources.yaml` needs the new source. It is a shared file; the closing steps of plan `regaudit` change it.
- Nothing remains for this step.
