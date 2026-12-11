---
id: r02-decide-new-regimes
status: done
depends_on: [e02-spec-revision]
touches:
  - specs/regimes/*
  - compliance_mcp/*
  - compliance_common/templates/catalog/*
  - tests/*
lane: none
gate: python3 plans/reg-driven-regimes/tools/plan_tool.py check-group all && python3 plans/reg-driven-regimes/tools/plan_tool.py check-install && python3 plans/reg-driven-regimes/tools/plan_tool.py suite
requirements: [R1, R2, R10]
claimed_by: claude sonnet
claimed_at: "2026-12-10T19:48:44Z"
evidence: gate passed 2026-12-10 (driver-verified)
---

# Decide the open questions of the ten new regimes

Write for an agent with no chat history. The orchestrator added this step on 2026-12-10, on the direction of the owner.

## Read first

- `plans/reg-driven-regimes/reference/method.md`: the format of a specification and the rules of the checkers.
- The issue files of the regimes of this step: atr, respa, mla, fcra, esign, brr, elig, terr, cev, llim. Only these regimes.
- The specification of each of these regimes in `specs/regimes/<key>.md`, and its evaluator in `compliance_mcp/<key>/`.

## Why

The owner wants a realistic and polished demonstration, and does not want open questions to block it. Owner direction, 2026-12-10: "Do your best on all of these and make a decision. If you choose wrong here or there, that becomes a bug fix." The orchestrator gives the rules below. A wrong decision is a later bug fix. An open question that stops the demonstration is not acceptable.

## Change

For each regime of this step, look at two kinds of issue entry:

- **A.** An entry that has the words "Open question".
- **B.** An entry that step `e02-spec-revision` changed from `open` to `deferred`. Find them with `git diff d8200578b815 -- specs/regimes/issues/<key>.md` (the plan head before e02).

Decide each A and B entry with these rules:

1. Use the reading that a careful compliance officer at a Farm Credit lender would use. If the pinned regulation text decides the question, follow the text.
2. If the facts of a loan file can decide it, give a definite outcome (`satisfied`, `not_satisfied` or `does_not_apply`). Keep `review_required` only where the file cannot show the fact, for example intent or an event after origination.
3. If the decision needs a number, a list or a choice that the regulation does not give, make it an institution policy value in the pack of the regime, with the source kind `institution_policy`. Write in the pack file that the value is a demonstration value. A requirement that uses it gets the mark S and cites the pack file.
4. If the present code already uses a reasonable reading, keep the code and record that reading as the decision.
5. A duty after origination (servicing, a later event, a cure after consummation) stays out of scope. Record that as the decision.

For each entry, add one line under it: `Decision (orchestrator, owner direction 2026-12-10): <the reading, in one or two sentences>`. Then set the status:

- `Status: applied` when the specification or the code changed. The specification changes first, with a verified quote where the text supports it. Then the code and the tests follow, in this step.
- `Status: deferred` when the decision keeps the entry out of scope (rule 5). The decision line says why.

A specification that changed gets `revision` raised by one, and a new export of its authorities. Repair the tests that hold a hash or a decision ID of a changed pack.

Do not change an entry that has neither "Open question" nor a change by e02. Those are decisions already.

## Do not change

- The protected checks (see `goal.md`). A pinned source.
- A spending limit, a byte bound, a request limit, a reservation or a price.
- The regimes that are not in this step.
- `specs/regimes/README.md` and `plans/reg-driven-regimes/spec.md`: step `r04-code-citations` updates them.

## Done when

- Each A and B entry of the regimes of this step has a decision line.
- The gate passes.

## Record

The driver records the evidence when the gate passes. Under "Resume notes", list the count of entries decided for each regime: applied and deferred.

## Resume notes

Entries decided on 2026-12-10 (34 total: 27 applied, 7 deferred).

| Regime | Applied | Deferred |
| --- | --- | --- |
| atr | 3 | 0 |
| respa | 3 | 1 |
| mla | 4 | 0 |
| fcra | 4 | 0 |
| esign | 1 | 1 |
| brr | 1 | 1 |
| elig | 1 | 1 |
| terr | 2 | 1 |
| cev | 4 | 1 |
| llim | 4 | 1 |

- Code changed in two regimes. `RESPA-ESCROW-MONTHLY-PAYMENT` now permits one-twelfth rounded up to the next cent. TERR has a new fact, `no_institution_provides_similar_credit`. The other decisions keep the code and state the reading in the specification.
- No new institution policy value and no new requirement with the mark S. A regulatory requirement cannot cite a policy file, and each decision uses a recorded judgment or the existing behavior.
- The entries "Citations in code-written wording with no authority" are not in group A or B (step `e02-spec-revision` added them, it did not change them from `open`). Step `r04-code-citations` handles them.
