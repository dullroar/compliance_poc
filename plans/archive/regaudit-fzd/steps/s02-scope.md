---
id: s02-scope
status: done
depends_on: [s01-issues]
touches:
  - specs/regimes/fzd.md
  - specs/regimes/issues/fzd.md
  - compliance_mcp/fzd/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py fzd && PYTHONPATH=tests python3 scripts/trace_spec.py fzd --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T21:46:13Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Scope and Out of scope give every limit of the regime, and the FEMA servicer notice is a requirement

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-fzd/goal.md` and `plans/archive/regaudit-fzd/plan.md`.
- `plans/archive/regaudit/reference/audits/fzd.md`: the findings FZD-F06, FZD-F07, FZD-F08, FZD-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/fzd.md` and `specs/regimes/issues/fzd.md`.
- The pinned text in `compliance_mcp/fzd/pack/sources/`. It is your only regulation text.

## Change

- Raise `revision` to 3. Scope says that the pinned text applies to transactions from 2019-07-01, that an earlier date gives Unable To Determine, and which sections of subpart S are not pinned.
- Add Out of scope lines for escrow payment frequency, the compliance aid of 614.4930(c)(2), fees of 614.4950, more than one building or parcel, map revisions, life-of-loan tracking, and a refused compliant private policy.
- Add Out of scope lines for 614.4960(b) (change of servicer) and for 614.4932(c) (detached structures; the reviewer applies it by hand). Say why FZD-FORCE-PLACEMENT stays although loan servicing is out of scope.
- Add the requirement FZD-SERVICER-IDENTITY (mark V, authority 614.4960(a), fact `fema_servicer_notice.given`, outcomes `satisfied`, `not_satisfied`, `unable_to_determine`, due when `sfha.in_sfha` is true). Add its subject to the Scope list.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- Out of scope is one list that holds each limit that FZD-F15 names, so the `scope_note` can be taken from it.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py fzd && PYTHONPATH=tests python3 scripts/trace_spec.py fzd --stage spec`
Result: `ok fzd: 8 requirements` and `ok fzd: 8 requirements traced (stage spec)`. Date: 2026-12-12.
Note: `manifest.yaml` needed no change. The four sources are already pinned there. The step file is outside `touches`; the driver must allow this record.

## Resume notes

(none)
