---
id: s01-issues
status: done
depends_on: []
touches:
  - specs/regimes/ecoa.md
  - specs/regimes/issues/ecoa.md
  - compliance_mcp/ecoa/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py ecoa && PYTHONPATH=tests python3 scripts/trace_spec.py ecoa --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T20:43:18Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Record the decided questions and the answers of the audit in the issue file

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-ecoa/goal.md` and `plans/archive/regaudit-ecoa/plan.md`.
- `plans/archive/regaudit/reference/audits/ecoa.md`: the findings ECOA-F01, ECOA-F02, ECOA-F03, ECOA-F05, ECOA-F06, ECOA-F07, ECOA-F08, ECOA-F16, ECOA-F18. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/ecoa.md`, part "Known issues review", and `specs/regimes/issues/ecoa.md`: the deferred issues "ECOA-NOTICE-CONTENT small business exceptions", "ECOA-NOTICE-RECIPIENT facts", "ECOA-SPOUSE-SIGNATURE state law flag", "ECOA-SPOUSE-SIGNATURE additional party", "ECOA oral request for information", "ECOA-NOTICE-TIMING counteroffer notice not sent", "ECOA-NOTICE-TIMING withdrawal of an approved application". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/ecoa.md` and `specs/regimes/issues/ecoa.md`.
- The pinned text in `compliance_mcp/ecoa/pack/sources/`. It is your only regulation text.

## Change

- The operator pinned new regulation text for this regime (plan `regaudit`, step `a11-pin-sources`). Run `python3 plans/archive/regaudit/tools/fetch_sources.py manifest ecoa`: it adds each new source to `compliance_mcp/ecoa/pack/manifest.yaml`. Do not write a manifest entry or a source file by hand.
- If the command says that a source was not fetched, do not use that text: keep the more restrictive reading, and record the source and the open question in the issue file and under "Resume notes".
- Add one issue entry with the status `open` for each of ECOA-F01, ECOA-F02, ECOA-F03, ECOA-F05, ECOA-F06, ECOA-F07 and ECOA-F08. Change `specs/regimes/issues/ecoa.md` only; the next steps change the specification. Set the seven deferred entries of this step to `open`, with the reason of the audit.
- For questions 1, 3, 4, 5 and 6 of `plans/archive/regaudit-ecoa/plan.md`, write the question, the decision, each basis with its URL, and "decided by the plan author for the owner on 2026-12-11; counsel must confirm". Name the CFPB document; do not quote it (not pinned).
- Put question 1 in "ECOA oral request for information", question 3 in "ECOA-ADVERSE-ACTION incomplete application" (it confirms the owner decision of 2026-12-10), question 4 in the withdrawal entry, question 5 in "ECOA-MARITAL-INQUIRY terms in a community property state", and question 6 in "ECOA evaluation duties not decided".
- Record the answer of the audit (class 2) in the entries on trade credit and factoring, the statement of reasons on request and account action exclusions. They stay `deferred`. Add an entry for the question of ECOA-F18 whether 1002.9(f) applies to a notice of incompleteness.
- In the entry for ECOA-F06, record that oral reasons and their written confirmation (third sentence of 1002.9(a)(2)(ii)) stay with "ECOA statement of reasons on request".

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The issue file has an entry for each finding of this step, each decided question has its decision, basis and the sentence on counsel, and each class 2 and class 3 entry of the audit has its new status and answer.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py ecoa && PYTHONPATH=tests python3 scripts/trace_spec.py ecoa --stage spec`. Result: `ok ecoa: 9 requirements` and `ok ecoa: 9 requirements traced (stage spec)`. Date: 2026-12-12.

The manifest command added one source (`ecfr-12-cfr-1002-supplement-i-2026-12-10`). The command did not report an unfetched source.

## Resume notes

(none)
