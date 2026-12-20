---
gist: "Read me when: you change or continue the sample loan page (SAMPLE_LOAN.md), its images in assets/sample-loan or the tests of the sample case."
---

# Plan: sample-loan

This file is the high-level plan. See [spec.md](./spec.md) for requirements and protected checks. The work is in `steps/`.

## Approach

The sample narrative (`sample_loan_narrative.md`) is the result of the review of one fictional loan: John and Mary Smith, 425000 for a farm with a home. The LOS repository puts the same loan in its demonstration portfolio as application `A-2026-0002` and makes screen images of it with its walk tool. The plan `sample-loan` of that repository does this work.

This plan copies those images, with a record of their source, and writes the root page `SAMPLE_LOAN.md`. The page is the one place that tells a reader what the example loan is, where its review is, and how it looks in flight.

The case file is in the Docker test image already: `scripts/test_docker.sh` builds the image from each file in the Git index. A new offline test proves that the case file gives the results of the narrative. The test runs in the image with the other tests.

## Steps

| Step | Goal | Depends on |
| --- | --- | --- |
| 01-case-test | A test proves that the case file gives the results table of the narrative, offline. | none |
| 02-assets | The images of the LOS walk `sample-loan` are in `assets/sample-loan/`, with a record of their source. | 01-case-test (and the LOS plan) |
| 03-page | The root page `SAMPLE_LOAN.md`, its test, and the links to it. | 02-assets |
| 04-docker | The offline suite passes in the Docker image, with the new tests. | 03-page |

## Parallelism

The steps run one at a time. Step 02 waits for the LOS plan: it is an operator step until the images exist.

## Test schedule

Each step gate is a focused test. Step 04 runs the full level of [the repository declaration](../../../test-levels.toml), which builds the Docker image and runs the offline suite in it. Hosted CI on the pull request stays the release gate.

## Risks

- **The narrative and the case file do not agree.** Then the narrative is stale. Do not edit the narrative by hand. Record the difference and stop: the owner decides how to make it again.
- **The images change in the LOS repository after the copy.** The source record names the LOS commit and the digest of each image. Copy again and update the record.
- **Docker does not run on the computer.** Step 04 waits for the operator. Record this.
- **The base branch.** This plan starts from the branch `fix/rdd-docs-eol-ci`, which holds the fix for Windows line endings. Rebase the plan after that branch merges.
