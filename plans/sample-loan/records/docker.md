---
gist: Proof that the Docker check passes with the sample loan, its page and its two tests in the image.
---

# Docker proof of the sample loan

result: pass
commit: 09afd55
date: 2026-12-19

- Command: `bash scripts/test_docker.sh`, from a Linux clone of the branch `plan/sample-loan` after the merge of `master` and after the repair of the auditor row of the narrative.
- The image holds each file of the Git index: `sample_loan.json`, `sample_loan_narrative.md`, `SAMPLE_LOAN.md`, `assets/sample-loan/` and the two new tests.
- `test_sample_loan_page.py`: ok. `test_sample_loan_case.py`: ok, 5 tests, with no expected failure.
- Last lines of the test report: `Ran 3241 tests in 392.914s` and `OK (skipped=16)`. The run at commit 6d4a502, before the repair, gave `OK (skipped=16, expected failures=1)`.
- The container had no network.
