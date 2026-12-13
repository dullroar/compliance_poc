---
id: s03-scope-and-terms
status: done
depends_on: [s02-open-condition]
touches:
  - specs/regimes/terr.md
  - specs/regimes/issues/terr.md
  - compliance_mcp/terr/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py terr && PYTHONPATH=tests python3 scripts/trace_spec.py terr --stage spec && python3 plans/archive/regaudit/tools/plan_tool.py check-conventions terr
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T21:36:41Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Leases, loan purchases, the limit of the notice, the result mapping and what the record names

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-terr/goal.md` and `plans/archive/regaudit-terr/plan.md`.
- `plans/archive/regaudit/reference/audits/terr.md`: the findings TERR-F02, TERR-F03, TERR-F05, TERR-F06, TERR-F07, TERR-F10, TERR-F12. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/terr.md` and `specs/regimes/issues/terr.md`.
- The pinned text in `compliance_mcp/terr/pack/sources/`. It is your only regulation text.

## Change

- Add to TERR-COVERAGE the `does_not_apply` case "the transaction is a lease", with a second authority that quotes the pinned 12 CFR 616.6200.
- Name loan purchases in the "Out of scope" line, with 12 CFR 614.4070(d).
- State that the date of the loan as the limit of the notice is a reading, not words of paragraph (b).
- State the mapping from the rule outcomes to the classification and the compliance result, as the specifications of `atr` and `mla` do.
- State what the record names. It names an institution only for a rule that applies. It names the institutions with an unrecorded or a planned notice or concurrence. It carries the finding of the lender that no institution is affected.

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

- The specification holds each of the five points, and each new sentence has an outcome that a test can state.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate parts, run one by one on 2026-12-12: `python3 scripts/check_regime_spec.py terr` ok (9 requirements); `PYTHONPATH=tests python3 scripts/trace_spec.py terr --stage spec` ok; `python3 plans/archive/regaudit/tools/plan_tool.py check-conventions terr` ok.
Revision stays 4: step s02 raised it. The pin of 616.6200 was already in the manifest. The evaluator code still gives Unable To Determine for unknown coverage with a failure: a later evaluator step must follow S-1 in "Result mapping".

## Resume notes

(none)
