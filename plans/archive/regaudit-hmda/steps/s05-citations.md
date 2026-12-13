---
id: s05-citations
status: done
depends_on: [s04-item-validity]
touches:
  - specs/regimes/hmda.md
  - specs/regimes/issues/hmda.md
  - compliance_mcp/hmda/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py hmda && PYTHONPATH=tests python3 scripts/trace_spec.py hmda --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T20:14:24Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Each cited paragraph is an authority of its rule, and appendix B is complete in HMDA-LAR-10

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hmda/goal.md` and `plans/archive/regaudit-hmda/plan.md`.
- `plans/archive/regaudit/reference/audits/hmda.md`: the findings HMDA-F07, HMDA-F08, HMDA-F13. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/hmda.md`, part "Known issues review", and `specs/regimes/issues/hmda.md`: the deferred issues "HMDA-LAR-10 appendix B duties not tested". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/hmda.md` and `specs/regimes/issues/hmda.md`.
- The pinned text in `compliance_mcp/hmda/pack/sources/`. It is your only regulation text.

## Change

- HMDA-COVERAGE gets the authorities 1003.3(c)(2), (c)(7) and (c)(12) with their own quotes; drop the mixed quote. HMDA-EXCL-TEMPORARY-FINANCING quotes the lead-in of 1003.3(c) or comment 3(c)(3)-1, not the words of (c)(4).
- HMDA-LAR-09 gets the authorities 1003.4(a)(9)(i), (a)(9)(ii)(B), 1003.2(c)(2) and 1003.2(g)(2). State that the institution is not a bank, savings association or credit union, so the deemed branch office of 1003.2(c)(2) counts for `property_in_msa_with_office`, and 1003.4(e) does not apply.
- HMDA-LAR-10 gets the authorities 1003.4(b)(1) and appendix B paragraphs 3, 9.iv and 9.v. State that an application by video is in person and one by facsimile is by mail (paragraph 3).
- HMDA-LAR-10 states the report for an absent co-applicant (appendix B paragraph 5) for each application mode. Paragraphs 12 and 13 stay open in the issue entry.
- HMDA-ACTION states that its date order is a consistency check that the specification derives (class 1 answer of "HMDA-ACTION date order").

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

- Each paragraph that the code cites in a message or a missing-fact reason of HMDA-COVERAGE, HMDA-LAR-09 and HMDA-LAR-10 is an authority of that rule.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- Gate: `python3 scripts/check_regime_spec.py hmda && PYTHONPATH=tests python3 scripts/trace_spec.py hmda --stage spec`
- Result: `ok hmda: 58 requirements` and `ok hmda: 58 requirements traced (stage spec)` (run as two commands).
- Date: 2026-12-12
- Not changed: `compliance_mcp/hmda/pack/manifest.yaml` (no change was needed). S-1 and S-3 mappings were not in the scope of this step.

## Resume notes

(none)
