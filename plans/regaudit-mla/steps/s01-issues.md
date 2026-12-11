---
id: s01-issues
status: pending
depends_on: []
touches:
  - specs/regimes/mla.md
  - specs/regimes/issues/mla.md
  - compliance_mcp/mla/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py mla && PYTHONPATH=tests python3 scripts/trace_spec.py mla --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Record the open questions and the unpinned interpretations in the issue file

Write for an agent with no chat history.

## Read first

- `plans/regaudit-mla/goal.md` and `plans/regaudit-mla/plan.md`.
- `plans/regaudit/reference/audits/mla.md`: the findings MLA-F02, MLA-F03, MLA-F04, MLA-F06, MLA-F11, MLA-F12, MLA-F14, MLA-F16. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/regaudit/reference/audits/mla.md`, part "Known issues review", and `specs/regimes/issues/mla.md`: the deferred issues "Interpretations of the Department of Defense", "MLA-COVERAGE-EXCEPTION: purchase credit with other money", "MLA-PROHIBIT-ACCOUNT-ACCESS: exceptions that the statute does not have", "Regulation Z disclosures under 232.6(a)(2)", "New disclosures on a refinance or renewal". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/mla.md` and `specs/regimes/issues/mla.md`.
- The pinned text in `compliance_mcp/mla/pack/sources/`. It is your only regulation text.

## Change

- The operator pinned new regulation text for this regime (plan `regaudit`, step `a11-pin-sources`). Run `python3 plans/regaudit/tools/fetch_sources.py manifest mla`: it adds each new source to `compliance_mcp/mla/pack/manifest.yaml`. Do not write a manifest entry or a source file by hand.
- If the command says that a source was not fetched, do not use that text: keep the more restrictive reading, and record the source and the open question in the issue file and under "Resume notes".
- Add one issue entry for each of the findings, with its question for counsel or the owner. Change `specs/regimes/issues/mla.md` only; the next steps change the specification.
- For MLA-F02, MLA-F06 and the purchase credit entry, record the Q&A quotes of the report and that the interpretive rules are not pinned. The present outcomes stay as the more restrictive reading.
- Record the class 2 answers of "Known issues review" for "MLA-RATE-CAP: a split word in the pinned statute" and "MLA-COVERAGE-BORROWER: paragraph reference in 232.3(g)(4)", and close them.
- Record the class 2 answer for "MLA-PROHIBIT-ROLLOVER: the statute has no limit to payday-type lenders". The step `citations` adds the authority. Keep the confirmation by counsel.
- Add item 3 of MLA-F16 to the question of "MLA-STATUS-NO-LOOKBACK: a failure on a loan that the regime does not cover".

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The issue file has an entry for each finding of this step, and each of the five class 3 entries has a new status and the sentence of the audit.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
