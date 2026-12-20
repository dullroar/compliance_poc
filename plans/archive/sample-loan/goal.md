# Goal: sample-loan

## Ralph loop prompt

Use this prompt for each loop iteration. It has no chat history, so keep it complete.

> You work on plan `sample-loan` in this repository. Read `AGENTS.md`, then `plans/sample-loan/goal.md`, `plan.md` and `spec.md`.
> Open the step file you were given. Read its "Record" and "Resume notes" and the history of the branch. Work only in the worktree you were given, on its branch.
> Do only that step. Change only the files in `touches`.
> The sample loan is the case of `sample_loan.json` (case `TEST-2024-001`, loan `LN-2024-001`). Do not change `sample_loan.json`, `sample_loan_narrative.md` or `sample_loan_results.json`.
> Do not call a model provider or a hosted tool. Each check of this plan is offline.
> Do not make or edit an image. The images come from the LOS repository as files. Copy the bytes.
> Run the `gate` command. If it fails, find the cause and fix it. Do not weaken or delete the gate.
> When the gate passes, set `status: done` and write `evidence` (command, result, date). Commit.
> If you cannot finish, keep `status: in_progress`, write what remains under "Resume notes" in the step file, and commit.
> If you are blocked, set `status: blocked` and write the reason. Do not guess.
> Commit after each part of the work that passes its own check, so that another agent can continue.
> Never write secrets or personal data in any file. Write in Simplified Technical English. Do not push.

## Goal

The loan of the sample narrative is the named example loan of the two products. The page `SAMPLE_LOAN.md` in the root of this repository describes the loan, links to the narrative, and shows screens of the same loan in flight in the loan origination system (`dullroar/reg-driven-los-poc`), one group for each job role. The images are in `assets/sample-loan/`. The Docker test image holds the case file, and a test proves that the offline evaluators give the results of the narrative for it.

## Done when

- `SAMPLE_LOAN.md` is in the root. It links to `sample_loan_narrative.md`. Each image that it names is a file in `assets/sample-loan/`.
- `PYTHONPATH=tests python3 -m unittest -v test_sample_loan_page test_sample_loan_case` passes.
- `python3 scripts/check_context.py` passes.
- `bash scripts/test_docker.sh` passes, or the record of step `03-docker` says why it did not run.

## Out of scope

- A change of the case file, the narrative or an evaluator.
- A live model call.
- A review of the LOS application by this product (the paired review).
- A push or a pull request. The owner does these.
