---
gist: "Read me when: you are the owner and approve plan regaudit, or a step needs a decision of the owner or a default of the plan author (the suite conventions S-1 and S-2, the release version, the page limits)."
---

# Decisions for plan regaudit

The owner asked for the work on 2026-12-11 in one message. Part 1 holds what the owner said. Part 2 holds the defaults of the author: the owner can change each of them before the run starts. Part 3 holds the questions that only the owner can answer. The questions of one regime are in [open-questions.md](./open-questions.md).

## Part 1. Decided by the owner on 2026-12-11

1. **Audit each regime against its regulation**, with a frontier model, for completeness, accuracy of the implementation and language. A regime that passes gets a pull request with the text "Passed audit against regs by Fable 5.2 High." Result: no regime passed, so no such pull request exists.
2. **A series of plans:** one for each regime that needs work, and one for the overall changes, which also drives the others as a loop of loops.
3. **No local model in testing from now on.** The owner puts them back later. The repository memory is `memory/claude-only-testing.md`.
4. **Claude only.** Usage credits and budget are ample. Opus orchestrates Sonnet workers.
5. **Tighter narratives, first.** The loan-officer text is very tight: what to get and why. The examiner text has more detail, but it points to the regulation and does not explain it. The aim is both on a printed page. This work runs before the regime plans, updates the builder agent, gives each built agent a new version, and raises the release version by a full version.
6. **The audience is an examiner first.**

Decisions of earlier dates that still hold: the purpose of the repository and the exclusions (2026-12-09: no funds pricing, no loan servicing, no general ledger); the legal reading is not proven and the documents say so (2026-12-09); the regime decisions of 2026-12-10 that the issue files record.

## Part 2. Defaults of the author

7. **Suite convention S-1: a recorded failure in a file whose coverage is not determined is a Potential Issue.** When a rule finds a failure in the record, and the coverage rule of the regime is `unable_to_determine`, the classification is "Potential Issue" and the status is "Unable To Determine". It is not "Non-Compliant": the regime does not know that the duty applies. The finding line still shows the failure. **This reverses the method of two regimes:** `atr` (the method section of `specs/regimes/atr.md`, accepted on 2026-12-10) and `fcra` (an applied issue). The audits of `mla`, `respa` and `esign` asked for the same convention. The generator switch `SUITE_S1` in `tools/make_regime_plans.py` adds the convention to the last specification step and the last evaluator step of each regime plan. To reject it: set the switch to `False`, change the default of the questions that name S-1 in the inputs of `esign` and `fcra`, and run the generator.
8. **Suite convention S-2: a duty whose time limit has not passed is not a failure.** When the record lacks the act and the last day for the act is after the review date, the outcome is `unable_to_determine`, with the last day in the message. It is `not_satisfied` only after the last day. Six regimes report a failure too early today (`terr`, `brr`, `ecoa`, `elig`, `respa`, `hpml`), and their plans fix it. No owner decision of an earlier date is reversed.
9. **The forms and their limits** are in [formats.md](./formats.md): a rule message of at most 25 words; an examiner line of at most 60 words; 420 words of findings for a regime with 12 findings or fewer, 900 in each case; a loan-officer line of at most 30 words and a sheet of at most 250 words; both texts of a regime in 500 words for the sample loan. A page is a page for one regime. The report of a loan with 19 roles has more than one page. The owner can change a number in `formats.md` and in `tools/measure.py` before the run.
10. **A model writes only the examiner narrative of a regime** (at most 80 words). Code writes the findings and the loan-officer sheet. The catalog option `templates: model` is retired. Reason: the measured cost of the old design is in [why-so-long.md](./why-so-long.md), and a text that code writes cannot explain a regulation wrongly.
11. **The request guard has one bound again: 100 000 bytes for each role.** The bound of 250 000 bytes for the auditor is removed. The target for each request is 60 000 bytes.
12. **The release version.** The repository has no release version today: no tag, no release and no version file. The reading of the author: each built agent prompt and both builder prompts get the agent version 1.0.0 (step `z05-release-versions`), and the owner puts the tag `v1.0.0` on the merge commit. The evaluator versions and the pack versions follow their own changes, as `docs/design/versions-live-in-artifacts.md` says.
13. **The live check uses Claude Haiku 5.5 through the Anthropic API**, inside the budget of USD 20 that `AGENTS.md` sets (about USD 18.87 was open on 2026-12-11). The step stops if its reservation does not fit. A higher budget is a decision of the owner.
14. **A finding that reverses an owner decision, or that rests on text that is not regulation text, is not in a plan.** It is an owner question with the default "not in this plan", and the issue file of the regime records it. The main ones are in part 3.
15. **Official interpretations are pinned where a result depends on them.** Supplement I to 12 CFR part 1002 (`vmi`), part 1003 (`hmda`) and part 1026 (`hpml`, `trid`). Each is a large file, and the supplement of part 1026 is in two packs. The operator can waive one (step `a11-pin-sources`).
16. **The cross-regime auditor runs after the regimes** (stage 2 of the series), because its rules read their results.
17. **The plan folders stay apart.** One folder for each regime plan, so that the driver can run each as a plan. Archive the 20 folders together after the run.

## Part 3. Questions for the owner

Each has a default, and the run builds the default. An answer before the run changes an input file and needs the generator. An answer after the run is a small plan.

1. **Convention S-1** (item 7). It changes what an examiner sees for the regimes `atr` and `fcra`.
2. **The amounts of the qualified mortgage rules for 2026** (`atr`, finding ATR-F05). The audit reads the pack amounts as the base amounts of the regulation, not the adjusted amounts of the official interpretation for 2026. The fix reverses the owner decision of 2026-12-10 on those amounts. Default: not in the plan.
3. **A natural person with an agricultural loan as a consumer** (`esign`, finding ESIGN-F01). The audit reads the consumer definition of the E-SIGN Act as "personal, family, or household purposes" only. The present rule follows an owner decision. Default: not in the plan.
4. **The definitions of young, beginning and small** (`ybs`, five findings). The audit rests on guidance of the Farm Credit Administration (a bookletter and a list of questions and answers), not on regulation text, and reverses owner decisions of 2026-12-10. Default: not in the plan.
5. **The interpretive rules of the Department of Defense** (`mla`, findings MLA-F02 and MLA-F06). They are not in the Code of Federal Regulations text that the pack pins. Default: not in the plan.
6. **A pack value type for a number that the regulation sets** (`ecoa` finding F18, `hvcre` finding F15). The pack schema calls each number `institution_policy`. Default: the regime plan records the issue, and step `z03-spec-revision` writes the question into the specification index.
7. **Checks across regimes that no plan builds.** The audits named facts that two regimes hold and that can differ: the farmer fact of `elig` and `hvcre`; the producer fact of `ybs` and `elig`; the Regulation Z exemption of `mla` and the coverage of the Regulation Z regimes; electronic delivery in `trid` and consent in `esign`; the community property convention of `ecoa` and `vmi`. The plan of the auditor builds the one that its audit found (the higher-priced flag of `atr` against the rate facts). Default for the others: `docs/audit-2026-12.md` lists them as open.
8. **The loan origination proof of concept.** The request said "each of them". The author read it as each regime of this repository. `reg-driven-los-poc` was not audited: it has a plan of 68 steps that has not run, and an audit before that run would describe code that the plan replaces.
