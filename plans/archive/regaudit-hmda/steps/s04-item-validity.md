---
id: s04-item-validity
status: done
depends_on: [s03-not-applicable]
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
claimed_at: "2026-12-12T20:12:27Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# A fact that is not recorded leaves an item open, and items 1, 4, 12 and 31 state their valid reports

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hmda/goal.md` and `plans/archive/regaudit-hmda/plan.md`.
- `plans/archive/regaudit/reference/audits/hmda.md`: the findings HMDA-F03, HMDA-F04, HMDA-F16, HMDA-F17. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/hmda.md`, part "Known issues review", and `specs/regimes/issues/hmda.md`: the deferred issues "HMDA preapproval requests", "HMDA-RATE-SPREAD applicability facts not recorded". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/hmda.md` and `specs/regimes/issues/hmda.md`.
- The pinned text in `compliance_mcp/hmda/pack/sources/`. It is your only regulation text.

## Change

- HMDA-LAR-36, HMDA-LAR-22 and HMDA-RATE-SPREAD - a fact (`reverse_mortgage`, `subject_to_reg_z`, `assumption`) that is not recorded leaves the item open, with the field in `missing_facts`. A primarily business purpose with `subject_to_reg_z` true is a conflict (comment 3(c)(10)-2).
- HMDA-LAR-04 quotes 1003.2(b)(2) and the second sentence of 1003.4(a). "Requested" is not valid for an open-end line, a reverse mortgage, a multifamily dwelling, a purchased loan, or a denied or withdrawn application.
- HMDA-LAR-01 states that the check digit is two numerals, and that a NULI without a valid partial exemption is not valid (probe3 C of HMDA-F17).
- State the outcome of HMDA-RATE-SPREAD and item 12 for a valid partial exemption with a wrong rate spread (probe3 B). HMDA-LAR-31 - with a multifamily dwelling, a total below 5 units is not valid (1003.2(n)).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- Each probe case of HMDA-F04, HMDA-F17 and of the two issues has a stated outcome in the specification.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py hmda && PYTHONPATH=tests python3 scripts/trace_spec.py hmda --stage spec`
Result: `ok hmda: 58 requirements` and `ok hmda: 58 requirements traced (stage spec)`. Date: 2026-12-12.

Changes: the issue file has the new entries "HMDA-LAR-01 check digit and NULI", "HMDA-RATE-SPREAD with a valid partial exemption and a wrong rate spread" and "HMDA-LAR-31 total units of a multifamily dwelling". The entries "HMDA preapproval requests" and "HMDA-RATE-SPREAD applicability facts not recorded" are decided. The specification changes HMDA-RATE-SPREAD, HMDA-LAR-01, -04, -12, -22, -31 and -36. `revision` stays 3 (a previous step raised it). `manifest.yaml` needs no change.

Decisions for counsel: a business purpose with `subject_to_reg_z` true is `unable_to_determine` (a conflict), not `not_satisfied`. A wrong rate spread with a valid partial exemption is `not_satisfied`, and item 12 follows it (the more restrictive reading).

## Resume notes

(none)
