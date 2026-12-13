---
gist: "Read me when: you audit a regime against its regulation, review an audit report, act on an audit finding, or want to know which defects the checkers do not find."
---

# Regulation audit: what worked and what it found

- 2026-12-11 — A frontier model (Claude Fable 5.2, high effort) audited each of the 18 regimes and the cross-regime auditor against the pinned regulation text. No regime passed. The 19 reports hold 65 wrong answers, 65 gaps and 146 wording or citation findings. The reports, the brief and the plans that act on them are in the plan folder `plans/archive/regaudit/` (under `plans/archive/regaudit/` after the run). The summary for an examiner is `docs/audit-2026-12.md`.
- **Passing checks did not mean a correct regime.** Each regime passed `check_regime_spec.py` and `trace_spec.py` before the audit. The mark V proves that a quote is in the pinned text. The trace proves that each outcome has a test. Neither proves that the rule reads the paragraph correctly, that the specification holds each duty, or that a deferred issue is harmless. Five deferred HMDA issues were wrong answers.
- **The method that worked.** One agent for one regime. It reads the pinned text first and lists each duty and each exception, before it reads the specification. Then it compares the specification, the issue file, the rules, the tests, the catalog and the prompt. For each suspected wrong answer it runs a probe: a small case through the evaluator, with the input and the output in the report. A finding with a probe or a quote is "confirmed". A finding without one is "likely". The brief is `plans/archive/regaudit/reference/audit-brief.md`.
- **Defects that repeated. Look for these first.**
  1. A duty whose time limit has not passed is reported as a failure (six regimes).
  2. A recorded failure gives Non-Compliant when the regime does not know that it covers the transaction.
  3. A condition or an exception is in the pinned text, and no rule reads it (a failed reclassification condition gave Compliant; a file total over a limit gave Compliant).
  4. The text that changes the reading is not pinned: a definitions section, the statute, or the official interpretation (Supplement I). A regime that puts the official interpretation out of scope can give a wrong answer.
  5. A number is the base amount of the regulation, and an official interpretation adjusts it each year.
  6. A failed institution policy rule (mark P or S) gives Non-Compliant. An examiner reads Non-Compliant as a breach of the regulation.
  7. One fixed message for each rule. The message states the rule and not what the record shows, so each finding repeats the requirement. Ten regimes.
  8. A finding of two regimes about the same fact, with no check that the two cases agree.
- **Facts that cost time.**
  - `scripts/trace_spec.py <key>` fails with an import error unless `PYTHONPATH=tests` is set. Each audit agent found this again.
  - The eCFR service answered 503 and 429 during the audit. A failed fetch does not show that a pin is old. Try again later, and say in the report what was not confirmed.
  - Many audit agents share one working tree. An audit agent writes only in a scratch folder and runs no git command that changes state.
  - A report of 40 to 60 KB for each regime is too much for one worker step. A small plan input for each regime sorts the findings into steps, and the step tells the worker to read the named findings in the report.
- **An audit report is the reading of a model.** No lawyer reviewed it. Verify a finding in the pinned text before you change a specification. When a finding rests on text that is not pinned, pin the text first.
- The suite conventions that came from the audit (S-1 to S-4: coverage not determined, time limit not passed, policy-only failure, the type of a value file) are in `docs/regimes.md`, part "Suite conventions" (the decisions are in `plans/archive/regaudit/reference/owner-decisions.md`, under `plans/archive/regaudit/` after the run).
- **How the open questions were decided (2026-12-11).** The owner gave them to the plan author. One agent for each regime read primary sources and wrote the answer, each source with its URL and what it says, and a confidence into the plan input of the regime. What made the answers usable:
  - Guidance of an agency (an FCA bookletter, a page of questions and answers, an informational memorandum) is not a regulation. A rule that follows it is institution policy with the mark P. A final rule preamble can say this in words ("is not defined in regulatory text", for the YBS definitions).
  - The statute often answers a question that the regulation leaves open (12 U.S.C. 2607 for RESPA, 15 U.S.C. 7006 for E-SIGN, 10 U.S.C. 987 for the MLA). Pin the statute section.
  - When the sources are silent, the answer is the more restrictive reading or `review_required`, not a pass and not "Not Covered".
  - Nine owner decisions of 2026-12-10 and one applied reading were replaced, most because the text that decides them was not pinned on that date. The table is in `plans/archive/regaudit/reference/owner-decisions.md`, part 3 (under `plans/archive/regaudit/` after the run).
  - An agent that decides must read its input file from disk again after a pause, and the plan author commits each result when it arrives. The agents stopped two times at a usage limit.
- **A generator must remove what it no longer gives.** The driver runs each file in `steps/`. When a decision renamed or removed a step, the old step file stayed until `make_regime_plans.py` learned to remove it (72 files). Its `--check` now fails on such a file.
