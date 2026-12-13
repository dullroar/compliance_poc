---
id: s01-issues
status: done
depends_on: []
touches:
  - specs/regimes/terr.md
  - specs/regimes/issues/terr.md
  - compliance_mcp/terr/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py terr && PYTHONPATH=tests python3 scripts/trace_spec.py terr --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T21:35:06Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Record the new open questions in the issue file

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-terr/goal.md` and `plans/archive/regaudit-terr/plan.md`.
- `plans/archive/regaudit/reference/audits/terr.md`: the findings TERR-F01, TERR-F02, TERR-F13. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/terr.md` and `specs/regimes/issues/terr.md`.
- The pinned text in `compliance_mcp/terr/pack/sources/`. It is your only regulation text.

## Change

- The operator pinned new regulation text for this regime (plan `regaudit`, step `a11-pin-sources`). Run `python3 plans/archive/regaudit/tools/fetch_sources.py manifest terr`: it adds each new source to `compliance_mcp/terr/pack/manifest.yaml`. Do not write a manifest entry or a source file by hand.
- If the command says that a source was not fetched, do not use that text: keep the more restrictive reading, and record the source and the open question in the issue file and under "Resume notes".
- Add one issue entry for each of the findings. Change `specs/regimes/issues/terr.md` only; the next steps change the specification.
- Close the entry "No consumer purpose exemption" as answered, and record the answer of the audit for "Loan participations and loan sales" (part "Known issues review" of the report). Mark that counsel confirms it.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The issue file has an entry for the open condition before the loan is made, for leases, and for each reading of TERR-F13.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py terr && PYTHONPATH=tests python3 scripts/trace_spec.py terr --stage spec`
Result: both parts print `ok` (9 requirements). `python3 scripts/check_context.py` also passes. Date: 2026-12-12.

## Resume notes

(none)
