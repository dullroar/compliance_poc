---
id: s01-issues
status: done
depends_on: []
touches:
  - specs/regimes/mla.md
  - specs/regimes/issues/mla.md
  - compliance_mcp/mla/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py mla && PYTHONPATH=tests python3 scripts/trace_spec.py mla --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T01:25:04Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Record the decided questions and the audit answers in the issue file

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-mla/goal.md` and `plans/archive/regaudit-mla/plan.md`.
- `plans/archive/regaudit/reference/audits/mla.md`: the findings MLA-F02, MLA-F03, MLA-F04, MLA-F06, MLA-F11, MLA-F12, MLA-F14, MLA-F16. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/mla.md`, part "Known issues review", and `specs/regimes/issues/mla.md`: the deferred issues "Interpretations of the Department of Defense", "MLA-COVERAGE-EXCEPTION: purchase credit with other money", "MLA-PROHIBIT-ACCOUNT-ACCESS: exceptions that the statute does not have", "Regulation Z disclosures under 232.6(a)(2)", "New disclosures on a refinance or renewal". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/mla.md` and `specs/regimes/issues/mla.md`.
- The pinned text in `compliance_mcp/mla/pack/sources/`. It is your only regulation text.

## Change

- The operator pinned new regulation text for this regime (plan `regaudit`, step `a11-pin-sources`). Run `python3 plans/archive/regaudit/tools/fetch_sources.py manifest mla`: it adds each new source to `compliance_mcp/mla/pack/manifest.yaml`. Do not write a manifest entry or a source file by hand.
- If the command says that a source was not fetched, do not use that text: keep the more restrictive reading, and record the source and the open question in the issue file and under "Resume notes".
- Add one issue entry for each finding. For each answer in "Decisions" of `plans/archive/regaudit-mla/plan.md` that has a basis, the entry states the question, the decision, the basis with its URLs, and "decided by the plan author for the owner on 2026-12-11; counsel must confirm".
- The entry for MLA-F12 says that the decision narrows the owner direction of 2026-12-10, and names comments 3(a)-1 and 3(a)-3 of Supplement I to 12 CFR part 1026 (not pinned) with the URL of the basis. Change `specs/regimes/issues/mla.md` only.
- Set the three entries on the interpretations, purchase credit and account access to `open`, and name the steps `interpretations` and `access-and-terms`. Record that 85 FR 11842 withdrew answer 2 of 82 FR 58739, and that a search on 2026-12-11 found no later interpretive rule.
- Record the class 2 answers of "Known issues review" for the split word in the statute and for the paragraph reference in 232.3(g)(4), and close them. Record the class 2 answer for MLA-PROHIBIT-ROLLOVER; the step `citations` adds the authority.
- In "MLA-STATUS-NO-LOOKBACK: a failure on a loan that the regime does not cover", record the decision of question 2 with item 3 of MLA-F16: the rule does not run for a credit that a coverage rule removes.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The issue file has an entry for each finding of this step and for each decided question, and each of the five class 3 entries has a new status and the sentence of the audit.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- Gate: `python3 scripts/check_regime_spec.py mla` (ok, 22 requirements) and `PYTHONPATH=tests python3 scripts/trace_spec.py mla --stage spec` (ok, 22 traced). Run as two commands because the shell denied the combined `&&` line. Date: 2026-12-12.
- `fetch_sources.py manifest mla` added 5 sources. All were fetched.

## Resume notes

(none)
