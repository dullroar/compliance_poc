---
gist: Source record of the images of the sample loan. They are copies from the LOS repository; the record names the LOS commit, the walk and each image.
---

# Source of the images of the sample loan

The images in this folder show the sample loan in the loan origination system (LOS), repository `dullroar/reg-driven-los-poc`.
The LOS tool `tools/capture_screens.py` made them in a real browser. This folder holds copies of the bytes.
Do not edit an image. To change one, change the walk in the LOS repository, run the tool, and copy the images again.
All data in the images is fictional.

los-commit: 687b8fc4c94738a17cb73751e0d9f13d48a8c5c9
los-branch: plan/sample-loan
los-walk: docs/job-aids/walks/sample-loan.json
los-images: docs/job-aids/images/sample-loan
copied-on: 2026-12-19

`SHA256SUMS` holds the SHA-256 digest of each image. Check the copies with `sha256sum --check SHA256SUMS` in this folder.

| File | Job role | Caption |
| --- | --- | --- |
| `01-csr-home.png` | Customer Service Representative | The home page of the Customer Service Representative, with the sample loan |
| `02-csr-notices.png` | Customer Service Representative | The notices of the sample loan |
| `03-csr-incompleteness-notice.png` | Customer Service Representative | The notice of incompleteness as sent |
| `04-officer-application.png` | Loan Officer | The application page of the sample loan |
| `05-officer-loan-estimate.png` | Loan Officer | The Loan Estimate as sent |
| `06-officer-disclosures.png` | Loan Officer | The disclosures and the tolerance of the sample loan |
| `07-analyst-valuations.png` | Credit Analyst | The valuations of the home site |
| `08-analyst-ybs.png` | Credit Analyst | The determination of the young, beginning and small farmer rule |
| `09-appraiser-desk.png` | Appraiser | The appraiser desk with the two appraisals of the sample loan |
| `10-appraiser-value.png` | Appraiser | The appraisal of the farm land |
| `11-compliance-dashboard.png` | Compliance Specialist | The compliance dashboard with the sample loan |
| `12-compliance-hmda.png` | Compliance Specialist | The HMDA determination that waits for a fact |
| `13-compliance-file.png` | Compliance Specialist | The compliance file of the sample loan |
| `14-examiner-events.png` | Examiner | The events of the sample loan |
| `15-examiner-flood.png` | Examiner | The flood determination of the sample loan |
| `16-examiner-lineage.png` | Examiner | The lineage of the flood determination |
| `17-approver-credit-request.png` | Approver | The record of the credit request with the approved amount |
| `18-approver-notice-of-action.png` | Approver | The notice of action taken as sent |
| `19-closer-closing-check.png` | Closer | The closing check of the sample loan |
