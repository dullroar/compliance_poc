---
id: s05-own-servicer
status: done
depends_on: [s04-form-and-notice]
touches:
  - specs/regimes/fzd.md
  - specs/regimes/issues/fzd.md
  - compliance_mcp/fzd/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py fzd && PYTHONPATH=tests python3 scripts/trace_spec.py fzd --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T21:48:47Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# FZD-NOTICE and FZD-SERVICER-IDENTITY state what is necessary when the institution services its own loan

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-fzd/goal.md` and `plans/archive/regaudit-fzd/plan.md`.
- `plans/archive/regaudit/reference/audits/fzd.md`: the findings FZD-F06, FZD-F19. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/fzd.md` and `specs/regimes/issues/fzd.md`.
- The pinned text in `compliance_mcp/fzd/pack/sources/`. It is your only regulation text.

## Change

- FZD-NOTICE gets the fact `notice.institution_is_servicer`. When it is true, `notice.servicer_date` is not necessary, because the institution holds the notice that it gives. State this as a reading of this specification (FZD-F19 item 1).
- When it is true, `notice.servicer_receipt_retained` stays necessary. It then means that the loan file holds the copy of the notice, or the assurance. False gives `not_satisfied`; not recorded gives `unable_to_determine`.
- When `notice.institution_is_servicer` is false or not recorded, an absent `notice.servicer_date` gives `unable_to_determine`, and the missing facts name the two facts. An absent fact never gives `satisfied`.
- Add to FZD-NOTICE two authority quotes from the pinned text - the definition of Servicer in 614.4925 to the end of its item (1), and the last sentence of 614.4955(c) ("Notice to the servicer may be made electronically ...").
- FZD-SERVICER-IDENTITY is `satisfied` with no `fema_servicer_notice.given` when `notice.institution_is_servicer` is true and an NFIP policy is in force. State it as a reading of 614.4960(a) from guidance (question and answer Servicing 2). Each other case needs the fact.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- The basis `regulatory` and the mark V of the two requirements. The questions and answers of 2022 are guidance; quote only pinned text.
- A file outside `touches`. The gate command.

## Done when

- `python3 scripts/check_regime_spec.py fzd` passes, and each new sentence has an outcome that a test can state.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py fzd && PYTHONPATH=tests python3 scripts/trace_spec.py fzd --stage spec`. Result: both commands passed (8 requirements). Date: 2026-12-12.

## Resume notes

(none)
