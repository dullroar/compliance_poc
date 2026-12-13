---
id: s01-issues
status: done
depends_on: []
touches:
  - specs/regimes/cev.md
  - specs/regimes/issues/cev.md
  - compliance_mcp/cev/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py cev && PYTHONPATH=tests python3 scripts/trace_spec.py cev --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T23:00:04Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Record the open questions and the decided questions in the issue file

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-cev/goal.md` and `plans/archive/regaudit-cev/plan.md`.
- `plans/archive/regaudit/reference/audits/cev.md`: the findings CEV-F01, CEV-F02, CEV-F05, CEV-F09, CEV-F11, CEV-F14. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/cev.md` and `specs/regimes/issues/cev.md`.
- The pinned text in `compliance_mcp/cev/pack/sources/`. It is your only regulation text.

## Change

- The operator pinned new regulation text for this regime (plan `regaudit`, step `a11-pin-sources`). Run `python3 plans/archive/regaudit/tools/fetch_sources.py manifest cev`: it adds each new source to `compliance_mcp/cev/pack/manifest.yaml`. Do not write a manifest entry or a source file by hand.
- If the command says that a source was not fetched, do not use that text: keep the more restrictive reading, and record the source and the open question in the issue file and under "Resume notes".
- Add one issue entry for each of: 614.4255(b) against (c) (CEV-F01); the abundance of caution facts (CEV-F02); leases of real property and pools of loans (CEV-F05); items 2 and 3 of CEV-F09; the business loan (CEV-F11). Change `specs/regimes/issues/cev.md` only.
- The owner questions 1, 3, 7 and 8 of `plan.md` have a basis. Each of their entries gives the question, the decision, the basis with each URL, and the words "decided by the plan author for the owner on 2026-12-11; counsel must confirm".
- Question 8 (CEV-F14 item 9): change the entry "CEV-APPRAISAL-REQUIRED thresholds before the pinned text". The decision is now the start date 1995-01-04. The entry says that this reverses the owner decision of 2026-12-10 (start date 2010-06-24).
- Name the guidance that the pack does not pin, with date and URL as `plan.md` gives them: the FCA proposed rule 86 FR 27308 (2021-05-20), the FCA questions on collateral evaluations (page updated 2026-03-05) and their attachment 2.
- Close the entries "No consumer purpose exemption" (keep only the question of CEV-F11), "CEV-OFFICER-ROLE" (618.8430 is now pinned) and "Staff evaluator of another institution as fee appraiser", with the answers of part "Known issues review". Mark that counsel confirms each.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The issue file has an entry for each of CEV-F01, CEV-F02, CEV-F05, CEV-F09 (items 2 and 3) and CEV-F11, and the three class 2 entries are closed.
- The entries of the questions 1, 3, 7 and 8 name each URL of the basis, and the entry of question 8 names the reversed decision.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py cev && PYTHONPATH=tests python3 scripts/trace_spec.py cev --stage spec`
Result on 2026-12-12: `ok cev: 24 requirements`, then `ok cev: 24 requirements traced (stage spec)`.
Manifest: `fetch_sources.py manifest cev` added 4 sources (614.4267, 618.8430, 59 FR 46725, 60 FR 2683). All were fetched.

## Resume notes

- No source was missing. No difference between the audit and the pinned text blocked a change.
- Sources (3) and (4) of questions 3, 7 and 8 and sources (3) and (4) of question 1 are not pinned. The entries say so.
- `specs/regimes/cev.md` is not changed and `revision` is not raised. A later specification step does both.
- `specs/regimes/README.md` holds the count of deferred issues for `cev`. It is outside `touches`. The closing steps must update it.
