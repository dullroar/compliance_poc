---
id: s05-scope-and-terms
status: done
depends_on: [s04-access-and-terms]
touches:
  - specs/regimes/mla.md
  - specs/regimes/issues/mla.md
  - compliance_mcp/mla/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py mla && PYTHONPATH=tests python3 scripts/trace_spec.py mla --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T01:30:31Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# One term for each defined thing, and the scope lines that the text needs

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-mla/goal.md` and `plans/archive/regaudit-mla/plan.md`.
- `plans/archive/regaudit/reference/audits/mla.md`: the findings MLA-F12, MLA-F13, MLA-F21. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/mla.md` and `specs/regimes/issues/mla.md`.
- The pinned text in `compliance_mcp/mla/pack/sources/`. It is your only regulation text.

## Change

- Move the sentence "The lender finds it from the use of the largest part of the proceeds" out of MLA-COVERAGE-PURPOSE into a note. The note says that Regulation Z decides the primary purpose (232.3(s), 232.2(b)), in each case (comment 3(a)-1; not pinned, no quote).
- The note lists the factors of comment 3(a)-3: the relation of the primary occupation to the acquisition; how far the borrower manages it; its income against the total income; the size of the transaction; the stated purpose. The proceeds test is an aid only.
- In "Terms", define "lender" once as the creditor of 232.3(i). Use "obligation", never "closing"; use "covered borrower" in each duty of 232.6 and 232.8; use one name for the database.
- Extend the quote of 232.3(k) to its second sentence. Add a note on 232.3(t) and the institution, and an out-of-scope line for 32 CFR 232.9 to 232.13.
- Add issue entries for items 4 and 6 of MLA-F21 (987(e)(7) "penalty or fee", the statute edition). The steps `interpretations` and `disclosures` do item 5.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py mla && PYTHONPATH=tests python3 scripts/trace_spec.py mla --stage spec`. Result: pass (22 requirements; run as two commands). Date: 2026-12-12.

## Resume notes

- The step file is outside `touches`, so the driver may reject this edit. If so, drop it.
- Not done: the wording "authorized" for MLA-CHARGES-AGREED (named in the issue file for this step). No finding in the Change list asks for it, so the requirement is unchanged.
- Not done: the manifest `compliance_mcp/mla/pack/manifest.yaml` is unchanged. The pinned text needed no change.
- `revision` stays at 5. Step s02 already raised it.
