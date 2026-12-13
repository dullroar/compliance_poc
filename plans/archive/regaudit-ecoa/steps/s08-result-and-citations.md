---
id: s08-result-and-citations
status: done
depends_on: [s07-notice-content]
touches:
  - specs/regimes/ecoa.md
  - specs/regimes/issues/ecoa.md
  - compliance_mcp/ecoa/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py ecoa && PYTHONPATH=tests python3 scripts/trace_spec.py ecoa --stage spec && python3 plans/archive/regaudit/tools/plan_tool.py check-conventions ecoa
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T20:52:46Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The classification is specified, each cite has one authority, and the out-of-scope line names the sections that are not tested

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-ecoa/goal.md` and `plans/archive/regaudit-ecoa/plan.md`.
- `plans/archive/regaudit/reference/audits/ecoa.md`: the findings ECOA-F09, ECOA-F13, ECOA-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/ecoa.md` and `specs/regimes/issues/ecoa.md`.
- The pinned text in `compliance_mcp/ecoa/pack/sources/`. It is your only regulation text.

## Change

- Add a section "Classification and result" - the mapping from the decision type and ECOA-ADVERSE-ACTION to `final_classification`, the rule for `determination_status`, and the mapping to `compliance_result`. A counteroffer with `applies` gets "Adverse Action Notice Required".
- Give one authority to each cite. Join the two quotes of 1002.5(d)(1). Replace each parent cite with its child paragraph. Add 1002.9(a)(2)(i) to ECOA-REASONS-SPECIFIC, 1002.9(c)(1) to ECOA-NOTICE-CONTENT, and 1002.2(c)(2)(iv) and (v) to ECOA-NOTICE-TIMING.
- The `does_not_apply` outcome of ECOA-NOTICE-TIMING for an express withdrawal gets the quote of comment 9-2 of Supplement I ("When an applicant expressly withdraws a credit application ..."). Do not use 1002.9(e) for this outcome.
- In "Out of scope", name 1002.4(d), 1002.12, 1002.14 and Appendix A in the line about other sections of part 1002 (ECOA-F15). The line says that the pack pins the comments on 1002.9 of Supplement I and no other comment.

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
- A file outside `touches`. The gate command.

## Done when

- Each requirement has each cite once, and the classification of probes P3 and P17 is stated.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py ecoa && PYTHONPATH=tests python3 scripts/trace_spec.py ecoa --stage spec && python3 plans/archive/regaudit/tools/plan_tool.py check-conventions ecoa`
Result: all three parts passed (10 requirements; no repeated cite; S-1 and S-3 stated). Date: 2026-12-12.
Files: `specs/regimes/ecoa.md`, `specs/regimes/issues/ecoa.md`. The manifest needed no change: the Supplement I excerpt already holds comment 9-2.

## Resume notes

(none)
