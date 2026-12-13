---
id: s06-inquiry-decisions
status: done
depends_on: [s05-authorities]
touches:
  - specs/regimes/vmi.md
  - specs/regimes/issues/vmi.md
  - compliance_mcp/vmi/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py vmi && PYTHONPATH=tests python3 scripts/trace_spec.py vmi --stage spec && python3 plans/archive/regaudit/tools/plan_tool.py check-conventions vmi
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T21:22:47Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The self-test disclosure has a rule, and each permitted inquiry about marital status uses the three terms

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-vmi/goal.md` and `plans/archive/regaudit-vmi/plan.md`.
- `plans/archive/regaudit/reference/audits/vmi.md`: the findings VMI-F08, VMI-F18. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/vmi.md` and `specs/regimes/issues/vmi.md`.
- The pinned text in `compliance_mcp/vmi/pack/sources/`. It is your only regulation text.

## Change

- Add VMI-SELF-TEST-DISCLOSURE: basis regulatory, mark V, cite 12 CFR 1002.5(b)(1), quote from "A creditor that makes such an inquiry shall disclose" to the end of (iv). It applies when VMI-INQUIRY-LIMIT applies and the case records `inquiry_permissions.self_test` as true.
- Its fact is `inquiry_permissions.self_test_disclosure_given`: true gives `satisfied`, false gives `not_satisfied`, not recorded gives `unable_to_determine` with that missing fact. A failed rule gives "Prohibited Information Request". Add the rule to the lists of section "Scope".
- VMI-MARITAL-TERMS also applies when the application is individual unsecured credit and the case records `community_property` as true. The outcomes stay: other terms give `not_satisfied`, and terms that are not recorded give `unable_to_determine`.
- State in VMI-MARITAL-TERMS that this is the more restrictive reading: the text states the three terms for other credit only. Add an authority that quotes sentence 1 of 12 CFR 1002.2(u).
- When `community_property` is false or not recorded for individual unsecured credit, VMI-MARITAL-TERMS does not run. VMI-PROHIBITED gives the result (`not_satisfied` or `unable_to_determine`), so the record is never a pass.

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
- The outcome `review_required` of VMI-INQUIRY-LIMIT for a claimed self-test. The reading of ECOA-MARITAL-INQUIRY belongs to the plan of the regime `ecoa`.
- A file outside `touches`. The gate command.

## Done when

- VMI-SELF-TEST-DISCLOSURE and VMI-MARITAL-TERMS each state an outcome for true, false and not recorded that a test can state.
- `python3 scripts/check_regime_spec.py vmi` finds the quotes of 1002.5(b)(1) and 1002.2(u) in pinned files.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py vmi && PYTHONPATH=tests python3 scripts/trace_spec.py vmi --stage spec && python3 plans/archive/regaudit/tools/plan_tool.py check-conventions vmi`. Result: each check printed ok (16 requirements). Date: 2026-12-12.
The manifest already pins 12 CFR 1002.2 and 1002.5, so it needed no change. S-1 and S-3 mappings were already stated.

## Resume notes

(none)
