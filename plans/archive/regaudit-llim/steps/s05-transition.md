---
id: s05-transition
status: done
depends_on: [s04-permission-rules]
touches:
  - specs/regimes/llim.md
  - specs/regimes/issues/llim.md
  - compliance_mcp/llim/pack/manifest.yaml
  - compliance_common/templates/catalog/llim.yaml
lane: none
gate: python3 scripts/check_regime_spec.py llim && PYTHONPATH=tests python3 scripts/trace_spec.py llim --stage spec
requirements: [R1]
tier: standard
claimed_by: codex cli-default
claimed_at: "2026-12-13T03:59:29Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# An advance on a commitment made before 1 July 2012 has the transition rule of 614.4361(b)

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-llim/goal.md` and `plans/archive/regaudit-llim/plan.md`.
- `plans/archive/regaudit/reference/audits/llim.md`: the findings LLIM-F08. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/llim.md` and `specs/regimes/issues/llim.md`.
- The pinned text in `compliance_mcp/llim/pack/sources/`. It is your only regulation text.

## Change

- Add the permission rule LLIM-TRANSITION-COMMITMENT (basis `regulatory`, mark V). Quote 614.4361(b), the DATES sentence of the source `fr-77-39387` (effective July 1, 2012) and the sentence of part III.H of `fr-75-50936` that ends "complied with the regulatory lending limit when made".
- `does_not_apply`: no advance of new funds, no recorded commitment date (no claim), a commitment date of 2012-07-01 or later, or a total within the limit. The date is a pack value. It also serves a lease: the lease date of 614.4360(d) is earlier.
- `satisfied` needs each fact: a commitment date before 2012-07-01, a funded amount (with this advance) not more than the legal commitment amount, the commitment within the limit when made, and contract terms with no change, renewal, expiry or new obligor since 2012-07-01.
- A false fact is `not_satisfied`; an unrecorded fact, or a commitment date after the loan date, is `unable_to_determine`, and LLIM-LIMIT is then `unable_to_determine`. When the rule is `satisfied`, LLIM-LIMIT is `review_required`. With no recorded commitment date, a total over the limit stays `not_satisfied`.
- LLIM-VIOLATION-PLAN is `does_not_apply` when LLIM-TRANSITION-COMMITMENT is `satisfied` and the case records no violation. Replace the Scope term "No loan is excepted as grandfathered": an old loan stays in the total of a new loan. Quote "A new loan must conform" of 614.4361(a) in LLIM-LIMIT.

## Rules of this kind of step

- Orchestrator, 2026-12-12: `tests/test_llim_evaluator.py` (`test_the_catalog_follows_the_specification`) checks that the rule IDs and the cites of `compliance_common/templates/catalog/llim.yaml` follow the specification, and the gate of this step runs it. When you add a requirement, add its catalog entry in the tight form of `plans/archive/regaudit/reference/formats.md`, like the entries next to it. When you add, remove or change an authority, change the `cite` of that entry to match. Change nothing else in the catalog: the step `c01-catalog` does the rest.
- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the prompt, and the catalog except the rule above. A later step changes them.
- A requirement that no finding of this step names.
- The outcome of an advance on a commitment that the case does not record as made before 2012-07-01. The issue "Advance on an earlier commitment" keeps its answer.
- A file outside `touches`. The gate command.

## Done when

- LLIM-TRANSITION-COMMITMENT has each of its four outcomes, and no outcome of LLIM-LIMIT is `satisfied` for a total over the limit.
- Each quote is in a pinned file, and `check_regime_spec.py llim` passes.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

Work done: the specification `specs/regimes/llim.md` has the rule LLIM-TRANSITION-COMMITMENT (mark V, three quotes), the new LLIM-LIMIT outcomes and quote of 614.4361(a), the changed term on grandfathered loans, and the changed LLIM-VIOLATION-PLAN line. The issue entry "Grandfathered loans" in `specs/regimes/issues/llim.md` is updated. `python3 scripts/check_regime_spec.py llim` passes (ok llim: 19 requirements). The manifest already pins the three sources, so it needed no change.

- Failing command: `env PYTHONPATH=tests python3 scripts/trace_spec.py llim --stage spec` (exit 1, `FAIL llim: the tests failed: tests.test_llim_evaluator`, `test_the_catalog_follows_the_specification` AssertionError)
- Cause: that test compares the rule IDs and citations of `compliance_common/templates/catalog/llim.yaml` with the specification. The specification now has the new rule LLIM-TRANSITION-COMMITMENT and a new citation of LLIM-LIMIT (12 CFR 614.4361(a)). The catalog has neither. Both are required by this step.
- Working revision: this commit
- Observed phase: gate
- Saved work: the commit of this step
- Missing permission or path: the catalog file is outside `touches`, and the step says "Do not change the catalog". Step `c01-catalog` changes it.
- Re-checked 2026-12-12: `check_regime_spec.py llim` passes; `trace_spec.py llim --stage spec` fails with the same catalog test.
- Next verification: a decision to let the owner or step `c01-catalog` add the catalog entry for LLIM-TRANSITION-COMMITMENT and the citation of LLIM-LIMIT, or to add the catalog file to `touches` of this step. Then run `env PYTHONPATH=tests python3 scripts/trace_spec.py llim --stage spec`.
