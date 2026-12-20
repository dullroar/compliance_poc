---
id: 03-page
status: done
depends_on: [02-assets]
touches:
  - SAMPLE_LOAN.md
  - README.md
  - GETTING_STARTED.md
  - docs/README.md
  - tests/test_sample_loan_page.py
  - plans/sample-loan
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_sample_loan_page test_sample_loan_case && python3 scripts/check_context.py
requirements: [R1, R2, R4]
claimed_by: ""
claimed_at: ""
evidence: "2026-12-19: PYTHONPATH=tests python3 -m unittest test_sample_loan_page test_sample_loan_case on Linux: Ran 13 tests, OK, after the repair of the auditor row (see step 01-case-test). python3 scripts/check_context.py: each check ok."
---

# Write the root page SAMPLE_LOAN.md

## Change

- `SAMPLE_LOAN.md` in the root, in Simplified Technical English. It has these parts:
  1. What the sample loan is. All data is fictional. Nothing is legal advice.
  2. The facts of the loan, as a table, from `sample_loan.json`.
  3. The review: a link to `sample_loan_narrative.md`, the case file `sample_loan.json`, and a summary of the results (the regimes with open findings).
  4. How to run the review offline, and in Docker (`bash scripts/test_docker.sh`; see `GETTING_STARTED.md`).
  5. The loan in flight in the LOS: one heading for each job role, one or two sentences, and the images of that role from `assets/sample-loan/`. Link to the page `SAMPLE_LOAN.md` of the LOS repository: <https://github.com/dullroar/reg-driven-los-poc/blob/main/SAMPLE_LOAN.md>.
  6. What differs between the two products, and why: the dates, the place, the stage and the numbers. The LOS application number is `A-2026-0002`.
- `tests/test_sample_loan_page.py`: a new `unittest` file for requirements R1, R2 and R4, as `spec.md` describes.
- `README.md`, `GETTING_STARTED.md` and `docs/README.md`: one line each that links to the page.

## Do not change

- Files outside `touches`. The `gate` command.

## Already done by earlier steps

- `01-case-test`: the test of the case file. `02-assets`: the images and `assets/sample-loan/SOURCE.md`.

## Done when

- The gate passes.

## Record

Set `status: done`. Fill `evidence` with the gate command, the result and the date.

## Result

- `SAMPLE_LOAN.md` shows the 19 images below eight job roles. `tests/test_sample_loan_page.py` has eight tests.
- The link to the page `SAMPLE_LOAN.md` of the LOS repository works only after the LOS branch `plan/sample-loan` is on `main` there.
- `assets/sample-loan/SHA256SUMS` has the plain form (digest, two spaces, name), so that the file is equal on Linux and Windows.
