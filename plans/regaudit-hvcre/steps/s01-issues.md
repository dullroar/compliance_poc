---
id: s01-issues
status: pending
depends_on: []
touches:
  - specs/regimes/hvcre.md
  - specs/regimes/issues/hvcre.md
  - compliance_mcp/hvcre/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py hvcre && PYTHONPATH=tests python3 scripts/trace_spec.py hvcre --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: ""
claimed_at: ""
evidence: ""
---

# The issue file records the open questions, the readings and the three gaps that the plan closes

Write for an agent with no chat history.

## Read first

- `plans/regaudit-hvcre/goal.md` and `plans/regaudit-hvcre/plan.md`.
- `plans/regaudit/reference/audits/hvcre.md`: the findings HVCRE-F01, HVCRE-F02, HVCRE-F03, HVCRE-F13, HVCRE-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/regaudit/reference/audits/hvcre.md`, part "Known issues review", and `specs/regimes/issues/hvcre.md`: the deferred issues "HVCRE-EXCL-AGRICULTURAL sections that are not pinned", "HVCRE-EXCL-CAPITAL appraisal and evaluation rules", "HVCRE-EXCL-CAPITAL Appendix A limit". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/hvcre.md` and `specs/regimes/issues/hvcre.md`.
- The pinned text in `compliance_mcp/hvcre/pack/sources/`. It is your only regulation text.

## Change

- The operator pinned new regulation text for this regime (plan `regaudit`, step `a11-pin-sources`). Run `python3 plans/regaudit/tools/fetch_sources.py manifest hvcre`: it adds each new source to `compliance_mcp/hvcre/pack/manifest.yaml`. Do not write a manifest entry or a source file by hand.
- If the command says that a source was not fetched, do not use that text: keep the more restrictive reading, and record the source and the open question in the issue file and under "Resume notes".
- Add one issue entry for each of the findings. Change `specs/regimes/issues/hvcre.md` only; the next steps change the specification.
- For HVCRE-F01 and HVCRE-F03 record the owner question and the default of this plan. For HVCRE-F13 record the two readings for counsel. For HVCRE-F15 record the type question for the parent plan.
- Set the three deferred issues to `Status: open` and add the fix of the part "Known issues review" of the report to each entry.
- Add a deferred entry for the comparison of the bona fide farmer fact with the `elig` result. The auditor (`compliance_mcp/auditor/`) is outside this plan.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The issue file has an entry for each of the five findings, and the three deferred issues have the status open.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
