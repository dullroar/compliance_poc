---
id: s02-file-total
status: done
depends_on: [s01-issues]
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
claimed_at: "2026-12-12T22:55:10Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The specification gives the method of the total and uses a file total that conflicts

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-llim/goal.md` and `plans/archive/regaudit-llim/plan.md`.
- `plans/archive/regaudit/reference/audits/llim.md`: the findings LLIM-F01, LLIM-F03. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/llim.md`, part "Known issues review", and `specs/regimes/issues/llim.md`: the deferred issues "LLIM-TOTAL-INCLUSIONS", "Purchase with no purchased interest". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/llim.md` and `specs/regimes/issues/llim.md`.
- The pinned text in `compliance_mcp/llim/pack/sources/`. It is your only regulation text.

## Change

- Raise `revision` to 3.
- In LLIM-LIMIT and the term "The total is the sum", a file total more than the gross recorded total gives `unable_to_determine` that names `total_in_file`, unless the recorded amounts alone are over the limit. LLIM-TOTAL-INCLUSIONS gets the same case.
- Write the method of the total (the fact `in_total` and the comparison of sums). In LLIM-TOTAL-INCLUSIONS, LLIM-PURCHASED-INTERESTS and LLIM-RELATED-DESIGNATION, a shortfall that depends on an exclusion that is `unable_to_determine` is `unable_to_determine`, not `not_satisfied`.
- For a transaction of the kind `purchase`, the new amount holds the purchased amount, so an empty recorded list of purchased interests gives `does_not_apply`.
- Write the answer of the issue "Charged-off amount with no recorded collectibility" in LLIM-TOTAL-INCLUSIONS. With no recorded uncollectible amount, the full charged-off amount stays in the total.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- Each of the probes P1, P3 and P3b of the report has one outcome that the specification states, and it is not `satisfied` or `not_satisfied` against an unknown fact.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py llim && PYTHONPATH=tests python3 scripts/trace_spec.py llim --stage spec`
Result: passed (`ok llim: 18 requirements`; `ok llim: 18 requirements traced (stage spec)`), 2026-12-12.
The manifest needed no change. No pinned text conflicts with the audit findings LLIM-F01 and LLIM-F03.

## Resume notes

(none)
