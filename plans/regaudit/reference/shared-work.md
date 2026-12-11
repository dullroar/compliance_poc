---
gist: "Read me when: you do a closing step of plan regaudit (z01-join, z02-source-registry, z03-spec-revision, z06-documents) and need the shared work that the audit and the plan author found before the run."
---

# Shared work for the closing steps

A regime plan changes only the files of its regime. The audits and the authors of the plan inputs found work in shared files. This file holds it, by closing step. A line number is of the commit from which the plan started; search for the text if it moved.

The "Record" and "Resume notes" of the regime steps hold what the workers found during the run. Read both.

## Step `z01-join`: the shared loan files

`sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json` need the facts that the changed evaluators read. The plan input of a regime (`regimes/<key>.yaml`) and its step files name the exact fields. Known before the run:

| Regime | What the shared loans need |
| --- | --- |
| `atr` | the monthly payment fact; the verification records; the new name of the field for a dwelling value that is counted as an asset |
| `cev` | the date of value; a second evaluator record (a loan officer and a fee appraiser); the transaction date |
| `ecoa` | the facts of the notice time limit (convention S-2) |
| `elig` | the fact that gives the basis of the part-time farmer decision |
| `esign` | the case reaches only the coverage rule today; add the consent facts |
| `fcra` | a score below the cutoff, so that the risk-based pricing rules are reached |
| `fzd` | a designated loan. The owner decides if the sample loan is one, or if a second case is |
| `hmda` | the prepayment penalty term; the reverse mortgage, Regulation Z and assumption facts; the farm dwelling fact; the county facts |
| `hpml` | the open days of the creditor |
| `hvcre` | the loan date 2024 stops the sample loan at the effective-date rule. The owner decides if a second sample is necessary |
| `mla` | the facts of the covered borrower check |
| `respa` | the amounts of the case; the list of the documents for section 8 |
| `trid` | the review date; the natural-person fact |
| `vmi` | the natural-person fact of the applicant; the written application fact; the co-applicant fact |
| `ybs` | a second borrower |

`sample_loan_results.json` holds old output. Write it again or remove it.

## Step `z01-join`: the shared tests and the shared code

- `tests/test_agent_runner.py` (near lines 259 and 383 to 386): expected texts of the old forms.
- `tests/test_loan_officer_sheet.py` (near line 210) and `tests/test_examiner_finding.py`: the old line formats.
- `tests/test_response_catalog.py` (lines 26 and 27): the list `NEVER_EMITTED` names `HMDA-LAR-FIELDS`. Check it against the new HMDA rules.
- `tests/test_code_wording_citations.py`: each citation of a new message must be an authority of its record.
- `tests/test_auditor_evaluator.py` (near line 252): a workaround that the plan of the auditor keeps. Read the "Record" of that plan before you remove it.
- `compliance_common/templates/examiner.py` (near line 23): a fixed sentence that the tight form does not use. The opening steps remove it for the marker value 2; remove what remains when each regime has the value 2.
- The join of repeated citations in one line: when two authorities of a finding have the same citation, the line names it one time.

## Step `z02-source-registry`

- `builders/sources.yaml`: one entry for each source that a regime plan added to a manifest. `plans/regaudit/records/fetched-sources.yaml` lists them.
- The entry of `ybs` needs the key `agent_track`.

## Step `z03-spec-revision`

- `specs/regimes/README.md`: the counts of the requirements and the titles; the suite conventions S-1 and S-2; the question on the pack value type (owner decisions, part 3, item 6).
- `docs/regimes.md`: the trace command needs `PYTHONPATH=tests`. Each audit agent found this the hard way.
- `specs/vmi.md`: the name of a classification differs from the regime specification.

## Step `z06-documents`

- `docs/suite.md`: line 24 (the regime `elig`); the IDs of the loan origination specification in the line of `brr`; the title of `trid`.
- `README.md` (near lines 166 to 168): the text on the receipt presumption of the integrated disclosures.
- `docs/audit-2026-12.md` (new): the method, the result for each regime, the limits. Name what the audit did not verify: the eCFR service refused some requests, so some reports did not confirm that a pin is current; a finding on text outside the pinned files came from the knowledge of the model until the operator pinned the text.
- The checks across regimes that no plan builds (owner decisions, part 3, item 7).
- A known wrong answer that no plan fixes: in the regime `ecoa`, the withdrawal of an approved application gives `not_satisfied` for the notice rule (probe P8 of the audit report; 12 CFR 1002.9(e)). The issue entry stays `deferred` in the plan of the regime, because the fix needs a new fact. Say so in the audit document.
