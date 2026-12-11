---
id: d-cev-spec
status: done
depends_on: [a07-regime-registry]
touches:
  - specs/regimes/cev.md
  - specs/regimes/issues/cev.md
lane: none
gate: python3 scripts/check_regime_spec.py cev
requirements: [R1, R6, R7]
claimed_by: claude sonnet
claimed_at: "2026-12-10T00:50:24Z"
evidence: gate passed 2026-12-10 (driver-verified)
---

# Write the regime specification of Collateral evaluation (cev) from the pinned regulation text

Write for an agent with no chat history.

## Read first

- `plans/reg-driven-regimes/reference/method.md`, all of it. It has the format of a specification and the rules of the checkers.
- `plans/reg-driven-regimes/reference/regimes.yaml`, the entry `cev`.
- `compliance_mcp/cev/pack/manifest.yaml` and each file in `compliance_mcp/cev/pack/sources/` (12 CFR 614.4240, 12 CFR 614.4245, 12 CFR 614.4250, 12 CFR 614.4255, 12 CFR 614.4260, 12 CFR 614.4265, 12 CFR 614.4266). They are your only regulation text.
- One finished specification as an example of size and style: `specs/regimes/ecoa.md`, if it exists.

## Scope of the regime

- Title: Collateral evaluation. Rule ID prefix: `CEV`.
- The evaluator reviews one loan file at origination. It decides if the regime applies to the loan, and if the duties that a loan file can show were met.
- Out of scope: The value itself. Collateral evaluation after the loan closes. Funds pricing, loan servicing and the general ledger are always out of scope.
- Pointer for the reader: the loan origination specification has this regime under AR-13. It is not a source. Put an ID in `los` only where it has the form of an ID and the requirement is about the same rule.

## Change

- `specs/regimes/cev.md`: the regime specification, in the format of `method.md`, at `revision: 1`.
  - First the requirements that decide if the regime applies (coverage, definitions, exemptions), with the outcomes `applies` and `does_not_apply`. A loan for an agricultural or business purpose is in most cases outside a consumer regime: find the exemption in the pinned text and quote it.
  - Then one requirement for each duty that a loan file can show: a notice with a deadline, a required content, a limit, a prohibited term, a required record.
  - Each regulatory requirement has a quote from a pinned file. A threshold that changes each year, and a value that the regulation leaves to the institution, is a pack value: an institution policy requirement with the mark P, or S when you make the value up for the demonstration. Say in the prose which facts of the case the rule reads.
  - Keep the regime small enough for one evaluator step: 8 to 25 requirements. Prefer the duties that fail most clearly.
- `specs/regimes/issues/cev.md`: each duty of the pinned text that you left out and why, and each text that a rule would need and the pinned files lack.

## Do not change

- A pinned source, the pack manifest, code or tests.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- 2026-12-09: `python3 scripts/check_regime_spec.py cev` gave `ok   cev: 24 requirements` (exit 0).

## Resume notes

(none)
