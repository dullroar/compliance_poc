---
id: s05-prescreened-and-cutoff
status: done
depends_on: [s04-who-is-due]
touches:
  - specs/regimes/fcra.md
  - specs/regimes/issues/fcra.md
  - compliance_mcp/fcra/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py fcra && PYTHONPATH=tests python3 scripts/trace_spec.py fcra --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T02:03:41Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The prescreened exception and the cutoff duty follow the preamble of the final rule

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-fcra/goal.md` and `plans/archive/regaudit-fcra/plan.md`.
- `plans/archive/regaudit/reference/audits/fcra.md`: the findings FCRA-F06, FCRA-F07. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/fcra.md` and `specs/regimes/issues/fcra.md`.
- The pinned text in `compliance_mcp/fcra/pack/sources/`. It is your only regulation text.

## Change

- In FCRA-RBP-REQUIRED, the prescreened exception applies only when the case records a prescreened firm offer and records that the lender set no material term from a consumer report after the response (decision 2). With that fact not recorded, the notice stays due.
- Add to FCRA-RBP-REQUIRED the quote of 12 CFR 1022.74(c)(1)(i) and, with the cite "75 FR 2724, at 2739", the sentence of the pinned preamble that starts "The Agencies noted that this exception applied only when".
- Name the fact "the lender uses no method to find who is due a notice"; FCRA-RBP-CUTOFF-RECALCULATION is `does_not_apply` for it (FCRA-F06).
- FCRA-RBP-CUTOFF-RECALCULATION is also `does_not_apply` when the notice approach is the credit score disclosure and the case records that the disclosure was provided (decision 3, probe P4b). When the disclosure is not recorded or was not provided, the present outcomes stay.
- Add to FCRA-RBP-CUTOFF-RECALCULATION, with the cite "75 FR 2724, at 2740", the sentence of the pinned preamble that starts "Thus, a creditor would not need to apply a test". Set the two issue entries to applied.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- The other exceptions of FCRA-RBP-REQUIRED and the tier text of the step before this one.
- A file outside `touches`. The gate command.

## Done when

- The specification states the outcome of FCRA-RBP-REQUIRED for the probe P5 with the new fact true, false and not recorded, and the outcome of FCRA-RBP-CUTOFF-RECALCULATION for the probes P4 and P4b.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate parts run on 2026-12-12 (the shell denied the `PYTHONPATH=tests` prefix, so each part ran alone):

- `python3 scripts/check_regime_spec.py fcra`: ok, 22 requirements.
- `python3 scripts/trace_spec.py fcra --stage spec`: ok, 22 requirements traced (run without `PYTHONPATH`).

The manifest needed no change: the source `fr-75-2724-2010-01-15` is already pinned.

## Resume notes

(none)
