---
gist: "Read me when: a step of plan regaudit or of a regime plan needs a decision of the owner or of the plan author: the suite conventions S-1 to S-4, the release version, the page limits, or how an open question was decided."
---

# Decisions for plan regaudit

The owner asked for the work on 2026-12-11 in one message, read the defaults and the questions of the plan author, and answered on the same day. Part 1 holds what the owner said. Part 2 holds the defaults of the author that the owner accepted. Part 3 holds the questions that the owner gave to the plan author, with the answers. The answers for one regime are in [regime-decisions.md](./regime-decisions.md).

No lawyer reviewed an answer in this file or in `regime-decisions.md`. The owner is not a lawyer, and the plan author is a model. Each answer is a reading that counsel must confirm. The documents of the repository say this plainly.

## Part 1. Decided by the owner on 2026-12-11

### The request

1. **Audit each regime against its regulation**, with a frontier model, for completeness, accuracy of the implementation and language. A regime that passes gets a pull request with the text "Passed audit against regs by Fable 5.2 High." Result: no regime passed, so no such pull request exists.
2. **A series of plans:** one for each regime that needs work, and one for the overall changes, which also drives the others as a loop of loops.
3. **No local model in testing from now on.** The owner puts them back later. The repository memory is `memory/claude-only-testing.md`.
4. **Claude only.** Usage credits and budget are ample. Opus orchestrates Sonnet workers.
5. **Tighter narratives, first.** The loan-officer text is very tight: what to get and why. The examiner text has more detail, but it points to the regulation and does not explain it. The aim is both on a printed page. This work runs before the regime plans, updates the builder agent, gives each built agent a new version, and raises the release version by a full version.
6. **The audience is an examiner first.**

Decisions of earlier dates that still hold: the purpose of the repository and the exclusions (2026-12-09: no funds pricing, no loan servicing, no general ledger); the legal reading is not proven and the documents say so (2026-12-09); the regime decisions of 2026-12-10 that the issue files record.

### The answer to the defaults and the questions (the same day)

7. **Each default of the plan author is accepted.** "Per both the owner-decisions.md and open-questions.md, I accept your recommendations."
8. **The plan author decides each question that was left open.** "For those left open, do your best based on your understanding of the regs, interpretations from trusted sources (Federal sites, legal review sites, Farm Credit organization sites - both the FCA but others - the FCC, the ACAs, the FCBs and ACBs, etc.) I could do no better." Such a decision can replace an owner decision of 2026-12-10 when the sources support it.
9. **The loan origination proof of concept is left alone for now.** A plan is active there. Its audit comes in a later session.
10. **The memories of the repository are brought up to date first**, so that the orchestrator of this plan starts with them. Done before this plan was merged.

## Part 2. Defaults of the author, accepted by the owner on 2026-12-11

11. **Suite convention S-1: a recorded failure in a file whose coverage is not determined is a Potential Issue.** When a rule finds a failure in the record, and the coverage rule of the regime is `unable_to_determine`, the classification is "Potential Issue" and the status is "Unable To Determine". It is not "Non-Compliant": the regime does not know that the duty applies. The finding line still shows the failure. **This reverses the method of two regimes:** `atr` (the method section of `specs/regimes/atr.md`, accepted on 2026-12-10) and `fcra` (an applied issue). The audits of `mla`, `respa` and `esign` asked for the same convention. The generator switch `SUITE_S1` in `tools/make_regime_plans.py` adds the convention to the last specification step and the last evaluator step of each regime plan.
12. **Suite convention S-2: a duty whose time limit has not passed is not a failure.** When the record lacks the act and the last day for the act is after the review date, the outcome is `unable_to_determine`, with the last day in the message. It is `not_satisfied` only after the last day. Six regimes report a failure too early today (`terr`, `brr`, `ecoa`, `elig`, `respa`, `hpml`), and their plans fix it. No owner decision of an earlier date is reversed.
13. **The forms and their limits** are in [formats.md](./formats.md): a rule message of at most 25 words; an examiner line of at most 60 words; 420 words of findings for a regime with 12 findings or fewer, 900 in each case; a loan-officer line of at most 30 words and a sheet of at most 250 words; both texts of a regime in 500 words for the sample loan. A page is a page for one regime. The report of a loan with 19 roles has more than one page. 
14. **A model writes only the examiner narrative of a regime** (at most 80 words). Code writes the findings and the loan-officer sheet. The catalog option `templates: model` is retired. Reason: the measured cost of the old design is in [why-so-long.md](./why-so-long.md), and a text that code writes cannot explain a regulation wrongly.
15. **The request guard has one bound again: 100 000 bytes for each role.** The bound of 250 000 bytes for the auditor is removed. The target for each request is 60 000 bytes.
16. **The release version.** The repository has no release version today: no tag, no release and no version file. The reading of the author: each built agent prompt and both builder prompts get the agent version 1.0.0 (step `z05-release-versions`), and the owner puts the tag `v1.0.0` on the merge commit. The evaluator versions and the pack versions follow their own changes, as `docs/design/versions-live-in-artifacts.md` says.
17. **The live check uses Claude Haiku 5.5 through the Anthropic API**, inside the budget of USD 20 that `AGENTS.md` sets (about USD 18.87 was open on 2026-12-11). The step stops if its reservation does not fit. A higher budget is a decision of the owner.
18. **Official interpretations are pinned where a result depends on them.** Supplement I to 12 CFR part 1002 (`vmi`), part 1003 (`hmda`) and part 1026 (`hpml`, `trid`). Each is a large file, and the supplement of part 1026 is in two packs. The operator can waive one (step `a11-pin-sources`).
19. **The cross-regime auditor runs after the regimes** (stage 2 of the series), because its rules read their results.
20. **The plan folders stay apart.** One folder for each regime plan, so that the driver can run each as a plan. Archive the 20 folders together after the run.

## Part 3. PENDING
