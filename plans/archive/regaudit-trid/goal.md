# Goal: regulation audit of the regime `trid`

## Ralph loop prompt

Use this prompt for each loop iteration. It has no chat history, so keep it complete.

> You work on plan `regaudit-trid` in this repository. Read `AGENTS.md`, then `plans/archive/regaudit-trid/goal.md` and `plan.md`.
> Open the step file you were given. Read its "Resume notes" and the history of the worktree. Work only in the worktree you were given, on its branch.
> Do only that step. Change only the files in `touches`.
> The step names findings of the audit report `plans/archive/regaudit/reference/audits/trid.md`. Read those findings in full before you change a file. Each one gives the regulation words, the place in the repository, the evidence and the fix. The report is the judgement of an auditor model. It is not a legal review. Where the report and the pinned regulation text differ, the pinned text decides: do not make the change, and write the difference under "Resume notes".
> The regime specification leads the code. `specs/regimes/trid.md` says what the evaluator decides. Only a step of the kind "specification" changes it. In another step, if the specification is wrong, silent or unclear, write an entry in `specs/regimes/issues/trid.md` and build the more restrictive reading. Never change a specification to match the code.
> Your only source of regulation text is the pinned source files in `compliance_mcp/trid/pack/sources/`. You have no web access. Do not use what you remember about a regulation. Do not cite a paragraph that you did not read in a pinned file. The audit report quotes text that the auditor fetched: use such a quote only when you find it in a pinned file.
> Read `plans/archive/regaudit/reference/formats.md` before you write a rule message, a catalog entry or a prompt body. Point to the regulation, do not explain it: a message says what the record shows, and the rule ID and the citation point to the requirement.
> Code decides and models narrate. A model never decides a result, a citation or a quote. Absence of a fact is never compliance.
> The protected checks are `scripts/check_regime_spec.py`, `scripts/trace_spec.py`, `scripts/check_wording.py`, `tests/test_regime_method.py`, the four `tests/test_graph_*.py` files and `tests/test_batch_concurrency.py`. Do not change, skip or delete them. Do not change a file in `plans/archive/regaudit/`. If a protected check cannot pass as written, write the exact check and the reason under "Resume notes" and stop. Do not work around it.
> Change only the files of the regime `trid`. Do not change a shared file: `sample_loan.json`, `tests/fixtures/loan_every_regime_fails.json`, a test of another regime, a shared test, `builders/`, `agents.yaml`, `docs/`. The closing steps of plan `regaudit` repair the shared files. If your change makes a shared test fail, that is expected: name the test under "Record".
> Make no model call and no provider API call. All tests use fakes. Do not set a `RUN_LIVE_*` variable. Do not use a local model. Do not install or upgrade a package. Do not fetch from the network.
> A rule pack, an evaluator and a prompt are under change control (`YBS_CHANGE_CONTROL.md`). Raise the version that lives in each artifact that you change, and update the hashes, schemas and tests of this regime in the same step. Do not weaken a test to get a pass. Keep the pack at the status `draft_engineering_review`.
> Run the `gate` command from the repository root. The gate needs `PYTHONPATH=tests`; the command sets it. If the gate fails, find the cause and fix it. Do not weaken or delete the gate.
> When the gate passes, write the gate command, the result and the date under "Record" in the step file, and commit. The driver runs the gate again and records the status and the evidence. Do not write that the step passed.
> If you cannot finish, write what remains under "Resume notes" in the step file, and commit.
> If you are blocked, or a tool that the step needs is refused, write the failed check and the necessary decision under "Resume notes". Do not guess.
> Never write secrets, personal data or personal paths in any file. Write code comments and documents in Simplified Technical English.
> Another agent can continue your step. Leave the worktree in a state that the next agent can read: commit often, and keep "Resume notes" current.

## Goal

The regime `trid` (Coverage and timing of the integrated disclosures (12 CFR 1026.19(e) and (f))) was audited against its regulation text on 2026-12-11 (model Claude Fable 5.2, high effort). The verdict is: needs-work. The findings by severity: S1 4, S2 4, S3 7, S4 2.

The timing arithmetic is correct: each count of 12 CFR 1026.19(e) and (f) (third creditor business day, seventh and third specific business day, three-day receipt, 60 days, 10 percent) matches the pinned text and uses the right boundary. Four wrong answers were found: a Closing Disclosure with evidence of earlier receipt gives Non-Compliant, because the case cannot record that evidence; a service that was not performed keeps its estimate in the ten percent baseline and can hide an excess; the default open days count a legal public holiday as an open day and give a false Non-Compliant; and a cure that failed on the record stays Potential Issue. Two of these, and the gap for lender credits, rest on the official interpretations (Supplement I to part 1026), which the pack does not pin today. The other gaps: TRID-SCOPE does not test that the borrower is a natural person or the exemptions of 12 CFR 1026.3, the case holds only one corrected Closing Disclosure, and the window date 2015-10-03 applies text that changed in 2017 and 2018. The wording mixes closing and consummation, revised and corrected, tolerance and good faith, and some messages state what the evaluator cannot know.

When this plan is done:

1. The specification of the regime holds each change that the audit asks for and that the pinned regulation text supports. Each other finding has an entry in the issue file that says what is open and who decides.
2. The evaluator follows the specification, and each changed outcome has a test.
3. Each rule message says what the record shows, in one sentence. Each catalog entry is in the tight form. The regime has `narrative_contract: 2`.
4. The prompt of the agent is built again from the specification.

## Done when

- The gate of the last step passes. It runs `scripts/check_regime_spec.py trid --current`, `scripts/trace_spec.py trid`, `scripts/check_wording.py trid --marker`, the evaluator tests, `python3 -m builders.build verify-prompts --domain trid` and `scripts/check_context.py`.

## Out of scope

- A shared file. The closing steps of plan `regaudit` repair the loan files, the shared tests, the source registry of the builders and the traceability file.
- A legal review. An audit finding is the reading of a model, and so is each answer in the list "Decisions". The issue file records each answer for counsel to confirm.
- A change of an answer that the list "Decisions" in `plan.md` records.
- Live model calls, and local models.