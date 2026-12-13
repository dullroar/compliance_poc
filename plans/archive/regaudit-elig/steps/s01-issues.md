---
id: s01-issues
status: done
depends_on: []
touches:
  - specs/regimes/elig.md
  - specs/regimes/issues/elig.md
  - compliance_mcp/elig/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py elig && PYTHONPATH=tests python3 scripts/trace_spec.py elig --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T22:29:39Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Record each decided question in the issue file

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-elig/goal.md` and `plans/archive/regaudit-elig/plan.md`.
- `plans/archive/regaudit/reference/audits/elig.md`: the findings ELIG-F02, ELIG-F04, ELIG-F06, ELIG-F07, ELIG-F14, ELIG-F15, ELIG-F19, ELIG-F23. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/elig.md` and `specs/regimes/issues/elig.md`.
- The pinned text in `compliance_mcp/elig/pack/sources/`. It is your only regulation text.

## Change

- The operator pinned new regulation text for this regime (plan `regaudit`, step `a11-pin-sources`). Run `python3 plans/archive/regaudit/tools/fetch_sources.py manifest elig`: it adds each new source to `compliance_mcp/elig/pack/manifest.yaml`. Do not write a manifest entry or a source file by hand.
- If the command says that a source was not fetched, do not use that text: keep the more restrictive reading, and record the source and the open question in the issue file and under "Resume notes".
- Write one issue entry for each of the questions 1 to 7 and 9 of `plan.md`: the question, the decision, the basis with each URL, and "decided by the plan author for the owner on 2026-12-11; counsel must confirm". Change `specs/regimes/issues/elig.md` only.
- No decision reverses an owner decision of 2026-12-10. The entry of question 4 says that `review_required` replaces the earlier reading `not_satisfied`. Name the FCA guidance that the plan author did not fetch (questions 4 and 9) as open for counsel.
- The entry of question 1 records the decision on a farm-related service business (no guard) and the entry of question 2 the reading of "the time a loan is made". Update the existing entries of the same matter; do not write a second entry.
- Add the question of ELIG-F15 to the entry "Citations in code-written wording with no authority".
- Close the entries `ELIG-PM-ELIGIBILITY and the word "or" after path 4`, "ELIG-RURAL-ONE-HOME and a refinance" and "ELIG-SERVICE-LIMIT with no fact about section 1.7(a)" with the answer of part "Known issues review" of the report. Mark that counsel confirms it.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The issue file has an entry with a decision, a basis and the counsel line for each of the questions 1 to 7 and 9, and the three class 2 entries are closed.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py elig && PYTHONPATH=tests python3 scripts/trace_spec.py elig --stage spec`
Result (run as two commands): `ok elig: 22 requirements` and `ok elig: 22 requirements traced (stage spec)`. Date: 2026-12-12.
The manifest command added 10 sources; none was reported as not fetched.

## Resume notes

- The pinned 62 FR 4429 file is binary to grep. The quote "will continue to govern the scope of financing for both agricultural..." wraps over lines, so I only checked its first words. The other quotes of the entries come from the plan decisions.
- Open for counsel (recorded in the issue file): FCA Examination Bulletin FCA 2006-2 (question 4), the FCA informational memorandum on moderately priced rural housing (question 9), and the subpart B text of part 613 (question 3, not pinned).
- `Status: open` marks the entries that later steps build: questions 1 to 7 and 9, except that the three class 2 entries are `applied`.
