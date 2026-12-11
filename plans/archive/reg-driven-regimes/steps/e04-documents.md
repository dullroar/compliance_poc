---
id: e04-documents
status: done
depends_on: [e03-traceability, r05-live-parity-all-regimes]
touches:
  - README.md
  - AGENTS.md
  - docs/*
  - specs/auditor.md
  - specs/ecoa.md
  - specs/fzd.md
  - specs/hmda.md
  - specs/hpml.md
  - specs/hvcre.md
  - specs/narrative.md
  - specs/vmi.md
  - specs/ybs.md
  - memory/*
lane: none
gate: test -s docs/regimes.md && test -s docs/suite.md && test -s docs/kickoff.md && grep -q reg-driven-los-poc README.md && grep -q reg-driven-los-poc docs/suite.md && test -s docs/design/the-regime-specification-leads-the-evaluator.md && test -s docs/design/the-record-carries-its-authority.md && python3 scripts/trace_spec.py --matrix --check && python3 scripts/build_indexes.py --check && python3 scripts/check_context.py
requirements: [R10]
claimed_by: claude sonnet
claimed_at: "2026-12-11T04:00:47Z"
evidence: gate passed 2026-12-11 (driver-verified)
---

# Bring the documents and the design premises up to date

Write for an agent with no chat history.

## Read first

- `plans/reg-driven-regimes/spec.md`, requirement R10, and `reference/owner-decisions.md`: the purpose, and decisions 5, 6 and 15.
- `AGENTS.md` ("Context ownership"), `README.md`, `docs/README.md`, `docs/design/README.md` and two design files as examples of the form.
- `plans/reg-driven-regimes/reference/method.md`: the source for `docs/regimes.md`.

## Change

- `docs/regimes.md` (new): what a regime is in this repository, and how to add one: pin the sources, write the specification, build the evaluator, write the templates and the prompt, register the agent. Name the two checkers and what each proves. Say what the mark V does not prove (the legal reading).
- `docs/suite.md` (new): the pair of repositories, with a link to https://github.com/dullroar/reg-driven-los-poc. The loan origination system decides at origination from a regulation-driven specification. This repository reviews a loan file, and each finding names its regulation text. One table: each regime, its key here, and its IDs in the loan origination specification (from the `los` fields in `docs/traceability.md`). Say what is in neither repository: funds pricing, loan servicing, the general ledger.
- `docs/kickoff.md` (new): for a project team and a prospective vendor. What they get from this repository: the regime specifications, the evaluator tests, `docs/traceability.md`, and the open questions. Make the list of open questions from the entries with `Status: deferred` in `specs/regimes/issues/`: for each, the regime, the question, and who must decide it (the institution, counsel, a vendor). Say what the material is for: it sets the agenda of the first meeting, and the discovery of these regimes is done.
- The plain statement, in `README.md`, `docs/regimes.md` and `docs/kickoff.md`, in the words of `docs/traceability.md`: a script proved that each quote is in the pinned regulation text; nothing proves that a rule reads the regulation correctly; no lawyer reviewed the specifications.
- `docs/design/the-regime-specification-leads-the-evaluator.md` and `docs/design/the-record-carries-its-authority.md` (new): one premise each, in the form of the other design files. `docs/design/README.md` lists them.
- `docs/design/code-decides-agents-narrate.md`: one sentence that the regulation text of a narrator comes from the record.
- `README.md` and `docs/README.md`: the list of regimes, the new documents, `docs/traceability.md`, and the two checker commands. Keep the section "Related repository" of `README.md` and make it point to `docs/suite.md`. `AGENTS.md`, "Domain content": the regulation rules live in `specs/regimes/`.
- Each long-form file `specs/<key>.md`: one line below the title that says that `specs/regimes/<key>.md` replaces it for regulation content.
- `memory/`: only if this plan found something that cost time to find and that the documents above do not hold.

## Do not change

- Code, tests, a regime specification. `docs/traceability.md` (generated).

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

2026-12-10: gate command, as in the front matter (`test -s docs/regimes.md && ... && python3 scripts/check_context.py`): exit 0.

## Orchestrator handoff (2026-12-10)

Step `r01-skip-in-model-mode` made the not-applicable skip work in `tool_mode: model` too. `README.md` still says that the skip works with `tool_mode: seeded` only. Correct it.

Step `r05-live-parity-all-regimes` made the live parity run cover every registered regime. Make the documents say that, with the new request limits. Steps `r02` to `r04` decided the open questions of the issue files: make the documents count them from the issue files.

## Resume notes

(none)
