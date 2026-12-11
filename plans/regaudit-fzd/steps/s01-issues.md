---
id: s01-issues
status: pending
depends_on: []
touches:
  - specs/regimes/fzd.md
  - specs/regimes/issues/fzd.md
  - compliance_mcp/fzd/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py fzd && PYTHONPATH=tests python3 scripts/trace_spec.py fzd --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: ""
claimed_at: ""
evidence: ""
---

# The issue file holds each open question and reading of the audit

Write for an agent with no chat history.

## Read first

- `plans/regaudit-fzd/goal.md` and `plans/regaudit-fzd/plan.md`.
- `plans/regaudit/reference/audits/fzd.md`: the findings FZD-F03, FZD-F04, FZD-F05, FZD-F07, FZD-F09, FZD-F19. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/fzd.md` and `specs/regimes/issues/fzd.md`.
- The pinned text in `compliance_mcp/fzd/pack/sources/`. It is your only regulation text.

## Change

- The operator pinned new regulation text for this regime (plan `regaudit`, step `a11-pin-sources`). Run `python3 plans/regaudit/tools/fetch_sources.py manifest fzd`: it adds each new source to `compliance_mcp/fzd/pack/manifest.yaml`. Do not write a manifest entry or a source file by hand.
- If the command says that a source was not fetched, do not use that text: keep the more restrictive reading, and record the source and the open question in the issue file and under "Resume notes".
- Open the entry "FZD-INSURANCE amount for personal property" again with the reading of one required amount, and mark the division between building and contents as a question for counsel (FZD-F03).
- Add entries for the content facts of a notice that a seller or lessor wrote (FZD-F04), the absent `heloc` and `nonperforming_90_days` facts (FZD-F05), and the start date 2019-07-01 for owner confirmation (FZD-F07).
- Change the entry "FZD-INSURANCE written conclusion or FCA determination not recorded" to say that the requirement now states the more restrictive reading (FZD-F09).
- Add entries for FZD-F19 items 1, 2 and 3 (own servicer, the appendix A form of 614.4955(f), assurance only in a sale or lease). Link item 1 to the entry "FZD-NOTICE time of the servicer notice".

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- Each owner question of this plan has an entry with the default of the plan, marked for counsel or the owner.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
