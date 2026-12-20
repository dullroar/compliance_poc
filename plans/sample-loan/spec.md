# Sample loan - specification and execution agreement

Status: approved (by the owner, 2026-12-19, in the request that started this plan)

## Goal and exclusions

One fictional loan is the example loan of the two products. This repository gets a root page that describes it, links to its review narrative and shows it in flight in the LOS. The work does NOT change the case file, the narrative, an evaluator, a prompt or a rule pack. It makes no live model call.

## Requirements

### R1. The root page describes the sample loan and links to the narrative

- Basis: documented (owner request, 2026-12-19)
- Example: a reader opens `SAMPLE_LOAN.md` and finds the borrowers, the amount, the property, the case and loan numbers, and a link to `sample_loan_narrative.md`.
- Acceptance check: `tests/test_sample_loan_page.py` (the link exists and the facts in the page are equal to `sample_loan.json`).

### R2. The page shows screens of the loan in the LOS, by job role

- Basis: documented (owner request, 2026-12-19)
- Example: the page has a heading for each job role with one image or more from `assets/sample-loan/`.
- Acceptance check: `tests/test_sample_loan_page.py` (each image link is a file, each file of `assets/sample-loan/` with the type PNG is in the page, and each digest is equal to the source record).

### R3. The Docker environment holds the sample loan

- Basis: documented (owner request, 2026-12-19)
- Example: in the container of `scripts/test_docker.sh`, the case file exists and the offline evaluators give the results table of the narrative.
- Acceptance check: `tests/test_sample_loan_case.py`, which runs in the image through `bash scripts/test_docker.sh`.

### R4. The page says what differs between the two products

- Basis: inferred (the LOS uses its own calendar, territory and numbers; a reader must not think that the screens show the closed 2024 loan)
- Example: a table gives the dates, the place, the stage and the numbers in each product.
- Acceptance check: `tests/test_sample_loan_page.py` (the page names the LOS application number `A-2026-0002`).

## Constraints and assumptions

- The images are made by the LOS tool `tools/capture_screens.py`. This repository holds copies. The source record `assets/sample-loan/SOURCE.md` names the LOS commit and the SHA-256 digest of each image.
- All data is fictional. The page says so. Nothing is legal advice.
- Assumption: the owner accepts copies of the images in this repository, because a link to an image in another repository breaks when that repository changes. The owner can confirm.

## Domain challenge

- *Suspicious - explain it*: the narrative shows a closed loan of 2024, and the screens show an open loan of 2027. Answer: the LOS demonstration has a fixed date (2027-03-03) and the owner wants the loan in flight. The page says this (R4).
- *Suspicious - explain it*: the property is in Illinois in the case file and in Iowa on the screens. Answer: the chartered territory of the LOS demonstration lender is in Iowa. The page says this (R4).

## Delegated authority

- The executor MAY: add `SAMPLE_LOAN.md`, `assets/sample-loan/`, the two new tests, one link line in `README.md`, `GETTING_STARTED.md` and `docs/README.md`, and the plan files.
- The executor MUST NOT: change the case file, the narrative, an evaluator, a prompt, a rule pack, the controls or the workflows; call a model provider; push or publish.

## Acceptance and evidence

- Protected checks: `tests/test_sample_loan_page.py`, `tests/test_sample_loan_case.py` after step 03 is done; `python3 scripts/check_context.py`; `bash scripts/test_docker.sh`.
- Combined validation: `python3 scripts/check_context.py && PYTHONPATH=tests python3 -m unittest -v test_sample_loan_page test_sample_loan_case`.
- Completion evidence recorded in each step's `evidence:` field.

## Escalate when

The narrative and the case file do not agree; an image shows data that is not fictional; a protected check cannot pass as written.

## Exceptions and retirements

None.
