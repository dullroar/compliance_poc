---
id: s06-identities
status: done
depends_on: [s05-coverage-facts]
touches:
  - specs/regimes/auditor.md
  - specs/regimes/issues/auditor.md
  - compliance_mcp/auditor/pack/manifest.yaml
  - compliance_mcp/auditor/pack/audit-policy.yaml
lane: none
gate: python3 scripts/check_regime_spec.py auditor && PYTHONPATH=tests python3 scripts/trace_spec.py auditor --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T06:06:06Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Shared gaps, the case ID, the evaluation date, the rule IDs and the authority IDs are defined

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-auditor/goal.md` and `plans/archive/regaudit-auditor/plan.md`.
- `plans/archive/regaudit/reference/audits/auditor.md`: the findings AUD-F06, AUD-F07, AUD-F08, AUD-F16, AUD-F19. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/auditor.md`, part "Known issues review", and `specs/regimes/issues/auditor.md`: the deferred issues "AUD-SHARED-GAP field names". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/auditor.md` and `specs/regimes/issues/auditor.md`.
- The pinned text in `compliance_mcp/auditor/pack/sources/`. It is your only regulation text.

## Change

- AUD-SHARED-GAP - two missing facts are one fact when the table of shared facts gives both full field paths to one fact.
- The evaluation date is `case_information.review_date`. With no date or a bad date, the evaluator names the value and never gives 1970-01-01 or an error.
- AUD-CASE-ID also compares the case ID of the loan file.
- Give each comparison its own rule ID (AUD-F16), and add the fourth condition of AUD-AUTHORITY (AUD-F19).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py auditor && PYTHONPATH=tests python3 scripts/trace_spec.py auditor --stage spec`.
Result: both checks pass (20 requirements). Date: 2026-12-12.
Policy file `audit-policy.yaml` is now version 4. Its hash in `manifest.yaml` is updated. The tests of the pack hash and `pack/authorities.yaml` (generated, `spec_revision` 2) are for the code steps. A shared or evaluator test that quotes the old rule IDs can fail until step `e05-rule-ids`.

## Resume notes

(none)
