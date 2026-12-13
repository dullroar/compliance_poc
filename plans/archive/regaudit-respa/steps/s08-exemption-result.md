---
id: s08-exemption-result
status: done
depends_on: [s07-coverage-result]
touches:
  - specs/regimes/respa.md
  - specs/regimes/issues/respa.md
  - compliance_mcp/respa/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py respa && PYTHONPATH=tests python3 scripts/trace_spec.py respa --stage spec && python3 plans/archive/regaudit/tools/plan_tool.py check-conventions respa
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T00:51:52Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# A failed condition of the affiliated business exemption is the loss of the exemption, and the result follows 12 CFR 1024.14

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-respa/goal.md` and `plans/archive/regaudit-respa/plan.md`.
- `plans/archive/regaudit/reference/audits/respa.md`: the findings RESPA-F18. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/respa.md` and `specs/regimes/issues/respa.md`.
- The pinned text in `compliance_mcp/respa/pack/sources/`. It is your only regulation text.

## Change

- Add the first sentence of 12 CFR 1024.15(b) as an authority of the five RESPA-AFBA rules (DISCLOSURE, DISCLOSURE-CONTENT, DISCLOSURE-TIMING, REQUIRED-USE, RETURN). State in each that `not_satisfied` means that the arrangement has no exemption. Quote "so long as" of 12 U.S.C. 2607(c)(4) in RESPA-AFBA-DISCLOSURE.
- In "Classification and result": a `not_satisfied` RESPA-AFBA-DISCLOSURE, -DISCLOSURE-CONTENT, -DISCLOSURE-TIMING or -REQUIRED-USE gives Non-Compliant only when `affiliated_business.payments` records a thing of value that 1024.14(g) does not list (kind `return_on_ownership_or_franchise` or `other`), or when another rule is `not_satisfied`.
- With a recorded list that has no such thing of value: Potential Issue, status Review Required. With no recorded list: Potential Issue, never Compliant. A `not_satisfied` RESPA-AFBA-RETURN gives Non-Compliant, because it records a thing of value with no exemption.
- In the same section, quote 12 CFR 1024.14(b), (d) ("increased equity in a parent or subsidiary entity") and (e), and say that a reviewer confirms that no thing of value goes to the person who refers when the list is empty.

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
- The outcomes of the five RESPA-AFBA rules. Only the result mapping and the prose change in this step.
- A file outside `touches`. The gate command.

## Done when

- The section "Classification and result" states the result and the status for a failed condition with a thing of value, with an empty list and with no recorded list.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- Gate: `python3 scripts/check_regime_spec.py respa && PYTHONPATH=tests python3 scripts/trace_spec.py respa --stage spec && python3 plans/archive/regaudit/tools/plan_tool.py check-conventions respa`
- Result (2026-12-12): each of the three commands passed, run one by one. `scripts/check_context.py` also passed.
- Also changed: 29 repeated cites now have a point, so that `check-conventions` passes for the whole specification.

## Resume notes

(none)
