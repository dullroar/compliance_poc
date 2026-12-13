---
id: s01-issues
status: done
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
claimed_by: claude sonnet
claimed_at: "2026-12-12T22:08:54Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The issue file records each decided question with its basis, and the three gaps that the plan closes

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hvcre/goal.md` and `plans/archive/regaudit-hvcre/plan.md`.
- `plans/archive/regaudit/reference/audits/hvcre.md`: the findings HVCRE-F01, HVCRE-F02, HVCRE-F03, HVCRE-F13, HVCRE-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/hvcre.md`, part "Known issues review", and `specs/regimes/issues/hvcre.md`: the deferred issues "HVCRE-EXCL-AGRICULTURAL sections that are not pinned", "HVCRE-EXCL-CAPITAL appraisal and evaluation rules", "HVCRE-EXCL-CAPITAL Appendix A limit". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/hvcre.md` and `specs/regimes/issues/hvcre.md`.
- The pinned text in `compliance_mcp/hvcre/pack/sources/`. It is your only regulation text.

## Change

- The operator pinned new regulation text for this regime (plan `regaudit`, step `a11-pin-sources`). Run `python3 plans/archive/regaudit/tools/fetch_sources.py manifest hvcre`: it adds each new source to `compliance_mcp/hvcre/pack/manifest.yaml`. Do not write a manifest entry or a source file by hand.
- If the command says that a source was not fetched, do not use that text: keep the more restrictive reading, and record the source and the open question in the issue file and under "Resume notes".
- Add one issue entry for each of the findings. Change `specs/regimes/issues/hvcre.md` only; the next steps change the specification.
- For each question of `plan.md` that has a basis (questions 1, 6, 7 and 8), the entry holds the question, the decision, the basis with its URLs, and the sentence "Decided by the plan author for the owner on 2026-12-11; counsel must confirm."
- HVCRE-F13 gets three entries: "and" read as "or"; the day a loan is made and the material change; the implementation date. The third names the FCA informational memorandum of 2024-10-16, a PDF that was not fetched: https://ww3.fca.gov/readingrm/infomemo/Lists/InformationMemorandums/Attachments/303/ImplementationDateHVCREFinalRuleInfoMemo.pdf
- For HVCRE-F03 record the question and the accepted answer of `plan.md`. For HVCRE-F15 record that suite convention S-4 decides the type, and that the FCA date is a policy value.
- Set the three deferred issues to `Status: open` and add the fix of the part "Known issues review" of the report to each. Add an entry for the comparison of the bona fide farmer fact with the `elig` result: plan `regaudit-auditor` builds it in stage 2 (rule `AUD-FARMER-HVCRE`).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The issue file has an entry with the basis for each of the questions 1, 6, 7 and 8, and the three deferred issues have the status open.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py hvcre && PYTHONPATH=tests python3 scripts/trace_spec.py hvcre --stage spec`
Result: both parts ran as separate commands and passed ("ok hvcre: 9 requirements", "ok hvcre: 9 requirements traced (stage spec)").
Date: 2026-12-12

## Resume notes

(none)
