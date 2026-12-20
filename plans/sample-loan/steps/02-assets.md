---
id: 02-assets
status: pending
depends_on: [01-case-test]
touches:
  - assets/sample-loan
  - plans/sample-loan
lane: none
agent: operator
gate: test -s assets/sample-loan/SOURCE.md && grep -q "^los-commit: " assets/sample-loan/SOURCE.md && ls assets/sample-loan/*.png >/dev/null && (cd assets/sample-loan && sha256sum --check --quiet SHA256SUMS)
requirements: [R2]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Copy the images of the LOS walk into assets/sample-loan

This step needs a checkout of `dullroar/reg-driven-los-poc` in which step `03-rerun-walks` of its plan `sample-loan` is done. An agent with that checkout can do the step. If there is none, the operator does it.

## Change

- Copy each file `docs/job-aids/images/sample-loan/*.png` of the LOS checkout to `assets/sample-loan/`. Keep the file names. Copy the bytes: do not convert, resize or edit an image.
- `assets/sample-loan/SHA256SUMS`: the output of `sha256sum *.png` in that folder.
- `assets/sample-loan/SOURCE.md`: a short record. It starts with `gist` front matter. It has these lines: `los-commit: <the full commit of the LOS checkout>`, `los-walk: docs/job-aids/walks/sample-loan.json`, `copied-on: <date>`. Then a table: file, job role, caption. Take the role and the caption from the record of step `02-walk` of the LOS plan and from the walk file.
- Write no personal path in the record.

## Do not change

- Files outside `touches`. The `gate` command.

## Done when

- The gate passes.

## Record

Set `status: done`. Fill `evidence` with the gate command, the result and the date.

## Resume notes

(none)
