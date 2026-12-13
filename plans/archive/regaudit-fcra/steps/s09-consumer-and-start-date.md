---
id: s09-consumer-and-start-date
status: done
depends_on: [s08-scope-and-cites]
touches:
  - specs/regimes/fcra.md
  - specs/regimes/issues/fcra.md
  - compliance_mcp/fcra/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py fcra && PYTHONPATH=tests python3 scripts/trace_spec.py fcra --stage spec && python3 plans/archive/regaudit/tools/plan_tool.py check-conventions fcra
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T02:08:37Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The Scope quotes the definitions of consumer and adverse action and gives the date from which the pinned text is in force

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-fcra/goal.md` and `plans/archive/regaudit-fcra/plan.md`.
- `plans/archive/regaudit/reference/audits/fcra.md`: the findings FCRA-F15, FCRA-F17. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/fcra.md` and `specs/regimes/issues/fcra.md`.
- The pinned text in `compliance_mcp/fcra/pack/sources/`. It is your only regulation text.

## Change

- Add to FCRA-COVERAGE-ADVERSE-ACTION authorities with quotes of 15 U.S.C. 1681a(c), 1681a(k)(1)(A), 15 U.S.C. 1691(d)(6) and 12 CFR 1002.2(c)(1)(i). In "Scope", put each classification of the institution next to the paragraph that supports it.
- In "Scope", quote 15 U.S.C. 1681a(k)(1)(B)(iv) and say that the institution reads it as the clause for transactions other than credit. Name this as a policy of the institution, with the staff report of decision 7, its date and its URL.
- In "Scope", say that credit on less favorable terms that the consumer accepts is not adverse action and that the risk-based pricing rules cover it. Cite "75 FR 2724, at 2730" and 12 CFR 1002.2(c)(1)(i).
- In "Scope", the pack values apply from 2011-12-30, the effective date of 76 FR 79308 (decision 5); the date is not made up. When the review date or the decision date is before it, a rule that reads a pack value is `unable_to_determine`.
- Set the issue entry "Start date of the pack values" to applied with decision 5, and update "Definitions that the pack does not pin".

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
- The outcomes of FCRA-COVERAGE-ADVERSE-ACTION. The case still records `applicant_is_consumer` and `action_is_adverse`.
- A file outside `touches`. The gate command.

## Done when

- The section "Scope" holds no sentence that says that the start date is made up, and `scripts/check_regime_spec.py fcra` finds each new quote.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py fcra && PYTHONPATH=tests python3 scripts/trace_spec.py fcra --stage spec && python3 plans/archive/regaudit/tools/plan_tool.py check-conventions fcra`
Result: each of the three commands exits 0 (run as separate commands). Date: 2026-12-12.
Also done: the cites that repeated in one requirement now have a point each, and "Scope" states that S-3 does not apply (no requirement has the mark P or S). `revision` is not raised: this is not the first specification step.

## Resume notes

(none)
