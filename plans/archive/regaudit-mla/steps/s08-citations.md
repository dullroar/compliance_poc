---
id: s08-citations
status: done
depends_on: [s07-edge-cases]
touches:
  - specs/regimes/mla.md
  - specs/regimes/issues/mla.md
  - compliance_mcp/mla/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py mla && PYTHONPATH=tests python3 scripts/trace_spec.py mla --stage spec && python3 plans/archive/regaudit/tools/plan_tool.py check-conventions mla
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T01:36:21Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Each authority cites the paragraph of its quote, once

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-mla/goal.md` and `plans/archive/regaudit-mla/plan.md`.
- `plans/archive/regaudit/reference/audits/mla.md`: the findings MLA-F09, MLA-F11. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/mla.md` and `specs/regimes/issues/mla.md`.
- The pinned text in `compliance_mcp/mla/pack/sources/`. It is your only regulation text.

## Change

- Give each quote its own paragraph (232.5(b)(3)(i) and (ii); 232.8(a) once; 232.8(e) and 232.8(e)(1) to (3)). Remove the five parent authorities that MLA-F09 lists.
- Add 10 U.S.C. 987(e)(3) to MLA-PROHIBIT-ARBITRATION and MLA-PROHIBIT-NOTICE-PROVISIONS, and 987(i)(5)(A)(ii) and 987(h)(2)(D) to MLA-PROHIBIT-ROLLOVER.
- Add 10 U.S.C. 987(a) and 987(i)(3) to MLA-CHARGES-AGREED, and say that the rule follows the statute for a charge that is not in the MAPR. Use "authorized", not "permits".

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".
- Suite convention S-1 (`plans/archive/regaudit/reference/owner-decisions.md`): the specification states the mapping from the rule outcomes to the classification, the status and the compliance result. A recorded failure is a violation only when the record shows that the duty exists. When a rule is `not_satisfied` and the rule or the fact that decides whether the regime covers the transaction is `unable_to_determine`, the compliance result is Potential Issue and the status is Unable To Determine, not Non-Compliant. If the specification states another mapping, change it and add an issue entry that names the old mapping. If the regime has no coverage rule, state that S-1 does not apply.
- Suite convention S-3: when each `not_satisfied` rule of a record has the basis `institution_policy` (mark P or S), the compliance result is Potential Issue, not Non-Compliant. Non-Compliant needs one `not_satisfied` rule with the basis `regulatory`. State this in the mapping. If the regime has no requirement with the mark P or S, state that S-3 does not apply.
- Distinct cites, for the whole specification (not only the requirements of this step): within one requirement, each authority has its own `cite`. When two quotes come from the same paragraph, add the point of each quote to its cite, for example "12 CFR 1024.17(c)(1)(i), cushion" and "12 CFR 1024.17(c)(1)(i), escrow shortage". Change only the cite, never the quote. The catalog step joins these cites, and the wording check rejects a repeated cite.

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- The rule outcomes. This step changes authorities and words only.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py mla && PYTHONPATH=tests python3 scripts/trace_spec.py mla --stage spec && python3 plans/archive/regaudit/tools/plan_tool.py check-conventions mla`
Result: all three parts passed (23 requirements; no repeated cite; S-1 and S-3 stated). Date: 2026-12-12.
Note: the check-conventions part needed S-1 and S-3 lines in "Results". The specification now names both. The mapping did not change.

## Resume notes

(none)
