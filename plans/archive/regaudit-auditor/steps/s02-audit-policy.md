---
id: s02-audit-policy
status: done
depends_on: [s01-issues]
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
claimed_at: "2026-12-13T05:59:17Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# A pinned policy file of the pack holds the audit policy, and each requirement quotes it

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-auditor/goal.md` and `plans/archive/regaudit-auditor/plan.md`.
- `plans/archive/regaudit/reference/audits/auditor.md`: the findings AUD-F17. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/auditor.md`, part "Known issues review", and `specs/regimes/issues/auditor.md`: the deferred issues "Policy text of the consistency checks". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/auditor.md` and `specs/regimes/issues/auditor.md`.
- The pinned text in `compliance_mcp/auditor/pack/sources/`. It is your only regulation text.

## Change

- Raise `revision` to 3.
- Write `compliance_mcp/auditor/pack/audit-policy.yaml` with the present checks, the severities, the conclusion and the rounding rule of the rate spread. Mark it as policy made up for the demonstration.
- Add it to `pack/manifest.yaml` as an `institution_policy` source with its sha256. Each requirement cites it and quotes its words; AUD-AGENTS keeps `pack-auditor-thresholds`.
- Name the rounding rule of AUD-RATE-SPREAD, so that a value at x.xxx5 has one outcome (AUD-F17).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- The question "what is the real policy of the institution". It stays open in the issue file.
- A file outside `touches`. The gate command.

## Done when

- Each requirement with the cite "Institution audit policy" has a quote that `check_regime_spec.py auditor` finds in the new file.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py auditor && PYTHONPATH=tests python3 scripts/trace_spec.py auditor --stage spec`.
Result: both commands passed (11 requirements) on 2026-12-12. I ran them as two separate commands.

Notes for later steps:

- `pack/authorities.yaml` is not in `touches`, so it is not exported yet. `check_regime_spec.py --current auditor` fails until a later step runs `--export auditor`.
- The manifest `files:` list does not name `audit-policy.yaml`. The evaluator code and the pack hash tests are not changed.
- The code still rounds with half to even. The code step must use round half up (AUD-F17).

## Resume notes

(none)
