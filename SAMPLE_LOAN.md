# The sample loan

The sample loan is the example loan of this repository: John and Mary Smith buy a farm with a home.
Use it when you show the review, write a document or test a change.
All data is fictional. Nothing here is legal advice.

## The facts

The facts are in the case file [`sample_loan.json`](sample_loan.json).

| Fact | Value |
| --- | --- |
| Case and loan | Case `TEST-2024-001`, loan `LN-2024-001` |
| Borrowers | John and Mary Smith, a joint application |
| Farm experience | The first borrower is 34 years old and has farmed for 4 years. The gross farm sales of the last year are 185,000 USD. |
| Loan | 425,000 USD to buy the property, first lien |
| Rate and term | 7.85 % fixed for 360 months. The annual percentage rate is 8.12 %. |
| Property | A farm with a home on 240 acres at 1234 Rural Route 2, Shelby County, Illinois |
| Value | 590,000 USD as is |
| Flood | Zone AE. Only the home is in the special flood hazard area. |
| Dates | Application 2024-03-15, decision 2024-04-10, closing 2024-05-01 |
| Lender | Demonstration Farm Credit, ACA |

## The review

[The sample narrative](sample_loan_narrative.md) is the review report of this loan.
It has the result of each of the 18 domain reviews and of the auditor, a sheet for the loan officer and the findings for an examiner.

Most reviews give "Compliant" or "Not Applicable". These reviews have open findings:

| Review | Result in the narrative | Findings |
| --- | --- | --- |
| HMDA | Potential Issue | 7 |
| ECOA | Potential Issue | 2 |
| VMI | Non-Compliant | 2 |
| Borrower Rights | Potential Issue | 1 |
| Auditor | Non-Compliant | 2 |

The auditor compares the facts and the results of the domain reviews. Its two findings are a rate spread that differs between HMDA and HPML, and demographic data that the HMDA register lacks.

## How to run the review offline

The offline test of the sample loan runs the evaluators on the case file and compares each result with the narrative.
It calls no model and no network service.

```bash
PYTHONPATH=tests python3 -m unittest -v test_sample_loan_case
```

The Docker check builds an image from the files of the Git index. Thus the image holds the case file, the narrative and this page.
The check runs the same test with the full offline suite and no network.

```bash
bash scripts/test_docker.sh
```

[GETTING_STARTED.md](GETTING_STARTED.md) gives the setup for the two commands.

## The loan in the loan origination system

The loan origination system (LOS) of this suite holds the same loan as application `A-2026-0002`.
There the loan is not closed: it is approved, and it waits for the flood insurance.
[The sample loan page of the LOS](https://github.com/dullroar/reg-driven-los-poc/blob/main/SAMPLE_LOAN.md) tells that story and shows how to open the loan.

A tool of the LOS made each image below from the real screens. [The source record](assets/sample-loan/SOURCE.md) names the LOS commit and each image.

### Customer Service Representative

The Customer Service Representative took the application and sent the notice of incompleteness.

![The home page of the Customer Service Representative, with the sample loan](assets/sample-loan/01-csr-home.png)

![The notices of the sample loan](assets/sample-loan/02-csr-notices.png)

![The notice of incompleteness as sent](assets/sample-loan/03-csr-incompleteness-notice.png)

### Loan Officer

The Loan Officer owns the application. The application page shows the two uses of the money and each determination of the rules.

![The application page of the sample loan](assets/sample-loan/04-officer-application.png)

![The Loan Estimate as sent](assets/sample-loan/05-officer-loan-estimate.png)

![The disclosures and the tolerance of the sample loan](assets/sample-loan/06-officer-disclosures.png)

### Credit Analyst

The Credit Analyst chose the appraisals that the decision relies on. The young, beginning and small farmer rule gives the outcome "YBS", as the narrative does.

![The valuations of the home site](assets/sample-loan/07-analyst-valuations.png)

![The determination of the young, beginning and small farmer rule](assets/sample-loan/08-analyst-ybs.png)

### Appraiser

The Appraiser valued the home site and the farm land. The pages of the Appraiser show the property and not the credit.

![The appraiser desk with the two appraisals of the sample loan](assets/sample-loan/09-appraiser-desk.png)

![The appraisal of the farm land](assets/sample-loan/10-appraiser-value.png)

### Compliance Specialist

The Compliance Specialist sees the compliance mark of each regulation. The HMDA rule waits for one fact. The narrative also has open HMDA findings.

![The compliance dashboard with the sample loan](assets/sample-loan/11-compliance-dashboard.png)

![The HMDA determination that waits for a fact](assets/sample-loan/12-compliance-hmda.png)

![The compliance file of the sample loan](assets/sample-loan/13-compliance-file.png)

### Examiner

The Examiner reads the records and changes nothing. The lineage of the flood determination shows each fact and its source.

![The events of the sample loan](assets/sample-loan/14-examiner-events.png)

![The flood determination of the sample loan](assets/sample-loan/15-examiner-flood.png)

![The lineage of the flood determination](assets/sample-loan/16-examiner-lineage.png)

### Approver

The Approver approved the loan on 2027-03-01. The notice of action went out on the same day.

![The record of the credit request with the approved amount](assets/sample-loan/17-approver-credit-request.png)

![The notice of action taken as sent](assets/sample-loan/18-approver-notice-of-action.png)

### Closer

The Closer cannot close the loan yet. The flood insurance is not in force, and the closing check says so.

![The closing check of the sample loan](assets/sample-loan/19-closer-closing-check.png)

## What differs between the two products

| Fact | This repository | The LOS | Why |
| --- | --- | --- | --- |
| Dates | 2024-03-15 to 2024-05-01 | 2026-12-30 to 2027-03-19 | The demonstration date of the LOS is 2027-03-03. |
| Stage | Closed | Approved, before closing | Each job role of the LOS has work to show on a loan that is not closed. |
| Place | Shelby County, Illinois | Hardin County, Iowa | The territory of the demonstration lender of the LOS is in Iowa. |
| Collateral | One farm with a home | Two records: the home site and the farm land | The rules of the LOS read a home as a separate collateral record. |
| Annual percentage rate | 8.12, with a prime offer rate of 6.86 | The LOS calculates it. The prime offer rate is 6.520. | The rate tables differ. The loan is not a higher-priced mortgage loan in the two products. |
| Numbers | Case `TEST-2024-001`, loan `LN-2024-001` | Application `A-2026-0002` | Each product gives its own numbers. |

## How to change the sample loan

- Do not change `sample_loan.json` or `sample_loan_narrative.md` for this page only. Many tests read the case file.
- If the case file changes, make the narrative again and change the table of facts on this page. `tests/test_sample_loan_page.py` compares the page with the case file.
- If the screens of the LOS change, run the walk `sample-loan` in the LOS repository. Then copy the images, the digests and the commit to `assets/sample-loan/`.
