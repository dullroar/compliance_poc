---
id: c02-auditor-authority-spec
status: pending
depends_on: [c01-runner-authorities]
touches:
  - specs/regimes/auditor.md
  - specs/regimes/issues/auditor.md
lane: none
gate: python3 scripts/check_regime_spec.py auditor && grep -q '^### AUD-AUTHORITY' specs/regimes/auditor.md
requirements: [R4]
agent: claude
fallback: claude
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Add the authority rule to the regime specification of the auditor

Write for an agent with no chat history.

## Read first

- `plans/reg-driven-regimes/reference/method.md`, all of it. It has the format of a specification and the rules of the checkers.
- `plans/reg-driven-regimes/spec.md`, requirement R4 (the rule `AUD-AUTHORITY`).
- `specs/regimes/auditor.md` and `compliance_mcp/auditor/pack/manifest.yaml`.

## Change

- `specs/regimes/auditor.md`: one new requirement, `AUD-AUTHORITY`, with the basis `institution_policy` and the mark P, and the outcomes `satisfied` and `not_satisfied`. It is not satisfied when a regulatory rule result of a domain record has no authority, when an authority names a source hash that the rule pack of that record does not list, or when a narrative of that agent cites a paragraph that its record lacks. Raise `revision` by one.
- `specs/regimes/issues/auditor.md`: one entry that says that the code lacks the rule (kind gap, status open).

## Do not change

- Code, tests or a pack file.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
