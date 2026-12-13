---
id: s01-issues
status: done
depends_on: []
touches:
  - specs/regimes/ybs.md
  - specs/regimes/issues/ybs.md
  - compliance_mcp/ybs/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py ybs && PYTHONPATH=tests python3 scripts/trace_spec.py ybs --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T15:29:33Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Record each decided question, its basis and the open points for counsel in the issue file

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-ybs/goal.md` and `plans/archive/regaudit-ybs/plan.md`.
- `plans/archive/regaudit/reference/audits/ybs.md`: the findings YBS-F01, YBS-F02, YBS-F03, YBS-F04, YBS-F05, YBS-F06, YBS-F07, YBS-F10. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/ybs.md` and `specs/regimes/issues/ybs.md`.
- The pinned text in `compliance_mcp/ybs/pack/sources/`. It is your only regulation text.

## Change

- The operator pinned new regulation text for this regime (plan `regaudit`, step `a11-pin-sources`). Run `python3 plans/archive/regaudit/tools/fetch_sources.py manifest ybs`: it adds each new source to `compliance_mcp/ybs/pack/manifest.yaml`. Do not write a manifest entry or a source file by hand.
- If the command says that a source was not fetched, do not use that text: keep the more restrictive reading, and record the source and the open question in the issue file and under "Resume notes".
- Add one issue entry with the status `open` for each of YBS-F01 to YBS-F05: the question, the decision (`plans/archive/regaudit-ybs/plan.md`, part "Decisions", questions 1 and 2), the probe results and the fixtures that change.
- Each entry names its basis: FCA Bookletter BL-040 (revised), 2023-12-29, `https://ww3.fca.gov/readingrm/Handbook/FCA%20Bookletters/BL-040%20REVISED.pdf` (a PDF, not pinned; sha256 in the report), and the pinned FCA FAQ page (PDF dated 2025-08-21), with the URLs of the plan.
- Each entry of a decided question says "decided by the plan author for the owner on 2026-12-11; counsel must confirm". The entries of YBS-F01 to YBS-F05 and the two old entries with a decision of 2026-12-10 say that the new decision reverses it.
- Update "YBS-PERSON-*-PRODUCER meaning of producer" with the decision of question 5 and "YBS different results for requested subjects" with the decision of question 6, each with its basis. Add entries for YBS-F07 ("Compliant") and YBS-F10 ("Not Eligible").
- For counsel: the institution defines "closely held" and "material ownership interest"; no threshold record before 2024-01-01; the FAQ applies from 2026-01-01. Set "YBS entity kind not recorded" and "YBS entity mixed outcomes" to `open`. Record the class 2 answer of "YBS covered credit and territory".

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The issue file has an entry for each of the owner questions 1, 2, 5 and 6 with the decision, the URLs of its basis and the sentence for counsel.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py ybs && PYTHONPATH=tests python3 scripts/trace_spec.py ybs --stage spec`
Result: both commands print "ok" (9 requirements). Date: 2026-12-12.

## Resume notes

- The command `fetch_sources.py manifest ybs` added both sources (`fca-ybs-faq`, `ecfr-12-cfr-613-3000-2026-12-10`). The FAQ quotes that the issue entries use are in the pinned page.
- The bookletter BL-040 is a PDF and is not pinned. The issue entries cite it by URL and say so.
- This step changed the issue file and the manifest only. It did not change `specs/regimes/ybs.md`, so `revision` is still 2. The first step that changes the specification (`s02-fca-definitions`) raises it.
