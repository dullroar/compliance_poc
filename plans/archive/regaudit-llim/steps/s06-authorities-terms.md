---
id: s06-authorities-terms
status: done
depends_on: [s05-transition]
touches:
  - specs/regimes/llim.md
  - specs/regimes/issues/llim.md
  - compliance_mcp/llim/pack/manifest.yaml
  - compliance_common/templates/catalog/llim.yaml
lane: none
gate: python3 scripts/check_regime_spec.py llim && PYTHONPATH=tests python3 scripts/trace_spec.py llim --stage spec && python3 plans/archive/regaudit/tools/plan_tool.py check-conventions llim
requirements: [R1]
tier: standard
claimed_by: codex cli-default
claimed_at: "2026-12-13T04:02:49Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The requirements cite the sentences they rest on, and the defined terms and the real limits of the review are stated

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-llim/goal.md` and `plans/archive/regaudit-llim/plan.md`.
- `plans/archive/regaudit/reference/audits/llim.md`: the findings LLIM-F10, LLIM-F11, LLIM-F12, LLIM-F13, LLIM-F14. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/llim.md` and `specs/regimes/issues/llim.md`.
- The pinned text in `compliance_mcp/llim/pack/sources/`. It is your only regulation text.

## Change

- Put the definitions of 614.4350(b) (commitment) and 614.4350(c) (loan) in the Scope terms, and add the sentence of 614.4350(c) as an authority of LLIM-TOTAL-INCLUSIONS (LLIM-F10).
- Add 614.4358(a)(3) and the lead-in of 614.4359(a) as authorities of LLIM-RELATED-DESIGNATION (LLIM-F11). Add the first sentence of 614.4350(c) as an authority of LLIM-COVERAGE (LLIM-F12).
- Add the sentence of 614.4359(a)(2)(i) on gross receipts to LLIM-ATTRIBUTION-INTERDEPENDENCE (LLIM-F13).
- In the Out of scope section, name 614.4362 in the line on a stricter limit. Add a line that the review does not decide if an old loan alone is a violation under 614.4361(a) (LLIM-F14).
- Add the Out of scope lines that the class 2 answers ask for, 12 CFR 615.5090 and 614.4360(e), and close those issue entries.

## Rules of this kind of step

- Orchestrator, 2026-12-12: `tests/test_llim_evaluator.py` (`test_the_catalog_follows_the_specification`) checks that the rule IDs and the cites of `compliance_common/templates/catalog/llim.yaml` follow the specification, and the gate of this step runs it. When you add a requirement, add its catalog entry in the tight form of `plans/archive/regaudit/reference/formats.md`, like the entries next to it. When you add, remove or change an authority, change the `cite` of that entry to match. Change nothing else in the catalog: the step `c01-catalog` does the rest.
- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".
- Suite convention S-1 (`plans/archive/regaudit/reference/owner-decisions.md`): the specification states the mapping from the rule outcomes to the classification, the status and the compliance result. A recorded failure is a violation only when the record shows that the duty exists. When a rule is `not_satisfied` and the rule or the fact that decides whether the regime covers the transaction is `unable_to_determine`, the compliance result is Potential Issue and the status is Unable To Determine, not Non-Compliant. If the specification states another mapping, change it and add an issue entry that names the old mapping. If the regime has no coverage rule, state that S-1 does not apply.
- Suite convention S-3: when each `not_satisfied` rule of a record has the basis `institution_policy` (mark P or S), the compliance result is Potential Issue, not Non-Compliant. Non-Compliant needs one `not_satisfied` rule with the basis `regulatory`. State this in the mapping. If the regime has no requirement with the mark P or S, state that S-3 does not apply.
- Distinct cites, for the whole specification (not only the requirements of this step): within one requirement, each authority has its own `cite`. When two quotes come from the same paragraph, add the point of each quote to its cite, for example "12 CFR 1024.17(c)(1)(i), cushion" and "12 CFR 1024.17(c)(1)(i), escrow shortage". Change only the cite, never the quote. The catalog step joins these cites, and the wording check rejects a repeated cite.

## Do not change

- Code, tests, the prompt, and the catalog except the rule above. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- Each quote is in a pinned file, and `check_regime_spec.py llim` passes.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
