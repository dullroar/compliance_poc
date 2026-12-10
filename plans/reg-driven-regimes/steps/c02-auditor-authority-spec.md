---
id: c02-auditor-authority-spec
status: done
depends_on: [c01-runner-authorities]
touches:
  - specs/regimes/auditor.md
  - specs/regimes/issues/auditor.md
lane: none
gate: python3 scripts/check_regime_spec.py auditor && grep -q '^### AUD-AUTHORITY' specs/regimes/auditor.md
requirements: [R4]
claimed_by: claude sonnet
claimed_at: "2026-12-10T03:34:10Z"
evidence: gate passed 2026-12-10 (driver-verified)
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

- 2026-12-09: `python3 scripts/check_regime_spec.py auditor && grep -q '^### AUD-AUTHORITY' specs/regimes/auditor.md`: exit 0 (`ok   auditor: 11 requirements`).
- `compliance_mcp/auditor/pack/authorities.yaml` still holds revision 1. Step c03 exports it again.
- Step c03: read the `AUD-AUTHORITY` entry in `specs/regimes/issues/auditor.md`. The assembled result of a domain agent does not hold all the data that the rule needs.

## Handoff from step c01 (orchestrator, 2026-12-10)

Step c01 added a rule to `compliance_common/narrative.py` (`_without_code_wording`): a verbatim copy of code-written wording (rule messages, missing-fact and validation reasons, scope notes) is not judged for citations, because some of that wording cites paragraphs that no authority of the record has (for example "12 CFR 1002.13" in the ECOA scope note, "1003.4(a)(12)" in an HMDA message). `AUD-AUTHORITY` must state the same rule, so that the auditor does not flag the code-written fallback text. A citation outside such a copy follows the strict rule.

## Resume notes

(none)
