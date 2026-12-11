---
id: d-brr-spec
status: done
depends_on: [a07-regime-registry]
touches:
  - specs/regimes/brr.md
  - specs/regimes/issues/brr.md
lane: none
gate: python3 scripts/check_regime_spec.py brr
requirements: [R1, R6, R7]
claimed_by: claude sonnet
claimed_at: "2026-12-10T00:36:34Z"
evidence: gate passed 2026-12-10 (driver-verified)
---

# Write the regime specification of Farm Credit borrower rights at origination (brr) from the pinned regulation text

Write for an agent with no chat history.

## Read first

- `plans/reg-driven-regimes/reference/method.md`, all of it. It has the format of a specification and the rules of the checkers.
- `plans/reg-driven-regimes/reference/regimes.yaml`, the entry `brr`.
- `compliance_mcp/brr/pack/manifest.yaml` and each file in `compliance_mcp/brr/pack/sources/` (12 CFR 617.7000, 12 CFR 617.7005, 12 CFR 617.7010, 12 CFR 617.7100, 12 CFR 617.7105, 12 CFR 617.7110, 12 CFR 617.7115, 12 CFR 617.7120, 12 CFR 617.7125, 12 CFR 617.7130, 12 CFR 617.7200, 12 CFR 617.7300, 12 CFR 617.7305, 12 CFR 617.7310, 12 CFR 617.7315). They are your only regulation text.
- One finished specification as an example of size and style: `specs/regimes/ecoa.md`, if it exists.

## Scope of the regime

- Title: Farm Credit borrower rights at origination. Rule ID prefix: `BRR`.
- The evaluator reviews one loan file at origination. It decides if the regime applies to the loan, and if the duties that a loan file can show were met.
- Out of scope: Distressed loan restructuring, restructuring directives and the right of first refusal (subparts E, F and G): they are loan servicing. The cost of funds of the lender. Funds pricing, loan servicing and the general ledger are always out of scope.
- Pointer for the reader: the loan origination specification has this regime under AR-09, DL-18, N-04, N-05, N-09. It is not a source. Put an ID in `los` only where it has the form of an ID and the requirement is about the same rule.

## Change

- `specs/regimes/brr.md`: the regime specification, in the format of `method.md`, at `revision: 1`.
  - First the requirements that decide if the regime applies (coverage, definitions, exemptions), with the outcomes `applies` and `does_not_apply`. A loan for an agricultural or business purpose is in most cases outside a consumer regime: find the exemption in the pinned text and quote it.
  - Then one requirement for each duty that a loan file can show: a notice with a deadline, a required content, a limit, a prohibited term, a required record.
  - Each regulatory requirement has a quote from a pinned file. A threshold that changes each year, and a value that the regulation leaves to the institution, is a pack value: an institution policy requirement with the mark P, or S when you make the value up for the demonstration. Say in the prose which facts of the case the rule reads.
  - Keep the regime small enough for one evaluator step: 8 to 25 requirements. Prefer the duties that fail most clearly.
- `specs/regimes/issues/brr.md`: each duty of the pinned text that you left out and why, and each text that a rule would need and the pinned files lack.

## Do not change

- A pinned source, the pack manifest, code or tests.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- 2026-12-09: `python3 scripts/check_regime_spec.py brr` gave `ok   brr: 25 requirements` (exit 0). `python3 scripts/check_context.py` also exits with 0.

## Resume notes

(none)
