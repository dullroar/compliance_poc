---
id: s04-permission-rules
status: done
depends_on: [s03-coverage-and-plan]
touches:
  - specs/regimes/llim.md
  - specs/regimes/issues/llim.md
  - compliance_mcp/llim/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py llim && PYTHONPATH=tests python3 scripts/trace_spec.py llim --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T22:56:49Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# A failed permission is not a violation by itself, and the merger and abundance of caution permissions have their full conditions

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-llim/goal.md` and `plans/archive/regaudit-llim/plan.md`.
- `plans/archive/regaudit/reference/audits/llim.md`: the findings LLIM-F04, LLIM-F07, LLIM-F09. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/llim.md`, part "Known issues review", and `specs/regimes/issues/llim.md`: the deferred issues "Failed exception or exclusion claim", "More than one exclusion claim on one loan". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/llim.md` and `specs/regimes/issues/llim.md`.
- The pinned text in `compliance_mcp/llim/pack/sources/`. It is your only regulation text.

## Change

- The permission rules are the six exclusion rules, LLIM-ABUNDANCE-OF-CAUTION and LLIM-MERGER-ADVANCE. When a failed permission rule is the only finding, the compliance result is Potential Issue. LLIM-TOTAL-INCLUSIONS and LLIM-LIMIT carry a violation.
- When the case records a merger excess and the total without the permission is not over the limit, LLIM-MERGER-ADVANCE is `unable_to_determine` (the facts conflict), not `not_satisfied`.
- Add the fact "end date of the extension or renewal" to LLIM-MERGER-ADVANCE. A date later than 1 year after the merger or acquisition is `not_satisfied`; an unrecorded date is `unable_to_determine`.
- LLIM-ABUNDANCE-OF-CAUTION is `satisfied` only when the case records that the liability is a guarantee, `not_satisfied` for another kind, `unable_to_determine` when not recorded. Quote the first sentence of 614.4359(a)(1)(ii).
- Two exclusion claims on one loan count as separate portions only when the case records it. Otherwise, when the sum of the claims changes the outcome of LLIM-LIMIT, LLIM-LIMIT is `unable_to_determine`.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The probes P7, P8, P21 and P50 of the report do not give Non-Compliant by the specification, and probe P5 does not give `satisfied`.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py llim && PYTHONPATH=tests python3 scripts/trace_spec.py llim --stage spec`. Result: both parts passed (ok llim: 18 requirements; traced, stage spec). Date: 2026-12-12.

## Resume notes

(none)
