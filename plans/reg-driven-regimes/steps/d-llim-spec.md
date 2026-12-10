---
id: d-llim-spec
status: done
depends_on: [a07-regime-registry]
touches:
  - specs/regimes/llim.md
  - specs/regimes/issues/llim.md
lane: none
gate: python3 scripts/check_regime_spec.py llim
requirements: [R1, R6, R7]
claimed_by: claude sonnet
claimed_at: "2026-12-10T02:01:03Z"
evidence: gate passed 2026-12-10 (driver-verified)
---

# Write the regime specification of Lending and leasing limit of a direct lender association (llim) from the pinned regulation text

Write for an agent with no chat history.

## Read first

- `plans/reg-driven-regimes/reference/method.md`, all of it. It has the format of a specification and the rules of the checkers.
- `plans/reg-driven-regimes/reference/regimes.yaml`, the entry `llim`.
- `compliance_mcp/llim/pack/manifest.yaml` and each file in `compliance_mcp/llim/pack/sources/` (12 CFR 614.4350, 12 CFR 614.4351, 12 CFR 614.4353, 12 CFR 614.4358, 12 CFR 614.4359, 12 CFR 614.4360). They are your only regulation text.
- One finished specification as an example of size and style: `specs/regimes/ecoa.md`, if it exists.

## Scope of the regime

- Title: Lending and leasing limit of a direct lender association. Rule ID prefix: `LLIM`.
- The evaluator reviews one loan file at origination. It decides if the regime applies to the loan, and if the duties that a loan file can show were met.
- Out of scope: The calculation of the lending limit base from the general ledger: the case gives the base as a fact. The limits of a bank. Funds pricing, loan servicing and the general ledger are always out of scope.
- Pointer for the reader: the loan origination specification has this regime under AR-15, DL-34. It is not a source. Put an ID in `los` only where it has the form of an ID and the requirement is about the same rule.

## Change

- `specs/regimes/llim.md`: the regime specification, in the format of `method.md`, at `revision: 1`.
  - First the requirements that decide if the regime applies (coverage, definitions, exemptions), with the outcomes `applies` and `does_not_apply`. A loan for an agricultural or business purpose is in most cases outside a consumer regime: find the exemption in the pinned text and quote it.
  - Then one requirement for each duty that a loan file can show: a notice with a deadline, a required content, a limit, a prohibited term, a required record.
  - Each regulatory requirement has a quote from a pinned file. A threshold that changes each year, and a value that the regulation leaves to the institution, is a pack value: an institution policy requirement with the mark P, or S when you make the value up for the demonstration. Say in the prose which facts of the case the rule reads.
  - Keep the regime small enough for one evaluator step: 8 to 25 requirements. Prefer the duties that fail most clearly.
- `specs/regimes/issues/llim.md`: each duty of the pinned text that you left out and why, and each text that a rule would need and the pinned files lack.

## Do not change

- A pinned source, the pack manifest, code or tests.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- 2026-12-09: `python3 scripts/check_regime_spec.py llim` exit 0 (`ok   llim: 18 requirements`).

## Resume notes

(none)
