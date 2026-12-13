---
id: s03-conclusion
status: done
depends_on: [s02-audit-policy]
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
claimed_at: "2026-12-13T06:00:18Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# A domain result that is not clean is a finding, and each line of the conclusion has a status

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-auditor/goal.md` and `plans/archive/regaudit-auditor/plan.md`.
- `plans/archive/regaudit/reference/audits/auditor.md`: the findings AUD-F01, AUD-F14, AUD-F21. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/auditor.md`, part "Known issues review", and `specs/regimes/issues/auditor.md`: the deferred issues "Checks that do not run". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/auditor.md` and `specs/regimes/issues/auditor.md`.
- The pinned text in `compliance_mcp/auditor/pack/sources/`. It is your only regulation text.

## Change

- In Scope, an isolated finding is also a domain result that is not Compliant and not Not Applicable with no bad rule result. A null or unknown compliance result counts the same. Pass needs each result Compliant or Not Applicable.
- State the determination status for each line of the conclusion (default Determined with findings and a missing agent) and the order of the remediation priorities.
- In AUD-AGENTS, a failed agent that the pack does not list is also a missing result (AUD-F21).
- The record lists each check that did not run with the values that it lacked, and the narrative states the count.
- Change the policy file, its sha256 in the manifest and the quotes to match.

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

Gate: `python3 scripts/check_regime_spec.py auditor && PYTHONPATH=tests python3 scripts/trace_spec.py auditor --stage spec`
Result: `ok auditor: 11 requirements` and `ok auditor: 11 requirements traced (stage spec)`. Run as two commands. Date: 2026-12-12.

## Resume notes

(none)
